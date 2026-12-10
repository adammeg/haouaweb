# -*- coding: utf-8 -*-
"""Ligne de commande : build | validate | ask | eval | serve | stats"""
import argparse
import json
import os
import sys

from .kb import KnowledgeBase
from .service import RagService

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_PDF = os.path.join(ROOT, "data", "source", "HawaeMD_Referentiel_Pathologies_Societes_Savantes_RAG.pdf")
DEFAULT_KB = os.path.join(ROOT, "data", "kb")
DEFAULT_CLINICAL = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")
DEFAULT_GOLDEN = os.path.join(ROOT, "tests", "golden_questions.json")
DEFAULT_REPORTS = os.path.join(ROOT, "reports")


def cmd_build(a) -> int:
    kb = KnowledgeBase.from_pdf(a.pdf)
    kb.save(a.out)
    rep = kb.meta["validation"]
    os.makedirs(a.reports, exist_ok=True)
    with open(os.path.join(a.reports, "validation_ingestion.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    print("Base construite : %s" % a.out)
    print("  pathologies %d · sociétés %d · sections %d · règles de version %d · métadonnées %d · sources transversales %d · notes %d"
          % (len(kb.pathologies), len(kb.societies), len(kb.sections), len(kb.versions), len(kb.metafields),
             len(kb.transversal), len(kb.notes)))
    print("  unités de recherche : %d" % len(kb.chunks))
    print("Validation : %s — %d contrôles, %d erreur(s), %d avertissement(s)"
          % ("OK" if rep["ok"] else "ÉCHEC", rep["checks_total"], rep["errors"], rep["warnings"]))
    for c in rep["checks"]:
        if not c["ok"]:
            print("  [%s] %s : %s" % ("ERREUR" if c["severity"] == "error" else "avertissement", c["name"], c["detail"]))
    return 0 if rep["ok"] else 1


def cmd_validate(a) -> int:
    kb = KnowledgeBase.from_pdf(a.pdf)
    rep = kb.meta["validation"]
    print(json.dumps(rep, ensure_ascii=False, indent=2) if a.json else
          "Validation : %s (%d contrôles, %d erreurs, %d avertissements)" % ("OK" if rep["ok"] else "ÉCHEC", rep["checks_total"], rep["errors"], rep["warnings"]))
    return 0 if rep["ok"] else 1


def _svc(a):
    """Service avec la base clinique, sauf --referentiel-seul."""
    return RagService.from_dir(a.kb, clinical_dir=None if getattr(a, "referentiel_seul", False) else a.clinical)


def cmd_ask(a) -> int:
    svc = _svc(a)
    res = svc.ask(a.question)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(res["text"])
        print("\n[statut : %s · intention : %s · confiance : %.2f · ancrage : %s]"
              % (res["status"], res["intent"], res["confidence"], "OK" if res["guardrails"]["grounded"] else "BLOQUÉ"))
    return 0


def cmd_eval(a) -> int:
    from .evalrun import run_golden
    svc = RagService.from_dir(a.kb)
    rep = run_golden(svc, a.golden)
    os.makedirs(a.reports, exist_ok=True)
    with open(os.path.join(a.reports, "evaluation_golden.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    print("Jeu d'évaluation : %d questions — réussite %d/%d (%.1f %%)" % (rep["total"], rep["passed"], rep["total"], 100.0 * rep["passed"] / rep["total"]))
    for k, v in rep["by_type"].items():
        print("  %-22s %d/%d" % (k, v["passed"], v["total"]))
    for fail in rep["failures"]:
        print("  ÉCHEC :", fail["q"], "->", fail["why"])
    return 0 if rep["passed"] == rep["total"] else 1


def cmd_serve(a) -> int:
    from .server import serve
    serve(_svc(a), a.host, a.port)
    return 0


def cmd_stats(a) -> int:
    print(json.dumps(_svc(a).stats(), ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="hawaemd_rag", description="RAG médical ancré dans le référentiel HawaeMD")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="ingère le PDF, valide et écrit la base JSONL")
    b.add_argument("--pdf", default=DEFAULT_PDF); b.add_argument("--out", default=DEFAULT_KB); b.add_argument("--reports", default=DEFAULT_REPORTS)
    b.set_defaults(fn=cmd_build)
    v = sub.add_parser("validate", help="valide le PDF sans écrire de base")
    v.add_argument("--pdf", default=DEFAULT_PDF); v.add_argument("--json", action="store_true"); v.set_defaults(fn=cmd_validate)
    k = sub.add_parser("ask", help="pose une question")
    k.add_argument("question"); k.add_argument("--kb", default=DEFAULT_KB); k.add_argument("--json", action="store_true")
    k.set_defaults(fn=cmd_ask)
    e = sub.add_parser("eval", help="exécute le jeu de questions de référence")
    e.add_argument("--kb", default=DEFAULT_KB); e.add_argument("--golden", default=DEFAULT_GOLDEN); e.add_argument("--reports", default=DEFAULT_REPORTS)
    e.set_defaults(fn=cmd_eval)
    s = sub.add_parser("serve", help="démarre l'API HTTP (bibliothèque standard)")
    s.add_argument("--kb", default=DEFAULT_KB); s.add_argument("--host", default="127.0.0.1"); s.add_argument("--port", type=int, default=8765)
    s.set_defaults(fn=cmd_serve)
    t = sub.add_parser("stats", help="effectifs et empreinte de la source")
    t.add_argument("--kb", default=DEFAULT_KB); t.set_defaults(fn=cmd_stats)
    for sp in (k, s, t):
        sp.add_argument("--clinical", default=DEFAULT_CLINICAL, help="dossier de la base clinique (recommandations 2025-2026)")
        sp.add_argument("--referentiel-seul", action="store_true", help="répondre à partir du référentiel seul, sans la base clinique")
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
