/**
 * Références des règles et des seuils. Une référence pointe, quand c'est possible, vers l'unité vérifiée du RAG
 * (`ragId`) ; elle est relue dans le RAG à chaque phase qui l'utilise.
 */
import { ESC_2025_ASPIRINE, ESC_2025_T15 } from "./facteurs-aspirine";
import { ORADS_SOURCE } from "./orads";
import { RCOG_37A_PS_ANNEXE, RCOG_37A_PS_DOSES, RCOG_37A_PS_SEUIL_28, RCOG_37A_PS_SEUIL_T1 } from "./cotation-vte";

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

export const PAYNE_MINIPIERS_2014: SourceRef = {
  societe: "Payne et al., PLOS Medicine (étude de validation)",
  document: "miniPIERS risk prediction model, PLoS Med 2014;11(1):e1001589",
  annee: 2014,
  section: "équation finale du modèle et seuil ≥ 25 %",
  ragId: "PAYNE-MINIPIERS-2014-MODEL",
  force: "non applicable (modèle de prédiction, pas une recommandation)",
  niveauPreuve: "non gradé",
};

/**
 * Sources de chaque score d'Assist. Un score absent de ce registre n'a pas encore de source vérifiée : ses
 * suggestions ne passent pas la porte « pas de source, pas d'affichage » (appliquée à l'interface en phase 1B,
 * score par score, à mesure que les sources sont vérifiées dans le RAG).
 */
/** ESHRE 2025, stimulation ovarienne : évaluation du risque de forte réponse avant la stimulation (R121, GPP). */
export const ESHRE_OS_2025_R121: SourceRef = {
  societe: "ESHRE",
  document: "Ovarian stimulation for IVF/ICSI (ESHRE guideline 2025)",
  annee: 2025,
  section: "R121",
  ragId: "ESHRE-OS-2025-R121",
  force: "Good Practice Point",
  niveauPreuve: "avis d'experts, non gradé",
};

/** POSEIDON 2016 (F1000Research 2016;5:2911) : groupes 1 à 4, figure 1, vérifiée contre le RAG. */
export const POSEIDON_2016: SourceRef = {
  societe: "Groupe POSEIDON",
  document: "The novel POSEIDON stratification of low prognosis patients in ART (Humaidan et al., F1000Research 2016)",
  annee: 2016,
  section: "Figure 1",
  ragId: "POSEIDON-2016-G1",
  force: "classification de consensus",
  niveauPreuve: "non gradé",
};

export const SOURCES_SCORES: Record<string, SourceRef[]> = {
  POSEIDON: [POSEIDON_2016],
  OHSS_Risk: [ESHRE_OS_2025_R121],
  GDM_IADPSG: [OMS_DG_2013_R3, OMS_DG_2013_R2],
  miniPIERS: [PAYNE_MINIPIERS_2014],
  Aspirin_PE_ESC: [ESC_2025_ASPIRINE, ESC_2025_T15],
  ORADS_US: [ORADS_SOURCE],
  VTE_RCOG: [RCOG_37A_PS_ANNEXE, RCOG_37A_PS_SEUIL_T1, RCOG_37A_PS_SEUIL_28, RCOG_37A_PS_DOSES],
};

export type StatutSource = "source_verifiee" | "ecart" | "hors_rag" | "aucune";

/**
 * État des sources de chaque score d'Assist, établi par recherche dans le RAG le 29/11/2026 (phase 1B). Tant que la
 * décision n'est pas prise score par score, rien n'est masqué : l'état est affiché sous le score.
 */
export const ETAT_SOURCES: Record<string, { statut: StatutSource; note: string }> = {
  GDM_IADPSG: {
    statut: "source_verifiee",
    note: "Seuils OMS 2013 (identiques au CNGOF-SFD 2010). Écart sur les facteurs qui font proposer l'HGPO : le score retient IMC ≥ 30 et ATCD de césarienne ; le CNGOF-SFD 2010 (grade A) retient âge ≥ 35 ans, IMC ≥ 25, diabète d'un apparenté au 1er degré, ATCD de DG ou d'enfant macrosome. Diabète avéré à 2 h ≥ 11,1 mmol/L non distingué.",
  },
  Preterm_CL_Risk: {
    statut: "ecart",
    note: "NICE NG25 2022 (p. 8) : col ≤ 25 mm entre 16+0 et 24+0 SA. Le score utilise < 25 mm, une fenêtre 16-28 SA, et des seuils 15 et 35 mm ainsi qu'une dose de progestérone absents de cette source.",
  },
  miniPIERS: {
    statut: "source_verifiee",
    note: "Coefficients et seuil identiques à la publication. Modèle développé dans des pays à ressources limitées, sans calibration locale ; les conduites proposées ne viennent pas de cette source.",
  },
  FMF_T21_Combined: { statut: "hors_rag", note: "Aucun calcul local : renvoie au résultat du laboratoire ou au calculateur FMF." },
  FMF_PE_FirstTrimester: { statut: "hors_rag", note: "Aucun calcul local : renvoie au calculateur FMF officiel." },
  CPR: { statut: "aucune", note: "Centiles du rapport cérébro-placentaire codés sans source ; l'ISUOG Doppler 2021 du RAG ne décrit que la technique." },
  FGR_Staging: {
    statut: "aucune",
    note: "FIGO 2021 (dans le RAG) ne définit pas de stades I à IV : encadré 1 (définitions du RCIU précoce et tardif) et tableau 1 (surveillance et terme de naissance). La stadification utilisée n'a pas de source dans le RAG.",
  },
  VTE_RCOG: {
    statut: "source_verifiee",
    note: "Cotation, seuils et doses de l'annexe I amendée (RCOG 2026), vérifiés contre le RAG. Non encore recueillis : prééclampsie de la grossesse en cours ; score postnatal non calculé (module accouchement).",
  },
  BMI_Classification: {
    statut: "ecart",
    note: "OMS TRS 894 (2000), tableau 2.1 : bornes 18,5 / 25 / 30 / 35 / 40 conformes. Écarts : risque de comorbidité « augmenté » dès le surpoids (le score l'affiche faible), « obésité classe III » (le score dit « morbide ») ; les conduites proposées (folates, aspirine, HGPO) ne viennent pas de cette source.",
  },
  Aspirin_PE_ESC: {
    statut: "source_verifiee",
    note: "Référentiel retenu : ESC 2025 (décision du 29/11/2026). L'ACOG compte l'âge ≥ 35 ans comme facteur modéré ; l'OMS 2011 recommande 75 mg sans liste. AMP comptée pour FIV / ICSI. Maladie rénale chronique non recueillie.",
  },
  ORADS_US: {
    statut: "source_verifiee",
    note: "Catégories et risque de malignité de l'ACR O-RADS US 2020. La conduite par catégorie n'est pas encore sourcée.",
  },
  ROMA: {
    statut: "aucune",
    note: "Équation de Moore 2009 et seuils par technique absents du RAG. Seuils appliqués selon la technique de dosage renseignée avec les marqueurs (décision du 29/11/2026), identiques au calculateur ; sans technique, le score la demande.",
  },
  ADNEX_IOTA: { statut: "hors_rag", note: "Aucun calcul local : renvoie au calculateur officiel IOTA ADNEX (décision du 29/11/2026 ; l'équation locale du prototype est retirée)." },
  POP_Q: { statut: "aucune", note: "Stades de Bump 1996 absents du RAG (NICE NG123 cite le POP-Q sans le définir). Le stade 0 est approché (il exige tous les points à -3)." },
  PFDI_20_Scorer: { statut: "aucune", note: "Calcul des sous-scores (moyenne × 25, total 0-300) conforme à l'usage, mais Barber 2005 est absent du RAG et le seuil « ≥ 150 = élevé » n'a pas de source." },
  POSEIDON: { statut: "source_verifiee", note: "Seuils de la figure 1 (AMH 1,2 ng/mL, CFA 5, 35 ans, < 4 et 4 à 9 ovocytes). Écart signalé, non tranché : la figure ne dit pas comment classer une AMH et une CFA discordantes ; l'application retient une réserve basse si l'une des deux est basse." },
  OHSS_Risk: { statut: "source_verifiee", note: "Plus de score à points (seuils non sourcés, retirés le 30/11/2026) : repère ESHRE 2025 R121 et conduites en cas de forte réponse attendue (R014, R013, R114, R120, R119)." },
};
