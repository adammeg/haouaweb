/**
 * contexte_clinique : objet STRUCTURÉ par épisode, transmis au moteur de règles, au RAG et à Hawae (jamais du texte
 * libre brut ; le texte libre reste limité au commentaire). Phase 1A : construction et tests ; branchement sur Hawae
 * et sur Assist en phase 1B.
 */
import { CHAMPS, type DefinitionChamp } from "./champs";
import { termeA } from "./terme";
import type { Donnees, Episode, EpisodeEvenement } from "./types";
import type { PatientSnapshot } from "@/types/domain";
import { deriverSansEmpreinte } from "./derive-core";

/** v2 (phase 1B) : accouchement, post-partum et issue de l'épisode ; données sensibles exclues. */
export const VERSION_CONTEXTE = "contexte-clinique-v2";

/** Jamais transmis au moteur, au RAG ni à Hawae (dépistage des violences). */
export const EXCLUS_TRANSMISSION = new Set(["depistage_violences", "o_violences", "h_o_violences"]);

export type Manquant = { champ: string; libelle: string; pour: string[] };

export type ContexteClinique = {
  version: string;
  patiente: { age: number | null; socle: Record<string, unknown> };
  episode: {
    id: string;
    type: Episode["type"];
    etat: Episode["etat"];
    terme_sa?: number;
    terme_jours?: number;
    terme_libelle?: string;
    terme_base?: string;
    motif?: string;
    etape?: string;
  };
  mesures: Record<string, { v: unknown; etat: string; unite?: string; date: string }>;
  manquants: { bloquants: Manquant[]; recommandes: Manquant[] };
  /** Accouchement saisi (données de l'événement « accouchement »). */
  accouchement?: Record<string, unknown>;
  /** Contacts postnatals, du plus ancien au plus récent. */
  post_partum?: Record<string, unknown>[];
  /** Issue de l'épisode clos. */
  issue?: { code: string; date: string; resume?: unknown };
};

const plat = (d: Donnees) => Object.fromEntries(Object.entries(d).filter(([k]) => !EXCLUS_TRANSMISSION.has(k)).map(([k, v]) => [k, v.etat === "renseigne" ? v.v : v.etat]));

function age(ddn: unknown, at: string): number | null {
  if (typeof ddn !== "string" || !ddn) return null;
  const b = new Date(ddn);
  const d = new Date(at);
  if (Number.isNaN(b.getTime())) return null;
  let a = d.getUTCFullYear() - b.getUTCFullYear();
  if (d.getUTCMonth() < b.getUTCMonth() || (d.getUTCMonth() === b.getUTCMonth() && d.getUTCDate() < b.getUTCDate())) a--;
  return a;
}

/** Un champ est « répondu » s'il a une valeur ou un état explicite (non fait, non applicable). « Inconnu » reste manquant. */
function repondu(d: Donnees, id: string): boolean {
  const v = d[id];
  if (!v) return false;
  if (v.etat === "non_fait" || v.etat === "non_applicable") return true;
  return v.etat === "renseigne" && v.v !== null && v.v !== "";
}

export function champsManquants(episode: Episode, usages: string[], champs: DefinitionChamp[] = CHAMPS) {
  const bloquants: Manquant[] = [];
  const recommandes: Manquant[] = [];
  for (const c of champs) {
    if (c.episode !== episode.type || repondu(episode.donnees, c.id)) continue;
    const b = (c.critere?.bloquantPour ?? []).filter((u) => usages.includes(u));
    const r = (c.critere?.recommandePour ?? []).filter((u) => usages.includes(u));
    if (b.length) bloquants.push({ champ: c.id, libelle: c.libelle, pour: b });
    else if (r.length) recommandes.push({ champ: c.id, libelle: c.libelle, pour: r });
  }
  return { bloquants, recommandes };
}

export function construireContexte(input: {
  episode: Episode;
  socle: Donnees;
  /** Date de référence (consultation ou examen). */
  date: string;
  /** Usages visés : scores à calculer, clôture… (déterminent bloquant / recommandé). */
  usages: string[];
  /** Événements de l'épisode (accouchement, post-partum) à résumer dans le contexte. */
  evenements?: Pick<EpisodeEvenement, "type" | "date" | "donnees">[];
}): ContexteClinique {
  const { episode, socle, date } = input;
  const terme = episode.terme ? termeA(episode.terme.dateOrigineSA, date) : null;
  const mesures: ContexteClinique["mesures"] = {};
  for (const [k, v] of Object.entries(episode.donnees)) {
    if (EXCLUS_TRANSMISSION.has(k)) continue;
    mesures[k] = { v: v.v, etat: v.etat, unite: v.unite, date: v.le };
  }
  const socleUtile: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(socle)) {
    // Identité directe et données sensibles exclues du contexte transmis au moteur, au RAG et à Hawae.
    if (["nom", "prenom", "tel", "cin", "ddn", "profession"].includes(k) || EXCLUS_TRANSMISSION.has(k)) continue;
    socleUtile[k] = v.etat === "renseigne" ? v.v : v.etat;
  }
  return {
    version: VERSION_CONTEXTE,
    patiente: { age: age(socle.ddn?.v, date), socle: socleUtile },
    episode: {
      id: episode._id,
      type: episode.type,
      etat: episode.etat,
      ...(terme ? { terme_sa: terme.sa, terme_jours: terme.jours, terme_libelle: terme.libelle, terme_base: episode.terme!.retenu } : {}),
      ...(episode.motif ? { motif: episode.motif } : {}),
      ...(episode.etape ? { etape: episode.etape } : {}),
    },
    mesures,
    manquants: champsManquants(episode, input.usages),
    ...(input.evenements ? evenementsCles(input.evenements) : {}),
    ...(episode.issue ? { issue: { code: episode.issue.code, date: episode.issue.date, ...(episode.issue.details.resume ? { resume: episode.issue.details.resume.v } : {}) } } : {}),
  };
}

function evenementsCles(ev: Pick<EpisodeEvenement, "type" | "date" | "donnees">[]) {
  const acc = ev.find((e) => e.type === "accouchement");
  const pp = ev.filter((e) => e.type === "post_partum").sort((a, b) => (a.date < b.date ? -1 : 1));
  return {
    ...(acc ? { accouchement: plat(acc.donnees) } : {}),
    ...(pp.length ? { post_partum: pp.map((e) => ({ date: e.date, ...plat(e.donnees) })) } : {}),
  };
}

/** Contexte clinique directement depuis le dossier (dérivation pure, utilisable côté navigateur et serveur). */
export function contexteDepuisDossier(d: PatientSnapshot, usages: string[] = ["consultation_prenatale", "miniPIERS", "VTE_RCOG"]): ContexteClinique {
  const r = deriverSansEmpreinte("contexte", d);
  const date = (d.updatedAt ?? d.lastSaved ?? new Date().toISOString()).slice(0, 10);
  return construireContexte({ episode: { ...r.episode, version: 0 } as Episode, socle: r.patient.socle, date, usages, evenements: r.evenements });
}
