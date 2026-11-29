"use client";

import { useMemo } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { ExamsCard } from "@/components/dossier/exams-card";
import { patientAgeYears } from "@/lib/patient-utils";
import { saveExam } from "@/lib/dossier/examens";
import { ajouterMois, arbrePour, lireSuivi, prochaineEcheanceCol } from "@/lib/workflow/col";

/** Dépistage du col : examens datés, arbre CNGOF 2025 correspondant, étape programmée et prochaine échéance. */
export function GynColCard({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const dernier = useMemo(
    () => [...(draft.examens ?? [])].filter((e) => e.panel === "depistage_col").sort((a, b) => (a.date < b.date ? 1 : -1))[0],
    [draft.examens],
  );
  const age = patientAgeYears(draft.ddn);
  const arbre = dernier ? arbrePour(dernier.values, age) : null;
  const suivi = dernier ? lireSuivi(dernier.values) : null;
  const echeance = prochaineEcheanceCol(draft);

  const programmer = (ragId: string, mois: number) => {
    if (!dernier) return;
    patchDraft(saveExam(draft, { ...dernier, values: { ...dernier.values, col_suivi: `${ragId}|${mois}` } }));
  };

  return (
    <>
      <ExamsCard
        draft={draft}
        patchDraft={patchDraft}
        kind="bio"
        panels={["depistage_col"]}
        title="🔬 Dépistage du col"
        sub="Chaque examen garde sa date : cytologie (initiale ou réflexe), test HPV et génotype, colposcopie, histologie."
      />
      <AnaCard title="🧭 Conduite selon le CNGOF 2025" ar="الخطوة التالية">
        {echeance ? (
          <p className={`score-source ${echeance.enRetard ? "ecart" : "ok"}`}>
            Prochaine échéance : <strong>{echeance.date}</strong> — {echeance.etape.replace(/\s*\[M\d+\]/, "")}
            {echeance.enRetard ? " (dépassée)" : ""}. Source : CNGOF 2025, cytologie anormale.
          </p>
        ) : null}
        {!dernier ? <p className="ana-hint">Ajoutez un examen « Dépistage du col » pour afficher l&apos;arbre correspondant.</p> : null}
        {dernier && !arbre ? (
          <p className="ana-hint">
            Aucun arbre CNGOF 2025 pour ce résultat (cytologie négative ou non précisée). L&apos;intervalle du dépistage de routine
            n&apos;est pas encore sourcé dans le référentiel (HAS 2019 absente) : aucune échéance n&apos;est proposée.
          </p>
        ) : null}
        {dernier && arbre ? (
          <div className="bio-attendue">
            <h4>
              Arbre {arbre.numero} : {arbre.titre} (examen du {dernier.date})
            </h4>
            <ul>
              {arbre.branches.map((b) => (
                <li key={b.ragId}>
                  <span className="bio-meta">{b.texte.replace(/^Arbre \d+ – « [^»]+ » → /, "")}</span>
                  {b.etapes.length ? (
                    <span className="col-etapes">
                      {b.etapes.map((e) => {
                        const actif = suivi?.ragId === b.ragId && suivi.mois === e.mois;
                        return (
                          <button key={e.mois} type="button" className="pb-btn" aria-pressed={actif} onClick={() => programmer(b.ragId, e.mois)}>
                            Programmer : {e.texte.replace(/\s*\[M\d+\]/, "")} ({ajouterMois(dernier.date, e.mois)})
                          </button>
                        );
                      })}
                    </span>
                  ) : null}
                  <span className="bio-source">CNGOF 2025, {b.ragId.replace("CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-", "")}</span>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </AnaCard>
    </>
  );
}
