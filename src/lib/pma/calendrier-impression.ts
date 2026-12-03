/**
 * Plan de stimulation imprimable remis à la patiente (03/12/2026) : dates, ce qu'elle fait ce jour-là, et les dates
 * encore estimées signalées « à confirmer ». Sans référence technique ni posologie : celles-ci restent dans le dossier et
 * sur l'ordonnance.
 */
import type { PractitionerProfile } from "@/types/practitioner";
import { practitionerDisplayName } from "@/stores/practitioner-store";
import { fr, frCourt, type CalendrierStimulation, type EvenementCalendrier } from "./calendrier-stimulation";

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** Libellé pour la patiente. */
export function textePatiente(e: EvenementCalendrier): string {
  const jusqua = e.fin && e.fin !== e.date ? ` (jusqu'au ${frCourt(e.fin)})` : "";
  const cle = e.cle.startsWith("echo-") ? "echo" : e.cle;
  switch (cle) {
    case "regles":
      return e.titre;
    case "agoniste":
      return `Début des injections d'agoniste, chaque jour jusqu'au déclenchement${jusqua}`;
    case "controle-desensibilisation":
      return "Échographie de contrôle au centre avant de commencer la stimulation";
    case "gonadotrophines":
      return `Début des injections de stimulation, chaque jour jusqu'au déclenchement${jusqua}`;
    case "antagoniste":
      return `Début de l'injection d'antagoniste, chaque jour jusqu'au déclenchement${jusqua}`;
    case "progestatif":
      return `Début du comprimé de progestatif, chaque jour jusqu'au déclenchement${jusqua}`;
    case "echo":
      return e.statut === "reel" ? "Échographie de contrôle (faite)" : "Échographie de contrôle au centre";
    case "declenchement":
      return "Injection de déclenchement, à l'heure exacte indiquée par le centre";
    case "ponction":
      return "Ponction des ovocytes au centre";
    case "soutien-luteal":
      return `Début de la progestérone, au moins jusqu'au test de grossesse${jusqua}`;
    case "transfert":
      return "Transfert de l'embryon au centre";
    case "bhcg":
      return "Prise de sang : test de grossesse (β-hCG)";
    case "duostim-gonadotrophines":
      return `Début de la deuxième stimulation, chaque jour jusqu'au deuxième déclenchement${jusqua}`;
    case "duostim-declenchement":
      return "Deuxième injection de déclenchement, à l'heure exacte indiquée par le centre";
    case "duostim-ponction":
      return "Deuxième ponction des ovocytes au centre";
    default:
      return e.titre;
  }
}

export function htmlPlanPatiente(a: {
  patientName: string;
  protocole: string;
  cal: CalendrierStimulation;
  praticien: PractitionerProfile;
  today: string;
}): string {
  const p = a.praticien;
  const centre = [p.etablissement, p.service].filter(Boolean).join(" · ");
  const lignes = a.cal.evenements
    .map((e) => {
      const quand = `${esc(frCourt(e.date))}${e.heure ? `<br><span class="h">${esc(`${Number(e.heure.slice(0, 2))} h${e.heure.slice(3) !== "00" ? " " + e.heure.slice(3) : ""}`)}</span>` : ""}`;
      const passe = (e.fin ?? e.date) < a.today;
      // Une date saisie à l'avance (déclenchement programmé, par exemple) est « confirmée », pas « faite ».
      const statut =
        e.statut === "estime" ? '<span class="a-confirmer">à confirmer</span>' : e.statut === "reel" ? `<span class="fait">${passe ? "fait" : "confirmé"}</span>` : "";
      return `<tr class="${e.type}${passe ? " passe" : ""}"><td class="d">${quand}</td><td>${esc(textePatiente(e))}</td><td class="s">${statut}</td></tr>`;
    })
    .join("");
  const aProgrammer = a.cal.aProgrammer.length
    ? `<p class="info">Le transfert de l'embryon aura lieu sur un cycle ultérieur : le centre vous donnera ses dates.</p>`
    : "";
  return [
    '<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8"><title>Mon calendrier de stimulation</title><style>',
    "@page{size:A4;margin:14mm}body{font-family:Arial,Helvetica,sans-serif;font-size:12px;color:#1f2933;margin:0}",
    "header{display:flex;justify-content:space-between;gap:16px;border-bottom:2px solid #0a5a5a;padding-bottom:8px;margin-bottom:12px}",
    "h1{font-size:18px;color:#0a5a5a;margin:0 0 4px}.meta{color:#52606d;font-size:11px}.droite{text-align:right;font-size:11px;color:#52606d}",
    "table{width:100%;border-collapse:collapse}th{text-align:left;font-size:10px;text-transform:uppercase;letter-spacing:.04em;color:#52606d;border-bottom:1px solid #cbd2d9;padding:6px}",
    "td{padding:8px 6px;border-bottom:1px solid #e4e7eb;vertical-align:top}td.d{white-space:nowrap;font-weight:700;width:120px}.h{font-weight:400;color:#52606d}td.s{width:90px;text-align:right}",
    "tr{border-left:4px solid transparent}tr.injection td:first-child{box-shadow:inset 4px 0 #14b8a6}tr.echo td:first-child{box-shadow:inset 4px 0 #7c3aed}",
    "tr.declenchement td:first-child{box-shadow:inset 4px 0 #ea580c}tr.ponction td:first-child{box-shadow:inset 4px 0 #ca8a04}tr.transfert td:first-child{box-shadow:inset 4px 0 #db2777}",
    "tr.labo td:first-child{box-shadow:inset 4px 0 #2563eb}tr.soutien td:first-child{box-shadow:inset 4px 0 #16a34a}tr.passe{color:#7b8794}",
    ".a-confirmer{display:inline-block;padding:2px 8px;border-radius:10px;background:#fff7ed;color:#9a3412;font-size:10px;font-weight:700}",
    ".fait{color:#52606d;font-size:10px}.info{margin:12px 0 0;padding:8px 10px;background:#f0fafa;border-radius:6px}",
    "footer{margin-top:16px;font-size:11px;color:#52606d;border-top:1px solid #e4e7eb;padding-top:8px}",
    "</style></head><body>",
    `<header><div><h1>Mon calendrier de stimulation</h1><div class="meta">${esc(a.patientName)} · ${esc(a.protocole)}</div></div>`,
    `<div class="droite">${esc(practitionerDisplayName(p))}${centre ? `<br>${esc(centre)}` : ""}${p.telephone ? `<br>Tél. ${esc(p.telephone)}` : ""}<br>Édité le ${esc(fr(a.today))}</div></header>`,
    "<table><thead><tr><th>Date</th><th>À faire</th><th></th></tr></thead><tbody>",
    lignes,
    "</tbody></table>",
    aProgrammer,
    "<footer>Les dates « à confirmer » dépendent de vos échographies : le centre vous indiquera la date et l'heure exactes du déclenchement, ",
    "et les dates suivantes en découleront. Les médicaments et leurs doses figurent sur votre ordonnance.",
    p.telephone ? ` Pour toute question : ${esc(p.telephone)}.` : "",
    "</footer></body></html>",
  ].join("");
}

export function imprimerPlanPatiente(a: Parameters<typeof htmlPlanPatiente>[0]): void {
  const win = window.open("", "_blank");
  if (!win) return;
  win.document.write(htmlPlanPatiente(a));
  win.document.close();
  setTimeout(() => win.print(), 400);
}
