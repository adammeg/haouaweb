"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { ExamsCard } from "@/components/dossier/exams-card";
import { patientAgeYears } from "@/lib/patient-utils";
import { motifCourant } from "@/lib/workflow/gyn-episodes";
import { reperesMotif } from "@/lib/workflow/reperes-motifs";

/** Repères sourcés du motif en cours (endométriose, prolapsus et incontinence, sein, infections, suspicion de cancer). */
export function GynReperesMotifCard({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const code = motifCourant(draft);
  const r = reperesMotif(code, draft, patientAgeYears(draft.ddn));
  if (!r) return null;
  const themes = [...new Set(r.reperes.map((x) => x.theme))];
  return (
    <>
      <AnaCard title={`📚 ${r.titre}`} ar="مرجعيات">
        {themes.map((t) => (
          <div key={t} className="bio-attendue">
            <h4>{t}</h4>
            <ul>
              {r.reperes
                .filter((x) => x.theme === t)
                .map((x) => (
                  <li key={x.ragId}>
                    {x.contexte ? <strong>{x.texte}</strong> : x.texte}
                    {x.contexte ? <span className="bio-meta"> Dossier : {x.contexte}.</span> : null}
                    <span className="bio-source">
                      {x.ragId} : {x.force}
                    </span>
                  </li>
                ))}
            </ul>
          </div>
        ))}
        {r.absent ? <p className="score-source absente">{r.absent}</p> : null}
      </AnaCard>
      {code === "prolapsus_incontinence" ? (
        <ExamsCard
          draft={draft}
          patchDraft={patchDraft}
          kind="echo"
          panels={["echo_residu"]}
          title="💧 Résidu post-mictionnel"
          sub="Chaque mesure garde sa date (échographie vésicale ou sondage). Aucun seuil n'est appliqué."
          addLabel="+ Résidu"
        />
      ) : null}
    </>
  );
}
