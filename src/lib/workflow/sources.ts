/**
 * Références des règles et des seuils. Une référence pointe, quand c'est possible, vers l'unité vérifiée du RAG
 * (`ragId`) ; elle est relue dans le RAG à chaque phase qui l'utilise.
 */
export type SourceRef = {
  societe: string;
  document: string;
  annee: number;
  /** Section, numéro de recommandation ou page. */
  section: string;
  ragId?: string;
  /** Force de recommandation et niveau de preuve tels que publiés (jamais convertis d'un système à l'autre). */
  force?: string;
  niveauPreuve?: string;
};

export const OMS_DG_2013_R2: SourceRef = {
  societe: "OMS",
  document: "Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy (WHO/NMH/MND/13.2)",
  annee: 2013,
  section: "recommandation 2, p. 36",
  ragId: "WHO-GDM-DIAG-2013-R2",
  force: "not evaluated",
  niveauPreuve: "not graded",
};

export const OMS_DG_2013_R3: SourceRef = {
  ...OMS_DG_2013_R2,
  section: "recommandation 3, p. 37",
  ragId: "WHO-GDM-DIAG-2013-R3",
  force: "weak",
  niveauPreuve: "very low",
};

/**
 * Sources de chaque score d'Assist. Un score absent de ce registre n'a pas encore de source vérifiée : ses
 * suggestions ne passent pas la porte « pas de source, pas d'affichage » (appliquée à l'interface en phase 1B,
 * score par score, à mesure que les sources sont vérifiées dans le RAG).
 */
export const SOURCES_SCORES: Record<string, SourceRef[]> = {
  GDM_IADPSG: [OMS_DG_2013_R3, OMS_DG_2013_R2],
};
