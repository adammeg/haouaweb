/**
 * Moteur de règles cliniques HawaeMD : modèle de données.
 *
 * Principes (cahier des charges du moteur de règles, docs/moteur-regles/) :
 * - une règle est une donnée déclarative, versionnée, sourcée et testable ; aucun seuil n'est écrit hors du registre
 *   des seuils (`thresholds.ts`), lui-même confronté mot pour mot au RAG par les tests ;
 * - une donnée absente n'est jamais un résultat négatif : logique à trois valeurs (vrai, faux, inconnu) ;
 * - seules les règles au statut ACTIVE produisent des recommandations « actionnables » ;
 * - aucun appel à un modèle de langage : exécution déterministe.
 */

/** Statut d'une constatation clinique ou d'une donnée (jamais confondre « non évalué » et « exclu »). */
export type FindingStatus = "confirmed" | "suspected" | "excluded" | "unknown" | "not_assessed" | "not_applicable";

export type Severity = "CRITICAL" | "HIGH" | "MODERATE" | "LOW" | "INFORMATIONAL";
export const SEVERITY_RANK: Record<Severity, number> = { CRITICAL: 5, HIGH: 4, MODERATE: 3, LOW: 2, INFORMATIONAL: 1 };

export type Urgency = "immediate" | "urgent" | "prompt" | "routine" | "none";
export const URGENCY_RANK: Record<Urgency, number> = { immediate: 5, urgent: 4, prompt: 3, routine: 2, none: 1 };

export type RuleStatus = "DRAFT" | "UNDER_REVIEW" | "APPROVED" | "ACTIVE" | "SUSPENDED" | "DEPRECATED";

export type ClinicalDomain =
  | "gynecologie"
  | "obstetrique"
  | "medecine_foetale"
  | "pma"
  | "onco_gynecologie"
  | "senologie"
  | "qualite_donnees";

/** Codes d'action : servent à détecter les conflits entre recommandations, pas à prescrire. */
export type ActionCode =
  | "emergency_referral"
  | "urgent_hospital_assessment"
  | "urgent_ultrasound"
  | "consider_treatment"
  | "discuss_options"
  | "diagnosis_review"
  | "investigation"
  | "routine_followup"
  | "data_confirmation";

// ---------------------------------------------------------------------------------------------------------------
// Données de la patiente (faits)
// ---------------------------------------------------------------------------------------------------------------

export type FactValue = number | string | boolean | null;

export type Fact = {
  id: string;
  value: FactValue;
  /** Unité normalisée (celle des seuils). */
  unit?: string;
  status: FindingStatus;
  /** Valeur et unité telles que saisies : conservées pour la traçabilité. */
  original?: { raw: string; unit?: string };
  source: { kind: "field" | "exam" | "consultation" | "derived" | "input"; ref: string };
  /** Date de la mesure ou de l'observation (AAAA-MM-JJ). */
  observedAt?: string;
  /** Terme (jours d'aménorrhée) à la date de la mesure, quand il est calculable. */
  gaDaysAtObservation?: number;
  /** false : valeur importée (PDF, photo, OCR) non encore validée par le médecin. */
  validated: boolean;
  /** Donnée calculée : méthode et validation clinique de la méthode. */
  derivation?: { method: string; validated: boolean; note?: string };
};

export type SeriesPoint = { at: string; value: number; unit: string; source: string; validated: boolean };

export type DataIssueKind =
  | "impossible_value"
  | "ambiguous_unit"
  | "inconsistent_dates"
  | "inconsistent_gestational_age"
  | "contradictory_status"
  | "unvalidated_import"
  | "missing_mandatory"
  | "temporal_contradiction";

export type DataIssue = {
  id: string;
  kind: DataIssueKind;
  severity: Severity;
  facts: string[];
  message: string;
  /** La correction proposée n'est jamais appliquée : le médecin confirme. */
  proposedCorrection?: string;
  requiresPhysicianConfirmation: boolean;
};

/** Instantané des données utilisées pour une évaluation : identifié, horodaté, sans donnée d'identité. */
export type FactSnapshot = {
  snapshotId: string;
  takenAt: string;
  /** Date clinique de référence (calcul du terme, fenêtres temporelles). */
  asOf: string;
  patientRef: string;
  facts: Record<string, Fact>;
  series: Record<string, SeriesPoint[]>;
  issues: DataIssue[];
};

// ---------------------------------------------------------------------------------------------------------------
// Conditions
// ---------------------------------------------------------------------------------------------------------------

export type CompareOp = ">=" | ">" | "<=" | "<" | "==" | "!=";

export type Condition =
  | { all: Condition[] }
  | { any: Condition[] }
  | { not: Condition }
  /** Comparaison à une constante NON clinique (code, booléen). Un seuil clinique passe par `threshold`. */
  | { fact: string; op: CompareOp; value: string | number | boolean }
  | { fact: string; op: CompareOp; threshold: string }
  | { fact: string; in: (string | number)[] }
  | { fact: string; status: FindingStatus[] }
  /** Fenêtre de terme (bornes en jours, lues dans le registre des seuils), à la date d'évaluation ou de la mesure. */
  | { gestationalAge: { minThreshold?: string; maxThreshold?: string; atObservationOf?: string } }
  /** Résultat d'une autre règle (dépendance déclarée). */
  | { rule: string; outcome: RuleOutcome[] }
  /** Évolution d'une série (seuils lus dans le registre). */
  | { trend: { series: string; direction: "decrease" | "increase"; byThreshold: string; withinDaysThreshold: string } };

export type Tri = "TRUE" | "FALSE" | "UNKNOWN";

// ---------------------------------------------------------------------------------------------------------------
// Règles
// ---------------------------------------------------------------------------------------------------------------

export type RuleReference = {
  /** Unité vérifiée du RAG (recommandation ou passage d'information). Obligatoire : pas de source, pas de règle. */
  ragId: string;
  organisation: string;
  document: string;
  publicationDate: string;
  guidelineVersion: string;
  recommendationNumber?: string;
  /** Force de recommandation et niveau de preuve TELS QUE PUBLIÉS (copiés du RAG, jamais convertis). */
  strength: string | null;
  evidenceLevel: string | null;
  /** Extrait verbatim, retrouvé mot pour mot dans le RAG par les tests. */
  quote: string;
  lastVerified: string;
};

export type RuleTestCase = {
  name: string;
  facts: Record<string, Partial<Fact> & { value: FactValue }>;
  expect: RuleOutcome;
};

export type GovernanceEvent = {
  at: string;
  by: string;
  role: GovernanceRole;
  from: RuleStatus | null;
  to: RuleStatus;
  version: string;
  justification: string;
};

export type GovernanceRole = "author" | "clinical_reviewer" | "rule_admin";

export type Rule = {
  id: string;
  version: string;
  name: string;
  domain: ClinicalDomain;
  subdomain: string;
  /** Sujet clinique : deux règles du même sujet issues d'organisations différentes sont comparées (divergences). */
  topic: string;
  objective: string;
  description: string;
  requiredFacts: string[];
  optionalFacts: string[];
  /** Critères d'inclusion (population où la source s'applique). */
  applicability: Condition;
  /** Critères d'exclusion. */
  exclusion?: Condition;
  trigger: Condition;
  thresholds: string[];
  /** Situations particulières et leur traitement (texte documenté). */
  exceptions: string[];
  output: {
    title: string;
    /** Résumé de la recommandation, fidèle à la source ; la citation verbatim est dans `references`. */
    recommendation: string;
    action: ActionCode;
  };
  severity: Severity;
  priority: number;
  urgency: Urgency;
  references: RuleReference[];
  /** Statut initial tel qu'écrit par l'auteur ; le statut effectif vient du journal de gouvernance. */
  authoredStatus: Extract<RuleStatus, "DRAFT" | "UNDER_REVIEW">;
  effectiveDate: string;
  lastReviewDate: string | null;
  tests: RuleTestCase[];
  limitations: string[];
  dependsOn: string[];
  /** Règle couverte par une règle plus sévère sur la même mesure : justification clinique obligatoire. */
  subsumedBy?: { rule: string; justification: string }[];
  /** Situations qui rendent la recommandation inadaptée : conflit signalé, jamais résolu seul. */
  contraindications?: { when: Condition; reason: string }[];
  /** Le résultat exige une confirmation du médecin (diagnostic à poser, population à vérifier…). */
  requiresPhysicianConfirmation: boolean;
};

// ---------------------------------------------------------------------------------------------------------------
// Résultats
// ---------------------------------------------------------------------------------------------------------------

export type RuleOutcome = "triggered" | "not_triggered" | "indeterminate" | "not_applicable" | "error";

export type FactUse = { id: string; value: FactValue; unit?: string; status: FindingStatus; observedAt?: string; validated: boolean };

export type Finding = {
  ruleId: string;
  ruleVersion: string;
  ruleStatus: RuleStatus;
  topic: string;
  outcome: RuleOutcome;
  /** Le critère de déclenchement est rempli (même si l'applicabilité reste à confirmer). */
  triggerMet: boolean;
  /** Seules les règles ACTIVE dont toutes les données sont validées produisent une recommandation actionnable. */
  actionable: boolean;
  certainty: "confirmed" | "suspected" | "unknown";
  severity: Severity;
  urgency: Urgency;
  priority: number;
  title: string;
  recommendation: string;
  action: ActionCode;
  factsUsed: FactUse[];
  missingFacts: string[];
  thresholdsUsed: { id: string; value: number; unit: string }[];
  reasons: string[];
  requiresPhysicianConfirmation: boolean;
  references: RuleReference[];
  limitations: string[];
  suppressed?: Suppression;
  subsumedBy?: { rule: string; justification: string };
  durationMicros: number;
};

export type Suppression = { ruleId: string; justification: string; by: string; at: string; until?: string };

export type ConflictKind =
  | "urgency_conflict"
  | "contradictory_actions"
  | "contraindication"
  | "guideline_divergence"
  | "source_divergence"
  | "subsumption"
  | "invalidated_by_new_data"
  /** Le moteur de règles et Hawae Assist (scores) ne concluent pas dans le même sens. */
  | "engine_disagreement";

export type Conflict = {
  id: string;
  kind: ConflictKind;
  severity: Severity;
  rules: string[];
  description: string;
  resolution: { status: "resolved" | "unresolved"; method: string; justification: string };
  escalateToPhysician: boolean;
};

export type SafetyAlert = {
  key: string;
  ruleId: string | null;
  severity: Severity;
  title: string;
  explanation: string;
  trigger: FactUse[];
  requiresAcknowledgment: boolean;
  escalation: "none" | "physician_now" | "physician_review";
  /** Alerte issue d'une règle non encore validée (affichée comme telle). */
  unvalidatedRule: boolean;
};

export type EvaluationMetrics = {
  durationMs: number;
  rulesConsidered: number;
  rulesEvaluated: number;
  rulesReused: number;
  perRuleMicros: Record<string, number>;
};

export type EvaluationResult = {
  evaluationId: string;
  snapshotId: string;
  evaluatedAt: string;
  asOf: string;
  engineVersion: string;
  catalogVersion: string;
  mode: "production" | "review";
  /** Recommandations actionnables (règles ACTIVE). */
  findings: Finding[];
  /** Règles non actives (DRAFT, UNDER_REVIEW, APPROVED) : jamais actionnables, affichées comme « en revue ». */
  underReview: Finding[];
  safety: { highest: Severity | null; alerts: SafetyAlert[] };
  conflicts: Conflict[];
  dataIssues: DataIssue[];
  missingData: { fact: string; neededBy: string[] }[];
  /** Toutes les règles évaluées, quel que soit le résultat (traçabilité complète). */
  trace: Finding[];
  suppressionLog: { ruleId: string; applied: boolean; reason: string; by: string; at: string }[];
  metrics: EvaluationMetrics;
  disclaimer: string;
};
