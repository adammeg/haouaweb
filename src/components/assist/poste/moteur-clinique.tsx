"use client";

import { useState } from "react";
import { Cpu, ShieldAlert, TriangleExclamationPoint } from "lucide-react";
import type { PatientSnapshot } from "@/types/domain";
import type { AlerteVue, CitationVue, RecommandationVue } from "@/lib/moteur/affichage";
import { Section } from "./primitives";
import type { EtatMoteur } from "./use-evaluation-moteur";

const COULEUR: Record<string, string> = {
  critical: "bg-[var(--danger-fond,#fde8e8)] text-[var(--danger-texte,#9b1c1c)]",
  high: "bg-[var(--alerte-fond,#fff1e0)] text-[var(--alerte-texte,#8a4b00)]",
  moderate: "bg-[var(--gold-surface)] text-[var(--gold-dark)]",
  low: "bg-[var(--teal-pale)] text-[var(--accent-texte)]",
};
const LIBELLE: Record<string, string> = { critical: "Critique", high: "Élevée", moderate: "Modérée", low: "Faible" };

function Citations({ c, academique }: { c: CitationVue[]; academique: boolean }) {
  if (!c.length) return null;
  return (
    <div className="mt-1 text-[11px] text-[var(--muted)]">
      Sources : {c.map((x) => `${x.societe || x.ref}${x.page ? `, ${x.page}` : ""}`).join(" ; ")}
      {academique ? (
        <div className="mt-1 space-y-1 border-t pt-1">
          {c.map((x) => (
            <p key={x.ref}>
              <b>{x.ref}</b> — {x.document}{x.force ? ` · force : ${x.force}` : ""}{x.niveau ? ` · niveau : ${x.niveau}` : ""}
              <span className="block italic">« {x.extrait} »</span>
            </p>
          ))}
        </div>
      ) : null}
    </div>
  );
}

type EtatAccuse = { etat: "envoi" } | { etat: "ok"; le: string } | { etat: "erreur"; message: string };

function BoutonAccuse({ patientId, alerte }: { patientId: string; alerte: AlerteVue }) {
  const [etat, setEtat] = useState<EtatAccuse | null>(null);
  if (etat?.etat === "ok") return <p className="mt-1 text-[11px] font-bold">Lecture accusée le {new Date(etat.le).toLocaleString("fr-FR")}.</p>;
  return (
    <div className="mt-1">
      <button type="button" disabled={etat?.etat === "envoi"} className="rounded-lg border px-2 py-1 text-[11px] font-bold disabled:opacity-50"
        onClick={async () => {
          setEtat({ etat: "envoi" });
          try {
            const r = await fetch("/api/moteur/acknowledge", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ patientId, alertId: alerte.id }) });
            const j = await r.json().catch(() => ({}));
            setEtat(r.ok ? { etat: "ok", le: j.accuse?.at ?? new Date().toISOString() }
              : { etat: "erreur", message: r.status === 409 ? "Cette alerte n'apparaît pas dans le dossier enregistré : enregistrez vos modifications puis réessayez." : r.status === 404 ? "Dossier non enregistré : enregistrez-le puis réessayez." : "Accusé non enregistré, réessayez." });
          } catch {
            setEtat({ etat: "erreur", message: "Serveur injoignable." });
          }
        }}>
        {etat?.etat === "envoi" ? "Enregistrement…" : "Accuser réception"}
      </button>
      {etat?.etat === "erreur" ? <p className="mt-1 text-[11px]">{etat.message}</p> : null}
    </div>
  );
}

function Reco({ r, academique }: { r: RecommandationVue; academique: boolean }) {
  return (
    <li className="rounded-xl border border-[var(--border)] p-3 text-xs">
      <b>{r.titre}</b>{r.suspendue ? <span className="ml-2 rounded-full border px-2 py-0.5 text-[10px] font-bold">Suspendue : contre-indications à vérifier</span> : null}
      <p className="mt-1">{r.message}</p>
      <p className="mt-1 text-[10px] text-[var(--muted)]">Règle {r.regle}</p>
      <Citations c={r.citations} academique={academique} />
    </li>
  );
}

/**
 * Moteur clinique Python (phase 4, interrupteur HAWAEMD_ENGINE_DISPLAY). Évalue le brouillon en cours ; une panne est
 * annoncée (les règles TypeScript restent alors affichées en repli dans la section « Règles cliniques »).
 */
export function MoteurClinique({ draft, etat }: { draft: PatientSnapshot; etat: EtatMoteur }) {
  const [academique, setAcademique] = useState(false);
  if (etat.statut === "inactif") return null;
  if (etat.statut === "chargement") {
    return <Section id="moteur-clinique" titre="Moteur clinique" icone={Cpu} meta="évaluation…"><p className="text-xs text-[var(--muted)]">Évaluation du dossier en cours…</p></Section>;
  }
  if (etat.statut === "indisponible") {
    return (
      <Section id="moteur-clinique" titre="Moteur clinique" icone={Cpu} meta="indisponible">
        <p className="rounded-lg border p-2 text-xs font-bold" role="alert">
          Moteur clinique indisponible ({etat.erreur}) : ses alertes ne sont pas calculées. Les règles cliniques ci-dessous restent affichées ; vérifier
          manuellement les signes d&apos;urgence.
        </p>
      </Section>
    );
  }
  const { vue, anomalies } = etat;
  return (
    <Section id="moteur-clinique" titre="Moteur clinique" icone={Cpu}
      meta={`${vue.alertes.length} alerte(s) · ${vue.recommandations.length + vue.criteres.length} recommandation(s)`}
      bulle="Règles et scores déterministes du moteur clinique, chacun ancré mot pour mot dans une recommandation vérifiée et signé par le relecteur clinique. Une donnée absente n'est jamais considérée comme normale.">
      <label className="mb-2 flex items-center gap-2 text-[11px]">
        <input type="checkbox" checked={academique} onChange={(e) => setAcademique(e.target.checked)} /> Mode académique (extraits, force, niveau de preuve)
      </label>
      {etat.source === "brouillon" ? <p className="mb-2 text-[10px] text-[var(--muted)]">Évalué sur le dossier en cours de saisie ; l&apos;accusé de lecture porte sur le dossier enregistré.</p> : null}
      {vue.alertes.length ? (
        <div className="mb-3">
          <h4 className="mb-1 flex items-center gap-1 text-xs font-bold"><ShieldAlert className="h-3.5 w-3.5" aria-hidden />Urgences et alertes</h4>
          <ul className="space-y-1">
            {vue.alertes.map((a) => (
              <li key={a.id} className="rounded-lg border p-2 text-xs">
                <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${COULEUR[a.gravite] ?? ""}`}>{a.type === "urgence" ? "Urgence" : LIBELLE[a.gravite] ?? a.gravite}</span>{" "}
                <b>{a.titre}</b>{a.aConfirmer ? " (population à confirmer)" : ""}
                <p className="mt-1">{a.message}</p>
                <Citations c={a.citations} academique={academique} />
                {(a.gravite === "critical" || a.type === "urgence") && draft.id ? <BoutonAccuse patientId={draft.id} alerte={a} /> : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {anomalies.length ? (
        <div className="mb-3">
          <h4 className="mb-1 flex items-center gap-1 text-xs font-bold"><TriangleExclamationPoint className="h-3.5 w-3.5" aria-hidden />Données à vérifier</h4>
          <ul className="list-disc pl-4 text-xs">{anomalies.map((m) => <li key={m}>{m}</li>)}</ul>
        </div>
      ) : null}
      {vue.criteres.length ? <><h4 className="mb-1 text-xs font-bold">Critères diagnostiques atteints</h4><ul className="mb-3 space-y-2">{vue.criteres.map((r) => <Reco key={r.regle} r={r} academique={academique} />)}</ul></> : null}
      {vue.recommandations.length ? <ul className="space-y-2">{vue.recommandations.map((r) => <Reco key={r.regle} r={r} academique={academique} />)}</ul>
        : <p className="text-xs text-[var(--muted)]">Aucune recommandation déclenchée sur les données disponibles.</p>}
      {vue.scores.length ? (
        <div className="mt-3 text-xs">
          <h4 className="mb-1 font-bold">Scores</h4>
          <ul className="space-y-1">
            {vue.scores.map((s) => (
              <li key={s.id} className="rounded-lg border p-2">
                <b>{s.nom}</b> <span className="text-[10px] text-[var(--muted)]">({s.statut})</span>
                <p className="mt-0.5">{s.resultat}</p>
                {academique && s.sources.length ? <p className="mt-0.5 text-[10px] text-[var(--muted)]">Sources : {s.sources.join(" ; ")}</p> : null}
              </li>
            ))}
          </ul>
          {vue.scores.some((s) => s.doublonAssist) ? (
            <p className="mt-1 text-[10px] text-[var(--muted)]">Ces scores remplacent ceux d&apos;Hawae Assist portant le même nom (une seule version affichée).</p>
          ) : null}
        </div>
      ) : null}
      {vue.differentiel.length ? (
        <div className="mt-3 text-xs">
          <h4 className="mb-1 font-bold">Diagnostic différentiel</h4>
          {vue.differentiel.map((d) => <p key={d.presentation}><b>{d.presentation}</b> : {d.hypotheses.join(" ; ")}</p>)}
        </div>
      ) : null}
      {vue.contradictions.length ? <div className="mt-3 text-xs"><h4 className="mb-1 font-bold">Contradictions à arbitrer</h4><ul className="list-disc pl-4">{vue.contradictions.map((c) => <li key={c}>{c}</li>)}</ul></div> : null}
      {vue.manquantes.length ? (
        <p className="mt-3 text-[11px] text-[var(--muted)]">Données obligatoires manquantes (jamais considérées comme normales) : {vue.manquantes.map((m) => m.libelle).join(", ")}.</p>
      ) : null}
      {vue.abstentions.length ? <p className="mt-2 text-[11px] text-[var(--muted)]">Abstentions : {vue.abstentions.join(" ; ")}.</p> : null}
      <p className="mt-3 text-[10px] text-[var(--muted)]">{vue.avertissement} Moteur {vue.moteur.version} · jeu de règles {vue.moteur.jeuDeRegles} ({vue.moteur.mode}) · {vue.dateReference}</p>
    </Section>
  );
}
