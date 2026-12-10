# -*- coding: utf-8 -*-
"""Enveloppe FastAPI facultative (nécessite `pip install fastapi uvicorn`).

    uvicorn hawaemd_rag.api_fastapi:app --port 8765

Note : ce module n'a pas pu être exécuté dans l'environnement de fabrication (FastAPI non installé hors ligne).
Le cœur (`RagService`) et le serveur standard (`server.py`) sont, eux, couverts par les tests.
"""
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .service import RagService

KB_DIR = os.environ.get("HAWAEMD_KB_DIR", os.path.join(os.path.dirname(__file__), "..", "..", "data", "kb"))
service = RagService.from_dir(KB_DIR)
app = FastAPI(title="HawaeMD RAG", version="1.0.0")


class AskBody(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    use_llm: bool = False


@app.get("/health")
def health():
    return {"status": "ok", "document": service.kb.doc_label}


@app.get("/stats")
def stats():
    return service.stats()


@app.get("/entries/{entry_id}")
def entry(entry_id: str):
    e = service.entry(entry_id.upper())
    if not e:
        raise HTTPException(404, "entrée inconnue")
    return e


@app.get("/societies/{acronym}")
def society(acronym: str):
    s = service.society(acronym)
    if not s:
        raise HTTPException(404, "société inconnue")
    return s


@app.post("/ask")
def ask(body: AskBody):
    return service.ask(body.question, use_llm=body.use_llm)
