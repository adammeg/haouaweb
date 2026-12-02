"use client";

import { useEffect, useMemo, useState } from "react";
import type { AssistProfile, AssistRunResult } from "@/lib/assist/types";
import { construirePresentation } from "@/lib/assist/presentation";
import { allerA, Vide } from "./primitives";
import { SelecteurMode, useModeAssist } from "./mode-switch";
import { useExtraits } from "./references";
import { VueClinique } from "./vue-clinique";
import { VueAcademique } from "./vue-academique";

const SANS_ANALYSE = { chargement: false, erreur: null };

/**
 * Scores locaux de Hawae Assist dans les deux modes, sans analyse IA (page Assist, tiroir du dossier). Mêmes vues que
 * l'onglet Hawae du dossier ; le résultat du moteur est reçu tel quel.
 */
export function PosteScores({ profil, result, vide }: { profil: AssistProfile | null; result: AssistRunResult | null; vide: string }) {
  const [mode, changerMode] = useModeAssist();
  const p = useMemo(() => construirePresentation({ profil, scores: result }), [profil, result]);
  const refs = useExtraits(p.citationIds, mode === "academique");
  const [cible, setCible] = useState<string | null>(null);
  useEffect(() => {
    if (!cible || mode !== "academique") return;
    const id = requestAnimationFrame(() => allerA(cible));
    setCible(null);
    return () => cancelAnimationFrame(id);
  }, [cible, mode]);

  if (!result) return <Vide>{vide}</Vide>;
  return (
    <div className="ap">
      <div className="ap-head">
        <p className="ap-note" style={{ margin: 0 }}>Scores calculés localement à partir du dossier.</p>
        <SelecteurMode mode={mode} onChange={changerMode} />
      </div>
      {mode === "clinique" ? (
        <VueClinique
          p={p}
          analyse={SANS_ANALYSE}
          onRaisonnement={() => {
            setCible("ap-a-risque");
            changerMode("academique");
          }}
        />
      ) : (
        <VueAcademique p={p} analyse={SANS_ANALYSE} refs={refs} />
      )}
    </div>
  );
}
