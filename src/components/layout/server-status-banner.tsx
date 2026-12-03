"use client";

import { WifiOff } from "lucide-react";
import { useAssistantDataStatus } from "@/stores/assistant-data-status";
import { useSyncStatus } from "@/stores/sync-status";

/**
 * Bandeau affiché sur toutes les pages quand le serveur n'a pas répondu au chargement des dossiers, de l'agenda ou de la
 * salle d'attente, ou quand l'envoi des dossiers échoue (audit du 03/12/2026) : sans lui, une liste vide pouvait passer
 * pour une journée sans rendez-vous.
 */
export function ServerStatusBanner() {
  const patients = useAssistantDataStatus((s) => s.patients);
  const clinical = useAssistantDataStatus((s) => s.clinical);
  const sync = useSyncStatus((s) => s.state);
  const syncClinique = useSyncStatus((s) => s.clinical);
  if (patients !== "error" && clinical !== "error" && sync !== "error" && syncClinique !== "error") return null;

  const quoi =
    clinical === "error" && patients === "error"
      ? "les dossiers, l'agenda et la salle d'attente"
      : clinical === "error"
        ? "l'agenda, la salle d'attente et les rappels"
        : "les dossiers";
  return (
    <div role="alert" className="mb-4 flex flex-wrap items-center gap-3 rounded-xl border border-[#e0a25a] bg-[#fff4e5] px-4 py-3 text-sm text-[#7a4a0c]">
      <WifiOff aria-hidden className="h-4 w-4 shrink-0" />
      <p className="min-w-0 flex-1">
        <strong>Serveur injoignable.</strong> {patients === "error" || clinical === "error" ? `Impossible de charger ${quoi} : ce qui s'affiche peut être incomplet ou ancien.` : "Les dernières modifications ne sont pas encore enregistrées sur le serveur."} Vos saisies restent sur cet appareil.
      </p>
      <button
        type="button"
        onClick={() => window.location.reload()}
        className="rounded-lg border border-[#e0a25a] bg-white px-3 py-1.5 text-xs font-semibold text-[#7a4a0c] hover:bg-[#fff9f1]"
      >
        Réessayer
      </button>
    </div>
  );
}
