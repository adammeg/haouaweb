"use client";

import { useEffect, useState } from "react";

/**
 * Couleurs de la charte résolues en valeurs réelles, pour les dessins qui n'acceptent pas var(--…) :
 * canvas et attributs des graphiques (audit UX du 02/12/2026, finitions P2).
 * Relues quand le thème ou la couleur d'accent change, pour rester lisibles en thème sombre.
 */
export type CouleursCharte = {
  teal: string;
  tealLight: string;
  gold: string;
  rose: string;
  ink: string;
  inkMid: string;
  muted: string;
  border: string;
  orange: string;
};

const VARIABLES: Record<keyof CouleursCharte, string> = {
  teal: "--teal",
  tealLight: "--teal-light",
  gold: "--gold",
  rose: "--pink-deep",
  ink: "--ink",
  inkMid: "--ink-mid",
  muted: "--muted",
  border: "--border",
  orange: "--orange",
};

/** Valeurs du thème clair, utilisées avant le montage (rendu serveur). */
export const COULEURS_CLAIR: CouleursCharte = {
  teal: "#0a5c5c",
  tealLight: "#1a9a9a",
  gold: "#c9a84c",
  rose: "#c87886",
  ink: "#1a2e2e",
  inkMid: "#3d5c5c",
  muted: "#527070",
  border: "#d4e8e8",
  orange: "#d97706",
};

function lire(): CouleursCharte {
  const style = getComputedStyle(document.documentElement);
  const r = { ...COULEURS_CLAIR };
  for (const k of Object.keys(VARIABLES) as (keyof CouleursCharte)[]) {
    const v = style.getPropertyValue(VARIABLES[k]).trim();
    if (v) r[k] = v;
  }
  return r;
}

export function useCouleursCharte(): CouleursCharte {
  const [c, setC] = useState<CouleursCharte>(COULEURS_CLAIR);
  useEffect(() => {
    setC(lire());
    const obs = new MutationObserver(() => setC(lire()));
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "style"] });
    return () => obs.disconnect();
  }, []);
  return c;
}
