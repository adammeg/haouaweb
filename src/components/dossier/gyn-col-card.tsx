"use client";

import { useMemo } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { ExamsCard } from "@/components/dossier/exams-card";
import { patientAgeYears } from "@/lib/patient-utils";
import { saveExam } from "@/lib/dossier/examens";
import { ajouterMois, arbrePour, echeanceRoutineCol, lireSuivi, prochaineEcheanceCol } from "@/lib/workflow/col";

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
  // Le dernier examen fait foi : une étape CNGOF programmée sur cet examen, sinon l'intervalle de routine HAS 2019,
  // sinon une étape programmée sur un examen antérieur.
  const routine = echeanceRoutineCol(draft, age);
  const programmee = prochaineEcheanceCol(draft);
  const echeanceArbre = suivi ? programmee : routine ? null : programmee;
  const echeance = echeanceArbre ?? routine;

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
      <AnaCard title="🧭 Conduite et prochaine échéance (CNGOF 2025, HAS 2019)" ar="الخطوة التالية">
        {echeance ? (
          <p className={`score-source ${echeance.enRetard ? "ecart" : "ok"}`}>
            Prochaine échéance : <strong>{echeance.date}</strong> — {echeance.etape.replace(/\s*\[M\d+\]/, "")}
            {echeance.enRetard ? " (dépassée)" : ""}. Source : {echeanceArbre ? "CNGOF 2025, cytologie anormale" : "HAS 2019, dépistage du col par test HPV"}.
          </p>
        ) : null}
        {!dernier ? <p className="ana-hint">Ajoutez un examen « Dépistage du col » pour afficher l&apos;arbre correspondant.</p> : null}
        {dernier && !arbre && !echeance ? (
          <p className="ana-hint">
            Aucun arbre CNGOF 2025 ni intervalle HAS 2019 pour ce résultat (résultat non précisé ou âge hors de 25 à 65 ans).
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
