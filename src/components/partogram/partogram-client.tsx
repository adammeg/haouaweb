"use client";

import { patientAgeYears } from "@/lib/patient-utils";
import { dossierDisplayName } from "@/lib/dossier/patient-meta";
import { useLienDossier } from "@/components/patient/lien-dossier";
import { PartogramPanel, type PartogramPanelProps } from "./partogram-panel";

/** Page Partogramme : rattachée au dossier ouvert s'il y en a un (même préremplissage que dans le dossier). */
export function PartogramClient(props: PartogramPanelProps = {}) {
  const { dossier, bandeau } = useLienDossier("identité, âge, terme et parité repris ; le partogramme est enregistré dans ce dossier");
  return (
    <>
      {bandeau}
      {dossier ? (
        <PartogramPanel
          key={dossier.id}
          {...props}
          patientId={dossier.id}
          initialName={dossierDisplayName(dossier)}
          initialTerme={dossier.o_terme ?? ""}
          initialAge={patientAgeYears(dossier.ddn)?.toString() ?? ""}
          initialParite={dossier.o_par ?? "0"}
        />
      ) : (
        <PartogramPanel key="hors-dossier" {...props} />
      )}
    </>
  );
}
