/**
 * Spermogramme (phase 3, incrément 3) : 5e centile de la distribution de référence OMS 2021 (table 8.3, hommes dont la
 * partenaire a conçu en 12 mois ou moins). Le 5e centile n'est pas une limite entre fertilité et infertilité (OMS 2021,
 * section 8.1) : une valeur inférieure est signalée « sous le 5e centile de référence », sans conclusion diagnostique.
 * Valeurs vérifiées contre le RAG par tests/pma-bilan-couple.test.mjs.
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";

export type ParametreSperme = { analyse: string; libelle: string; unite: string; p5: number; ic: string; ragId: string };

const r = (c: string) => `WHO-SEMEN-2021-T83-${c}`;

export const OMS_2021_P5: ParametreSperme[] = [
  { analyse: "sp_volume", libelle: "Volume", unite: "mL", p5: 1.4, ic: "1,3 à 1,5", ragId: r("VOLUME") },
  { analyse: "sp_concentration", libelle: "Concentration", unite: "M/mL", p5: 16, ic: "15 à 18", ragId: r("CONCENTRATION") },
  { analyse: "sp_total", libelle: "Nombre total", unite: "M/éjaculat", p5: 39, ic: "35 à 40", ragId: r("NOMBRE_TOTAL") },
  { analyse: "sp_mob_totale", libelle: "Mobilité totale (PR + NP)", unite: "%", p5: 42, ic: "40 à 43", ragId: r("MOBILITE_TOTALE") },
  { analyse: "sp_mob_prog", libelle: "Mobilité progressive (PR)", unite: "%", p5: 30, ic: "29 à 31", ragId: r("MOBILITE_PROGRESSIVE") },
  { analyse: "sp_vitalite", libelle: "Vitalité", unite: "%", p5: 54, ic: "50 à 56", ragId: r("VITALITE") },
  { analyse: "sp_formes", libelle: "Formes typiques", unite: "%", p5: 4, ic: "3,9 à 4,0", ragId: r("FORMES_TYPIQUES") },
];

export const MISES_EN_GARDE_SPERME = ["WHO-SEMEN-2021-INTERP", "WHO-SEMEN-2021-PRUDENCE", "WHO-SEMEN-2021-CHEVAUCHEMENT", "WHO-SEMEN-2021-PAS-UNE-RECO"];

const num = (v?: string) => {
  const n = Number(String(v ?? "").replace(",", "."));
  return v != null && String(v).trim() !== "" && Number.isFinite(n) ? n : null;
};

/** Dernier spermogramme daté du dossier. */
export function dernierSpermogramme(d: PatientSnapshot | undefined): ExamEntry | null {
  if (!d) return null;
  return [...(d.examens ?? [])].filter((e) => e.panel === "spermogramme").sort((a, b) => (a.date < b.date ? 1 : -1))[0] ?? null;
}

export type Comparaison = ParametreSperme & { valeur: number | null; sousP5: boolean | null };

/** Chaque paramètre saisi comparé au 5e centile OMS 2021 (null : non saisi). */
export function comparerOms2021(values: Record<string, string>): Comparaison[] {
  return OMS_2021_P5.map((p) => {
    const v = num(values[p.analyse]);
    return { ...p, valeur: v, sousP5: v == null ? null : v < p.p5 };
  });
}
