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
  /** Durée de validité de la variable dans le moteur (jours), pour l'affichage « à réévaluer ». */
  validiteJours: number;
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
  return a >= 0 && a <= s.validiteJours;
}
