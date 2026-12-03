/**
 * Délais du centre pour le calendrier de stimulation daté (03/12/2026).
 *
 * Décision du médecin du 03/12/2026 : en attendant des sources dans le RAG, les délais nécessaires aux dates sont ceux
 * du centre. Les valeurs par défaut sont des usages courants, à valider par le médecin dans Paramètres ; toute date qui
 * en dépend est marquée « délai du centre » dans le calendrier, à part des repères ESHRE sourcés. Aucun de ces délais
 * n'a de source dans le RAG : intervalle déclenchement-ponction et délai de la β-hCG sont listés « source en attente »
 * dans docs/refonte-workflow/04-phase3-pma.md.
 *
 * Seul le début du soutien lutéal est encadré par une source : ESHRE 2025 R106 (entre le soir de la ponction et J3).
 */

export type DelaisCentrePma = {
  /** Jour du cycle (J1 = premier jour des règles) du début des gonadotrophines. */
  stimDebutJourCycle: number;
  /** Jour de stimulation du début de l'antagoniste (protocole fixe, ESHRE 2025 R023). */
  antagonisteJourStim: number;
  /** Protocole long : jour du cycle précédent du début de l'agoniste. */
  longAgonisteJourCycle: number;
  /** Protocole long : durée de la désensibilisation avant le début des gonadotrophines (jours). */
  longDesensibilisationJours: number;
  /** Jour de stimulation de la première échographie de monitorage. */
  echoPremierJourStim: number;
  /** Intervalle entre deux échographies de monitorage (jours). */
  echoIntervalleJours: number;
  /** Jour de stimulation estimé du déclenchement (remplacé par l'heure réelle dès qu'elle est saisie). */
  declenchementJourStimEstime: number;
  /** Heure habituelle du déclenchement (HH:MM). */
  heureDeclenchement: string;
  /** Intervalle déclenchement-ponction (heures). */
  ponctionHeuresApresDeclenchement: number;
  /** Stade du transfert frais par défaut (jours après la ponction). */
  transfertJour: 2 | 3 | 5;
  /** Délai du dosage de la β-hCG après la ponction (jours). */
  bhcgJoursApresPonction: number;
  /** Début de la progestérone après la ponction (jours) : 0 = soir de la ponction ; ESHRE 2025 R106 : 0 à 3. */
  soutienLutealDebutJours: number;
  /** Cycle naturel modifié : jour du cycle de la première échographie. */
  naturelEchoJourCycle: number;
  /** Cycle naturel modifié : jour du cycle estimé du déclenchement. */
  naturelDeclenchementJourCycle: number;
  /** DuoStim : début de la deuxième stimulation après la première ponction (jours). */
  duostimDeuxiemeDebutJours: number;
};

/** Usages courants proposés par défaut ; à valider par le médecin (Paramètres, « Délais PMA du centre »). */
export const DELAIS_CENTRE_DEFAUT: DelaisCentrePma = {
  stimDebutJourCycle: 2,
  antagonisteJourStim: 6,
  longAgonisteJourCycle: 21,
  longDesensibilisationJours: 14,
  echoPremierJourStim: 6,
  echoIntervalleJours: 2,
  declenchementJourStimEstime: 11,
  heureDeclenchement: "21:00",
  ponctionHeuresApresDeclenchement: 36,
  transfertJour: 5,
  bhcgJoursApresPonction: 14,
  soutienLutealDebutJours: 0,
  naturelEchoJourCycle: 8,
  naturelDeclenchementJourCycle: 13,
  duostimDeuxiemeDebutJours: 5,
};

type Borne = { min: number; max: number; libelle: string };

/** Bornes de saisie (garde-fous de vraisemblance, pas des recommandations). */
export const BORNES_DELAIS: Record<Exclude<keyof DelaisCentrePma, "heureDeclenchement" | "transfertJour">, Borne> = {
  stimDebutJourCycle: { min: 1, max: 5, libelle: "Début des gonadotrophines (jour du cycle)" },
  antagonisteJourStim: { min: 3, max: 9, libelle: "Début de l'antagoniste (jour de stimulation)" },
  longAgonisteJourCycle: { min: 1, max: 28, libelle: "Protocole long : début de l'agoniste (jour du cycle précédent)" },
  longDesensibilisationJours: { min: 7, max: 35, libelle: "Protocole long : durée de la désensibilisation (jours)" },
  echoPremierJourStim: { min: 3, max: 10, libelle: "Première échographie de monitorage (jour de stimulation)" },
  echoIntervalleJours: { min: 1, max: 4, libelle: "Intervalle entre deux échographies (jours)" },
  declenchementJourStimEstime: { min: 7, max: 16, libelle: "Déclenchement estimé (jour de stimulation)" },
  ponctionHeuresApresDeclenchement: { min: 30, max: 40, libelle: "Ponction après le déclenchement (heures)" },
  bhcgJoursApresPonction: { min: 9, max: 21, libelle: "β-hCG après la ponction (jours)" },
  soutienLutealDebutJours: { min: 0, max: 3, libelle: "Début de la progestérone après la ponction (jours)" },
  naturelEchoJourCycle: { min: 5, max: 14, libelle: "Cycle naturel : première échographie (jour du cycle)" },
  naturelDeclenchementJourCycle: { min: 8, max: 20, libelle: "Cycle naturel : déclenchement estimé (jour du cycle)" },
  duostimDeuxiemeDebutJours: { min: 1, max: 10, libelle: "DuoStim : deuxième stimulation après la ponction (jours)" },
};

/** Délais effectifs : valeurs du centre valides, sinon valeurs par défaut. */
export function delaisEffectifs(centre?: Partial<DelaisCentrePma> | null): DelaisCentrePma {
  const d: DelaisCentrePma = { ...DELAIS_CENTRE_DEFAUT };
  if (!centre) return d;
  for (const [k, b] of Object.entries(BORNES_DELAIS) as [keyof typeof BORNES_DELAIS, Borne][]) {
    const v = centre[k];
    if (typeof v === "number" && Number.isInteger(v) && v >= b.min && v <= b.max) d[k] = v;
  }
  if (typeof centre.heureDeclenchement === "string" && /^([01]\d|2[0-3]):[0-5]\d$/.test(centre.heureDeclenchement)) {
    d.heureDeclenchement = centre.heureDeclenchement;
  }
  if (centre.transfertJour === 2 || centre.transfertJour === 3 || centre.transfertJour === 5) d.transfertJour = centre.transfertJour;
  return d;
}
