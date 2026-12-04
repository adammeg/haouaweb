/**
 * Journal des décisions de gouvernance clinique (versionné avec le code, jamais réécrit : on ajoute des lignes).
 *
 * Forme d'une décision :
 *   { ruleId, version, at, by, role: "clinical_reviewer" | "rule_admin" | "author", to, justification,
 *     referencesVerified?, testsPassed?, authoredBy? }
 * Le champ `from` est recalculé et contrôlé au chargement (transition interdite = erreur au démarrage et en test).
 * Pour suspendre une règle active : ajouter une ligne `to: "SUSPENDED"` (rôle clinical_reviewer ou rule_admin).
 */
import type { DecisionRequest } from "./governance";

const RELECTEUR = "Relecteur clinique HawaeMD (gynécologue-obstétricien responsable du projet)";
const AUTEUR = "Claude (assistant de développement)";

/**
 * 04/12/2026 : validation globale des 9 règles du lot obstétrique 1.0.0 par le relecteur clinique, donnée en une fois
 * (message « je les valide continue merci », en réponse au rapport qui présentait les règles, leurs sources, les
 * sévérités proposées et les deux conventions sans source). Approbation, puis activation demandée par le même message.
 */
const LOT_OBST_1 = ["OBS-HTA-001", "OBS-HTA-002", "OBS-ANE-001", "OBS-ANE-002", "OBS-DG-001", "OBS-DG-002", "OBS-COL-001", "OBS-URG-001", "OBS-BCF-001"];

/**
 * 04/12/2026 : validation des 3 règles du lot « début de grossesse » 1.0.0 (NICE NG126 1.8.7 à 1.8.9) par le relecteur
 * clinique (message « Je les valide », en réponse au rapport qui présentait ces règles, leurs sources, les sévérités
 * proposées, l'intervalle de 2 jours et le traitement des valeurs limites +63 % / -50 %). Approbation puis activation.
 */
const LOT_DEBUT_GROSSESSE_1 = ["EP-PUL-001", "EP-PUL-002", "EP-PUL-003"];

const decisions = (ruleIds: string[], at: [string, string], lot: string): DecisionRequest[] => ruleIds.flatMap((ruleId): DecisionRequest[] => [
  {
    ruleId, version: "1.0.0", at: at[0], by: RELECTEUR, role: "clinical_reviewer", to: "APPROVED",
    referencesVerified: true, testsPassed: true, authoredBy: AUTEUR,
    justification: `Validation globale du ${lot} (sources, seuils, sévérités proposées, conventions) par le relecteur clinique le 04/12/2026.`,
  },
  {
    ruleId, version: "1.0.0", at: at[1], by: RELECTEUR, role: "rule_admin", to: "ACTIVE",
    justification: "Activation demandée par le relecteur clinique avec la validation du 04/12/2026 ; tests du catalogue verts.",
  },
]);

/** Une approbation déclare `referencesVerified` et `testsPassed` (revérifiés par les tests du catalogue). */
export const GOVERNANCE_DECISIONS: DecisionRequest[] = [
  ...decisions(LOT_OBST_1, ["2026-12-04T20:00:00Z", "2026-12-04T20:01:00Z"], "lot obstétrique 1.0.0"),
  ...decisions(LOT_DEBUT_GROSSESSE_1, ["2026-12-04T21:00:00Z", "2026-12-04T21:01:00Z"], "lot début de grossesse 1.0.0"),
];

