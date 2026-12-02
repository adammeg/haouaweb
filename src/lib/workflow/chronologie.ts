/**
 * Chronologie de la patiente, filtrable par épisode (phase 4, incrément 3). Aucune donnée nouvelle : les événements
 * sont ceux de la double écriture (`deriverSansEmpreinte`) et les décisions datées du journal (`decisionsAudit`).
 * Rattachement à un épisode : l'identifiant de l'événement quand il désigne un cycle PMA ou un épisode connu, sinon les
 * dates de l'épisode (un bilan d'une grossesse antérieure n'est pas rangé dans l'épisode en cours).
 */
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import type { TypeEpisode, TypeEvenement } from "./types";
import { deriverSansEmpreinte } from "./derive-core";
import { decisionsAudit, LIBELLES_ACTIONS, lignesEntree } from "./journal";
import { motifGyn } from "./gyn-episodes";
import { panelById } from "@/lib/dossier/examens";
import { evaluerBiologie } from "./calendrier-bio";
import { ajouterJours, JOURS_DPA, termeA } from "./terme";

export type EpisodeChrono = { id: string; type: TypeEpisode; libelle: string; debut: string; fin?: string };
/**
 * « jalon » et « attendu » (audit UX du 02/12/2026, lot 3) : repères déjà calculés par l'application (origine du terme,
 * DPA, bilans du calendrier de grossesse non encore faits). Lecture seule, aucune donnée nouvelle ; `prevu` marque ce
 * qui n'a pas eu lieu.
 */
export type ElementChrono = {
  id: string;
  date: string;
  nature: TypeEvenement | "decision" | "jalon" | "attendu";
  libelle: string;
  detail?: string;
  episodes: string[];
  prevu?: boolean;
};

/** Semaines d'aménorrhée à l'écriture française (32,3). */
const saFr = (n: number) => String(Math.round(n * 10) / 10).replace(".", ",");

const ETAT_ATTENDU: Record<string, string> = {
  en_retard: "En retard",
  a_faire: "À faire maintenant",
  a_venir: "À venir",
};

const LIBELLES: Record<TypeEvenement, string> = {
  consultation: "Consultation",
  bio: "Bilan biologique",
  echo: "Échographie",
  accouchement: "Accouchement",
  post_partum: "Consultation du post-partum",
  monitorage: "Monitorage de stimulation",
  ponction: "Ponction",
  laboratoire: "Laboratoire",
  transfert: "Transfert",
  stimulation: "Jour de stimulation",
  declenchement: "Déclenchement",
  complication: "Complication",
};

const TECHNIQUES: Record<string, string> = { fiv: "FIV", icsi: "ICSI", iiu: "IIU", tec: "TEC", preservation: "préservation" };
const fr = (iso: string) => {
  const t = new Date(`${iso.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? iso : t.toLocaleDateString("fr-FR");
};

export function episodesChrono(d: PatientSnapshot): EpisodeChrono[] {
  const out: EpisodeChrono[] = [];
  const origine = d.o_terme_obst?.dateOrigineSA ?? (d.o_ddr ? String(d.o_ddr) : undefined);
  if (origine) {
    const fin = d.o_episode_cloture?.date;
    out.push({ id: `ep-${d.id}-obstetrique`, type: "obstetrique", libelle: fin ? `Grossesse close le ${fr(fin)}` : "Grossesse en cours", debut: origine.slice(0, 10), ...(fin ? { fin } : {}) });
  }
  for (const g of d.g_episodes ?? []) {
    out.push({
      id: `ep-${d.id}-gyn-${g.motif}`,
      type: "gynecologie",
      libelle: `${motifGyn(g.motif)?.libelle ?? g.motif}${g.closLe ? ` (clos le ${fr(g.closLe)})` : ""}`,
      debut: g.ouvertLe,
      ...(g.closLe ? { fin: g.closLe } : {}),
    });
  }
  for (const c of d.pma_cycles ?? []) {
    out.push({
      id: `ep-${d.id}-pma-${c.id}`,
      type: "pma",
      libelle: `Cycle PMA${c.technique ? ` ${TECHNIQUES[c.technique] ?? c.technique}` : ""} du ${fr(c.ouvertLe)}${c.closLe ? ` (clos le ${fr(c.closLe)})` : ""}`,
      debut: c.ouvertLe,
      ...(c.closLe ? { fin: c.closLe } : {}),
    });
  }
  return out.sort((a, b) => (a.debut < b.debut ? 1 : -1));
}

const ETAPES_PMA = new Set<ElementChrono["nature"]>(["stimulation", "monitorage", "declenchement", "ponction", "laboratoire", "transfert", "complication"]);

function rattacher(episodes: EpisodeChrono[], episodeId: string | undefined, date: string, nature: ElementChrono["nature"]): string[] {
  // Événements propres à un cycle PMA : leur identifiant fait foi. Les examens datés, eux, sont rattachés par leur date
  // (la double écriture les range dans l'épisode courant, même quand ils sont antérieurs).
  if (episodeId && ETAPES_PMA.has(nature) && episodes.some((e) => e.id === episodeId)) return [episodeId];
  if (nature === "consultation" && episodeId && episodes.some((e) => e.id === episodeId)) return [episodeId];
  const j = date.slice(0, 10);
  return episodes.filter((e) => e.debut <= j && (!e.fin || j <= e.fin.slice(0, 10))).map((e) => e.id);
}

/** Repères de la grossesse en cours : origine du terme, DPA, bilans attendus non faits (le fait apparaît déjà comme bilan). */
export function jalonsGrossesse(d: PatientSnapshot, episodes: EpisodeChrono[], aujourdhui: string): ElementChrono[] {
  const ep = episodes.find((e) => e.type === "obstetrique" && !e.fin);
  if (!ep) return [];
  const origine = ep.debut;
  const dpa = (d.o_terme_obst?.dpa ?? d.o_dpa ?? ajouterJours(origine, JOURS_DPA)).slice(0, 10);
  const out: ElementChrono[] = [
    { id: `jalon-${d.id}-origine`, date: origine, nature: "jalon", libelle: "Début de grossesse (origine du terme)", episodes: [ep.id] },
    { id: `jalon-${d.id}-dpa`, date: dpa, nature: "jalon", libelle: "Date prévue d'accouchement", episodes: [ep.id], prevu: dpa > aujourdhui },
  ];
  const t = termeA(origine, aujourdhui);
  for (const e of evaluerBiologie(d, t ? t.jours / 7 : null)) {
    if (!(e.etat in ETAT_ATTENDU)) continue;
    out.push({
      id: `attendu-${d.id}-${e.id}`,
      date: ajouterJours(origine, Math.round(e.debutSa * 7)),
      nature: "attendu",
      libelle: `${e.kind === "echo" ? "Échographie attendue" : "Bilan attendu"} : ${e.libelle}`,
      detail: `${ETAT_ATTENDU[e.etat]} · entre ${saFr(e.debutSa)} et ${saFr(e.finSa)} SA · ${e.source}`,
      episodes: [ep.id],
      prevu: true,
    });
  }
  return out;
}

/** Événements et décisions datés, du plus récent au plus ancien, avec leurs épisodes. */
export function chronologie(
  d: PatientSnapshot,
  historique: ConsultationEntry[] = [],
  aujourdhui: string = new Date().toISOString().slice(0, 10),
): { episodes: EpisodeChrono[]; elements: ElementChrono[] } {
  const episodes = episodesChrono(d);
  const r = deriverSansEmpreinte("local", d, historique);
  const elements: ElementChrono[] = [];
  for (const ev of r.evenements) {
    const panel = typeof ev.donnees.panel?.v === "string" ? panelById(ev.donnees.panel.v)?.label : undefined;
    const etape = typeof ev.donnees.etape?.v === "string" ? ev.donnees.etape.v : undefined;
    elements.push({
      id: ev._id,
      date: ev.date,
      nature: ev.type,
      libelle: `${LIBELLES[ev.type]}${panel ? ` : ${panel}` : etape === "fecondation" ? " : fécondation" : etape === "embryon" ? " : embryon" : ""}`,
      episodes: rattacher(episodes, ev.episodeId, ev.date, ev.type),
    });
  }
  for (const a of decisionsAudit("local", d)) {
    const date = a.at.slice(0, 10);
    elements.push({
      id: a._id,
      date,
      nature: "decision",
      libelle: LIBELLES_ACTIONS[a.action],
      detail: lignesEntree(a).join(" ; "),
      episodes: a.entite.type === "episode" ? [a.entite.id] : rattacher(episodes, undefined, date, "decision"),
    });
  }
  elements.push(...jalonsGrossesse(d, episodes, aujourdhui));
  elements.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : a.id < b.id ? -1 : 1));
  return { episodes, elements };
}
