/**
 * Phase 4, côté serveur : évaluer un dossier par le moteur clinique Python pour l'AFFICHAGE.
 * Interrupteur : HAWAEMD_ENGINE_DISPLAY=on (désactivé par défaut) ET moteur configuré. Désactivé, rien ne change dans
 * l'application. Activé, une panne du moteur est rendue explicite (jamais un silence) et l'appelant garde le moteur
 * TypeScript comme repli.
 */
import type { PatientSnapshot } from "@/types/domain";
import { casDepuisDossier } from "./adaptateur";
import { MoteurIndisponible, evaluerCas, moteurConfig, type MoteurErreur } from "./client";
import { vueDepuisEvaluation, type VueMoteur } from "./affichage";
import type { MoteurAssessment } from "./types";

export function affichageActif(env: Record<string, string | undefined> = process.env): boolean {
  return (env.HAWAEMD_ENGINE_DISPLAY ?? "").trim().toLowerCase() === "on" && moteurConfig(env) !== null;
}

export type ResultatAffichage =
  | { ok: true; vue: VueMoteur; brut: MoteurAssessment; anomalies: string[]; ecarts: string[] }
  | { ok: false; erreur: MoteurErreur | "adaptateur" };

export async function evaluerPourAffichage(patient: PatientSnapshot, opts: { now?: Date; poste?: Record<string, { value: boolean }>; env?: Record<string, string | undefined> } = {}): Promise<ResultatAffichage> {
  try {
    const { cas, anomalies, ecarts } = casDepuisDossier(patient, { now: opts.now, poste: opts.poste });
    const brut = await evaluerCas(cas, opts.env);
    return { ok: true, vue: vueDepuisEvaluation(brut), brut, anomalies, ecarts: ecarts.map((e) => `${e.var} (${e.raison})`) };
  } catch (e) {
    if (e instanceof MoteurIndisponible) return { ok: false, erreur: e.code };
    console.error("[moteur.affichage] échec de l'adaptateur :", (e as Error).name);
    return { ok: false, erreur: "adaptateur" };
  }
}
