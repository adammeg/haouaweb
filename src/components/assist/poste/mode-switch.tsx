"use client";

import { useCallback, type CSSProperties } from "react";
import { GraduationCap, Stethoscope } from "lucide-react";
import type { ModeAssist } from "@/types/domain";
import { useHawaeStore } from "@/stores/hawae-store";

/**
 * Mode d'affichage de Hawae Assist : préférence du profil utilisateur (champ additif modeAssist, approuvé le
 * 01/12/2026), synchronisée avec l'espace de travail. Absente : mode Clinique.
 */
export function useModeAssist(): [ModeAssist, (m: ModeAssist) => void] {
  const currentUserId = useHawaeStore((s) => s.currentUserId);
  const mode = useHawaeStore((s) => s.users.find((u) => u.id === s.currentUserId)?.modeAssist) ?? "clinique";
  const updateUser = useHawaeStore((s) => s.updateUser);
  const changer = useCallback(
    (m: ModeAssist) => {
      if (currentUserId) updateUser(currentUserId, { modeAssist: m });
    },
    [currentUserId, updateUser],
  );
  return [mode, changer];
}

/** Sélecteur [Clinique] [Académique] : bascule immédiate, sans recalcul ni appel. Flèches gauche et droite au clavier. */
export function SelecteurMode({ mode, onChange }: { mode: ModeAssist; onChange: (m: ModeAssist) => void }) {
  return (
    <div
      className="ap-switch"
      role="radiogroup"
      aria-label="Mode d'affichage de Hawae Assist"
      style={{ "--i": mode === "academique" ? 1 : 0 } as CSSProperties}
      onKeyDown={(e) => {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        e.preventDefault();
        const m: ModeAssist = mode === "clinique" ? "academique" : "clinique";
        onChange(m);
        (e.currentTarget.querySelector(`[data-mode="${m}"]`) as HTMLButtonElement | null)?.focus();
      }}
    >
      <button type="button" role="radio" data-mode="clinique" aria-checked={mode === "clinique"} tabIndex={mode === "clinique" ? 0 : -1} onClick={() => onChange("clinique")}>
        <Stethoscope aria-hidden /> Clinique
      </button>
      <button type="button" role="radio" data-mode="academique" aria-checked={mode === "academique"} tabIndex={mode === "academique" ? 0 : -1} onClick={() => onChange("academique")}>
        <GraduationCap aria-hidden /> Académique
      </button>
    </div>
  );
}
