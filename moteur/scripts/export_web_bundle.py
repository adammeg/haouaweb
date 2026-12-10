# -*- coding: utf-8 -*-
"""Exporte la base clinique vérifiée vers l'application web HawaeMD (haouaweb).

Sorties :
  <web>/data/clinical-kb/clinical-kb.json      : unités de recherche (recommandations + passages d'information), documents,
                                                  validation clinique, lexique de recherche FR -> EN, empreintes des sources ;
  <web>/tests/fixtures/clinical-parity.json    : réponses du moteur Python aux questions de tests/clinical_questions.json,
                                                  pour vérifier que le portage TypeScript sélectionne les mêmes éléments.

Le texte des recommandations n'est jamais modifié : on exporte le texte retenu par ClinicalKB (version éditeur quand la
validation clinique l'a choisie). Usage :
    python -P -E scripts/export_web_bundle.py ../../haouaweb
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from hawaemd_rag.clinical import (  # noqa: E402
    GROUPING_TYPES, REVIEWED_PREFIXES, ClinicalKB, ClinicalResponder)

CLIN_DIR = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")
LEXICON = os.path.join(ROOT, "data", "clinical_kb", "retrieval_lexicon_fr_en.json")
QUESTIONS = os.path.join(ROOT, "tests", "clinical_questions.json")
INPUTS = ["recommendations.jsonl", "clinical_chunks.jsonl", "source_documents.jsonl", "clinical_review.json"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git_commit():
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10)
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "data/clinical_kb"], capture_output=True,
                               text=True, timeout=10).stdout.strip()
        return out.stdout.strip() + ("+donnees-non-commitees" if dirty else "")
    except OSError:
        return "inconnu"


def reviewed(ckb, item_id):
    return ckb.decisions.get(item_id, "").startswith(REVIEWED_PREFIXES)


def export_units(ckb):
    """Mêmes unités que ClinicalKB._units, avec les champs d'affichage nécessaires à la citation."""
    units = []
    for r in ckb.recs:
        rid = r["recommendation_id"]
        pub = ckb.publisher_preferred(rid)
        units.append({
            "kind": "rec", "id": rid,
            "question": r.get("clinical_question") or "",
            "pathologyId": r.get("pathology_id"), "pathology": r.get("pathology_name") or "",
            "text": r["publisher_text"] if pub else r["recommendation_text"],
            "medication": " ".join(r.get("medication") or []),
            "society": r.get("source_society") or "", "docId": r["source_document_id"],
            "number": r.get("recommendation_number"), "page": r.get("source_page"),
            "grade": r.get("recommendation_grade"), "level": r.get("evidence_level"),
            "status": r.get("extraction_status"), "reviewed": reviewed(ckb, rid),
            "publisherVersion": pub, "divergences": r.get("divergences") or None,
            "language": r.get("language"),
        })
    for c in ckb.chunks:
        if c["chunk_type"] in GROUPING_TYPES:
            continue
        units.append({
            "kind": "info", "id": c["chunk_id"], "chunkType": c["chunk_type"],
            "question": c.get("clinical_question") or "",
            "pathologyId": c.get("pathology_id"), "pathology": c.get("pathology_name") or "",
            "text": c["text"], "society": c.get("source_society") or "", "docId": c["source_document_id"],
            "page": c.get("source_page"), "status": c.get("extraction_status"), "reviewed": reviewed(ckb, c["chunk_id"]),
            "language": c.get("language"),
        })
    return units


def main(web_root):
    ckb = ClinicalKB.load(CLIN_DIR, LEXICON)
    docs = {d: {"title": s.get("document_title"), "version": s.get("document_version"), "society": s.get("source_society"),
                "date": s.get("publication_date"), "url": s.get("source_url")} for d, s in ckb.docs.items()}
    review = ckb.review or {}
    units = export_units(ckb)
    bundle = {
        "version": {
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ragCommit": git_commit(),
            "inputs": {name: sha256(os.path.join(CLIN_DIR, name)) for name in INPUTS},
            "lexicon": sha256(LEXICON),
            "counts": {"units": len(units), "recommendations": sum(u["kind"] == "rec" for u in units),
                       "information": sum(u["kind"] == "info" for u in units), "documents": len(docs)},
        },
        "review": {"reviewer": review.get("reviewer"), "date": review.get("date"),
                   "licence": (review.get("licences") or {}).get("status")},
        "lexicon": ckb.lexicon,
        "documents": docs,
        "units": units,
    }
    out_dir = os.path.join(web_root, "data", "clinical-kb")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "clinical-kb.json"), "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, separators=(",", ":"))
    # Petit fichier importé à la compilation : la version entre dans la clé de cache des réponses de Hawae.
    version_file = os.path.join(web_root, "src", "lib", "rag", "clinical", "kb-version.ts")
    v = {"ragCommit": bundle["version"]["ragCommit"], "generatedAt": bundle["version"]["generatedAt"],
         "recommendations": bundle["version"]["inputs"]["recommendations.jsonl"][:12],
         "chunks": bundle["version"]["inputs"]["clinical_chunks.jsonl"][:12], "counts": bundle["version"]["counts"]}
    with open(version_file, "w", encoding="utf-8") as f:
        f.write("// Fichier généré par hawaemd_rag/scripts/export_web_bundle.py : ne pas modifier à la main.\n")
        f.write("export const CLINICAL_KB_VERSION = " + json.dumps(v, ensure_ascii=False, indent=2) + " as const;\n")

    # Réponses de référence du moteur Python, pour le test de parité du portage TypeScript
    responder = ClinicalResponder(ckb)
    parity = []
    for q in json.load(open(QUESTIONS, encoding="utf-8")):
        a = responder.answer(q["q"])
        parity.append({"q": q["q"], "status": a.status, "items": a.items, "expected": q.get("any_ids") or [],
                       "doc": q.get("doc")})
    fix_dir = os.path.join(web_root, "tests", "fixtures")
    os.makedirs(fix_dir, exist_ok=True)
    with open(os.path.join(fix_dir, "clinical-parity.json"), "w", encoding="utf-8") as f:
        json.dump({"version": bundle["version"], "answers": parity}, f, ensure_ascii=False, indent=1)
    print(json.dumps(bundle["version"]["counts"]), "->", out_dir)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage : export_web_bundle.py <racine du projet haouaweb>")
    main(os.path.abspath(sys.argv[1]))
