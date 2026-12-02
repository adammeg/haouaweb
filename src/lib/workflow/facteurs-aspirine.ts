/**
 * Facteurs de risque de prééclampsie et règle de l'aspirine : ESC 2025 (maladies cardiovasculaires et grossesse),
 * tableau 15 et recommandation du tableau 13. Référentiel retenu par le médecin le 29/11/2026 (schéma du § 6.2 validé).
 * Libellés imprimés et règle vérifiés contre le RAG par `tests/workflow-aspirine.test.mjs`.
 */
import type { SourceRef } from "./sources";

export const ESC_2025_T15: SourceRef = {
  societe: "ESC",
  document: "2025 ESC Guidelines for the management of cardiovascular disease and pregnancy",
  annee: 2025,
  section: "tableau 15, facteurs de risque de prééclampsie (p. 4517)",
  ragId: "ESC-CVD-PREG-2025-T15",
  force: "information, non gradée",
  niveauPreuve: "non gradé",
};

export const ESC_2025_ASPIRINE: SourceRef = {
  societe: "ESC",
  document: "2025 ESC Guidelines for the management of cardiovascular disease and pregnancy",
  annee: 2025,
  section: "tableau 13 de recommandations, aspirine à faible dose (p. 4521)",
  ragId: "ESC-CVD-PREG-2025-RT13-03",
  force: "classe I",
  niveauPreuve: "A",
};

export type FacteurPe = { id: string; libelle: string; intituleSource: string; niveau: "eleve" | "modere" };

export const FACTEURS_PE: FacteurPe[] = [
  { id: "atcd_hta_grossesse", libelle: "HTA gravidique ou prééclampsie lors d'une grossesse précédente", intituleSource: "Hypertensive disorders during a previous pregnancy", niveau: "eleve" },
  { id: "hta_chronique", libelle: "HTA chronique", intituleSource: "Chronic hypertension", niveau: "eleve" },
  { id: "mrc", libelle: "Maladie rénale chronique", intituleSource: "Chronic kidney disease", niveau: "eleve" },
  { id: "diabete", libelle: "Diabète de type 1 ou 2", intituleSource: "Type 1 or type 2 diabetes mellitus", niveau: "eleve" },
  { id: "auto_immun", libelle: "Lupus ou syndrome des antiphospholipides", intituleSource: "Autoimmune diseases such as systemic lupus erythematosus or antiphospholipid syndrome", niveau: "eleve" },
  { id: "amp", libelle: "AMP pour cette grossesse", intituleSource: "Assisted reproductive therapy in the current pregnancy", niveau: "eleve" },
  { id: "nulliparite", libelle: "Nulliparité", intituleSource: "Nulliparity", niveau: "modere" },
  { id: "age_40", libelle: "Âge ≥ 40 ans", intituleSource: "Age ≥40 years", niveau: "modere" },
  { id: "intervalle_10", libelle: "Intervalle > 10 ans depuis la dernière grossesse", intituleSource: "Pregnancy interval of more than 10 years", niveau: "modere" },
  { id: "imc_35", libelle: "IMC ≥ 35 kg/m² en début de grossesse", intituleSource: "BMI ≥35 kg/m2 at the first visit", niveau: "modere" },
  { id: "atcd_familial", libelle: "Prééclampsie familiale", intituleSource: "Family history of pre-eclampsia", niveau: "modere" },
  { id: "multiple", libelle: "Grossesse multiple", intituleSource: "Multi-foetal pregnancy", niveau: "modere" },
];

/** Seuils numériques des facteurs modérés et de la règle (tels qu'imprimés). */
export const SEUILS_ASPIRINE = {
  age: 40,
  imc: 35,
  intervalleAnnees: 10,
  minEleves: 1,
  minModeres: 2,
  dose: "75-150 mg/j",
  fenetre: "de 12 à 36-37 SA",
} as const;
