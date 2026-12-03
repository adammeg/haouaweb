"use client";
import { useModulesStore } from "@/stores/modules-store";
import { useRdvStore } from "@/stores/rdv-store";
import { useRappelsStore } from "@/stores/rappels-store";
import type { DoctorClinicalBundle } from "@/types/clinical-bundle";

/** Modules, agenda et rappels tels qu'ils sont envoyés au serveur (`doctor_clinical_bundles`). */
export function snapshotClinicalBundle(): string {
  const rdv = useRdvStore.getState();
  const rap = useRappelsStore.getState();
  const body: DoctorClinicalBundle = {
    modulesByUser: useModulesStore.getState().workspaceByUser,
    agenda: { rdvList: rdv.list, weekOffset: rdv.weekOffset },
    rappels: { list: rap.list, contacts: rap.contacts, readNotifs: rap.readNotifs },
  };
  return JSON.stringify(body);
}

/** Envoie le paquet clinique et renvoie l'instantané envoyé ; lève une erreur si le serveur ne confirme pas. */
export async function pushClinicalBundleNow(): Promise<string> {
  const snapshot = snapshotClinicalBundle();
  const res = await fetch("/api/clinical/bundle", {
    method: "PUT",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ bundle: JSON.parse(snapshot) }),
    signal: AbortSignal.timeout(30_000),
  });
  if (!res.ok) throw new Error("Agenda et modules non enregistrés sur le serveur");
  return snapshot;
}
