# -*- coding: utf-8 -*-
"""Posologies citées (décision du relecteur clinique du 09/12/2026 : afficher les doses quand une source de la base
les donne, avec leur source).

Principe : le moteur ne calcule ni n'adapte aucune dose. Une entrée du registre (`data/clinical_engine/dosing/*.json`)
recopie MOT POUR MOT un passage d'une recommandation ou d'un chunk VERIFIED qui contient une posologie, et le rattache à
une ou plusieurs règles. Contrôles au chargement : source connue et utilisable, citation retrouvée telle quelle dans le
texte de la source (seule la forme Unicode des accents est tolérée), au moins un chiffre, règles rattachées connues,
condition d'affichage (`when`) limitée aux données qualitatives (oui/non, listes, phase) : aucun seuil numérique.
Signature du relecteur propre à chaque entrée (`sign-rule DOSE-…`), comme pour les règles.

Affichage : sous la recommandation de la règle, seulement si la recommandation n'est pas suspendue (contre-indications
non documentées) ; une condition `when` fausse masque l'entrée, une condition inconnue l'affiche avec la mention
« situation non précisée ».
"""
import json
import os
import re
import unicodedata
from typing import Dict, List, Optional

from .context import DEFAULT_DIR
from .rules import Evaluator, content_sha256

REQUIRED = ("dose_id", "version", "rule_ids", "label", "source_ref", "quote", "status")
WHEN_OPS = {"is_true", "is_false", "in", "known"}
STATUSES = {"pending_validation", "validated", "deprecated"}


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def quote_in_source(quote: str, text: str) -> bool:
    """Citation exacte (espaces multiples réduits, forme Unicode normalisée) : pas de normalisation des chiffres ni de
    la ponctuation, pour qu'une dose altérée soit rejetée."""
    sq = re.sub(r"\s+", " ", _nfc(quote)).strip()
    st = re.sub(r"\s+", " ", _nfc(text))
    return bool(sq) and sq in st


def _check_when(node, vd, errs: List[str]):
    if not isinstance(node, dict):
        errs.append("condition when invalide")
        return
    for k in ("all", "any"):
        if k in node:
            for x in node[k]:
                _check_when(x, vd, errs)
            return
    if "not" in node:
        _check_when(node["not"], vd, errs)
        return
    var, op = node.get("var"), node.get("op")
    if var == "phase":
        if op != "==" or node.get("value") not in ("antenatal", "postnatal", "none"):
            errs.append("condition sur la phase invalide")
        return
    if var not in vd:
        errs.append("variable inconnue dans when : %s" % var)
    if op not in WHEN_OPS:
        errs.append("opérateur non autorisé dans when (aucun seuil numérique) : %s" % op)
    if op == "in" and not isinstance(node.get("values"), list):
        errs.append("when « in » sans liste de valeurs")


def check_entry(e: dict, sources, vd, rule_ids) -> List[str]:
    errs = ["champ manquant : %s" % k for k in REQUIRED if k not in e]
    if errs:
        return errs
    if e["status"] not in STATUSES:
        errs.append("statut inconnu : %s" % e["status"])
    unknown = [r for r in e["rule_ids"] if r not in rule_ids]
    if unknown:
        errs.append("règle(s) inconnue(s) ou refusée(s) : %s" % ", ".join(unknown))
    for ref, quote in [(e["source_ref"], e["quote"])] + [(c.get("source_ref"), c.get("quote")) for c in e.get("caveats", [])]:
        s = sources.get(ref)
        if s is None:
            errs.append("source inconnue : %s" % ref)
        elif not s["usable"]:
            errs.append("source non vérifiée : %s (%s)" % (ref, s["status"]))
        elif not quote_in_source(quote, s["text"]):
            errs.append("citation introuvable telle quelle dans %s : « %s »" % (ref, (quote or "")[:80]))
    if not re.search(r"\d", e["quote"]):
        errs.append("la citation ne contient aucune posologie chiffrée")
    if "when" in e:
        _check_when(e["when"], vd, errs)
    for v in e.get("contraindication_checks", []):
        if v not in vd or vd[v].get("type") != "boolean":
            errs.append("vérification de contre-indication inconnue ou non booléenne : %s" % v)
    return errs   # contenu modifié après signature : chargé, mais traité comme en attente (effective_status)


def effective_status(e: dict) -> str:
    if e["status"] == "validated" and e.get("validated_sha256") == content_sha256(e) and e.get("reviewer"):
        return "validated"
    if e["status"] == "deprecated":
        return "deprecated"
    return "pending_validation"


class DosingRepository:
    def __init__(self, entries: List[dict], rejected: List[dict]):
        self.entries = entries
        self.rejected = rejected
        self.by_rule: Dict[str, List[dict]] = {}
        for e in entries:
            for rid in e["rule_ids"]:
                self.by_rule.setdefault(rid, []).append(e)

    @classmethod
    def load(cls, sources, vd, rule_ids, base_dir: str = DEFAULT_DIR):
        folder = os.path.join(base_dir, "dosing")
        entries, rejected, seen = [], [], set()
        if not os.path.isdir(folder):   # révision antérieure au registre (assess --rules-rev) : aucune posologie
            return cls(entries, rejected)
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".json"):
                continue
            with open(os.path.join(folder, fn), encoding="utf-8") as f:
                data = json.load(f)
            for e in data.get("entries", []):
                errs = check_entry(e, sources, vd, rule_ids)
                if e.get("dose_id") in seen:
                    errs.append("identifiant en double")
                if errs:
                    rejected.append({"dose_id": e.get("dose_id"), "file": fn, "errors": errs})
                    continue
                seen.add(e["dose_id"])
                e = dict(e, _sha256=content_sha256(e), _effective_status=effective_status(e), _file=fn)
                if e["_effective_status"] != "deprecated":
                    entries.append(e)
        return cls(entries, rejected)

    def for_rule(self, rule_id: str, ctx, sources, include_pending: bool) -> List[dict]:
        out = []
        for e in self.by_rule.get(rule_id, []):
            if not include_pending and e["_effective_status"] != "validated":
                continue
            shown = True if "when" not in e else Evaluator(ctx).check(e["when"])
            if shown is False:
                continue
            src = sources.citation(e["source_ref"])
            out.append({"dose_id": e["dose_id"], "label": e["label"], "quote": e["quote"],
                        "source": {k: src.get(k) for k in ("ref", "source_document_id", "source_society", "document_title",
                                                           "document_version", "source_page", "recommendation_grade")},
                        "caveats": [{"quote": c["quote"], "source_ref": c["source_ref"]} for c in e.get("caveats", [])],
                        "contraindication_checks": list(e.get("contraindication_checks", [])),
                        "situation": "non précisée (données manquantes)" if shown is None else "correspond aux données",
                        "validation_status": e["_effective_status"],
                        "notice": "Posologie citée telle qu'imprimée dans la source ; non calculée ni adaptée par le moteur "
                                  "(poids, fonction rénale, interactions, grossesse et allaitement à vérifier par le médecin)."})
        return out
