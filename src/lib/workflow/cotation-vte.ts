/**
 * Cotation du risque thromboembolique veineux pendant la grossesse : annexe I amendée de la RCOG Green-top
 * Guideline 37a (position statement RCOG, PDF du 10/09/2026), qui remplace l'annexe I de 2015. Les points, les seuils
 * et les doses viennent de cette source et sont vérifiés contre le RAG par `tests/workflow-vte.test.mjs` (libellé
 * imprimé et score de chaque facteur dans l'unité RCOG-GTG37A-PS-K01). Aucune valeur n'est en dur dans le score.
 */
import type { SourceRef } from "./sources";

const PS = {
  societe: "RCOG",
  document: "Green-top Guideline No. 37a, position statement (annexe I amendée)",
  annee: 2026,
  force: "position statement non gradée",
  niveauPreuve: "non gradé",
} as const;

export const RCOG_37A_PS_ANNEXE: SourceRef = { ...PS, section: "annexe I amendée, facteurs de risque et scores (p. 3-4)", ragId: "RCOG-GTG37A-PS-K01" };
export const RCOG_37A_PS_SEUIL_T1: SourceRef = { ...PS, section: "annexe I, score ≥ 4 antenatal", ragId: "RCOG-GTG37A-PS-RA1" };
export const RCOG_37A_PS_SEUIL_28: SourceRef = { ...PS, section: "annexe I, score 3 antenatal", ragId: "RCOG-GTG37A-PS-RA2" };
export const RCOG_37A_PS_SEUIL_POST: SourceRef = { ...PS, section: "annexe I, score ≥ 2 postnatal", ragId: "RCOG-GTG37A-PS-RA3" };
export const RCOG_37A_PS_HOSP: SourceRef = { ...PS, section: "annexe I, hospitalisation antenatale", ragId: "RCOG-GTG37A-PS-RA4" };
export const RCOG_37A_PS_DOSES: SourceRef = { ...PS, section: "tableau 1, doses prophylactiques d'HBPM", ragId: "RCOG-GTG37A-PS-K02" };
export const RCOG_37A_PS_IMC50: SourceRef = { ...PS, section: "IMC ≥ 50 kg/m²", ragId: "RCOG-GTG37A-PS-R1" };
/** GTG 37a 2015, recommandation sur les anticorps antiphospholipides chez la femme asymptomatique (thrombophilie à bas risque). */
export const RCOG_37A_2015_APL: SourceRef = {
  societe: "RCOG",
  document: "Green-top Guideline No. 37a (2015)",
  annee: 2015,
  section: "anticorps antiphospholipides, femme sans antécédent de MTEV",
  ragId: "RCOG-GTG37A-2015-R052",
};

export type PhaseVte = "antenatal" | "postnatal" | "les_deux";

export type FacteurVte = {
  id: string;
  /** Libellé français affiché dans Assist. */
  libelle: string;
  /** Intitulé tel qu'imprimé dans l'annexe I (sert au test de concordance avec le RAG). */
  intituleSource: string;
  points: number;
  /** Score tel qu'imprimé (avec sa note *, †, ‡). */
  scoreImprime: string;
  groupe: "preexistant" | "obstetrical" | "transitoire";
  phase: PhaseVte;
};

export const VERSION_COTATION_VTE = "rcog-37a-ps-2026";

export const FACTEURS_VTE: Record<string, FacteurVte> = {
  atcd_mtev: { id: "atcd_mtev", libelle: "Antécédent de MTEV", intituleSource: "Previous VTE (except a single event related to major surgery)", points: 4, scoreImprime: "4", groupe: "preexistant", phase: "les_deux" },
  atcd_mtev_chirurgie: { id: "atcd_mtev_chirurgie", libelle: "MTEV unique provoquée par une chirurgie majeure", intituleSource: "Previous VTE provoked by major surgery", points: 3, scoreImprime: "3", groupe: "preexistant", phase: "les_deux" },
  thrombophilie_haut_risque: { id: "thrombophilie_haut_risque", libelle: "Thrombophilie à haut risque", intituleSource: "Known high-risk thrombophilia", points: 3, scoreImprime: "3", groupe: "preexistant", phase: "les_deux" },
  comorbidite: { id: "comorbidite", libelle: "Comorbidité (cancer, insuffisance cardiaque, lupus actif, MICI, polyarthropathie inflammatoire, syndrome néphrotique, diabète de type 1 avec néphropathie, drépanocytose, toxicomanie IV)", intituleSource: "Medical comorbidities", points: 3, scoreImprime: "3", groupe: "preexistant", phase: "les_deux" },
  atcd_familial: { id: "atcd_familial", libelle: "MTEV non provoquée ou liée aux estrogènes chez un apparenté du 1er degré", intituleSource: "Family history of unprovoked or estrogen-related VTE in first-degree relative", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  thrombophilie_bas_risque: { id: "thrombophilie_bas_risque", libelle: "Thrombophilie à bas risque (sans MTEV)", intituleSource: "Known low risk thrombophilia (no VTE)", points: 1, scoreImprime: "1*", groupe: "preexistant", phase: "les_deux" },
  age: { id: "age", libelle: "Âge > 35 ans", intituleSource: "Age (> 35 years)", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  imc_30_39: { id: "imc_30_39", libelle: "IMC 30-39 kg/m²", intituleSource: "BMI 30–39 kg/m2†", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  imc_40_49: { id: "imc_40_49", libelle: "IMC 40-49 kg/m²", intituleSource: "BMI 40–49 kg/m2†", points: 2, scoreImprime: "2", groupe: "preexistant", phase: "les_deux" },
  imc_50: { id: "imc_50", libelle: "IMC ≥ 50 kg/m²", intituleSource: "BMI ≥ 50 kg/m2†", points: 4, scoreImprime: "4", groupe: "preexistant", phase: "les_deux" },
  parite: { id: "parite", libelle: "Parité ≥ 3", intituleSource: "Parity ≥ 3", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  tabac: { id: "tabac", libelle: "Tabagisme", intituleSource: "Smoker", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  varices: { id: "varices", libelle: "Varices importantes", intituleSource: "Gross varicose veins", points: 1, scoreImprime: "1", groupe: "preexistant", phase: "les_deux" },
  preeclampsie: { id: "preeclampsie", libelle: "Prééclampsie (grossesse en cours)", intituleSource: "Pre-eclampsia in current pregnancy", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "les_deux" },
  amp: { id: "amp", libelle: "AMP / FIV (antenatal seulement)", intituleSource: "Assisted reproduction/In vitro fertilisation (antenatal only)", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "antenatal" },
  grossesse_multiple: { id: "grossesse_multiple", libelle: "Grossesse multiple", intituleSource: "Multiple pregnancy", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "les_deux" },
  cesarienne_travail: { id: "cesarienne_travail", libelle: "Césarienne pendant le travail", intituleSource: "Caesarean section in labour", points: 2, scoreImprime: "2", groupe: "obstetrical", phase: "postnatal" },
  cesarienne_programmee: { id: "cesarienne_programmee", libelle: "Césarienne programmée", intituleSource: "Elective caesarean birth", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  extraction_instrumentale: { id: "extraction_instrumentale", libelle: "Extraction instrumentale médiopelvienne ou avec rotation", intituleSource: "Mid-cavity or rotational operative birth", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  travail_prolonge: { id: "travail_prolonge", libelle: "Travail prolongé (> 24 h)", intituleSource: "Prolonged labour (> 24 hours)", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  hpp: { id: "hpp", libelle: "Hémorragie du post-partum (> 1 L ou transfusion)", intituleSource: "Postpartum haemorrhage (> 1 litre or transfusion)", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  premature: { id: "premature", libelle: "Accouchement prématuré < 37+0 SA (grossesse en cours)", intituleSource: "Preterm birth < 37+0 weeks of gestation in current pregnancy", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  mort_foetale: { id: "mort_foetale", libelle: "Mort fœtale (grossesse en cours)", intituleSource: "Stillbirth in current pregnancy", points: 1, scoreImprime: "1", groupe: "obstetrical", phase: "postnatal" },
  chirurgie: { id: "chirurgie", libelle: "Chirurgie pendant la grossesse ou le post-partum (hors réparation immédiate du périnée)", intituleSource: "Any surgical procedure in pregnancy or puerperium, except immediate repair of the perineum", points: 4, scoreImprime: "4‡", groupe: "transitoire", phase: "les_deux" },
  hyperemese: { id: "hyperemese", libelle: "Hyperemesis", intituleSource: "Hyperemesis", points: 3, scoreImprime: "3", groupe: "transitoire", phase: "les_deux" },
  sho: { id: "sho", libelle: "Syndrome d'hyperstimulation ovarienne (actuel)", intituleSource: "Ovarian hyperstimulation syndrome", points: 4, scoreImprime: "4‡", groupe: "transitoire", phase: "les_deux" },
  infection: { id: "infection", libelle: "Infection systémique en cours (antibiotiques IV ou hospitalisation)", intituleSource: "Current systemic infection (requiring intravenous antibiotics or admission to hospital)", points: 4, scoreImprime: "4‡", groupe: "transitoire", phase: "les_deux" },
  immobilisation: { id: "immobilisation", libelle: "Immobilisation, déshydratation", intituleSource: "Immobility, dehydration", points: 4, scoreImprime: "4‡", groupe: "transitoire", phase: "les_deux" },
};

/** Seuils de l'annexe I (score total). */
export const SEUILS_VTE = {
  antenatal_t1: { valeur: 4, libelle: "Score ≥ 4 antenatal : envisager une thromboprophylaxie dès le 1er trimestre", source: RCOG_37A_PS_SEUIL_T1 },
  antenatal_28: { valeur: 3, libelle: "Score 3 antenatal : envisager une thromboprophylaxie à partir de 28 SA", source: RCOG_37A_PS_SEUIL_28 },
  postnatal: { valeur: 2, libelle: "Score ≥ 2 postnatal : envisager une thromboprophylaxie d'au moins 10 jours", source: RCOG_37A_PS_SEUIL_POST },
} as const;

/** Bornes d'IMC de l'annexe I (kg/m²). */
export const IMC_VTE = { classe1: 30, classe2: 40, classe3: 50 } as const;

/** Tableau 1 : doses prophylactiques d'HBPM selon le poids (antenatal et postnatal). */
export const DOSES_HBPM: { poidsMaxExclu: number | null; libelle: string; enoxaparine: string; dalteparine: string; tinzaparine: string }[] = [
  { poidsMaxExclu: 100, libelle: "< 100 kg", enoxaparine: "40 mg/j", dalteparine: "5000 UI/j", tinzaparine: "4500 UI/j" },
  { poidsMaxExclu: 130, libelle: "100-129 kg", enoxaparine: "60 mg/j*", dalteparine: "7500 UI/j", tinzaparine: "7000 UI/j*" },
  { poidsMaxExclu: 170, libelle: "130-169 kg", enoxaparine: "80 mg/j*", dalteparine: "10 000 UI/j", tinzaparine: "9000 UI/j*" },
  { poidsMaxExclu: null, libelle: "≥ 170 kg", enoxaparine: "0,6 mg/kg/j*", dalteparine: "75 UI/kg/j", tinzaparine: "75 UI/kg/j*" },
];
export const NOTE_DOSES = "* dose pouvant être répartie en deux injections";

export const NOTES_VTE = {
  thrombophilie_bas_risque_familial:
    "Thrombophilie à bas risque et antécédent familial de MTEV au 1er degré : prophylaxie post-partum prolongée 6 semaines.",
  transitoire: "Facteur transitoire (‡) : HBPM débutée et poursuivie tant que le facteur persiste, puis 7 jours.",
  hospitalisation:
    "Hospitalisation pour hyperemesis ou autre cause transitoire d'immobilisation : HBPM pendant toute la durée du risque, puis une semaine après sa résolution.",
  imc50: "IMC ≥ 50 kg/m² au début de grossesse : HBPM pendant la grossesse et 6 semaines après l'accouchement.",
  saignement: "Risque hémorragique identifié : balance bénéfice-risque à discuter avec un hématologue expert de la grossesse.",
} as const;

export function doseHbpm(poidsKg: number | null | undefined) {
  if (poidsKg == null || !(poidsKg > 0)) return null;
  return DOSES_HBPM.find((d) => d.poidsMaxExclu == null || poidsKg < d.poidsMaxExclu) ?? null;
}
