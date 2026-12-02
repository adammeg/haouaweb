import type { ClinicalBundle } from "./clinical/responder";
import type { RagChunk } from "./knowledge-base";

/**
 * Fiche d'un extrait cité par l'analyse Hawae (mode Académique, références). Lecture seule, aucune donnée patiente.
 * Chaque champ vient tel quel de la source : rien n'est complété ni deviné (grade et niveau de preuve absents restent
 * absents).
 */
export type ExtraitCite = {
  id: string;
  /** "recommandation_publiee" / "extrait_verifie" : base clinique vérifiée ; "synthese" / "orientation" : fiches internes. */
  nature: "recommandation_publiee" | "extrait_verifie" | "synthese" | "orientation" | "introuvable";
  /** Vrai seulement pour la base clinique vérifiée (texte publié par la société savante). */
  verifie: boolean;
  /** Vrai seulement si l'unité porte la marque de relecture du dépôt hawaemd_rag. */
  relu: boolean;
  societe?: string;
  document?: string;
  version?: string;
  date?: string;
  url?: string;
  page?: string;
  numero?: string;
  grade?: string;
  niveauPreuve?: string;
  statut?: string;
  pathologie?: string;
  texte?: string;
};

export const EXTRAITS_MAX_IDS = 40;
const TEXTE_MAX = 2000;
const ID_VALIDE = /^[\w.:\-/]{1,160}$/;

/** Identifiants demandés : dédoublonnés, valides, limités en nombre. */
export function idsDemandes(brut: string | null): string[] {
  const ids = (brut ?? "").split(",").map((s) => s.trim()).filter((s) => ID_VALIDE.test(s));
  return [...new Set(ids)].slice(0, EXTRAITS_MAX_IDS);
}

const texte = (v: unknown) => (v === null || v === undefined || v === "" ? undefined : String(v));
const tronquer = (s: string) => (s.length > TEXTE_MAX ? `${s.slice(0, TEXTE_MAX)}…` : s);

/**
 * Décrit les extraits demandés à partir de la base clinique vérifiée, puis des fiches de synthèse. Un identifiant
 * inconnu est renvoyé « introuvable » : il n'est jamais remplacé par une référence approchante.
 */
export function decrireExtraits(
  ids: string[],
  sources: { unites: Map<string, ClinicalBundle["units"][number]>; documents: ClinicalBundle["documents"]; fiches: Map<string, RagChunk> },
): ExtraitCite[] {
  return ids.map((id): ExtraitCite => {
    const u = sources.unites.get(id);
    if (u) {
      const d = sources.documents[u.docId];
      return {
        id,
        nature: u.kind === "rec" ? "recommandation_publiee" : "extrait_verifie",
        verifie: true,
        relu: u.reviewed === true,
        societe: texte(u.society) ?? texte(d?.society),
        document: texte(d?.title) ?? u.docId,
        version: texte(d?.version),
        date: texte(d?.date),
        url: texte(d?.url),
        page: texte(u.page),
        numero: texte(u.number),
        grade: texte(u.grade),
        niveauPreuve: texte(u.level),
        statut: texte(u.status),
        pathologie: texte(u.pathology),
        texte: tronquer(u.text),
      };
    }
    const f = sources.fiches.get(id);
    if (f) {
      return {
        id,
        nature: f.kind === "orientation" ? "orientation" : "synthese",
        verifie: false,
        relu: false,
        societe: texte(f.source),
        document: texte(f.title),
        date: f.year ? String(f.year) : undefined,
        url: texte(f.sourceUrl),
        statut: texte(f.status),
        pathologie: texte(f.topic),
        texte: tronquer(f.text),
      };
    }
    return { id, nature: "introuvable", verifie: false, relu: false };
  });
}

/** Index par identifiant, construit une fois. */
export function indexerSources(bundle: ClinicalBundle | null, fiches: RagChunk[]) {
  return {
    unites: new Map((bundle?.units ?? []).map((u) => [u.id, u] as const)),
    documents: bundle?.documents ?? {},
    fiches: new Map(fiches.map((f) => [f.id, f] as const)),
  };
}
