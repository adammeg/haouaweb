# -*- coding: utf-8 -*-
"""Base de connaissances : enregistrements normalisés + unités de recherche (chunks) + sérialisation."""
import json
import os
import re
from typing import Dict, List, Optional

from .ingest import parse_pdf
from .schema import PATHOLOGY_SCHEMA, SOCIETY_SCHEMA
from .validate import validate

KB_FILES = {
    "pathologies": "pathologies.jsonl",
    "societies": "societes.jsonl",
    "sections": "sections.jsonl",
    "versions": "versions.jsonl",
    "metafields": "metadonnees.jsonl",
    "transversal": "sources_transversales.jsonl",
    "notes": "notes.jsonl",
}
SCHEMA_VERSION = "1.0"


def _write_jsonl(path: str, rows: List[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def _read_jsonl(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def build_sections(parsed: dict) -> List[dict]:
    """Fusionne lignes du sommaire et bandeaux de section."""
    first = {}
    for b in parsed["section_banners"]:
        first.setdefault(b["code"], b)
    part_title = {p["num"]: p["title"] for p in parsed["toc"]["parts"]}
    out = []
    for s in parsed["toc"]["sections"]:
        b = first[s["code"]]
        out.append({"id": "SEC:" + s["code"], "kind": "section", "code": s["code"], "title": s["title"],
                    "pivots": s["pivots"], "count": s["count"], "page": s["page"],
                    "part_num": b["part_num"], "part_title": part_title.get(b["part_num"])})
    return out


class KnowledgeBase:
    def __init__(self, data: dict):
        self.meta = data["meta"]
        self.pathologies: List[dict] = data["pathologies"]
        self.societies: List[dict] = data["societies"]
        self.sections: List[dict] = data["sections"]
        self.versions: List[dict] = data["versions"]
        self.metafields: List[dict] = data["metafields"]
        self.transversal: List[dict] = data["transversal"]
        self.notes: List[dict] = data["notes"]
        self.path_by_id: Dict[str, dict] = {p["id"]: p for p in self.pathologies}
        self.soc_by_acr: Dict[str, dict] = {s["acronym"]: s for s in self.societies}
        self.sec_by_code: Dict[str, dict] = {s["code"]: s for s in self.sections}
        self.chunks: List[dict] = self._build_chunks()
        self.chunk_by_ref: Dict[str, dict] = {c["ref_id"]: c for c in self.chunks}

    # ------------------------------------------------------------ construction / E-S
    @classmethod
    def from_pdf(cls, pdf_path: str, validate_kb: bool = True):
        parsed = parse_pdf(pdf_path)
        report = validate(parsed, pdf_path) if validate_kb else None
        data = {
            "meta": {"schema_version": SCHEMA_VERSION, "parser_version": parsed["parser_version"],
                     "source": parsed["source"], "cover": parsed["cover"], "declared": parsed["declared"],
                     "parts": parsed["toc"]["parts"], "annexes": parsed["toc"]["annexes"],
                     "anomalies": parsed["anomalies"], "validation": report},
            "pathologies": parsed["pathologies"], "societies": parsed["societies"],
            "sections": build_sections(parsed), "versions": parsed["versions"],
            "metafields": parsed["metafields"], "transversal": parsed["transversal"], "notes": parsed["notes"],
        }
        return cls(data)

    def save(self, out_dir: str) -> None:
        os.makedirs(out_dir, exist_ok=True)
        for attr, fname in KB_FILES.items():
            _write_jsonl(os.path.join(out_dir, fname), getattr(self, attr))
        _write_jsonl(os.path.join(out_dir, "chunks.jsonl"), self.chunks)
        with open(os.path.join(out_dir, "schema_pathologie.json"), "w", encoding="utf-8") as f:
            json.dump({"pathology": PATHOLOGY_SCHEMA, "society": SOCIETY_SCHEMA}, f, ensure_ascii=False, indent=2)
        counts = {k: len(getattr(self, k)) for k in KB_FILES}
        counts["chunks"] = len(self.chunks)
        manifest = dict(self.meta)
        manifest["counts"] = counts
        with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)

    @classmethod
    def load(cls, kb_dir: str):
        with open(os.path.join(kb_dir, "manifest.json"), encoding="utf-8") as f:
            meta = json.load(f)
        data = {"meta": meta}
        for attr, fname in KB_FILES.items():
            data[attr] = _read_jsonl(os.path.join(kb_dir, fname))
        return cls(data)

    # ------------------------------------------------------------ accès
    def society_name(self, acr: str) -> Optional[str]:
        s = self.soc_by_acr.get(acr)
        return s["name"] if s else None

    def find_note(self, contains: str) -> Optional[dict]:
        for n in self.notes:
            if contains in n["text"]:
                return n
        return None

    @property
    def doc_label(self) -> str:
        c = self.meta["cover"]
        return "%s (version %s, %s)" % (c["title"], c["version"], c["date"])

    # ------------------------------------------------------------ unités de recherche
    def _build_chunks(self) -> List[dict]:
        ch: List[dict] = []
        for e in self.pathologies:
            names = [self.society_name(a) or a for a in e["primary_sources"] + e["complementary_sources"]]
            ch.append({
                "chunk_id": "C:" + e["id"], "kind": "pathology", "ref_id": e["id"], "page": e["page"], "title": e["title"],
                "fields": [[e["title"], 3.0], [e["scope"], 2.0], [e["id"], 2.0], [e["section_title"], 1.0],
                           [e["part_title"] or "", 0.5],
                           [" ".join(e["primary_sources"] + e["complementary_sources"]), 1.0], [" ".join(names), 0.5]]
                          + [[d["text"], 1.0] for d in e["documents"]],
                "core": " ".join([e["title"], e["scope"]]),
            })
        for s in self.societies:
            ch.append({"chunk_id": "C:" + s["id"], "kind": "society", "ref_id": s["id"], "page": s["page"],
                       "title": s["acronym"],
                       "fields": [[s["acronym"], 4.0], [s["name"], 3.0], [s["usage"], 1.5], [s["scope_label"], 0.5]],
                       "core": " ".join([s["acronym"], s["name"]])})
        for s in self.sections:
            ch.append({"chunk_id": "C:" + s["id"], "kind": "section", "ref_id": s["id"], "page": s["page"],
                       "title": s["title"],
                       "fields": [[s["code"], 3.0], [s["title"], 3.0], [" ".join(s["pivots"]), 1.0],
                                  [s["part_title"] or "", 1.0]],
                       "core": " ".join([s["code"], s["title"]])})
        for v in self.versions:
            ch.append({"chunk_id": "C:" + v["id"], "kind": "version_rule", "ref_id": v["id"], "page": v["page"],
                       "title": v["theme"],
                       "fields": [[v["theme"], 3.0], [v["old_reference"], 1.5], [v["preferred_reference"], 2.0],
                                  [v["status"], 0.5]], "core": " ".join([v["theme"], v["preferred_reference"]])})
        for m in self.metafields:
            ch.append({"chunk_id": "C:" + m["id"], "kind": "metadata_field", "ref_id": m["id"], "page": m["page"],
                       "title": m["field"],
                       "fields": [[m["field"], 3.0], [m["content"], 1.5], [m["example"], 1.0]],
                       "core": " ".join([m["field"], m["content"]])})
        for t in self.transversal:
            ch.append({"chunk_id": "C:" + t["id"], "kind": "transversal_source", "ref_id": t["id"], "page": t["page"],
                       "title": t["source"],
                       "fields": [[t["category"], 2.0], [t["source"], 3.0], [t["usage"], 1.5]],
                       "core": " ".join([t["category"], t["source"], t["usage"]])})
        for n in self.notes:
            ch.append({"chunk_id": "C:" + n["id"], "kind": "note", "ref_id": n["id"], "page": n["page"],
                       "title": n["heading"] or "",
                       "fields": [[n["heading"] or "", 2.0], [n["text"], 1.0]],
                       "core": " ".join([n["heading"] or "", n["text"]])})
        return ch

    # ------------------------------------------------------------ filtres structurés
    def entries_where(self, part: str = None, section: str = None, priority: int = None,
                      society: str = None, role: str = None) -> List[dict]:
        out = []
        for e in self.pathologies:
            if part and e["part_num"] != part:
                continue
            if section and e["section_code"] != section:
                continue
            if priority and e["priority"] != priority:
                continue
            if society:
                prim, comp = society in e["primary_sources"], society in e["complementary_sources"]
                if role == "primary" and not prim:
                    continue
                if role == "complementary" and not comp:
                    continue
                if role is None and not (prim or comp):
                    continue
            out.append(e)
        return out

    def documents_of(self, org: str) -> List[dict]:
        """Lignes de documents dont l'organisme (préfixe avant « – ») contient l'acronyme demandé."""
        hits = []
        for e in self.pathologies:
            for d in e["documents"]:
                if org_in_prefix(d["text"], org):
                    hits.append({"entry": e, "doc": d})
        return hits


_PREFIX_SPLIT = re.compile(r"\s[\u2013\-]\s")
_TOKEN_SPLIT = re.compile(r"[/\s\u00b7\u2013\-,()]+")


def doc_prefix(text: str) -> str:
    return _PREFIX_SPLIT.split(text, 1)[0]


def org_in_prefix(text: str, org: str) -> bool:
    prefix = doc_prefix(text)
    if " " in org:
        return org in prefix
    return org in [t for t in _TOKEN_SPLIT.split(prefix) if t]
