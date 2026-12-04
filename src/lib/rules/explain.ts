/**
 * Explications destinées au médecin, à partir de gabarits fixes (aucun texte généré) :
 * - mode clinique : ce qui est détecté, pourquoi, l'action suggérée, ce qui manque ;
 * - mode académique : en plus, la règle et sa version, les seuils et leur source, la force de recommandation et le
 *   niveau de preuve tels que publiés, l'extrait verbatim, les limites.
 */
import { FACT_CATALOG } from "./facts";
import type { Finding } from "./types";

export type Explanation = {
  what: string;
  why: string;
  data: string[];
  rule: string;
  sources: string[];
  missing: string[];
  uncertainty: string;
  action: string;
  confirmation: string;
  academic?: { thresholds: string[]; evidence: string[]; quotes: string[]; limitations: string[]; status: string };
};

const OUTCOME_FR: Record<Finding["outcome"], string> = {
  triggered: "critère rempli",
  not_triggered: "critère non rempli",
  indeterminate: "indéterminé",
  not_applicable: "non applicable",
  error: "règle en erreur",
};

const STATUS_FR: Record<string, string> = {
  confirmed: "confirmé",
  suspected: "suspecté (donnée non validée)",
  excluded: "exclu",
  unknown: "illisible ou à confirmer",
  not_assessed: "non évalué",
  not_applicable: "non applicable",
};

const label = (id: string) => FACT_CATALOG[id]?.label ?? id;

export function explain(f: Finding, mode: "standard" | "academic" = "standard"): Explanation {
  const e: Explanation = {
    what: `${f.title} — ${OUTCOME_FR[f.outcome]}`,
    why: f.reasons.length ? f.reasons.join(" ; ") : "Aucun critère évalué (données manquantes).",
    data: f.factsUsed.map((u) => `${label(u.id)} : ${u.value ?? "—"}${u.unit ? ` ${u.unit}` : ""} (${STATUS_FR[u.status] ?? u.status}${u.observedAt ? `, le ${u.observedAt}` : ""})`),
    rule: `${f.ruleId} v${f.ruleVersion}${f.ruleStatus === "ACTIVE" ? "" : ` — règle ${f.ruleStatus === "UNDER_REVIEW" ? "en revue, non validée" : f.ruleStatus}`}`,
    sources: f.references.map((r) => `${r.organisation}, ${r.document} (${r.publicationDate})${r.recommendationNumber ? `, ${r.recommendationNumber}` : ""}`),
    missing: f.missingFacts.map(label),
    uncertainty:
      f.outcome === "indeterminate"
        ? f.triggerMet ? "Seuil atteint, mais la population de la recommandation n'est pas confirmée." : "Données insuffisantes pour conclure : une donnée absente n'est pas considérée comme normale."
        : f.certainty === "suspected" ? "Résultat fondé sur une donnée non validée par le médecin." : "Aucune incertitude liée aux données utilisées.",
    action: f.ruleStatus === "ACTIVE" ? f.recommendation : `${f.recommendation} (règle non validée : information, pas une recommandation)`,
    confirmation: f.requiresPhysicianConfirmation ? "Confirmation du médecin requise." : "Pas de confirmation spécifique requise.",
  };
  if (mode === "academic") {
    e.academic = {
      thresholds: f.thresholdsUsed.map((t) => `${t.id} = ${t.value} ${t.unit}`),
      evidence: f.references.map((r) => `${r.ragId} — force : ${r.strength ?? "non gradée"} ; niveau de preuve : ${r.evidenceLevel ?? "non précisé"} ; version : ${r.guidelineVersion} ; vérifié le ${r.lastVerified}`),
      quotes: f.references.map((r) => `« ${r.quote} »`),
      limitations: f.limitations,
      status: f.ruleStatus,
    };
  }
  return e;
}
