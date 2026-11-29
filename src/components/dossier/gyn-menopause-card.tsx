"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { patientAgeYears } from "@/lib/patient-utils";
import { reperesMenopause } from "@/lib/workflow/menopause";

/** Ménopause : repères IMS 2025 pour la décision de traitement hormonal, avec le contexte du dossier. */
export function GynMenopauseCard({ draft }: { draft: PatientSnapshot }) {
  const reperes = reperesMenopause(draft, patientAgeYears(draft.ddn));
  const themes = [...new Set(reperes.map((r) => r.theme))];
  return (
    <AnaCard title="🌸 Ménopause : repères pour le traitement hormonal (IMS 2025)" ar="سن اليأس">
      {themes.map((t) => (
        <div key={t} className="bio-attendue">
          <h4>{t}</h4>
          <ul>
            {reperes
              .filter((r) => r.theme === t)
              .map((r) => (
                <li key={r.ragId}>
                  {r.texte}
                  {r.contexte ? <span className="bio-meta"> Dossier : {r.contexte}.</span> : null}
                  <span className="bio-source">
                    IMS 2025, {r.ragId.replace("IMS-MENOPAUSE-2025-", "")} : {r.force}
                  </span>
                </li>
              ))}
          </ul>
        </div>
      ))}
      <p className="score-source absente">
        La décision reste individuelle : préférences de la patiente, contre-indications et accès aux traitements.
        <span className="score-source-note">Source : International Menopause Society, recommandations 2025.</span>
      </p>
    </AnaCard>
  );
}
