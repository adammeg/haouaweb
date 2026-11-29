/**
 * Dépistage du col (phase 2, incrément 3) : examen daté, arbre CNGOF 2025 correspondant, prochaine échéance.
 * L'arbre est choisi d'après le résultat ; le médecin choisit l'étape à programmer ; l'échéance = date de l'examen initial
 * + le repère [Mxx] de l'étape (repère temporel imprimé en marge des figures, compté depuis le début de l'arbre).
 * Le dépistage de routine (résultat normal) n'est pas dans le RAG (HAS 2019 absente) : aucune échéance n'est inventée.
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";
import { ARBRES_COL, type ArbreCol } from "./col-arbres";

export const CYTOLOGIES = ["negative", "ascus", "lsil", "asch", "agc", "hsil", "inadequate"] as const;

/** Arbre CNGOF 2025 selon le résultat (null : pas d'arbre, par exemple cytologie négative ou non précisée). */
export function arbrePour(v: Record<string, string>, age: number | null): ArbreCol | null {
  const histo = v.col_histo;
  const cyto = v.col_cyto;
  const reflexe = v.col_contexte === "reflexe";
  const moins30 = age != null ? age < 30 : !reflexe;
  const n = (() => {
    if (histo === "ais") return 17;
    if (histo === "hsil") return 16;
    if (histo === "lsil_ou_normal") return cyto === "ascus" || cyto === "lsil" ? 14 : cyto === "asch" || cyto === "agc" || cyto === "hsil" ? 15 : null;
    if (v.col_grossesse === "oui") {
      if (cyto === "ascus" || cyto === "lsil") return moins30 && !reflexe ? 11 : 12;
      if (cyto === "asch" || cyto === "agc" || cyto === "hsil") return 13;
      return null;
    }
    switch (cyto) {
      case "ascus": return moins30 && !reflexe ? 1 : 2;
      case "lsil": return moins30 && !reflexe ? 3 : 4;
      case "asch": return v.col_colpo === "jonction_non_vue" ? 7 : moins30 && !reflexe ? 5 : 6;
      case "agc": return moins30 && !reflexe ? 8 : 9;
      case "hsil": return 10;
      default: return null;
    }
  })();
  return n ? ARBRES_COL[n] ?? null : null;
}

export function ajouterMois(dateIso: string, mois: number): string {
  const d = new Date(`${dateIso}T00:00:00Z`);
  const j = d.getUTCDate();
  d.setUTCDate(1);
  d.setUTCMonth(d.getUTCMonth() + mois);
  const fin = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0)).getUTCDate();
  d.setUTCDate(Math.min(j, fin));
  return d.toISOString().slice(0, 10);
}

/** Étape programmée : « <ragId de la branche>|<mois> » dans l'examen daté (`col_suivi`). */
export function lireSuivi(v: Record<string, string>): { ragId: string; mois: number } | null {
  const m = (v.col_suivi ?? "").match(/^(CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A\d\d-\d\d)\|(\d+)$/);
  return m ? { ragId: m[1], mois: Number(m[2]) } : null;
}

export type EcheanceCol = { date: string; etape: string; ragId: string; examen: string; enRetard: boolean };

/** Prochaine échéance du col : la plus récente programmée dans un examen « Dépistage du col ». */
export function prochaineEcheanceCol(d: PatientSnapshot, aujourdhui = new Date().toISOString().slice(0, 10)): EcheanceCol | null {
  const ex = [...(d.examens ?? [])].filter((e: ExamEntry) => e.panel === "depistage_col" && lireSuivi(e.values)).sort((a, b) => (a.date < b.date ? 1 : -1))[0];
  if (!ex) return null;
  const s = lireSuivi(ex.values)!;
  const branche = Object.values(ARBRES_COL).flatMap((a) => a.branches).find((b) => b.ragId === s.ragId);
  const etape = branche?.etapes.find((e) => e.mois === s.mois);
  if (!branche || !etape) return null;
  const date = ajouterMois(ex.date, s.mois);
  return { date, etape: etape.texte, ragId: s.ragId, examen: ex.date, enRetard: date < aujourdhui };
}
