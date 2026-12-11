/**
 * Mode fantôme (phase 3, docs/moteur-regles/02-plan-branchement-moteur-python.md) : le moteur Python évalue le même
 * dossier que le moteur TypeScript, sans rien afficher ; on compare les conclusions sur les sujets communs.
 *
 * Fonction pure : aucune écriture, aucun appel réseau. Le relevé ne contient ni identité ni valeur clinique, seulement
 * des identifiants de règles, des résultats normalisés et l'identifiant de l'évaluation TypeScript (qui reste dans
 * l'espace du médecin, `rules_evaluations`).
 */
import type { EvaluationResult, Finding } from "@/lib/rules/types";
import type { MoteurAssessment } from "./types";

/**
 * Résultat normalisé d'un côté : conclu positif, conclu négatif, seuil atteint mais population à confirmer (TS
 * « indeterminate » avec critère rempli, Python « possible »), non conclu (données), hors population.
 */
export type Issue = "positif" | "negatif" | "a_confirmer" | "indetermine" | "hors_champ" | "absent";

export type Verdict =
  | "accord"
  /** Les deux concluent, en sens contraire : à examiner en priorité. */
  | "desaccord"
  /** Un seul moteur conclut, l'autre manque de données ou s'abstient. */
  | "ecart_donnees"
  /** Un seul moteur considère la patiente dans le champ de la règle. */
  | "ecart_population";

/**
 * Sujets communs. `meme` : même question clinique et même source ; `voisin` : même sujet, formulation ou population
 * différentes (un écart y est attendu et informatif). Côté Python, plusieurs règles peuvent couvrir le sujet :
 * positif si l'une conclut positivement.
 */
export const PAIRES: { id: string; ts: string[]; py: string[]; score?: "who_anaemia_2024"; proximite: "meme" | "voisin"; note: string }[] = [
  { id: "hta-severe", ts: ["OBS-HTA-001"], py: ["OB-HTA-SEV-001"], proximite: "meme", note: "PA ≥ 160/110 pendant la grossesse (ESC 2025 RT13-02)" },
  { id: "hta-140", ts: ["OBS-HTA-002"], py: ["OB-HTA-001", "OB-HTA-SEV-001"], proximite: "voisin", note: "PA ≥ 140/90 : TS exige le diagnostic d'HTA gravidique, Python couvre 140-160 et la forme sévère" },
  { id: "instabilite", ts: ["OBS-URG-001"], py: ["OB-GDG-HEMO-001"], proximite: "voisin", note: "instabilité hémodynamique (NICE NG126 1.4.1) ; Python limité au début de grossesse" },
  { id: "bcf", ts: ["OBS-BCF-001"], py: ["OB-RCF-AI-001"], proximite: "voisin", note: "BCF pendant le travail : TS = BCF non perçus, Python = conduite de l'auscultation intermittente" },
  { id: "col-court", ts: ["OBS-COL-001"], py: ["OB-MAP-PREV-001"], proximite: "meme", note: "col ≤ 25 mm entre 16+0 et 24+0 SA (NICE NG25 1.2.2)" },
  { id: "anemie", ts: ["OBS-ANE-001", "OBS-ANE-002"], py: [], score: "who_anaemia_2024", proximite: "meme", note: "OMS 2024 ; trimestre déduit du terme (D6) ; le moteur Python émet une alerte who_anaemia_2024 depuis le 11/12/2026" },
  { id: "diabete-gestationnel", ts: ["OBS-DG-001"], py: ["OB-DG-HGPO-001"], proximite: "voisin", note: "OMS 2013 (TS) contre CNGOF-SFD 2010 (Python) : décision D4" },
  // Portages du 10/12/2026 (en attente de signature : absents du moteur Python en mode --strict tant qu'ils ne sont pas signés).
  { id: "diabete-avere", ts: ["OBS-DG-002"], py: ["OB-DG-AVERE-001"], proximite: "meme", note: "OMS 2013 R2 ; Python sans seuil en g/L (décision D9)" },
  { id: "hcg-hausse", ts: ["EP-PUL-001"], py: ["OB-PLI-HCG-001"], proximite: "meme", note: "hausse > 63 % à 48 h (NICE NG126 1.8.7)" },
  { id: "hcg-baisse", ts: ["EP-PUL-002"], py: ["OB-PLI-HCG-002"], proximite: "meme", note: "baisse > 50 % à 48 h (NICE NG126 1.8.8)" },
  { id: "hcg-intermediaire", ts: ["EP-PUL-003"], py: ["OB-PLI-HCG-003"], proximite: "meme", note: "ni l'un ni l'autre, revue sous 24 h (NICE NG126 1.8.9) ; plateau à valider" },
];

/** Règles TypeScript sans équivalent Python : toutes portées le 10/12/2026 (liste gardée pour un futur ajout côté TS). */
export const SANS_EQUIVALENT: string[] = [];

const ts1 = (f: Finding | undefined): Issue => {
  if (!f) return "absent";
  if (f.outcome === "triggered") return "positif";
  if (f.outcome === "not_triggered") return "negatif";
  if (f.outcome === "not_applicable") return "hors_champ";
  if (f.outcome === "indeterminate" && f.triggerMet) return "a_confirmer";
  return "indetermine"; // indeterminate, error
};

const py1 = (outcome: string | undefined): Issue => {
  if (!outcome) return "absent";
  if (outcome === "met") return "positif";
  if (outcome === "possible") return "a_confirmer";
  if (outcome === "not_met") return "negatif";
  if (outcome === "not_applicable" || outcome === "excluded" || outcome === "not_triggered") return "hors_champ";
  return "indetermine";
};

/** Plusieurs règles d'un côté : positif l'emporte, puis à confirmer, négatif, indéterminé, hors champ. */
function fusion(issues: Issue[]): Issue {
  for (const i of ["positif", "a_confirmer", "negatif", "indetermine", "hors_champ"] as Issue[]) if (issues.includes(i)) return i;
  return "absent";
}

function verdict(a: Issue, b: Issue): Verdict {
  if (a === b) return "accord";
  const conclu = (x: Issue) => x === "positif" || x === "negatif";
  if (conclu(a) && conclu(b)) return "desaccord";
  if (a === "hors_champ" || b === "hors_champ" || a === "absent" || b === "absent") return conclu(a) || conclu(b) ? "ecart_population" : "accord";
  return "ecart_donnees";
}

export type Comparaison = { paire: string; proximite: "meme" | "voisin"; ts: Issue; py: Issue; verdict: Verdict };

export type ReleveFantome = {
  _id: string;
  evaluationId: string;
  at: string;
  tsCatalog: string;
  pyRuleset: string | null;
  pyMode: string | null;
  dureeMs: number | null;
  /** Code d'erreur du moteur Python s'il n'a pas répondu ; aucune comparaison alors. */
  erreur: string | null;
  comparaisons: Comparaison[];
  /** Règles TypeScript sans équivalent qui ont conclu positivement. */
  tsSansEquivalent: string[];
  /** Alertes et urgences Python hors des sujets communs (identifiants seulement). */
  pyAlertesHorsPaires: string[];
  /** Variables que l'adaptateur n'a pas pu transmettre (identifiants de variables seulement). */
  ecartsAdaptateur: string[];
};

export function comparer(ts: EvaluationResult, py: MoteurAssessment): Comparaison[] {
  const tsBy = new Map(ts.trace.map((f) => [f.ruleId, f]));
  const pyBy = new Map(py.rules.map((r) => [r.rule_id, r.outcome]));
  return PAIRES.map((p) => {
    const a = fusion(p.ts.map((id) => ts1(tsBy.get(id))));
    let b: Issue;
    if (p.score) {
      const s = py.scores.find((x) => x.score_id === p.score) as { status?: string; classification?: string | null } | undefined;
      b = !s ? "absent"
        : s.status === "computed" ? (s.classification === "pas d'anémie" ? "negatif" : "positif")
        : s.status === "not_applicable" ? "hors_champ" : "indetermine";
    } else {
      b = fusion(p.py.map((id) => py1(pyBy.get(id))));
    }
    return { paire: p.id, proximite: p.proximite, ts: a, py: b, verdict: verdict(a, b) };
  });
}

export function releve(input: {
  ts: EvaluationResult;
  py: MoteurAssessment | null;
  erreur?: string | null;
  dureeMs?: number | null;
  ecartsAdaptateur?: string[];
  at?: Date;
}): ReleveFantome {
  const { ts, py } = input;
  const pairesPy = new Set(PAIRES.flatMap((p) => p.py));
  return {
    _id: `fantome:${ts.evaluationId}`,
    evaluationId: ts.evaluationId,
    at: (input.at ?? new Date()).toISOString(),
    tsCatalog: ts.catalogVersion,
    pyRuleset: py?.engine.ruleset_sha256 ?? null,
    pyMode: py?.engine.mode ?? null,
    dureeMs: input.dureeMs ?? null,
    erreur: py ? null : (input.erreur ?? "inconnue"),
    comparaisons: py ? comparer(ts, py) : [],
    tsSansEquivalent: ts.trace.filter((f) => SANS_EQUIVALENT.includes(f.ruleId) && f.outcome === "triggered").map((f) => f.ruleId),
    pyAlertesHorsPaires: py ? [...new Set(py.alerts.map((a) => a.rule_id).filter((id) => !pairesPy.has(id)))] : [],
    ecartsAdaptateur: [...new Set(input.ecartsAdaptateur ?? [])],
  };
}

/** Synthèse pour l'administration (aucune donnée de patiente). */
export function synthese(releves: Pick<ReleveFantome, "erreur" | "comparaisons" | "tsSansEquivalent" | "pyAlertesHorsPaires" | "ecartsAdaptateur" | "dureeMs">[]) {
  const parPaire: Record<string, Record<Verdict, number>> = {};
  const compte = (o: Record<string, number>, k: string) => { o[k] = (o[k] ?? 0) + 1; };
  const sansEq: Record<string, number> = {}, horsPaires: Record<string, number> = {}, ecarts: Record<string, number> = {}, erreurs: Record<string, number> = {};
  const durees: number[] = [];
  for (const r of releves) {
    if (r.erreur) compte(erreurs, r.erreur);
    if (r.dureeMs != null) durees.push(r.dureeMs);
    for (const c of r.comparaisons) {
      parPaire[c.paire] ??= { accord: 0, desaccord: 0, ecart_donnees: 0, ecart_population: 0 };
      parPaire[c.paire]![c.verdict]++;
    }
    r.tsSansEquivalent.forEach((x) => compte(sansEq, x));
    r.pyAlertesHorsPaires.forEach((x) => compte(horsPaires, x));
    r.ecartsAdaptateur.forEach((x) => compte(ecarts, x));
  }
  durees.sort((a, b) => a - b);
  return {
    releves: releves.length,
    erreurs,
    parPaire,
    tsSansEquivalent: sansEq,
    pyAlertesHorsPaires: horsPaires,
    ecartsAdaptateur: ecarts,
    dureeMediane: durees.length ? durees[Math.floor(durees.length / 2)]! : null,
  };
}
