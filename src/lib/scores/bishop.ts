import type { ScoreResult } from "./types";

/**
 * Score de Bishop — maturité cervicale.
 * Port fidèle de v50 `calcBishop` (lignes 13254–13269).
 */

export interface BishopInput {
  /** Dilatation : 0..3. */
  dil: 0 | 1 | 2 | 3;
  /** Effacement : 0..3. */
  eff: 0 | 1 | 2 | 3;
  /** Consistance : 0..2. */
  cons: 0 | 1 | 2;
  /** Position : 0..2. */
  pos: 0 | 1 | 2;
  /** Hauteur de la présentation : 0..3. */
  haut: 0 | 1 | 2 | 3;
}

export const BISHOP_DEFAULT: BishopInput = {
  dil: 0,
  eff: 0,
  cons: 0,
  pos: 0,
  haut: 0,
};

/** Seuil de NICE NG207 (configuration, vérifié contre le RAG par les tests). */
export const BISHOP_SEUIL_NICE = 6;

/**
 * Conduite selon NICE NG207 (2021), alignée le 30/11/2026 sur décision du médecin : un seul seuil (≤ 6 / > 6). La grille
 * de cotation (0 à 13) n'est pas dans le RAG.
 */
export function calcBishop(input: BishopInput): ScoreResult {
  const score = input.dil + input.eff + input.cons + input.pos + input.haut;
  const defavorable = score <= BISHOP_SEUIL_NICE;
  return {
    value: `${score} / 13`,
    raw: score,
    max: 13,
    level: defavorable ? "medium" : "low",
    label: defavorable ? `Score ≤ ${BISHOP_SEUIL_NICE}` : `Score > ${BISHOP_SEUIL_NICE}`,
    interpretation: defavorable
      ? `<strong>Score ≤ ${BISHOP_SEUIL_NICE} (${score}/13)</strong><br>Déclenchement par dinoprostone (comprimé vaginal, gel vaginal ou dispositif vaginal à libération contrôlée) ou misoprostol oral à faible dose (25 µg) (NICE NG207, 1.3.7, recommandation forte). Méthode mécanique (ballonnet, dilatateur osmotique) à envisager si les méthodes pharmacologiques ne conviennent pas (risque d'hypercinésie, césarienne antérieure) ou au choix de la patiente (1.3.8, conditionnelle).`
      : `<strong>Score > ${BISHOP_SEUIL_NICE} (${score}/13)</strong><br>Déclenchement par amniotomie et perfusion intraveineuse d'ocytocine (NICE NG207, 1.3.9, recommandation forte).`,
  };
}
