# -*- coding: utf-8 -*-
"""Index de recherche hybride, 100 % hors ligne et déterministe (bibliothèque standard uniquement).

Trois signaux sont fusionnés :
  1. BM25 pondéré par champ (titre > périmètre > documents) ;
  2. similarité cosinus de vecteurs TF-IDF de n-grammes de caractères (tolère accords, pluriels, fautes) ;
  3. couverture lexicale : part des mots du sujet de la question retrouvés dans l'unité (porte de confiance).
Un plongement dense (modèle local) peut être branché via `dense_embedder` ; il est facultatif.
"""
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Sequence

from .textnorm import GENERIC_QUERY_WORDS, STOPWORDS, stem, tokens

# mots du sujet à faible poids dans la couverture (trop généraux pour identifier une fiche)
SOFT_TOPIC_WORDS = {"maladie", "maladies", "syndrome", "syndromes", "infection", "infections", "troubles", "trouble",
                    "cas", "femme", "femmes", "grossesse", "chez", "prise", "charge", "traitement", "pendant",
                    # mots de demande clinique : ils décrivent ce que l'on cherche, pas la fiche concernée
                    "critere", "diagnostic", "diagnostique", "dose", "dosage", "posologie", "schema", "therapeutique",
                    "traiter", "prescrire", "prescription", "medicament", "conduite", "tenir", "prevenir", "comment"}
KIND_PRIOR = {"pathology": 1.0, "society": 0.92, "section": 0.9, "version_rule": 0.92, "metadata_field": 0.9,
              "transversal_source": 0.9, "note": 0.8}


def char_ngrams(text: str, ns=(3, 4)) -> Counter:
    s = " " + " ".join(tokens(text)) + " "
    out: Counter = Counter()
    for n in ns:
        for i in range(len(s) - n + 1):
            g = s[i:i + n]
            if g.strip():
                out[g] += 1
    return out


def _trigram_dice(a: str, b: str) -> float:
    ga = {a[i:i + 3] for i in range(len(a) - 2)}
    gb = {b[i:i + 3] for i in range(len(b) - 2)}
    if not ga or not gb:
        return 0.0
    return 2.0 * len(ga & gb) / (len(ga) + len(gb))


def fuzzy_match(q: str, vocab: Iterable[str]) -> bool:
    """Variantes de forme d'un même mot (accord, suffixe, graphie FR/EN), jamais de préfixes porteurs de sens.

    Règles : (1) l'un est le début de l'autre, avec au plus 3 lettres d'écart (ovarien/ovarienne) ;
    (2) mêmes 4 premières lettres et similarité de trigrammes >= 0.85 (fertilite/fertility).
    Ainsi « gestationnel » ne correspond pas à « pregestationnel » et « eclampsie » pas à « preeclampsie ».
    """
    if len(q) < 5:
        return False
    for v in vocab:
        if len(v) < 5:
            continue
        lo, hi = (q, v) if len(q) <= len(v) else (v, q)
        if hi.startswith(lo) and len(hi) - len(lo) <= 3:
            return True
        if q[:4] == v[:4] and abs(len(v) - len(q)) <= 3 and _trigram_dice(q, v) >= 0.85:
            return True
    return False


@dataclass
class QueryTerms:
    raw: str
    topic: List[str]                 # radicaux du sujet (sans mots vides ni mots d'intention)
    weights: Dict[str, float]
    all_stems: List[str]

    @property
    def empty(self) -> bool:
        return not self.topic


def analyze_query(text: str, keep_generic: bool = False, drop: Optional[set] = None) -> QueryTerms:
    """Sujet de la question. Par défaut les mots d'intention (« société », « version »…) sont retirés ;
    avec `keep_generic` (recherche limitée à un type d'unité) ils sont conservés avec un poids réduit."""
    toks = tokens(text)
    non_stop = [t for t in toks if t not in STOPWORDS and len(t) > 1 and t not in (drop or ())]
    topic_tokens = non_stop if keep_generic else [t for t in non_stop if t not in GENERIC_QUERY_WORDS]
    topic, seen, generic = [], set(), set()
    for t in topic_tokens:
        s = stem(t)
        if s not in seen:
            seen.add(s)
            topic.append(s)
            if t in GENERIC_QUERY_WORDS:
                generic.add(s)
    weights = {s: (0.4 if s in generic else 0.3 if s in SOFT_TOPIC_WORDS or s + "s" in SOFT_TOPIC_WORDS else 1.0)
               for s in topic}
    return QueryTerms(text, topic, weights, [stem(t) for t in non_stop])


@dataclass
class Hit:
    chunk: dict
    score: float
    bm25: float
    cosine: float
    coverage: float
    core_coverage: float
    title_coverage: float = 0.0
    matched: List[str] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    dense: float = 0.0

    @property
    def kind(self) -> str:
        return self.chunk["kind"]

    @property
    def ref_id(self) -> str:
        return self.chunk["ref_id"]


class HybridIndex:
    def __init__(self, chunks: List[dict], k1: float = 1.2, b: float = 0.75,
                 weights: Sequence[float] = (0.30, 0.10, 0.25, 0.15, 0.20),
                 dense_embedder: Optional[Callable[[List[str]], List[List[float]]]] = None,
                 dense_weight: float = 0.25):
        self.chunks = chunks
        self.k1, self.b, self.weights = k1, b, tuple(weights)
        self.dense_embedder, self.dense_weight = dense_embedder, dense_weight
        n = len(chunks)
        self.tf: List[Counter] = []
        self.vocab: List[set] = []
        self.core_vocab: List[set] = []
        self.title_vocab: List[set] = []
        self.dl: List[float] = []
        df: Counter = Counter()
        for ch in chunks:
            tf: Counter = Counter()
            voc = set()
            for text, w in ch["fields"]:
                for t in tokens(text):
                    if t in STOPWORDS:
                        continue
                    s = stem(t)
                    tf[s] += w
                    voc.add(s)
            self.tf.append(tf)
            self.vocab.append(voc)
            self.core_vocab.append({stem(t) for t in tokens(ch["core"]) if t not in STOPWORDS})
            self.title_vocab.append({stem(t) for t in tokens(ch["title"]) if t not in STOPWORDS})
            self.dl.append(sum(tf.values()))
            for s in voc:
                df[s] += 1
        self.avgdl = (sum(self.dl) / n) if n else 1.0
        self.idf = {s: math.log(1.0 + (n - c + 0.5) / (c + 0.5)) for s, c in df.items()}
        # vecteurs n-grammes (TF-IDF sous-linéaire, normalisés L2) + index inversé
        gdf: Counter = Counter()
        grams: List[Counter] = []
        for ch in chunks:
            g: Counter = Counter()
            for text, w in ch["fields"]:
                for k, v in char_ngrams(text).items():
                    g[k] += v * w
            grams.append(g)
            for k in g:
                gdf[k] += 1
        self.gidf = {k: math.log(1.0 + n / c) for k, c in gdf.items()}
        self.postings: Dict[str, List[tuple]] = defaultdict(list)
        for i, g in enumerate(grams):
            vec = {k: (1.0 + math.log(v)) * self.gidf[k] for k, v in g.items()}
            norm = math.sqrt(sum(x * x for x in vec.values())) or 1.0
            for k, x in vec.items():
                self.postings[k].append((i, x / norm))
        self.dense_vecs = None
        if dense_embedder:
            self.dense_vecs = dense_embedder([ch["core"] + " " + " ".join(t for t, _ in ch["fields"]) for ch in chunks])

    # ------------------------------------------------------------------ scores
    def _bm25(self, i: int, q: QueryTerms) -> float:
        tf, s = self.tf[i], 0.0
        for t in q.topic:
            f = tf.get(t, 0.0)
            if f:
                s += q.weights.get(t, 1.0) * self.idf.get(t, 0.0) * f * (self.k1 + 1) / (
                    f + self.k1 * (1 - self.b + self.b * self.dl[i] / self.avgdl))
        return s

    def _cosine_all(self, q: QueryTerms) -> Dict[int, float]:
        qg = char_ngrams(" ".join(q.topic) if q.topic else q.raw)
        qv = {k: (1.0 + math.log(v)) * self.gidf.get(k, 0.0) for k, v in qg.items() if k in self.gidf}
        norm = math.sqrt(sum(x * x for x in qv.values())) or 1.0
        out: Dict[int, float] = defaultdict(float)
        for k, x in qv.items():
            for i, y in self.postings[k]:
                out[i] += (x / norm) * y
        return out

    @staticmethod
    def _coverage(q: QueryTerms, vocab: set):
        if not q.topic:
            return 0.0, [], []
        tot = sum(q.weights[t] for t in q.topic)
        got, matched, missing = 0.0, [], []
        for t in q.topic:
            if t in vocab or fuzzy_match(t, vocab):
                got += q.weights[t]
                matched.append(t)
            else:
                missing.append(t)
        return got / tot, matched, missing

    # ------------------------------------------------------------------ recherche
    def search(self, query: str, kinds: Optional[Iterable[str]] = None, k: int = 8,
               keep_generic: bool = False, drop: Optional[set] = None) -> List[Hit]:
        q = analyze_query(query, keep_generic, drop)
        if q.empty:
            return []
        allowed = set(kinds) if kinds else None
        idxs = [i for i, ch in enumerate(self.chunks) if allowed is None or ch["kind"] in allowed]
        bm = {i: self._bm25(i, q) for i in idxs}
        mx = max(bm.values()) if bm else 0.0
        cos = self._cosine_all(q)
        dense = {}
        if self.dense_vecs is not None:
            qd = self.dense_embedder([query])[0]
            for i in idxs:
                dense[i] = max(0.0, sum(a * b for a, b in zip(qd, self.dense_vecs[i])))
        cand = sorted(idxs, key=lambda i: -(bm[i] / mx if mx else 0.0) - cos.get(i, 0.0))[:60]
        w = self.weights
        hits: List[Hit] = []
        for i in cand:
            cov, matched, missing = self._coverage(q, self.vocab[i])
            ccov, _, _ = self._coverage(q, self.core_vocab[i])
            tcov, _, _ = self._coverage(q, self.title_vocab[i])
            bn = bm[i] / mx if mx else 0.0
            sc = w[0] * bn + w[1] * min(1.0, cos.get(i, 0.0)) + w[2] * tcov + w[3] * ccov + w[4] * cov
            sc *= 0.5 + 0.5 * cov          # une unité qui ne couvre qu'une partie de la question est pénalisée
            if dense:
                sc = (1 - self.dense_weight) * sc + self.dense_weight * dense.get(i, 0.0)
            if allowed is None or "pathology" in allowed:       # a priori de type : seulement en recherche libre
                sc *= KIND_PRIOR.get(self.chunks[i]["kind"], 0.9)
            hits.append(Hit(self.chunks[i], sc, bn, min(1.0, cos.get(i, 0.0)), cov, ccov, tcov, matched, missing,
                            dense.get(i, 0.0)))
        hits.sort(key=lambda h: (-h.score, h.ref_id))
        return hits[:k]


def passes_gate(h: Hit, min_cov: float = 0.6, min_bm25: float = 0.2) -> bool:
    """Porte de confiance : le sujet de la question doit être retrouvé dans l'unité, pas seulement approché."""
    return h.coverage >= min_cov and (h.bm25 >= min_bm25 or h.core_coverage >= min_cov)
