/** Constantes grille OMS — parité HawaeMD v51 / spec clinique */
export const PARTO_MAX_HOURS = 24;
/** Partogramme OMS modifié : la ligne d'alerte part de l'entrée en phase active (4 cm), sans décalage ; la ligne d'action est 4 h à droite. */
export const PARTO_ACTIVE_PHASE_CM = 4;
export const PARTO_ALERT_OFFSET_H = 0;
export const PARTO_ACTION_OFFSET_H = 4;

/**
 * Référentiel du partogramme, choisi par le médecin (décision du 29/11/2026).
 * - « classique » : partogramme OMS modifié tel qu'il existait (phase active à 4 cm, alerte à 1 cm/h, action 4 h après) ;
 *   non conforme à l'OMS 2018, qui juge le seuil de 1 cm/h inexact (WHO-INTRAPARTUM-2018-7, -8).
 * - « oms2018 » : phase active à partir de 5 cm (WHO-INTRAPARTUM-2018-5), pas de ligne d'alerte ni d'action, durée habituelle
 *   de la phase active ≤ 12 h pour une première naissance et ≤ 10 h ensuite (WHO-INTRAPARTUM-2018-6).
 */
export type ReferentielPartogramme = "classique" | "oms2018";

export const REFERENTIELS_PARTOGRAMME: Record<ReferentielPartogramme, {
  libelle: string; phaseActiveCm: number; lignes: boolean; dureeMaxH?: { premiere: number; suivantes: number }; source: string; ragIds: string[];
}> = {
  classique: { libelle: "Partogramme classique (OMS modifié, lignes d'alerte et d'action)", phaseActiveCm: PARTO_ACTIVE_PHASE_CM, lignes: true,
    source: "Ancien partogramme HawaeMD ; non conforme à l'OMS 2018 (seuil de 1 cm/h non recommandé)", ragIds: ["WHO-INTRAPARTUM-2018-7"] },
  oms2018: { libelle: "OMS 2018 (phase active à 5 cm, sans ligne d'alerte)", phaseActiveCm: 5, lignes: false, dureeMaxH: { premiere: 12, suivantes: 10 },
    source: "OMS 2018, soins intrapartum, recommandations 5 à 8", ragIds: ["WHO-INTRAPARTUM-2018-5", "WHO-INTRAPARTUM-2018-6", "WHO-INTRAPARTUM-2018-7", "WHO-INTRAPARTUM-2018-8"] },
};

export type SimScenario = "normal" | "dystocie" | "precipite";

export type SimPoint = {
  h: number;
  dil: number;
  desc: number;
  bcf: number;
  cxNb: number;
  cxDur: number;
  cxInt: number;
  la: string;
};

export const PARTO_SCENARIOS: Record<SimScenario, SimPoint[]> = {
  normal: [
    { h: 0, dil: 4, desc: 5, bcf: 145, cxNb: 2, cxDur: 40, cxInt: 2, la: "C" },
    { h: 1, dil: 5, desc: 4, bcf: 142, cxNb: 3, cxDur: 45, cxInt: 2, la: "C" },
    { h: 2.5, dil: 6, desc: 3, bcf: 138, cxNb: 3, cxDur: 50, cxInt: 3, la: "C" },
    { h: 4, dil: 7, desc: 3, bcf: 140, cxNb: 4, cxDur: 55, cxInt: 3, la: "C" },
    { h: 5.5, dil: 8, desc: 2, bcf: 136, cxNb: 4, cxDur: 50, cxInt: 3, la: "C" },
    { h: 7, dil: 9, desc: 1, bcf: 148, cxNb: 5, cxDur: 55, cxInt: 3, la: "C" },
    { h: 8.5, dil: 10, desc: 0, bcf: 152, cxNb: 5, cxDur: 60, cxInt: 3, la: "C" },
    { h: 10, dil: 10, desc: 0, bcf: 145, cxNb: 4, cxDur: 50, cxInt: 2, la: "C" },
  ],
  dystocie: [
    { h: 0, dil: 4, desc: 5, bcf: 140, cxNb: 2, cxDur: 40, cxInt: 2, la: "C" },
    { h: 1, dil: 5, desc: 4, bcf: 138, cxNb: 3, cxDur: 45, cxInt: 2, la: "C" },
    { h: 2.5, dil: 6, desc: 3, bcf: 135, cxNb: 3, cxDur: 50, cxInt: 2, la: "C" },
    { h: 4, dil: 6, desc: 3, bcf: 132, cxNb: 3, cxDur: 45, cxInt: 2, la: "C" },
    { h: 6, dil: 6, desc: 3, bcf: 128, cxNb: 3, cxDur: 50, cxInt: 2, la: "C" },
    { h: 8, dil: 6, desc: 2, bcf: 125, cxNb: 4, cxDur: 55, cxInt: 3, la: "C" },
    { h: 10, dil: 7, desc: 2, bcf: 118, cxNb: 4, cxDur: 50, cxInt: 3, la: "M" },
  ],
  precipite: [
    { h: 0, dil: 5, desc: 4, bcf: 150, cxNb: 4, cxDur: 55, cxInt: 3, la: "C" },
    { h: 0.5, dil: 7, desc: 2, bcf: 155, cxNb: 5, cxDur: 60, cxInt: 3, la: "C" },
    { h: 1, dil: 9, desc: 1, bcf: 158, cxNb: 5, cxDur: 55, cxInt: 3, la: "C" },
    { h: 1.5, dil: 10, desc: 0, bcf: 162, cxNb: 5, cxDur: 50, cxInt: 3, la: "C" },
  ],
};

export function genDossierId(): string {
  const y = new Date().getFullYear();
  const n = String(Math.floor(Math.random() * 9000) + 1000);
  return `OBS-${y}-${n}`;
}
