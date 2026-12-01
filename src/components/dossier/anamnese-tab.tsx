"use client";

import type { PatientSnapshot, Specialty } from "@/types/domain";
import type { FieldPatch } from "@/components/dossier/form-primitives";
import { AnaCard, SpecChooser } from "@/components/dossier/anamnese-shared";
import { SocleCard } from "@/components/dossier/socle-card";
import dynamic from "next/dynamic";

/** Anamnèse de la spécialité du dossier, chargée à la demande (phase 4, incrément 7). */
const Chargement = () => <p className="socle-empty">Chargement…</p>;
const GynAnamnese = dynamic(() => import("@/components/dossier/anamnese-gyn").then((m) => m.GynAnamnese), { loading: Chargement });
const ObstAnamnese = dynamic(() => import("@/components/dossier/anamnese-obst").then((m) => m.ObstAnamnese), { loading: Chargement });
const InfAnamnese = dynamic(() => import("@/components/dossier/anamnese-inf").then((m) => m.InfAnamnese), { loading: Chargement });
import type { DossierTabId } from "@/lib/dossier/dossier-nav";
import { Sparkles } from "lucide-react";

export function AnamneseTab({
  draft,
  onField,
  onNavigateTab,
  patchDraft,
}: {
  draft: PatientSnapshot;
  onField: (p: FieldPatch) => void;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
  onNavigateTab?: (tab: DossierTabId) => void;
}) {
  const spec = (draft.specialite as Specialty) || "gyn";
  return (
    <div className="anamnese-tab space-y-0">
      <SocleCard key={draft.id} draft={draft} onField={onField} patchDraft={patchDraft} />

      <AnaCard title="Consultation du jour" ar="التخصص الطبي">
        <p className="ana-intro">
          Sélectionnez le type de consultation pour afficher l&apos;anamnèse adaptée :
        </p>
        <SpecChooser
          spec={spec}
          onSelect={(s) => onField({ specialite: s })}
        />
      </AnaCard>

      {spec === "gyn" && <GynAnamnese draft={draft} onField={onField} patchDraft={patchDraft} />}
      {spec === "obst" && <ObstAnamnese draft={draft} onField={onField} patchDraft={patchDraft} />}
      {spec === "inf" && <InfAnamnese draft={draft} onField={onField} />}

      {spec && (
        <button
          type="button"
          className="ia-launch-btn"
          onClick={() => onNavigateTab?.("hawae")}
        >
          <span className="ilb-icon"><Sparkles className="ds-ico" aria-hidden /></span>
          <div className="ilb-body">
            <div className="ilb-title">Consulter Hawae</div>
            <div className="ilb-sub">
              Notre assistante clinique · Diagnostic · Bilan · Vigilance
            </div>
          </div>
          <span className="ilb-arrow">→</span>
        </button>
      )}
    </div>
  );
}
