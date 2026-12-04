/**
 * Moteur de règles cliniques HawaeMD : point d'entrée.
 * Documentation : docs/moteur-regles/ (audit, architecture, gouvernance, API).
 */
import { OBSTETRIQUE_RULES } from "./catalog/obstetrique";
import { DEBUT_GROSSESSE_RULES } from "./catalog/debut-grossesse";
import { GOVERNANCE_DECISIONS } from "./governance-decisions";
import { RuleRegistry } from "./registry";
import type { Rule } from "./types";

export const RULE_CATALOG: Rule[] = [...OBSTETRIQUE_RULES, ...DEBUT_GROSSESSE_RULES];

let registry: RuleRegistry | null = null;

/** Registre du catalogue versionné et des décisions de gouvernance (contrôlés au premier chargement). */
export function getRuleRegistry(): RuleRegistry {
  registry ??= new RuleRegistry(RULE_CATALOG, GOVERNANCE_DECISIONS);
  return registry;
}

export { RuleRegistry, validateRule } from "./registry";
export { evaluateRules, evaluateRule, runRuleTests, ENGINE_VERSION, DISCLAIMER } from "./engine";
export { buildFactSnapshot, snapshotFromInputs, FACT_CATALOG } from "./facts";
export { explain } from "./explain";
export { acknowledge, unacknowledged, type Acknowledgment } from "./safety";
export { THRESHOLDS, CONVENTIONS } from "./thresholds";
export type * from "./types";
