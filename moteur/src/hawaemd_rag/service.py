# -*- coding: utf-8 -*-
"""Façade du moteur : charge la base, construit l'index, répond aux questions avec garde-fous."""
import json
import os
import re
from typing import Callable, Dict, List, Optional, Tuple

from .answer import Answer, Responder
from .clinical import CT, ClinicalKB, ClinicalResponder, clinical_template_text
from .grounding import ungrounded_tokens, verify_llm_answer
from .index import HybridIndex
from .kb import KnowledgeBase
from .llm import SYSTEM_PROMPT, build_user_prompt

ABSENT = "information absente du document"


ALIAS_LINE = "Terme interprété (alias configuré, hors document) : {v}"


class RagService:
    def __init__(self, kb: KnowledgeBase, llm=None, dense_embedder: Optional[Callable] = None, llm_mode: str = "strict",
                 aliases: Optional[Dict[str, str]] = None, clinical=None):
        """`aliases` : dictionnaire facultatif {abréviation ou synonyme -> formulation du document}. Il ne sert qu'à
        réécrire la question (aide à la recherche) ; il est vide par défaut, donc le moteur n'utilise alors que le
        vocabulaire du document.
        `clinical` : base clinique facultative (`ClinicalKB`, recommandations 2025-2026). Absente, le moteur se comporte
        exactement comme le moteur du référentiel seul."""
        self.kb = kb
        self.aliases = dict(aliases or {})
        self.index = HybridIndex(kb.chunks, dense_embedder=dense_embedder)
        self.responder = Responder(kb, self.index)
        self.llm, self.llm_mode = llm, llm_mode
        self.clinical = clinical
        self.clinical_responder = ClinicalResponder(clinical) if clinical is not None else None

    @classmethod
    def from_dir(cls, kb_dir: str, clinical_dir: Optional[str] = None, **kw):
        path = os.path.join(kb_dir, "aliases.json")
        if "aliases" not in kw and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                kw["aliases"] = json.load(f)
        if clinical_dir and os.path.exists(os.path.join(clinical_dir, "recommendations.jsonl")):
            kw["clinical"] = ClinicalKB.load(clinical_dir)
        return cls(KnowledgeBase.load(kb_dir), **kw)

    def _apply_aliases(self, question: str) -> Tuple[str, List[Tuple[str, str]]]:
        done = []
        for alias, expansion in self.aliases.items():
            flags = 0 if alias.isupper() and len(alias) >= 2 else re.I
            pat = re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(alias), flags)
            if pat.search(question):
                question = pat.sub(expansion, question)
                done.append((alias, expansion))
        return question, done

    # ------------------------------------------------------------------
    def _source(self) -> dict:
        m = self.kb.meta
        return {"file": m["source"]["file"], "sha256": m["source"]["sha256"], "version": m["cover"]["version"],
                "date": m["cover"]["date"], "pages": m["source"]["pages"]}

    def ask(self, question: str, use_llm: bool = False, clinical: bool = True) -> dict:
        d = self._ask_referential(question, use_llm)
        if clinical and self.clinical_responder is not None:
            return self._with_clinical(d, question)
        return d

    # ------------------------------------------------------------------ couche clinique
    _NOTICE_RE = re.compile(r"\n*Remarque : le document ne contient pas de contenu clinique[^\n]*")

    def _with_clinical(self, d: dict, question: str) -> dict:
        """Ajoute les recommandations de la base clinique quand la question porte sur un contenu clinique (ou quand le
        référentiel n'a pas de réponse). Une question sur les sources, versions, sigles ou licences reste au référentiel."""
        qtext, alias_done = self._apply_aliases(question)
        q = self.responder_query(qtext)
        about_sources = (not q.clinical) and bool(
            q.focus & {"sources", "documents", "priority", "page", "scope"} or q.is_definition or q.is_version or q.is_meta
            or q.is_license or q.is_count or q.entry_ids or q.section_codes or q.scope_list or q.societies
            or "legende" in q.toks or "▲" in question or "●" in question)  # « marqueurs » seul est aussi un mot clinique
        if about_sources and d["status"] == "ok":
            return d
        ca = self.clinical_responder.answer(qtext)
        if ca.status != "ok":
            d["guardrails"]["clinical_layer"] = "aucun passage clinique au-dessus de la porte de confiance"
            if q.clinical:
                d["text"] = d["text"] + "\n\n" + CT["none"]
            return d
        ref_text = self._NOTICE_RE.sub("", d["text"]).strip() if d["status"] == "ok" else ""
        text = ca.text + ("\n\n" + CT["sep"] + "\n" + ref_text if ref_text else "")
        evidence = ca.evidence + (d["evidence"] if ref_text else [])
        derived = ca.derived + (d["derived"] if ref_text else [])
        extra = [clinical_template_text(), self.kb.doc_label, self.kb.meta["cover"]["subtitle"],
                 ALIAS_LINE.format(v=" ; ".join("%s = %s" % a for a in alias_done)) if alias_done else ""]
        bad = ungrounded_tokens(text, evidence, derived, extra_text=extra)
        if bad:  # défense en profondeur : la réponse du référentiel seule est renvoyée
            d["guardrails"].update(clinical_layer="réponse clinique non ancrée bloquée", clinical_ungrounded=sorted(set(bad))[:20])
            return d
        out = dict(d)
        out.update(status="ok", intent="clinical", text=text, citations=ca.citations + (d["citations"] if ref_text else []),
                   evidence=evidence, derived=derived, clinical_notice=False,
                   confidence=max(d.get("confidence") or 0.0, 0.5))
        guard = dict(d["guardrails"])
        guard.update(mode="extractive", grounded=True, ungrounded_tokens=[], clinical_layer="ok", clinical_items=ca.items)
        out["guardrails"] = guard
        out["clinical_sources"] = sorted({c["source_document_id"] for c in ca.citations})
        out["pathology_ids"] = ca.pathology_ids
        return out

    def _ask_referential(self, question: str, use_llm: bool = False) -> dict:
        asked = question
        question, alias_done = self._apply_aliases(question)
        ans: Answer = self.responder.answer(question)
        alias_line = ""
        if alias_done and ans.status == "ok":
            alias_line = ALIAS_LINE.format(v=" ; ".join("%s = %s" % a for a in alias_done))
            ans.text += "\n\n" + alias_line
        guard = {"mode": "extractive", "grounded": True, "ungrounded_tokens": [], "clinical_notice": ans.clinical_notice,
                 "aliases_applied": [list(a) for a in alias_done]}
        extra = [self.kb.doc_label, self.kb.meta["cover"]["subtitle"], alias_line]
        if ans.status != "ok" or ans.intent == "multi":
            extra.append(question)   # une abstention ou un intertitre ne fait que répéter les mots de l'utilisateur
        bad = ungrounded_tokens(ans.text, ans.evidence, ans.derived, extra_text=extra)
        if bad:  # défense en profondeur : une réponse non ancrée n'est jamais publiée
            guard.update(grounded=False, ungrounded_tokens=sorted(set(bad)))
            ans = self.responder.abstain(self.responder_query(question), "réponse non ancrée bloquée")
        if use_llm and self.llm is not None and ans.status == "ok" and ans.evidence:
            try:
                draft = self.llm.generate(SYSTEM_PROMPT, build_user_prompt(question, ans.evidence))
                if ABSENT in draft.lower().replace("’", "'"):
                    guard.update(mode="llm_declined")
                else:
                    verdict = verify_llm_answer(draft, ans.evidence, ans.derived, self.llm_mode)
                    if verdict:
                        ans.text = draft
                        guard.update(mode="llm_verified")
                    else:
                        guard.update(mode="extractive_fallback", llm_rejected=verdict.reasons)
            except Exception as exc:  # LLM indisponible : on reste en mode extractif
                guard.update(mode="extractive_fallback", llm_error=type(exc).__name__)
        d = ans.to_dict()
        d.update(question=asked, guardrails=guard, source_document=self._source())
        return d

    def responder_query(self, question: str):
        from .intents import analyze
        return analyze(question, self.kb)

    # ------------------------------------------------------------------
    def entry(self, entry_id: str) -> Optional[dict]:
        return self.kb.path_by_id.get(entry_id)

    def society(self, acronym: str) -> Optional[dict]:
        return self.kb.soc_by_acr.get(acronym)

    def stats(self) -> dict:
        m = self.kb.meta
        out = {"document": self.kb.doc_label, "source": self._source(), "counts": m.get("counts", {}),
               "validation_ok": (m.get("validation") or {}).get("ok")}
        if self.clinical is not None:
            from collections import Counter
            out["clinical_kb"] = {"documents": len(self.clinical.docs), "recommendations": len(self.clinical.recs),
                                  "chunks": len(self.clinical.chunks), "search_units": len(self.clinical.units),
                                  "extraction_status": dict(Counter(r["extraction_status"] for r in self.clinical.recs)),
                                  "clinical_review": {k: self.clinical.review.get(k) for k in ("reviewer", "date")}}
        return out
