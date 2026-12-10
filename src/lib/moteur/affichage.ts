/**
 * Phase 4 (docs/moteur-regles/02-plan-branchement-moteur-python.md) : vue affichable de l'évaluation du moteur
 * clinique Python. Fonctions pures, utilisables côté serveur et navigateur : aucune donnée d'identité, aucun appel.
 *
 * La vue ne garde que ce que le médecin lit : alertes (urgences d'abord), recommandations et critères diagnostiques
 * avec leurs citations, contradictions, données obligatoires manquantes, diagnostic différentiel déclenché, et les
 * anomalies de saisie relevées par l'adaptateur (une PA notée « 16/11 » n'atteint pas le moteur : elle doit rester visible).
 */
import type { MoteurAssessment } from "./types";

export type CitationVue = { ref: string; societe: string; document: string; page: string | null; force: string | null; niveau: string | null; extrait: string; url: string | null };
export type AlerteVue = { id: string; regle: string; titre: string; type: "urgence" | "alerte"; gravite: string; message: string; aConfirmer: boolean; citations: CitationVue[] };
export type RecommandationVue = { regle: string; titre: string; message: string; citations: CitationVue[]; suspendue: boolean };
export type ScoreVue = { id: string; nom: string; statut: string; resultat: string; sources: string[]; doublonAssist: string | null };

/**
 * Phase 6 : scores calculés à la fois par Hawae Assist (TypeScript) et par le moteur clinique Python. Quand le moteur
 * a évalué le score (calculé, indéterminé ou abstention motivée), c'est sa version qui est affichée et celle d'Assist
 * est retirée ; s'il ne l'a pas déclenché (donnée non transmise), la version d'Assist reste.
 */
export const DOUBLONS_ASSIST: Record<string, string> = {
  BMI_Classification: "who_bmi_2000",
  VTE_RCOG: "rcog_vte_2026",
  miniPIERS: "minipiers_2014",
  ORADS_US: "orads_us_2020",
  POSEIDON: "poseidon_2016",
};
const ASSIST_PAR_SCORE = new Map(Object.entries(DOUBLONS_ASSIST).map(([a, p]) => [p, a]));
export type VueMoteur = {
  dateReference: string;
  empreinte: string;
  moteur: { version: string; jeuDeRegles: string; mode: string };
  alertes: AlerteVue[];
  recommandations: RecommandationVue[];
  criteres: RecommandationVue[];
  contradictions: string[];
  manquantes: { variable: string; libelle: string; pour: string[] }[];
  differentiel: { presentation: string; hypotheses: string[] }[];
  /** Scores évalués par le moteur (hors scores non déclenchés). */
  scores: ScoreVue[];
  abstentions: string[];
  avertissement: string;
};

type Brut = Record<string, unknown>;
const txt = (v: unknown) => (typeof v === "string" ? v : v == null ? "" : String(v));
const liste = <T = Brut>(v: unknown): T[] => (Array.isArray(v) ? (v as T[]) : []);

function citations(q: unknown): CitationVue[] {
  return liste(q).filter(Boolean).map((c) => ({
    ref: txt(c.ref),
    societe: txt(c.source_society),
    document: txt(c.document_title) || txt(c.source_document_id),
    page: c.source_page != null ? txt(c.source_page) : null,
    force: c.recommendation_grade != null ? txt(c.recommendation_grade) : null,
    niveau: c.evidence_level != null ? txt(c.evidence_level) : null,
    extrait: txt(c.quote),
    url: c.source_url != null ? txt(c.source_url) : null,
  }));
}

const RANG: Record<string, number> = { critical: 4, high: 3, moderate: 2, low: 1 };

const pct = (x: number) => `${(Math.round(x * 1000) / 10).toLocaleString("fr-FR")} %`;
const STATUT: Record<string, string> = { computed: "calculé", indeterminate: "indéterminé", abstention: "abstention", not_applicable: "non applicable" };

/** Résumé lisible d'un score, à partir des champs que publie le moteur (aucun calcul refait ici). */
function resumeScore(s: Brut): string {
  const morceaux: string[] = [];
  if (s.value != null) morceaux.push(`${txt(s.value)}${s.unit ? ` ${txt(s.unit)}` : ""}`);
  if (s.classification) morceaux.push(txt(s.classification));
  if (s.source_label) morceaux.push(txt(s.source_label));
  else if (s.category != null) morceaux.push(`catégorie ${txt(s.category)}`);
  if (typeof s.probability === "number") morceaux.push(`probabilité ${pct(s.probability)}${typeof s.threshold === "number" ? ` (seuil ${pct(s.threshold)}, test ${s.positive_test ? "positif" : "négatif"})` : ""}`);
  if (typeof s.min === "number" && typeof s.max === "number") morceaux.push(s.min === s.max ? `${s.min} point(s)` : `entre ${s.min} et ${s.max} points${s.complete === false ? " (facteurs non documentés)" : ""}`);
  for (const c of liste(s.conclusions)) morceaux.push(c.recommendation_id ? `seuil atteint (${txt(c.recommendation_id)})` : txt(c.detail) || txt(c.reason) || txt(c.status));
  if (s.conclusion) morceaux.push(s.conclusion === "criteria_met" ? `critères atteints (${txt(s.criteria_met_count)})` : txt(s.conclusion));
  if (!morceaux.length && s.reason) morceaux.push(txt(s.reason));
  return morceaux.filter(Boolean).join(" · ") || "—";
}

export function vueDepuisEvaluation(a: MoteurAssessment): VueMoteur {
  // Titres : règles, puis scores (une recommandation peut venir d'un score, ex. rcog_vte_2026).
  const titres = new Map([...liste(a.scores).map((x) => [txt(x.score_id), txt(x.name)] as const), ...liste(a.rules).map((r) => [txt(r.rule_id), txt(r.title)] as const)]);
  const titre = (id: string) => titres.get(id) || id;
  const reco = (r: Brut): RecommandationVue => ({
    regle: txt(r.rule_id), titre: titre(txt(r.rule_id)), message: txt(r.message), citations: citations(r.quotes),
    suspendue: txt(r.outcome) === "blocked" || txt(r.action_type) === "blocked",
  });
  const alertes = liste(a.alerts)
    .map((x): AlerteVue => ({
      id: txt(x.alert_id), regle: txt(x.rule_id), titre: titre(txt(x.rule_id)),
      type: x.kind === "emergency" ? "urgence" : "alerte", gravite: txt(x.severity), message: txt(x.message),
      aConfirmer: Boolean(x.possible_only), citations: citations(x.quotes),
    }))
    .sort((p, q) => (p.type === q.type ? 0 : p.type === "urgence" ? -1 : 1) || (RANG[q.gravite] ?? 0) - (RANG[p.gravite] ?? 0));
  return {
    dateReference: txt(a.reference_date),
    empreinte: txt(a.assessment_sha256),
    moteur: { version: txt(a.engine?.version), jeuDeRegles: txt(a.engine?.ruleset_sha256).slice(0, 12), mode: txt(a.engine?.mode) },
    alertes,
    recommandations: liste(a.recommendations).map(reco),
    criteres: liste(a.diagnostic_criteria_met).map(reco),
    contradictions: liste(a.contradictions).map((c) => txt(c.detail) || txt(c.message) || txt(c.type)).filter(Boolean),
    manquantes: liste(a.missing_information).filter((m) => m.level === "mandatory")
      .map((m) => ({ variable: txt(m.var), libelle: txt(m.label) || txt(m.var), pour: liste<string>(m.needed_for).map(txt) })),
    differentiel: liste(a.differential).filter((d) => d.triggered)
      .map((d) => ({ presentation: txt(d.title) || txt(d.presentation_id), hypotheses: liste(d.hypotheses).map((h) => `${txt(h.label) || txt(h.id)}${h.must_not_miss ? " (à ne pas manquer)" : ""}`) })),
    abstentions: liste(a.abstentions).map((x) => `${txt(x.item)} : ${txt(x.reason)}`),
    scores: liste(a.scores).filter((s) => s.status !== "not_triggered").map((s) => ({
      id: txt(s.score_id), nom: txt(s.name) || txt(s.score_id),
      statut: STATUT[txt(s.status)] ?? (s.status ? txt(s.status) : "calculé"),
      resultat: resumeScore(s),
      sources: liste(s.source_refs).map((r) => (typeof r === "string" ? r : txt((r as Brut).ref))).filter(Boolean),
      doublonAssist: ASSIST_PAR_SCORE.get(txt(s.score_id)) ?? null,
    })),
    avertissement: txt(a.disclaimer),
  };
}

const NIVEAU_BANDE: Record<string, "danger" | "warn" | "info"> = { critical: "danger", high: "danger", moderate: "warn", low: "info" };

/** Alertes pour la bande du dossier (même forme que `MlAlert`). */
export function alertesBande(v: VueMoteur, anomalies: string[]): { level: "danger" | "warn" | "info"; icon: string; title: string; sub: string }[] {
  const out = v.alertes.map((a) => ({
    level: NIVEAU_BANDE[a.gravite] ?? "warn",
    icon: "",
    title: `${a.type === "urgence" ? "Urgence" : "Alerte"} : ${a.titre}${a.aConfirmer ? " (population à confirmer)" : ""}`,
    sub: `${a.message}${a.citations.length ? ` (source : ${a.citations.map((c) => c.ref).join(", ")})` : ""}`,
  }));
  for (const m of anomalies) out.push({ level: /cmHg|critique|CRITICAL/i.test(m) ? "danger" : "warn", icon: "", title: "Donnée à vérifier", sub: m });
  return out;
}

/** Bloc du contexte de Hawae (IA) : même titre que le bloc du moteur TypeScript, pour que la consigne du prompt s'applique. */
export function blocContexteMoteur(v: VueMoteur, anomalies: string[]): string {
  const l: string[] = [`--- Règles cliniques HawaeMD (moteur clinique ${v.moteur.version}, jeu de règles ${v.moteur.jeuDeRegles}, alertes affichées au dossier) ---`];
  if (!v.alertes.length && !v.recommandations.length && !v.criteres.length) l.push("Aucune règle déclenchée sur les données disponibles (ne signifie pas que les données absentes sont normales).");
  for (const a of v.alertes) l.push(`• [${a.gravite.toUpperCase()}] ${a.regle} ${a.titre}${a.aConfirmer ? " (population à confirmer)" : ""} : ${a.message} Sources : ${a.citations.map((c) => `${c.societe} ${c.ref}`).join(" ; ") || "—"}.`);
  for (const r of [...v.criteres, ...v.recommandations]) l.push(`• ${r.regle} ${r.titre}${r.suspendue ? " [SUSPENDUE : contre-indications à vérifier]" : ""} : ${r.message} Sources : ${r.citations.map((c) => c.ref).join(" ; ") || "—"}.`);
  if (anomalies.length) l.push("Données à vérifier :", ...anomalies.map((m) => `• ${m}`));
  if (v.contradictions.length) l.push("Contradictions non résolues :", ...v.contradictions.map((c) => `• ${c}`));
  if (v.scores.length) l.push("Scores du moteur clinique (calculés à partir des données saisies) :", ...v.scores.map((s) => `• ${s.nom} : ${s.statut} — ${s.resultat}`));
  if (v.manquantes.length) l.push(`Données obligatoires manquantes : ${v.manquantes.map((m) => m.libelle).join(", ")}.`);
  const t = l.join("\n");
  return t.length > 5000 ? `${t.slice(0, 5000)} [règles tronquées]` : t;
}
