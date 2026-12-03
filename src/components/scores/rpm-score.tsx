"use client";

import { useMemo, useState } from "react";
import {
  calcRPM,
  RPM_DEFAULT,
  type RPMInput,
  type RpmLa,
  type RpmSpeculum,
  type RpmTest,
} from "@/lib/scores/rpm";
import { ScoreCriterion, ScoreInput, ScoreShell } from "./score-shell";
import { ReprisDuDossier, useValeursDossier } from "./contexte-dossier";

const SELECT_CLS =
  "w-full rounded-lg border border-[var(--border)] bg-white px-2.5 py-1.5 text-sm text-[var(--ink)] outline-none focus:border-[var(--teal)] sm:w-auto sm:min-w-[180px]";

export function RPMScore() {
  const dossier = useValeursDossier();
  const [repris] = useState(() => (dossier?.enceinte && dossier.sa ? ["terme (SA révolues)"] : []));
  const [input, setInput] = useState<RPMInput>(() => ({
    ...RPM_DEFAULT,
    ...(dossier?.enceinte && dossier.sa ? { sa: dossier.sa } : {}),
  }));
  const result = useMemo(() => calcRPM(input), [input]);

  function patch<K extends keyof RPMInput>(k: K, v: RPMInput[K]) {
    setInput((s) => ({ ...s, [k]: v }));
  }

  return (
    <ScoreShell sourceId="rpm"
      title="RPM"
      tag="NICE NG25 · CNGOF 2018"
      description="Rupture prématurée des membranes — conduite selon terme."
      result={result}
    >
      <ReprisDuDossier champs={repris} />
      <ScoreCriterion label="Âge gestationnel (SA)">
        <ScoreInput value={input.sa} onChange={(v) => patch("sa", v)} min={0} max={42} />
      </ScoreCriterion>
      <ScoreCriterion label="Écoulement de liquide au spéculum">
        <select
          className={SELECT_CLS}
          value={input.speculum}
          onChange={(e) => patch("speculum", e.target.value as RpmSpeculum)}
        >
          <option value="nonfait">Examen non fait</option>
          <option value="vu">Liquide vu</option>
          <option value="nonvu">Pas de liquide vu</option>
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Test IGFBP-1 ou PAMG-1">
        <select
          className={SELECT_CLS}
          value={input.testBio}
          onChange={(e) => patch("testBio", e.target.value as RpmTest)}
        >
          <option value="nonfait">Non fait</option>
          <option value="positif">Positif</option>
          <option value="negatif">Négatif</option>
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Liquide amniotique (échographie)">
        <select
          className={SELECT_CLS}
          value={input.la}
          onChange={(e) => patch("la", e.target.value as RpmLa)}
        >
          <option value="absent">Non évalué</option>
          <option value="normal">Normal</option>
          <option value="oligo">Oligoamnios</option>
          <option value="anhydr">Anhydramnios</option>
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Température (°C)">
        <ScoreInput value={input.temp} onChange={(v) => patch("temp", v)} min={35} max={42} step={0.1} />
      </ScoreCriterion>
      <ScoreCriterion label="Signes d'infection">
        <div className="flex flex-col gap-1.5 text-sm">
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={input.tachyFetal}
              onChange={(e) => patch("tachyFetal", e.target.checked)}
            />
            Tachycardie fœtale
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={input.hyperleucocytose}
              onChange={(e) => patch("hyperleucocytose", e.target.checked)}
            />
            Hyperleucocytose maternelle
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={input.liquidePurulent}
              onChange={(e) => patch("liquidePurulent", e.target.checked)}
            />
            Liquide purulent
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={input.crpElevee}
              onChange={(e) => patch("crpElevee", e.target.checked)}
            />
            CRP élevée
          </label>
        </div>
      </ScoreCriterion>
    </ScoreShell>
  );
}
