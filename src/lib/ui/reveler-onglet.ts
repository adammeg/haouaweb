/**
 * Fait défiler horizontalement une rangée d'onglets pour que l'onglet actif soit visible, sans jamais faire défiler la
 * page verticalement (audit du 03/12/2026 : sur mobile, l'onglet actif pouvait rester hors de l'écran).
 */
export function revelerOnglet(onglet: HTMLElement | null, marge = 32) {
  const rangee = onglet?.parentElement;
  if (!onglet || !rangee || rangee.scrollWidth <= rangee.clientWidth) return;
  const o = onglet.getBoundingClientRect();
  const r = rangee.getBoundingClientRect();
  if (o.left < r.left) rangee.scrollLeft += o.left - r.left - marge;
  else if (o.right > r.right - marge) rangee.scrollLeft += o.right - r.right + marge;
}
