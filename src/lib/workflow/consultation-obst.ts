/** Consultation prénatale : valeurs de l'« examen normal », champs pouvant être « non faits », contrôle de la TA. */
import type { PatientSnapshot } from "@/types/domain";
import { CHAMP_PAR_ID, verifierSaisie } from "./champs";

export type Cle = keyof PatientSnapshot & string;

/**
 * Valeurs de l'« examen normal » : uniquement des constatations de l'interrogatoire et de l'examen que le médecin
 * atteste en un tap. Les mesures (TA, poids, HU) et les tests (bandelette) ne sont jamais préremplis.
 */
export const EXAMEN_NORMAL: Partial<Record<Cle, string>> = {
  o_bcf: "pos",
  o_maf: "bien",
  o_cu: "non",
  o_oed: "non",
  o_cephalees: "non",
  o_epigastre: "non",
  o_thorax_dyspnee: "non",
  o_saignement_douleur: "non",
};

/** Champs du registre pouvant être déclarés « non fait » (clé du registre → champ du dossier). */
export const NON_FAIT: [string, Cle][] = [
  ["ta_systolique", "o_ta"],
  ["poids_kg", "o_poids"],
  ["hauteur_uterine_cm", "o_hu"],
  ["proteinurie_bandelette", "o_bandelette"],
];

/** TA « 135/85 » : contrôle des deux composantes, avec correction proposée (ex. « 13/8 » → « 130/80 »). */
export function verifierTa(s: string): { ok: true } | { ok: false; message: string; correction?: string } {
  const m = s.trim().match(/^(\d{1,3}(?:[.,]\d)?)\s*[/-]\s*(\d{1,3}(?:[.,]\d)?)$/);
  if (!m) return { ok: false, message: "TA attendue sous la forme systolique/diastolique, ex. 120/80." };
  const sys = verifierSaisie(CHAMP_PAR_ID.get("ta_systolique")!, m[1]!);
  const dia = verifierSaisie(CHAMP_PAR_ID.get("ta_diastolique")!, m[2]!);
  if (sys.ok && dia.ok) return { ok: true };
  const x = (v: string) => Math.round(Number(v.replace(",", ".")) * 10);
  const corr = `${x(m[1]!)}/${x(m[2]!)}`;
  const corrOk = verifierSaisie(CHAMP_PAR_ID.get("ta_systolique")!, String(x(m[1]!))).ok &&
    verifierSaisie(CHAMP_PAR_ID.get("ta_diastolique")!, String(x(m[2]!))).ok;
  return { ok: false, message: (!sys.ok ? sys.message : !dia.ok ? dia.message : "") as string, ...(corrOk ? { correction: corr } : {}) };
}

