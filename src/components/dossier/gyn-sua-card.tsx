"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { ExamsCard } from "@/components/dossier/exams-card";
import { patientAgeYears } from "@/lib/patient-utils";
import {
  CYCLE_OVULATOIRE,
  ecartCycleNormalMax,
  orientationPalm,
  PALM_COEIN,
  PALM_RETENUES,
  palmRetenues,
  retenirPalm,
  RCOG_GTG62_MARQUEURS,
  rappelMarqueursGerminaux,
  reperesBilanSua,
} from "@/lib/workflow/saignements";

/** Saignements utérins anormaux : PALM-COEIN (FIGO 2018), hystéroscopie et biopsie datées, repères NICE NG88. */
export function GynSuaCard({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const age = patientAgeYears(draft.ddn);
  const ecartMax = ecartCycleNormalMax(age);
  const cycle = Number(draft.g_cycle);
  const orientation = orientationPalm(draft);
  const retenues = palmRetenues(draft);
  const suggerees = new Set(orientation.map((o) => o.code));
  const basculerPalm = (code: string) => {
    if (!retenues) return;
    const patch = retenirPalm(draft, retenues.includes(code) ? retenues.filter((c) => c !== code) : [...retenues, code]);
    if (patch) patchDraft(patch);
  };

  return (
    <>
      <AnaCard title="🩸 Classification PALM-COEIN (FIGO 2018)" ar="تصنيف النزيف">
        <p className="ana-hint">
          SUA chronique : saignement du corps utérin anormal en durée, volume, fréquence ou régularité, présent la majeure
          partie des 6 derniers mois. SUA aigu : épisode abondant justifiant une intervention immédiate selon le clinicien.
        </p>
        <div className="bio-attendue">
          <h4>Orientation d&apos;après les examens datés</h4>
          {orientation.length ? (
            <ul>
              {orientation.map((o) => (
                <li key={o.code}>
                  <strong>AUB-{o.code}</strong> : {o.libelle}
                  <span className="bio-meta"> {o.constat} (examen du {o.examen})</span>
                  <span className="bio-source">FIGO 2018, {o.ragId.replace("FIGO-AUB-2018-", "")}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="ana-hint">
              Aucune cause structurelle relevée : renseignez le type FIGO du myome à l&apos;écho pelvienne, ou une hystéroscopie
              avec biopsie ci-dessous.
            </p>
          )}
          <p className="bio-meta">
            Structurelles (PALM) : {PALM_COEIN.filter((c) => c.structurelle).map((c) => `${c.code} ${c.libelle.toLowerCase()}`).join(", ")}.
            Non structurelles : {PALM_COEIN.filter((c) => !c.structurelle).map((c) => `${c.code} ${c.libelle.toLowerCase()}`).join(", ")}.
            Plusieurs catégories peuvent coexister ; la conclusion reste celle du médecin.
          </p>
        </div>
        <div className="bio-attendue">
          <h4>Catégories retenues pour cet épisode</h4>
          {retenues ? (
            <div className="palm-retenues">
              {PALM_RETENUES.map((c) => (
                <label key={c.code} className="mec-ligne">
                  <input type="checkbox" checked={retenues.includes(c.code)} onChange={() => basculerPalm(c.code)} /> AUB-{c.code} : {c.libelle}
                  {suggerees.has(c.code) ? <span className="bio-meta"> (suggérée par les examens)</span> : null}
                </label>
              ))}
            </div>
          ) : (
            <p className="ana-hint">Ouvrez l&apos;épisode « Saignements anormaux » dans l&apos;onglet Motif pour y enregistrer les catégories retenues.</p>
          )}
        </div>
        <p className="score-source absente">
          Régularité : écart normal entre le cycle le plus court et le plus long
          {ecartMax != null ? ` à ${age} ans : ≤ ${ecartMax} jours` : " : défini de 18 à 45 ans seulement"}.
          {Number.isFinite(cycle) && cycle > 0
            ? ` Cycle de ${cycle} jours : ${cycle >= CYCLE_OVULATOIRE.min && cycle <= CYCLE_OVULATOIRE.max ? "dans" : "hors de"} l'intervalle de 24 à 38 jours, habituellement (pas toujours) ovulatoire.`
            : ""}
          <span className="score-source-note">Source : FIGO 2018 (Munro), System 1.</span>
        </p>
      </AnaCard>
      <ExamsCard
        draft={draft}
        patchDraft={patchDraft}
        kind="echo"
        panels={["hysteroscopie"]}
        title="🔎 Hystéroscopie et biopsie d'endomètre"
        addLabel="+ Hystéroscopie"
        sub="Chaque examen garde sa date : constat d'hystéroscopie et histologie de la biopsie."
      />
      <AnaCard title="🧭 Repères du bilan (NICE NG88)" ar="الفحوصات">
        <div className="bio-attendue">
        <ul>
          {reperesBilanSua(draft).map((r) => (
            <li key={r.ragId}>
              {r.pertinent ? <strong>{r.texte}</strong> : r.texte}
              {r.pertinent ? <span className="bio-meta"> (élément du dossier concordant)</span> : null}
              <span className="bio-source">
                NICE NG88, {r.ragId.replace("NICE-NG88-2026-", "")} : {r.force}
              </span>
            </li>
          ))}
        </ul>
        </div>
      </AnaCard>
    </>
  );
}

/** Rappel RCOG GTG 62 sous l'écho pelvienne : LDH, AFP, hCG avant 40 ans si masse ovarienne complexe. */
export function GynMarqueursRappel({ draft }: { draft: PatientSnapshot }) {
  const r = rappelMarqueursGerminaux(draft, patientAgeYears(draft.ddn));
  if (!r) return null;
  return (
    <p className="score-source ecart">
      Masse annexielle à l&apos;écho du {r.echo}, patiente de moins de 40 ans : si la masse est complexe, doser LDH, AFP et hCG
      (possibilité de tumeur germinale). Dernier dosage :{" "}
      {r.dosages.map((x) => `${x.label} ${x.date ?? "aucun"}`).join(", ")}.
      <span className="score-source-note">Source : RCOG GTG 62 (2011), recommandation 2, {RCOG_GTG62_MARQUEURS.force}.</span>
    </p>
  );
}
