import { readFileSync } from "fs";
import path from "path";
import { ClinicalResponder, type ClinicalBundle } from "./responder";

/**
 * Base clinique vérifiée, exportée du dépôt hawaemd_rag par scripts/export_web_bundle.py dans data/clinical-kb/.
 * Chargée une fois par processus serveur, à la première question. Absente ou illisible : Hawae revient aux fiches
 * de synthèse, signalées comme non validées.
 */
export const CLINICAL_KB_FILE = path.join(process.cwd(), "data", "clinical-kb", "clinical-kb.json");

let cached: ClinicalResponder | null | undefined;

export function loadClinicalBundle(file = CLINICAL_KB_FILE): ClinicalBundle {
  return JSON.parse(readFileSync(file, "utf8")) as ClinicalBundle;
}

export function getClinicalResponder(): ClinicalResponder | null {
  if (cached !== undefined) return cached;
  try {
    cached = new ClinicalResponder(loadClinicalBundle());
  } catch (e) {
    console.error("[rag] base clinique indisponible, repli sur les fiches de synthèse :", (e as Error).message);
    cached = null;
  }
  return cached;
}
