"use client";

import { useMemo, useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { profileFromSnapshot } from "@/lib/assist";
import { scoresOrdonnes } from "@/lib/scores/ordre-dossier";
import { SCORE_TABS } from "./score-tabs";
import { NavScores } from "./scores-client";
import { ContexteScoresDossier, valeursDepuisProfil } from "./contexte-dossier";

/**
 * Scores dans le dossier (audit UX du 02/12/2026, lot 2) : rangés par domaine, celui du parcours en tête, et ouverts
 * sur le premier score pertinent ; les calculateurs reprennent âge, IMC et terme du dossier (modifiables).
 */
export function DossierScoresTab({ draft }: { draft: PatientSnapshot }) {
  const profil = useMemo(() => profileFromSnapshot(draft), [draft]);
  const groupes = useMemo(
    () =>
      scoresOrdonnes(SCORE_TABS, {
        specialite: draft.specialite,
        enceinte: !!profil.is_pregnant,
        postMenopause: !!profil.is_postmenopause,
        cesariennes: profil.previous_cs,
        parite: profil.parity,
      }),
    // Ordre calculé à l'ouverture du dossier : il ne bouge pas pendant la saisie.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [draft.id],
  );
  const valeurs = useMemo(() => valeursDepuisProfil(profil), [profil]);
  const [active, setActive] = useState<string>(() => groupes[0]?.items[0]?.id ?? SCORE_TABS[0]!.id);
  const tab = SCORE_TABS.find((t) => t.id === active) ?? SCORE_TABS[0]!;

  return (
    <div className="space-y-4">
      <NavScores label="Scores cliniques du dossier" groupes={groupes} active={active} onSelect={setActive} />
      <ContexteScoresDossier valeurs={valeurs}>
        {/* Clé : les valeurs reprises sont relues quand on change de score ou de dossier. */}
        <div key={`${draft.id}:${tab.id}`}>{tab.render()}</div>
      </ContexteScoresDossier>
    </div>
  );
}
