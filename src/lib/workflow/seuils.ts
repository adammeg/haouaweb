/**
 * Registre des seuils cliniques : versionnés, sourcés, lus par le moteur de scores (plus de valeurs en dur dans les
 * scores ni dans l'interface). Chaque seuil est confronté au RAG au début de la phase qui l'utilise ; un écart est
 * signalé dans le rapport de phase, jamais tranché seul.
 */
import { OMS_DG_2013_R2, OMS_DG_2013_R3, type SourceRef } from "./sources";

export type Seuil = {
  id: string;
  libelle: string;
  valeur: number;
  unite: string;
  comparaison: ">=" | ">" | "<=" | "<";
  source: SourceRef;
  /** Date de la dernière confrontation au RAG. */
  verifieLe: string;
};

export const VERSION_SEUILS = "seuils-2026-11-29";

export const SEUILS = {
  /** Diabète gestationnel, HGPO 75 g (0,92 / 1,80 / 1,53 g/L) : OMS 2013, critères IADPSG. */
  dg_glycemie_jeun: {
    id: "dg_glycemie_jeun",
    libelle: "Glycémie à jeun (diabète gestationnel)",
    valeur: 5.1,
    unite: "mmol/L",
    comparaison: ">=",
    source: OMS_DG_2013_R3,
    verifieLe: "2026-11-29",
  },
  dg_hgpo_1h: {
    id: "dg_hgpo_1h",
    libelle: "HGPO 75 g à 1 h (diabète gestationnel)",
    valeur: 10.0,
    unite: "mmol/L",
    comparaison: ">=",
    source: OMS_DG_2013_R3,
    verifieLe: "2026-11-29",
  },
  dg_hgpo_2h: {
    id: "dg_hgpo_2h",
    libelle: "HGPO 75 g à 2 h (diabète gestationnel)",
    valeur: 8.5,
    unite: "mmol/L",
    comparaison: ">=",
    source: OMS_DG_2013_R3,
    verifieLe: "2026-11-29",
  },
  /** Diabète avéré pendant la grossesse : OMS 2013 (critères OMS 2006). */
  diabete_glycemie_jeun: {
    id: "diabete_glycemie_jeun",
    libelle: "Glycémie à jeun (diabète avéré)",
    valeur: 7.0,
    unite: "mmol/L",
    comparaison: ">=",
    source: OMS_DG_2013_R2,
    verifieLe: "2026-11-29",
  },
} satisfies Record<string, Seuil>;

export type IdSeuil = keyof typeof SEUILS;

export function atteint(id: IdSeuil, valeur: number | null | undefined): boolean {
  if (valeur == null || !Number.isFinite(valeur)) return false;
  const s: Seuil = SEUILS[id];
  switch (s.comparaison) {
    case ">=":
      return valeur >= s.valeur;
    case ">":
      return valeur > s.valeur;
    case "<=":
      return valeur <= s.valeur;
    default:
      return valeur < s.valeur;
  }
}
