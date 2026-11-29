/**
 * Gynécologie (phase 2, incrément 1) : un épisode par motif (cahier des charges § 7.1). Décision du médecin du 29/11/2026.
 * Le motif libre (`motif`) est conservé ; le code structuré `g_motif_code` choisit l'épisode (`ep-<id>-gyn-<code>`).
 */
import type { EpisodeGynMotif, PatientSnapshot } from "@/types/domain";

export type MotifGyn = { code: string; libelle: string; icone: string; versPma?: boolean };

/** Motifs du § 7.1, choisis en un tap. */
export const MOTIFS_GYN: MotifGyn[] = [
  { code: "saignements", libelle: "Saignements anormaux", icone: "🩸" },
  { code: "douleur_endometriose", libelle: "Douleur pelvienne / endométriose", icone: "⚡" },
  { code: "masse_annexielle", libelle: "Masse annexielle", icone: "🔵" },
  { code: "prolapsus_incontinence", libelle: "Prolapsus / incontinence", icone: "⬇️" },
  { code: "sein", libelle: "Sein", icone: "🎗️" },
  { code: "col", libelle: "Dépistage du col", icone: "🔬" },
  { code: "contraception", libelle: "Contraception", icone: "💊" },
  { code: "menopause", libelle: "Ménopause", icone: "🌙" },
  { code: "infections", libelle: "Infections / pertes", icone: "🦠" },
  { code: "infertilite", libelle: "Infertilité (bascule vers la PMA)", icone: "🧬", versPma: true },
  { code: "suivi_annuel", libelle: "Suivi / consultation annuelle", icone: "📅" },
  { code: "suspicion_cancer", libelle: "Suspicion de cancer", icone: "⚠️" },
];

const PAR_CODE = new Map(MOTIFS_GYN.map((m) => [m.code, m]));
export const motifGyn = (code?: string) => (code ? PAR_CODE.get(code) : undefined);

/** Reprise : motif libre de l'ancienne liste → code structuré (aucune écriture, déduit à la lecture). */
const ANCIENS: [RegExp, string][] = [
  [/m[ée]trorragie|m[ée]norragie|saignement/i, "saignements"],
  [/douleur|dysm[ée]norrh/i, "douleur_endometriose"],
  [/masse/i, "masse_annexielle"],
  [/prolapsus|incontinence/i, "prolapsus_incontinence"],
  [/sein/i, "sein"],
  [/frottis|col/i, "col"],
  [/contracept/i, "contraception"],
  [/m[ée]nopaus/i, "menopause"],
  [/leucorrh|pertes|infection/i, "infections"],
  [/infertil|st[ée]rilit/i, "infertilite"],
  [/routine|annuel|suivi/i, "suivi_annuel"],
  [/cancer/i, "suspicion_cancer"],
];

export function motifDepuisTexte(texte?: string): string | undefined {
  if (!texte) return undefined;
  return ANCIENS.find(([re]) => re.test(texte))?.[1];
}

/** Code du motif de la consultation : structuré s'il est choisi, sinon déduit du motif libre. */
export function motifCourant(d: PatientSnapshot): string | undefined {
  return d.g_motif_code || motifDepuisTexte(d.motif);
}

export const episodeOuvert = (d: PatientSnapshot, code: string) => (d.g_episodes ?? []).find((e) => e.motif === code && !e.closLe);

/** Choisir un motif : ouvre son épisode s'il n'y en a pas d'ouvert ; le motif libre est rempli s'il est vide. */
export function choisirMotif(d: PatientSnapshot, code: string, at = new Date()): Partial<PatientSnapshot> {
  const m = motifGyn(code);
  if (!m) return {};
  const patch: Partial<PatientSnapshot> = { g_motif_code: code };
  if (!d.motif) patch.motif = m.libelle;
  if (!episodeOuvert(d, code)) patch.g_episodes = [...(d.g_episodes ?? []), { motif: code, ouvertLe: at.toISOString().slice(0, 10) }];
  return patch;
}

/** Clore l'épisode ouvert d'un motif (résolution facultative). */
export function cloreMotif(d: PatientSnapshot, code: string, resolution?: string, at = new Date()): Partial<PatientSnapshot> | null {
  if (!episodeOuvert(d, code)) return null;
  const closLe = at.toISOString().slice(0, 10);
  return {
    g_episodes: (d.g_episodes ?? []).map((e): EpisodeGynMotif =>
      e.motif === code && !e.closLe ? { ...e, closLe, ...(resolution ? { resolution } : {}) } : e),
  };
}
