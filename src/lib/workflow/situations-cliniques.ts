/**
 * Situations cliniques retenues par le médecin (11/12/2026) : données dont des règles du moteur clinique Python ont besoin
 * et que le dossier ne recueillait pas (matrice docs/moteur-regles/03-couverture-adaptateur.md, « variables à recueillir
 * en priorité »). Chaque situation porte l'identifiant de la variable du moteur ; le libellé et les valeurs reprennent
 * le dictionnaire du moteur (moteur/data/clinical_engine/variables.json).
 *
 * Différence avec les signes d'urgence : une situation reste vraie plusieurs jours (RPM, RCIU, IGH…). La réponse est
 * horodatée et le moteur applique la durée de validité de la variable (7 à 30 jours selon le cas) ; au-delà, elle n'est
 * plus retenue et la carte la signale « à réévaluer ». Aucune déduction : rien n'est posé par défaut.
 */
import type { PatientSnapshot } from "@/types/domain";
import { contexteUrgence, jourDe, type ContexteUrgence } from "./signes-urgence";

export type OptionSituation = { value: string; label: string };

export type SituationClinique = {
  /** Variable du moteur clinique Python. */
  id: string;
  libelle: string;
  aide?: string;
  /** booléen : Oui / Non ; choix : une valeur du dictionnaire du moteur. */
  type: "booleen" | "choix";
  options?: OptionSituation[];
  contextes: ContexteUrgence[];
  /** « actuelle » : situation du moment ; « terrain » : antécédent ou terrain durable. Absent : « actuelle ». */
  groupe?: "actuelle" | "terrain";
  /** Durée de validité de la variable dans le moteur (jours), pour l'affichage « à réévaluer » ; null : sans limite. */
  validiteJours: number | null;
  /** Règle(s) du moteur alimentées (information du médecin). */
  regles: string[];
};

export const SITUATIONS_CLINIQUES: SituationClinique[] = [
  // ── Grossesse ──
  { id: "prenatal_visit", libelle: "Consultation prénatale (calendrier HAS)", type: "choix", contextes: ["grossesse"], validiteJours: 7,
    options: [{ value: "premiere", label: "1re" }, { value: "deuxieme", label: "2e" }, { value: "mois_4", label: "4e mois" }, { value: "mois_5", label: "5e mois" },
      { value: "mois_6", label: "6e mois" }, { value: "mois_7", label: "7e mois" }, { value: "mois_8", label: "8e mois" }, { value: "mois_9", label: "9e mois" }],
    regles: ["OB-SUIVI-HAS-001", "OB-SUIVI-NICE-001"] },
  { id: "preterm_labour_status", libelle: "Travail prématuré (terminologie NICE)", type: "choix", contextes: ["grossesse"], validiteJours: 1,
    aide: "suspecté : clinique évocatrice ; diagnostiqué : confirmé par un test ; établi : contractions et col modifié",
    options: [{ value: "aucun", label: "Aucun" }, { value: "suspecte", label: "Suspecté" }, { value: "diagnostique", label: "Diagnostiqué" }, { value: "etabli", label: "Établi" }],
    regles: ["OB-RPM-DIAG-001", "OB-MAP-DIAG-001", "OB-MAP-TOCO-001", "OB-MAP-CORT-001", "OB-MAP-MGSO4-001", "OB-MAP-RCF-001", "OB-MAP-SIEGE-001"] },
  { id: "pprom", libelle: "Rupture prématurée des membranes avant terme retenue", type: "booleen", contextes: ["grossesse"], validiteJours: 7, regles: ["OB-DECL-RPM-PRET-001", "OB-RPM-ATB-001", "OB-RPM-INF-001", "OB-MAP-DIAG-001", "OB-MAP-TOCO-001", "OB-MAP-CORT-001"] },
  { id: "fgr_diagnosed", libelle: "RCIU retenu", type: "booleen", contextes: ["grossesse"], validiteJours: 30, regles: ["OB-RCIU-BILAN-001", "OB-RCIU-URG-001", "OB-RCIU-NAISS-001", "OB-RCIU-CORT-001", "OB-RCIU-SURV-001", "OB-DECL-CI-001"] },
  { id: "antenatal_corticosteroids_given", libelle: "Corticothérapie anténatale administrée", type: "booleen", contextes: ["grossesse"], validiteJours: 7, regles: ["OB-DPG-CORTICO-001", "OB-MAP-CORT-001", "OB-MAP-CORT-REP-001"] },
  { id: "induction_planned", libelle: "Déclenchement du travail envisagé ou décidé", type: "booleen", contextes: ["grossesse"], validiteJours: 7, regles: ["OB-DECL-METH-001", "OB-DECL-CI-001"] },
  // ── Post-partum ──
  { id: "pp_warning_sign", libelle: "Signe d'alerte du post-partum", type: "choix", contextes: ["post_partum"], validiteJours: 2,
    options: [{ value: "saignement", label: "Saignement brutal ou abondant" }, { value: "infection", label: "Fièvre, frissons, pertes malodorantes" },
      { value: "jambe_ou_dyspnee", label: "Jambe douloureuse ou dyspnée" }, { value: "douleur_thoracique", label: "Douleur thoracique" },
      { value: "cephalee", label: "Céphalée" }, { value: "sein_rouge_24h", label: "Sein rouge depuis 24 h" }],
    regles: ["OB-PP-ALERTE-001"] },
  { id: "postpartum_endometritis", libelle: "Endométrite du post-partum diagnostiquée", type: "booleen", contextes: ["post_partum"], validiteJours: 30, regles: ["OB-ENDOM-PP-IMG-001", "OB-ENDOM-PP-TTT-001"] },
  { id: "newborn_concern", libelle: "Nouveau-né : motif d'inquiétude", type: "choix", contextes: ["post_partum"], validiteJours: 1,
    options: [{ value: "signe_de_gravite", label: "Signe de gravité" }, { value: "absence_meconium_24h", label: "Pas de méconium à 24 h" }], regles: ["OB-PP-NN-001"] },
  // ── Hors grossesse ──
  { id: "preconception_context", libelle: "Consultation préconceptionnelle (projet de grossesse)", type: "booleen", contextes: ["hors_grossesse"], validiteJours: 180,
    regles: ["OB-RCIU-ASP-001", "OB-DPG-PRECONC-OBJ-001", "OB-DPG-PRECONC-BILAN-001", "OB-DPG-PRECONC-TERATO-001", "GY-PRL-GROSSESSE-001", "OB-PSY-SEVERE-001", "OB-PSY-MED-001"] },
  { id: "abortion_method", libelle: "IVG envisagée : méthode choisie", type: "choix", contextes: ["hors_grossesse", "grossesse"], validiteJours: 14,
    options: [{ value: "medicamenteuse", label: "Médicamenteuse" }, { value: "chirurgicale", label: "Chirurgicale" }], regles: ["GY-IVG-MED-T1-001", "GY-IVG-MED-T2-001", "GY-IVG-CHIR-T1-001", "GY-IVG-CHIR-T2-001"] },
  { id: "gyn_procedure", libelle: "Geste gynécologique ou obstétrical prévu", type: "choix", contextes: ["hors_grossesse", "grossesse", "post_partum"], validiteJours: 1,
    options: [{ value: "hysterosalpingographie", label: "Hystérosalpingographie" }, { value: "hysteroscopie", label: "Hystéroscopie" }, { value: "pose_diu", label: "Pose de DIU" },
      { value: "delivrance_artificielle_ou_revision_uterine", label: "Délivrance artificielle ou révision utérine" }, { value: "ivg_medicamenteuse", label: "IVG médicamenteuse" },
      { value: "cesarienne", label: "Césarienne" }],
    regles: ["GY-ATBP-GESTE-001", "GY-DIU-IST-001", "OB-ATBP-CES-001", "GY-DIU-IST-RF-001"] },
  { id: "igh_suspected", libelle: "Infection génitale haute suspectée", type: "booleen", contextes: ["hors_grossesse"], validiteJours: 30, regles: ["GY-IGH-BILAN-001", "GY-IGH-COMPL-001", "GY-IGH-GRAV-001", "GY-IGH-DIU-001"] },
  { id: "anogenital_ulcer", libelle: "Ulcération anogénitale confirmée à l'examen", type: "booleen", contextes: ["hors_grossesse", "grossesse"], validiteJours: 7, regles: ["GY-IST-ULC-001", "GY-IST-ULC-TTT-001"] },
  { id: "sexual_assault", libelle: "Agression sexuelle", type: "booleen", contextes: ["hors_grossesse", "grossesse", "post_partum"], validiteJours: 30, regles: ["GY-AGRSEX-001"] },
  // ── Lot 2 (11/12/2026), généré depuis le dictionnaire du moteur ──
  { id: "pregnancy_unknown_location", libelle: "Grossesse de localisation indéterminée (diagnostic posé par le médecin)", type: "booleen", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 7,
    regles: ["OB-PLI-HCG-001", "OB-PLI-HCG-002", "OB-PLI-HCG-003"] },
  { id: "rh_sensitising_event", libelle: "Situation à risque d'allo-immunisation anti-D", type: "choix", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 3, options: [{ value: "metrorragies", label: "Métrorragies (dont hémorragie anténatale)" }, { value: "fausse_couche_ivg_grossesse_arretee", label: "Fausse couche, IVG ou grossesse arrêtée" }, { value: "grossesse_extra_uterine", label: "Grossesse extra-utérine" }],
    regles: ["OB-RH-12SA-001", "OB-RH-SAIGN-20-001", "OB-RH-SAIGN-T2-001", "OB-RH-T1-001"] },
  { id: "pyelonephritis_suspected", libelle: "Pyélonéphrite suspectée (appréciation du médecin)", type: "booleen", groupe: "actuelle", contextes: ["grossesse", "hors_grossesse"], validiteJours: 3,
    regles: ["OB-IU-COLO-001", "OB-IU-CYST-001", "OB-IU-PNA-001"] },
  { id: "twin_single_fetal_death", libelle: "Grossesse gémellaire : mort fœtale d'un jumeau, l'autre vivant", type: "booleen", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 7,
    regles: ["OB-MFIU-GEM-001"] },
  { id: "fetal_syphilis_us_signs", libelle: "Signes échographiques de syphilis fœtale ou placentaire", type: "booleen", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 14,
    regles: ["OB-SYPH-ECHO-001"] },
  { id: "labour_analgesia_requested", libelle: "Analgésie demandée pendant le travail", type: "choix", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 1, options: [{ value: "peridurale", label: "Péridurale" }, { value: "remifentanil_pca", label: "Rémifentanil (PCA)" }, { value: "opioide_im_iv", label: "Opioïde IM ou IV" }, { value: "non_medicamenteuse", label: "Non médicamenteuse" }],
    regles: ["OB-ANALG-001"] },
  { id: "malaria_pregnancy", libelle: "Paludisme pendant la grossesse", type: "choix", groupe: "actuelle", contextes: ["grossesse"], validiteJours: 14, options: [{ value: "falciparum_non_complique", label: "P. falciparum non compliqué" }, { value: "grave", label: "Grave" }, { value: "vivax_ovale", label: "P. vivax ou ovale" }],
    regles: ["OB-PALU-001"] },
  { id: "perinatal_mh_emergency", libelle: "Urgence psychiatrique périnatale", type: "choix", groupe: "actuelle", contextes: ["grossesse", "post_partum"], validiteJours: 2, options: [{ value: "psychose_post_partum", label: "Psychose du post-partum évoquée" }, { value: "risque_suicidaire", label: "Risque suicidaire ou d'auto-agression" }],
    regles: ["OB-PSY-URGENCE-001"] },
  { id: "thyroid_status", libelle: "Bilan thyroïdien interprété par le médecin (ATA)", type: "choix", groupe: "actuelle", contextes: ["grossesse", "hors_grossesse"], validiteJours: 28, options: [{ value: "euthyroidie", label: "Euthyroïdie" }, { value: "hypothyroidie_franche", label: "Hypothyroïdie franche" }, { value: "hypothyroidie_infraclinique", label: "Hypothyroïdie infraclinique" }, { value: "hypothyroxinemie_isolee", label: "Hypothyroxinémie isolée" }, { value: "hyperthyroidie_franche", label: "Hyperthyroïdie franche" }, { value: "hyperthyroidie_infraclinique", label: "Hyperthyroïdie infraclinique" }],
    regles: ["OB-THY-AC-001", "OB-THY-HYPER-001", "OB-THY-HYPO-001"] },
  { id: "levothyroxine_treatment", libelle: "Traitement par lévothyroxine en cours", type: "booleen", groupe: "actuelle", contextes: ["grossesse", "post_partum", "hors_grossesse"], validiteJours: 30,
    regles: ["OB-THY-HYPO-001", "OB-THY-LT4-SUIVI-001"] },
  { id: "endometriosis_suspected", libelle: "Endométriose suspectée (appréciation du médecin)", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 365,
    regles: ["GY-ENDO-BILAN-001", "GY-ENDO-HYST-001", "GY-ENDO-LAP-001", "GY-ENDO-TTT-001", "GY-ENDO-TTT-L2-001"] },
  { id: "endometriosis_surgery_planned", libelle: "Chirurgie de l'endométriose envisagée", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 90,
    regles: ["GY-ENDO-ADO-L2-001", "GY-ENDO-CHIR-001"] },
  { id: "heavy_menstrual_bleeding", libelle: "Règles abondantes (ménorragies) ayant un retentissement pour la femme", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 90,
    regles: ["GY-SUA-BILAN-001", "GY-SUA-TTT-001", "GY-SUA-UPA-001", "GY-VWD-HMB-001"] },
  { id: "igh_clinically_probable", libelle: "Diagnostic clinique d'infection génitale haute probable (appréciation du médecin)", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 30,
    regles: ["GY-IGH-ATB-001", "GY-IGH-DIU-001", "GY-IGH-GRAV-001"] },
  { id: "breast_screening_context", libelle: "Consultation de prévention ou de dépistage du cancer du sein", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: null,
    regles: ["SE-BRCA-NEG-001", "SE-DENS-001", "SE-DEP-DO-001", "SE-DEP-EXCLIN-001", "SE-FAM-INF3-001", "SE-HR-ATCDK-001", "SE-HR-ATYP-001", "SE-HR-FAM-001", "SE-HR-IRRAD-001", "SE-THM-001"] },
  { id: "urinary_incontinence", libelle: "Incontinence urinaire", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse", "post_partum"], validiteJours: 90,
    regles: ["GY-IU-BILAN-001", "GY-IU-TTT-001"] },
  { id: "fertility_concern", libelle: "Consultation pour difficulté à concevoir", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 90,
    regles: ["PM-INF-FEMME-001", "PM-INF-ORIENT-001"] },
  { id: "adolescent_reproductive_visit", libelle: "Consultation de santé reproductive d'une adolescente", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 30,
    regles: ["GY-ADO-001"] },
  { id: "aya_ovarian_mass_suspicious", libelle: "Masse ovarienne suspecte chez une adolescente ou une jeune adulte", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 60,
    regles: ["ON-AJA-001"] },
  { id: "cervical_cancer_figo_stage", libelle: "Cancer du col : stade FIGO 2018", type: "choix", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 90, options: [{ value: "IA1", label: "IA1" }, { value: "IA2", label: "IA2" }, { value: "IB1", label: "IB1" }, { value: "IB2", label: "IB2" }, { value: "IB3", label: "IB3" }, { value: "IIA1", label: "IIA1" }, { value: "IIA2", label: "IIA2" }, { value: "IIB", label: "IIB" }, { value: "IIIA", label: "IIIA" }, { value: "IIIB", label: "IIIB" }, { value: "IIIC1", label: "IIIC1" }, { value: "IIIC2", label: "IIIC2" }, { value: "IVA", label: "IVA" }, { value: "IVB", label: "IVB" }],
    regles: ["ON-COL-001", "ON-COL-FERT-001"] },
  { id: "reflex_cytology_result", libelle: "Cytologie réflexe après test HPV positif", type: "choix", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 365, options: [{ value: "négative", label: "Négative" }, { value: "ASC-US ou anomalie plus sévère", label: "ASC-US ou anomalie plus sévère" }],
    regles: ["ON-CCU-COLPO-001", "ON-CCU-TRIAGE-001"] },
  { id: "surgical_antibioprophylaxis_planned", libelle: "Antibioprophylaxie chirurgicale prévue", type: "booleen", groupe: "actuelle", contextes: ["hors_grossesse", "grossesse", "post_partum"], validiteJours: 1,
    regles: ["GY-ABP-001"] },
  { id: "mar_viral_infection", libelle: "Infection virale chez un partenaire avant AMP", type: "choix", groupe: "actuelle", contextes: ["hors_grossesse"], validiteJours: 365, options: [{ value: "vhb", label: "VHB" }, { value: "vhc", label: "VHC" }, { value: "vih", label: "VIH" }, { value: "hpv", label: "HPV" }, { value: "htlv", label: "HTLV" }],
    regles: ["PM-VIRAL-001"] },
  { id: "rhd_sensitised", libelle: "Allo-immunisation anti-D (RH1) connue", type: "booleen", groupe: "terrain", contextes: ["grossesse"], validiteJours: null,
    regles: ["OB-RH-12SA-001", "OB-RH-ALLO-001", "OB-RH-SAIGN-20-001", "OB-RH-SAIGN-T2-001", "OB-RH-SURV-001"] },
  { id: "mechanical_heart_valve", libelle: "Valve cardiaque mécanique", type: "booleen", groupe: "terrain", contextes: ["grossesse", "hors_grossesse"], validiteJours: null,
    regles: ["OB-CARDIO-VALVE-001"] },
  { id: "aortopathy", libelle: "Aortopathie (dilatation, maladie héréditaire de l'aorte, antécédent de dissection)", type: "booleen", groupe: "terrain", contextes: ["grossesse", "hors_grossesse"], validiteJours: null,
    regles: ["OB-CARDIO-AORTE-001"] },
  { id: "icp_history", libelle: "Antécédent de cholestase intrahépatique gravidique", type: "booleen", groupe: "terrain", contextes: ["grossesse"], validiteJours: null,
    regles: ["OB-PIG-ATCD-001", "OB-PIG-PP-001"] },
  { id: "vzv_immunity", libelle: "Immunité contre la varicelle", type: "choix", groupe: "terrain", contextes: ["grossesse", "hors_grossesse"], validiteJours: null, options: [{ value: "immune", label: "Immune" }, { value: "non_immune", label: "Non immune" }, { value: "incertain", label: "Incertaine" }],
    regles: ["OB-VZV-EXPO-001", "OB-VZV-IMMUNITE-001"] },
  { id: "von_willebrand_disease", libelle: "Maladie de Willebrand ou taux bas de facteur Willebrand", type: "booleen", groupe: "terrain", contextes: ["grossesse", "post_partum", "hors_grossesse"], validiteJours: null,
    regles: ["GY-VWD-HMB-001", "OB-VWD-001"] },
  { id: "opioid_use_disorder", libelle: "Trouble de l'usage des opioïdes", type: "booleen", groupe: "terrain", contextes: ["grossesse", "post_partum"], validiteJours: null,
    regles: ["OB-OPIOID-001"] },
  { id: "pcos_diagnosed", libelle: "SOPK diagnostiqué (diagnostic posé par le médecin)", type: "booleen", groupe: "terrain", contextes: ["hors_grossesse"], validiteJours: null,
    regles: ["GY-SOPK-BILAN-001", "GY-SOPK-TTT-001"] },
  { id: "prolactinoma", libelle: "Prolactinome", type: "choix", groupe: "terrain", contextes: ["hors_grossesse", "grossesse"], validiteJours: null, options: [{ value: "micro", label: "Microadénome" }, { value: "macro", label: "Macroadénome" }],
    regles: ["GY-PRL-ADENOME-001", "GY-PRL-GROSSESSE-001"] },
  { id: "recurrent_cystitis_history", libelle: "Antécédent de cystite récidivante", type: "booleen", groupe: "terrain", contextes: ["hors_grossesse", "grossesse"], validiteJours: null,
    regles: ["GY-CYST-REC-001", "GY-SGUM-URO-001", "OB-IU-DEP-001"] },
  { id: "syphilis_previously_adequately_treated", libelle: "Syphilis antérieure traitée de façon adéquate (documentée, titres en baisse)", type: "booleen", groupe: "terrain", contextes: ["grossesse", "hors_grossesse"], validiteJours: null,
    regles: ["OB-SYPH-SUIVI-001", "OB-SYPH-TTT-001"] },
];

export const SITUATION_PAR_ID = new Map(SITUATIONS_CLINIQUES.map((s) => [s.id, s]));

/** Situations à afficher : celles du contexte, plus toute situation déjà renseignée (jamais masquée une fois saisie). */
export function situationsAffichees(d: PatientSnapshot): SituationClinique[] {
  const ctx = contexteUrgence(d);
  const saisies = d.ec_situations ?? {};
  return SITUATIONS_CLINIQUES.filter((s) => s.contextes.includes(ctx) || saisies[s.id]);
}

/** Valeur admise pour la situation : « oui » / « non », ou une option du dictionnaire. */
export function valeurAdmise(s: SituationClinique, v: string): boolean {
  return s.type === "booleen" ? v === "oui" || v === "non" : (s.options ?? []).some((o) => o.value === v);
}

/** Enregistre (ou efface, avec null) la réponse, horodatée. */
export function saisirSituation(d: PatientSnapshot, id: string, v: string | null, le = new Date()): Partial<PatientSnapshot> {
  const s = SITUATION_PAR_ID.get(id);
  if (!s || (v != null && !valeurAdmise(s, v))) return {};
  const next = { ...(d.ec_situations ?? {}) };
  if (v != null) next[id] = { v, le: le.toISOString() };
  else delete next[id];
  return { ec_situations: next };
}

/** Âge de la réponse en jours à la date donnée (AAAA-MM-JJ). */
export function ageJours(le: string, asOf: string): number {
  return Math.round((Date.parse(`${asOf}T00:00:00Z`) - Date.parse(`${jourDe(le)}T00:00:00Z`)) / 864e5);
}

/** Réponse encore dans la durée de validité du moteur à la date donnée. */
export function situationValide(s: SituationClinique, le: string, asOf: string): boolean {
  const a = ageJours(le, asOf);
  return a >= 0 && (s.validiteJours == null || a <= s.validiteJours);
}
