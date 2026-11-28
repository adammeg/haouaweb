/**
 * contexte_clinique : objet STRUCTURÉ par épisode, transmis au moteur de règles, au RAG et à Hawae (jamais du texte
 * libre brut ; le texte libre reste limité au commentaire). Phase 1A : construction et tests ; branchement sur Hawae
 * et sur Assist en phase 1B.
 */
import { CHAMPS, type DefinitionChamp } from "./champs";
import { termeA } from "./terme";
import type { Donnees, Episode } from "./types";

export const VERSION_CONTEXTE = "contexte-clinique-v1";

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
};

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
}): ContexteClinique {
  const { episode, socle, date } = input;
  const terme = episode.terme ? termeA(episode.terme.dateOrigineSA, date) : null;
  const mesures: ContexteClinique["mesures"] = {};
  for (const [k, v] of Object.entries(episode.donnees)) mesures[k] = { v: v.v, etat: v.etat, unite: v.unite, date: v.le };
  const socleUtile: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(socle)) {
    // Identité directe exclue du contexte transmis au moteur et au RAG.
    if (["nom", "prenom", "tel", "cin", "ddn", "profession"].includes(k)) continue;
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
  };
}
