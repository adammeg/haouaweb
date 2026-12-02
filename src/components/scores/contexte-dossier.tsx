"use client";

import { createContext, useContext, type ReactNode } from "react";
import { FileInput } from "lucide-react";
import type { AssistProfile } from "@/lib/assist/types";

/**
 * Valeurs du dossier ouvert reprises par les calculateurs (audit UX du 02/12/2026, lot 2) : elles servent de valeur
 * initiale, restent modifiables et ne sont jamais réécrites dans le dossier. Hors dossier (page Scores), rien n'est repris.
 */
export type ValeursDossier = {
  age: number | null;
  /** IMC de début de grossesse si renseigné, sinon IMC du dossier (signalé comme tel). */
  imc: number | null;
  imcDebutGrossesse: boolean;
  /** Semaines d'aménorrhée révolues. */
  sa: number | null;
  cesariennes: number | null;
  enceinte: boolean;
};

const Ctx = createContext<ValeursDossier | null>(null);

export function valeursDepuisProfil(p: AssistProfile | null): ValeursDossier | null {
  if (!p) return null;
  const imcDebut = p.bmi_booking ?? null;
  const imc = imcDebut ?? p.bmi ?? p.bmi_computed ?? null;
  return {
    age: p.age,
    imc: imc != null ? Math.round(imc * 10) / 10 : null,
    imcDebutGrossesse: imcDebut != null,
    sa: p.gestational_age_weeks != null ? Math.floor(p.gestational_age_weeks) : null,
    cesariennes: p.previous_cs,
    enceinte: !!p.is_pregnant,
  };
}

export function ContexteScoresDossier({ valeurs, children }: { valeurs: ValeursDossier | null; children: ReactNode }) {
  return <Ctx.Provider value={valeurs}>{children}</Ctx.Provider>;
}

export function useValeursDossier(): ValeursDossier | null {
  return useContext(Ctx);
}

/** Mention des valeurs reprises : rien ne s'affiche si aucune valeur n'a été reprise. */
export function ReprisDuDossier({ champs, note }: { champs: string[]; note?: string }) {
  if (!champs.length) return null;
  return (
    <p className="repris-dossier" role="note">
      <FileInput className="ds-ico" aria-hidden /> Repris du dossier : {champs.join(", ")}. Modifiables ; le dossier
      n&apos;est pas modifié.{note ? ` ${note}` : ""}
    </p>
  );
}
