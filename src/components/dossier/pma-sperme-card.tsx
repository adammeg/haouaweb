"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { ExamsCard } from "@/components/dossier/exams-card";
import { useHawaeStore } from "@/stores/hawae-store";
import { EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { getPatientDisplayName } from "@/lib/patient-utils";
import { comparerOms2021, dernierSpermogramme } from "@/lib/workflow/spermogramme";

const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};

function Comparaison({ dossier }: { dossier: PatientSnapshot }) {
  const ex = dernierSpermogramme(dossier);
  if (!ex) return <p className="ana-hint">Aucun spermogramme daté.</p>;
  const lignes = comparerOms2021(ex.values).filter((l) => l.valeur != null);
  return (
    <div className="bio-attendue">
      <h4>Spermogramme du {frDate(ex.date)} et 5e centile de référence OMS 2021</h4>
      <ul>
        {lignes.map((l) => (
          <li key={l.analyse}>
            {l.sousP5 ? <strong>{l.libelle} : {l.valeur} {l.unite}</strong> : `${l.libelle} : ${l.valeur} ${l.unite}`}
            <span className="bio-meta">
              {" "}
              5e centile {l.p5} {l.unite} (IC 95 % {l.ic}){l.sousP5 ? " : valeur sous le 5e centile de référence" : ""}
            </span>
            <span className="bio-source">OMS 2021, table 8.3 ({l.ragId.replace("WHO-SEMEN-2021-T83-", "")})</span>
          </li>
        ))}
      </ul>
      <p className="score-source absente">
        Le 5e centile est la valeur sous laquelle se trouvent 5 % des hommes dont la partenaire a conçu en 12 mois ou moins ;
        ce n&apos;est pas une limite entre fertilité et infertilité, et les résultats des hommes fertiles et infertiles se
        chevauchent largement. Prudence dans l&apos;interprétation.
        <span className="score-source-note">Source : OMS, manuel d&apos;analyse du sperme, 6e édition 2021, section 8.1 et table 8.3.</span>
      </p>
    </div>
  );
}

/** Bilan masculin : spermogramme daté (dossier de l'homme), caryotype ; lecture du dernier spermogramme du conjoint côté femme. */
export function PmaSpermeCard({ draft }: { draft: PatientSnapshot }) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const patients = useHawaeStore((s) => (s.currentUserId ? s.patientsByUser[s.currentUserId] ?? EMPTY_PATIENTS_MAP : EMPTY_PATIENTS_MAP));
  if (draft.sexe === "M") {
    return (
      <>
        <ExamsCard
          draft={draft}
          patchDraft={patchDraft}
          kind="bio"
          panels={["spermogramme", "caryotype"]}
          title="🔬 Spermogramme et caryotype"
          sub="Chaque examen garde sa date. Paramètres de la table 8.3 de l'OMS 2021."
        />
        <AnaCard title="📊 Comparaison aux valeurs de référence (OMS 2021)" ar="القيم المرجعية">
          <Comparaison dossier={draft} />
        </AnaCard>
      </>
    );
  }
  const conjoint = draft.couple ? patients[draft.couple.conjointId] : undefined;
  return (
    <>
      {conjoint ? (
        <AnaCard title={`📊 Spermogramme du conjoint (${getPatientDisplayName(conjoint)})`} ar="تحليل السائل المنوي">
          <Comparaison dossier={conjoint} />
          <p className="ana-hint">Lecture seule : les examens du conjoint se saisissent dans son dossier.</p>
        </AnaCard>
      ) : null}
      <ExamsCard
        draft={draft}
        patchDraft={patchDraft}
        kind="bio"
        panels={["caryotype"]}
        title="🧬 Caryotype"
        sub="Compte rendu daté du caryotype."
      />
    </>
  );
}
