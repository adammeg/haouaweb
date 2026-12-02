/**
 * Modèle de présentation de Hawae Assist (mode Clinique et mode Académique, 01/12/2026).
 *
 * Fonctions pures : elles réorganisent ce que le moteur de scores et l'analyse IA ont DÉJÀ produit, sans rien recalculer
 * ni rien compléter. Les deux modes lisent le même objet ; changer de mode ne change donc ni un score, ni une alerte, ni
 * une recommandation. Ce qui n'existe pas dans les données (grade, niveau de preuve, validateur indépendant) est
 * présenté comme absent, jamais deviné.
 */
import type { ClinicalAiAnalysis, ClinicalAiCitation, ClinicalConfidence, ClinicalUrgency } from "@/lib/ia/clinical-analysis-schema";
import { ETAT_SOURCES, type SourceRef } from "@/lib/workflow/sources";
import { estAffichable, versSuggestion, VERSION_REFERENTIEL } from "@/lib/workflow/suggestions";
import type { ModeAssist } from "@/types/domain";
import type { AssistProfile, AssistRunResult, Contradiction, RiskLevel, ScoreOutput } from "./types";

export type { ModeAssist };

export const LIBELLE_RISQUE: Record<RiskLevel, string> = {
  low: "Faible",
  intermediate: "Intermédiaire",
  high: "Élevé",
  critical: "Critique",
  unknown: "Non déterminé",
};

export const LIBELLE_CONFIANCE: Record<ClinicalConfidence, string> = {
  strongly_supported: "Fortement étayée",
  plausible: "Plausible",
  must_exclude: "À éliminer",
  insufficient_information: "Informations insuffisantes",
};

export const LIBELLE_URGENCE: Record<ClinicalUrgency, string> = {
  none: "Aucune urgence identifiée",
  routine: "Suivi habituel",
  rapid: "Évaluation rapide",
  immediate: "Évaluation immédiate",
};

const RANG_RISQUE: Record<RiskLevel, number> = { critical: 4, high: 3, intermediate: 2, low: 1, unknown: 0 };
const RANG_URGENCE: Record<ClinicalUrgency, number> = { immediate: 4, rapid: 3, routine: 1, none: 0 };

/* ── Types du modèle ── */

export type SourceScore = {
  etat: "verifiee" | "ecart" | "non_verifiee";
  references: SourceRef[];
  /** Niveau(x) de preuve tels que publiés, seulement s'ils figurent dans la source. */
  niveauPreuve?: string;
  note?: string;
  url?: string;
};

export type ScorePresente = {
  id: string;
  nom: string;
  domaine: string;
  valeur: string;
  risque: RiskLevel;
  interpretation: string;
  confiance: string;
  actions: string[];
  manquants: string[];
  avertissement?: string;
  source: SourceScore;
  /** Seuils utilisés par le calcul, quand le score les expose. */
  seuils: { id: string; valeur: number; unite: string }[];
};

export type AlerteMedicale = {
  id: string;
  origine: "moteur" | "ia";
  titre: string;
  detail: string;
  /** Libellé d'origine, non converti : niveau de risque du score ou urgence déclarée par le modèle. */
  niveauLibelle: string;
  rang: number;
  source?: SourceScore;
  citations: string[];
};

export type Recommandation = {
  id: string;
  texte: string;
  origine: "score" | "ia_examen" | "ia_suivi";
  /** Score d'où vient l'action, ou rubrique de l'analyse IA. */
  contexte: string;
  rang: number;
  source?: SourceScore;
};

export type HypothesePresentee = {
  libelle: string;
  confiance: ClinicalConfidence;
  confianceLibelle: string;
  pour: string[];
  contre: string[];
  citations: string[];
};

export type MetaAnalyse = {
  at?: string;
  provider?: string;
  model?: string;
  promptVersion?: string;
  revision?: string;
  evidenceIds?: string[];
  learningVersion?: string;
  contextKeyAtGeneration?: string;
};

export type ApercuPatiente = {
  age: number | null;
  imc: number | null;
  enceinte: boolean;
  semaines: number | null;
  gestite: number | null;
  parite: number | null;
  cesariennes: number | null;
  contextes: string[];
};

export type PresentationAssist = {
  apercu: ApercuPatiente | null;
  risque: {
    niveau: RiskLevel;
    resume: string;
    nbScores: number;
    nbAlertes: number;
    nbQuestions: number;
    exploitables: number | null;
    incompletes: number | null;
    domaines: { domaine: string; niveau: RiskLevel }[];
  } | null;
  alertes: AlerteMedicale[];
  scores: ScorePresente[];
  contradictions: Contradiction[];
  donneesManquantes: { texte: string; origine: "moteur" | "ia"; pour: string[] }[];
  evaluationsIncompletes: { score: string; statut: string; manquants: string[] }[];
  recommandations: Recommandation[];
  ia: {
    synthese: string[];
    hypotheses: HypothesePresentee[];
    limites: string[];
    citationsGlobales: ClinicalAiCitation[];
    meta: MetaAnalyse;
    /** Le dossier a changé depuis la génération de cette analyse. */
    perimee: boolean;
  } | null;
  /** Identifiants d'extraits RAG cités, dans l'ordre de première apparition. */
  citationIds: string[];
  tracabilite: {
    moteur: string;
    referentiel: string;
    avertissement: string;
    citationsControlees: boolean;
    validateurIndependant: "absent";
  };
};

/* ── Construction ── */

const nomScore = (s: string) => s.replace(/_/g, " ");

export function sourceDuScore(s: ScoreOutput): SourceScore {
  const sugg = versSuggestion(s);
  const etat = ETAT_SOURCES[s.score_name];
  const url = typeof s.metadata?.source_url === "string" ? s.metadata.source_url : undefined;
  if (estAffichable(sugg)) {
    return {
      etat: "verifiee",
      references: sugg.sources,
      niveauPreuve: sugg.niveau_preuve ? [...new Set(sugg.niveau_preuve.split(" ; "))].join(" ; ") : undefined,
      note: etat?.note,
      url,
    };
  }
  return { etat: etat?.statut === "ecart" ? "ecart" : "non_verifiee", references: [], note: etat?.note, url };
}

function presenterScore(s: ScoreOutput): ScorePresente {
  return {
    id: s.score_name,
    nom: nomScore(s.score_name),
    domaine: s.domain,
    valeur: s.value === null || s.value === undefined ? "—" : String(s.value),
    risque: s.risk_level,
    interpretation: s.interpretation,
    confiance: s.confidence,
    actions: s.recommended_actions,
    manquants: s.missing_inputs ?? [],
    avertissement: s.disclaimer,
    source: sourceDuScore(s),
    seuils: versSuggestion(s).seuils_utilises,
  };
}

function idsCitations(c: ClinicalAiCitation[]): string[] {
  return c.map((x) => x.chunkId).filter((x): x is string => !!x);
}

export function apercuDuProfil(p: AssistProfile | null): ApercuPatiente | null {
  if (!p) return null;
  const contextes = [
    p.is_pregnant ? "Grossesse" : "",
    p.is_infertility ? "Infertilité / PMA" : "",
    p.is_endometriosis ? "Endométriose" : "",
    p.is_oncology ? "Oncologie" : "",
    p.is_prolapse ? "Prolapsus" : "",
    p.is_postmenopause ? "Post-ménopause" : "",
  ].filter(Boolean);
  return {
    age: p.age,
    imc: p.bmi ?? p.bmi_computed ?? null,
    enceinte: !!p.is_pregnant,
    semaines: p.gestational_age_weeks,
    gestite: p.gravidity,
    parite: p.parity,
    cesariennes: p.previous_cs,
    contextes,
  };
}

export function construirePresentation(entree: {
  profil?: AssistProfile | null;
  scores: AssistRunResult | null;
  analyse?: { analysis: ClinicalAiAnalysis; meta?: MetaAnalyse } | null;
  /** Empreinte clinique actuelle du dossier, pour signaler une analyse générée sur une version antérieure. */
  cleDossier?: string;
}): PresentationAssist {
  const { scores: r } = entree;
  const a = entree.analyse?.analysis ?? null;
  const meta = entree.analyse?.meta ?? {};

  const scores = (r?.executed ?? []).map(presenterScore);
  const parNom = new Map(scores.map((s) => [s.id, s]));

  const alertes: AlerteMedicale[] = [
    ...(r?.alerts ?? []).map((s): AlerteMedicale => ({
      id: `moteur:${s.score_name}`,
      origine: "moteur",
      titre: nomScore(s.score_name),
      detail: s.interpretation,
      niveauLibelle: `Risque ${LIBELLE_RISQUE[s.risk_level].toLowerCase()}`,
      rang: RANG_RISQUE[s.risk_level] ?? 0,
      source: parNom.get(s.score_name)?.source ?? sourceDuScore(s),
      citations: [],
    })),
    ...(a?.redFlags ?? []).map((f, i): AlerteMedicale => ({
      id: `ia:${i}`,
      origine: "ia",
      titre: f.label,
      detail: f.rationale,
      niveauLibelle: LIBELLE_URGENCE[f.urgency],
      rang: RANG_URGENCE[f.urgency] ?? 0,
      citations: idsCitations(f.citations),
    })),
  ].sort((x, y) => y.rang - x.rang || (x.origine === y.origine ? 0 : x.origine === "moteur" ? -1 : 1));

  const recommandations: Recommandation[] = [
    ...scores.flatMap((s) =>
      s.actions.map((texte, i): Recommandation => ({
        id: `score:${s.id}:${i}`,
        texte,
        origine: "score",
        contexte: s.nom,
        rang: RANG_RISQUE[s.risque] ?? 0,
        source: s.source,
      })),
    ),
    ...(a?.suggestedInvestigations ?? []).map((texte, i): Recommandation => ({
      id: `ia_examen:${i}`, texte, origine: "ia_examen", contexte: "Examens à discuter", rang: 0,
    })),
    ...(a?.followUp ?? []).map((texte, i): Recommandation => ({
      id: `ia_suivi:${i}`, texte, origine: "ia_suivi", contexte: "Orientation et suivi", rang: 0,
    })),
  ].sort((x, y) => y.rang - x.rang);

  const hypotheses: HypothesePresentee[] = (a?.hypotheses ?? []).map((h) => ({
    libelle: h.label,
    confiance: h.confidence,
    confianceLibelle: LIBELLE_CONFIANCE[h.confidence],
    pour: h.supportingFacts,
    contre: h.limitingFacts,
    citations: idsCitations(h.citations),
  }));

  const citationIds = [
    ...new Set([
      ...idsCitations(a?.citations ?? []),
      ...hypotheses.flatMap((h) => h.citations),
      ...alertes.flatMap((x) => x.citations),
      ...(meta.evidenceIds ?? []),
    ]),
  ];

  return {
    apercu: apercuDuProfil(entree.profil ?? null),
    risque: r
      ? {
          niveau: r.meta_risk.overall,
          resume: r.report.summary,
          nbScores: r.executed.length,
          nbAlertes: r.alerts.length,
          nbQuestions: r.questions_needed.length,
          exploitables: r.assessments ? r.assessments.filter((s) => s.status === "ok").length : null,
          incompletes: r.assessments ? r.assessments.filter((s) => s.status === "incomplete" || s.status === "error").length : null,
          domaines: Object.entries(r.meta_risk.domains).map(([domaine, niveau]) => ({ domaine, niveau })),
        }
      : null,
    alertes,
    scores,
    contradictions: r?.contradictions ?? [],
    donneesManquantes: [
      ...(r?.questions_needed ?? []).map((q) => ({ texte: q.text, origine: "moteur" as const, pour: q.required_for })),
      ...(a?.missingInformation ?? []).map((texte) => ({ texte, origine: "ia" as const, pour: [] })),
    ],
    evaluationsIncompletes: (r?.assessments ?? [])
      .filter((s) => s.status === "incomplete" || s.status === "error")
      .map((s) => ({ score: nomScore(s.score_name), statut: s.status === "error" ? "En échec" : "Incomplète", manquants: s.missing_inputs })),
    recommandations,
    ia: a
      ? {
          synthese: a.summary,
          hypotheses,
          limites: a.limitations,
          citationsGlobales: a.citations,
          meta,
          perimee: !!(entree.cleDossier && meta.contextKeyAtGeneration && meta.contextKeyAtGeneration !== entree.cleDossier),
        }
      : null,
    citationIds,
    tracabilite: {
      moteur: r?.engine_version ?? "version inconnue",
      referentiel: VERSION_REFERENTIEL,
      avertissement: r?.report.disclaimer ?? "Aide à la décision uniquement. Ne remplace pas le jugement clinique.",
      citationsControlees: !!a,
      validateurIndependant: "absent",
    },
  };
}

/* ── Recherche et export ── */

const plier = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

/** Filtre les recommandations (texte et contexte), sans tenir compte des accents ni de la casse. */
export function filtrerRecommandations(recos: Recommandation[], requete: string): Recommandation[] {
  const termes = plier(requete).split(/\s+/).filter(Boolean);
  if (!termes.length) return recos;
  return recos.filter((r) => {
    const t = plier(`${r.texte} ${r.contexte}`);
    return termes.every((x) => t.includes(x));
  });
}

export function libelleSource(s?: SourceScore): string {
  if (!s) return "Proposition du modèle, non rattachée à un extrait";
  if (s.etat === "verifiee") {
    return s.references.map((x) => `${x.societe} ${x.annee}, ${x.section}`).join(" ; ") + (s.niveauPreuve ? ` (niveau de preuve : ${s.niveauPreuve})` : "");
  }
  return s.etat === "ecart" ? `Écart avec la source : ${s.note ?? ""}`.trim() : "Source non vérifiée dans le RAG";
}

export type ExtraitResume = { id: string; verifie: boolean; societe?: string; document?: string; date?: string; page?: string; grade?: string; niveauPreuve?: string; nature: string };

function ligneExtrait(e: ExtraitResume): string {
  if (e.nature === "introuvable") return `[${e.id}] référence introuvable dans la base`;
  return [
    `[${e.id}]`,
    [e.societe, e.document].filter(Boolean).join(" — "),
    e.date ? `(${e.date})` : "",
    e.page ? `p. ${e.page}` : "",
    e.grade ? `grade ${e.grade}` : "",
    e.niveauPreuve ? `niveau ${e.niveauPreuve}` : "",
    e.verifie ? "" : "— fiche de synthèse non vérifiée",
  ].filter(Boolean).join(" ");
}

/**
 * Export texte d'une présentation. Mode clinique : synthèse courte. Mode académique : raisonnement, scores détaillés,
 * cohérence, traçabilité et références. Aucune donnée d'identité : seulement l'aperçu clinique.
 */
export function exporterTexte(p: PresentationAssist, mode: ModeAssist, extraits: ExtraitResume[] = []): string {
  const L: string[] = [];
  const titre = (t: string) => L.push("", t.toUpperCase(), "-".repeat(t.length));
  const puces = (xs: string[]) => xs.forEach((x) => L.push(`- ${x}`));

  L.push(`HAWAE ASSIST — ${mode === "clinique" ? "SYNTHÈSE CLINIQUE" : "RAPPORT ACADÉMIQUE"}`);
  L.push("Aide à la décision. Ne remplace pas le jugement clinique.");
  if (p.apercu) {
    const a = p.apercu;
    titre("Patiente");
    puces([
      a.age != null ? `Âge : ${a.age} ans` : "Âge : non renseigné",
      a.enceinte ? `Grossesse${a.semaines != null ? ` : ${a.semaines} SA` : ""}` : "",
      a.gestite != null || a.parite != null ? `G${a.gestite ?? "?"} P${a.parite ?? "?"}` : "",
      a.imc != null ? `IMC : ${a.imc}` : "",
      a.contextes.length ? `Contextes : ${a.contextes.join(", ")}` : "",
    ].filter(Boolean));
  }
  if (p.risque) {
    titre("Évaluation du risque");
    L.push(`${LIBELLE_RISQUE[p.risque.niveau]} — ${p.risque.resume}`);
  }
  if (p.alertes.length) {
    titre("Alertes");
    puces(p.alertes.map((x) => `${x.titre} [${x.niveauLibelle}] ${x.origine === "ia" ? "(modèle)" : "(moteur)"} : ${x.detail}`));
  }
  if (p.ia?.synthese.length) {
    titre("Synthèse");
    if (p.ia.perimee) L.push("Attention : le dossier a été modifié depuis cette analyse.");
    puces(p.ia.synthese);
  }
  titre("Recommandations");
  if (p.recommandations.length) {
    puces(p.recommandations.map((r) => (mode === "academique" ? `${r.texte} (${r.contexte} ; ${libelleSource(r.source)})` : `${r.texte} (${r.contexte})`)));
  } else L.push("Aucune.");

  if (mode === "academique") {
    if (p.ia?.hypotheses.length) {
      titre("Raisonnement diagnostique");
      for (const h of p.ia.hypotheses) {
        L.push(`- ${h.libelle} — confiance déclarée par le modèle : ${h.confianceLibelle}`);
        if (h.pour.length) L.push(`  En faveur : ${h.pour.join(" ; ")}`);
        if (h.contre.length) L.push(`  Limites : ${h.contre.join(" ; ")}`);
        if (h.citations.length) L.push(`  Extraits : ${h.citations.join(", ")}`);
      }
    }
    if (p.scores.length) {
      titre("Scores");
      for (const s of p.scores) {
        L.push(`- ${s.nom} : ${s.valeur} — risque ${LIBELLE_RISQUE[s.risque].toLowerCase()}`);
        L.push(`  ${s.interpretation.replace(/\n/g, " ")}`);
        L.push(`  Source : ${libelleSource(s.source)}`);
        if (s.manquants.length) L.push(`  Entrées manquantes : ${s.manquants.join(", ")}`);
      }
    }
    titre("Cohérence des données");
    if (!p.contradictions.length && !p.donneesManquantes.length && !p.evaluationsIncompletes.length) L.push("Aucune contradiction ni donnée manquante signalée.");
    puces(p.contradictions.map((c) => `Contradiction ${c.rule_id} : ${c.message}`));
    puces(p.evaluationsIncompletes.map((e) => `${e.score} : ${e.statut.toLowerCase()}${e.manquants.length ? ` (${e.manquants.join(", ")})` : ""}`));
    puces(p.donneesManquantes.map((d) => `À compléter : ${d.texte}`));
    if (p.ia?.limites.length) {
      titre("Limites de l'analyse");
      puces(p.ia.limites);
    }
    titre("Traçabilité");
    puces([
      `Moteur de scores : ${p.tracabilite.moteur}`,
      `Référentiel des seuils : ${p.tracabilite.referentiel}`,
      p.ia?.meta.model ? `Modèle : ${[p.ia.meta.provider, p.ia.meta.model].filter(Boolean).join(" / ")}` : "",
      p.ia?.meta.promptVersion ? `Version du prompt : ${p.ia.meta.promptVersion}` : "",
      p.ia?.meta.revision ? `Révision du dossier analysée : ${p.ia.meta.revision}` : "",
      p.ia?.meta.at ? `Analyse générée le : ${p.ia.meta.at}` : "",
      p.tracabilite.citationsControlees ? "Citations du modèle contrôlées contre les extraits fournis par le RAG" : "",
      "Validateur indépendant : absent",
    ].filter(Boolean));
    if (p.citationIds.length) {
      titre("Références");
      const parId = new Map(extraits.map((e) => [e.id, e]));
      puces(p.citationIds.map((id) => (parId.has(id) ? ligneExtrait(parId.get(id)!).replace(/^- /, "") : `[${id}]`)));
    }
  }
  return L.join("\n").trim() + "\n";
}
