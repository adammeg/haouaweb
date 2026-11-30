"use client";

import { useMemo, useState } from "react";
import { FACTEURS_HPP_ANTENATAUX, FACTEURS_HPP_TRAVAIL, HPP_DEFAULT, calcHPP, type HPPInput } from "@/lib/scores/hpp";
import { ScoreCriterion, ScoreShell } from "./score-shell";

export function HPPScore() {
  const [input, setInput] = useState<HPPInput>(HPP_DEFAULT);
  const result = useMemo(() => calcHPP(input), [input]);

  const basculer = (id: string) =>
    setInput((s) => ({ ...s, facteurs: s.facteurs.includes(id) ? s.facteurs.filter((x) => x !== id) : [...s.facteurs, id] }));

  const liste = (facteurs: readonly { id: string; libelle: string }[]) =>
    facteurs.map((f) => (
      <label key={f.id} className="flex items-center gap-2 text-sm">
        <input type="checkbox" checked={input.facteurs.includes(f.id)} onChange={() => basculer(f.id)} />
        {f.libelle}
      </label>
    ));

  return (
    <ScoreShell sourceId="hpp"
      title="🩸 Risque HPP"
      tag="NICE NG235"
      description="Facteurs de risque d'hémorragie du post-partum selon NICE NG235 (2026) : liste sans niveaux de risque."
      result={result}
      resultIdSuffix="hpp"
    >
      <ScoreCriterion label="Avant le travail (1.10.29)">{liste(FACTEURS_HPP_ANTENATAUX)}</ScoreCriterion>
      <ScoreCriterion label="Pendant le travail (1.10.30)">{liste(FACTEURS_HPP_TRAVAIL)}</ScoreCriterion>
      <ScoreCriterion label="Traitement (1.10.31)">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={input.isrs} onChange={(e) => setInput((s) => ({ ...s, isrs: e.target.checked }))} />
          ISRS ou IRSNa le mois précédant la naissance
        </label>
      </ScoreCriterion>
    </ScoreShell>
  );
}
