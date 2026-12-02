/**
 * Recevabilité contraceptive (phase 2, incrément 5) : OMS MEC 2025, tableau récapitulatif généré depuis le RAG
 * (mec-tableau.ts). Le médecin coche les situations ; chaque méthode reçoit la catégorie la plus restrictive, avec la ou
 * les situations qui l'imposent. Les cellules sont affichées telles que publiées (« a » : précision dans la table de la
 * méthode ; « 3/4 » : selon la situation, voir la table de la méthode). Aucune catégorie n'est déduite hors du tableau.
 */
import type { PatientSnapshot } from "@/types/domain";
import type { SourceRef } from "./sources";
import { MEC_LIGNES, type CelluleMec, type LigneMec, type MethodeMec } from "./mec-tableau";

export const MEC_SOURCE: SourceRef = {
  societe: "OMS",
  document: "Medical eligibility criteria for contraceptive use, 6e édition",
  annee: 2025,
  section: "5.12 Summary table",
  ragId: "WHO-MEC-2025-CAT1",
  force: "catégories de recevabilité 1 à 4",
};

export const METHODES: { id: MethodeMec; libelle: string; source: string }[] = [
  { id: "COC", libelle: "Œstroprogestatif (pilule, patch, anneau)", source: "COC/P/CVR" },
  { id: "CIC", libelle: "Injectable combiné", source: "CIC" },
  { id: "POP", libelle: "Pilule progestative", source: "POP" },
  { id: "DMPA", libelle: "Progestatif injectable (DMPA, NET-EN)", source: "DMPA/NET-EN" },
  { id: "IMP", libelle: "Implant (LNG, étonogestrel)", source: "LNG/ETG implant" },
  { id: "CU", libelle: "DIU au cuivre", source: "Cu-IUD" },
  { id: "LNG", libelle: "DIU au lévonorgestrel", source: "LNG-IUD" },
];

/** Définitions OMS (Box 3.1) et lecture pratique (section 3.2), résumées ; textes d'origine dans le RAG. */
export const CATEGORIES_MEC: { cat: string; libelle: string; ragId: string }[] = [
  { cat: "1", libelle: "Aucune restriction d'utilisation", ragId: "WHO-MEC-2025-CAT1" },
  { cat: "2", libelle: "Avantages généralement supérieurs aux risques théoriques ou avérés", ragId: "WHO-MEC-2025-CAT2" },
  { cat: "3", libelle: "Risques généralement supérieurs aux avantages : méthode habituellement non recommandée, sauf si aucune autre méthode plus appropriée n'est disponible ou acceptable", ragId: "WHO-MEC-2025-CAT3" },
  { cat: "4", libelle: "Risque inacceptable pour la santé", ragId: "WHO-MEC-2025-CAT4" },
];

export const ligneMec = (code: string) => MEC_LIGNES.find((l) => l.code === code);

/** Valeur d'une cellule pour l'initiation (I) ou la poursuite (C). */
export function valeurCellule(c: CelluleMec | undefined, mode: "I" | "C"): string {
  if (!c) return "";
  return typeof c === "string" ? c : c[mode];
}

/**
 * Catégorie de la ligne « Âge » pour un âge donné : la cellule publiée (« Menarche to < 40 = 1 ≥ 40 = 2 ») est découpée
 * en tranches. `null` si l'âge n'est pas connu.
 */
export function categorieAge(cellule: string, age: number | null): string | null {
  if (age == null) return null;
  for (const m of cellule.replace(/^Menarcheto/, "").matchAll(/(<\d+|≥\d+|>\d+|\d+–\d+)=(\d)/g)) {
    const [borne, cat] = [m[1], m[2]];
    const n = (s: string) => Number(s);
    if (borne.startsWith("<") && age < n(borne.slice(1))) return cat;
    if (borne.startsWith("≥") && age >= n(borne.slice(1))) return cat;
    if (borne.startsWith(">") && age > n(borne.slice(1))) return cat;
    const r = borne.match(/^(\d+)–(\d+)$/);
    if (r && age >= n(r[1]) && age <= n(r[2])) return cat;
  }
  return null;
}

/** Rang de restriction d'une valeur publiée : « NA » au-dessus de tout, « 3/4 » entre 3 et 4, sinon le chiffre le plus élevé. */
export function rang(v: string): number {
  if (!v) return 0;
  if (v === "NA") return 9;
  const plage = v.match(/^(\d)\/(\d)/);
  if (plage) return (Number(plage[1]) + Number(plage[2])) / 2;
  const chiffres = [...v.matchAll(/=?(\d)(?![\d–])/g)].map((m) => Number(m[1]));
  return chiffres.length ? Math.max(...chiffres) : 0;
}

export type Raison = { code: string; libelle: string; valeur: string; ragId: string };
export type SyntheseMethode = { methode: MethodeMec; valeur: string; rang: number; raisons: Raison[] };

/** Cellules effectives d'une ligne : une sous-ligne reprend les colonnes de sa ligne parente. */
function cellulesEffectives(l: LigneMec): LigneMec["cellules"] {
  const parent = l.parent ? ligneMec(l.parent) : undefined;
  return { ...(parent?.cellules ?? {}), ...l.cellules };
}

/** Catégorie la plus restrictive par méthode pour les situations cochées (et l'âge, quand il est connu). */
export function syntheseMec(codes: string[], age: number | null, mode: "I" | "C"): SyntheseMethode[] {
  const lignes = codes.map(ligneMec).filter((l): l is LigneMec => !!l && l.code !== "age");
  const lAge = ligneMec("age");
  return METHODES.map(({ id }) => {
    const raisons: Raison[] = [];
    if (lAge && age != null) {
      const v = categorieAge(valeurCellule(lAge.cellules[id], mode), age);
      if (v) raisons.push({ code: "age", libelle: `Âge (${age} ans)`, valeur: v, ragId: lAge.ragId });
    }
    for (const l of lignes) {
      const v = valeurCellule(cellulesEffectives(l)[id], mode);
      if (v) raisons.push({ code: l.code, libelle: `${l.groupe} : ${l.libelle}`, valeur: v, ragId: l.ragId });
    }
    const max = raisons.reduce((m, r) => Math.max(m, rang(r.valeur)), 0);
    const pires = raisons.filter((r) => rang(r.valeur) === max);
    return { methode: id, valeur: pires.map((r) => r.valeur).filter((v, i, a) => a.indexOf(v) === i).join(" / "), rang: max, raisons: pires };
  });
}

/** Situations suggérées d'après le dossier (le médecin confirme) : IMC, tabac selon l'âge, pression artérielle mesurée. */
export function suggestionsMec(d: PatientSnapshot, age: number | null): { code: string; motif: string }[] {
  const out: { code: string; motif: string }[] = [];
  const imc = Number(String(d.imc ?? "").replace(",", "."));
  if (Number.isFinite(imc) && imc >= 30) {
    out.push({ code: age != null && age < 18 ? "obesite_ado" : "obesite", motif: `IMC ${imc}` });
  }
  if (d.tabac === "oui" && age != null) {
    out.push({ code: age < 35 ? "tabac_35" : "tabac_35p_15", motif: age < 35 ? "Tabac, âge < 35 ans" : "Tabac, âge ≥ 35 ans : préciser ≥ 15 cigarettes par jour le cas échéant" });
  }
  const ta = String(d.ec_ta ?? d.o_ta ?? "").match(/^\s*(\d{2,3})\s*\/\s*(\d{2,3})/);
  if (ta) {
    const [s, di] = [Number(ta[1]), Number(ta[2])];
    if (s >= 160 || di >= 100) out.push({ code: "hta_160", motif: `PA ${s}/${di}` });
    else if ((s >= 140 && s <= 159) || (di >= 90 && di <= 99)) out.push({ code: "hta_140", motif: `PA ${s}/${di}` });
  }
  return out;
}

/** Groupes du tableau, dans l'ordre de la source, sans la ligne « Âge » (calculée). */
export function groupesMec(): { groupe: string; lignes: LigneMec[] }[] {
  const out: { groupe: string; lignes: LigneMec[] }[] = [];
  for (const l of MEC_LIGNES) {
    if (l.code === "age") continue;
    const g = out.find((x) => x.groupe === l.groupe);
    if (g) g.lignes.push(l);
    else out.push({ groupe: l.groupe, lignes: [l] });
  }
  return out;
}

/** Situations actives : suggestions du dossier non écartées + situations retenues (g_mec). */
export function situationsActives(d: PatientSnapshot, age: number | null): string[] {
  const g = d.g_mec;
  const sugg = suggestionsMec(d, age).map((s) => s.code).filter((c) => !(g?.ecartees ?? []).includes(c));
  return [...new Set([...sugg, ...(g?.situations ?? [])])].filter((c) => !!ligneMec(c));
}

/** Coche ou décoche une situation ; une suggestion décochée est mémorisée comme écartée. */
export function basculerSituationMec(d: PatientSnapshot, code: string, age: number | null, at = new Date()): Partial<PatientSnapshot> {
  if (!ligneMec(code)) return {};
  const g = d.g_mec ?? { situations: [], ecartees: [], le: "" };
  const suggeree = suggestionsMec(d, age).some((s) => s.code === code);
  const actif = situationsActives(d, age).includes(code);
  let situations = g.situations.filter((c) => c !== code);
  let ecartees = g.ecartees.filter((c) => c !== code);
  if (!actif) {
    if (!suggeree) situations = [...situations, code];
  } else if (suggeree) ecartees = [...ecartees, code];
  return { g_mec: { situations, ecartees, le: at.toISOString().slice(0, 10) } };
}
