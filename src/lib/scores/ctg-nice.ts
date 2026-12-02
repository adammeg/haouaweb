import type { ScoreResult } from "./types";

/**
 * Catégorisation CTG intrapartum selon NICE NG229 (2026), proposée au choix avec FIGO 2015 (décision du médecin du
 * 30/11/2026). Quatre caractéristiques notées blanche, orange ou rouge : contractions (1.4.12), rythme de base (1.4.15),
 * variabilité (1.4.18), décélérations (1.4.24) ; synthèse 1.4.32 ; conduite 1.5.4 à 1.5.7. Les choix proposés reprennent
 * les catégories de NICE mot pour mot : une situation hors de ces catégories reste à l'appréciation du médecin.
 */

export type Couleur = "blanche" | "orange" | "rouge";
export type CtgNiceContractions = "lt5" | "ge5" | "hypertonie";
export type CtgNiceVariabilite = "5_25" | "lt5_30_50" | "gt25_10" | "lt5_gt50" | "gt25_gt10" | "sinusoidal";
export type CtgNiceDecel =
  | "aucune"
  | "precoces"
  | "variables_sans"
  | "variables_inq_rep_lt30"
  | "variables_inq_nonrep_gt30"
  | "variables_inq_rep_gt30"
  | "tardives"
  | "prolongee";

export interface CtgNiceInput {
  contractions: CtgNiceContractions;
  /** Rythme de base (battements par minute). */
  rythme: number;
  /** Hausse du rythme de base ≥ 20 bpm depuis le début du travail ou la revue d'il y a une heure. */
  hausse20: boolean;
  /** Rythme de base impossible à déterminer. */
  indetermine: boolean;
  variabilite: CtgNiceVariabilite;
  decelerations: CtgNiceDecel;
  /** Facteurs de risque intrapartum supplémentaires (travail lent, sepsis, méconium) : change la conduite si suspect. */
  facteursRisque: boolean;
}

export const CTG_NICE_DEFAULT: CtgNiceInput = {
  contractions: "lt5",
  rythme: 0,
  hausse20: false,
  indetermine: false,
  variabilite: "5_25",
  decelerations: "aucune",
  facteursRisque: false,
};

export const LIBELLES_NICE = {
  contractions: { lt5: "Moins de 5 contractions en 10 min", ge5: "5 contractions ou plus en 10 min (repos réduit)", hypertonie: "Hypertonie" },
  variabilite: {
    "5_25": "5 à 25 bpm",
    lt5_30_50: "< 5 bpm pendant 30 à 50 min",
    gt25_10: "> 25 bpm jusqu'à 10 min",
    lt5_gt50: "< 5 bpm plus de 50 min",
    gt25_gt10: "> 25 bpm plus de 10 min",
    sinusoidal: "Sinusoïdal",
  },
  decelerations: {
    aucune: "Aucune",
    precoces: "Précoces",
    variables_sans: "Variables sans caractéristique inquiétante",
    variables_inq_rep_lt30: "Variables répétitives avec caractéristique inquiétante, moins de 30 min",
    variables_inq_nonrep_gt30: "Variables non répétitives avec caractéristique inquiétante, plus de 30 min",
    variables_inq_rep_gt30: "Variables répétitives avec caractéristique inquiétante, plus de 30 min",
    tardives: "Tardives",
    prolongee: "Bradycardie aiguë ou décélération prolongée ≥ 3 min",
  },
} as const;

const COULEUR_VARIABILITE: Record<CtgNiceVariabilite, Couleur> = {
  "5_25": "blanche",
  lt5_30_50: "orange",
  gt25_10: "orange",
  lt5_gt50: "rouge",
  gt25_gt10: "rouge",
  sinusoidal: "rouge",
};
const COULEUR_DECEL: Record<CtgNiceDecel, Couleur> = {
  aucune: "blanche",
  precoces: "blanche",
  variables_sans: "blanche",
  variables_inq_rep_lt30: "orange",
  variables_inq_nonrep_gt30: "orange",
  variables_inq_rep_gt30: "rouge",
  tardives: "rouge",
  prolongee: "rouge",
};

export function couleurRythme(i: Pick<CtgNiceInput, "rythme" | "hausse20" | "indetermine">): Couleur | null {
  if (i.indetermine) return "orange";
  if (!i.rythme || i.rythme <= 0) return null;
  if (i.rythme < 100 || i.rythme > 160) return "rouge";
  if (i.rythme < 110 || i.hausse20) return "orange";
  return "blanche";
}

/** Synthèse NICE NG229 1.4.32 : normal (4 blanches), suspect (1 orange), pathologique (1 rouge ou ≥ 2 oranges). */
export function categorieNice(couleurs: Couleur[]): "normal" | "suspect" | "pathologique" {
  const oranges = couleurs.filter((c) => c === "orange").length;
  if (couleurs.includes("rouge") || oranges >= 2) return "pathologique";
  return oranges === 1 ? "suspect" : "normal";
}

export function calcCtgNice(input: CtgNiceInput): ScoreResult | null {
  const rythme = couleurRythme(input);
  if (!rythme) return null;
  const caracteristiques: [string, Couleur, string][] = [
    ["Contractions", input.contractions === "lt5" ? "blanche" : "orange", LIBELLES_NICE.contractions[input.contractions]],
    ["Rythme de base", rythme, input.indetermine ? "Indéterminable" : `${input.rythme} bpm${input.hausse20 ? ", hausse ≥ 20 bpm" : ""}`],
    ["Variabilité", COULEUR_VARIABILITE[input.variabilite], LIBELLES_NICE.variabilite[input.variabilite]],
    ["Décélérations", COULEUR_DECEL[input.decelerations], LIBELLES_NICE.decelerations[input.decelerations]],
  ];
  const cat = categorieNice(caracteristiques.map((c) => c[1]));
  const remarques: string[] = [];
  if (!input.indetermine && input.rythme >= 100 && input.rythme < 110)
    remarques.push("Rythme de 100 à 109 bpm stable pendant tout le travail, variabilité normale et sans décélération variable ni tardive : poursuivre la prise en charge habituelle (1.4.16).");
  if (input.variabilite !== "5_25" && input.variabilite !== "gt25_10")
    remarques.push("Absence ou réduction de la variabilité : revoir l'ensemble du tableau clinique, seuil bas pour une naissance accélérée (1.4.17, 1.4.20).");

  const conduite =
    cat === "normal"
      ? "Poursuivre le CTG et la prise en charge habituelle ; évaluation complète du risque au moins toutes les heures, documentée (NICE NG229, 1.5.4)."
      : cat === "suspect"
        ? input.facteursRisque
          ? "Évaluation complète du risque avec constantes maternelles, recherche des causes et mesures conservatrices, avis urgent d'un obstétricien ou d'une sage-femme senior ; envisager la stimulation du scalp fœtal ou une naissance accélérée (NICE NG229, 1.5.6)."
          : "Évaluation complète du risque avec constantes maternelles ; des accélérations rendent une acidose peu probable ; rechercher la cause d'un changement et appliquer les mesures conservatrices (NICE NG229, 1.5.5)."
        : "Avis urgent d'un obstétricien et d'une sage-femme senior ; exclure un événement aigu (procidence du cordon, hématome rétroplacentaire, rupture utérine) ; évaluation complète du risque et mesures conservatrices (NICE NG229, 1.5.7).";

  const label = cat === "normal" ? "NORMAL" : cat === "suspect" ? "SUSPECT" : "PATHOLOGIQUE";
  return {
    value: label,
    raw: caracteristiques.filter((c) => c[1] !== "blanche").length,
    max: 4,
    level: cat === "normal" ? "low" : cat === "suspect" ? "medium" : "critical",
    label,
    interpretation: `${conduite}${remarques.length ? `<br>${remarques.join("<br>")}` : ""}`,
    details: caracteristiques.map(([k, c, v]) => ({ label: k, value: `${c} : ${v}` })),
  };
}
