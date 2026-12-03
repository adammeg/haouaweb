import { create } from "zustand";

/** État réel de l'envoi au serveur (et non de la copie locale). "idle" = chargement initial pas encore abouti. */
export type SyncState = "idle" | "pending" | "saved" | "error";

/** `state` : dossiers (workspace) ; `clinical` : modules, agenda et rappels. */
export const useSyncStatus = create<{ state: SyncState; clinical: SyncState }>(() => ({ state: "idle", clinical: "idle" }));

export function markSync(state: SyncState) {
  if (useSyncStatus.getState().state !== state) useSyncStatus.setState({ state });
}

export function markClinicalSync(clinical: SyncState) {
  if (useSyncStatus.getState().clinical !== clinical) useSyncStatus.setState({ clinical });
}
