import type { ScoreResult } from "./types";

/**
 * ADNEX : aucun calcul local (décision du médecin du 29/11/2026). L'ancienne équation binaire, héritée du prototype, n'était
 * pas le modèle IOTA ADNEX (multinomial, 9 variables, 5 catégories ; Van Calster, BMJ 2014) et n'avait pas de source :
 * elle est retirée. Les données saisies sont rappelées et le médecin est renvoyé au calculateur officiel IOTA.
 */

export interface ADNEXInput {
  age: number;
  ca125: number;
  cystMaxMm: number;
  solidPct: number;
  papillaryProjections: number;
  acousticShadows: boolean;
  ascites: boolean;
  oncologyCenter: boolean;
}

export const ADNEX_DEFAULT: ADNEXInput = {
  age: 0,
  ca125: 0,
  cystMaxMm: 0,
  solidPct: 0,
  papillaryProjections: 0,
  acousticShadows: false,
  ascites: false,
  oncologyCenter: false,
};

export const IOTA_ADNEX_URL = "https://www.iotagroup.org/adnexmodel/";

export function calcADNEX(input: ADNEXInput): ScoreResult | null {
  const { age, ca125, cystMaxMm } = input;
  if (!age || age <= 0 || !cystMaxMm || cystMaxMm <= 0) return null;
  const details = [
    { label: "Âge", value: `${age} ans` },
    { label: "CA-125", value: ca125 ? `${ca125} U/mL` : "non saisi (le modèle existe aussi sans CA-125)" },
    { label: "Plus grand diamètre", value: `${cystMaxMm} mm` },
    { label: "Composante solide", value: `${input.solidPct || 0} %` },
    { label: "Projections papillaires", value: String(input.papillaryProjections || 0) },
    { label: "Cônes d'ombre", value: input.acousticShadows ? "oui" : "non" },
    { label: "Ascite", value: input.ascites ? "oui" : "non" },
    { label: "Centre d'oncologie", value: input.oncologyCenter ? "oui" : "non" },
  ];
  return {
    value: "IOTA",
    raw: 0,
    max: 0,
    level: "low",
    label: "Calculer avec le modèle IOTA officiel",
    interpretation: `Aucun calcul local : le modèle ADNEX (IOTA, Van Calster, BMJ 2014) estime 5 catégories de risque à partir de 9 variables. Reportez les données ci-dessous dans le <a href="${IOTA_ADNEX_URL}" target="_blank" rel="noopener noreferrer">calculateur officiel IOTA ADNEX</a>.`,
    details,
  };
}
