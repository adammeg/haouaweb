"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import {
  Field,
  SelectInput,
  TextArea,
  TextInput,
  type FieldPatch,
} from "@/components/dossier/form-primitives";
import { FmfConverterPanel } from "@/components/dossier/fmf-converter";
import {
  O_CONCEPT,
  O_DV_FLUX,
  O_SUIVI,
  O_TYPE,
  OBST_MOTIFS,
} from "@/lib/dossier/anamnese-config";
import {
  AnaCard,
  AnaSubTabs,
  PillGroup,
  useAnaPatch,
} from "@/components/dossier/anamnese-shared";
import { ObstCalendrierPanel } from "@/components/dossier/obst-calendrier-panel";
import { ObstPartogramPanel } from "@/components/dossier/obst-partogram-panel";
import { T2MorphoTab } from "@/components/dossier/t2-morpho-tab";
import { ExamsCard } from "@/components/dossier/exams-card";
import { ObstTermeCard } from "@/components/dossier/obst-terme-card";
import { ObstConsultationCard } from "@/components/dossier/obst-consultation-card";
import { SignesUrgenceCard } from "@/components/dossier/signes-urgence-card";
import { SituationsCliniquesCard } from "@/components/dossier/situations-cliniques-card";
import { ObstBiologieCard } from "@/components/dossier/obst-biologie-card";
import { ObstAccretaCard } from "@/components/dossier/obst-accreta-card";
import { ObstAccouchementCard } from "@/components/dossier/obst-accouchement-card";
import { ObstPostpartumCard } from "@/components/dossier/obst-postpartum-card";
import { appliquerTerme } from "@/lib/workflow/terme-dossier";

/** Ordre chronologique de la grossesse : suivi, trois échographies, travail, naissance, suites de couches. */
const OBST_TABS = [
  { id: "motif", label: "Motif" },
  { id: "grossesse", label: "Grossesse" },
  { id: "calendrier", label: "Calendrier" },
  { id: "surv", label: "Consultation" },
  { id: "t1", label: "T1 / FMF" },
  { id: "morpho", label: "Morpho T2" },
  { id: "echo_t3", label: "Écho T3" },
  { id: "partogramme", label: "Partogramme" },
  { id: "accouchement", label: "Accouchement" },
  { id: "postpartum", label: "Post-partum" },
];

const NON_OUI = [
  { value: "non", label: "Non" },
  { value: "oui", label: "Oui" },
];

type Opt = { value: string; label: string };
const OUI_NON_E: Opt[] = NON_OUI;
/** Premier entretien de la grossesse (§ 6.2 ; NICE NG201 1.2.1, OMS ANC 2016). */
const ENTRETIEN: [keyof PatientSnapshot & string, string, Opt[]][] = [
  ["o_desir", "Grossesse", [{ value: "desiree", label: "Désirée" }, { value: "non_desiree", label: "Non désirée" }, { value: "ambivalente", label: "Ambivalente" }]],
  ["o_planifiee", "Planifiée", OUI_NON_E],
  ["o_signes_sympa", "Signes sympathiques", [{ value: "absents", label: "Absents" }, { value: "moderes", label: "Modérés" }, { value: "importants", label: "Importants" }]],
  ["o_saignements_debut", "Saignements", OUI_NON_E],
  ["o_douleurs_debut", "Douleurs", OUI_NON_E],
  ["o_sympt_urinaires", "Symptômes urinaires", OUI_NON_E],
  ["o_soutien_social", "Soutien social", [{ value: "entouree", label: "Entourée" }, { value: "isolee", label: "Isolée" }, { value: "precarite", label: "Précarité" }]],
];
const VIOLENCES: Opt[] = [
  { value: "non_posee", label: "Non posée" },
  { value: "non", label: "Non" },
  { value: "oui", label: "Oui" },
  { value: "refus", label: "Refus de répondre" },
];

/** Facteurs transitoires de MTEV propres à la grossesse en cours (annexe I amendée, RCOG GTG 37a). */
const VTE_EPISODE: [keyof PatientSnapshot & string, string][] = [
  ["o_hyperemese", "Hyperemesis"],
  ["o_sho_actuel", "Hyperstimulation ovarienne (actuelle)"],
  ["o_vte_inf", "Infection systémique (antibiotiques IV ou hospitalisation)"],
  ["o_vte_immob", "Immobilisation, déshydratation"],
  ["o_vte_chir", "Chirurgie pendant la grossesse (hors réparation du périnée)"],
];

export function ObstAnamnese({
  draft,
  onField,
  patchDraft,
}: {
  draft: PatientSnapshot;
  onField: (p: FieldPatch) => void;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const [sub, setSub] = useState("motif");
  const patch = useAnaPatch(onField);

  return (
    <div className="ana-spec-block">
      <AnaSubTabs tabs={OBST_TABS} active={sub} onChange={setSub} />

      {sub === "motif" && (
        <AnaCard title="Motif obstétrical" ar="سبب الاستشارة">
          <div className="dossier-form-grid full">
            <Field label="Motif principal *">
              <SelectInput
                value={draft.motif}
                onChange={(v) => patch("motif", v)}
                options={OBST_MOTIFS}
              />
            </Field>
            <Field label="Description">
              <TextArea
                value={draft.symptomes}
                rows={3}
                placeholder="Début, caractère, évolution…"
                onChange={(v) => patch("symptomes", v)}
              />
            </Field>
          </div>
        </AnaCard>
      )}

      {sub === "calendrier" && (
        <ObstCalendrierPanel
          draft={draft}
          onDdrChange={(ddr) => {
            // La DDR passe par le terme tracé (historisé), source unique du terme.
            if (ddr) patchDraft(appliquerTerme(draft, { ddr }, "médecin"));
          }}
        />
      )}

      {sub === "partogramme" && <ObstPartogramPanel draft={draft} />}

      {sub === "grossesse" && <ObstTermeCard draft={draft} patchDraft={patchDraft} />}

      {sub === "grossesse" && (
        <AnaCard title="Grossesse actuelle" ar="الحمل الحالي">
          <div className="dossier-form-grid triple">
            <Field label="G / P / A (anamnèse commune)">
              <input
                type="text"
                readOnly
                aria-readonly
                className="hawae-input dossier-imc-readonly"
                value={draft.o_gest || draft.o_par || draft.o_abort ? `G${draft.o_gest || "?"} P${draft.o_par || "?"} A${draft.o_abort || "0"}` : "Non renseigné"}
              />
            </Field>
            <Field label="IMC pré-grossesse">
              <TextInput type="number" value={draft.imc} onChange={(v) => patch("imc", v)} />
            </Field>
            <Field label="Type de grossesse">
              <SelectInput
                value={draft.o_type}
                onChange={(v) => patch("o_type", v)}
                options={O_TYPE}
              />
            </Field>
            <Field label="Mode de conception">
              <SelectInput
                value={draft.o_concept}
                onChange={(v) => patch("o_concept", v)}
                options={O_CONCEPT}
              />
            </Field>
            <Field label="Suivi prénatal">
              <SelectInput
                value={draft.o_suivi}
                onChange={(v) => patch("o_suivi", v)}
                options={O_SUIVI}
              />
            </Field>
          </div>
        </AnaCard>
      )}

      {sub === "grossesse" && (
        <AnaCard title="Premier entretien" ar="المقابلة الأولى">
          <p className="ana-hint">
            Antécédents obstétricaux, alcool et antécédents familiaux : anamnèse commune. Les facteurs de l&apos;aspirine
            sont calculés par Hawae Assist.
          </p>
          <div className="dossier-form-grid triple">
            {ENTRETIEN.map(([key, label, options]) => (
              <Field key={key} label={label}>
                <PillGroup name={key} value={draft[key] as string | undefined} options={options} onChange={(v) => patch(key, v)} />
              </Field>
            ))}
            <Field label="Vaccinations (faites ou proposées)" className="span3">
              <TextInput value={draft.o_vaccins} placeholder="grippe, coqueluche…" onChange={(v) => patch("o_vaccins", v)} />
            </Field>
          </div>
          <div className="entretien-sensible">
            <Field label="Violences (question posée seule à seule)">
              <PillGroup name="o_violences" value={draft.o_violences} options={VIOLENCES} onChange={(v) => patch("o_violences", v)} />
            </Field>
            <p className="ana-hint">Donnée confidentielle : jamais affichée dans le bandeau, les résumés ni envoyée à l&apos;IA.</p>
          </div>
        </AnaCard>
      )}

      {sub === "grossesse" && (
        <AnaCard title="Risque thromboembolique (grossesse en cours)" ar="خطر الجلطات">
          <p className="ana-hint">
            Facteurs transitoires de l&apos;annexe I du RCOG, utilisés par Hawae Assist. Les antécédents (thrombose, varices,
            comorbidités) se saisissent dans l&apos;anamnèse commune.
          </p>
          <div className="dossier-form-grid triple">
            {VTE_EPISODE.map(([key, label]) => (
              <Field key={key} label={label}>
                <PillGroup name={key} value={draft[key] as string | undefined} options={NON_OUI} onChange={(v) => patch(key, v)} />
              </Field>
            ))}
          </div>
        </AnaCard>
      )}

      {sub === "t1" && (
        <ExamsCard
          draft={draft}
          patchDraft={patchDraft}
          kind="echo"
          panels={["echo_t1", "echo_datation"]}
          title="Échographie du 1er trimestre"
          sub="Datée, avec son terme : viabilité, chorionicité, LCC, clarté nucale, os nasal, ductus venosus, anatomie précoce (normal, anormal ou non vu), artères utérines, col, annexes. Les mesures du dépistage alimentent le calcul FMF ci-dessous."
        />
      )}

      {sub === "t1" && (
        <AnaCard title="Dépistage T1 — Marqueurs FMF" ar="الفحص الأول">
          <p className="ana-hint">
            Valeurs en MoM — saisir la valeur brute du labo ; conversion automatique
            ci-dessous.
          </p>
          <div className="dossier-form-grid triple">
            <Field label="CN / NT (mm)">
              <TextInput
                type="number"
                value={draft.o_nt}
                placeholder="1.8"
                onChange={(v) => patch("o_nt", v)}
              />
            </Field>
            <Field label="Os nasal">
              <PillGroup
                name="o-os-nasal"
                value={draft.o_os_nasal || "present"}
                options={[
                  { value: "present", label: "Présent" },
                  { value: "absent", label: "Absent" },
                  { value: "nd", label: "ND" },
                ]}
                onChange={(v) => patch("o_os_nasal", v)}
              />
            </Field>
            <Field label="Ductus venosus">
              <SelectInput
                value={draft.o_dv_flux}
                onChange={(v) => patch("o_dv_flux", v)}
                options={O_DV_FLUX}
              />
            </Field>
            <Field label="IP UtA gauche">
              <TextInput
                type="number"
                value={draft.o_uta_ip_g}
                placeholder="1.2"
                onChange={(v) => patch("o_uta_ip_g", v)}
              />
            </Field>
            <Field label="IP UtA droit">
              <TextInput
                type="number"
                value={draft.o_uta_ip_d}
                placeholder="1.2"
                onChange={(v) => patch("o_uta_ip_d", v)}
              />
            </Field>
            <Field label="MAP TA (mmHg)">
              <TextInput
                type="number"
                value={draft.o_map}
                placeholder="85"
                onChange={(v) => patch("o_map", v)}
              />
            </Field>
          </div>
          <FmfConverterPanel draft={draft} onField={onField} />
        </AnaCard>
      )}

      {sub === "morpho" && <T2MorphoTab draft={draft} onField={onField} />}

      {sub === "echo_t3" && <ObstAccretaCard draft={draft} />}
      {sub === "echo_t3" && (
        <ExamsCard
          draft={draft}
          patchDraft={patchDraft}
          kind="echo"
          panels={["echo_croissance", "echo_doppler_bpp", "echo_col", "echo_pas", "irm_pas"]}
          title="Échographie du 3e trimestre"
          sub="Croissance avec percentiles (Salomon), Doppler, score biophysique et col. Chaque échographie garde sa date et son terme ; joignez vos clichés."
        />
      )}

      {sub === "accouchement" && <ObstAccouchementCard draft={draft} patchDraft={patchDraft} />}
      {sub === "postpartum" && <ObstPostpartumCard draft={draft} patchDraft={patchDraft} />}
      {sub === "surv" && <ObstBiologieCard draft={draft} />}
      {sub === "surv" && <ObstConsultationCard draft={draft} onField={onField} patchDraft={patchDraft} />}
      {sub === "surv" && <SignesUrgenceCard draft={draft} patchDraft={patchDraft} />}
      {sub === "surv" && <SituationsCliniquesCard draft={draft} patchDraft={patchDraft} />}
    </div>
  );
}
