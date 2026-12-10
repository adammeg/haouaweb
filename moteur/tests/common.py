# -*- coding: utf-8 -*-
import copy
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from hawaemd_rag.ingest import parse_pdf          # noqa: E402
from hawaemd_rag.kb import KnowledgeBase          # noqa: E402
from hawaemd_rag.service import RagService        # noqa: E402

PDF = os.path.join(ROOT, "data", "source", "HawaeMD_Referentiel_Pathologies_Societes_Savantes_RAG.pdf")
GOLDEN = os.path.join(ROOT, "tests", "golden_questions.json")
HELDOUT = os.path.join(ROOT, "tests", "heldout_questions.json")

_cache = {}


def parsed():
    if "parsed" not in _cache:
        _cache["parsed"] = parse_pdf(PDF)
    return _cache["parsed"]


def parsed_copy():
    return json.loads(json.dumps(parsed()))


def kb_dir():
    if "kb_dir" not in _cache:
        d = tempfile.mkdtemp(prefix="hawaemd_kb_")
        KnowledgeBase.from_pdf(PDF).save(d)
        _cache["kb_dir"] = d
    return _cache["kb_dir"]


def service():
    if "svc" not in _cache:
        _cache["svc"] = RagService.from_dir(kb_dir())
    return _cache["svc"]
