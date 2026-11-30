/**
 * Critères de Bologne (ESHRE 2011), cités par Younis et al., J Ovarian Res 2015;8:76 (RAG BOLOGNA-YOUNIS-2015-*), source
 * secondaire acceptée par le médecin le 30/11/2026 (le consensus original n'est pas disponible). Mauvaise réponse
 * ovarienne si au moins 2 des 3 critères. Décisions du médecin du 30/11/2026 :
 *  - âge ≥ 40 ans (la revue écrit « >40 » p. 1 et « ≥40 » p. 4) ;
 *  - test de réserve : bornes hautes des fourchettes de la source (CFA < 5 à 7, AMH < 0,5 à 1,1 ng/mL) ;
 *  - « autre facteur de risque » : coché par le médecin, jamais déduit ; la liste de la revue sert de rappel.
 */
export const BOLOGNE = {
  ageMin: 40,
  ovocytesMax: 3,
  cfaSeuil: 7,
  amhSeuil: 1.1,
  fourchetteCfa: [5, 7] as const,
  fourchetteAmh: [0.5, 1.1] as const,
  ragIds: {
    criteres: "BOLOGNA-YOUNIS-2015-CRITERES",
    age: "BOLOGNA-YOUNIS-2015-AGE",
    seuils: "BOLOGNA-YOUNIS-2015-SEUILS",
    facteurs: "BOLOGNA-YOUNIS-2015-FACTEURS",
  },
} as const;

/** Liste des auteurs de la revue (avant 40 ans, hors consensus de 2011) : rappel pour le médecin, sans calcul. */
export const FACTEURS_RISQUE_POR_REVUE = [
  "cycles menstruels courts",
  "ovaire unique",
  "kystectomie ovarienne",
  "tabagisme chronique",
  "infertilité inexpliquée",
  "chimiothérapie et/ou radiothérapie",
  "antécédent familial de ménopause précoce",
  "anomalies du chromosome X",
  "prémutation FMR1",
] as const;

export type BologneEntree = {
  age: number | null;
  /** Facteur de risque de mauvaise réponse coché par le médecin. */
  facteurRisque?: boolean | null;
  /** Ovocytes du cycle conventionnel antérieur (null si aucun cycle). */
  ovocytesAnterieurs: number | null;
  amhNgml: number | null;
  cfa: number | null;
};

export function bologneClassification(e: BologneEntree) {
  const details: string[] = [];
  const ageOk = e.age != null && e.age >= BOLOGNE.ageMin;
  if (ageOk) details.push(`Âge ≥ ${BOLOGNE.ageMin} ans`);
  if (e.facteurRisque) details.push("Facteur de risque de mauvaise réponse (médecin)");
  const c1 = ageOk || !!e.facteurRisque;
  const c2 = e.ovocytesAnterieurs != null && e.ovocytesAnterieurs <= BOLOGNE.ovocytesMax;
  if (c2) details.push(`Mauvaise réponse antérieure (≤ ${BOLOGNE.ovocytesMax} ovocytes)`);
  const amhBas = e.amhNgml != null && e.amhNgml < BOLOGNE.amhSeuil;
  const cfaBas = e.cfa != null && e.cfa < BOLOGNE.cfaSeuil;
  if (amhBas) details.push(`AMH < ${String(BOLOGNE.amhSeuil).replace(".", ",")} ng/mL`);
  if (cfaBas) details.push(`CFA < ${BOLOGNE.cfaSeuil}`);
  const c3 = amhBas || cfaBas;
  const criteria = [c1, c2, c3].filter(Boolean).length;
  return { positive: criteria >= 2, criteria, details };
}
