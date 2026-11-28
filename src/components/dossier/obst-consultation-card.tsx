"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { Field, SelectInput, TextInput } from "@/components/dossier/form-primitives";
import { AnaCard, PillGroup, SectionDivider } from "@/components/dossier/anamnese-shared";
import { O_PRES } from "@/lib/dossier/anamnese-config";
import { CHAMP_PAR_ID, verifierSaisie } from "@/lib/workflow/champs";
import { EXAMEN_NORMAL, NON_FAIT, verifierTa, type Cle } from "@/lib/workflow/consultation-obst";
import { termeA } from "@/lib/workflow/terme";
import type { EtatValeur } from "@/lib/workflow/types";

type Props = {
  draft: PatientSnapshot;
  onField: (p: Record<string, string | undefined>) => void;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
};


function Controle({ message, correction, onCorriger }: { message: string; correction?: string; onCorriger: (v: string) => void }) {
  return (
    <p className="saisie-alerte" role="alert">
      {message}{" "}
      {correction ? (
        <button type="button" className="pb-btn" onClick={() => onCorriger(correction)}>
          Corriger en {correction}
        </button>
      ) : null}
    </p>
  );
}

export function ObstConsultationCard({ draft, onField, patchDraft }: Props) {
  const [info, setInfo] = useState<string | null>(null);
  const etats = draft.etatsChamps ?? {};
  const patch = (k: Cle, v: string) => onField({ [k]: v });
  const terme = draft.o_terme_obst ? termeA(draft.o_terme_obst.dateOrigineSA, new Date().toISOString()) : null;

  const setEtat = (id: string, cle: Cle, etat: EtatValeur | null) => {
    const next = { ...etats };
    if (etat) next[id] = etat;
    else delete next[id];
    patchDraft({ etatsChamps: next, ...(etat ? { [cle]: "" } : {}) });
  };
  const nonFait = (id: string, cle: Cle) => (
    <button
      type="button"
      className={`etat-toggle${etats[id] === "non_fait" ? " on" : ""}`}
      aria-pressed={etats[id] === "non_fait"}
      onClick={() => setEtat(id, cle, etats[id] === "non_fait" ? null : "non_fait")}
    >
      Non fait
    </button>
  );
  const saisir = (id: string, cle: Cle, v: string) => {
    if (etats[id]) setEtat(id, cle, null);
    patch(cle, v);
  };

  const ta = draft.o_ta?.trim() ? verifierTa(draft.o_ta) : { ok: true as const };
  const num = (id: string, v?: string) => (v?.trim() ? verifierSaisie(CHAMP_PAR_ID.get(id)!, v) : { ok: true as const });
  const poids = num("poids_kg", draft.o_poids);
  const hu = num("hauteur_uterine_cm", draft.o_hu);

  return (
    <AnaCard title="📊 Consultation prénatale" ar="الفحص الدوري">
      <div className="consult-head">
        <span>{terme ? <strong>{terme.libelle}</strong> : "Terme non renseigné (onglet Grossesse)"}</span>
        <button
          type="button"
          className="pb-btn primary"
          onClick={() => {
            onField(EXAMEN_NORMAL as Record<string, string>);
            setInfo("Examen normal appliqué : corrigez uniquement ce qui est anormal. TA, poids, HU et bandelette restent à saisir.");
          }}
        >
          Examen normal
        </button>
      </div>
      {info ? (
        <p className="exam-import-status ok" role="status">
          {info}
        </p>
      ) : null}

      <div className="dossier-form-grid triple">
        <Field label="TA (mmHg)">
          <div className="champ-etat">
            <TextInput value={draft.o_ta} placeholder="120/80" onChange={(v) => saisir("ta_systolique", "o_ta", v)} />
            {nonFait("ta_systolique", "o_ta")}
          </div>
          {!ta.ok ? <Controle message={ta.message} correction={ta.correction} onCorriger={(v) => patch("o_ta", v)} /> : null}
        </Field>
        <Field label="Poids (kg)">
          <div className="champ-etat">
            <TextInput type="number" value={draft.o_poids} onChange={(v) => saisir("poids_kg", "o_poids", v)} />
            {nonFait("poids_kg", "o_poids")}
          </div>
          {!poids.ok ? <Controle message={poids.message} onCorriger={() => {}} /> : null}
        </Field>
        <Field label="HU (cm)">
          <div className="champ-etat">
            <TextInput type="number" value={draft.o_hu} onChange={(v) => saisir("hauteur_uterine_cm", "o_hu", v)} />
            {nonFait("hauteur_uterine_cm", "o_hu")}
          </div>
          {!hu.ok ? <Controle message={hu.message} onCorriger={() => {}} /> : null}
        </Field>
        <Field label="Prise de poids totale (kg)">
          <TextInput type="number" value={draft.o_pdstot} onChange={(v) => patch("o_pdstot", v)} />
        </Field>
        <Field label="Présentation">
          <SelectInput value={draft.o_pres} onChange={(v) => patch("o_pres", v)} options={O_PRES} />
        </Field>
        <Field label="BCF">
          <PillGroup name="o-bcf" value={draft.o_bcf} options={CHAMP_PAR_ID.get("bcf")!.options!} onChange={(v) => patch("o_bcf", v)} />
        </Field>
        <Field label="MAF">
          <PillGroup name="o-maf" value={draft.o_maf} options={CHAMP_PAR_ID.get("maf")!.options!} onChange={(v) => patch("o_maf", v)} />
        </Field>
        <Field label="Contractions">
          <PillGroup name="o-cu" value={draft.o_cu} options={CHAMP_PAR_ID.get("contractions")!.options!} onChange={(v) => patch("o_cu", v)} />
        </Field>
        <Field label="Œdèmes">
          <PillGroup name="o-oed" value={draft.o_oed} options={CHAMP_PAR_ID.get("oedemes")!.options!} onChange={(v) => patch("o_oed", v)} />
        </Field>
      </div>

      <SectionDivider>Signes d&apos;alarme de pré-éclampsie</SectionDivider>
      <div className="dossier-form-grid triple">
        <Field label="Bandelette : protéines">
          <div className="champ-etat">
            <SelectInput
              value={draft.o_bandelette}
              onChange={(v) => saisir("proteinurie_bandelette", "o_bandelette", v)}
              options={CHAMP_PAR_ID.get("proteinurie_bandelette")!.options!}
            />
            {nonFait("proteinurie_bandelette", "o_bandelette")}
          </div>
        </Field>
        {(
          [
            ["Céphalées / troubles visuels", "o_cephalees"],
            ["Douleur épigastrique", "o_epigastre"],
            ["Douleur thoracique ou dyspnée", "o_thorax_dyspnee"],
            ["Saignement vaginal avec douleur abdominale", "o_saignement_douleur"],
          ] as [string, Cle][]
        ).map(([label, cle]) => (
          <Field key={cle} label={label}>
            <PillGroup
              name={cle}
              value={draft[cle] as string | undefined}
              options={[
                { value: "non", label: "Non" },
                { value: "oui", label: "Oui" },
              ]}
              onChange={(v) => patch(cle, v)}
            />
          </Field>
        ))}
      </div>
      {NON_FAIT.some(([id]) => etats[id] === "non_fait") ? (
        <p className="muted consult-note">
          Non fait : {NON_FAIT.filter(([id]) => etats[id] === "non_fait").map(([id]) => CHAMP_PAR_ID.get(id)!.libelle).join(", ")}.
        </p>
      ) : null}
    </AnaCard>
  );
}
