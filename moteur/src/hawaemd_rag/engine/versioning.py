# -*- coding: utf-8 -*-
"""Versionnement des règles : historique par règle et retour arrière reproductible.

Les fichiers de `data/clinical_engine/` sont versionnés par git. Ce module :
  * `history(rule_id)` : chaque commit où la règle (ou la présentation DDX-…) a changé, avec version, statut,
    relecteur et empreinte du contenu ;
  * `materialize(rev)` : extrait les règles et présentations de `data/clinical_engine/` telles qu'elles étaient à une
    révision git, pour réévaluer un cas avec le jeu de règles de l'époque (`assess --rules-rev`). Le dictionnaire de
    variables, le code des scores et les sources restent ceux de la version actuelle : signalé dans le résultat.
Aucune écriture dans le dépôt ; git est appelé en lecture seule.
"""
import json
import os
import subprocess
import tempfile
from typing import List, Optional

from .context import DEFAULT_DIR
from .rules import content_sha256

ROOT = os.path.abspath(os.path.join(DEFAULT_DIR, "..", ".."))
DATA_REL = "data/clinical_engine"
REQUIRED_FILES = ("evidence_policy.json",)
CODE_COUPLED_FILES = ("variables.json",)   # lu par le code actuel (scores, contradictions) : toujours la version actuelle


def _git(*args) -> str:
    return subprocess.run(["git", "-C", ROOT] + list(args), check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def _files_at(rev: str) -> List[str]:
    return [p for p in _git("ls-tree", "-r", "--name-only", rev, "--", DATA_REL).splitlines() if p.endswith(".json")]


def history(item_id: str) -> List[dict]:
    is_ddx = item_id.startswith("DDX-")
    key, list_key = ("presentation_id", "presentations") if is_ddx else ("rule_id", "rules")
    folder = DATA_REL + ("/presentations" if is_ddx else "/rules")
    out, last = [], None
    revs = _git("log", "--reverse", "--format=%H %ad %s", "--date=short", "--", folder).splitlines()
    for line in revs:
        rev, date, subject = line.split(" ", 2)
        found = None
        for path in _files_at(rev):
            if not path.startswith(folder + "/"):
                continue
            data = json.loads(_git("show", "%s:%s" % (rev, path)))
            found = next((x for x in data.get(list_key, []) if x.get(key) == item_id), None)
            if found:
                break
        if found is None:
            continue
        sha = content_sha256(found)
        state = (found.get("version"), found.get("status"), sha)
        if state != last:
            out.append({"commit": rev[:7], "date": date, "subject": subject, "version": found.get("version"),
                        "status": found.get("status"), "reviewer": found.get("reviewer"),
                        "reviewed_at": found.get("reviewed_at"), "content_sha256": sha[:16]})
            last = state
    return out


def materialize(rev: str, into: Optional[str] = None) -> dict:
    """Copie `data/clinical_engine` à la révision `rev`. Fichiers absents à cette révision et indispensables au
    chargement (variables, politique de preuves) : copie de la version actuelle, listée dans `fallback_files`."""
    full = _git("rev-parse", "--verify", rev + "^{commit}").strip()
    d = into or tempfile.mkdtemp(prefix="hawaemd_rules_%s_" % full[:7])
    files = _files_at(full)
    for path in files:
        dest = os.path.join(d, os.path.relpath(path, DATA_REL))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(_git("show", "%s:%s" % (full, path)))
    fallback = []
    for fn in CODE_COUPLED_FILES:
        with open(os.path.join(DEFAULT_DIR, fn), encoding="utf-8") as src, open(os.path.join(d, fn), "w", encoding="utf-8") as dst:
            dst.write(src.read())
    for fn in REQUIRED_FILES:
        if not os.path.exists(os.path.join(d, fn)):
            with open(os.path.join(DEFAULT_DIR, fn), encoding="utf-8") as src, open(os.path.join(d, fn), "w", encoding="utf-8") as dst:
                dst.write(src.read())
            fallback.append(fn)
    os.makedirs(os.path.join(d, "rules"), exist_ok=True)
    return {"rev": full, "dir": d, "files": len(files), "fallback_files": fallback,
            "current_files": list(CODE_COUPLED_FILES),
            "note": "Règles et présentations de la révision ; dictionnaire de variables, code des scores et base "
                    "clinique actuels (le dictionnaire ne fait que s'enrichir)."}
