"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { nanoid } from "nanoid";
import type { HawaeIaExchange, PatientSnapshot } from "@/types/domain";
import {
  profileFromSnapshot,
  runAssist,
  type AssistRunResult,
} from "@/lib/assist";
import { construirePresentation, exporterTexte, type MetaAnalyse } from "@/lib/assist/presentation";
import { AiLearningFeedback } from "./ai-learning-feedback";
import {
  buildDossierContextForIa,
  stableClinicalDataKey,
} from "@/lib/ia/build-dossier-context";
import { preparePatientAiRequest, isCurrentAiRequest } from "@/lib/ia/patient-request-client";
import { useHawaeStore } from "@/stores/hawae-store";
import type { ClinicalAiAnalysis } from "@/lib/ia/clinical-analysis-schema";
import { BookOpen, Download, History, LoaderCircle, MessageSquareText, Sparkles, Square, TriangleExclamationPoint } from "lucide-react";
import { allerA, BoutonCopier, Section } from "@/components/assist/poste/primitives";
import { VueClinique } from "@/components/assist/poste/vue-clinique";
import { VueAcademique } from "@/components/assist/poste/vue-academique";
import { useExtraits } from "@/components/assist/poste/references";
import { SelecteurMode, useModeAssist } from "@/components/assist/poste/mode-switch";
import { MoteurClinique } from "@/components/assist/poste/moteur-clinique";
import { ReglesCliniques } from "@/components/assist/poste/regles-cliniques";
import { retirerDoublonsMoteur } from "@/lib/assist/sans-doublons";
import { useEvaluationMoteur } from "@/components/assist/poste/use-evaluation-moteur";

/* ── Progression déterministe ── */
const PROGRESS: Record<string, number> = {
  idle: 0,
  scores: 15,
  context: 20,
};

/** Texte de statut affiché sous la barre selon la phase */
const STEP_LABELS: Record<string, string> = {
  scores: "Calcul des scores cliniques…",
  context: "Construction du dossier synthétique…",
  llm: "Analyse par l'assistant Hawae…",
};

async function consumeIaResponse(
  res: Response,
  onProgress?: (bytes: number) => void,
): Promise<string> {
  const ct = res.headers.get("content-type") ?? "";
  if (res.status === 401) throw new Error("Session expirée. Reconnectez-vous.");
  if (res.status === 429) {
    const data = (await res.json().catch(() => ({}))) as { error?: string };
    throw new Error(data.error || "Trop de requêtes. Patientez un instant.");
  }
  if (!res.ok) {
    const data = (await res.json().catch(() => ({}))) as {
      error?: string;
      detail?: string;
    };
    const msg = [data.error, data.detail].filter(Boolean).join(" — ");
    throw new Error(msg || res.statusText);
  }
  if (ct.includes("application/json")) {
    const data = (await res.json()) as { reply?: string };
    const t = data.reply ?? "";
    onProgress?.(t.length);
    return t;
  }
  const reader = res.body?.getReader();
  if (!reader) throw new Error("Réponse vide du serveur.");
  const dec = new TextDecoder();
  let acc = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = dec.decode(value, { stream: true });
    acc += text;
    onProgress?.(acc.length);
  }
  return acc;
}

const sourceRegles = (v: string | null | undefined): "python" | "typescript" | undefined => (v === "python" || v === "typescript" ? v : undefined);

function generationMeta(res: Response) {
  return {
    provider: res.headers.get("X-Hawae-AI-Provider") ?? undefined,
    model: res.headers.get("X-Hawae-AI-Model") ?? undefined,
    promptVersion: res.headers.get("X-Hawae-Prompt-Version") ?? undefined,
    revision: res.headers.get("X-Hawae-Patient-Revision") ?? undefined,
    cacheVersion: res.headers.get("X-Hawae-Cache-Version") ?? undefined,
    rulesSource: sourceRegles(res.headers.get("X-Hawae-Rules-Source")),
    learningGenerationId: res.headers.get("X-Hawae-Learning-Generation") || undefined,
  };
}

async function consumeDiagnosticResponse(res: Response): Promise<{
  reply: string;
  analysis: ClinicalAiAnalysis;
  meta: { provider?: string; model?: string; promptVersion?: string; revision?: string; cacheVersion?: string; rulesSource?: "python" | "typescript"; evidenceIds?: string[]; learningGenerationId?: string; learningCaseIds?: string[]; learningVersion?: string };
}> {
  const data = (await res.json().catch(() => ({}))) as {
    reply?: string;
    analysis?: ClinicalAiAnalysis;
    error?: string;
    detail?: string;
    meta?: { provider?: string; model?: string; promptVersion?: string; revision?: string; cacheVersion?: string; rulesSource?: string; evidenceIds?: string[]; learningGenerationId?: string; learningCaseIds?: string[]; learningVersion?: string };
  };
  if (!res.ok) {
    throw new Error([data.error, data.detail].filter(Boolean).join(" — ") || res.statusText);
  }
  if (!data.reply || !data.analysis) throw new Error("Analyse clinique structurée absente.");
  return { reply: data.reply, analysis: data.analysis, meta: { ...(data.meta ?? {}), rulesSource: sourceRegles(data.meta?.rulesSource) } };
}

function appendIaToDraft(
  patchDraft: (p: Partial<PatientSnapshot>) => void,
  entry: Omit<HawaeIaExchange, "id"> & { id?: string },
  expected: { patientId: string; key: string },
) {
  const st = useHawaeStore.getState();
  const d = st.draft;
  if (!d?.id || !isCurrentAiRequest(expected.patientId, expected.key)) return;
  const row: HawaeIaExchange = {
    ...entry,
    id: entry.id ?? `ia_${nanoid(12)}`,
  };
  patchDraft({
    hawaeIaHistory: [...(d.hawaeIaHistory ?? []), row].slice(-60),
  });
}

/** Analyse structurée relue depuis l'historique du dossier (lecture seule, aucun appel). */
function lireAnalyse(entry: HawaeIaExchange): { analysis: ClinicalAiAnalysis; meta: MetaAnalyse } | null {
  if (!entry.structuredAnalysisJson) return null;
  try {
    const analysis = JSON.parse(entry.structuredAnalysisJson) as ClinicalAiAnalysis;
    if (analysis?.schemaVersion !== "clinical-analysis-v1") return null;
    return {
      analysis,
      meta: {
        at: entry.at,
        provider: entry.provider,
        model: entry.model,
        promptVersion: entry.promptVersion,
        revision: entry.revision,
        evidenceIds: entry.evidenceIds,
        learningVersion: entry.learningVersion,
        contextKeyAtGeneration: entry.contextKeyAtGeneration,
      },
    };
  } catch {
    return null;
  }
}

function telecharger(nom: string, texte: string) {
  const url = URL.createObjectURL(new Blob([texte], { type: "text/plain;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = nom;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function HawaeUnifiedPanel({
  draft,
}: {
  draft: PatientSnapshot | null;
}) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const dataKey = draft ? stableClinicalDataKey(draft) : "";
  const reviewableHistory = [...(draft?.hawaeIaHistory ?? [])].reverse();
  const lastReviewableDiagnostic = reviewableHistory.find((entry) => entry.mode === "diagnostic" && entry.learningGenerationId && entry.revision);
  const lastReviewableQuestion = reviewableHistory.find((entry) => entry.mode === "question" && entry.learningGenerationId && entry.revision);

  /* ── Scores engine (client-side) ── */
  const profil = useMemo(() => (draft ? profileFromSnapshot(draft) : null), [draft]);
  const moteurClinique = useEvaluationMoteur(draft);
  const scoresResult = useMemo<AssistRunResult | null>(() => (profil ? runAssist(profil) : null), [profil]);
  // Phase 6 : un score évalué par le moteur clinique Python n'est plus affiché une seconde fois par Assist.
  const scoresAffiches = useMemo(
    () => (moteurClinique.statut === "ok" ? retirerDoublonsMoteur(scoresResult, moteurClinique.vue.scores.flatMap((s) => (s.doublonAssist ? [s.doublonAssist] : []))) : scoresResult),
    [scoresResult, moteurClinique],
  );

  /* ── Mode d'affichage : préférence du profil utilisateur, synchronisée (champ additif modeAssist) ── */
  const [mode, changerMode] = useModeAssist();

  /* ── LLM diagnostic ── */
  const [diagnosticText, setDiagnosticText] = useState("");
  const [structuredAnalysis, setStructuredAnalysis] = useState<ClinicalAiAnalysis | null>(null);
  const [analysisMeta, setAnalysisMeta] = useState<MetaAnalyse | null>(null);
  /** Analyse de l'historique affichée à la demande (lecture seule). */
  const [histoId, setHistoId] = useState<string | null>(null);
  const [diagLoading, setDiagLoading] = useState(false);
  const [diagErr, setDiagErr] = useState<string | null>(null);
  const abortDiagRef = useRef<AbortController | null>(null);
  const diagRunIdRef = useRef(0);

  /* ── Suivi LLM (questions) ── */
  const [q, setQ] = useState("");
  const [followUpText, setFollowUpText] = useState("");
  const [followLoading, setFollowLoading] = useState(false);
  const [followErr, setFollowErr] = useState<string | null>(null);
  const abortFollowRef = useRef<AbortController | null>(null);

  /* ── Progression ── */
  const [, setProgress] = useState(0);
  const [ragCount, setRagCount] = useState<number | null>(null);
  const [phase, setPhase] = useState<
    "idle" | "scores" | "context" | "llm" | "done"
  >("idle");

  /**
   * Phase 1 : lancer les scores cliniques (client-side)
   * Phase 2 : déclencher le LLM (serveur)
   */
  const runFullAnalysis = useCallback(() => {
    if (!draft?.id) return;
    abortDiagRef.current?.abort();

    const runId = ++diagRunIdRef.current;
    const ac = new AbortController();
    abortDiagRef.current = ac;

    // Phase 1 : scores cliniques (client-side, synchrone)
    setDiagLoading(true);
    setPhase("scores");
    setProgress(PROGRESS.scores);
    setDiagErr(null);
    setDiagnosticText("");
    setStructuredAnalysis(null);
    setAnalysisMeta(null);
    setHistoId(null);

    const profile = profileFromSnapshot(draft);
    const sr = runAssist(profile);
    patchDraft({
      hawaeAssistResultJson: JSON.stringify(sr),
      hawaeAssistAt: new Date().toISOString(),
    });

    // Phase 2 : contexte (très rapide, synchrone)
    setPhase("context");
    setProgress(PROGRESS.context);

    // Phase 3 : LLM
    setPhase("llm");
    setDiagLoading(true);

    void (async () => {
      if (runId !== diagRunIdRef.current) return;
      try {
        const request = await preparePatientAiRequest(draft.id, ac.signal);
        const res = await fetch("/api/ia", {
          method: "POST",
          signal: ac.signal,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: "diagnostic",
            patientId: request.patientId,
            expectedRevision: request.expectedRevision,
            stream: false,
          }),
        });
        const result = await consumeDiagnosticResponse(res);
        if (runId !== diagRunIdRef.current || ac.signal.aborted || !isCurrentAiRequest(request.patientId, request.key)) return;
        if (result.meta.revision !== request.expectedRevision) throw new Error("La réponse ne correspond pas à la révision demandée. Relancez l'analyse.");
        setRagCount(result.meta.evidenceIds?.length ?? 0);
        const final = result.reply;
        const meta = result.meta;
        setDiagnosticText(final);
        setStructuredAnalysis(result.analysis);
        setAnalysisMeta({ ...meta, at: new Date().toISOString(), contextKeyAtGeneration: request.key });
        setProgress(100);
        appendIaToDraft(patchDraft, {
          mode: "diagnostic",
          reply: final,
          contextKeyAtGeneration: request.key,
          at: new Date().toISOString(),
          ...meta,
          structuredAnalysisJson: JSON.stringify(result.analysis),
        }, request);
        setPhase("done");
      } catch (e) {
        if (ac.signal.aborted || runId !== diagRunIdRef.current) return;
        setDiagErr(e instanceof Error ? e.message : "Erreur");
        setPhase("done");
        setProgress(100);
      } finally {
        if (runId === diagRunIdRef.current) setDiagLoading(false);
      }
    })();
  }, [draft, patchDraft]);

  /* Déclenchement automatique à l'ouverture */
  useEffect(() => {
    if (!draft?.id) return;
    const profile = profileFromSnapshot(draft);
    const result = runAssist(profile);
    patchDraft({
      hawaeAssistResultJson: JSON.stringify(result),
      hawaeAssistAt: new Date().toISOString(),
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataKey]);

  useEffect(() => {
    setDiagnosticText(""); setStructuredAnalysis(null); setAnalysisMeta(null); setHistoId(null); setFollowUpText("");
    setDiagErr(null); setFollowErr(null); setDiagLoading(false); setFollowLoading(false);
    setPhase("idle"); setProgress(0); setRagCount(null);
    return () => {
      abortDiagRef.current?.abort();
      abortFollowRef.current?.abort();
    };
  }, [dataKey]);

  /* ── Q&R ── */
  const runFollowUp = useCallback(async () => {
    if (!draft || !q.trim()) return;
    setFollowLoading(true);
    setFollowErr(null);
    setFollowUpText("");
    abortFollowRef.current?.abort();
    const ac = new AbortController();
    abortFollowRef.current = ac;
    const qTrim = q.trim();
    try {
      const request = await preparePatientAiRequest(draft.id, ac.signal);
      const res = await fetch("/api/ia", {
        method: "POST",
        signal: ac.signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode: "question",
          question: qTrim,
          patientId: request.patientId,
          expectedRevision: request.expectedRevision,
        }),
      });
      const meta = generationMeta(res);
      const final = await consumeIaResponse(res);
      if (ac.signal.aborted || !isCurrentAiRequest(request.patientId, request.key)) return;
      if (meta.revision !== request.expectedRevision) throw new Error("La réponse ne correspond pas à la révision demandée. Relancez la question.");
      setFollowUpText(final);
      appendIaToDraft(patchDraft, {
        mode: "question",
        question: qTrim,
        reply: final,
        contextKeyAtGeneration: request.key,
        at: new Date().toISOString(),
        ...meta,
      }, request);
    } catch (e) {
      if (ac.signal.aborted || abortFollowRef.current !== ac) return;
      setFollowErr(e instanceof Error ? e.message : "Erreur");
    } finally {
      if (abortFollowRef.current === ac) { abortFollowRef.current = null; setFollowLoading(false); }
    }
  }, [draft, q, patchDraft]);

  const isWorking = (phase !== "idle" && phase !== "done") || diagLoading;
  const progressLabel =
    phase === "llm"
      ? "Analyse par l'assistant Hawae…"
      : STEP_LABELS[phase] ?? "Analyse en cours…";

  /* ── Analyses enregistrées dans le dossier (les plus récentes d'abord) ── */
  const historiqueDiag = useMemo(
    () => [...(draft?.hawaeIaHistory ?? [])].filter((e) => e.mode === "diagnostic" && e.structuredAnalysisJson).reverse(),
    [draft?.hawaeIaHistory],
  );
  const analyseAffichee = useMemo(() => {
    if (histoId) {
      const e = historiqueDiag.find((x) => x.id === histoId);
      return e ? lireAnalyse(e) : null;
    }
    if (structuredAnalysis) return { analysis: structuredAnalysis, meta: analysisMeta ?? {} };
    if (diagLoading) return null;
    // Réaffichage sans appel : dernière analyse générée sur cette même version du dossier ET avec le même moteur de règles
    // (une analyse faite avec le moteur TypeScript n'est pas réaffichée quand le moteur Python est actif, et inversement ;
    // tant que l'évaluation du moteur n'est pas connue, rien n'est réaffiché).
    const sourceActive = moteurClinique.statut === "ok" ? "python"
      : moteurClinique.statut === "inactif" || moteurClinique.statut === "indisponible" ? "typescript" : null;
    const recente = sourceActive ? historiqueDiag.find((e) => e.contextKeyAtGeneration === dataKey && e.rulesSource === sourceActive) : undefined;
    return recente ? lireAnalyse(recente) : null;
  }, [histoId, historiqueDiag, structuredAnalysis, analysisMeta, diagLoading, dataKey, moteurClinique.statut]);
  const analyseRestauree = !histoId && !structuredAnalysis && !!analyseAffichee;

  /* Modèle de présentation unique : les deux modes le lisent ; changer de mode ne le recalcule pas. */
  const presentation = useMemo(
    () => construirePresentation({ profil, scores: scoresAffiches, analyse: analyseAffichee, cleDossier: dataKey }),
    [profil, scoresAffiches, analyseAffichee, dataKey],
  );
  const refs = useExtraits(presentation.citationIds, mode === "academique");
  const texteExport = useMemo(
    () => exporterTexte(presentation, mode, [...refs.extraits.values()]),
    [presentation, mode, refs.extraits],
  );

  /* « Voir le raisonnement scientifique » : bascule en mode Académique puis va à la section. */
  const [cible, setCible] = useState<string | null>(null);
  useEffect(() => {
    if (!cible || mode !== "academique") return;
    const id = requestAnimationFrame(() => allerA(cible));
    setCible(null);
    return () => cancelAnimationFrame(id);
  }, [cible, mode]);

  const dateCourte = (iso?: string) => (iso ? new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" }) : "");
  const etatAnalyse = { chargement: diagLoading, erreur: diagErr };

  return (
    <div className="ap">
      <header className="ap-head">
        <div>
          <h2>Hawae Assist</h2>
          <p>
            {mode === "clinique"
              ? "L'essentiel pour décider pendant la consultation."
              : "Raisonnement, preuves et traçabilité de la même analyse."}
          </p>
        </div>
        <SelecteurMode mode={mode} onChange={changerMode} />
      </header>

      <div className="ap-actions" style={{ justifyContent: "space-between" }}>
        <div className="ap-actions">
          <button type="button" className="ap-btn primaire" disabled={diagLoading || !draft?.id} onClick={runFullAnalysis}>
            {diagLoading ? <LoaderCircle className="ap-tourne" aria-hidden /> : <Sparkles aria-hidden />}
            {diagLoading
              ? phase === "scores"
                ? "Scores cliniques…"
                : phase === "context"
                  ? "Construction du dossier…"
                  : "Analyse IA en cours…"
              : analyseAffichee
                ? "Relancer l'analyse IA"
                : "Lancer l'analyse IA"}
          </button>
          {diagLoading ? (
            <button
              type="button"
              className="ap-btn"
              onClick={() => {
                abortDiagRef.current?.abort();
                setDiagLoading(false);
                setPhase("done");
                setProgress(100);
              }}
            >
              <Square aria-hidden /> Arrêter
            </button>
          ) : null}
          <span className="ap-note" title="Base de connaissances RAG sélectionnée côté serveur selon le dossier">
            <BookOpen className="ds-ico" aria-hidden />{" "}
            {ragCount != null
              ? `${ragCount} extraits sélectionnés`
              : analyseAffichee?.meta.evidenceIds
                ? `${analyseAffichee.meta.evidenceIds.length} extraits sélectionnés`
                : "Références selon le dossier"}
          </span>
        </div>
        <div className="ap-actions">
          <BoutonCopier texte={texteExport} libelle={mode === "clinique" ? "Copier la synthèse clinique" : "Copier le rapport académique"} />
          <button
            type="button"
            className="ap-btn"
            onClick={() => telecharger(`hawae-assist-${mode}-${new Date().toISOString().slice(0, 10)}.txt`, texteExport)}
          >
            <Download aria-hidden /> {mode === "clinique" ? "Exporter la synthèse" : "Exporter le rapport"}
          </button>
        </div>
      </div>

      <p className="ap-avert">
        <TriangleExclamationPoint aria-hidden />
        <span>
          <strong>Analyse externe sur demande.</strong> Le serveur vérifie la révision du dossier et retire les champs
          d&apos;identité ainsi que les identifiants connus des notes. Vérifiez les textes libres avant l&apos;envoi.
        </span>
      </p>

      {isWorking ? (
        <div className="ap-progress" role="status" aria-live="polite">
          <div className="ap-progress-ligne">
            <LoaderCircle aria-hidden /> Hawae analyse le dossier… <span className="ap-note">{progressLabel}</span>
          </div>
          <div className="ap-progress-barre" />
        </div>
      ) : null}

      {diagErr ? (
        <div className="ap-erreur" role="alert">
          <TriangleExclamationPoint aria-hidden />
          <span>
            {diagErr}{" "}
            <button type="button" className="ap-btn lien" onClick={runFullAnalysis}>
              Réessayer
            </button>
          </span>
        </div>
      ) : null}

      {histoId && analyseAffichee ? (
        <p className="ap-avert">
          <History aria-hidden />
          <span>
            Analyse du {dateCourte(analyseAffichee.meta.at)} affichée depuis l&apos;historique, en lecture seule.{" "}
            <button type="button" className="ap-btn lien" onClick={() => setHistoId(null)}>
              Revenir à l&apos;analyse actuelle
            </button>
          </span>
        </p>
      ) : analyseRestauree && !diagLoading ? (
        <p className="ap-note">
          Dernière analyse enregistrée pour cette version du dossier ({dateCourte(analyseAffichee?.meta.at)}), réaffichée sans nouvel appel.
        </p>
      ) : null}

      {diagnosticText && !structuredAnalysis ? (
        <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-[var(--ink)]">{diagnosticText}</pre>
      ) : null}

      {/* Moteur clinique Python (source par défaut) ; moteur TypeScript de secours s'il n'est pas configuré ou ne répond pas. */}
      {draft ? <MoteurClinique draft={draft} etat={moteurClinique} /> : null}
      {draft && (moteurClinique.statut === "inactif" || moteurClinique.statut === "indisponible") ? (
        <ReglesCliniques draft={draft} secours={moteurClinique.statut === "indisponible"} />
      ) : null}

      {mode === "clinique" ? (
        <VueClinique
          key="clinique"
          p={presentation}
          analyse={etatAnalyse}
          onRaisonnement={() => {
            setCible("ap-a-raisonnement");
            changerMode("academique");
          }}
        />
      ) : (
        <VueAcademique key="academique" p={presentation} analyse={etatAnalyse} refs={refs} />
      )}

      {!diagLoading && draft && lastReviewableDiagnostic?.learningGenerationId && lastReviewableDiagnostic.revision ? (
        <div>
          {!analyseAffichee ? (
            <details className="rounded-xl border p-3 text-xs">
              <summary>Dernière analyse à évaluer</summary>
              <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap font-sans">{lastReviewableDiagnostic.reply}</pre>
            </details>
          ) : null}
          <AiLearningFeedback
            key={lastReviewableDiagnostic.learningGenerationId}
            generationId={lastReviewableDiagnostic.learningGenerationId}
            patientId={draft.id}
            revision={lastReviewableDiagnostic.revision}
          />
        </div>
      ) : null}

      <Section id="ap-historique" titre="Historique des analyses" icone={History} ouverte={false} discret meta={historiqueDiag.length}>
        {historiqueDiag.length ? (
          <ul className="ap-histo">
            {historiqueDiag.map((e) => (
              <li key={e.id}>
                <button type="button" aria-pressed={histoId === e.id} onClick={() => setHistoId(histoId === e.id ? null : e.id)}>
                  <span>
                    {dateCourte(e.at)}
                    {e.model ? <span className="ap-note"> · {e.model}</span> : null}
                  </span>
                  <span className={`ap-statut ${e.contextKeyAtGeneration === dataKey ? "ok" : "non"}`}>
                    {e.contextKeyAtGeneration === dataKey ? "Version actuelle du dossier" : "Dossier modifié depuis"}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <p className="ap-vide">Aucune analyse enregistrée dans ce dossier.</p>
        )}
      </Section>

      <Section id="ap-question" titre="Question complémentaire" icone={MessageSquareText} ouverte={false} meta={followUpText ? "Réponse reçue" : undefined}>
        <p className="ap-note">
          Posez une question sur le dossier. Le contexte clinique complet (données + scores) sera envoyé à l&apos;IA.
        </p>
        <label htmlFor="ap-question-texte" className="sr-only">
          Question complémentaire
        </label>
        <textarea
          id="ap-question-texte"
          className="min-h-[90px] w-full rounded-xl border border-[var(--border)] px-3 py-2 text-sm shadow-sm focus:border-[var(--teal)] focus:outline-none focus:ring-1 focus:ring-[var(--teal)]"
          placeholder="Affinez un point clinique, demandez une piste de suivi…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <div className="ap-actions">
          <button type="button" disabled={followLoading || !q.trim()} className="ap-btn primaire" onClick={runFollowUp}>
            {followLoading ? <LoaderCircle className="ap-tourne" aria-hidden /> : null}
            {followLoading ? "Réponse…" : "Envoyer à Hawae"}
          </button>
          {followLoading ? (
            <button
              type="button"
              className="ap-btn"
              onClick={() => {
                abortFollowRef.current?.abort();
                setFollowLoading(false);
              }}
            >
              <Square aria-hidden /> Arrêter
            </button>
          ) : null}
          {!!followUpText.trim() && !followLoading ? <BoutonCopier texte={followUpText} libelle="Copier la réponse" /> : null}
        </div>
        {followErr ? (
          <p className="ap-erreur" role="alert">
            <TriangleExclamationPoint aria-hidden />
            {followErr}
          </p>
        ) : null}
        {followUpText ? (
          <div className="rounded-xl border border-[var(--border)] bg-[var(--surface-raised)] p-4">
            <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-[var(--ink)]">{followUpText}</pre>
          </div>
        ) : null}
        {!followLoading && draft && lastReviewableQuestion?.learningGenerationId && lastReviewableQuestion.revision ? (
          <div>
            {!followUpText ? (
              <details className="rounded-xl border p-3 text-xs">
                <summary>Dernière réponse à évaluer : {lastReviewableQuestion.question}</summary>
                <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap font-sans">{lastReviewableQuestion.reply}</pre>
              </details>
            ) : null}
            <AiLearningFeedback
              key={lastReviewableQuestion.learningGenerationId}
              generationId={lastReviewableQuestion.learningGenerationId}
              patientId={draft.id}
              revision={lastReviewableQuestion.revision}
            />
          </div>
        ) : null}
      </Section>

      <Section id="ap-contexte" titre="Aperçu pseudonymisé du contexte clinique" ouverte={false} discret>
        <p className="ap-note">Le serveur vérifie et reconstruit le dossier avant tout envoi.</p>
        <pre className="max-h-56 overflow-y-auto whitespace-pre-wrap font-sans text-xs leading-relaxed text-[var(--ink-mid)]">
          {draft ? buildDossierContextForIa(draft) || "Aucun champ renseigné." : ""}
        </pre>
      </Section>

      <p className="text-center text-xs text-[var(--muted)]">
        Hawae v2.2 — Aide à la décision uniquement. Ne remplace pas le jugement clinique.
      </p>
    </div>
  );
}
