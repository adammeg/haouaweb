"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { useHawaeStore } from "@/stores/hawae-store";
import { EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { getPatientDisplayName } from "@/lib/patient-utils";
import { CHAMPS_HOMME, donneesHommeACopier, dossierConjoint, lienFemme, nouveauCoupleId } from "@/lib/workflow/pma-couple";

const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};

/**
 * Couple en PMA : le conjoint a son propre dossier (droits séparés). Création du dossier du conjoint depuis celui de la
 * femme, avec copie des données masculines déjà saisies (rien n'est supprimé), puis lien dans les deux sens.
 */
export function PmaCoupleCard({ draft }: { draft: PatientSnapshot }) {
  const patients = useHawaeStore((s) => (s.currentUserId ? s.patientsByUser[s.currentUserId] ?? EMPTY_PATIENTS_MAP : EMPTY_PATIENTS_MAP));
  const createPatientFromForm = useHawaeStore((s) => s.createPatientFromForm);
  const openPatient = useHawaeStore((s) => s.openPatient);
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const saveDraft = useHawaeStore((s) => s.saveDraft);
  const [saisie, setSaisie] = useState({ nom: draft.nom ?? "", prenom: "", ddn: "", tel: "" });
  const [erreur, setErreur] = useState("");

  const conjoint = draft.couple ? patients[draft.couple.conjointId] : undefined;
  const aCopier = donneesHommeACopier(draft);

  const creer = () => {
    const at = new Date();
    const coupleId = nouveauCoupleId(draft.id, at);
    const champs = dossierConjoint(draft, saisie, coupleId, at);
    if (!champs) {
      setErreur("Indiquez le nom et le prénom du conjoint.");
      return;
    }
    const femmeId = draft.id;
    saveDraft();
    const hommeId = createPatientFromForm(champs);
    if (!hommeId) return;
    openPatient(femmeId);
    const lien = lienFemme(useHawaeStore.getState().draft ?? draft, hommeId, coupleId, at);
    if (lien) {
      patchDraft(lien);
      saveDraft();
    }
    setErreur("");
  };

  if (draft.sexe === "M") {
    return (
      <AnaCard title="👫 Couple" ar="الزوجان">
        {conjoint ? (
          <p className="score-source absente">
            Dossier de la conjointe : <strong>{getPatientDisplayName(conjoint)}</strong>, lié le {frDate(draft.couple!.lieLe)}.{" "}
            <button type="button" className="pb-btn" onClick={() => { saveDraft(); openPatient(conjoint.id); }}>
              Ouvrir son dossier
            </button>
          </p>
        ) : (
          <p className="ana-hint">Dossier masculin sans lien de couple.</p>
        )}
        {draft.couple?.copieLe ? (
          <p className="ana-hint">Données masculines copiées depuis le dossier de la conjointe le {frDate(draft.couple.copieLe)}.</p>
        ) : null}
      </AnaCard>
    );
  }

  return (
    <AnaCard title="👫 Dossier du conjoint" ar="ملف الزوج">
      {draft.couple ? (
        <>
          <p className="score-source ok">
            Dossier du conjoint : <strong>{conjoint ? getPatientDisplayName(conjoint) : "introuvable sur ce poste"}</strong>, lié le{" "}
            {frDate(draft.couple.lieLe)}.{" "}
            {conjoint ? (
              <button type="button" className="pb-btn" onClick={() => { saveDraft(); openPatient(conjoint.id); }}>
                Ouvrir son dossier
              </button>
            ) : null}
          </p>
          {draft.couple.copieLe ? (
            <p className="ana-hint">
              Les données masculines saisies ici ont été copiées dans son dossier le {frDate(draft.couple.copieLe)} ; elles restent
              visibles ci-dessous. Les nouvelles données du conjoint se saisissent dans son dossier.
            </p>
          ) : null}
        </>
      ) : (
        <>
          <p className="ana-hint">
            Le conjoint a son propre dossier, avec des droits séparés. À la création,{" "}
            {Object.keys(aCopier).length
              ? `les données déjà saisies ici (${Object.keys(aCopier).length} champ${Object.keys(aCopier).length > 1 ? "s" : ""}) sont copiées dans son dossier ; rien n'est supprimé.`
              : "aucune donnée masculine n'est encore saisie ici."}
          </p>
          <div className="rx-form">
            <label>
              Nom
              <input value={saisie.nom} onChange={(e) => setSaisie({ ...saisie, nom: e.target.value })} />
            </label>
            <label>
              Prénom
              <input value={saisie.prenom} onChange={(e) => setSaisie({ ...saisie, prenom: e.target.value })} />
            </label>
            <label>
              Date de naissance (facultative)
              <input type="date" value={saisie.ddn} onChange={(e) => setSaisie({ ...saisie, ddn: e.target.value })} />
            </label>
          </div>
          <button type="button" className="pb-btn primary" onClick={creer}>
            Créer le dossier du conjoint
          </button>
          {erreur ? <p className="rx-erreur">{erreur}</p> : null}
          <p className="ana-hint">Champs copiés s&apos;ils sont remplis : {CHAMPS_HOMME.join(", ")}.</p>
        </>
      )}
    </AnaCard>
  );
}
