# -*- coding: utf-8 -*-
"""Contrôle d'ancrage : tout mot d'une réponse doit provenir du document (ou d'un gabarit fixe).

Ce contrôle s'applique à deux niveaux :
  * en défense en profondeur sur les réponses extractives (il ne doit jamais rien trouver) ;
  * comme vérificateur obligatoire d'une éventuelle réponse produite par un LLM local.
"""
import re
from typing import Iterable, List

from .answer import template_text
from .textnorm import fold, stem, tokens

# mots outils français/anglais tolérés dans une paraphrase (aucun contenu médical)
FUNCTION_WORDS = set("""
ainsi alors apres aussi autre autres avant avec dans donc elle elles encore entre est et il ils indique indiquent
indiquee indiquees mais mentionne mentionnent notamment par parmi pour precise precisent puis sans selon sont sur tout
toute toutes tous une des les aux ces cette cet son ses leur leurs plus moins comme ainsi egalement figure figurent
document documents entree entrees fiche fiches source sources societe societes savante savantes principale principales
complementaire complementaires reference references page pages priorite
""".split())

_QUOTE_RE = re.compile(r"[«\"](.+?)[»\"]")
_ID_RE = re.compile(r"\b(?:OB|GY|ON|PM|EC)-\d{2}\b|\bSOC:[^\s,;]+|\bNOTE-p\d{2}-\d{2}\b|\bVER-\d{2}\b|\bMETA-\d{2}\b|\bTRV-\d{2}\b")


def _flatten(obj) -> Iterable[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield str(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _flatten(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _flatten(v)


def evidence_text(evidence: List[dict]) -> str:
    return " ".join(_flatten(evidence))


def _vocab(texts: Iterable[str]) -> set:
    out = set()
    for t in texts:
        for tok in tokens(t):
            out.add(tok)
            out.add(stem(tok))
    return out


def ungrounded_tokens(answer_text: str, evidence: List[dict], derived: Iterable[str] = (),
                      allow_function_words: bool = False, extra_text: Iterable[str] = ()) -> List[str]:
    """Mots de la réponse absents (a) des éléments cités, (b) des gabarits fixes, (c) des valeurs calculées,
    (d) des textes explicitement autorisés (titre du document, écho de la question pour une abstention)."""
    allowed = _vocab([evidence_text(evidence), template_text(), " ".join(derived), " ".join(extra_text)])
    if allow_function_words:
        allowed |= FUNCTION_WORDS
    bad = []
    for tok in tokens(answer_text):
        if tok in allowed or stem(tok) in allowed or tok.isdigit() and tok in allowed:
            continue
        bad.append(tok)
    return bad


class Verdict:
    def __init__(self, ok: bool, reasons: List[str]):
        self.ok, self.reasons = ok, reasons

    def __bool__(self):
        return self.ok


def verify_llm_answer(text: str, evidence: List[dict], derived: Iterable[str] = (), mode: str = "strict") -> Verdict:
    """Accepte une réponse générée uniquement si elle est entièrement vérifiable dans les éléments fournis."""
    reasons: List[str] = []
    ev_txt = evidence_text(evidence)
    ev_fold = " ".join(fold(ev_txt).split())
    # 1. identifiants cités : doivent exister dans les éléments fournis
    ev_ids = set(_ID_RE.findall(ev_txt)) | {e.get("id") for e in evidence if isinstance(e, dict)}
    for i in _ID_RE.findall(text):
        if i not in ev_ids:
            reasons.append("identifiant inconnu : %s" % i)
    # 2. citations entre guillemets : sous-chaînes exactes des éléments fournis
    for qte in _QUOTE_RE.findall(text):
        if " ".join(fold(qte).split()) not in ev_fold:
            reasons.append("citation non retrouvée : « %s »" % qte[:60])
    # 3. nombres, années, acronymes : tous présents dans les éléments fournis
    allowed = _vocab([ev_txt, template_text(), " ".join(derived)])
    for tok in re.findall(r"\b\d[\w.,-]*\b", text):
        if fold(tok).strip(".,-") not in allowed:
            reasons.append("nombre absent des sources : %s" % tok)
    for tok in re.findall(r"\b[A-Z][A-Za-z]*[A-Z][A-Za-z0-9]*\b", text):
        if fold(tok) not in allowed:
            reasons.append("sigle absent des sources : %s" % tok)
    # 4. vocabulaire : aucun mot de contenu hors sources (mode strict)
    extra = ungrounded_tokens(text, evidence, derived, allow_function_words=True)
    content = [t for t in extra if len(t) >= 4]
    limit = 0 if mode == "strict" else max(1, int(0.05 * max(1, len(tokens(text)))))
    if len(content) > limit:
        reasons.append("mots hors sources : %s" % ", ".join(sorted(set(content))[:8]))
    return Verdict(not reasons, reasons)
