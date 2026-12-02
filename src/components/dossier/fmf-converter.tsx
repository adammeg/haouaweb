"use client";

import { useMemo } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { convertFmfMoM } from "@/lib/assist/fmf-mom";
import { clinicalNumber, gestationalWeeks } from "@/lib/clinical/parse";
import { Field, SectionTitle, SelectInput, TextInput, type FieldPatch } from "./form-primitives";

export function FmfConverterPanel({
  draft,
  onField,
}: {
  draft: PatientSnapshot;
  onField: (p: FieldPatch) => void;
}) {
  const ga = gestationalWeeks(draft.o_terme);
  const eth = draft.ethnie || "caucasian";

  const papp = useMemo(() => {
    const raw = clinicalNumber(draft.o_papp_a_raw);
    if (!raw || ga == null) return null;
    return convertFmfMoM({
      gaWeeks: ga,
      rawValue: raw,
      marker: "papp_a",
      unit: draft.o_papp_a_unit,
      ethnicity: eth,
    });
  }, [draft.o_papp_a_raw, draft.o_papp_a_unit, ga, eth]);

  const bhcg = useMemo(() => {
    const raw = clinicalNumber(draft.o_bhcg_raw);
    if (!raw || ga == null) return null;
    return convertFmfMoM({
      gaWeeks: ga,
      rawValue: raw,
      marker: "bhcg",
      unit: draft.o_bhcg_unit,
      ethnicity: eth,
    });
  }, [draft.o_bhcg_raw, draft.o_bhcg_unit, ga, eth]);

  const plgf = useMemo(() => {
    const raw = clinicalNumber(draft.o_plgf_raw);
    if (!raw || ga == null) return null;
    return convertFmfMoM({
      gaWeeks: ga,
      rawValue: raw,
      marker: "plgf",
      ethnicity: eth,
    });
  }, [draft.o_plgf_raw, ga, eth]);

  // Les MoM utilisés par les scores sont ceux du laboratoire ; l'estimation locale n'est reportée que sur demande.
  function reportEstimates() {
    const patch: FieldPatch = {};
    if (papp) patch.o_papp_a_mom = String(papp.mom);
    if (bhcg) patch.o_bhcg_mom = String(bhcg.mom);
    if (plgf) patch.o_plgf_mom = String(plgf.mom);
    if (Object.keys(patch).length) onField(patch);
  }

  const badge = (r: { label: string; level: string } | null) =>
    r ? (
      <span
        className={`mt-1 inline-block rounded-full px-2 py-0.5 text-xs font-bold ${
          r.level === "high"
            ? "bg-[var(--danger-fond)] text-[var(--danger-texte-fort)]"
            : r.level === "low"
              ? "bg-[var(--alerte-fond)] text-[var(--alerte-texte-fort)]"
              : "bg-[var(--succes-fond)] text-[var(--succes-texte-fort)]"
        }`}
      >
        {r.label}
      </span>
    ) : null;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--teal-pale)]/20 p-4">
      <SectionTitle>FMF Converter — MoM T1 (11–14 SA)</SectionTitle>
      <p className="mb-3 text-xs text-[var(--muted)]">
        Terme : {draft.o_terme || "—"} · Les MoM à utiliser sont ceux du compte rendu du laboratoire (médianes propres à l&apos;automate). L&apos;estimation locale ci-dessous repose sur des médianes génériques : elle est indicative et ne permet pas un calcul de risque.
      </p>
      <div className="grid gap-3 sm:grid-cols-3">
        <Field label="PAPP-A brut">
          <TextInput
            type="number"
            value={draft.o_papp_a_raw}
            onChange={(v) => onField({ o_papp_a_raw: v })}
          />
          <SelectInput
            value={draft.o_papp_a_unit || "mIU/mL"}
            onChange={(v) => onField({ o_papp_a_unit: v })}
            options={[
              { value: "mIU/mL", label: "mIU/mL (= UI/L)" },
              { value: "mIU/L", label: "mIU/L" },
              { value: "ng/mL", label: "ng/mL" },
            ]}
          />
          {badge(papp)}
        </Field>
        <Field label="βhCG brut">
          <TextInput
            type="number"
            value={draft.o_bhcg_raw}
            onChange={(v) => onField({ o_bhcg_raw: v })}
          />
          <SelectInput
            value={draft.o_bhcg_unit || "ng/mL"}
            onChange={(v) => onField({ o_bhcg_unit: v })}
            options={[
              { value: "ng/mL", label: "ng/mL" },
              { value: "mUI/mL", label: "mUI/mL (= UI/L)" },
            ]}
          />
          {badge(bhcg)}
        </Field>
        <Field label="PlGF (pg/mL)">
          <TextInput
            type="number"
            value={draft.o_plgf_raw}
            onChange={(v) => onField({ o_plgf_raw: v })}
          />
          {badge(plgf)}
        </Field>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <Field label="PAPP-A — MoM du laboratoire">
          <TextInput
            type="number"
            value={draft.o_papp_a_mom}
            onChange={(v) => onField({ o_papp_a_mom: v })}
          />
        </Field>
        <Field label="βhCG libre — MoM du laboratoire">
          <TextInput
            type="number"
            value={draft.o_bhcg_mom}
            onChange={(v) => onField({ o_bhcg_mom: v })}
          />
        </Field>
        <Field label="PlGF — MoM du laboratoire">
          <TextInput
            type="number"
            value={draft.o_plgf_mom}
            onChange={(v) => onField({ o_plgf_mom: v })}
          />
        </Field>
      </div>
      {papp || bhcg || plgf ? (
        <button
          type="button"
          onClick={reportEstimates}
          className="mt-3 rounded-lg border border-[var(--border)] bg-white px-3 py-1.5 text-xs font-semibold text-[var(--ink-mid)]"
        >
          Reporter les estimations locales dans les champs MoM (indicatif, à défaut de résultat du laboratoire)
        </button>
      ) : null}
    </div>
  );
}
