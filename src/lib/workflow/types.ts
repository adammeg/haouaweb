/**
 * Modèle du workflow par épisodes (refonte, phase 1A). Schémas validés le 29/11/2026 :
 * docs/refonte-workflow/01-phase1a-fondations.md, § 3. Évolutions additives uniquement.
 */

export type EtatValeur = "renseigne" | "non_fait" | "non_applicable" | "inconnu";
export type OrigineValeur = "saisie" | "import" | "reprise" | "calcul";

/** Valeur d'un champ : « non fait » et « non applicable » sont explicites, distincts de l'absence de valeur. */
export type ValeurChamp = {
  v: string | number | boolean | null;
  etat: EtatValeur;
  unite?: string;
  origine: OrigineValeur;
  /** Date ISO de la saisie ou de l'examen. */
  le: string;
  /** Auteur (identifiant du médecin ou de l'utilisateur) ; « reprise » pour la double écriture. */
  par: string;
};

export type Donnees = Record<string, ValeurChamp>;

export type TypeEpisode = "obstetrique" | "gynecologie" | "pma";
export type EtatEpisode = "ouvert" | "clos" | "annule";

export type ModificationTerme = { le: string; par: string; avant: unknown; apres: unknown; motif?: string };

/** Terme obstétrical : source de vérité unique de l'épisode de grossesse. */
export type TermeObstetrical = {
  ddr?: string;
  ddrCertitude: "certaine" | "incertaine" | "inconnue";
  cyclesReguliers?: boolean;
  conception: "spontanee" | "pma";
  datePonction?: string;
  dateTransfert?: string;
  /** Âge de l'embryon au transfert, en jours (2, 3, 5 ou 6). */
  stadeEmbryonJours?: number;
  datation?: { date: string; lccMm: number; termeEchoJours: number };
  /** Base retenue par le médecin ; jamais changée automatiquement. */
  retenu: "ddr" | "lcc" | "pma";
  /** Équivalent DDR retenu (date à partir de laquelle on compte les SA). */
  dateOrigineSA: string;
  dpa: string;
  convention: "40SA";
  historique: ModificationTerme[];
};

export type IssueEpisode = { code: string; date: string; details: Donnees };

export type Episode = {
  _id: string;
  doctorId: string;
  patientId: string;
  coupleId?: string;
  type: TypeEpisode;
  etat: EtatEpisode;
  ouvertLe: string;
  closLe?: string;
  origine?: { episodeId: string; motif: string };
  terme?: TermeObstetrical;
  motif?: string;
  etape?: string;
  donnees: Donnees;
  issue?: IssueEpisode;
  version: number;
};

export type TypeEvenement =
  | "consultation"
  | "bio"
  | "echo"
  | "accouchement"
  | "post_partum"
  | "monitorage"
  | "ponction"
  | "laboratoire"
  | "transfert"
  | "stimulation"
  | "declenchement"
  | "complication";

export type EpisodeEvenement = {
  _id: string;
  doctorId: string;
  patientId: string;
  episodeId: string;
  type: TypeEvenement;
  date: string;
  donnees: Donnees;
  auteur: string;
  createdAt: string;
  version: number;
};

export type PatientWorkflow = {
  _id: string;
  doctorId: string;
  patientId: string;
  sexe: "F" | "M";
  socle: Donnees;
  createdAt: string;
  updatedAt: string;
  version: number;
};

export type Couple = { _id: string; doctorId: string; femmePatientId: string; hommePatientId: string; createdAt: string };

export type ActionAudit =
  | "creation"
  | "modification"
  | "cloture"
  | "decision"
  | "verification_identite"
  | "consultation_sensible";

export type EntreeAudit = {
  at: string;
  acteur: { doctorId: string; userId?: string; role?: string };
  action: ActionAudit;
  entite: { type: "patient" | "episode" | "evenement" | "couple"; id: string };
  patientId: string;
  changements: { champ: string; avant: unknown; apres: unknown }[];
  motif?: string;
};
