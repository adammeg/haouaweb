"use client";
import { pushWorkspaceNow } from "./workspace-sync-client";
import { pushClinicalBundleNow } from "./clinical-sync-client";
import { useSyncStatus } from "@/stores/sync-status";

/**
 * Copies locales des données de santé synchronisées avec le serveur (dossiers, modules, agenda, rappels), rangées par
 * médecin par `createDoctorScopedStorage`. Elles sont effacées à la déconnexion (audit du 03/12/2026) : sur un poste
 * partagé, la personne suivante ne doit pas pouvoir les lire. Le profil du praticien et les préférences restent.
 */
export const STORES_SANTE = ["hawae-md-v1", "hawae-modules-v1", "hawae-rdv-v1", "hawae-rappels-v1"] as const;

export function clesSante(doctorId: string): string[] {
  return STORES_SANTE.map((n) => `hawae:doc:${doctorId}:${n}`);
}

/**
 * `true` seulement si dossiers et agenda sont confirmés par le serveur. Un envoi en attente est fait tout de suite ; un
 * chargement initial non abouti ("idle") ou en échec n'est jamais forcé, pour ne pas écraser les données du serveur
 * avec une copie locale incomplète.
 */
export async function toutEnregistrer(): Promise<boolean> {
  const { state, clinical } = useSyncStatus.getState();
  if (state === "idle" || state === "error" || clinical === "idle" || clinical === "error") return false;
  const envois: Promise<unknown>[] = [];
  if (state === "pending") envois.push(pushWorkspaceNow());
  if (clinical === "pending") envois.push(pushClinicalBundleNow());
  const r = await Promise.allSettled(envois);
  return r.every((x) => x.status === "fulfilled");
}

export function effacerCopiesLocales(doctorId: string | undefined, storage: Pick<Storage, "removeItem"> = window.localStorage) {
  if (!doctorId) return;
  for (const k of clesSante(doctorId)) {
    try {
      storage.removeItem(k);
    } catch {
      /* stockage indisponible */
    }
  }
}
