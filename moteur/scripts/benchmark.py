# -*- coding: utf-8 -*-
"""Mesure des temps : ingestion du PDF, construction de l'index, latence des questions (processus unique, CPU)."""
import json
import os
import statistics
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from hawaemd_rag.ingest import parse_pdf                    # noqa: E402
from hawaemd_rag.kb import KnowledgeBase                    # noqa: E402
from hawaemd_rag.service import RagService                  # noqa: E402

PDF = os.path.join(ROOT, "data", "source", "HawaeMD_Referentiel_Pathologies_Societes_Savantes_RAG.pdf")
KB = os.path.join(ROOT, "data", "kb")


def main():
    t = time.perf_counter(); parse_pdf(PDF); t_parse = time.perf_counter() - t
    t = time.perf_counter(); kb = KnowledgeBase.load(KB); t_load = time.perf_counter() - t
    t = time.perf_counter(); svc = RagService(kb); t_index = time.perf_counter() - t
    with open(os.path.join(ROOT, "tests", "golden_questions.json"), encoding="utf-8") as f:
        qs = [c["q"] for c in json.load(f)]
    lat = []
    for q in qs * 3:
        t = time.perf_counter(); svc.ask(q); lat.append((time.perf_counter() - t) * 1000)
    lat.sort()
    out = {"ingestion_pdf_s": round(t_parse, 2), "chargement_base_s": round(t_load, 3), "construction_index_s": round(t_index, 2),
           "questions": len(lat), "latence_ms": {"mediane": round(statistics.median(lat), 1),
                                                  "p95": round(lat[int(0.95 * len(lat)) - 1], 1), "max": round(lat[-1], 1)},
           "unites_indexees": len(kb.chunks)}
    try:
        import resource
        out["memoire_max_mo"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 0)
    except Exception:
        pass
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


if __name__ == "__main__":
    main()
