import type { ScoreResult } from "./types";

/**
 * Classification CTG intrapartum — FIGO 2015 (Ayres-de-Campos). Critères de durée alignés le 03/12/2026 sur la fiche
 * « CTG pendant le travail — FIGO 2015 » de la base de connaissances : sinusoïdal > 30 min ; tardives ou prolongées
 * répétées > 30 min (> 20 min si variabilité réduite) ; une décélération prolongée > 5 min ; variabilité réduite > 3 min
 * pendant les décélérations. Décélérations « répétées » = plus de 50 % des contractions.
 */

export type CtgVaria = "5_25" | "lt5" | "gt25" | "sinusoidal";
export type CtgAccel = "presentes" | "absentes";
export type CtgDecel =
  | "aucune"
  | "non_repetees"
  | "repetees"
  | "tardives_prolongees"
  | "prolongee_unique";

export interface CTGInput {
  fcf: number;
  varia: CtgVaria;
  /** Durée en minutes de l'anomalie de variabilité (réduite, augmentée ou sinusoïdale). */
  dureeVariaLt5: number;
  accel: CtgAccel;
  decel: CtgDecel;
  /** Durée en minutes : des décélérations tardives ou prolongées répétées, ou de la décélération prolongée unique. */
  dureeDecel: number;
  /** Variabilité réduite pendant plus de 3 minutes au cours des décélérations. */
  variaReduiteDecel: boolean;
}

export const CTG_DEFAULT: CTGInput = {
  fcf: 0,
  varia: "5_25",
  dureeVariaLt5: 0,
  accel: "presentes",
  decel: "aucune",
  dureeDecel: 0,
  variaReduiteDecel: false,
};

export function calcCTG(input: CTGInput): ScoreResult | null {
  const { fcf, varia, dureeVariaLt5, accel, decel, dureeDecel } = input;
  if (!fcf || fcf <= 0) return null;

  const pathologiques: string[] = [];
  const suspects: string[] = [];
  const depuis = (m: number) => (m ? ` depuis ${m} min` : " (durée à préciser)");

  if (fcf < 100) pathologiques.push(`Rythme de base ${fcf} bpm (< 100)`);
  else if (fcf < 110) suspects.push(`Rythme de base ${fcf} bpm (100–109)`);
  else if (fcf > 160) suspects.push(`Tachycardie ${fcf} bpm (> 160)`);

  if (varia === "sinusoidal") {
    if (dureeVariaLt5 > 30) pathologiques.push(`Tracé sinusoïdal depuis ${dureeVariaLt5} min (> 30 min)`);
    else suspects.push(`Tracé sinusoïdal${depuis(dureeVariaLt5)}`);
  } else if (varia === "lt5") {
    if (dureeVariaLt5 > 50) pathologiques.push(`Variabilité < 5 bpm depuis ${dureeVariaLt5} min (> 50 min)`);
    else suspects.push(`Variabilité < 5 bpm${depuis(dureeVariaLt5)}`);
  } else if (varia === "gt25") {
    if (dureeVariaLt5 > 30) pathologiques.push(`Variabilité > 25 bpm depuis ${dureeVariaLt5} min (> 30 min)`);
    else suspects.push(`Variabilité > 25 bpm${depuis(dureeVariaLt5)}`);
  }

  if (input.variaReduiteDecel && decel !== "aucune") pathologiques.push("Variabilité réduite plus de 3 min pendant les décélérations");

  if (decel === "repetees") suspects.push("Décélérations répétées (plus de 50 % des contractions), ni tardives ni prolongées");
  else if (decel === "tardives_prolongees") {
    const seuil = varia === "lt5" ? 20 : 30;
    if (dureeDecel > seuil) pathologiques.push(`Décélérations tardives ou prolongées répétées depuis ${dureeDecel} min (> ${seuil} min)`);
    else suspects.push(`Décélérations tardives ou prolongées répétées${depuis(dureeDecel)}`);
  } else if (decel === "prolongee_unique") {
    if (dureeDecel > 5) pathologiques.push(`Décélération prolongée de ${dureeDecel} min (> 5 min)`);
    else suspects.push(`Décélération prolongée${dureeDecel ? ` de ${dureeDecel} min` : " (durée à préciser)"}`);
  }

  let level: ScoreResult["level"];
  let label: string;
  let interpretation: string;

  if (pathologiques.length > 0) {
    level = "critical";
    label = "PATHOLOGIQUE";
    interpretation =
      "Action immédiate [FIGO 2015] : corriger les causes réversibles (arrêt de l'ocytocine et tocolyse d'urgence si hypercinésie, changement de position, correction d'une hypotension maternelle). Naissance rapide si le tracé ne se normalise pas ; naissance immédiate en cas d'événement aigu (procidence du cordon, rupture utérine, HRP). Un critère sans durée saisie est classé suspect : préciser la durée.";
  } else if (suspects.length > 0) {
    level = "medium";
    label = "SUSPECT";
    interpretation =
      "Rechercher et corriger une cause réversible (position maternelle, hypercinésie, hypotension, fièvre), surveillance rapprochée ou méthode de seconde ligne. [FIGO 2015]";
  } else {
    level = "low";
    label = "NORMAL";
    interpretation = "Pas d'hypoxie ni d'acidose fœtale suspectée. Poursuite de la surveillance. [FIGO 2015]";
  }

  const details = [...pathologiques, ...suspects].map((a, i) => ({ label: `Anomalie ${i + 1}`, value: a }));
  if (accel === "absentes") {
    details.push({
      label: "Accélérations",
      value: "Absentes — signification incertaine pendant le travail (non comptées)",
    });
  }

  return {
    value: label,
    raw: pathologiques.length + suspects.length,
    max: 5,
    level,
    label,
    interpretation,
    details: details.length > 0 ? details : undefined,
  };
}
