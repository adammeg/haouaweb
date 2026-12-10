# -*- coding: utf-8 -*-
"""Exécution du jeu de questions de référence (rédigé d'après le contenu du document)."""
import json
from collections import defaultdict

from .textnorm import fold


def _norm(s: str) -> str:
    return " ".join(fold(s).split())


def check_case(svc, case: dict) -> tuple:
    res = svc.ask(case["q"])
    exp = case["expect"]
    text = res["text"]
    why = []
    if not res["guardrails"]["grounded"]:
        why.append("réponse non ancrée : %s" % res["guardrails"]["ungrounded_tokens"])
    allowed = exp["status"] if isinstance(exp["status"], list) else [exp["status"]]
    if res["status"] not in allowed:
        why.append("statut %s attendu %s" % (res["status"], allowed))
    for i in exp.get("ids", []):
        if i not in text:
            why.append("identifiant absent : %s" % i)
    if exp.get("first_id"):
        import re
        found = re.findall(r"\b(?:OB|GY|ON|PM|EC)-\d{2}\b", text)
        if not found or found[0] != exp["first_id"]:
            why.append("première fiche %s attendue %s" % (found[:1], exp["first_id"]))
    nt = _norm(text)
    for c in exp.get("contains", []):
        if _norm(c) not in nt:
            why.append("texte absent : %s" % c)
    for c in exp.get("not_contains", []):
        if _norm(c) in nt:
            why.append("texte interdit présent : %s" % c)
    return (not why), why, res


def run_golden(svc, path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        cases = json.load(f)
    by = defaultdict(lambda: {"passed": 0, "total": 0})
    failures, passed = [], 0
    for c in cases:
        ok, why, res = check_case(svc, c)
        by[c["type"]]["total"] += 1
        if ok:
            by[c["type"]]["passed"] += 1
            passed += 1
        else:
            failures.append({"q": c["q"], "type": c["type"], "why": "; ".join(why), "status": res["status"]})
    return {"total": len(cases), "passed": passed, "by_type": dict(sorted(by.items())), "failures": failures}
