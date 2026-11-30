/**
 * Couple en PMA (phase 3, incrément 2 ; décision 7 de la phase 1A et décision du 30/11/2026) : le conjoint a son propre
 * dossier, avec ses droits ; les deux dossiers sont liés par un identifiant de couple. À la création du lien, les données
 * masculines déjà saisies dans le dossier de la femme sont **copiées** dans le dossier du conjoint ; rien n'est supprimé.
 */
import type { LienCouple, PatientSnapshot } from "@/types/domain";

/** Champs masculins historiquement saisis dans le dossier de la femme. */
export const CHAMPS_HOMME = ["i_age_h", "i_spermo", "i_spermo_res", "i_homme_note"] as const;

export type SaisieConjoint = { nom: string; prenom: string; ddn?: string; tel?: string };

const jour = (at: Date) => at.toISOString().slice(0, 10);

/** Données masculines présentes dans le dossier de la femme (à copier). */
export function donneesHommeACopier(femme: PatientSnapshot): Partial<PatientSnapshot> {
  const out: Partial<PatientSnapshot> = {};
  for (const k of CHAMPS_HOMME) {
    const v = femme[k];
    if (typeof v === "string" && v.trim()) out[k] = v;
  }
  return out;
}

/**
 * Champs du nouveau dossier du conjoint : identité, sexe, spécialité PMA, lien de couple et copie des données masculines.
 * `null` si l'identité est incomplète ou si la femme est déjà liée.
 */
export function dossierConjoint(
  femme: PatientSnapshot,
  saisie: SaisieConjoint,
  coupleId: string,
  at = new Date(),
): (Partial<PatientSnapshot> & { nom: string; prenom: string }) | null {
  if (!saisie.nom.trim() || !saisie.prenom.trim() || femme.couple || femme.sexe === "M") return null;
  const copie = donneesHommeACopier(femme);
  const lien: LienCouple = {
    coupleId,
    conjointId: femme.id,
    role: "homme",
    lieLe: jour(at),
    ...(Object.keys(copie).length ? { copieLe: jour(at) } : {}),
  };
  return {
    nom: saisie.nom.trim(),
    prenom: saisie.prenom.trim(),
    ...(saisie.ddn ? { ddn: saisie.ddn } : {}),
    ...(saisie.tel ? { tel: saisie.tel } : {}),
    sexe: "M",
    specialite: "inf",
    couple: lien,
    ...copie,
  };
}

/** Lien à poser sur le dossier de la femme une fois le dossier du conjoint créé (ses données restent en place). */
export function lienFemme(femme: PatientSnapshot, hommeId: string, coupleId: string, at = new Date()): Partial<PatientSnapshot> | null {
  if (femme.couple || !hommeId) return null;
  const copie = Object.keys(donneesHommeACopier(femme)).length > 0;
  return { couple: { coupleId, conjointId: hommeId, role: "femme", lieLe: jour(at), ...(copie ? { copieLe: jour(at) } : {}) } };
}

export const nouveauCoupleId = (femmeId: string, at = new Date()) => `couple-${femmeId}-${at.getTime().toString(36)}`;
