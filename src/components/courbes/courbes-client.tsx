"use client";

import "@/styles/growth-curves.css";
import { dossierDisplayName } from "@/lib/dossier/patient-meta";
import { useLienDossier } from "@/components/patient/lien-dossier";
import { GrowthCurvesPanel } from "./growth-curves-panel";

/** Page Courbes : identité, terme et parité repris du dossier ouvert s'il y en a un. */
export function CourbesClient() {
  const { dossier, bandeau } = useLienDossier("identité, terme et parité repris");
  return (
    <>
      {bandeau}
      {dossier ? (
        <GrowthCurvesPanel
          key={dossier.id}
          patientId={dossier.id}
          initialName={dossierDisplayName(dossier)}
          initialTerme={dossier.o_terme ?? ""}
          initialParite={dossier.o_par ?? "0"}
        />
      ) : (
        <GrowthCurvesPanel key="hors-dossier" />
      )}
    </>
  );
}
