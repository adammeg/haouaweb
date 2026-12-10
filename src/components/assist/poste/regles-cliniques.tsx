"use client";

import { useMemo, useState } from "react";
import { ScrollText, ShieldAlert, TriangleExclamationPoint } from "lucide-react";
import type { PatientSnapshot } from "@/types/domain";
import { FACT_CATALOG, buildFactSnapshot, evaluateRules, explain, getRuleRegistry, type Finding, type SafetyAlert, type Severity } from "@/lib/rules";
import { Section } from "./primitives";

const COULEUR: Record<Severity, string> = {
  CRITICAL: "bg-[var(--danger-fond,#fde8e8)] text-[var(--danger-texte,#9b1c1c)]",
  HIGH: "bg-[var(--alerte-fond,#fff1e0)] text-[var(--alerte-texte,#8a4b00)]",
  MODERATE: "bg-[var(--gold-surface)] text-[var(--gold-dark)]",
  LOW: "bg-[var(--teal-pale)] text-[var(--accent-texte)]",
  INFORMATIONAL: "bg-[var(--cream)] text-[var(--ink-mid)]",
};
const LIBELLE: Record<Severity, string> = { CRITICAL: "Critique", HIGH: "Élevée", MODERATE: "Modérée", LOW: "Faible", INFORMATIONAL: "Information" };

function Badge({ s }: { s: Severity }) {
  return <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${COULEUR[s]}`}>{LIBELLE[s]}</span>;
}

function Constatation({ f, academique }: { f: Finding; academique: boolean }) {
  const e = explain(f, academique ? "academic" : "standard");
  return (
    <li className="rounded-xl border border-[var(--border)] p-3 text-xs">
      <div className="flex flex-wrap items-center gap-2">
        <Badge s={f.severity} />
        <b>{e.what}</b>
        {f.ruleStatus !== "ACTIVE" ? <span className="rounded-full border px-2 py-0.5 text-[10px] font-bold">Règle non validée</span> : null}
        {f.subsumedBy ? <span className="text-[10px] text-[var(--muted)]">couverte par {f.subsumedBy.rule}</span> : null}
      </div>
      <p className="mt-1">{e.action}</p>
      <p className="mt-1 text-[var(--muted)]">Pourquoi : {e.why}</p>
      {e.data.length ? <p className="mt-1 text-[var(--muted)]">Données : {e.data.join(" · ")}</p> : null}
      {e.missing.length ? <p className="mt-1">Manque : {e.missing.join(", ")}</p> : null}
      <p className="mt-1 text-[var(--muted)]">{e.uncertainty} {e.confirmation}</p>
      <p className="mt-1 text-[var(--muted)]">Règle {e.rule} — {e.sources.join(" ; ")}</p>
      {e.academic ? (
        <div className="mt-2 border-t pt-2 text-[11px]">
          {e.academic.evidence.map((x) => <p key={x}>{x}</p>)}
          {e.academic.quotes.map((x) => <p key={x} className="italic">{x}</p>)}
          {e.academic.thresholds.length ? <p>Seuils : {e.academic.thresholds.join(" ; ")}</p> : null}
          {e.academic.limitations.map((x) => <p key={x}>Limite : {x}</p>)}
        </div>
      ) : null}
    </li>
  );
}

type EtatAccuse = { etat: "envoi" } | { etat: "ok"; le: string } | { etat: "erreur"; message: string };

/**
 * Accusé de lecture d'une alerte critique : le serveur réévalue le dossier ENREGISTRÉ (journalisé) ; l'accusé n'est
 * accepté que si la même alerte y figure. Un brouillon non enregistré ne peut donc pas être « acquitté ».
 */
async function accuserLecture(patientId: string, alerte: SafetyAlert): Promise<EtatAccuse> {
  const ev = await fetch("/api/rules/evaluate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ patientId }) });
  const evJson = await ev.json().catch(() => ({}));
  if (!ev.ok) return { etat: "erreur", message: ev.status === 404 ? "Dossier non enregistré : enregistrez-le puis réessayez." : "Évaluation impossible, réessayez." };
  if (!evJson.journalised) return { etat: "erreur", message: "Journal indisponible : accusé non enregistré." };
  const present = (evJson.result?.safety?.alerts ?? []).some((a: SafetyAlert) => a.key === alerte.key);
  if (!present) return { etat: "erreur", message: "Cette alerte n'apparaît pas dans le dossier enregistré : enregistrez vos modifications puis réessayez." };
  const r = await fetch("/api/rules/acknowledge", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ evaluationId: evJson.result.evaluationId, alertKey: alerte.key }) });
  const j = await r.json().catch(() => ({}));
  return r.ok ? { etat: "ok", le: j.acknowledgment?.at ?? new Date().toISOString() } : { etat: "erreur", message: "Accusé non enregistré, réessayez." };
}

function BoutonAccuse({ patientId, alerte }: { patientId: string; alerte: SafetyAlert }) {
  const [etat, setEtat] = useState<EtatAccuse | null>(null);
  if (etat?.etat === "ok") return <p className="mt-1 text-[11px] font-bold">Lecture accusée le {new Date(etat.le).toLocaleString("fr-FR")}.</p>;
  return (
    <div className="mt-1">
      <button type="button" disabled={etat?.etat === "envoi"} className="rounded-lg border px-2 py-1 text-[11px] font-bold disabled:opacity-50"
        onClick={async () => {
          setEtat({ etat: "envoi" });
          try { setEtat(await accuserLecture(patientId, alerte)); } catch { setEtat({ etat: "erreur", message: "Serveur injoignable." }); }
        }}>
        {etat?.etat === "envoi" ? "Enregistrement…" : "Accuser réception"}
      </button>
      {etat?.etat === "erreur" ? <p className="mt-1 text-[11px]">{etat.message}</p> : null}
    </div>
  );
}

/**
 * Règles cliniques (moteur déterministe, `lib/rules`) évaluées sur le dossier en cours. Les règles non actives sont
 * affichées comme telles : elles ne constituent pas des recommandations tant que le relecteur ne les a pas validées.
 */
/**
 * `secours` : le moteur clinique Python ne répond pas, ces règles le remplacent provisoirement (titre explicite).
 * Sans `secours` : moteur Python non configuré ou affichage coupé, ces règles sont la source normale.
 */
export function ReglesCliniques({ draft, secours = false }: { draft: PatientSnapshot; secours?: boolean }) {
  const [academique, setAcademique] = useState(false);
  const res = useMemo(() => {
    try {
      return evaluateRules(buildFactSnapshot(draft), getRuleRegistry());
    } catch (e) {
      console.error("[règles]", e);
      return null;
    }
  }, [draft]);
  if (!res) return <p className="text-xs">Le moteur de règles n’a pas pu évaluer ce dossier.</p>;
  const nbRevue = res.underReview.length;
  return (
    <Section id="regles-cliniques" titre={secours ? "Règles cliniques (moteur de secours)" : "Règles cliniques"} icone={ScrollText} meta={`${res.findings.length} validée(s) · ${nbRevue} en revue`}
      bulle="Règles déterministes, chacune adossée à une recommandation vérifiée du RAG. Une donnée absente n'est jamais considérée comme normale.">
      <label className="mb-2 flex items-center gap-2 text-[11px]">
        <input type="checkbox" checked={academique} onChange={(e) => setAcademique(e.target.checked)} /> Mode académique (preuves et extraits)
      </label>
      {res.safety.alerts.length ? (
        <div className="mb-3">
          <h4 className="mb-1 flex items-center gap-1 text-xs font-bold"><ShieldAlert className="h-3.5 w-3.5" aria-hidden />Alertes de sécurité</h4>
          <ul className="space-y-1">
            {res.safety.alerts.map((a) => (
              <li key={a.key} className="rounded-lg border p-2 text-xs">
                <Badge s={a.severity} /> <b>{a.title}</b>{a.unvalidatedRule ? " (règle non validée)" : ""}
                <p className="mt-1 text-[var(--muted)]">{a.explanation}</p>
                {a.requiresAcknowledgment && draft.id ? <BoutonAccuse patientId={draft.id} alerte={a} /> : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {res.findings.length ? <ul className="space-y-2">{res.findings.map((f) => <Constatation key={f.ruleId} f={f} academique={academique} />)}</ul>
        : <p className="text-xs text-[var(--muted)]">Aucune recommandation issue d’une règle validée.</p>}
      {nbRevue ? (
        <details className="mt-3">
          <summary className="cursor-pointer text-xs font-bold">Règles en revue, non validées ({nbRevue})</summary>
          <ul className="mt-2 space-y-2">{res.underReview.map((f) => <Constatation key={f.ruleId} f={f} academique={academique} />)}</ul>
        </details>
      ) : null}
      {res.missingData.length ? (
        <p className="mt-3 text-[11px] text-[var(--muted)]">
          Données manquantes pour conclure (jamais considérées comme normales) : {res.missingData.map((m) => FACT_CATALOG[m.fact.split(".")[0]!]?.label ?? m.fact).filter((v, i, a) => a.indexOf(v) === i).join(", ")}.
        </p>
      ) : null}
      {res.dataIssues.length ? (
        <div className="mt-3">
          <h4 className="mb-1 flex items-center gap-1 text-xs font-bold"><TriangleExclamationPoint className="h-3.5 w-3.5" aria-hidden />Données à vérifier</h4>
          <ul className="list-disc pl-4 text-xs">{res.dataIssues.map((i) => <li key={i.id}>{i.message}{i.proposedCorrection ? ` Lecture proposée : ${i.proposedCorrection}.` : ""}</li>)}</ul>
        </div>
      ) : null}
      {res.conflicts.filter((c) => c.escalateToPhysician).length ? (
        <div className="mt-3">
          <h4 className="mb-1 text-xs font-bold">Conflits à arbitrer</h4>
          <ul className="list-disc pl-4 text-xs">{res.conflicts.filter((c) => c.escalateToPhysician).map((c) => <li key={c.id}>{c.description} ({c.resolution.justification})</li>)}</ul>
        </div>
      ) : null}
      <p className="mt-3 text-[10px] text-[var(--muted)]">{res.disclaimer} Instantané {res.snapshotId} au {res.asOf} · {res.engineVersion} · {res.catalogVersion}</p>
    </Section>
  );
}
