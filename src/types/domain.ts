import type { EtatValeur, TermeObstetrical } from "@/lib/workflow/types";
/** Aligné sur la logique HawaeMD (spécialités + dossier clinique). */

export type Specialty = "gyn" | "obst" | "inf";

export const SPECIALTY_LABELS: Record<Specialty, string> = {
  gyn: "Gynécologie",
  obst: "Obstétrique",
  inf: "Infertilité / AMP",
};

export type UserRole =
  | "chef"
  | "medecin"
  | "secretaire"
  | "resident"
  | "intern";

export const ROLE_LABELS: Record<UserRole, string> = {
  chef: "Chef de service",
  medecin: "Médecin",
  secretaire: "Secrétaire",
  resident: "Résident(e)",
  intern: "Interne",
};

export interface UserProfile {
  id: string;
  name: string;
  role: UserRole;
  color: string;
  initials: string;
  /** Mode d'affichage de Hawae Assist choisi par l'utilisateur (champ additif, 01/12/2026). Absent = clinique. */
  modeAssist?: ModeAssist;
}

export type ModeAssist = "clinique" | "academique";

export interface OrdoLine {
  id: string;
  dci: string;
  dose: string;
  posologie: string;
  duree: string;
  boites?: number;
  cat?: string;
}

/** Entrée d’historique assistant Hawae stockée sur le dossier patient. */
export interface HawaeIaExchange {
  id: string;
  at: string;
  mode: "diagnostic" | "question";
  /** Saisie médecin si mode === "question" */
  question?: string;
  reply: string;
  /**
   * Empreinte clinique (sans historique IA ni timestamps) au moment de la génération ;
   * permet de réafficher la dernière analyse sans rappeler l’API si le dossier n’a pas bougé.
   */
  contextKeyAtGeneration?: string;
  /** Traçabilité de la génération, sans exposer de secret fournisseur. */
  provider?: string;
  model?: string;
  promptVersion?: string;
  revision?: string;
  cacheVersion?: string;
  /** Moteur de règles du contexte de la génération (« python » ou « typescript ») : une réponse n'est réaffichée que si le même moteur est actif. */
  rulesSource?: "python" | "typescript";
  knowledgeVersion?: string;
  engineVersion?: string;
  evidenceIds?: string[];
  learningGenerationId?: string;
  learningCaseIds?: string[];
  learningVersion?: string;
  structuredAnalysisJson?: string;
}

/** Snapshot dossier — champs optionnels pour évolution sans migration lourde. */
/**
 * Suivi d'une ligne « À traiter » (audit UX du 02/12/2026, champ additif) : contact noté et report d'affichage.
 * Ne ferme jamais la ligne : elle disparaît seulement quand le résultat est saisi dans le dossier.
 */
export type SuiviBoucle = {
  /** Date (AAAA-MM-JJ) du dernier contact noté avec la patiente. */
  contacteeLe?: string;
  /** Ligne masquée de « À traiter » jusqu'à cette date exclue (AAAA-MM-JJ). */
  reporteJusquau?: string;
};

export interface PatientSnapshot {
  id: string;
  /** Suivi des lignes « À traiter », par identifiant de ligne (champ additif, 02/12/2026). */
  suiviBoucles?: Record<string, SuiviBoucle>;
  specialite: Specialty | "";
  nom?: string;
  prenom?: string;
  ddn?: string;
  tel?: string;
  profession?: string;
  cin?: string;
  motif?: string;
  symptomes?: string;
  debut?: string;
  hta?: string;
  diabete?: string;
  thyroide?: string;
  atcdMed?: string;
  chir?: string;
  tabac?: string;
  traitements?: string;
  imc?: string;
  allergies?: string;
  eva?: string;
  g_ddr?: string;
  g_cycle?: string;
  g_regles?: string;
  g_reg?: string;
  g_dysmen?: string;
  g_abond?: string;
  g_metro?: string;
  g_leuco?: string;
  g_menarche?: string;
  g_meno?: string;
  g_sex?: string;
  g_dysp?: string;
  g_contra?: string;
  g_fcv?: string;
  g_fcv_res?: string;
  g_ist?: string;
  g_patho?: string;
  g_gest?: string;
  g_par?: string;
  g_abort?: string;
  g_endometriose?: string;
  g_prolapsus?: string;
  g_oncologie?: string;
  g_kyste_diam?: string;
  g_he4?: string;
  ethnie?: string;
  o_gest?: string;
  o_par?: string;
  o_abort?: string;
  o_ddr?: string;
  o_terme?: string;
  o_dpa?: string;
  o_type?: string;
  o_concept?: string;
  o_suivi?: string;
  o_grp?: string;
  o_rai?: string;
  o_toxo?: string;
  o_rubeo?: string;
  o_hbv?: string;
  o_vih?: string;
  o_ecbu?: string;
  o_hb?: string;
  o_gly?: string;
  o_hu?: string;
  o_pres?: string;
  o_bcf?: string;
  o_ta?: string;
  o_poids?: string;
  o_ncs?: string;
  o_indcs?: string;
  o_atcd_gross?: string;
  o_complic?: string;
  o_maf?: string;
  o_cu?: string;
  o_oed?: string;
  o_pdstot?: string;
  o_nt?: string;
  o_papp_a_raw?: string;
  o_papp_a_unit?: string;
  o_papp_a_mom?: string;
  o_bhcg_raw?: string;
  o_bhcg_unit?: string;
  o_bhcg_mom?: string;
  o_plgf_raw?: string;
  o_plgf_mom?: string;
  o_os_nasal?: string;
  o_dv_flux?: string;
  o_uta_ip_g?: string;
  o_uta_ip_d?: string;
  o_map?: string;
  o_bip?: string;
  o_pc?: string;
  o_ca?: string;
  o_lf?: string;
  o_pfe?: string;
  o_col?: string;
  o_ip_ao?: string;
  o_edf?: string;
  o_ip_acm?: string;
  o_ip_dv?: string;
  o_bpp_nst?: string;
  o_bpp_resp?: string;
  o_bpp_mvt?: string;
  o_bpp_tonus?: string;
  o_bpp_la?: string;
  o_hgpo_t1?: string;
  o_hgpo_t2?: string;
  o_atcd_pe?: string;
  o_atcd_prematurite?: string;
  o_atcd_vte?: string;
  o_thrombophilie?: string;
  o_led?: string;
  o_apl?: string;
  o_vte_immob?: string;
  o_vte_inf?: string;
  o_vte_chir?: string;
  /** Circonstances de l'antécédent de MTEV : « chirurgie » = épisode unique provoqué par une chirurgie majeure, « autre ». */
  o_vte_atcd_type?: string;
  /** Varices importantes (oui / non). */
  o_vte_varices?: string;
  /** Comorbidité à risque thrombotique de l'annexe I du RCOG (oui / non). */
  o_vte_comorbidites?: string;
  /** Hyperemesis, grossesse en cours (oui / non). */
  o_hyperemese?: string;
  /** Syndrome d'hyperstimulation ovarienne actuel (oui / non). */
  o_sho_actuel?: string;
  /** Premier entretien (§ 6.2). Antécédents obstétricaux complémentaires (anamnèse commune), oui / non. */
  o_atcd_hta_gross?: string;
  o_atcd_rciu?: string;
  o_atcd_mfiu?: string;
  o_atcd_hpp?: string;
  o_atcd_dg?: string;
  /** Date du dernier accouchement (AAAA-MM-JJ). */
  o_date_dernier_acc?: string;
  /** Prééclampsie chez la mère ou une sœur (oui / non). */
  fam_pe?: string;
  /** Consommation d'alcool : non / occasionnel / regulier. */
  alcool?: string;
  /** Grossesse en cours : désirée / non_desiree / ambivalente. */
  o_desir?: string;
  o_planifiee?: string;
  /** Signes sympathiques : absents / moderes / importants. */
  o_signes_sympa?: string;
  o_saignements_debut?: string;
  o_douleurs_debut?: string;
  o_sympt_urinaires?: string;
  /** Vaccinations faites ou proposées pendant la grossesse (texte). */
  o_vaccins?: string;
  /** Soutien social : entouree / isolee / precarite. */
  o_soutien_social?: string;
  /**
   * Dépistage des violences : non_posee / non / oui / refus. Donnée sensible : jamais dans le bandeau, le résumé, le
   * contexte envoyé à l'IA ni le jeu d'entraînement.
   */
  o_violences?: string;
  /** Cicatrice utérine (module accreta) : aucune / cesarienne / myomectomie / autre. */
  o_cicatrice_uterine?: string;
  /** Accouchement de la grossesse en cours (§ 6.10), saisi puis validé : voir lib/workflow/accouchement.ts. */
  o_accouchement?: Accouchement;
  /** Contacts postnatals datés (§ 6.11). */
  o_postpartum?: ContactPostnatal[];
  /** Clôture de l'épisode de grossesse : issue structurée ; aucune donnée n'est effacée. */
  o_episode_cloture?: ClotureGrossesse;
  /** Gynécologie (phase 2) : motif structuré de la consultation (code, voir lib/workflow/gyn-episodes.ts). */
  g_motif_code?: string;
  /** Épisodes gynécologiques, un par motif, ouverts puis clos à la résolution. */
  g_episodes?: EpisodeGynMotif[];
  /** Sexe du dossier (le dossier du conjoint en PMA est « M » ; absent : dossier féminin). */
  sexe?: "F" | "M";
  /** PMA : lien vers le dossier du conjoint. */
  couple?: LienCouple;
  /** PMA : cycles (un épisode par cycle). */
  pma_cycles?: CyclePma[];
  /** Contraception : situations OMS MEC 2025 retenues. */
  g_mec?: SituationsMec;
  /** Examens prescrits, suivis jusqu'au résultat. */
  examensPrescrits?: ExamenPrescrit[];
  o_bandelette?: string;
  o_cephalees?: string;
  o_epigastre?: string;
  o_thorax_dyspnee?: string;
  o_saignement_douleur?: string;
  i_duree?: string;
  i_type?: string;
  i_ddr?: string;
  i_cycle?: string;
  i_reg?: string;
  i_dysmen?: string;
  i_dysp?: string;
  i_sopk?: string;
  i_menarche?: string;
  i_contra?: string;
  i_hormones?: string;
  i_cfa?: string;
  i_amh_ngml?: string;
  i_amh_pmol?: string;
  i_hsg?: string;
  i_hystero?: string;
  i_coelio?: string;
  i_amp?: string;
  i_tentatives_fiv?: string;
  i_mauvaise_reponse?: string;
  i_ovocytes_precedents?: string;
  i_atcd_ohss?: string;
  i_cause_inf?: string;
  i_ca125?: string;
  i_he4_inf?: string;
  i_kyste_diam?: string;
  i_age_h?: string;
  i_spermo?: string;
  i_spermo_res?: string;
  i_ist?: string;
  i_homme_note?: string;
  i_gest?: string;
  i_par?: string;
  i_abort?: string;
  bio_hb?: string;
  bio_vgm?: string;
  bio_gb?: string;
  bio_plq?: string;
  bio_ferritine?: string;
  bio_crp?: string;
  bio_tp?: string;
  bio_tca?: string;
  bio_fibri?: string;
  bio_ddimeres?: string;
  bio_creatinine?: string;
  bio_urique?: string;
  bio_proteinurie?: string;
  bio_asat?: string;
  bio_alat?: string;
  bio_tsh?: string;
  bio_fsh?: string;
  bio_lh?: string;
  bio_e2?: string;
  bio_prog?: string;
  bio_prl?: string;
  bio_testo?: string;
  bio_dheas?: string;
  bio_amh?: string;
  bio_gly?: string;
  bio_hgpo1?: string;
  bio_hgpo2?: string;
  bio_hba1c?: string;
  bio_bhcg?: string;
  bio_ca125?: string;
  bio_he4?: string;
  bio_rai?: string;
  bio_groupe?: string;
  bio_toxo?: string;
  bio_rubeole?: string;
  bio_ecbu?: string;
  bio_infect?: string;
  t2_date?: string;
  t2_ag?: string;
  t2_operateur?: string;
  t2_machine?: string;
  t2_qualite?: string;
  t2_position?: string;
  t2_bip?: string;
  t2_pc?: string;
  t2_ca?: string;
  t2_lf?: string;
  t2_pfe?: string;
  t2_col?: string;
  t2_ip_ao?: string;
  t2_edf?: string;
  t2_ip_acm?: string;
  t2_uta_g?: string;
  t2_uta_d?: string;
  t2_la?: string;
  t2_ila?: string;
  t2_encoche?: string;
  t2_placenta_loc?: string;
  t2_placenta_grade?: string;
  t2_dist_col?: string;
  t2_placenta_asp?: string;
  t2_csp?: string;
  t2_cerv?: string;
  t2_cist_magna?: string;
  t2_atrium?: string;
  t2_profil?: string;
  t2_levres?: string;
  t2_situs?: string;
  t2_4cav?: string;
  t2_vej?: string;
  t2_3vt?: string;
  t2_fcf?: string;
  t2_rythme?: string;
  t2_poumons?: string;
  t2_estomac?: string;
  t2_paroi?: string;
  t2_reins?: string;
  t2_pyelon?: string;
  t2_vessie?: string;
  t2_rachis?: string;
  t2_membres?: string;
  t2_sexe?: string;
  t2_notes?: string;
  t2_ia_conclusion?: string;
  popq_aa?: string;
  popq_ba?: string;
  popq_c?: string;
  popq_d?: string;
  popq_ap?: string;
  popq_bp?: string;
  popq_gh?: string;
  popq_pb?: string;
  popq_tvl?: string;
  pfdi20_items?: number[];
  ec_ta?: string;
  ec_pouls?: string;
  ec_temp?: string;
  ec_poids?: string;
  ec_taille?: string;
  ec_hu?: string;
  ec_presentation?: string;
  ec_bcf?: string;
  ec_dil?: string;
  ec_eff?: string;
  ec_cons?: string;
  ec_hpres?: string;
  ec_conclusion?: string;
  /** JSON string[] — puces sélectionnées (examen clinique v50) */
  ec_chips?: string;
  /** Résultats échographie / imagerie (onglet bilans) */
  bio_imagerie?: string;
  lastSaved?: string;
  updatedAt?: string;
  /** Date de création du dossier, utilisée notamment pour les statistiques. */
  createdAt?: string;

  /** Ordonnance liée au dossier (persistée localement / synchro workspace). */
  ordonnanceLines?: OrdoLine[];
  ordonnanceNote?: string;
  ordonnanceValidite?: string;

  /** Historique des analyses et questions Hawae (persisté sur le dossier). */
  hawaeIaHistory?: HawaeIaExchange[];

  /** Dernier résultat Hawae Assist (JSON sérialisé). */
  hawaeAssistResultJson?: string;
  hawaeAssistAt?: string;

  /** Antécédents familiaux (anamnèse commune). */
  fam_sein_ovaire?: string;
  fam_diabete?: string;
  fam_hta?: string;
  fam_thrombose?: string;
  fam_genetique?: string;
  fam_details?: string;
  /** Journal daté des modifications de l'anamnèse commune. */
  socleLog?: SocleLogEntry[];
  /** Dernière confirmation « Rien de nouveau » de l'anamnèse commune (ISO). */
  socleConfirmedAt?: string;
  /** "1" une fois les anciens champs en double repris dans l'anamnèse commune. */
  socleMigrated?: string;
  /** Examens datés de la patiente (jamais vidés par une nouvelle consultation). */
  examens?: ExamEntry[];
  bio_syphilis?: string;
  bio_sgb?: string;
  bio_sflt_plgf?: string;
  bio_t4l?: string;
  /** Cycle en cours (consultation gynécologique). */
  g_regles_act_duree?: string;
  g_regles_act_abond?: string;
  g_leuco_signes?: string;
  g_grossesse_possible?: string;
  g_symptomes_cycle?: string;
  /** Terme obstétrical tracé (refonte du workflow) : source de vérité du terme de la grossesse. */
  o_terme_obst?: TermeObstetrical;
  /** États explicites des champs du registre (« non fait », « non applicable »), par identifiant de champ. */
  etatsChamps?: Record<string, EtatValeur>;
  /** Longueur cranio-caudale (mm), écho de datation. */
  o_lcc?: string;
  /**
   * Signes d'urgence évalués au poste (lib/workflow/signes-urgence.ts) : réponse et horodatage de la saisie, retenue
   * par les moteurs pendant une durée courte (voir ce module).
   */
  ec_signes_urgence?: Record<string, { v: "oui" | "non"; le: string }>;
  /** Situations cliniques retenues (lib/workflow/situations-cliniques.ts) : valeur du dictionnaire du moteur, horodatée. */
  ec_situations?: Record<string, { v: string; le: string }>;
}

export type SocleLogEntry = { date: string; text: string };

/** Nouveau-né (un par enfant). Valeurs saisies telles quelles (texte), unités dans les libellés. */
export type NouveauNe = {
  sexe?: string;
  poids?: string;
  taille?: string;
  pc?: string;
  apgar1?: string;
  apgar5?: string;
  apgar10?: string;
  ph?: string;
  lactates?: string;
  transfert?: string;
  mortNe?: string;
};

/** Contact postnatal daté (§ 6.11). */
export type ContactPostnatal = {
  id: string;
  date: string;
  ta?: string;
  pouls?: string;
  temperature?: string;
  saignement?: string;
  involution?: string;
  douleurEva?: string;
  perinee?: string;
  allaitement?: string;
  difficultesAllaitement?: string;
  /** Score total de l'EPDS (0-30) saisi tel quel, sans interprétation (seuil non sourcé dans le RAG). */
  epds?: string;
  contraception?: string;
  vaccins?: string;
  examensAReprogrammer?: string;
  reeducationPerineale?: string;
  notes?: string;
};

/** Épisode gynécologique d'un motif. */
export type EpisodeGynMotif = {
  motif: string;
  ouvertLe: string;
  closLe?: string;
  resolution?: string;
  /** Catégories PALM-COEIN retenues par le médecin (épisode « saignements » ; FIGO 2018) : P, A, LSM, LO, M, C, O, E, I, N. */
  palmCoein?: string[];
};

/** Lien de couple (PMA) : chaque membre garde son propre dossier ; les données d'un dossier ne sont jamais déplacées. */
export type LienCouple = {
  coupleId: string;
  conjointId: string;
  role: "femme" | "homme";
  lieLe: string;
  /** Date de la copie des données masculines saisies auparavant dans le dossier de la femme (copie, jamais suppression). */
  copieLe?: string;
};

/** Issue d'un cycle PMA (clôture obligatoire). */
export type IssueCyclePma = {
  code: "grossesse" | "pas_de_grossesse" | "sans_transfert" | "annule" | "abandon";
  date: string;
  resume?: string;
};

/** Jour de stimulation : produit et dose administrés (saisis par le médecin). */
export type JourStimulation = { id: string; date: string; gonadotrophine?: string; doseUI?: number; autres?: string };

/** Monitorage échographique : diamètres des follicules par ovaire (mm). */
export type MonitoragePma = { id: string; date: string; folliculesD: number[]; folliculesG: number[]; note?: string };

/** Déclenchement : produit, dose, heure exacte ; une seule mesure de l'endomètre ce jour-là (ESHRE 2025, R082). */
export type DeclenchementPma = {
  produit: "hcg_recombinante" | "hcg_urinaire" | "agoniste" | "agoniste_hcg";
  dose: string;
  /** Date et heure exactes (AAAA-MM-JJTHH:MM). */
  heure: string;
  endometreMm?: number;
};

/** Ponction ovocytaire. */
export type PonctionPma = { date: string; ovocytes: number; mii?: number; mi?: number; gv?: number; degeneres?: number; note?: string };

/** Fécondation : technique et origine du sperme. */
export type FecondationPma = {
  date: string;
  technique: "fiv" | "icsi" | "fiv_icsi";
  origineSperme: "ejacule_frais" | "ejacule_congele" | "chirurgical" | "donneur";
};

/** Observation datée d'un embryon : clivage (J2-J3) ou score de Gardner du blastocyste (consensus d'Istanbul 2025, table 9). */
export type ObservationEmbryon = {
  jour: number;
  date: string;
  cellules?: number;
  fragmentationPct?: number;
  expansion?: 1 | 2 | 3 | 4 | 5 | 6;
  icm?: "A" | "B" | "C" | "D";
  te?: "A" | "B" | "C" | "D";
  note?: string;
};

/** Devenir d'un embryon ; une vitrification exige le support et la localisation. */
export type DevenirEmbryon = {
  statut: "en_culture" | "transfere" | "vitrifie" | "ecarte";
  date: string;
  support?: string;
  localisation?: string;
  motif?: string;
};

/** Embryon : identifiant unique (dossier, cycle, rang), statut de fécondation, observations, devenir. */
export type EmbryonPma = {
  id: string;
  rang: number;
  pn?: "2PN" | "1PN" | "3PN" | "0PN" | "autre";
  observations: ObservationEmbryon[];
  devenir?: DevenirEmbryon;
};

/** Double vérification d'une étape critique (ESHRE LAB 2026, T11-T12) ; une discordance appelle l'escalade. */
export type VerificationLabo = {
  id: string;
  etape: "ponction" | "preparation_sperme" | "fecondation" | "transfert" | "vitrification" | "rechauffement";
  /** Date et heure (AAAA-MM-JJTHH:MM). */
  le: string;
  operateur1: string;
  operateur2: string;
  embryons?: string[];
  concordant: boolean;
  note?: string;
};

/** Transfert embryonnaire (frais : embryons du cycle ; congelé : embryons vitrifiés d'un cycle antérieur). */
export type TransfertPma = {
  date: string;
  type: "frais" | "congele";
  embryons: string[];
  echoguide?: boolean;
  endometreMm?: number;
  difficile?: boolean;
  note?: string;
};

/** Soutien lutéal (ESHRE 2025, R103 ; posologies usuelles R105). */
export type SoutienLutealPma = { produit: string; voie: "vaginale" | "im" | "sc" | "orale"; dose: string; debutLe: string };

/** Complication du cycle ; pour un SHO, signes cochés de la table 3 du RCOG (Green-top 5, 2016). */
export type ComplicationPma = {
  id: string;
  date: string;
  type: "sho" | "hemorragie" | "infection" | "torsion" | "geu" | "autre";
  signesSho?: string[];
  note?: string;
};

/** Cycle PMA = un épisode `pma`, de l'ouverture à la clôture avec issue. */
/**
 * Point de départ du calendrier de stimulation : premier jour des règles (J1 ; pour le protocole long, règles du cycle
 * précédent) ou premier jour d'injection, au choix du médecin.
 */
export type CalendrierCyclePma = {
  depart: "regles" | "stimulation";
  date: string;
  transfertJour?: 2 | 3 | 5;
};

export type CyclePma = {
  id: string;
  ouvertLe: string;
  technique?: "fiv" | "icsi" | "iiu" | "tec" | "preservation";
  closLe?: string;
  issue?: IssueCyclePma;
  /** Date de signature des consentements ; exigée avant le premier jour de stimulation. */
  consentementsSignesLe?: string;
  protocole?: string;
  /** Calendrier daté (03/12/2026) : point de départ choisi par le médecin et stade du transfert prévu. */
  calendrier?: CalendrierCyclePma;
  jours?: JourStimulation[];
  monitorages?: MonitoragePma[];
  declenchement?: DeclenchementPma;
  ponction?: PonctionPma;
  fecondation?: FecondationPma;
  embryons?: EmbryonPma[];
  verifications?: VerificationLabo[];
  transfert?: TransfertPma;
  soutienLuteal?: SoutienLutealPma;
  complications?: ComplicationPma[];
};

/** Situations OMS MEC 2025 retenues pour la contraception (codes du tableau récapitulatif) et suggestions écartées. */
export type SituationsMec = { situations: string[]; ecartees: string[]; le: string };

/** Examen prescrit (biologie ou imagerie) : boucle ouverte tant qu'aucun examen daté du même type ne le complète. */
export type ExamenPrescrit = {
  id: string;
  kind: "bio" | "echo";
  panel: string;
  prescritLe: string;
  /** Date à laquelle le résultat est attendu (choisie par le médecin) ; au-delà, l'examen apparaît dans « À traiter ». */
  attenduLe?: string;
  annuleLe?: string;
};

/**
 * Conclusion obligatoire d'une consultation terminée (02/12/2026) : diagnostic posé, ou attente d'un complément
 * (texte libre). Rappelée en tête du dossier à la consultation suivante.
 */
export type ClotureConsultation = { statut: "diagnostic" | "attente"; texte: string; le: string };

/** Clôture de l'épisode de grossesse. */
export type ClotureGrossesse = { date: string; issue: string; resume?: string; le: string };

/** Accouchement de la grossesse en cours. Dates et heures au format AAAA-MM-JJTHH:MM. */
export type Accouchement = {
  debutTravail?: string;
  modeEntree?: string;
  ruptureMembranes?: string;
  liquide?: string;
  saignementEntree?: string;
  partogrammeId?: string;
  analgesie?: string;
  oxytocine?: string;
  dilatationComplete?: string;
  debutEfforts?: string;
  naissance?: string;
  mode?: string;
  niveauExtraction?: string;
  rotation?: string;
  indication?: string;
  presentation?: string;
  nouveauNes?: NouveauNe[];
  delivranceDirigee?: string;
  delivranceHeure?: string;
  delivrance?: string;
  revisionUterine?: string;
  perteSanguineMl?: string;
  perteMesuree?: string;
  transfusion?: string;
  perinee?: string;
  episiotomie?: string;
  complicationsMaternelles?: string[];
  complicationsNeonatales?: string[];
  complicationsTexte?: string;
  /** Date de validation : l'anamnèse commune a été mise à jour une fois (G/P, césariennes, dernier accouchement). */
  valideLe?: string;
};

/** Examen daté : bilan biologique ou échographie. */
export type ExamEntry = {
  id: string;
  /** Date de l'examen (AAAA-MM-JJ). */
  date: string;
  kind: "bio" | "echo";
  /** Bilan ou type d'échographie (voir BIO_PANELS et ECHO_PANELS). */
  panel?: string;
  /** Terme à la date de l'examen, si grossesse en cours. */
  terme?: string;
  values: Record<string, string>;
  conclusion?: string;
  origin: "saisie" | "reprise" | "import";
  /** Document source (module Documents) quand l'examen a été lu depuis un PDF ou une photo. */
  documentId?: string;
  documentName?: string;
  /** Clichés joints (module Documents). */
  imageIds?: string[];
  /** Examen importé (origin « import ») : date et auteur de la validation des valeurs par le médecin (phase 4). */
  valideLe?: string;
  validePar?: string;
  createdAt?: string;
  updatedAt?: string;
};

export interface ConsultationEntry {
  id: string;
  date: string;
  specialite: Specialty | "";
  motif: string;
  symptomes: string;
  terme?: string;
  data: PatientSnapshot;
  /** Présente quand la consultation a été terminée par « Terminer la consultation ». */
  cloture?: ClotureConsultation;
}

export interface OrdoSuggestion {
  dci: string;
  dose: string;
  posologie: string;
  duree: string;
  boites?: number;
  cat?: string;
}

export interface OrdoTemplate {
  id: string;
  name: string;
  spec: Specialty | "all";
  icon: string;
  lignes: Omit<OrdoSuggestion, "cat">[];
}
