/**
 * Contrats du moteur clinique Python (moteur/), repris de moteur/docs/clinical_engine/schemas/ : seuls les champs
 * dont l'application a besoin sont typés ; le reste de l'évaluation est conservé tel quel.
 */

/** Une observation datée du cas (`case.schema.json`). Un champ inconnu n'est pas envoyé : le moteur le classe `not_documented`. */
export type MoteurObservation = {
  var: string;
  value?: number | string | boolean | null;
  unit?: string;
  status?: "recorded" | "unknown" | "not_performed" | "not_applicable" | "invalid";
  observed_at?: string;
  source?: string;
  dating_reference?: boolean;
  /** D8 : date de mesure non recueillie (champ de consultation daté par la sauvegarde du dossier). */
  date_approximate?: boolean;
};

export type MoteurCase = {
  /** Identifiant interne du dossier, jamais une donnée d'identité (le moteur le pseudonymise dans son audit). */
  patient_ref: string;
  reference_date: string;
  observations: MoteurObservation[];
};

export type MoteurQuote = { ref: string; quote: string; source_document_id: string } | null;

export type MoteurAlert = {
  alert_id: string;
  rule_id: string;
  kind: "emergency" | "alert";
  severity: string;
  outcome: string;
  message: string;
  quotes: MoteurQuote[];
  validation_status: string;
  acknowledged: boolean;
  possible_only: boolean;
};

export type MoteurAssessment = {
  engine: { version: string; ruleset_sha256: string; mode: "development" | "strict"; pending_rules_used: unknown };
  reference_date: string;
  alerts: MoteurAlert[];
  rules: { rule_id: string; version: string; outcome: string; missing: unknown[]; used: unknown[] }[];
  scores: { score_id: string; source_refs: unknown[]; [k: string]: unknown }[];
  recommendations: { rule_id: string; message: string; quotes: MoteurQuote[]; [k: string]: unknown }[];
  missing_information: { var: string; status: string; level: "mandatory" | "recommended"; needed_for: unknown }[];
  contradictions: { type: string; severity: string; resolution_status: string; [k: string]: unknown }[];
  differential: { presentation_id: string; triggered: boolean; [k: string]: unknown }[];
  disclaimer: string;
  assessment_sha256: string;
  [k: string]: unknown;
};

export type MoteurStatus = {
  rules_loaded: number;
  rules_rejected: unknown[];
  score_source_errors: unknown[];
  ruleset_sha256: string;
  mode: "development" | "strict";
};
