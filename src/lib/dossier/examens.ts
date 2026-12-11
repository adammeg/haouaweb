import type { ExamEntry, PatientSnapshot } from "@/types/domain";
import { O_DV_FLUX, O_EDF, O_GRP, O_RUBEO, O_TOXO } from "@/lib/dossier/anamnese-config";
import { appendSocleLog } from "@/lib/dossier/socle";
import { ORADS_CATEGORIES } from "@/lib/workflow/orads";
import { MYOME_TYPES } from "@/lib/workflow/saignements";
import { computeBiometryPercentile, type SalomonKey } from "@/lib/t2-echo/salomon";

/**
 * Examens datés (étape 2 de la refonte, docs/refonte-dossier-etape-2-examens-dates.md).
 * Un examen garde sa date et ses valeurs ; la valeur la plus récente de chaque analyse est recopiée
 * dans les champs historiques du dossier pour que scores, alertes, Hawae et PDF restent inchangés.
 */

type Key = keyof PatientSnapshot & string;
type Option = { value: string; label: string };

export type Analyte = {
  id: string;
  label: string;
  unit?: string;
  options?: Option[];
  /** Texte libre (description) plutôt qu'une valeur numérique. */
  text?: boolean;
  /** Champs du dossier qui reçoivent la valeur la plus récente (tous les doublons, pour qu'aucun ne reste périmé). */
  targets: Key[];
  /** Valeur gardée seulement dans l'examen daté (aucun champ du dossier, choix explicite). */
  examOnly?: boolean;
  placeholder?: string;
};

const NEG_POS: Option[] = [
  { value: "neg", label: "Négatif" },
  { value: "pos", label: "Positif" },
];

export const ANALYTES: Record<string, Analyte> = {
  groupe: { id: "groupe", label: "Groupe / Rhésus", options: O_GRP, targets: ["o_grp"] },
  rai: {
    id: "rai",
    label: "RAI",
    options: [...NEG_POS, { value: "nd", label: "Non dosée" }],
    targets: ["o_rai"],
  },
  toxo: { id: "toxo", label: "Toxoplasmose", options: O_TOXO, targets: ["o_toxo"] },
  rubeole: { id: "rubeole", label: "Rubéole", options: O_RUBEO, targets: ["o_rubeo"] },
  hbs: { id: "hbs", label: "Ag HBs", options: NEG_POS, targets: ["o_hbv"] },
  vih: { id: "vih", label: "VIH", options: [...NEG_POS, { value: "nd", label: "Non dosé" }], targets: ["o_vih"] },
  syphilis: { id: "syphilis", label: "Syphilis (TPHA/VDRL)", options: NEG_POS, targets: ["bio_syphilis"] },
  ecbu: {
    id: "ecbu",
    label: "ECBU",
    options: [
      { value: "norm", label: "Stérile / normal" },
      { value: "pos", label: "Positif" },
    ],
    targets: ["o_ecbu"],
  },
  sgb: { id: "sgb", label: "Prélèvement vaginal (strepto B)", options: NEG_POS, targets: ["bio_sgb"] },
  hb: { id: "hb", label: "Hémoglobine", unit: "g/dL", targets: ["bio_hb", "o_hb"], placeholder: "11.8" },
  vgm: { id: "vgm", label: "VGM", unit: "fL", targets: ["bio_vgm"] },
  gb: { id: "gb", label: "Globules blancs", unit: "G/L", targets: ["bio_gb"] },
  plq: { id: "plq", label: "Plaquettes", unit: "G/L", targets: ["bio_plq"] },
  ferritine: { id: "ferritine", label: "Ferritine", unit: "µg/L", targets: ["bio_ferritine"] },
  gly: { id: "gly", label: "Glycémie à jeun", unit: "g/L", targets: ["bio_gly", "o_gly"], placeholder: "0.85" },
  hgpo0: { id: "hgpo0", label: "HGPO 75 g : à jeun", unit: "g/L", targets: ["bio_gly", "o_gly"] },
  hgpo1: { id: "hgpo1", label: "HGPO 75 g : 1 h", unit: "g/L", targets: ["bio_hgpo1", "o_hgpo_t1"] },
  hgpo2: { id: "hgpo2", label: "HGPO 75 g : 2 h", unit: "g/L", targets: ["bio_hgpo2", "o_hgpo_t2"] },
  hba1c: { id: "hba1c", label: "HbA1c", unit: "%", targets: ["bio_hba1c"] },
  asat: { id: "asat", label: "ASAT", unit: "UI/L", targets: ["bio_asat"] },
  alat: { id: "alat", label: "ALAT", unit: "UI/L", targets: ["bio_alat"] },
  creat: { id: "creat", label: "Créatinine", unit: "mg/L", targets: ["bio_creatinine"] },
  urique: { id: "urique", label: "Acide urique", unit: "mg/L", targets: ["bio_urique"] },
  proteinurie: { id: "proteinurie", label: "Protéinurie des 24 h", unit: "g/24 h", targets: ["bio_proteinurie"] },
  sflt: { id: "sflt", label: "Rapport sFlt-1/PlGF", targets: ["bio_sflt_plgf"] },
  crp: { id: "crp", label: "CRP", unit: "mg/L", targets: ["bio_crp"] },
  tp: { id: "tp", label: "TP", unit: "%", targets: ["bio_tp"] },
  tca: { id: "tca", label: "TCA (ratio)", targets: ["bio_tca"] },
  fibri: { id: "fibri", label: "Fibrinogène", unit: "g/L", targets: ["bio_fibri"] },
  ddimeres: { id: "ddimeres", label: "D-dimères", unit: "µg/L", targets: ["bio_ddimeres"] },
  fsh: { id: "fsh", label: "FSH", unit: "UI/L", targets: ["bio_fsh"] },
  lh: { id: "lh", label: "LH", unit: "UI/L", targets: ["bio_lh"] },
  e2: { id: "e2", label: "Estradiol (E2)", unit: "pg/mL", targets: ["bio_e2"] },
  amh: { id: "amh", label: "AMH", unit: "ng/mL", targets: ["bio_amh", "i_amh_ngml"] },
  prl: { id: "prl", label: "Prolactine", unit: "mUI/L", targets: ["bio_prl"] },
  prog: { id: "prog", label: "Progestérone", unit: "ng/mL", targets: ["bio_prog"] },
  testo: { id: "testo", label: "Testostérone", unit: "ng/mL", targets: ["bio_testo"] },
  dheas: { id: "dheas", label: "DHEAS", unit: "µg/dL", targets: ["bio_dheas"] },
  tsh: { id: "tsh", label: "TSH", unit: "mUI/L", targets: ["bio_tsh"] },
  /** Sérologie VHC : valeur gardée dans l'examen daté uniquement (aucun champ du dossier). */
  vhc: { id: "vhc", label: "Sérologie VHC", options: NEG_POS, targets: [], examOnly: true },
  t4l: { id: "t4l", label: "T4 libre", unit: "pmol/L", targets: ["bio_t4l"] },
  bhcg: { id: "bhcg", label: "βhCG", unit: "UI/L", targets: ["bio_bhcg"] },
  ca125: { id: "ca125", label: "CA-125", unit: "UI/mL", targets: ["bio_ca125", "i_ca125"] },
  he4: { id: "he4", label: "HE4", unit: "pmol/L", targets: ["bio_he4", "g_he4", "i_he4_inf"] },
  // Spermogramme (phase 3, incrément 3) : paramètres de la table 8.3 de l'OMS 2021 ; valeurs gardées dans l'examen daté.
  sp_volume: { id: "sp_volume", label: "Volume", unit: "mL", targets: [], examOnly: true },
  sp_concentration: { id: "sp_concentration", label: "Concentration", unit: "M/mL", targets: [], examOnly: true },
  sp_total: { id: "sp_total", label: "Nombre total", unit: "M/éjaculat", targets: [], examOnly: true },
  sp_mob_totale: { id: "sp_mob_totale", label: "Mobilité totale (PR + NP)", unit: "%", targets: [], examOnly: true },
  sp_mob_prog: { id: "sp_mob_prog", label: "Mobilité progressive (PR)", unit: "%", targets: [], examOnly: true },
  sp_vitalite: { id: "sp_vitalite", label: "Vitalité", unit: "%", targets: [], examOnly: true },
  sp_formes: { id: "sp_formes", label: "Formes typiques", unit: "%", targets: [], examOnly: true },
  /** Caryotype (texte du compte rendu), femme ou homme. */
  caryotype: { id: "caryotype", label: "Caryotype", text: true, targets: [], examOnly: true },
  /** Marqueurs germinaux (RCOG GTG 62, R002) : valeurs gardées dans l'examen daté. */
  afp: { id: "afp", label: "AFP", unit: "ng/mL", targets: [], examOnly: true },
  ldh: { id: "ldh", label: "LDH", unit: "UI/L", targets: [], examOnly: true },
  // Dépistage du col (phase 2, incrément 3 ; arbres CNGOF 2025). Valeurs gardées dans l'examen daté.
  col_test: { id: "col_test", label: "Examen", options: [{ value: "cytologie", label: "Cytologie" }, { value: "hpv", label: "Test HPV" }, { value: "cotest", label: "Cytologie + test HPV" }], targets: [], examOnly: true },
  col_contexte: { id: "col_contexte", label: "Cytologie", options: [{ value: "initiale", label: "Initiale" }, { value: "reflexe", label: "Réflexe sur test HPV positif" }], targets: [], examOnly: true },
  col_hpv: { id: "col_hpv", label: "Test HPV", options: [{ value: "negatif", label: "Négatif" }, { value: "hpv16", label: "Positif HPV 16" }, { value: "hpv18", label: "Positif HPV 18" }, { value: "autres", label: "Positif, autres HPV à haut risque" }, { value: "positif", label: "Positif (génotype non précisé)" }], targets: [], examOnly: true },
  col_cyto: { id: "col_cyto", label: "Résultat cytologique", options: [{ value: "negative", label: "Négative" }, { value: "ascus", label: "ASC-US" }, { value: "lsil", label: "LSIL" }, { value: "asch", label: "ASC-H" }, { value: "agc", label: "AGC" }, { value: "hsil", label: "HSIL" }, { value: "inadequate", label: "Non interprétable" }], targets: [], examOnly: true },
  col_colpo: { id: "col_colpo", label: "Colposcopie", options: [{ value: "normale_jonction_vue", label: "Normale, jonction vue" }, { value: "jonction_non_vue", label: "Jonction non vue" }, { value: "anormale", label: "Anormale" }], targets: [], examOnly: true },
  col_histo: { id: "col_histo", label: "Histologie", options: [{ value: "lsil_ou_normal", label: "Normale ou lésion de bas grade" }, { value: "hsil", label: "Lésion de haut grade (HSIL)" }, { value: "ais", label: "Adénocarcinome in situ" }, { value: "invasif", label: "Invasif" }], targets: [], examOnly: true },
  col_grossesse: { id: "col_grossesse", label: "Grossesse en cours", options: [{ value: "non", label: "Non" }, { value: "oui", label: "Oui" }], targets: [], examOnly: true },
  /** Étape programmée « <branche CNGOF>|<mois> », choisie dans la carte du col. */
  col_suivi: { id: "col_suivi", label: "Étape programmée", text: true, targets: [], examOnly: true },
  /** Technique de dosage HE4 / CA-125 : choisit les seuils du ROMA (décision du médecin du 29/11/2026). Examen daté seulement. */
  roma_technique: {
    id: "roma_technique",
    label: "Technique de dosage (ROMA)",
    options: [
      { value: "roche", label: "Roche Elecsys" },
      { value: "abbott", label: "Abbott Architect" },
      { value: "fujirebio", label: "Fujirebio EIA" },
    ],
    targets: [],
    examOnly: true,
  },
};

const PRESENT_ABSENT: Option[] = [
  { value: "presente", label: "Présente" },
  { value: "absente", label: "Absente" },
];
const BPP = (normal: string, abnormal: string): Option[] => [
  { value: "1", label: `${normal} (2)` },
  { value: "0", label: `${abnormal} (0)` },
];

/**
 * Mesures échographiques. Les champs cibles sont ceux que lisent déjà les scores ; une mesure sans
 * cible est conservée dans l'examen et affichée, sans alimenter de calcul.
 */
/** Signe échographique : présent / absent / non évalué. */
function SIGNE(): Option[] {
  return [
    { value: "present", label: "Présent" },
    { value: "absent", label: "Absent" },
    { value: "non_evalue", label: "Non évalué" },
  ];
}

/** Normal / anormal / non vu (un organe non vu n'est jamais compté comme normal). */
function NORMAL_ANORMAL(normal = "Normal", anormal = "Anormal"): Option[] {
  return [
    { value: "normal", label: normal },
    { value: "anormal", label: anormal },
    { value: "non_vu", label: "Non vu" },
  ];
}

export const ECHO_MEASURES: Record<string, Analyte> = {
  localisation: {
    id: "localisation",
    label: "Localisation",
    options: [
      { value: "intra", label: "Intra-utérine" },
      { value: "extra", label: "Extra-utérine suspectée" },
      { value: "indet", label: "Indéterminée" },
    ],
    targets: [],
  },
  nb_embryons: {
    id: "nb_embryons",
    label: "Nombre d'embryons",
    options: [
      { value: "1", label: "Unique" },
      { value: "2", label: "Gémellaire" },
      { value: "3", label: "Trois ou plus" },
    ],
    targets: [],
  },
  sac: { id: "sac", label: "Sac gestationnel", unit: "mm", targets: [] },
  lcc: { id: "lcc", label: "LCC", unit: "mm", targets: ["o_lcc"] },
  terme_echo: { id: "terme_echo", label: "Terme échographique (SA + j)", text: true, placeholder: "12+3", targets: [] },
  activite_cardiaque: { id: "activite_cardiaque", label: "Activité cardiaque", options: PRESENT_ABSENT, targets: [] },
  // Écho du 1er trimestre, 11 à 13 SA + 6 j (ISUOG 2023 ; HAS 2016 encadré 4). Les mesures du dépistage alimentent les
  // champs déjà lus par les calculs FMF (o_nt, o_os_nasal, o_dv_flux, o_uta_ip_g/d) : aucun nouveau champ de dossier.
  chorionicite: {
    id: "chorionicite",
    label: "Chorionicité / amnionicité (si grossesse multiple)",
    options: [
      { value: "bcba", label: "Bichoriale biamniotique" },
      { value: "mcba", label: "Monochoriale biamniotique" },
      { value: "mcma", label: "Monochoriale monoamniotique" },
      { value: "na", label: "Non applicable (grossesse unique)" },
    ],
    targets: [],
  },
  fc: { id: "fc", label: "Fréquence cardiaque fœtale", unit: "bpm", targets: [] },
  cn: { id: "cn", label: "Clarté nucale", unit: "mm", targets: ["o_nt"] },
  os_nasal: {
    id: "os_nasal",
    label: "Os nasal",
    options: [
      { value: "present", label: "Présent" },
      { value: "absent", label: "Absent" },
      { value: "nd", label: "Non vu" },
    ],
    targets: ["o_os_nasal"],
  },
  dv: { id: "dv", label: "Ductus venosus", options: O_DV_FLUX.filter((o) => o.value), targets: ["o_dv_flux"] },
  regurg_tricuspide: { id: "regurg_tricuspide", label: "Régurgitation tricuspide", options: NORMAL_ANORMAL("Absente", "Présente"), targets: [] },
  crane: { id: "crane", label: "Crâne et cerveau", options: NORMAL_ANORMAL(), targets: [] },
  paroi: { id: "paroi", label: "Paroi abdominale", options: NORMAL_ANORMAL(), targets: [] },
  membres: { id: "membres", label: "Membres", options: NORMAL_ANORMAL(), targets: [] },
  uta_ip_g: { id: "uta_ip_g", label: "IP artère utérine gauche", targets: ["o_uta_ip_g"] },
  uta_ip_d: { id: "uta_ip_d", label: "IP artère utérine droite", targets: ["o_uta_ip_d"] },
  annexes: { id: "annexes", label: "Annexes", text: true, targets: [] },
  // Écho ciblée accreta (NICE NG192 1.2.7 : écho de gris + Doppler couleur vers 28 SA). Signes : présent / absent / non évalué.
  placenta_pas: {
    id: "placenta_pas",
    label: "Placenta",
    options: [
      { value: "praevia_recouvrant", label: "Praevia recouvrant" },
      { value: "praevia_marginal", label: "Praevia marginal" },
      { value: "bas_insere", label: "Bas inséré" },
      { value: "normal", label: "Normalement inséré" },
    ],
    targets: [],
  },
  placenta_face: {
    id: "placenta_face",
    label: "Face",
    options: [
      { value: "anterieure", label: "Antérieure" },
      { value: "posterieure", label: "Postérieure" },
      { value: "laterale", label: "Latérale" },
    ],
    targets: [],
  },
  pas_lacunes: { id: "pas_lacunes", label: "Lacunes placentaires", options: SIGNE(), targets: [] },
  pas_lisere: { id: "pas_lisere", label: "Perte du liseré clair", options: SIGNE(), targets: [] },
  pas_myometre: { id: "pas_myometre", label: "Amincissement myométrial", options: SIGNE(), targets: [] },
  pas_vessie: { id: "pas_vessie", label: "Interruption de la paroi vésicale", options: SIGNE(), targets: [] },
  pas_hypervasc: { id: "pas_hypervasc", label: "Hypervascularisation utéro-vésicale", options: SIGNE(), targets: [] },
  pas_bombement: { id: "pas_bombement", label: "Bombement placentaire", options: SIGNE(), targets: [] },
  pas_pontants: { id: "pas_pontants", label: "Vaisseaux pontants", options: SIGNE(), targets: [] },
  pas_conclusion: {
    id: "pas_conclusion",
    label: "Conclusion",
    options: [
      { value: "non_suspecte", label: "Accreta non suspecté" },
      { value: "douteux", label: "Douteux" },
      { value: "suspecte", label: "Accreta suspecté" },
    ],
    targets: [],
  },
  irm_conclusion: {
    id: "irm_conclusion",
    label: "Conclusion de l'IRM",
    options: [
      { value: "non_suspecte", label: "Pas d'argument pour un accreta" },
      { value: "douteux", label: "Douteux" },
      { value: "suspecte", label: "Accreta suspecté" },
    ],
    targets: [],
  },
  irm_invasion: { id: "irm_invasion", label: "Profondeur d'invasion, paramètres, vessie", text: true, targets: [] },
  bip: { id: "bip", label: "BIP", unit: "mm", targets: ["o_bip"] },
  pc: { id: "pc", label: "PC", unit: "mm", targets: ["o_pc"] },
  ca: { id: "ca", label: "CA", unit: "mm", targets: ["o_ca"] },
  lf: { id: "lf", label: "LF", unit: "mm", targets: ["o_lf"] },
  pfe: { id: "pfe", label: "PFE", unit: "g", targets: ["o_pfe"] },
  liquide: {
    id: "liquide",
    label: "Liquide amniotique",
    options: [
      { value: "normal", label: "Normal" },
      { value: "oligo", label: "Oligoamnios" },
      { value: "hydra", label: "Hydramnios" },
    ],
    targets: [],
  },
  placenta: { id: "placenta", label: "Placenta (localisation)", text: true, targets: [] },
  presentation: {
    id: "presentation",
    label: "Présentation",
    options: [
      { value: "Céphalique", label: "Céphalique" },
      { value: "Siège complet", label: "Siège complet" },
      { value: "Siège décomplété", label: "Siège décomplété" },
      { value: "Transverse", label: "Transverse" },
    ],
    // Pas de recopie : la présentation change, une ancienne écho ne doit pas faire foi à la consultation.
    targets: [],
  },
  col: { id: "col", label: "Longueur du col", unit: "mm", targets: ["o_col"] },
  ip_ao: { id: "ip_ao", label: "IP artère ombilicale", targets: ["o_ip_ao"] },
  edf: { id: "edf", label: "Diastole ombilicale", options: O_EDF.filter((o) => o.value), targets: ["o_edf"] },
  ip_acm: { id: "ip_acm", label: "IP artère cérébrale moyenne", targets: ["o_ip_acm"] },
  bpp_nst: { id: "bpp_nst", label: "BPP : RCF", options: BPP("Réactif", "Non réactif"), targets: ["o_bpp_nst"] },
  bpp_resp: { id: "bpp_resp", label: "BPP : mouvements respiratoires", options: BPP("Présents", "Absents"), targets: ["o_bpp_resp"] },
  bpp_mvt: { id: "bpp_mvt", label: "BPP : mouvements actifs", options: BPP("≥ 3", "< 3"), targets: ["o_bpp_mvt"] },
  bpp_tonus: { id: "bpp_tonus", label: "BPP : tonus", options: BPP("Normal", "Absent"), targets: ["o_bpp_tonus"] },
  bpp_la: { id: "bpp_la", label: "BPP : liquide amniotique", options: BPP("Normal", "Oligoamnios"), targets: ["o_bpp_la"] },
  uterus: { id: "uterus", label: "Utérus (taille, position)", text: true, targets: [] },
  endometre: { id: "endometre", label: "Endomètre", unit: "mm", targets: [] },
  myomes: { id: "myomes", label: "Myomes (taille, type FIGO)", text: true, targets: [] },
  /** Type FIGO du myome principal (FIGO 2018, figure 4) ; un myome transmural se décrit dans le texte (ex. type 2-5). */
  myome_type: {
    id: "myome_type",
    label: "Myome principal : type FIGO",
    options: MYOME_TYPES.map((m) => ({ value: m.type, label: `Type ${m.type} : ${m.libelle}` })),
    targets: [],
    examOnly: true,
  },
  /** Nombre de myomes (jeu minimal de données FIGO 2018 : 1, 2, 3, 4 ou plus de 4). */
  myomes_nombre: {
    id: "myomes_nombre",
    label: "Nombre de myomes",
    options: [
      { value: "1", label: "1" },
      { value: "2", label: "2" },
      { value: "3", label: "3" },
      { value: "4", label: "4" },
      { value: "plus4", label: "Plus de 4" },
    ],
    targets: [],
    examOnly: true,
  },
  // Hystéroscopie et biopsie d'endomètre (phase 2, incrément 4) : valeurs gardées dans l'examen daté.
  hystero_constat: {
    id: "hystero_constat",
    label: "Hystéroscopie : constat principal",
    options: [
      { value: "normale", label: "Cavité normale" },
      { value: "polype", label: "Polype" },
      { value: "myome_sm", label: "Myome sous-muqueux" },
      { value: "endometre_anormal", label: "Endomètre d'aspect anormal" },
      { value: "autre", label: "Autre" },
    ],
    targets: [],
    examOnly: true,
  },
  biopsie_histo: {
    id: "biopsie_histo",
    label: "Biopsie d'endomètre : histologie",
    options: [
      { value: "normale", label: "Endomètre normal" },
      { value: "hyperplasie_sans_atypie", label: "Hyperplasie sans atypie" },
      { value: "hyperplasie_atypique", label: "Hyperplasie atypique (EIN)" },
      { value: "cancer", label: "Carcinome de l'endomètre" },
      { value: "autre", label: "Autre" },
    ],
    targets: [],
    examOnly: true,
  },
  /** Résidu post-mictionnel (NICE NG123 1.3.10 ; échographie admise pour ce seul usage, 1.3.19). Aucun seuil appliqué. */
  residu: { id: "residu", label: "Résidu post-mictionnel", unit: "mL", targets: [], examOnly: true },
  ovaire_d: { id: "ovaire_d", label: "Ovaire droit", text: true, targets: [] },
  ovaire_g: { id: "ovaire_g", label: "Ovaire gauche", text: true, targets: [] },
  masse: { id: "masse", label: "Masse annexielle, plus grand diamètre", unit: "mm", targets: ["g_kyste_diam", "i_kyste_diam"] },
  orads: {
    id: "orads",
    label: "O-RADS",
    // Catégories ACR O-RADS US 2020 (lib/workflow/orads.ts, vérifiées contre le RAG) ; « 0 » = évaluation incomplète.
    options: ORADS_CATEGORIES.map((c) => ({ value: c.code, label: `${c.code} : ${c.libelle}${c.risque ? ` (${c.risque})` : ""}` })),
    targets: [],
  },
  cfa_d: { id: "cfa_d", label: "CFA ovaire droit", targets: [] },
  cfa_g: { id: "cfa_g", label: "CFA ovaire gauche", targets: [] },
  cfa: { id: "cfa", label: "CFA total", targets: ["i_cfa"] },
  jour_stim: { id: "jour_stim", label: "Jour de stimulation", targets: [] },
  foll_d: { id: "foll_d", label: "Follicules ovaire droit (mm)", text: true, placeholder: "18, 16, 12", targets: [] },
  foll_g: { id: "foll_g", label: "Follicules ovaire gauche (mm)", text: true, placeholder: "17, 14", targets: [] },
  e2_jour: { id: "e2_jour", label: "E2 du jour", unit: "pg/mL", targets: [] },
  lh_jour: { id: "lh_jour", label: "LH du jour", unit: "UI/L", targets: [] },
};

/** Toutes les mesures, biologiques et échographiques, par identifiant. */
export const MEASURES: Record<string, Analyte> = { ...ANALYTES, ...ECHO_MEASURES };

export type BioPanel = { id: string; label: string; analytes: string[]; kind?: "bio" | "echo" };

/** Bilans proposés : seules les analyses du bilan choisi sont affichées à la saisie. */
export const BIO_PANELS: BioPanel[] = [
  {
    id: "prenatal_t1",
    label: "Bilan prénatal du 1er trimestre",
    analytes: ["groupe", "rai", "toxo", "rubeole", "hbs", "vih", "syphilis", "vhc", "hb", "plq", "gly", "tsh", "ecbu"],
  },
  { id: "hgpo", label: "Dépistage du diabète gestationnel (HGPO 75 g)", analytes: ["hgpo0", "hgpo1", "hgpo2"] },
  { id: "t2_t3", label: "Bilan des 2e et 3e trimestres", analytes: ["hb", "plq", "ferritine", "rai", "toxo", "rubeole", "groupe", "sgb"] },
  {
    id: "pre_eclampsie",
    label: "Bilan de pré-éclampsie",
    analytes: ["hb", "plq", "asat", "alat", "creat", "urique", "proteinurie", "sflt"],
  },
  { id: "hormonal", label: "Bilan hormonal (J2-J4)", analytes: ["fsh", "lh", "e2", "amh", "prl", "tsh", "testo", "dheas", "prog"] },
  { id: "thyroide", label: "Bilan thyroïdien", analytes: ["tsh", "t4l"] },
  { id: "marqueurs", label: "Marqueurs tumoraux", analytes: ["ca125", "he4", "roma_technique", "afp", "ldh", "bhcg"] },
  { id: "depistage_col", label: "Dépistage du col (cytologie, HPV, colposcopie, histologie)", analytes: ["col_test", "col_contexte", "col_hpv", "col_cyto", "col_colpo", "col_histo", "col_grossesse"] },
  { id: "spermogramme", label: "Spermogramme (OMS 2021)", analytes: ["sp_volume", "sp_concentration", "sp_total", "sp_mob_totale", "sp_mob_prog", "sp_vitalite", "sp_formes"] },
  { id: "caryotype", label: "Caryotype", analytes: ["caryotype"] },
  { id: "preop", label: "Bilan préopératoire", analytes: ["hb", "plq", "tp", "tca", "fibri", "groupe", "rai"] },
  { id: "nfs", label: "NFS, fer, inflammation", analytes: ["hb", "vgm", "gb", "plq", "ferritine", "crp"] },
  { id: "grossesse", label: "βhCG", analytes: ["bhcg"] },
  { id: "metabolique", label: "Bilan métabolique", analytes: ["gly", "hba1c", "creat"] },
];

/** Types d'échographie datée. La T1 avec dépistage et la Morpho T2 restent pour l'instant des modules à part. */
export const ECHO_PANELS: BioPanel[] = [
  {
    id: "echo_datation",
    label: "Écho de datation précoce",
    kind: "echo",
    analytes: ["localisation", "nb_embryons", "sac", "lcc", "terme_echo", "activite_cardiaque"],
  },
  {
    id: "echo_croissance",
    label: "Écho de croissance",
    kind: "echo",
    analytes: ["bip", "pc", "ca", "lf", "pfe", "liquide", "placenta", "presentation", "col"],
  },
  {
    id: "echo_doppler_bpp",
    label: "Doppler et score biophysique",
    kind: "echo",
    analytes: ["ip_ao", "edf", "ip_acm", "bpp_nst", "bpp_resp", "bpp_mvt", "bpp_tonus", "bpp_la"],
  },
  {
    id: "echo_t1",
    label: "Échographie du 1er trimestre (11-13 SA + 6 j)",
    kind: "echo",
    analytes: ["localisation", "nb_embryons", "chorionicite", "activite_cardiaque", "fc", "lcc", "terme_echo", "cn", "os_nasal", "dv",
      "regurg_tricuspide", "crane", "paroi", "membres", "uta_ip_g", "uta_ip_d", "col", "placenta", "annexes"],
  },
  { id: "echo_col", label: "Cervicométrie", kind: "echo", analytes: ["col"] },
  {
    id: "echo_pas",
    label: "Écho ciblée accreta (gris + Doppler couleur)",
    kind: "echo",
    analytes: ["placenta_pas", "placenta_face", "pas_lacunes", "pas_lisere", "pas_myometre", "pas_vessie", "pas_hypervasc", "pas_bombement", "pas_pontants", "pas_conclusion"],
  },
  { id: "irm_pas", label: "IRM placentaire", kind: "echo", analytes: ["irm_conclusion", "irm_invasion"] },
  {
    id: "echo_pelvienne",
    label: "Écho pelvienne",
    kind: "echo",
    analytes: ["uterus", "endometre", "myomes", "myome_type", "myomes_nombre", "ovaire_d", "ovaire_g", "masse", "orads"],
  },
  { id: "echo_residu", label: "Résidu post-mictionnel (échographie vésicale)", kind: "echo", analytes: ["residu"] },
  { id: "hysteroscopie", label: "Hystéroscopie et biopsie d'endomètre", kind: "echo", analytes: ["hystero_constat", "biopsie_histo"] },
  {
    id: "echo_infertilite",
    label: "Écho de bilan d'infertilité",
    kind: "echo",
    analytes: ["cfa_d", "cfa_g", "cfa", "endometre", "uterus", "ovaire_d", "ovaire_g", "masse"],
  },
  {
    id: "echo_monitorage",
    label: "Monitorage folliculaire",
    kind: "echo",
    analytes: ["jour_stim", "foll_d", "foll_g", "endometre", "e2_jour", "lh_jour"],
  },
];

export const panelById = (id?: string) => [...BIO_PANELS, ...ECHO_PANELS].find((p) => p.id === id);

const str = (v: unknown) => (typeof v === "string" ? v.trim() : "");

export function analyteDisplay(a: Analyte, raw: string): string {
  if (a.options) return a.options.find((o) => o.value === raw)?.label ?? raw;
  return a.unit ? `${raw} ${a.unit}` : raw;
}

/** Terme à une date donnée, d'après la DDR de la grossesse en cours (convention 40 SA). */
export function termeAt(ddr: string | undefined, date: string): string {
  const start = new Date(str(ddr));
  const at = new Date(date);
  if (Number.isNaN(start.getTime()) || Number.isNaN(at.getTime())) return "";
  const days = Math.floor((at.getTime() - start.getTime()) / 86400000);
  if (days < 0 || days > 45 * 7) return "";
  return `${Math.floor(days / 7)} SA + ${days % 7} j`;
}

const order = (a: ExamEntry, b: ExamEntry) =>
  b.date.localeCompare(a.date) || (b.updatedAt ?? "").localeCompare(a.updatedAt ?? "");

export function sortExams(list: ExamEntry[]): ExamEntry[] {
  return [...list].sort(order);
}

/**
 * Valeur la plus récente de chaque analyse, recopiée dans les champs historiques. Une analyse
 * absente de tous les examens ne touche pas son champ (les anciennes saisies restent).
 */
/**
 * Valeur la plus récente de chaque analyse, recopiée dans les champs historiques du dossier. Un examen IMPORTÉ et pas
 * encore validé n'est jamais recopié (11/12/2026) : ses valeurs restent dans l'examen, marquées « à valider », et
 * n'atteignent ni les scores, ni les alertes, ni le moteur clinique, ni le chat tant que le médecin ne les a pas validées.
 */
export function projectLatest(list: ExamEntry[]): Partial<PatientSnapshot> {
  const patch: Record<string, string> = {};
  const done = new Set<string>();
  for (const e of sortExams(list.filter((x) => !resultatAValider(x)))) {
    for (const [id, raw] of Object.entries(e.values)) {
      const v = str(raw);
      const a = MEASURES[id];
      if (!v || !a) continue;
      for (const t of a.targets) {
        if (done.has(t)) continue;
        done.add(t);
        patch[t] = v;
      }
    }
  }
  return patch as Partial<PatientSnapshot>;
}

const SOCLE_TARGETS: Partial<Record<Key, string>> = {
  o_grp: "Groupe sanguin",
  o_toxo: "Toxoplasmose",
  o_rubeo: "Rubéole",
};

/** Correctif complet à enregistrer après ajout, modification ou suppression d'examens. */
export function examsPatch(d: PatientSnapshot, next: ExamEntry[], at = new Date()): Partial<PatientSnapshot> {
  const projected = projectLatest(next);
  const patch: Partial<PatientSnapshot> = { examens: next, ...projected };
  // Groupe, rubéole et toxoplasmose appartiennent à l'anamnèse commune : chaque changement y est tracé.
  const changes = (Object.keys(SOCLE_TARGETS) as Key[])
    .filter((k) => projected[k] !== undefined && str(projected[k]) !== str(d[k]))
    .map((k) => `${SOCLE_TARGETS[k]} : ${projected[k]}`);
  if (changes.length) {
    patch.socleLog = appendSocleLog(d, `Mis à jour par un bilan biologique : ${changes.join(", ")}`, at);
  }
  return patch;
}

export function newExamId(): string {
  return `ex_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
}

/** Examen importé dont les valeurs n'ont pas encore été validées (un examen saisi à la main compte comme validé). */
export const resultatAValider = (e: ExamEntry) => e.origin === "import" && !e.valideLe;

/** Valide les valeurs d'un examen importé : elles sont alors recopiées dans les champs du dossier (projection). */
export function validerExamen(d: PatientSnapshot, id: string, par: string, at = new Date()): Partial<PatientSnapshot> | null {
  const e = (d.examens ?? []).find((x) => x.id === id);
  if (!e || !resultatAValider(e)) return null;
  return examsPatch(d, (d.examens ?? []).map((x) => (x.id === id ? { ...x, valideLe: at.toISOString(), validePar: par } : x)), at);
}

/**
 * Lecture sûre d'un dossier (dossiers enregistrés avant le 11/12/2026) : un champ historique qui contient encore la
 * valeur d'un examen importé non validé est ramené à la dernière valeur validée (ou vidé s'il n'y en a pas). Les autres
 * champs sont inchangés. À utiliser avant tout calcul (moteur clinique, Assist, contexte du chat).
 */
export function sansResultatsNonValides(d: PatientSnapshot): PatientSnapshot {
  const enAttente = (d.examens ?? []).filter(resultatAValider);
  if (!enAttente.length) return d;
  const valides = projectLatest(d.examens ?? []) as Record<string, string>;
  const out: Record<string, unknown> = { ...d };
  let change = false;
  for (const e of enAttente) {
    for (const [aid, raw] of Object.entries(e.values)) {
      for (const t of MEASURES[aid]?.targets ?? []) {
        if (str(out[t]) && str(out[t]) === str(raw) && str(valides[t]) !== str(raw)) {
          out[t] = valides[t] ?? "";
          change = true;
        }
      }
    }
  }
  return change ? (out as unknown as PatientSnapshot) : d;
}

/** Libellés des résultats importés en attente de validation (pour les signaler, jamais pour les utiliser). */
export function resultatsEnAttente(d: PatientSnapshot): string[] {
  return (d.examens ?? []).filter(resultatAValider).flatMap((e) =>
    Object.entries(e.values).filter(([, v]) => str(v)).map(([aid, v]) => `${MEASURES[aid]?.label ?? aid} ${v} (${e.date})`));
}

export function saveExam(d: PatientSnapshot, exam: ExamEntry, at = new Date()): Partial<PatientSnapshot> {
  const clean: ExamEntry = {
    ...exam,
    values: Object.fromEntries(Object.entries(exam.values).filter(([, v]) => str(v))),
    updatedAt: at.toISOString(),
    createdAt: exam.createdAt ?? at.toISOString(),
  };
  const list = (d.examens ?? []).filter((e) => e.id !== exam.id);
  return examsPatch(d, [...list, clean], at);
}

/**
 * Supprimer un examen retire aussi ses valeurs des champs historiques quand plus aucun examen ne
 * fournit l'analyse et que le champ contient encore la valeur supprimée (une erreur de saisie ne doit
 * pas survivre). Une valeur saisie avant les examens datés reste intacte.
 */
export function deleteExam(d: PatientSnapshot, id: string, at = new Date()): Partial<PatientSnapshot> {
  const removed = (d.examens ?? []).find((e) => e.id === id);
  const rest = (d.examens ?? []).filter((e) => e.id !== id);
  const patch = examsPatch(d, rest, at) as Record<string, unknown>;
  for (const [aid, raw] of Object.entries(removed?.values ?? {})) {
    for (const t of MEASURES[aid]?.targets ?? []) {
      if (patch[t] === undefined && str(d[t]) === str(raw)) patch[t] = "";
    }
  }
  return patch as Partial<PatientSnapshot>;
}

/** Terme en semaines décimales (« 27 SA + 5 j » → 27,71). */
export function termeWeeks(terme?: string): number | null {
  const m = (terme ?? "").match(/(\d+)\s*SA(?:\s*\+\s*(\d+))?/);
  return m ? Number(m[1]) + Number(m[2] ?? 0) / 7 : null;
}

const BIOMETRY: SalomonKey[] = ["bip", "pc", "ca", "lf", "pfe"];

/** Percentile de chaque biométrie au terme de l'examen (tables Salomon déjà utilisées par la Morpho T2). */
export function biometryPercentiles(e: ExamEntry): Record<string, string> {
  const ga = termeWeeks(e.terme);
  const out: Record<string, string> = {};
  if (!ga) return out;
  for (const k of BIOMETRY) {
    const v = parseFloat(str(e.values[k]));
    const r = Number.isFinite(v) ? computeBiometryPercentile(k, ga, v) : null;
    if (r) out[k] = r.result.txt;
  }
  return out;
}

/** Résumé d'un examen pour la frise : les valeurs saisies, dans l'ordre du bilan. */
export function examSummary(e: ExamEntry): string {
  const ids = panelById(e.panel)?.analytes ?? Object.keys(e.values);
  const pct = biometryPercentiles(e);
  return ids
    .filter((id) => str(e.values[id]) && MEASURES[id])
    .map((id) => {
      const base = `${MEASURES[id].label} ${analyteDisplay(MEASURES[id], str(e.values[id]))}`;
      return pct[id] ? `${base} (${pct[id]} p.)` : base;
    })
    .join(" · ");
}
