/**
 * Cycles PMA (phase 3, incrément 2) : un cycle = un épisode `pma`, ouvert puis clos avec une issue (clôture obligatoire).
 * Une issue « grossesse » permet la bascule vers le suivi de grossesse, avec un terme tracé d'origine PMA (date de
 * transfert et âge de l'embryon, ou date de ponction ; calcul existant de terme.ts).
 */
import type { CyclePma, IssueCyclePma, PatientSnapshot } from "@/types/domain";
import { creerTerme } from "./terme";

export const TECHNIQUES_PMA: { value: NonNullable<CyclePma["technique"]>; label: string }[] = [
  { value: "fiv", label: "FIV" },
  { value: "icsi", label: "ICSI" },
  { value: "iiu", label: "Insémination intra-utérine" },
  { value: "tec", label: "Transfert d'embryon congelé" },
  { value: "preservation", label: "Préservation de la fertilité" },
];

export const ISSUES_CYCLE: { value: IssueCyclePma["code"]; label: string }[] = [
  { value: "grossesse", label: "Grossesse" },
  { value: "pas_de_grossesse", label: "Pas de grossesse" },
  { value: "sans_transfert", label: "Pas de transfert (embryons ou ovocytes conservés)" },
  { value: "annule", label: "Cycle annulé" },
  { value: "abandon", label: "Abandon" },
];

const jour = (at: Date) => at.toISOString().slice(0, 10);
const dateValide = (d?: string) => !!d && /^\d{4}-\d{2}-\d{2}$/.test(d);

export const cycleOuvert = (d: PatientSnapshot) => (d.pma_cycles ?? []).find((c) => !c.closLe);

/** Ouvre un cycle (un seul cycle ouvert à la fois ; jamais sur le dossier du conjoint). */
export function ouvrirCycle(d: PatientSnapshot, technique: CyclePma["technique"], ouvertLe: string, id = `cyc-${Date.now().toString(36)}`): Partial<PatientSnapshot> | null {
  if (d.sexe === "M" || cycleOuvert(d) || !dateValide(ouvertLe)) return null;
  return { pma_cycles: [...(d.pma_cycles ?? []), { id, ouvertLe, ...(technique ? { technique } : {}) }] };
}

/** Motif de refus de la clôture (null : clôture possible). */
export function clotureCycleRefusee(d: PatientSnapshot, issue: Partial<IssueCyclePma>): string | null {
  const c = cycleOuvert(d);
  if (!c) return "Aucun cycle ouvert.";
  if (!issue.code || !ISSUES_CYCLE.some((i) => i.value === issue.code)) return "Choisissez l'issue du cycle.";
  if (!dateValide(issue.date)) return "Indiquez la date de l'issue.";
  if (issue.date! < c.ouvertLe) return "L'issue ne peut pas précéder l'ouverture du cycle.";
  return null;
}

/** Clôt le cycle ouvert avec son issue ; rien n'est effacé. */
export function cloreCycle(d: PatientSnapshot, issue: IssueCyclePma, at = new Date()): Partial<PatientSnapshot> | null {
  if (clotureCycleRefusee(d, issue)) return null;
  const closLe = jour(at) < issue.date ? issue.date : jour(at);
  return {
    pma_cycles: (d.pma_cycles ?? []).map((c) => (!c.closLe ? { ...c, closLe, issue: { code: issue.code, date: issue.date, ...(issue.resume ? { resume: issue.resume } : {}) } } : c)),
  };
}

export type SaisieBascule = { dateTransfert?: string; stadeEmbryonJours?: number; datePonction?: string };

/**
 * Bascule vers le suivi de grossesse après un cycle clos sur « grossesse » : terme tracé d'origine PMA, spécialité
 * obstétricale. `null` si le dernier cycle n'est pas clos sur une grossesse, si un terme existe déjà ou si les dates
 * manquent.
 */
export function basculerVersGrossesse(d: PatientSnapshot, s: SaisieBascule, par: string, at = new Date()): Partial<PatientSnapshot> | null {
  const dernier = (d.pma_cycles ?? []).at(-1);
  if (!dernier?.closLe || dernier.issue?.code !== "grossesse" || d.o_terme_obst) return null;
  const avecTransfert = dateValide(s.dateTransfert) && s.stadeEmbryonJours != null && [2, 3, 5, 6].includes(s.stadeEmbryonJours);
  if (!avecTransfert && !dateValide(s.datePonction)) return null;
  const terme = creerTerme(
    {
      ddrCertitude: "inconnue",
      conception: "pma",
      retenu: "pma",
      ...(avecTransfert ? { dateTransfert: s.dateTransfert, stadeEmbryonJours: s.stadeEmbryonJours } : { datePonction: s.datePonction }),
    },
    par,
    at.toISOString(),
  );
  // Valeurs de la liste « Conception » du dossier obstétrical (O_CONCEPT).
  const conception = dernier.technique === "iiu" ? "IAC / IAD" : "FIV / ICSI";
  return { specialite: "obst", o_terme_obst: terme, o_concept: conception };
}
