# -*- coding: utf-8 -*-
"""Couche clinique : recherche et restitution des recommandations 2025-2026 (data/clinical_kb/updates_2025_2026).

Mêmes garanties que le moteur du référentiel :
  * réponse extractive : chaque recommandation est citée telle que publiée (langue d'origine), avec sa force, son
    niveau de preuve, sa source, sa page, son statut d'extraction et les divergences enregistrées ;
  * le texte ajouté n'est que du gabarit fixe (CT) ; le contrôle d'ancrage du service s'applique à la réponse entière ;
  * porte de confiance : le sujet de la question doit être retrouvé dans l'unité, sinon la couche clinique s'abstient
    et le moteur retombe sur le comportement du référentiel (sources à consulter).
Le lexique français -> anglais (data/clinical_kb/retrieval_lexicon_fr_en.json) ne sert qu'à la recherche.
"""
import json
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .index import HybridIndex, analyze_query, fuzzy_match
from .textnorm import fold, stem, tokens

REC_FILE, CHUNK_FILE, DOC_FILE, REVIEW_FILE = ("recommendations.jsonl", "clinical_chunks.jsonl", "source_documents.jsonl",
                                               "clinical_review.json")
# chunks qui ne font que regrouper des recommandations déjà indexées une par une
GROUPING_TYPES = {"recommendation_group", "recommendation_table"}
# words of the question that describe the request rather than its clinical subject (radicals, see textnorm.stem)
SOFT_QUESTION_WORDS = {"condition", "situation", "indication", "type", "quand", "avant", "apre", "pendant", "faut", "faire",
                       "utile", "recommande", "recommandation", "question", "conseil", "femme", "patiente", "cas", "chez",
                       "quel", "quelle", "comment", "doit", "peut", "faudrait", "prise", "charge", "moment", "prendre", "poser", "pourquoi", "lors", "partir"}
PHRASE_SKIP = {"de", "du", "des", "la", "le", "les", "sur", "en", "et", "au", "aux", "un", "une", "par", "pour", "dans"}
MAX_ITEMS, MAX_INFO = 8, 2
# clinical_review.json decisions that mark a PARTIALLY_VERIFIED item as reviewed against the PDF by the clinical reviewer
REVIEWED_PREFIXES = ("structure des branches validée", "structure validée par le relecteur clinique")

CT = {
    "head": "**Base clinique HawaeMD : recommandations 2025-2026** · {n} élément(s) retrouvé(s) ; texte cité tel que publié, "
            "dans sa langue d'origine.",
    "rec": "{k}. « {text} »",
    "rec_src": "   Source : {soc} · {doc} · {num} · {page}",
    "rec_grade": "   Force de recommandation : {v}",
    "rec_level": "   Niveau de preuve : {v}",
    "rec_grade_none": "   Force de recommandation : non précisée par la source",
    "rec_level_none": "   Niveau de preuve : non précisé par la source",
    "rec_status": "   Statut d'extraction : {v}",
    "rec_reviewed": "   Validation clinique : structure validée par le relecteur clinique (clinical_review.json)",
    "rec_publisher": "   Version éditeur retenue (validation clinique) ; cotation éditeur : {tags} ; texte du manuscrit accepté : « {am} »",
    "rec_div": "   Divergences / concordances enregistrées : {v}",
    "info": "{k}. {question} · {soc} · {page}",
    "docs": "Documents cités :",
    "doc": "- {title} · {version}",
    "licence": "Licence : {v}. Validation clinique : {who} ({date}).",
    "refs": "Fiche(s) du référentiel concernée(s) : {v}",
    "sep": "Fiche du référentiel HawaeMD (sociétés et documents à consulter) :",
    "none": "Base clinique HawaeMD (recommandations 2025-2026) : aucun passage ne correspond à cette question avec une confiance suffisante.",
}


def clinical_template_text() -> str:
    return " ".join(CT.values())


def _read_jsonl(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


class ClinicalKB:
    def __init__(self, recs: List[dict], chunks: List[dict], docs: List[dict], review: dict, lexicon: Dict[str, List[str]]):
        self.recs, self.chunks, self.review, self.lexicon = recs, chunks, review or {}, lexicon or {}
        self.docs = {d["source_document_id"]: d for d in docs}
        self.rec_by_id = {r["recommendation_id"]: r for r in recs}
        self.decisions: Dict[str, str] = {}
        for d in self.review.get("decisions", []):
            for item in d.get("items", []):
                self.decisions[item] = d.get("decision", "")
        self.units = self._units()

    @classmethod
    def load(cls, clinical_dir: str, lexicon_path: Optional[str] = None):
        review_path = os.path.join(clinical_dir, REVIEW_FILE)
        review = json.load(open(review_path, encoding="utf-8")) if os.path.exists(review_path) else {}
        lexicon_path = lexicon_path or os.path.join(os.path.dirname(os.path.abspath(clinical_dir)), "retrieval_lexicon_fr_en.json")
        lexicon = {k: v for k, v in json.load(open(lexicon_path, encoding="utf-8")).items() if not k.startswith("_")} \
            if os.path.exists(lexicon_path) else {}
        return cls(_read_jsonl(os.path.join(clinical_dir, REC_FILE)), _read_jsonl(os.path.join(clinical_dir, CHUNK_FILE)),
                   _read_jsonl(os.path.join(clinical_dir, DOC_FILE)), review, lexicon)

    def publisher_preferred(self, rec_id: str) -> bool:
        return "version publiée par l'éditeur" in self.decisions.get(rec_id, "") and bool(self.rec_by_id[rec_id].get("publisher_text"))

    def _units(self) -> List[dict]:
        out = []
        for r in self.recs:
            meds = " ".join(r.get("medication") or [])
            text = r.get("publisher_text") if self.publisher_preferred(r["recommendation_id"]) else r["recommendation_text"]
            out.append({"chunk_id": "K:" + r["recommendation_id"], "kind": "clin_rec", "ref_id": r["recommendation_id"],
                        "page": r.get("source_page"), "title": r.get("clinical_question") or "",
                        "fields": [[r.get("clinical_question") or "", 2.5], [r.get("pathology_name") or "", 2.0], [text, 1.0],
                                   [meds, 1.0], [r.get("source_society") or "", 0.8], [r.get("document_title") or "", 0.5]],
                        "core": " ".join([r.get("clinical_question") or "", text])})
        for c in self.chunks:
            if c["chunk_type"] in GROUPING_TYPES:
                continue
            out.append({"chunk_id": "K:" + c["chunk_id"], "kind": "clin_info", "ref_id": c["chunk_id"], "page": c.get("source_page"),
                        "title": c.get("clinical_question") or "",
                        "fields": [[c.get("clinical_question") or "", 2.5], [c.get("pathology_name") or "", 1.5], [c["text"], 1.0]],
                        "core": " ".join([c.get("clinical_question") or "", c["text"][:600]])})
        self.chunk_by_id = {c["chunk_id"]: c for c in self.chunks}
        return out


@dataclass
class ClinicalAnswer:
    status: str                       # ok | none
    text: str = ""
    evidence: List[dict] = field(default_factory=list)
    citations: List[dict] = field(default_factory=list)
    derived: List[str] = field(default_factory=list)
    items: List[str] = field(default_factory=list)
    pathology_ids: List[str] = field(default_factory=list)
    debug: dict = field(default_factory=dict)


class ClinicalResponder:
    def __init__(self, ckb: ClinicalKB, dense_embedder=None):
        self.ckb = ckb
        self.index = HybridIndex(ckb.units, dense_embedder=dense_embedder)
        self.unit_vocab = {u["ref_id"]: v for u, v in zip(ckb.units, self.index.vocab)}
        self.lex = {fold(k): v for k, v in ckb.lexicon.items()}

    # ------------------------------------------------------------------ requête
    def _alternatives(self, question: str):
        """Pour chaque mot de la question : formes équivalentes du lexique de recherche (radicaux). Les clés du lexique
        sont comparées sur les radicaux, pour que pluriels et accords (« œstrogènes », « vaginaux ») soient reconnus."""
        qs = [stem(t) for t in tokens(question)]
        qstr = " " + " ".join(qs) + " "
        alts: Dict[str, set] = {}
        words: Dict[str, set] = {}
        extra: List[str] = []
        for key, vals in self.lex.items():
            ks = [stem(t) for t in tokens(key)]
            if not ks or (" " + " ".join(ks) + " ") not in qstr:
                continue
            extra.extend(vals)
            for t in ks:
                alts.setdefault(t, set()).update(stem(x) for v in vals for x in tokens(v))
                words.setdefault(t, set()).update(fold(v) for v in vals)
        return alts, words, " ".join(extra)

    def _phrase_bonus(self, question: str, unit_text: str, words: Dict[str, set]) -> int:
        """Nombre de paires de mots consécutifs de la question (ou de leurs équivalents) retrouvées côte à côte dans
        l'unité : départage les unités voisines (« plan 7 » -> « plane 7 »)."""
        # French function words between two content words are skipped (« cicatrice de césarienne » -> « caesarean scar »)
        qs = [t for t in tokens(question) if (len(t) > 1 or t.isdigit()) and t not in PHRASE_SKIP]
        ut = " " + " ".join(tokens(unit_text)) + " "
        n = 0
        for a, b in zip(qs, qs[1:]):
            va = {a} | {w for w in words.get(stem(a), ())}
            vb = {b} | {w for w in words.get(stem(b), ())}
            # les deux ordres : le français place souvent l'adjectif après le nom (« œstrogènes vaginaux » / « vaginal oestrogen »)
            if any((" %s %s " % (" ".join(tokens(x)), " ".join(tokens(y)))) in ut or
                   (" %s %s " % (" ".join(tokens(y)), " ".join(tokens(x)))) in ut for x in va for y in vb):
                n += 1
        return n

    def search(self, question: str, k: int = 40):
        alts, words, extra = self._alternatives(question)
        q = analyze_query(question)
        if q.empty:
            return [], q
        hits = self.index.search(question + " " + extra, k=k)
        scored = []
        # each question word weighs by its rarity in the clinical base (IDF of the word or of its best equivalent):
        # a specific term (aspirine, methotrexate) counts more than a frequent one (femme, type, condition)
        idf = self.index.idf
        top_idf = max(idf.values()) if idf else 1.0

        def w(t):
            cands = [idf[x] for x in {t} | alts.get(t, set()) if x in idf]
            base = max(cands) if cands else top_idf
            return q.weights[t] * (0.3 if t in SOFT_QUESTION_WORDS else 1.0) * base
        wt = {t: w(t) for t in q.topic}
        tot = sum(wt.values())
        strong = [t for t in q.topic if q.weights[t] >= 1.0 and t not in SOFT_QUESTION_WORDS]
        for h in hits:
            voc = self.unit_vocab[h.ref_id]
            got, n_strong = 0.0, 0
            for t in q.topic:
                ok = t in voc or fuzzy_match(t, voc) or any(a in voc for a in alts.get(t, ()))
                if ok:
                    got += wt[t]
                    n_strong += t in strong
            cov = got / tot if tot else 0.0
            text = " ".join(f for f, _ in h.chunk["fields"])
            scored.append((h, cov, n_strong, self._phrase_bonus(question, text, words)))
        return scored, q

    # ------------------------------------------------------------------ réponse
    def answer(self, question: str) -> ClinicalAnswer:
        scored, q = self.search(question)
        need_strong = 1 if any(q.weights[t] >= 1.0 for t in q.topic) else 0
        good = [(h, cov, pb) for h, cov, ns, pb in scored if round(cov, 6) >= 0.6 and ns >= need_strong and h.bm25 >= 0.15]
        if not good:
            return ClinicalAnswer("none", debug={"top": [(h.ref_id, round(c, 2)) for h, c, _, _ in scored[:3]]})
        good.sort(key=lambda x: (-round(x[1], 2), -x[2], -x[0].score))
        top_cov, top_pb, top_score = good[0][1], good[0][2], good[0][0].score
        sel, n_info = [], 0
        for h, cov, pb in good:
            if cov < top_cov - 0.15 or (h.score < 0.6 * top_score and pb < top_pb):
                continue
            if h.kind == "clin_info":
                if n_info >= MAX_INFO:
                    continue
                n_info += 1
            sel.append(h)
            if len(sel) >= MAX_ITEMS:
                break
        return self.render(sel, {"top": [(h.ref_id, round(c, 2), pb) for h, c, pb in good[:5]]})

    def render(self, hits, debug) -> ClinicalAnswer:
        ckb = self.ckb
        lines = [CT["head"].format(n=len(hits))]
        ev, cites, derived, docs, pids = [], [], [str(len(hits))], [], []
        for k, h in enumerate(hits, 1):
            derived.append(str(k))
            if h.kind == "clin_rec":
                r = ckb.rec_by_id[h.ref_id]
                pub = ckb.publisher_preferred(r["recommendation_id"])
                text = r["publisher_text"] if pub else r["recommendation_text"]
                lines.append(CT["rec"].format(k=k, text=text))
                lines.append(CT["rec_src"].format(soc=r["source_society"], doc=r["document_title"], num=r["recommendation_number"],
                                                  page=r["source_page"]))
                # an empty field uses its fixed template (a value inserted in a template is rejected by the grounding check)
                lines.append(CT["rec_grade"].format(v=r["recommendation_grade"]) if r.get("recommendation_grade") else CT["rec_grade_none"])
                lines.append(CT["rec_level"].format(v=r["evidence_level"]) if r.get("evidence_level") else CT["rec_level_none"])
                if pub:
                    lines.append(CT["rec_publisher"].format(tags=", ".join(r.get("publisher_tags") or []) or "—",
                                                            am=r["recommendation_text"]))
                if r.get("extraction_status") != "VERIFIED":
                    lines.append(CT["rec_status"].format(v=r["extraction_status"]))
                    if ckb.decisions.get(r["recommendation_id"], "").startswith(REVIEWED_PREFIXES):
                        lines.append(CT["rec_reviewed"])
                if r.get("divergences"):
                    lines.append(CT["rec_div"].format(v=r["divergences"]))
                ev.append(r)
                cites.append({"ref_id": r["recommendation_id"], "kind": "clinical_recommendation", "page": r["source_page"],
                              "field": "publisher_text" if pub else "recommendation_text", "quote": text,
                              "source_document_id": r["source_document_id"], "extraction_status": r["extraction_status"]})
                doc_id, pid, pname = r["source_document_id"], r.get("pathology_id"), r.get("pathology_name")
            else:
                c = ckb.chunk_by_id[h.ref_id]
                lines.append(CT["info"].format(k=k, question=c.get("clinical_question") or c["chunk_type"], soc=c["source_society"],
                                               page=c["source_page"]))
                lines.append(c["text"])
                if c.get("extraction_status") != "VERIFIED":  # e.g. decision trees read on images, awaiting clinical review
                    lines.append(CT["rec_status"].format(v=c["extraction_status"]))
                    if ckb.decisions.get(c["chunk_id"], "").startswith(REVIEWED_PREFIXES):
                        lines.append(CT["rec_reviewed"])
                ev.append(c)
                cites.append({"ref_id": c["chunk_id"], "kind": "clinical_" + c["chunk_type"], "page": c["source_page"], "field": "text",
                              "quote": c["text"][:300], "source_document_id": c["source_document_id"],
                              "extraction_status": c["extraction_status"]})
                doc_id, pid, pname = c["source_document_id"], c.get("pathology_id"), c.get("pathology_name")
            if doc_id not in docs:
                docs.append(doc_id)
            if pid and (pid, pname) not in pids:
                pids.append((pid, pname))
        lines.append("")
        lines.append(CT["docs"])
        for d in docs:
            src = ckb.docs.get(d)
            if src:
                lines.append(CT["doc"].format(title=src["document_title"], version=src["document_version"]))
                ev.append({k: src[k] for k in ("source_document_id", "document_title", "document_version", "source_url") if k in src})
        rv = ckb.review
        if rv:
            lines.append(CT["licence"].format(v=(rv.get("licences") or {}).get("status", "—"), who=rv.get("reviewer", "—"),
                                              date=rv.get("date", "—")))
            ev.append({"review": {k: rv.get(k) for k in ("reviewer", "date")}, "licence": (rv.get("licences") or {}).get("status")})
        if pids:
            lines.append(CT["refs"].format(v=" ; ".join("%s · %s" % p for p in pids)))
        return ClinicalAnswer("ok", "\n".join(lines), ev, cites, derived, [h.ref_id for h in hits], [p for p, _ in pids], debug)
