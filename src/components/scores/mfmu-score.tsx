"use client";

import { useMemo, useState } from "react";
import { MFMU_DEFAULT, calcMFMU, type MFMUInput } from "@/lib/scores";
import {
  ScoreCriterion,
  ScoreInput,
  ScoreSelect,
  ScoreShell,
} from "./score-shell";
import { ReprisDuDossier, useValeursDossier } from "./contexte-dossier";

const ETHNIE_OPTS = [
  { value: 0, label: "Autre" },
  { value: 1, label: "Afro-américaine" },
  { value: 2, label: "Hispanique" },
] as const;

const AVB_OPTS = [
  { value: 0, label: "Aucun AVB antérieur" },
  { value: 1, label: "AVB avant césarienne" },
  { value: 2, label: "AVB après césarienne" },
] as const;

const INDICATION_OPTS = [
  { value: 0, label: "Autre indication" },
  { value: 1, label: "Arrêt de dilatation ou de descente (récurrente)" },
] as const;

function ethnieFromIdx(i: number): MFMUInput["ethnie"] {
  if (i === 1) return "noire";
  if (i === 2) return "hispanique";
  return "autre";
}
function ethnieIdx(e: MFMUInput["ethnie"]): number {
  return e === "noire" ? 1 : e === "hispanique" ? 2 : 0;
}
function avbFromIdx(i: number): MFMUInput["avb"] {
  if (i === 1) return "avant";
  if (i === 2) return "apres";
  return "non";
}
function avbIdx(v: MFMUInput["avb"]): number {
  return v === "avant" ? 1 : v === "apres" ? 2 : 0;
}
function indFromIdx(i: number): MFMUInput["indication"] {
  return i === 1 ? "dfcp" : "autre";
}
function indIdx(v: MFMUInput["indication"]): number {
  return v === "dfcp" ? 1 : 0;
}

export function MFMUScore() {
  const dossier = useValeursDossier();
  const [repris] = useState(() => {
    const champs: string[] = [];
    if (dossier?.age != null) champs.push("âge");
    if (dossier?.imc != null) champs.push(dossier.imcDebutGrossesse ? "IMC de début de grossesse" : "IMC");
    return champs;
  });
  const [input, setInput] = useState<MFMUInput>(() => ({
    ...MFMU_DEFAULT,
    ...(dossier?.age != null ? { age: dossier.age } : {}),
    ...(dossier?.imc != null ? { imc: dossier.imc } : {}),
  }));
  const result = useMemo(() => calcMFMU(input), [input]);

  function patch<K extends keyof MFMUInput>(key: K, val: MFMUInput[K]) {
    setInput((s) => ({ ...s, [key]: val }));
  }

  return (
    <ScoreShell sourceId="mfmu"
      title="Score AVAC — MFMU"
      tag="Pronostic AVB"
      description="Probabilité de succès d'une tentative de voie basse après césarienne (MFMU, Grobman 2007). Variables de la première consultation prénatale."
      result={result}
      resultIdSuffix="mfmu"
    >
      <ReprisDuDossier champs={repris} note={repris.includes("IMC") ? "Vérifiez qu'il s'agit bien de l'IMC de début de grossesse." : undefined} />
      <ScoreCriterion label="Âge maternel">
        <ScoreInput
          value={input.age}
          onChange={(v) => patch("age", v)}
          min={0}
          max={55}
        />
      </ScoreCriterion>
      <ScoreCriterion label="IMC en début de grossesse">
        <ScoreInput
          value={input.imc}
          onChange={(v) => patch("imc", v)}
          min={0}
          max={60}
          step="0.1"
        />
      </ScoreCriterion>
      <ScoreCriterion label="Origine (variable du modèle 2007)">
        <ScoreSelect
          value={ethnieIdx(input.ethnie)}
          onChange={(v) => patch("ethnie", ethnieFromIdx(v))}
          options={ETHNIE_OPTS.map((o) => ({ value: o.value, label: o.label }))}
        />
      </ScoreCriterion>
      <ScoreCriterion label="Antécédent d'AVB">
        <ScoreSelect
          value={avbIdx(input.avb)}
          onChange={(v) => patch("avb", avbFromIdx(v))}
          options={AVB_OPTS.map((o) => ({ value: o.value, label: o.label }))}
        />
      </ScoreCriterion>
      <ScoreCriterion label="Indication précédente césarienne">
        <ScoreSelect
          value={indIdx(input.indication)}
          onChange={(v) => patch("indication", indFromIdx(v))}
          options={INDICATION_OPTS.map((o) => ({ value: o.value, label: o.label }))}
        />
      </ScoreCriterion>
    </ScoreShell>
  );
}
