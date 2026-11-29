/**
 * Registre des champs du workflow : identifiant stable (snake_case), type, unité, plage de saisie plausible,
 * caractère bloquant / recommandé, rattachement au RAG et au moteur, ancien champ du dossier (double écriture).
 *
 * Les plages servent uniquement à détecter une erreur de saisie (unité, faute de frappe) : ce ne sont pas des seuils
 * cliniques, qui vivent dans seuils.ts avec leur source. Le registre est complété phase par phase.
 */
import type { PatientSnapshot } from "@/types/domain";
import type { EtatValeur, TypeEpisode } from "./types";

export type DefinitionChamp = {
  id: string;
  libelle: string;
  type: "nombre" | "texte" | "date" | "choix" | "booleen";
  unite?: string;
  plage?: { min: number; max: number };
  options?: { value: string; label: string }[];
  episode: TypeEpisode | "socle";
  critere?: { bloquantPour?: string[]; recommandePour?: string[] };
  rag?: { domaine: "OBST" | "GYN" | "PMA"; pathologies?: string[]; scores?: string[] };
  /** Champ(s) de l'actuel dossier plat, alimentés en double écriture ; le premier renseigné fait foi. */
  champsHistoriques?: (keyof PatientSnapshot & string)[];
  /** Champ du profil d'Assist correspondant. */
  assist?: string;
  repriseDerniereValeur?: boolean;
};

const OUI_NON = [
  { value: "oui", label: "Oui" },
  { value: "non", label: "Non" },
];

export const CHAMPS_OBSTETRIQUE: DefinitionChamp[] = [
  { id: "type_grossesse", libelle: "Type de grossesse", type: "choix", episode: "obstetrique", champsHistoriques: ["o_type"], rag: { domaine: "OBST" } },
  { id: "mode_conception", libelle: "Mode de conception", type: "choix", episode: "obstetrique", champsHistoriques: ["o_concept"], assist: "conception_method", rag: { domaine: "OBST" } },
  {
    id: "ta_systolique", libelle: "TA systolique", type: "nombre", unite: "mmHg", plage: { min: 60, max: 260 }, episode: "obstetrique",
    champsHistoriques: ["ec_ta", "o_ta"], assist: "sbp_mmhg",
    critere: { bloquantPour: ["miniPIERS", "FMF_PE_FirstTrimester"], recommandePour: ["consultation_prenatale"] },
    rag: { domaine: "OBST", pathologies: ["OB-20"], scores: ["miniPIERS"] },
  },
  {
    id: "ta_diastolique", libelle: "TA diastolique", type: "nombre", unite: "mmHg", plage: { min: 30, max: 160 }, episode: "obstetrique",
    champsHistoriques: ["ec_ta", "o_ta"], assist: "dbp_mmhg",
    critere: { bloquantPour: ["miniPIERS"], recommandePour: ["consultation_prenatale"] },
    rag: { domaine: "OBST", pathologies: ["OB-20"], scores: ["miniPIERS"] },
  },
  { id: "poids_kg", libelle: "Poids", type: "nombre", unite: "kg", plage: { min: 30, max: 250 }, episode: "obstetrique", champsHistoriques: ["ec_poids", "o_poids"], assist: "weight_kg", repriseDerniereValeur: true, critere: { recommandePour: ["consultation_prenatale"] } },
  { id: "hauteur_uterine_cm", libelle: "Hauteur utérine", type: "nombre", unite: "cm", plage: { min: 5, max: 50 }, episode: "obstetrique", champsHistoriques: ["ec_hu", "o_hu"], critere: { recommandePour: ["consultation_prenatale"] } },
  {
    id: "bcf", libelle: "BCF", type: "choix", episode: "obstetrique", champsHistoriques: ["o_bcf"],
    options: [{ value: "pos", label: "Perçus" }, { value: "abs", label: "Absents" }], critere: { recommandePour: ["consultation_prenatale"] },
  },
  { id: "bcf_bpm", libelle: "Fréquence cardiaque fœtale", type: "nombre", unite: "bpm", plage: { min: 60, max: 220 }, episode: "obstetrique", champsHistoriques: ["ec_bcf"] },
  {
    id: "maf", libelle: "Mouvements actifs fœtaux", type: "choix", episode: "obstetrique", champsHistoriques: ["o_maf"],
    options: [{ value: "bien", label: "Bien perçus" }, { value: "dim", label: "Diminués" }, { value: "abs", label: "Absents" }],
    critere: { recommandePour: ["consultation_prenatale"] },
  },
  {
    id: "proteinurie_bandelette", libelle: "Bandelette urinaire : protéines", type: "choix", episode: "obstetrique", champsHistoriques: ["o_bandelette"],
    options: ["neg", "trace", "1+", "2+", "3+", "4+"].map((v) => ({ value: v, label: v === "neg" ? "Négative" : v === "trace" ? "Traces" : v })),
    assist: "dipstick_protein", critere: { recommandePour: ["consultation_prenatale"] }, rag: { domaine: "OBST", pathologies: ["OB-20"] },
  },
  {
    id: "oedemes", libelle: "Œdèmes", type: "choix", episode: "obstetrique", champsHistoriques: ["o_oed"],
    options: [{ value: "non", label: "Non" }, { value: "oui", label: "Oui" }, { value: "godet", label: "Godet" }],
  },
  { id: "cephalees_troubles_visuels", libelle: "Céphalées / troubles visuels", type: "choix", options: OUI_NON, episode: "obstetrique", champsHistoriques: ["o_cephalees"], assist: "headache_visual", rag: { domaine: "OBST", scores: ["miniPIERS"] } },
  { id: "douleur_epigastrique", libelle: "Douleur épigastrique", type: "choix", options: OUI_NON, episode: "obstetrique", champsHistoriques: ["o_epigastre"], assist: "epigastric_pain", rag: { domaine: "OBST", scores: ["miniPIERS"] } },
  {
    id: "contractions", libelle: "Contractions", type: "choix", episode: "obstetrique", champsHistoriques: ["o_cu"],
    options: [{ value: "non", label: "Non" }, { value: "bh", label: "Braxton-Hicks" }, { value: "reg", label: "Régulières" }],
  },
  { id: "douleur_thoracique_dyspnee", libelle: "Douleur thoracique ou dyspnée", type: "choix", options: OUI_NON, episode: "obstetrique", champsHistoriques: ["o_thorax_dyspnee"], assist: "chest_pain_dyspnoea", rag: { domaine: "OBST", scores: ["miniPIERS"] } },
  { id: "saignement_douleur", libelle: "Saignement vaginal avec douleur abdominale", type: "choix", options: OUI_NON, episode: "obstetrique", champsHistoriques: ["o_saignement_douleur"], assist: "vaginal_bleeding_abdominal_pain", rag: { domaine: "OBST", scores: ["miniPIERS"] } },
  { id: "presentation", libelle: "Présentation", type: "choix", episode: "obstetrique", champsHistoriques: ["ec_presentation", "o_pres"] },
  ...(
    [
      ["mtev_antecedent", "Antécédent de MTEV", "o_atcd_vte", "previous_vte", "socle"],
      ["mtev_circonstances", "Circonstances de l'antécédent de MTEV", "o_vte_atcd_type", "previous_vte_surgery_only", "socle"],
      ["varices_importantes", "Varices importantes", "o_vte_varices", "vte_varicose_veins", "socle"],
      ["comorbidite_thrombotique", "Comorbidité à risque thrombotique", "o_vte_comorbidites", "vte_comorbidity", "socle"],
      ["hyperemese", "Hyperemesis", "o_hyperemese", "hyperemesis", "obstetrique"],
      ["sho_actuel", "Hyperstimulation ovarienne actuelle", "o_sho_actuel", "current_ohss", "obstetrique"],
      ["infection_systemique", "Infection systémique", "o_vte_inf", "vte_current_infection", "obstetrique"],
      ["immobilisation", "Immobilisation, déshydratation", "o_vte_immob", "vte_immobility", "obstetrique"],
      ["chirurgie_grossesse", "Chirurgie pendant la grossesse", "o_vte_chir", "vte_surgical", "obstetrique"],
    ] as const
  ).map(([id, libelle, champ, assist, episode]): DefinitionChamp => ({
    id, libelle, type: "choix", episode, champsHistoriques: [champ], assist,
    rag: { domaine: "OBST", pathologies: ["OB-26"], scores: ["VTE_RCOG"] },
  })),
  ...(
    [
      ["atcd_hta_gravidique", "ATCD HTA gravidique", "o_atcd_hta_gross", "socle"],
      ["atcd_rciu", "ATCD RCIU", "o_atcd_rciu", "socle"],
      ["atcd_mfiu", "ATCD mort fœtale in utero", "o_atcd_mfiu", "socle"],
      ["atcd_hpp", "ATCD hémorragie du post-partum", "o_atcd_hpp", "socle"],
      ["atcd_diabete_gestationnel", "ATCD diabète gestationnel", "o_atcd_dg", "socle"],
      ["date_dernier_accouchement", "Date du dernier accouchement", "o_date_dernier_acc", "socle"],
      ["preeclampsie_familiale", "Prééclampsie familiale", "fam_pe", "socle"],
      ["alcool", "Alcool", "alcool", "socle"],
      ["grossesse_desiree", "Grossesse désirée", "o_desir", "obstetrique"],
      ["grossesse_planifiee", "Grossesse planifiée", "o_planifiee", "obstetrique"],
      ["signes_sympathiques", "Signes sympathiques", "o_signes_sympa", "obstetrique"],
      ["saignements_debut", "Saignements (début de grossesse)", "o_saignements_debut", "obstetrique"],
      ["douleurs_debut", "Douleurs (début de grossesse)", "o_douleurs_debut", "obstetrique"],
      ["symptomes_urinaires", "Symptômes urinaires", "o_sympt_urinaires", "obstetrique"],
      ["vaccinations_grossesse", "Vaccinations (grossesse)", "o_vaccins", "obstetrique"],
      ["soutien_social", "Soutien social", "o_soutien_social", "obstetrique"],
      ["depistage_violences", "Dépistage des violences (confidentiel)", "o_violences", "obstetrique"],
      ["cicatrice_uterine", "Cicatrice utérine", "o_cicatrice_uterine", "socle"],
    ] as const
  ).map(([id, libelle, champ, episode]): DefinitionChamp => ({
    id, libelle, type: champ === "o_date_dernier_acc" ? "date" : champ === "o_vaccins" ? "texte" : "choix", episode, champsHistoriques: [champ],
    rag: { domaine: "OBST" },
  })),
];

export const CHAMPS = [...CHAMPS_OBSTETRIQUE];
export const CHAMP_PAR_ID = new Map(CHAMPS.map((c) => [c.id, c]));

export type Verification = { ok: true; valeur: string | number } | { ok: false; message: string };

/** Contrôle de saisie : message court et correction proposée quand c'est possible (ex. TA « 12/8 » en cmHg). */
export function verifierSaisie(def: DefinitionChamp, brut: string): Verification {
  const s = brut.trim();
  if (!s) return { ok: false, message: "Valeur vide : choisir « non fait » ou « non applicable » si besoin." };
  if (def.type !== "nombre") return { ok: true, valeur: s };
  const n = Number(s.replace(",", "."));
  if (!Number.isFinite(n)) return { ok: false, message: `${def.libelle} : nombre attendu${def.unite ? ` (${def.unite})` : ""}.` };
  if (def.plage && (n < def.plage.min || n > def.plage.max)) {
    const x10 = n * 10;
    const hint = def.unite === "mmHg" && x10 >= def.plage.min && x10 <= def.plage.max ? ` Vouliez-vous dire ${x10} mmHg ?` : "";
    return { ok: false, message: `${def.libelle} hors plage plausible (${def.plage.min}-${def.plage.max} ${def.unite ?? ""}).${hint}` };
  }
  return { ok: true, valeur: n };
}

export const ETATS_EXPLICITES: EtatValeur[] = ["non_fait", "non_applicable", "inconnu"];
