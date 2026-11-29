/** Champs supprimés avant stockage dataset IA (données identifiantes). */
export const PII_PATIENT_FIELDS = new Set([
  "nom",
  "prenom",
  "tel",
  "cin",
  "profession",
  "ddn",
  // Donnée sensible, jamais exportée : dépistage des violences.
  "o_violences",
]);
