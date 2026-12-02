/**
 * Couleurs d'accent proposées dans Paramètres : teintes de la charte seulement (audit UX du 02/12/2026, finitions P2).
 * Une couleur enregistrée hors de cette liste (ancien choix violet, ambre…) n'est plus appliquée : l'interface
 * reprend le teal de la charte.
 */
export const ACCENT_CHARTE = "#0a5c5c";

export const ACCENTS: { value: string; label: string }[] = [
  { value: ACCENT_CHARTE, label: "Teal charte" },
  { value: "#007070", label: "Teal vif" },
  { value: "#083f3f", label: "Teal profond" },
];
// Pas d'encre ni d'anthracite : en thème sombre, les boutons pleins se confondraient avec le fond.

export function accentValide(a: unknown): string {
  return typeof a === "string" && ACCENTS.some((c) => c.value === a.toLowerCase()) ? a.toLowerCase() : ACCENT_CHARTE;
}
