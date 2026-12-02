/**
 * Index de recherche hybride : portage fidèle de hawaemd_rag/index.py (BM25 pondéré par champ, cosinus de n-grammes de
 * caractères, couverture lexicale du sujet de la question). Déterministe, sans modèle ni appel réseau.
 */
import { GENERIC_QUERY_WORDS, STOPWORDS, stem, tokens } from "./textnorm";

/** Mots du sujet à faible poids dans la couverture (trop généraux pour identifier une unité). */
const SOFT_TOPIC_WORDS = new Set(
  ("maladie maladies syndrome syndromes infection infections troubles trouble cas femme femmes grossesse chez prise " +
    "charge traitement pendant critere diagnostic diagnostique dose dosage posologie schema therapeutique traiter " +
    "prescrire prescription medicament conduite tenir prevenir comment").split(" "),
);

export type IndexUnit = {
  kind: string;
  refId: string;
  title: string;
  core: string;
  fields: [string, number][];
};

/**
 * N-grammes de caractères (3 et 4) codés en entiers. Après normalisation, le texte ne contient que « a-z », « 0-9 » et
 * des espaces : chaque caractère tient sur 37 valeurs, chaque n-gramme sur un entier (même découpage que index.py, sans
 * créer de chaînes, ce qui divise le temps de construction).
 */
const BASE = 37;
const TRI = BASE ** 3;
export const GRAM_SPACE = TRI + BASE ** 4;

function charCode(c: number): number {
  if (c === 32) return 0;
  if (c >= 97 && c <= 122) return c - 96;
  return c - 48 + 27; // chiffres
}

/** Appelle `cb(code)` pour chaque 3-gramme puis 4-gramme non blanc du texte normalisé « ␠jeton jeton␠ ». */
function forEachGram(s: string, cb: (code: number) => void): void {
  const codes = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) codes[i] = charCode(s.charCodeAt(i));
  for (let i = 0; i + 3 <= s.length; i++) {
    const a = codes[i]!, b = codes[i + 1]!, c = codes[i + 2]!;
    if (a || b || c) cb((a * BASE + b) * BASE + c);
  }
  for (let i = 0; i + 4 <= s.length; i++) {
    const a = codes[i]!, b = codes[i + 1]!, c = codes[i + 2]!, d = codes[i + 3]!;
    if (a || b || c || d) cb(TRI + ((a * BASE + b) * BASE + c) * BASE + d);
  }
}

export function charNgrams(text: string): Map<number, number> {
  const out = new Map<number, number>();
  forEachGram(" " + tokens(text).join(" ") + " ", (g) => out.set(g, (out.get(g) ?? 0) + 1));
  return out;
}

function trigramDice(a: string, b: string): number {
  const ga = new Set<string>();
  const gb = new Set<string>();
  for (let i = 0; i + 3 <= a.length; i++) ga.add(a.slice(i, i + 3));
  for (let i = 0; i + 3 <= b.length; i++) gb.add(b.slice(i, i + 3));
  if (!ga.size || !gb.size) return 0;
  let inter = 0;
  for (const g of ga) if (gb.has(g)) inter++;
  return (2 * inter) / (ga.size + gb.size);
}

/**
 * Variantes de forme d'un même mot (accord, suffixe, graphie FR/EN), jamais de préfixes porteurs de sens :
 * « gestationnel » ne correspond pas à « pregestationnel », ni « eclampsie » à « preeclampsie ».
 */
export function fuzzyMatch(q: string, vocab: Iterable<string>): boolean {
  if (q.length < 5) return false;
  for (const v of vocab) {
    if (v.length < 5) continue;
    const [lo, hi] = q.length <= v.length ? [q, v] : [v, q];
    if (hi.startsWith(lo) && hi.length - lo.length <= 3) return true;
    if (q.slice(0, 4) === v.slice(0, 4) && Math.abs(v.length - q.length) <= 3 && trigramDice(q, v) >= 0.85) return true;
  }
  return false;
}

export type QueryTerms = { raw: string; topic: string[]; weights: Map<string, number>; allStems: string[] };

/** Sujet de la question : mots vides et mots d'intention (« société », « version »…) retirés. */
export function analyzeQuery(text: string): QueryTerms {
  const nonStop = tokens(text).filter((t) => !STOPWORDS.has(t) && t.length > 1);
  const topicTokens = nonStop.filter((t) => !GENERIC_QUERY_WORDS.has(t));
  const topic: string[] = [];
  const seen = new Set<string>();
  for (const t of topicTokens) {
    const s = stem(t);
    if (!seen.has(s)) {
      seen.add(s);
      topic.push(s);
    }
  }
  const weights = new Map(topic.map((s) => [s, SOFT_TOPIC_WORDS.has(s) || SOFT_TOPIC_WORDS.has(s + "s") ? 0.3 : 1.0]));
  return { raw: text, topic, weights, allStems: nonStop.map(stem) };
}

export type Hit = {
  index: number;
  unit: IndexUnit;
  score: number;
  bm25: number;
  coverage: number;
};

const WEIGHTS = [0.3, 0.1, 0.25, 0.15, 0.2];
// Les unités cliniques n'ont pas d'a priori de type propre dans le moteur Python : facteur commun de 0,9.
const KIND_PRIOR = 0.9;

export class HybridIndex {
  readonly vocab: Set<string>[] = [];
  readonly idf = new Map<string, number>();
  private readonly tf: Map<string, number>[] = [];
  private readonly coreVocab: Set<string>[] = [];
  private readonly titleVocab: Set<string>[] = [];
  private readonly dl: number[] = [];
  private readonly avgdl: number;
  /** IDF des n-grammes, indexé par code (0 = n-gramme absent de la base). */
  private readonly gidf = new Float64Array(GRAM_SPACE);
  /** Listes inversées au format compact (CSR) : pour le code g, entrées offsets[g] à offsets[g + 1]. */
  private readonly offsets = new Uint32Array(GRAM_SPACE + 1);
  private readonly postIds: Uint16Array;
  private readonly postW: Float64Array;

  constructor(readonly units: IndexUnit[], private readonly k1 = 1.2, private readonly b = 0.75) {
    const n = units.length;
    const df = new Map<string, number>();
    // Chaque champ est normalisé une seule fois (le repli Unicode est l'étape la plus coûteuse).
    const padded: [string, number][][] = units.map((u) => u.fields.map(([text, w]) => [" " + tokens(text).join(" ") + " ", w]));
    units.forEach((u, ui) => {
      const tf = new Map<string, number>();
      const voc = new Set<string>();
      for (const [text, w] of padded[ui]!) {
        for (const t of text.trim().split(" ")) {
          if (!t) continue;
          if (STOPWORDS.has(t)) continue;
          const s = stem(t);
          tf.set(s, (tf.get(s) ?? 0) + w);
          voc.add(s);
        }
      }
      this.tf.push(tf);
      this.vocab.push(voc);
      this.coreVocab.push(new Set(tokens(u.core).filter((t) => !STOPWORDS.has(t)).map(stem)));
      this.titleVocab.push(new Set(tokens(u.title).filter((t) => !STOPWORDS.has(t)).map(stem)));
      let total = 0;
      for (const v of tf.values()) total += v;
      this.dl.push(total);
      for (const s of voc) df.set(s, (df.get(s) ?? 0) + 1);
    });
    this.avgdl = n ? this.dl.reduce((a, x) => a + x, 0) / n : 1;
    for (const [s, c] of df) this.idf.set(s, Math.log(1 + (n - c + 0.5) / (c + 0.5)));

    // Vecteurs de n-grammes (TF-IDF sous-linéaire, normalisés L2) : une seule passe de comptage par entiers.
    const gdf = new Uint32Array(GRAM_SPACE);
    const scratch = new Float64Array(GRAM_SPACE);
    const unitCodes: Uint32Array[] = [];
    const unitVals: Float64Array[] = [];
    for (let i = 0; i < n; i++) {
      const touched: number[] = [];
      for (const [text, w] of padded[i]!) {
        // Comme index.py : comptes par champ, puis ajout de compte × poids du champ.
        const field = new Map<number, number>();
        forEachGram(text, (g) => field.set(g, (field.get(g) ?? 0) + 1));
        for (const [g, v] of field) {
          if (scratch[g] === 0) touched.push(g);
          scratch[g] += v * w;
        }
      }
      const codes = Uint32Array.from(touched);
      const vals = new Float64Array(codes.length);
      codes.forEach((g, j) => {
        vals[j] = scratch[g]!;
        scratch[g] = 0;
        gdf[g]++;
      });
      unitCodes.push(codes);
      unitVals.push(vals);
    }
    let total = 0;
    for (let g = 0; g < GRAM_SPACE; g++) {
      this.offsets[g] = total;
      if (gdf[g]) {
        this.gidf[g] = Math.log(1 + n / gdf[g]!);
        total += gdf[g]!;
      }
    }
    this.offsets[GRAM_SPACE] = total;
    this.postIds = new Uint16Array(total);
    this.postW = new Float64Array(total);
    const fill = this.offsets.slice(0, GRAM_SPACE);
    for (let i = 0; i < n; i++) {
      const codes = unitCodes[i]!;
      const vals = unitVals[i]!;
      let norm = 0;
      for (let j = 0; j < codes.length; j++) {
        vals[j] = (1 + Math.log(vals[j]!)) * this.gidf[codes[j]!]!;
        norm += vals[j]! * vals[j]!;
      }
      norm = Math.sqrt(norm) || 1;
      for (let j = 0; j < codes.length; j++) {
        const at = fill[codes[j]!]!++;
        this.postIds[at] = i;
        this.postW[at] = vals[j]! / norm;
      }
    }
  }

  private bm25(i: number, q: QueryTerms): number {
    const tf = this.tf[i]!;
    let s = 0;
    for (const t of q.topic) {
      const f = tf.get(t) ?? 0;
      if (f) {
        s += (q.weights.get(t) ?? 1) * (this.idf.get(t) ?? 0) * f * (this.k1 + 1) /
          (f + this.k1 * (1 - this.b + (this.b * this.dl[i]!) / this.avgdl));
      }
    }
    return s;
  }

  private cosineAll(q: QueryTerms): Map<number, number> {
    const qg = charNgrams(q.topic.length ? q.topic.join(" ") : q.raw);
    const qv: [number, number][] = [];
    let norm = 0;
    for (const [k, v] of qg) {
      if (!this.gidf[k]) continue;
      const x = (1 + Math.log(v)) * this.gidf[k]!;
      qv.push([k, x]);
      norm += x * x;
    }
    norm = Math.sqrt(norm) || 1;
    const out = new Map<number, number>();
    for (const [k, x] of qv) {
      for (let j = this.offsets[k]!; j < this.offsets[k + 1]!; j++) {
        const id = this.postIds[j]!;
        out.set(id, (out.get(id) ?? 0) + (x / norm) * this.postW[j]!);
      }
    }
    return out;
  }

  private static coverage(q: QueryTerms, vocab: Set<string>): number {
    if (!q.topic.length) return 0;
    let tot = 0;
    let got = 0;
    for (const t of q.topic) {
      const w = q.weights.get(t)!;
      tot += w;
      if (vocab.has(t) || fuzzyMatch(t, vocab)) got += w;
    }
    return got / tot;
  }

  search(query: string, k = 8): Hit[] {
    const q = analyzeQuery(query);
    if (!q.topic.length) return [];
    const n = this.units.length;
    const bm = new Float64Array(n);
    let mx = 0;
    for (let i = 0; i < n; i++) {
      bm[i] = this.bm25(i, q);
      if (bm[i]! > mx) mx = bm[i]!;
    }
    const cos = this.cosineAll(q);
    const order = Array.from({ length: n }, (_, i) => i);
    const key = (i: number) => -(mx ? bm[i]! / mx : 0) - (cos.get(i) ?? 0);
    order.sort((a, b) => key(a) - key(b));
    const hits: Hit[] = [];
    for (const i of order.slice(0, 60)) {
      const cov = HybridIndex.coverage(q, this.vocab[i]!);
      const ccov = HybridIndex.coverage(q, this.coreVocab[i]!);
      const tcov = HybridIndex.coverage(q, this.titleVocab[i]!);
      const bn = mx ? bm[i]! / mx : 0;
      let sc = WEIGHTS[0]! * bn + WEIGHTS[1]! * Math.min(1, cos.get(i) ?? 0) + WEIGHTS[2]! * tcov + WEIGHTS[3]! * ccov +
        WEIGHTS[4]! * cov;
      sc *= 0.5 + 0.5 * cov;
      sc *= KIND_PRIOR;
      hits.push({ index: i, unit: this.units[i]!, score: sc, bm25: bn, coverage: cov });
    }
    hits.sort((a, b) => b.score - a.score || (a.unit.refId < b.unit.refId ? -1 : a.unit.refId > b.unit.refId ? 1 : 0));
    return hits.slice(0, k);
  }
}
