/**
 * Double écriture (transition) : dérive, à partir du dossier plat actuel, la patiente, son épisode courant et ses
 * événements datés, dans le modèle validé. Fonction pure : aucune écriture, aucun effet de bord. Le dossier actuel
 * reste la source de lecture tant que la bascule n'est pas validée.
 *
 * Champs non encore décrits dans le registre : recopiés tels quels sous la clé « h_<ancien champ> », origine
 * « reprise », pour qu'aucune donnée ne manque dans les nouvelles collections. Le registre les remplace phase par phase.
 */
import { createHash } from "crypto";
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { deriverSansEmpreinte, type Derivation } from "./derive-core";

export * from "./derive-core";

/** Dérivation complète, avec l'empreinte qui évite les réécritures inutiles (double écriture, côté serveur). */
export function deriver(doctorId: string, d: PatientSnapshot, historique: ConsultationEntry[] = []): Derivation {
  const r = deriverSansEmpreinte(doctorId, d, historique);
  const empreinte = createHash("sha256").update(JSON.stringify([d, historique])).digest("hex").slice(0, 32);
  return { ...r, empreinte };
}
