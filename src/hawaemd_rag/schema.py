# -*- coding: utf-8 -*-
"""Schémas JSON des enregistrements normalisés + mini-validateur (sous-ensemble de JSON Schema, sans dépendance).

Mots-clés pris en charge : type, enum, pattern, minLength, maxLength, minimum, maximum, minItems, items, required,
properties, additionalProperties (false seulement ; `allowUnderscoreKeys` tolère les clés de commentaire « _… »)."""
import re
from typing import Any, List

_ID = r"^(OB|GY|ON|PM|EC)-\d{2}$"

PATHOLOGY_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "Fiche pathologie du référentiel HawaeMD",
    "type": "object",
    "required": ["id", "kind", "part_num", "part_title", "section_code", "section_title", "title", "scope",
                 "primary_sources", "complementary_sources", "documents", "priority", "page"],
    "properties": {
        "id": {"type": "string", "pattern": _ID},
        "kind": {"type": "string", "enum": ["pathology"]},
        "part_num": {"type": "string", "enum": ["1", "2", "3", "4", "5"]},
        "part_title": {"type": "string", "minLength": 1},
        "section_code": {"type": "string", "pattern": r"^((OB|GY|ON)-[A-J]|PM|EC)$"},
        "section_title": {"type": "string", "minLength": 1},
        "title": {"type": "string", "minLength": 1},
        "scope": {"type": "string", "minLength": 1},
        "primary_sources": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1}},
        "complementary_sources": {"type": "array", "items": {"type": "string", "minLength": 1}},
        "documents": {"type": "array", "minItems": 1, "items": {
            "type": "object", "required": ["n", "text", "text_raw", "verified_2024_2026", "anomaly"],
            "properties": {"n": {"type": "integer", "minimum": 1}, "text": {"type": "string", "minLength": 1},
                           "text_raw": {"type": "string", "minLength": 1}, "verified_2024_2026": {"type": "boolean"},
                           "anomaly": {"type": ["string", "null"]}}}},
        "priority": {"type": "integer", "enum": [1, 2, 3]},
        "page": {"type": "integer", "minimum": 1},
    },
}

SOCIETY_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "Société savante ou organisme du glossaire",
    "type": "object",
    "required": ["id", "kind", "acronym", "name", "scope", "scope_label", "usage", "page"],
    "properties": {
        "id": {"type": "string", "pattern": r"^SOC:.+"}, "kind": {"type": "string", "enum": ["society"]},
        "acronym": {"type": "string", "minLength": 1}, "name": {"type": "string", "minLength": 1},
        "scope": {"type": "string", "enum": ["FR", "TN", "EU", "INT", "UK", "US", "CA"]},
        "scope_label": {"type": "string", "minLength": 1}, "usage": {"type": "string", "minLength": 1},
        "page": {"type": "integer", "minimum": 1},
    },
}

_TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "array": list, "object": dict,
          "null": type(None)}


def check(schema: dict, inst: Any, path: str = "$") -> List[str]:
    """Rend la liste des violations (vide si conforme)."""
    errs: List[str] = []
    t = schema.get("type")
    if t:
        names = t if isinstance(t, list) else [t]
        ok = any(isinstance(inst, _TYPES[n]) and not (n in ("integer", "number") and isinstance(inst, bool)) for n in names)
        if not ok:
            return ["%s : type %s attendu" % (path, t)]
    if "enum" in schema and inst not in schema["enum"]:
        errs.append("%s : valeur hors énumération (%r)" % (path, inst))
    if isinstance(inst, str):
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append("%s : ne respecte pas le motif %s" % (path, schema["pattern"]))
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append("%s : chaîne trop courte" % path)
        if "maxLength" in schema and len(inst) > schema["maxLength"]:
            errs.append("%s : chaîne trop longue" % path)
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            errs.append("%s : inférieur au minimum" % path)
        if "maximum" in schema and inst > schema["maximum"]:
            errs.append("%s : supérieur au maximum" % path)
    if isinstance(inst, list):
        if "minItems" in schema and len(inst) < schema["minItems"]:
            errs.append("%s : trop peu d'éléments" % path)
        if "items" in schema:
            for i, x in enumerate(inst):
                errs += check(schema["items"], x, "%s[%d]" % (path, i))
    if isinstance(inst, dict):
        for k in schema.get("required", []):
            if k not in inst:
                errs.append("%s : champ requis absent (%s)" % (path, k))
        for k, sub in schema.get("properties", {}).items():
            if k in inst:
                errs += check(sub, inst[k], "%s.%s" % (path, k))
        if schema.get("additionalProperties") is False:
            allowed = set(schema.get("properties", {}))
            for k in inst:
                if k not in allowed and not (schema.get("allowUnderscoreKeys") and str(k).startswith("_")):
                    errs.append("%s : champ non prévu (%s)" % (path, k))
    return errs
