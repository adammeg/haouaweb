/**
 * POSEIDON 2016 (Humaidan et al., F1000Research 2016;5:2911, figure 1 ; RAG POSEIDON-2016-G1 à G4) : réserve basse si
 * CFA < 5 et AMH < 1,2 ng/mL (la figure ne dit pas comment classer des marqueurs discordants : l'un des deux suffit,
 * décision du médecin du 30/11/2026) ; âge < 35 ou ≥ 35 ans ; sous-groupe a < 4 ovocytes, b 4 à 9 ovocytes après stimulation standard.
 */
export function poseidonClassification(input: {
  age: number | null;
  amhNgml: number | null;
  afc: number | null;
  previousOocytes?: number | null;
  previousPoorResponse?: boolean | null;
}) {
  const { age, amhNgml, afc, previousOocytes } = input;
  const lowReserve = (amhNgml != null && amhNgml < 1.2) || (afc != null && afc < 5);
  const reserveKnown = lowReserve || (amhNgml != null && afc != null);
  const poor = input.previousPoorResponse === true || (previousOocytes != null && previousOocytes < 4);
  if (age == null || !reserveKnown) return { group: null, subgroup: null, lowReserve, adequateReserve: false, poorPrevResponse: poor };
  const group = lowReserve ? (age < 35 ? 3 : 4) : (poor || (previousOocytes != null && previousOocytes < 10)) ? (age < 35 ? 1 : 2) : null;
  const subgroup = group != null && group <= 2 && previousOocytes != null ? `${group}${previousOocytes < 4 ? "a" : "b"}` : null;
  return { group, subgroup, lowReserve, adequateReserve: !lowReserve, poorPrevResponse: poor };
}
