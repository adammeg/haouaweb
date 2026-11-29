"use client";

import { useMemo, useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { patientAgeYears } from "@/lib/patient-utils";
import { CATEGORIES_MEC, groupesMec, ligneMec, METHODES, suggestionsMec, syntheseMec } from "@/lib/workflow/contraception";

const classe = (r: number) => (r >= 9 ? "na" : r >= 4 ? "c4" : r >= 3 ? "c3" : r >= 2 ? "c2" : r >= 1 ? "c1" : "vide");

/**
 * Recevabilité contraceptive (OMS MEC 2025). Les situations cochées restent à l'écran (aucune donnée du dossier n'est
 * modifiée) ; les suggestions tirées du dossier peuvent être décochées.
 */
export function GynContraceptionCard({ draft }: { draft: PatientSnapshot }) {
  const age = patientAgeYears(draft.ddn);
  const suggestions = useMemo(() => suggestionsMec(draft, age), [draft, age]);
  const [choisis, setChoisis] = useState<string[]>([]);
  const [ecartes, setEcartes] = useState<string[]>([]);
  const [mode, setMode] = useState<"I" | "C">("I");
  const [filtre, setFiltre] = useState("");

  const actifs = [...new Set([...suggestions.map((s) => s.code).filter((c) => !ecartes.includes(c)), ...choisis])];
  const synthese = syntheseMec(actifs, age, mode);
  const basculer = (code: string) => {
    if (suggestions.some((s) => s.code === code)) {
      setEcartes((e) => (e.includes(code) ? e.filter((x) => x !== code) : [...e, code]));
      setChoisis((c) => c.filter((x) => x !== code));
    } else setChoisis((c) => (c.includes(code) ? c.filter((x) => x !== code) : [...c, code]));
  };
  const f = filtre.trim().toLowerCase();
  const groupes = groupesMec()
    .map((g) => ({ ...g, lignes: g.lignes.filter((l) => !f || `${g.groupe} ${l.libelle}`.toLowerCase().includes(f)) }))
    .filter((g) => g.lignes.length);

  return (
    <>
      <AnaCard title="💊 Recevabilité contraceptive (OMS MEC 2025)" ar="موانع منع الحمل">
        <div className="mec-mode" role="group" aria-label="Initiation ou poursuite">
          <button type="button" className="pb-btn" aria-pressed={mode === "I"} onClick={() => setMode("I")}>Initiation</button>
          <button type="button" className="pb-btn" aria-pressed={mode === "C"} onClick={() => setMode("C")}>Poursuite</button>
        </div>
        {actifs.length === 0 && age == null ? (
          <p className="ana-hint">Cochez les situations de la patiente ci-dessous ; la date de naissance permet d&apos;ajouter la catégorie liée à l&apos;âge.</p>
        ) : null}
        <table className="mec-table">
          <thead>
            <tr>
              <th scope="col">Méthode</th>
              <th scope="col">Catégorie</th>
              <th scope="col">Situation déterminante</th>
            </tr>
          </thead>
          <tbody>
            {synthese.map((s) => {
              const m = METHODES.find((x) => x.id === s.methode)!;
              return (
                <tr key={s.methode}>
                  <th scope="row">{m.libelle}</th>
                  <td>
                    <span className={`mec-cat ${classe(s.rang)}`}>{s.valeur || "—"}</span>
                  </td>
                  <td className="bio-meta">{s.raisons.map((r) => r.libelle).join(" ; ") || "Aucune situation cochée"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="score-source absente">
          {CATEGORIES_MEC.map((c) => `${c.cat} : ${c.libelle}`).join(". ")}. NA : non applicable. « a » : précision dans la table de
          la méthode ; « 3/4 » : selon la situation ; « † » : voir la table COC (efficacité réduite).
          <span className="score-source-note">Source : OMS, Medical eligibility criteria for contraceptive use, 6e édition 2025, tableau récapitulatif (section 5.12).</span>
        </p>
      </AnaCard>
      <AnaCard title="🩺 Situations de la patiente" ar="الحالات">
        {suggestions.length ? (
          <div className="bio-attendue">
            <h4>D&apos;après le dossier</h4>
            <ul>
              {suggestions.map((s) => (
                <li key={s.code}>
                  <label>
                    <input type="checkbox" checked={!ecartes.includes(s.code)} onChange={() => basculer(s.code)} /> {ligneMec(s.code)?.groupe} :{" "}
                    {ligneMec(s.code)?.libelle} <span className="bio-meta">({s.motif})</span>
                  </label>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        <input
          type="search"
          className="mec-filtre"
          placeholder="Rechercher une situation (migraine, TVP, lupus…)"
          value={filtre}
          onChange={(e) => setFiltre(e.target.value)}
          aria-label="Rechercher une situation"
        />
        <div className="mec-groupes">
          {groupes.map((g) => (
            <details key={g.groupe} open={!!f || g.lignes.some((l) => actifs.includes(l.code))}>
              <summary>{g.groupe}</summary>
              {g.lignes.map((l) => (
                <label key={l.code} className="mec-ligne">
                  <input type="checkbox" checked={actifs.includes(l.code)} onChange={() => basculer(l.code)} /> {l.libelle}
                </label>
              ))}
            </details>
          ))}
        </div>
      </AnaCard>
    </>
  );
}
