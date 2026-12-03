import type { ScoreResult } from "./types";

/**
 * Score d'Apgar, enregistré à 1 et 5 minutes pour toutes les naissances (NICE NG235, 1.11.1). Corrigé le 03/12/2026 :
 * aucune conduite de réanimation n'est déduite du score, la réanimation se décidant sur la respiration, la fréquence
 * cardiaque et le tonus (fiche « Réanimation du nouveau-né » de la base de connaissances) ; paliers 7, 4 et 0 descriptifs,
 * absents du RAG ; aucun résultat tant qu'un critère manque.
 */

export const APGAR_PARAMS = [
  {
    key: "rcf",
    label: "Fréquence cardiaque",
    opts: [
      "Absente (0)",
      "<100 bpm (1)",
      "≥100 bpm (2)",
    ],
  },
  {
    key: "resp",
    label: "Respiration",
    opts: [
      "Absente (0)",
      "Lente/irrégulière (1)",
      "Bonne / pleurs (2)",
    ],
  },
  {
    key: "tonus",
    label: "Tonus musculaire",
    opts: ["Nul (0)", "Léger (1)", "Actif (2)"],
  },
  {
    key: "react",
    label: "Réactivité (stimulus)",
    opts: ["Aucune (0)", "Grimace (1)", "Pleurs/retrait (2)"],
  },
  {
    key: "color",
    label: "Coloration cutanée",
    opts: ["Bleu/pâle (0)", "Acrocyanose (1)", "Rose (2)"],
  },
] as const;

export type ApgarParamKey = (typeof APGAR_PARAMS)[number]["key"];

/** -1 = critère non renseigné. */
export type ApgarCote = -1 | 0 | 1 | 2;

export interface ApgarInput {
  /** Valeurs 0..2 par paramètre (-1 = non renseigné), à 1 et 5 minutes. */
  one: Record<ApgarParamKey, ApgarCote>;
  five: Record<ApgarParamKey, ApgarCote>;
}

const VIDE: Record<ApgarParamKey, ApgarCote> = { rcf: -1, resp: -1, tonus: -1, react: -1, color: -1 };

export const APGAR_DEFAULT: ApgarInput = { one: { ...VIDE }, five: { ...VIDE } };

/** Somme des cinq critères, ou null si l'un manque. */
function sumApgar(map: Record<ApgarParamKey, ApgarCote>): number | null {
  const v = APGAR_PARAMS.map((p) => map[p.key] ?? -1);
  return v.some((x) => x < 0) ? null : v.reduce<number>((s, x) => s + x, 0);
}

function palier(score: number): string {
  return score >= 7 ? "7 à 10" : score >= 4 ? "4 à 6" : "0 à 3";
}

const RAPPEL =
  "Enregistrer le score à 1 et à 5 minutes (NICE NG235, 1.11.1). Le score ne décide pas de la réanimation : elle se fonde sur la respiration, la fréquence cardiaque et le tonus, et commence sans attendre la cotation.";

export function calcApgar(input: ApgarInput): ScoreResult | null {
  const s1 = sumApgar(input.one);
  if (s1 == null) return null;
  const s5 = sumApgar(input.five);
  const retenu = s5 ?? s1;

  const level: ScoreResult["level"] = retenu >= 7 ? "low" : retenu >= 4 ? "medium" : "high";
  const label = s5 == null ? `Apgar ${s1} à 1 min` : `Apgar ${s1} puis ${s5}`;
  const details = [{ label: `1 min — palier ${palier(s1)}`, value: `${s1}/10` }];
  if (s5 != null) details.push({ label: `5 min — palier ${palier(s5)}`, value: `${s5}/10` });

  return {
    value: s5 == null ? `${s1}/10 (1 min) — 5 min à coter` : `${s1}/10 (1 min) — ${s5}/10 (5 min)`,
    raw: retenu,
    max: 10,
    level,
    label,
    interpretation: `<strong>${label}</strong><br>${s5 == null ? "Coter aussi à 5 minutes. " : ""}${RAPPEL}`,
    details,
  };
}
