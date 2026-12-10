# -*- coding: utf-8 -*-
"""Évaluation de la couche clinique : tests/clinical_questions.json (questions en français, réponses attendues tirées des
données). Réussite = statut ok, intention clinique, réponse ancrée, au moins un identifiant attendu parmi les éléments
cités, et les chaînes attendues présentes. Écrit reports/evaluation_clinique.json."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from hawaemd_rag.cli import DEFAULT_CLINICAL, DEFAULT_KB  # noqa: E402
from hawaemd_rag.service import RagService  # noqa: E402


def run(path=os.path.join(ROOT, "tests", "clinical_questions.json")):
    svc = RagService.from_dir(DEFAULT_KB, clinical_dir=DEFAULT_CLINICAL)
    rows, ok = [], 0
    for g in json.load(open(path, encoding="utf-8")):
        r = svc.ask(g["q"])
        items = r["guardrails"].get("clinical_items") or []
        hit = any(i in items for i in g["any_ids"])
        cont = all(c in r["text"] for c in g.get("contains", [])) and (
            not g.get("contains_any") or any(c in r["text"] for c in g["contains_any"]))
        passed = r["status"] == "ok" and r["intent"] == "clinical" and r["guardrails"]["grounded"] and hit and cont
        ok += passed
        rows.append({"q": g["q"], "passed": passed, "items": items, "expected_any": g["any_ids"], "status": r["status"],
                     "intent": r["intent"], "grounded": r["guardrails"]["grounded"]})
    rep = {"total": len(rows), "passed": ok, "rows": rows}
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    json.dump(rep, open(os.path.join(ROOT, "reports", "evaluation_clinique.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rep


if __name__ == "__main__":
    rep = run(*(sys.argv[1:2]))
    for r in rep["rows"]:
        if not r["passed"]:
            print("ÉCHEC", r["q"], "->", r["items"][:6], r["status"], r["intent"])
    print("Couche clinique : %d/%d" % (rep["passed"], rep["total"]))
