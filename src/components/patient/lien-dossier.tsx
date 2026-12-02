"use client";

import { useState } from "react";
import { Link2, Link2Off } from "lucide-react";
import type { PatientSnapshot } from "@/types/domain";
import { useHawaeStore } from "@/stores/hawae-store";
import { dossierDisplayName } from "@/lib/dossier/patient-meta";

/**
 * Rattachement d'un outil (partogramme, courbes) au dossier ouvert (audit UX du 02/12/2026, lot 2). Avec un dossier
 * ouvert, l'outil reprend son identité et s'y rattache ; la saisie hors dossier reste possible et est signalée.
 */
export function useLienDossier(reprises: string): { dossier: PatientSnapshot | null; bandeau: React.ReactNode } {
  const draft = useHawaeStore((s) => s.draft);
  const [horsDossier, setHorsDossier] = useState(false);
  const dossier = draft?.id && !horsDossier ? draft : null;

  const bandeau = dossier ? (
    <div className="lien-dossier" role="status">
      <span>
        <Link2 className="ds-ico" aria-hidden /> Lié au dossier de <strong>{dossierDisplayName(dossier)}</strong> : {reprises}.
      </span>
      <button type="button" onClick={() => setHorsDossier(true)}>
        Saisie hors dossier
      </button>
    </div>
  ) : (
    <div className="lien-dossier hors" role="status">
      <span>
        <Link2Off className="ds-ico" aria-hidden /> <strong>Saisie hors dossier</strong> : rien n&apos;est rattaché à une
        patiente.
      </span>
      {draft?.id ? (
        <button type="button" onClick={() => setHorsDossier(false)}>
          Lier au dossier de {dossierDisplayName(draft)}
        </button>
      ) : null}
    </div>
  );
  return { dossier, bandeau };
}
