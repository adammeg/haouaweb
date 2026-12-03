/**
 * Socle commun des documents imprimés et des PDF (vérification des documents du 03/12/2026) :
 * en-tête du praticien, lieu, date, signature et cachet, dates en français et impression des fonds.
 * Les textes saisis sont toujours échappés (HTML) ou posés en textContent (PDF construits en DOM).
 */
import type { PractitionerProfile } from "@/types/practitioner";

export const escHtml = (s: string | undefined | null): string =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

/**
 * Sans cette règle, Chrome n'imprime pas les fonds par défaut : le texte blanc des bandeaux teal disparaissait sur
 * papier (en-tête du compte rendu opératoire, résumé du calendrier, en-tête de tableau de l'ordonnance).
 */
export const STYLE_FONDS_IMPRIMES = "*{-webkit-print-color-adjust:exact;print-color-adjust:exact}";

/** « 3 décembre 2026 » ; accepte AAAA-MM-JJ ou une date ; renvoie le texte tel quel s'il n'est pas une date. */
export function dateFr(d: string | Date | undefined | null): string {
  if (!d) return "";
  if (typeof d === "string") {
    const m = d.match(/^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?/);
    if (!m) return d;
    const t = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
    const jour = t.toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
    return m[4] ? `${jour} à ${Number(m[4])} h ${m[5]}` : jour;
  }
  return d.toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
}

/** « 03/12/2026 » pour les tableaux ; renvoie le texte tel quel s'il n'est pas une date AAAA-MM-JJ. */
export function dateCourteFr(d: string | undefined | null): string {
  if (!d) return "";
  const m = d.match(/^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?/);
  if (!m) return d;
  return `${m[3]}/${m[2]}/${m[1]}${m[4] ? ` à ${Number(m[4])} h ${m[5]}` : ""}`;
}

export function nomPraticien(p: PractitionerProfile): string {
  const n = `${p.titre ?? ""} ${p.prenom ?? ""} ${p.nom ?? ""}`.trim();
  return n === (p.titre ?? "").trim() ? "Le praticien" : n;
}

/** Lignes de l'en-tête : nom, spécialité, cabinet, adresse, contact, n° d'ordre (vides retirées). */
export function lignesEnTete(p: PractitionerProfile): { nom: string; lignes: string[] } {
  const cabinet = [p.etablissement, p.service].filter(Boolean).join(" — ");
  const adresse = [p.adresse, [p.codePostal, p.ville].filter(Boolean).join(" ")].filter(Boolean).join(", ");
  const contact = [p.telephone ? `Tél. ${p.telephone}` : "", p.email].filter(Boolean).join(" · ");
  return {
    nom: nomPraticien(p),
    lignes: [
      p.specialite || "Gynécologue-Obstétricien",
      cabinet,
      adresse,
      contact,
      p.matriculeOrdre ? `N° d'ordre : ${p.matriculeOrdre}` : "",
    ].filter(Boolean),
  };
}

export function enTetePraticienHtml(p: PractitionerProfile): string {
  const e = lignesEnTete(p);
  return (
    '<div class="hw-entete" style="border-bottom:2px solid #0a5c5c;padding-bottom:10px;margin-bottom:16px;font-size:11px;line-height:1.5;color:#1a2e2e">' +
    `<div style="font-family:Georgia,serif;font-size:15px;font-weight:700;color:#0a5c5c">${escHtml(e.nom)}</div>` +
    e.lignes.map((l) => `<div>${escHtml(l)}</div>`).join("") +
    "</div>"
  );
}

const villeValide = (v?: string) => (v && !/^[.…\s]*$/.test(v) ? v : "");
const imageValide = (src?: string) => (src && /^data:image\/(png|jpe?g|gif|webp);base64,[A-Za-z0-9+/=]+$/.test(src) ? src : "");

/** « Fait à …, le … », signature (image du profil si présente), cachet et nom du praticien. */
export function blocSignatureHtml(p: PractitionerProfile, date: Date = new Date()): string {
  const ville = villeValide(p.ville);
  const sig = imageValide(p.signatureBase64);
  return (
    '<div class="hw-signature" style="margin-top:28px;display:flex;justify-content:flex-end;page-break-inside:avoid;break-inside:avoid">' +
    '<div style="min-width:220px;text-align:center;font-size:12px;color:#1a2e2e">' +
    `<div>Fait${ville ? ` à ${escHtml(ville)}` : ""}, le ${escHtml(dateFr(date))}</div>` +
    (sig ? `<img src="${sig}" alt="" style="max-height:60px;max-width:200px;margin:8px auto 0;display:block">` : '<div style="height:56px"></div>') +
    `<div style="border-top:1px solid #1a2e2e;padding-top:4px;font-weight:700">${escHtml(nomPraticien(p))}</div>` +
    (p.tamponTexte ? `<div style="font-size:10px;color:#3d5c5c">${escHtml(p.tamponTexte)}</div>` : "") +
    '<div style="font-size:10px;color:#6b7280">Signature et cachet</div>' +
    "</div></div>"
  );
}

/* ── Versions DOM, pour les PDF construits élément par élément (html2pdf). ── */

function el<K extends keyof HTMLElementTagNameMap>(tag: K, css: string, texte?: string): HTMLElementTagNameMap[K] {
  const n = document.createElement(tag);
  n.style.cssText = css;
  if (texte != null) n.textContent = texte;
  return n;
}

export function appendEnTetePraticien(root: HTMLElement, p: PractitionerProfile): void {
  const e = lignesEnTete(p);
  const box = el("div", "padding:16px 24px 10px;border-bottom:2px solid #0a5c5c;font-family:Arial,sans-serif;font-size:11px;line-height:1.5;color:#1a2e2e");
  box.appendChild(el("div", "font-family:Georgia,serif;font-size:15px;font-weight:700;color:#0a5c5c", e.nom));
  for (const l of e.lignes) box.appendChild(el("div", "", l));
  root.appendChild(box);
}

export function appendSignature(root: HTMLElement, p: PractitionerProfile, date: Date = new Date()): void {
  const ville = villeValide(p.ville);
  const wrap = el("div", "display:flex;justify-content:flex-end;padding:8px 24px 20px;font-family:Arial,sans-serif");
  const box = el("div", "min-width:220px;text-align:center;font-size:12px;color:#1a2e2e");
  box.appendChild(el("div", "", `Fait${ville ? ` à ${ville}` : ""}, le ${dateFr(date)}`));
  const sig = imageValide(p.signatureBase64);
  if (sig) {
    const img = el("img", "max-height:60px;max-width:200px;margin:8px auto 0;display:block");
    img.src = sig;
    img.alt = "";
    box.appendChild(img);
  } else box.appendChild(el("div", "height:56px"));
  box.appendChild(el("div", "border-top:1px solid #1a2e2e;padding-top:4px;font-weight:700", nomPraticien(p)));
  if (p.tamponTexte) box.appendChild(el("div", "font-size:10px;color:#3d5c5c", p.tamponTexte));
  box.appendChild(el("div", "font-size:10px;color:#6b7280", "Signature et cachet"));
  wrap.appendChild(box);
  root.appendChild(wrap);
}
