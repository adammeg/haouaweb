"use client";

import { useMemo, useState } from "react";
import {
  calcCTG,
  CTG_DEFAULT,
  type CTGInput,
  type CtgAccel,
  type CtgDecel,
  type CtgVaria,
} from "@/lib/scores/ctg";
import {
  calcCtgNice,
  CTG_NICE_DEFAULT,
  LIBELLES_NICE,
  type CtgNiceContractions,
  type CtgNiceDecel,
  type CtgNiceInput,
  type CtgNiceVariabilite,
} from "@/lib/scores/ctg-nice";
import { ScoreCriterion, ScoreInput, ScoreShell } from "./score-shell";

const SELECT_CLS =
  "w-full rounded-lg border border-[var(--border)] bg-white px-2.5 py-1.5 text-sm text-[var(--ink)] outline-none focus:border-[var(--teal)] sm:w-auto sm:min-w-[200px]";

type Referentiel = "figo" | "nice";

/** Choix du référentiel par le médecin (décision du 30/11/2026) : FIGO 2015 (hors RAG) ou NICE NG229 (dans le RAG). */
function ChoixReferentiel({ value, onChange }: { value: Referentiel; onChange: (v: Referentiel) => void }) {
  return (
    <ScoreCriterion label="Référentiel">
      <select className={SELECT_CLS} value={value} onChange={(e) => onChange(e.target.value as Referentiel)}>
        <option value="figo">FIGO 2015</option>
        <option value="nice">NICE NG229 (2026)</option>
      </select>
    </ScoreCriterion>
  );
}

export function CTGScore() {
  const [ref, setRef] = useState<Referentiel>("figo");
  return ref === "figo" ? <CtgFigo onRef={setRef} /> : <CtgNice onRef={setRef} />;
}

function CtgFigo({ onRef }: { onRef: (v: Referentiel) => void }) {
  const [input, setInput] = useState<CTGInput>(CTG_DEFAULT);
  const result = useMemo(() => calcCTG(input), [input]);

  function patch<K extends keyof CTGInput>(k: K, v: CTGInput[K]) {
    setInput((s) => ({ ...s, [k]: v }));
  }

  return (
    <ScoreShell sourceId="ctg_figo"
      title="CTG — FIGO 2015"
      tag="Monitoring fœtal"
      description="Classification cardiotocographique intrapartum."
      result={result}
    >
      <ChoixReferentiel value="figo" onChange={onRef} />
      <ScoreCriterion label="Rythme de base (bpm)">
        <ScoreInput value={input.fcf} onChange={(v) => patch("fcf", v)} min={0} max={220} />
      </ScoreCriterion>
      <ScoreCriterion label="Variabilité">
        <select
          className={SELECT_CLS}
          value={input.varia}
          onChange={(e) => patch("varia", e.target.value as CtgVaria)}
        >
          <option value="5_25">5–25 bpm (normale)</option>
          <option value="lt5">&lt; 5 bpm (réduite)</option>
          <option value="gt25">&gt; 25 bpm (augmentée)</option>
          <option value="sinusoidal">Sinusoïdal</option>
        </select>
      </ScoreCriterion>
      {input.varia !== "5_25" ? (
        <ScoreCriterion label="Durée de l'anomalie de variabilité (min)">
          <ScoreInput
            value={input.dureeVariaLt5}
            onChange={(v) => patch("dureeVariaLt5", v)}
            min={0}
            max={120}
          />
        </ScoreCriterion>
      ) : null}
      <ScoreCriterion label="Accélérations">
        <select
          className={SELECT_CLS}
          value={input.accel}
          onChange={(e) => patch("accel", e.target.value as CtgAccel)}
        >
          <option value="presentes">Présentes</option>
          <option value="absentes">Absentes</option>
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Décélérations">
        <select
          className={SELECT_CLS}
          value={input.decel}
          onChange={(e) => patch("decel", e.target.value as CtgDecel)}
        >
          <option value="aucune">Aucune</option>
          <option value="non_repetees">Non répétées</option>
          <option value="repetees">Répétées (&gt; 50 % des contractions), ni tardives ni prolongées</option>
          <option value="tardives_prolongees">Tardives ou prolongées répétées</option>
          <option value="prolongee_unique">Une décélération prolongée</option>
        </select>
      </ScoreCriterion>
      {input.decel === "tardives_prolongees" || input.decel === "prolongee_unique" ? (
        <ScoreCriterion label={input.decel === "prolongee_unique" ? "Durée de la décélération (min)" : "Durée des décélérations répétées (min)"}>
          <ScoreInput value={input.dureeDecel} onChange={(v) => patch("dureeDecel", v)} min={0} max={180} />
        </ScoreCriterion>
      ) : null}
      {input.decel !== "aucune" ? (
        <ScoreCriterion label="Variabilité réduite > 3 min pendant les décélérations">
          <input type="checkbox" checked={input.variaReduiteDecel} onChange={(e) => patch("variaReduiteDecel", e.target.checked)} />
        </ScoreCriterion>
      ) : null}
    </ScoreShell>
  );
}

function CtgNice({ onRef }: { onRef: (v: Referentiel) => void }) {
  const [input, setInput] = useState<CtgNiceInput>(CTG_NICE_DEFAULT);
  const result = useMemo(() => calcCtgNice(input), [input]);

  function patch<K extends keyof CtgNiceInput>(k: K, v: CtgNiceInput[K]) {
    setInput((s) => ({ ...s, [k]: v }));
  }

  return (
    <ScoreShell sourceId="ctg_nice"
      title="CTG — NICE NG229"
      tag="Monitoring fœtal"
      description="Catégorisation cardiotocographique intrapartum : 4 caractéristiques blanches, orange ou rouges."
      result={result}
    >
      <ChoixReferentiel value="nice" onChange={onRef} />
      <ScoreCriterion label="Contractions">
        <select className={SELECT_CLS} value={input.contractions} onChange={(e) => patch("contractions", e.target.value as CtgNiceContractions)}>
          {Object.entries(LIBELLES_NICE.contractions).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Rythme de base (bpm)">
        <ScoreInput value={input.rythme} onChange={(v) => patch("rythme", v)} min={0} max={220} />
      </ScoreCriterion>
      <ScoreCriterion label="Rythme de base">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={input.hausse20} onChange={(e) => patch("hausse20", e.target.checked)} />
          Hausse ≥ 20 bpm depuis le début du travail ou la dernière revue
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={input.indetermine} onChange={(e) => patch("indetermine", e.target.checked)} />
          Impossible à déterminer
        </label>
      </ScoreCriterion>
      <ScoreCriterion label="Variabilité">
        <select className={SELECT_CLS} value={input.variabilite} onChange={(e) => patch("variabilite", e.target.value as CtgNiceVariabilite)}>
          {Object.entries(LIBELLES_NICE.variabilite).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Décélérations">
        <select className={SELECT_CLS} value={input.decelerations} onChange={(e) => patch("decelerations", e.target.value as CtgNiceDecel)}>
          {Object.entries(LIBELLES_NICE.decelerations).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
      </ScoreCriterion>
      <ScoreCriterion label="Contexte">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={input.facteursRisque} onChange={(e) => patch("facteursRisque", e.target.checked)} />
          Facteurs de risque intrapartum (travail lent, sepsis, méconium)
        </label>
      </ScoreCriterion>
    </ScoreShell>
  );
}
