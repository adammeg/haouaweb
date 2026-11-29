/**
 * Post-partum et clôture de l'épisode de grossesse (§ 6.11). Schéma validé par le médecin le 29/11/2026.
 * Repères sourcés (OMS postnatal 2022, NICE NG194), vérifiés contre le RAG par `tests/workflow-postpartum.test.mjs`.
 * EPDS : score total saisi sans interprétation ; le seuil (10,5, Guedeney 1998) n'entrera qu'avec le PDF dans le RAG.
 */
import type { ClotureGrossesse, ContactPostnatal, PatientSnapshot } from "@/types/domain";

type Opt = { value: string; label: string };
const o = (pairs: [string, string][]): Opt[] => pairs.map(([value, label]) => ({ value, label }));

export const OPTIONS_POSTPARTUM = {
  saignement: o([["normal", "Normal"], ["abondant", "Abondant"], ["malodorant", "Malodorant"]]),
  involution: o([["normale", "Normale"], ["anormale", "Anormale"]]),
  perinee: o([["normal", "Normal"], ["anormal", "Anormal"]]),
  allaitement: o([["exclusif", "Maternel exclusif"], ["mixte", "Mixte"], ["artificiel", "Artificiel"]]),
  ouiNon: o([["non", "Non"], ["oui", "Oui"]]),
};

/** Issues possibles de la grossesse (clôture). Les issues « naissance » demandent un accouchement validé. */
export const ISSUES_GROSSESSE = o([
  ["naissance_vivante", "Naissance vivante"],
  ["mort_foetale", "Mort fœtale in utero / mort-né"],
  ["fausse_couche", "Fausse couche"],
  ["ivg", "IVG"],
  ["img", "IMG"],
  ["geu", "Grossesse extra-utérine"],
  ["mole", "Môle hydatiforme"],
]);
const ISSUES_NAISSANCE = ["naissance_vivante", "mort_foetale"];

export type RepereSource = { id: string; texte: string; ragId: string; source: string };

export const REPERES_POSTPARTUM: RepereSource[] = [
  { id: "contacts", texte: "Au moins 4 contacts postnatals", ragId: "WHO-POSTNATAL-2022-44", source: "OMS postnatal 2022, R44" },
  { id: "depression", texte: "Dépister la dépression et l'anxiété du post-partum par un instrument validé (par exemple l'EPDS)", ragId: "WHO-POSTNATAL-2022-18", source: "OMS postnatal 2022, R18 ; NICE CG192" },
  { id: "allaitement", texte: "Allaitement exclusif jusqu'à 6 mois, soutien à chaque contact", ragId: "WHO-POSTNATAL-2022-42", source: "OMS postnatal 2022, R42" },
  { id: "bilan", texte: "À chaque contact : santé générale, bien-être psychique, signes d'infection, douleur, saignement, vécu de la naissance", ragId: "NICE-NG194-2026-1.2.3", source: "NICE NG194, 1.2.1 à 1.2.5" },
];

export const CONTACTS_RECOMMANDES = 4;

/** Jour du contact depuis la naissance (J0 = jour de la naissance). */
export function jourPostnatal(d: PatientSnapshot, c: ContactPostnatal): number | null {
  const n = d.o_accouchement?.naissance ? Date.parse(d.o_accouchement.naissance.slice(0, 10)) : NaN;
  const x = Date.parse(c.date);
  return Number.isFinite(n) && Number.isFinite(x) ? Math.round((x - n) / 864e5) : null;
}

export function contactsTries(d: PatientSnapshot): ContactPostnatal[] {
  return [...(d.o_postpartum ?? [])].sort((a, b) => (a.date < b.date ? -1 : 1));
}

/** EPDS : entier de 0 à 30, sinon refusé. */
export function epdsValide(v?: string): boolean {
  if (v == null || v === "") return true;
  return /^\d{1,2}$/.test(v) && Number(v) <= 30;
}

/** Peut-on clôturer avec cette issue ? Une issue « naissance » exige un accouchement validé. */
export function clotureRefusee(d: PatientSnapshot, issue: string): string | null {
  if (d.o_episode_cloture) return "La grossesse est déjà clôturée.";
  if (!ISSUES_GROSSESSE.some((i) => i.value === issue)) return "Issue inconnue.";
  if (ISSUES_NAISSANCE.includes(issue) && !d.o_accouchement?.valideLe) return "Validez d'abord l'accouchement.";
  return null;
}

/** Clôture : ajoute l'issue au dossier ; aucune donnée n'est effacée (la double écriture passe l'épisode à « clos »). */
export function cloturerGrossesse(d: PatientSnapshot, issue: string, date: string, resume?: string, at = new Date()): Partial<PatientSnapshot> | null {
  if (clotureRefusee(d, issue)) return null;
  const c: ClotureGrossesse = { date, issue, ...(resume ? { resume } : {}), le: at.toISOString() };
  return { o_episode_cloture: c };
}
