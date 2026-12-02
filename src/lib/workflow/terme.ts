/**
 * Terme obstétrical : source de vérité unique de l'épisode de grossesse.
 *
 * Conventions (décision du 29/11/2026, docs/refonte-workflow/01-phase1a-fondations.md) :
 * - SA comptées depuis la date d'origine retenue ; DPA = origine + 280 jours (40 SA), convention actuelle de l'application ;
 * - le terme échographique est SAISI tel que donné par l'échographie (aucune formule de datation par la LCC n'est
 *   présente dans le RAG ; on n'en code pas) ;
 * - grossesse PMA : origine = transfert − (âge de l'embryon + 14) jours, ou ponction − 14 jours (calcul de dates,
 *   à confirmer en revue clinique de fin de phase) ;
 * - la base retenue (DDR, LCC ou PMA) est TOUJOURS choisie par le médecin : l'écart DDR / LCC est calculé et affiché,
 *   jamais appliqué automatiquement (règle de redatation en attente de validation, § 6 du document).
 * Toute modification est historisée.
 */
import type { ModificationTerme, TermeObstetrical } from "./types";

const DAY = 86400000;
export const JOURS_DPA = 280;

const toDate = (iso: string) => new Date(`${iso.slice(0, 10)}T00:00:00Z`);
const toIso = (d: Date) => d.toISOString().slice(0, 10);
export const ajouterJours = (iso: string, n: number) => toIso(new Date(toDate(iso).getTime() + n * DAY));
export const joursEntre = (a: string, b: string) => Math.round((toDate(b).getTime() - toDate(a).getTime()) / DAY);

export type Terme = { jours: number; sa: number; j: number; libelle: string };

export function termeA(origineSA: string, date: string): Terme | null {
  const jours = joursEntre(origineSA, date);
  if (!Number.isFinite(jours) || jours < 0 || jours > 45 * 7) return null;
  const sa = Math.floor(jours / 7);
  const j = jours % 7;
  return { jours, sa, j, libelle: `${sa} SA + ${j} j` };
}

export type BaseTerme = TermeObstetrical["retenu"];

/** Date d'origine des SA selon chaque base disponible (null si la base n'est pas renseignée). */
export function originesPossibles(t: Omit<TermeObstetrical, "dateOrigineSA" | "dpa" | "historique">): Record<BaseTerme, string | null> {
  const pma = t.dateTransfert && t.stadeEmbryonJours != null
    ? ajouterJours(t.dateTransfert, -(t.stadeEmbryonJours + 14))
    : t.datePonction
      ? ajouterJours(t.datePonction, -14)
      : null;
  return {
    ddr: t.ddr ? t.ddr.slice(0, 10) : null,
    lcc: t.datation ? ajouterJours(t.datation.date, -t.datation.termeEchoJours) : null,
    pma: t.conception === "pma" ? pma : null,
  };
}

/** Écart en jours entre la datation par la LCC et la DDR (positif : l'échographie donne un terme plus avancé). */
export function ecartDdrLcc(t: Omit<TermeObstetrical, "dateOrigineSA" | "dpa" | "historique">): number | null {
  const o = originesPossibles(t);
  return o.ddr && o.lcc ? joursEntre(o.lcc, o.ddr) : null;
}

export type SaisieTerme = Omit<TermeObstetrical, "dateOrigineSA" | "dpa" | "historique" | "convention">;

function calculer(s: SaisieTerme): { dateOrigineSA: string; dpa: string } {
  const origine = originesPossibles({ ...s, convention: "40SA" })[s.retenu];
  if (!origine) throw new Error(`Terme : la base retenue « ${s.retenu} » n'est pas renseignée.`);
  return { dateOrigineSA: origine, dpa: ajouterJours(origine, JOURS_DPA) };
}

export function creerTerme(s: SaisieTerme, par: string, le = new Date().toISOString()): TermeObstetrical {
  const t: TermeObstetrical = { ...s, convention: "40SA", ...calculer(s), historique: [] };
  t.historique.push({ le, par, avant: null, apres: { retenu: t.retenu, dateOrigineSA: t.dateOrigineSA, dpa: t.dpa } });
  return t;
}

/** Modifie le terme ; chaque changement de saisie ou de résultat est historisé avec son auteur et son motif. */
export function modifierTerme(
  t: TermeObstetrical,
  patch: Partial<SaisieTerme>,
  par: string,
  motif?: string,
  le = new Date().toISOString(),
): TermeObstetrical {
  const saisie: SaisieTerme = { ...t, ...patch };
  const res = calculer(saisie);
  const next: TermeObstetrical = { ...t, ...patch, ...res, convention: "40SA", historique: [...t.historique] };
  const avant: Record<string, unknown> = {};
  const apres: Record<string, unknown> = {};
  for (const k of [...Object.keys(patch), "dateOrigineSA", "dpa"] as (keyof TermeObstetrical)[]) {
    if (JSON.stringify(t[k]) !== JSON.stringify(next[k])) {
      avant[k] = t[k] ?? null;
      apres[k] = next[k] ?? null;
    }
  }
  if (Object.keys(apres).length) {
    const entry: ModificationTerme = { le, par, avant, apres, ...(motif ? { motif } : {}) };
    next.historique.push(entry);
  }
  return next;
}
