import type { ScoreResult } from "./types";

/**
 * Score de Manning — bien-être fœtal.
 * Port fidèle de v50 `calcManning` (lignes 13272–13287).
 */

/** -1 = critère non renseigné : aucun résultat tant qu'un critère manque (audit du 03/12/2026). */
export type ManningCote = -1 | 0 | 2;

export interface ManningInput {
  rcf: ManningCote;
  resp: ManningCote;
  mov: ManningCote;
  tonus: ManningCote;
  la: ManningCote;
}

export const MANNING_DEFAULT: ManningInput = {
  rcf: -1,
  resp: -1,
  mov: -1,
  tonus: -1,
  la: -1,
};

/** Rappel sourcé commun à toutes les interprétations : le CNGOF 2024 n'exige pas le score devant une diminution des MAF. */
const RAPPEL =
  "Le score décrit le bien-être fœtal ; il ne fixe pas à lui seul la conduite, qui dépend du terme, du liquide amniotique, du Doppler et du contexte. Devant une diminution des mouvements fœtaux, le CNGOF 2024 propose RCF et/ou échographie (mouvements, liquide) sans nécessité de score de Manning (P3.2.2).";

/**
 * Décision du médecin du 04/12/2026 : score sans conduite. Les conduites chiffrées (délai de contrôle, terme de
 * déclenchement) n'ont aucune source dans le RAG et sont retirées ; seule l'interprétation descriptive reste.
 */
export function calcManning(input: ManningInput): ScoreResult | null {
  if (Object.values(input).some((v) => v < 0)) return null;
  const score = input.rcf + input.resp + input.mov + input.tonus + input.la;
  const oligo = input.la === 0;
  let level: ScoreResult["level"];
  let label: string;
  if (score === 10) {
    level = "low";
    label = "Score normal (10/10)";
  } else if (score === 8 && !oligo) {
    level = "low";
    label = "Score normal (8/10, liquide normal)";
  } else if (score === 8) {
    level = "medium";
    label = "8/10 avec liquide amniotique diminué";
  } else if (score === 6) {
    level = "medium";
    label = `Score équivoque (6/10${oligo ? ", liquide diminué" : ""})`;
  } else {
    level = score === 4 ? "high" : "critical";
    label = `Score anormal (${score}/10)`;
  }
  const liquide = oligo
    ? " Liquide amniotique diminué : rechercher une rupture des membranes et une insuffisance placentaire."
    : "";
  return {
    value: `${score} / 10`,
    raw: score,
    max: 10,
    level,
    label,
    interpretation: `<strong>${label}</strong><br>${liquide ? liquide.trim() + "<br>" : ""}${RAPPEL}`,
  };
}
