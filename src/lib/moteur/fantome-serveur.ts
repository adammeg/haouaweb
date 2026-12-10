/**
 * Exécution du mode fantôme côté serveur : adaptateur → moteur Python → comparaison → relevé. Appelée après la
 * réponse au médecin (`after()` dans la route) : n'ajoute aucune attente, ne change rien à l'affichage, et une panne
 * du moteur Python n'est qu'un relevé d'erreur.
 *
 * Actif quand le moteur est configuré (HAWAEMD_ENGINE_URL + HAWAEMD_ENGINE_TOKEN) ; HAWAEMD_ENGINE_SHADOW=off le coupe.
 */
import type { PatientSnapshot } from "@/types/domain";
import type { EvaluationResult } from "@/lib/rules/types";
import { casDepuisDossier } from "./adaptateur";
import { MoteurIndisponible, evaluerCas, moteurConfig } from "./client";
import { releve, type ReleveFantome } from "./fantome";

export function fantomeActif(env: Record<string, string | undefined> = process.env): boolean {
  return (env.HAWAEMD_ENGINE_SHADOW ?? "").trim().toLowerCase() !== "off" && moteurConfig(env) !== null;
}

export async function executerFantome(input: {
  patient: PatientSnapshot;
  ts: EvaluationResult;
  /** Données saisies au poste pour cette évaluation (transmises quand le moteur a la même variable). */
  poste?: Record<string, { value: boolean }>;
  at?: Date;
  env?: Record<string, string | undefined>;
  enregistrer: (r: ReleveFantome) => Promise<void>;
}): Promise<ReleveFantome | null> {
  if (!fantomeActif(input.env)) return null;
  const at = input.at ?? new Date();
  let r: ReleveFantome;
  let ecarts: string[] = [];
  try {
    const { cas, ecarts: e } = casDepuisDossier(input.patient, { now: at, asOf: input.ts.asOf, poste: input.poste });
    ecarts = e.map((x) => x.var);
    const t0 = Date.now();
    const py = await evaluerCas(cas, input.env);
    r = releve({ ts: input.ts, py, dureeMs: Date.now() - t0, ecartsAdaptateur: ecarts, at });
  } catch (e) {
    const code = e instanceof MoteurIndisponible ? e.code : "adaptateur";
    if (!(e instanceof MoteurIndisponible)) console.error("[fantome] échec avant l'appel du moteur :", (e as Error).name);
    r = releve({ ts: input.ts, py: null, erreur: code, ecartsAdaptateur: ecarts, at });
  }
  try {
    await input.enregistrer(r);
  } catch (e) {
    console.error("[fantome] relevé non enregistré :", (e as Error).message);
  }
  return r;
}
