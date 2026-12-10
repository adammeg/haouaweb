# -*- coding: utf-8 -*-
"""Module 10 — diagnostic différentiel par présentation clinique (data/clinical_engine/presentations/*.json).

Principes (ARCHITECTURE_CIBLE.md § 6) :
  * chaque hypothèse et chaque élément en faveur ou contre cite une source VERIFIED ; le libellé de l'élément
    (`anchor`) doit figurer mot pour mot dans le texte de sa source (contrôlé au chargement, comme les seuils) ;
  * classement explicite : hypothèses « à ne pas manquer » d'abord, puis nombre d'éléments en faveur ÉTABLIS ; aucune
    probabilité, aucun diagnostic ;
  * pas de fausse réassurance : une hypothèse « à ne pas manquer » n'est jamais écartée, quel que soit le nombre
    d'éléments absents ou contraires ; sa citation de garde (ex. NICE NG126 1.4.8) est toujours affichée ;
  * éléments inconnus listés comme données manquantes ; liste d'hypothèses déclarée non exhaustive.
"""
import json
import os
from typing import Dict, List

from .context import DEFAULT_DIR, PatientContext
from .contracts import PRESENTATION_SCHEMA, validate as validate_schema
from .rules import Evaluator, content_sha256, norm_text, number_forms


def _findings(h: dict, key: str) -> List[dict]:
    return h.get(key, [])


def _leaves(f: dict) -> List[dict]:
    return f["any"] if "any" in f else [f]


def check_presentation(p: dict, sources, vd, rule_ids) -> List[str]:
    errs = ["schéma : %s" % e for e in validate_schema(PRESENTATION_SCHEMA, p)]
    if errs:
        return errs
    for h in p["hypotheses"]:
        refs = {e["ref"] for e in h["evidence"]}
        for ref in sorted(refs) + h.get("investigations", []) + ([h["reassurance_guard_ref"]] if h.get("reassurance_guard_ref") else []):
            s = sources.get(ref)
            if s is None or not s["usable"]:
                errs.append("%s : source inconnue ou non vérifiée : %s" % (h["id"], ref))
        if h.get("reassurance_guard_ref") and h["reassurance_guard_ref"] not in refs:
            errs.append("%s : citation de garde hors des sources de l'hypothèse" % h["id"])
        if h["must_not_miss"] and not h.get("reassurance_guard_ref"):
            errs.append("%s : hypothèse à ne pas manquer sans citation de garde" % h["id"])
        for r in h.get("related_rules", []):
            if r not in rule_ids:
                errs.append("%s : règle liée inconnue : %s" % (h["id"], r))
        for f in _findings(h, "supporting") + _findings(h, "against"):
            for leaf in _leaves(f) + ([f] if "any" in f else []):
                ref = leaf.get("evidence_ref")
                if ref not in refs:
                    errs.append("%s : élément cité hors des sources de l'hypothèse : %s" % (h["id"], ref))
                    continue
                if "var" in leaf and leaf["var"] not in vd:
                    errs.append("%s : variable inconnue : %s" % (h["id"], leaf["var"]))
                s = sources.get(ref)
                anchor = leaf.get("anchor") or leaf.get("label")
                if s and anchor and norm_text(anchor) not in norm_text(s["text"]):
                    errs.append("%s : libellé introuvable dans %s : « %s »" % (h["id"], ref, anchor))
                if "value" in leaf and not any(x in (anchor or "") for x in number_forms(leaf["value"])):
                    errs.append("%s : le seuil %s ne figure pas dans « %s »" % (h["id"], leaf["value"], anchor))
    return errs


class DifferentialRepository:
    def __init__(self, presentations: List[dict], rejected: List[dict]):
        self.presentations = presentations
        self.rejected = rejected

    @classmethod
    def load(cls, sources, vd, rule_ids, base_dir: str = DEFAULT_DIR):
        d = os.path.join(base_dir, "presentations")
        ok, bad, seen = [], [], set()
        for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not fn.endswith(".json"):
                continue
            with open(os.path.join(d, fn), encoding="utf-8") as f:
                for p in json.load(f)["presentations"]:
                    errs = check_presentation(p, sources, vd, rule_ids)
                    if p.get("presentation_id") in seen:
                        errs.append("identifiant en double")
                    if errs:
                        bad.append({"presentation_id": p.get("presentation_id"), "file": fn, "errors": errs})
                        continue
                    seen.add(p["presentation_id"])
                    p = dict(p, _sha256=content_sha256(p))
                    eff = p["status"]
                    if eff == "validated" and p.get("validated_sha256") != p["_sha256"]:
                        eff = "pending_validation"
                    p["_effective_status"] = eff
                    ok.append(p)
        return cls(ok, bad)

    def active(self, include_pending: bool) -> List[dict]:
        allowed = {"validated"} | ({"pending_validation", "draft"} if include_pending else set())
        return [p for p in self.presentations if p["_effective_status"] in allowed]


def _finding_label(f: dict) -> str:
    return f.get("label") or f.get("anchor")


def evaluate(p: dict, ctx: PatientContext, sources, rule_outcomes: Dict[str, str], policy=None) -> dict:
    ev = Evaluator(ctx)
    trig = ev.check(p["trigger"])
    out = {"presentation_id": p["presentation_id"], "version": p["version"], "title": p["title"],
           "triggered": trig, "validation_status": p["_effective_status"]}
    if trig is not True:
        out["reason"] = "présentation non établie (déclencheur %s)" % ("inconnu" if trig is None else "absent")
        return out
    hyps = []
    for h in p["hypotheses"]:
        sup = {"present": [], "absent": [], "unknown": []}
        for f in h["supporting"]:
            e = Evaluator(ctx)
            r = e.check(f if "any" not in f else {"any": f["any"]})
            item = {"finding": _finding_label(f), "source": f["evidence_ref"]}
            if f.get("interpretation_note"):
                item["interpretation_note"] = f["interpretation_note"]
            if r is True:
                item["data"] = [{k: u[k] for k in ("var", "value", "unit")} for u in e.used.values()]
                sup["present"].append(item)
            elif r is False:
                sup["absent"].append(item)
            else:
                item["missing"] = sorted(e.missing)
                sup["unknown"].append(item)
        # Élément établi seulement par une donnée déduite (implications.json) d'une autre donnée déjà comptée pour cette
        # hypothèse : non compté une seconde fois (pas de double comptage d'un même signe), mais conservé comme déduit.
        direct = {d["var"] for it in sup["present"] for d in it["data"]}
        kept = []
        for it in sup["present"]:
            srcs = [ctx.get(d["var"]) for d in it["data"]]
            if srcs and all(str(v.source or "").startswith("dérivé (implication") and set(v.derived_from) & direct
                            for v in srcs):
                it["deduced_from"] = sorted({x for v in srcs for x in v.derived_from})
                sup.setdefault("deduced", []).append(it)
            else:
                kept.append(it)
        sup["present"] = kept
        against = []
        for f in h.get("against", []):
            if Evaluator(ctx).check(f if "any" not in f else {"any": f["any"]}) is True:
                against.append({"finding": _finding_label(f), "source": f["evidence_ref"]})
        quotes = [sources.citation(e["ref"]) for e in h["evidence"]]
        pol = policy.annotate(quotes) if policy else None
        hyp = {"id": h["id"], "label": h["label"], "must_not_miss": h["must_not_miss"],
               "supporting_present": sup["present"], "supporting_documented_absent": sup["absent"],
               "supporting_unknown": sup["unknown"], "against_present": against,
               "supporting_deduced": sup.get("deduced", []),
               "status": ("à exclure activement : ne pas écarter sur l'absence d'éléments" if h["must_not_miss"]
                          else "hypothèse à considérer"),
               "investigations": [sources.citation(r) for r in h.get("investigations", [])],
               "related_rules": {r: rule_outcomes.get(r) for r in h.get("related_rules", [])},
               "sources": quotes, "evidence_policy": pol}
        if h.get("reassurance_guard_ref"):
            hyp["reassurance_guard"] = sources.citation(h["reassurance_guard_ref"])
        if h.get("limitations"):
            hyp["limitations"] = h["limitations"]
        hyps.append(hyp)
    hyps.sort(key=lambda x: (not x["must_not_miss"], -len(x["supporting_present"]), x["id"]))
    for i, x in enumerate(hyps, 1):
        x["rank"] = i
    out.update(hypotheses=hyps, scope_note=p["scope_note"],
               ranking_rule="Hypothèses « à ne pas manquer » d'abord, puis nombre d'éléments en faveur établis. "
                            "Ce classement n'est ni une probabilité ni un diagnostic.")
    return out


def run_tests(repo: DifferentialRepository, vd, sources) -> List[dict]:
    res = []
    for p in repo.presentations:
        for tc in p["tests"]:
            obs = []
            for k, v in tc["observations"].items():
                o = dict(v, var=k) if isinstance(v, dict) else {"var": k, "value": v}
                o.setdefault("observed_at", "2026-12-05")
                obs.append(o)
            ctx = PatientContext({"reference_date": "2026-12-05", "observations": obs}, vd)
            r = evaluate(p, ctx, sources, {})
            exp, ok = tc["expect"], r["triggered"] == tc["expect"]["triggered"] and not ctx.input_errors
            if ok and exp.get("order"):
                ok = [h["id"] for h in r["hypotheses"]] == exp["order"]
            for hid, n in exp.get("supporting_counts", {}).items():
                ok = ok and len(next(h for h in r["hypotheses"] if h["id"] == hid)["supporting_present"]) == n
            res.append({"presentation_id": p["presentation_id"], "test": tc["name"], "ok": ok,
                        "input_errors": ctx.input_errors})
    return res
