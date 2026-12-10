/**
 * Phase 4, côté serveur : évaluer un dossier par le moteur clinique Python pour l'AFFICHAGE.
 * Phase 5 (10/12/2026, choix de l'utilisateur) : le moteur Python est la source par défaut dès qu'il est configuré
 * (HAWAEMD_ENGINE_URL + HAWAEMD_ENGINE_TOKEN) ; HAWAEMD_ENGINE_DISPLAY=off revient au moteur TypeScript. Le moteur
 * TypeScript reste le moteur de SECOURS : utilisé quand le moteur Python n'est pas configuré ou ne répond pas (panne
 * toujours annoncée, jamais un silence). Son retrait complet attend quelques semaines d'usage réel du mode fantôme.
 */
import type { PatientSnapshot } from "@/types/domain";
import { casDepuisDossier } from "./adaptateur";
import { MoteurIndisponible, evaluerCas, moteurConfig, type MoteurErreur } from "./client";
import { vueDepuisEvaluation, type VueMoteur } from "./affichage";
import type { MoteurAssessment } from "./types";

export function affichageActif(env: Record<string, string | undefined> = process.env): boolean {
  return (env.HAWAEMD_ENGINE_DISPLAY ?? "").trim().toLowerCase() !== "off" && moteurConfig(env) !== null;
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
