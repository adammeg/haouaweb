/**
 * Couche clinique : portage fidèle de ClinicalResponder (hawaemd_rag/clinical.py).
 * Sélectionne des recommandations publiées et des passages d'information vérifiés ; s'abstient quand le sujet de la
 * question n'est pas retrouvé (porte de confiance). Le lexique FR -> EN ne sert qu'à la recherche.
 */
import { HybridIndex, analyzeQuery, fuzzyMatch, type Hit, type IndexUnit } from "./hybrid-index";
import { fold, stem, tokens } from "./textnorm";

export type ClinicalUnit = {
  kind: "rec" | "info";
  id: string;
  chunkType?: string;
  question: string;
  pathologyId?: string | null;
  pathology: string;
  text: string;
  medication?: string;
  society: string;
  docId: string;
  number?: string | number | null;
  page?: string | number | null;
  grade?: string | null;
  level?: string | null;
  status?: string | null;
  reviewed?: boolean;
  publisherVersion?: boolean;
  divergences?: unknown;
  language?: string | null;
};

export type ClinicalDocument = {
  title?: string | null;
  version?: string | null;
  society?: string | null;
  date?: string | null;
  url?: string | null;
};

export type ClinicalBundle = {
  version: {
    generatedAt: string;
    ragCommit: string;
    inputs: Record<string, string>;
    lexicon: string;
    counts: Record<string, number>;
  };
  review: { reviewer?: string | null; date?: string | null; licence?: string | null };
  lexicon: Record<string, string[]>;
  documents: Record<string, ClinicalDocument>;
  units: ClinicalUnit[];
};

/** Mots de la question qui décrivent la demande plutôt que son sujet clinique (radicaux). */
const SOFT_QUESTION_WORDS = new Set(
  ("condition situation indication type quand avant apre pendant faut faire utile recommande recommandation question " +
    "conseil femme patiente cas chez quel quelle comment doit peut faudrait prise charge moment prendre poser pourquoi " +
    "lors partir").split(" "),
);
const PHRASE_SKIP = new Set("de du des la le les sur en et au aux un une par pour dans".split(" "));
export const MAX_ITEMS = 8;
const MAX_INFO = 2;

export type ClinicalAnswer = { status: "ok" | "none"; items: ClinicalUnit[] };

const round = (x: number, d: number) => Math.round(x * 10 ** d) / 10 ** d;
const padded = (list: string[]) => " " + list.join(" ") + " ";

export class ClinicalResponder {
  private readonly index: HybridIndex;
  private readonly lex: [string, string[]][];
  private readonly fieldsText: string[];

  constructor(readonly bundle: ClinicalBundle) {
    const units: IndexUnit[] = bundle.units.map((u) => {
      const docTitle = bundle.documents[u.docId]?.title ?? "";
      if (u.kind === "rec") {
        return {
          kind: "clin_rec",
          refId: u.id,
          title: u.question,
          core: [u.question, u.text].join(" "),
          fields: [
            [u.question, 2.5],
            [u.pathology, 2.0],
            [u.text, 1.0],
            [u.medication ?? "", 1.0],
            [u.society, 0.8],
            [docTitle, 0.5],
          ],
        };
      }
      return {
        kind: "clin_info",
        refId: u.id,
        title: u.question,
        core: [u.question, Array.from(u.text).slice(0, 600).join("")].join(" "),
        fields: [
          [u.question, 2.5],
          [u.pathology, 1.5],
          [u.text, 1.0],
        ],
      };
    });
    this.index = new HybridIndex(units);
    this.fieldsText = units.map((u) => u.fields.map(([t]) => t).join(" "));
    this.lex = Object.entries(bundle.lexicon)
      .filter(([k]) => !k.startsWith("_"))
      .map(([k, v]) => [fold(k), v]);
  }

  /** Pour chaque mot de la question : formes équivalentes du lexique de recherche (comparées sur les radicaux). */
  private alternatives(question: string) {
    const qstr = padded(tokens(question).map(stem));
    const alts = new Map<string, Set<string>>();
    const words = new Map<string, Set<string>>();
    const extra: string[] = [];
    for (const [key, vals] of this.lex) {
      const ks = tokens(key).map(stem);
      if (!ks.length || !qstr.includes(padded(ks))) continue;
      extra.push(...vals);
      for (const t of ks) {
        const a = alts.get(t) ?? new Set<string>();
        const w = words.get(t) ?? new Set<string>();
        for (const v of vals) {
          for (const x of tokens(v)) a.add(stem(x));
          w.add(fold(v));
        }
        alts.set(t, a);
        words.set(t, w);
      }
    }
    return { alts, words, extra: extra.join(" ") };
  }

  /** Paires de mots consécutifs de la question (ou de leurs équivalents) retrouvées côte à côte dans l'unité. */
  private phraseBonus(question: string, unitText: string, words: Map<string, Set<string>>): number {
    const qs = tokens(question).filter((t) => (t.length > 1 || /^\d+$/.test(t)) && !PHRASE_SKIP.has(t));
    const ut = padded(tokens(unitText));
    let n = 0;
    for (let i = 0; i + 1 < qs.length; i++) {
      const a = qs[i]!;
      const b = qs[i + 1]!;
      const va = new Set([a, ...(words.get(stem(a)) ?? [])]);
      const vb = new Set([b, ...(words.get(stem(b)) ?? [])]);
      let found = false;
      for (const x of va) {
        for (const y of vb) {
          const tx = tokens(x).join(" ");
          const ty = tokens(y).join(" ");
          if (ut.includes(` ${tx} ${ty} `) || ut.includes(` ${ty} ${tx} `)) {
            found = true;
            break;
          }
        }
        if (found) break;
      }
      if (found) n++;
    }
    return n;
  }

  private search(question: string) {
    const { alts, words, extra } = this.alternatives(question);
    const q = analyzeQuery(question);
    if (!q.topic.length) return { scored: [] as [Hit, number, number, number][], q };
    const hits = this.index.search(question + " " + extra, 40);
    const idf = this.index.idf;
    let topIdf = 1;
    if (idf.size) {
      topIdf = -Infinity;
      for (const v of idf.values()) if (v > topIdf) topIdf = v;
    }
    const weight = (t: string) => {
      const cands = [t, ...(alts.get(t) ?? [])].filter((x) => idf.has(x)).map((x) => idf.get(x)!);
      const base = cands.length ? Math.max(...cands) : topIdf;
      return q.weights.get(t)! * (SOFT_QUESTION_WORDS.has(t) ? 0.3 : 1) * base;
    };
    const wt = new Map(q.topic.map((t) => [t, weight(t)]));
    let tot = 0;
    for (const v of wt.values()) tot += v;
    const strong = new Set(q.topic.filter((t) => q.weights.get(t)! >= 1 && !SOFT_QUESTION_WORDS.has(t)));
    const scored: [Hit, number, number, number][] = hits.map((h) => {
      const voc = this.index.vocab[h.index]!;
      let got = 0;
      let nStrong = 0;
      for (const t of q.topic) {
        const ok = voc.has(t) || fuzzyMatch(t, voc) || [...(alts.get(t) ?? [])].some((a) => voc.has(a));
        if (ok) {
          got += wt.get(t)!;
          if (strong.has(t)) nStrong++;
        }
      }
      return [h, tot ? got / tot : 0, nStrong, this.phraseBonus(question, this.fieldsText[h.index]!, words)];
    });
    return { scored, q };
  }

  /** Vrai si la question porte un sujet clinique propre (au moins un mot fort), et non une simple relance. */
  isSpecific(question: string): boolean {
    const q = analyzeQuery(question);
    return q.topic.some((t) => q.weights.get(t)! >= 1 && !SOFT_QUESTION_WORDS.has(t));
  }

  answer(question: string): ClinicalAnswer {
    const { scored, q } = this.search(question);
    const needStrong = q.topic.some((t) => q.weights.get(t)! >= 1) ? 1 : 0;
    const good = scored
      .filter(([h, cov, ns]) => round(cov, 6) >= 0.6 && ns >= needStrong && h.bm25 >= 0.15)
      .map(([h, cov, , pb]) => ({ h, cov, pb }));
    if (!good.length) return { status: "none", items: [] };
    good.sort((a, b) => round(b.cov, 2) - round(a.cov, 2) || b.pb - a.pb || b.h.score - a.h.score);
    const { cov: topCov, pb: topPb } = good[0]!;
    const topScore = good[0]!.h.score;
    const sel: Hit[] = [];
    let nInfo = 0;
    for (const { h, cov, pb } of good) {
      if (cov < topCov - 0.15 || (h.score < 0.6 * topScore && pb < topPb)) continue;
      if (h.unit.kind === "clin_info") {
        if (nInfo >= MAX_INFO) continue;
        nInfo++;
      }
      sel.push(h);
      if (sel.length >= MAX_ITEMS) break;
    }
    return { status: "ok", items: sel.map((h) => this.bundle.units[h.index]!) };
  }
}
