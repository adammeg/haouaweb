# -*- coding: utf-8 -*-
"""Module 2 — dépôt de règles cliniques versionné et moteur d'exécution déterministe.

Garanties vérifiées au chargement (une règle qui échoue n'est pas chargée) :
  * schéma complet (identifiant, domaine, sources, statut de validation…) ;
  * chaque source citée existe dans la base clinique et est VERIFIED (ou relue : décision de clinical_review.json) ;
  * ANCRAGE DES SEUILS : chaque seuil numérique porte un `anchor`, chaîne qui doit figurer telle quelle dans le texte
    d'une source citée et contenir le nombre utilisé ; un seuil absent des sources est refusé (pas de seuil inventé) ;
  * statut `validated` accepté seulement avec relecteur, date et empreinte SHA-256 du contenu identique à l'empreinte
    signée ; toute modification après signature fait retomber la règle en `pending_validation`.

Évaluation : logique à trois valeurs (Kleene) — True, False, None (inconnu). Une donnée manquante donne None, jamais
False ; `not None` reste None ; `True or None` = True ; `False and None` = False.
"""
import copy
import hashlib
import json
import os
import re
from typing import Dict, List, Optional

from .context import DEFAULT_DIR, PatientContext
from .contracts import RULE_SCHEMA, validate as validate_schema

KINDS = {"emergency", "alert", "diagnostic_criterion", "risk", "recommendation", "information"}
SEVERITIES = ["critical", "high", "moderate", "low", "info"]
STATUSES = {"draft", "pending_validation", "validated", "deprecated", "superseded"}
REQUIRED = ["rule_id", "version", "title", "domain", "subdomain", "pathology_ids", "kind", "severity", "priority",
            "applicability", "criteria", "required_variables", "action", "evidence", "status", "limitations",
            "effective_date", "tests"]
SIGNATURE_FIELDS = {"status", "reviewer", "reviewed_at", "validated_sha256", "review_note"}
CMP_OPS = {">=", ">", "<=", "<", "==", "!="}
PSEUDO_VARS = {"phase"}
OK_STATUSES = {"VERIFIED"}
REVIEWED_PREFIXES = ("structure des branches validée", "structure validée par le relecteur clinique")


class RuleError(ValueError):
    pass


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").replace(" ", " ").replace(" ", " ")).strip().lower()


def number_forms(x) -> List[str]:
    """Formes imprimées possibles d'un nombre (0.92 -> « 0.92 », « 0,92 » ; 160.0 -> « 160 »)."""
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    s = str(x)
    forms = [s, s.replace(".", ","), s.replace(".", "·")]
    if isinstance(x, int) and abs(x) >= 1000:       # séparateur de milliers à la française : « 1 500 »
        grouped = "{:,}".format(x)
        forms += [grouped.replace(",", sep) for sep in (" ", " ", " ")]
    return forms


def content_sha256(rule: dict) -> str:
    body = {k: v for k, v in rule.items() if k not in SIGNATURE_FIELDS and not k.startswith("_")}
    return hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


class SourceIndex:
    """Textes des sources vérifiées (recommandations et chunks) de la base clinique, pour l'ancrage et les citations."""

    def __init__(self, ckb):
        self.ckb = ckb

    def get(self, ref: str) -> Optional[dict]:
        r = self.ckb.rec_by_id.get(ref)
        if r is not None:
            status = r.get("extraction_status")
            reviewed = self.ckb.decisions.get(ref, "").startswith(REVIEWED_PREFIXES)
            return {"ref": ref, "kind": "recommendation", "text": r["recommendation_text"],
                    "status": status, "usable": status in OK_STATUSES or reviewed,
                    "source_document_id": r["source_document_id"], "source_society": r.get("source_society"),
                    "document_title": r.get("document_title"), "document_version": r.get("document_version"),
                    "publication_date": r.get("publication_date"), "source_page": r.get("source_page"),
                    "recommendation_grade": r.get("recommendation_grade"), "evidence_level": r.get("evidence_level"),
                    "source_url": r.get("source_url"), "pathology_id": r.get("pathology_id")}
        c = getattr(self.ckb, "chunk_by_id", {}).get(ref)
        if c is not None:
            status = c.get("extraction_status")
            return {"ref": ref, "kind": "chunk", "text": c["text"], "status": status, "usable": status in OK_STATUSES,
                    "source_document_id": c["source_document_id"], "source_society": c.get("source_society"),
                    "document_title": c.get("document_title"), "document_version": c.get("document_version"),
                    "publication_date": c.get("publication_date"), "source_page": c.get("source_page"),
                    "recommendation_grade": None, "evidence_level": None, "source_url": c.get("source_url"),
                    "pathology_id": c.get("pathology_id")}
        return None

    def citation(self, ref: str) -> Optional[dict]:
        s = self.get(ref)
        if s is None:
            return None
        d = {k: v for k, v in s.items() if k not in ("usable",)}
        d["quote"] = d.pop("text")
        return d


# ---------------------------------------------------------------------- validation statique
def _walk(node, out: List[dict]):
    if isinstance(node, dict):
        if "var" in node:
            out.append(node)
        for k in ("all", "any"):
            for x in node.get(k, []):
                _walk(x, out)
        if "not" in node:
            _walk(node["not"], out)


def rule_conditions(rule: dict) -> List[dict]:
    """Toutes les conditions d'une règle : applicabilité, critères, exclusions, conditions des branches d'action."""
    out = [rule["applicability"], rule["criteria"]] + list(rule.get("exclusions", []))
    out += [b["when"] for b in rule.get("action_branches", [])]
    return out


def check_rule(rule: dict, sources: SourceIndex, vd) -> List[str]:
    errs = ["champ requis absent : %s" % k for k in REQUIRED if k not in rule]
    if errs:
        return errs
    errs = ["schéma : %s" % e for e in validate_schema(RULE_SCHEMA, rule)]
    if errs:
        return errs
    if rule["kind"] not in KINDS:
        errs.append("kind inconnu : %s" % rule["kind"])
    if rule["severity"] not in SEVERITIES:
        errs.append("severity inconnue : %s" % rule["severity"])
    if rule["status"] not in STATUSES:
        errs.append("status inconnu : %s" % rule["status"])
    texts = []
    if not rule["evidence"]:
        errs.append("aucune source citée")
    for ev in rule["evidence"]:
        s = sources.get(ev.get("ref"))
        if s is None:
            errs.append("source inconnue de la base clinique : %s" % ev.get("ref"))
        elif not s["usable"]:
            errs.append("source non vérifiée (%s) : %s" % (s["status"], ev["ref"]))
        else:
            texts.append(norm_text(s["text"]))
    ev_refs = {e.get("ref") for e in rule["evidence"]}
    for q in rule["action"].get("quote_refs", []) + [q for b in rule.get("action_branches", []) for q in b["quote_refs"]]:
        if q not in ev_refs:
            errs.append("citation d'action hors des sources de la règle : %s" % q)
    leaves: List[dict] = []
    for cond in rule_conditions(rule):
        _walk(cond, leaves)
    for leaf in leaves:
        var = leaf["var"]
        if var not in vd and var not in PSEUDO_VARS:
            errs.append("variable inconnue : %s" % var)
        op = leaf.get("op")
        if op in CMP_OPS or op == "between":
            variants = leaf["by_unit"].items() if "by_unit" in leaf else [(leaf.get("unit"), leaf)]
            for unit, spec in variants:
                nums = [spec[k] for k in ("value", "min", "max") if k in spec and isinstance(spec[k], (int, float))
                        and not isinstance(spec[k], bool)]
                if not nums:
                    continue
                anchor = spec.get("anchor")
                if not anchor:
                    errs.append("seuil sans ancrage : %s %s %s" % (var, op, nums))
                    continue
                if not any(norm_text(anchor) in t for t in texts):
                    errs.append("ancrage introuvable dans les sources citées : « %s »" % anchor)
                for n in nums:
                    if not any(f in anchor for f in number_forms(n)):
                        errs.append("le seuil %s ne figure pas dans son ancrage « %s »" % (n, anchor))
        elif op == "observed_within":
            anchor, days = leaf.get("anchor"), leaf.get("days")
            if not isinstance(days, int) or isinstance(days, bool) or days < 0:
                errs.append("observed_within : « days » entier positif requis (%s)" % var)
            elif not anchor:
                errs.append("délai sans ancrage : %s observed_within %s j" % (var, days))
            else:
                if not any(norm_text(anchor) in t for t in texts):
                    errs.append("ancrage introuvable dans les sources citées : « %s »" % anchor)
                if not any(f in anchor for f in number_forms(days)):
                    errs.append("le délai %s ne figure pas dans son ancrage « %s »" % (days, anchor))
        elif op in ("rising", "falling"):
            if vd[var]["type"] not in ("number", "integer") if var in vd else True:
                errs.append("%s : variable numérique requise (%s)" % (op, var))
        elif op not in ("is_true", "is_false", "in", "known"):
            errs.append("opérateur inconnu : %s" % op)
    for v in rule.get("trigger_variables", []):
        if v not in vd:
            errs.append("variable déclenchante inconnue : %s" % v)
    for v in rule["required_variables"]:
        if v not in vd and v not in PSEUDO_VARS:
            errs.append("variable requise inconnue : %s" % v)
    if rule["status"] == "validated":
        if not (rule.get("reviewer") and rule.get("reviewed_at") and rule.get("validated_sha256")):
            errs.append("statut validated sans relecteur, date et empreinte signée")
    if not rule["tests"]:
        errs.append("aucun cas de test")
    return errs


# ---------------------------------------------------------------------- évaluation
def _and(vals):
    if any(v is False for v in vals):
        return False
    return None if any(v is None for v in vals) else True


def _or(vals):
    if any(v is True for v in vals):
        return True
    return None if any(v is None for v in vals) else False


class Evaluator:
    def __init__(self, ctx: PatientContext):
        self.ctx = ctx
        self.used: Dict[str, dict] = {}
        self.missing: Dict[str, str] = {}
        self.trace: List[dict] = []

    def _value(self, var):
        v = self.ctx.phase() if var == "phase" else self.ctx.get(var)
        if v.known:
            self.used[var] = v.to_dict()
        else:
            self.missing[var] = v.status
        return v

    def check(self, node) -> Optional[bool]:
        if "all" in node:
            return _and([self.check(x) for x in node["all"]])
        if "any" in node:
            return _or([self.check(x) for x in node["any"]])
        if "not" in node:
            r = self.check(node["not"])
            return None if r is None else not r
        if node.get("always") is True:
            return True
        return self._leaf(node)

    def _temporal(self, n) -> Optional[bool]:
        """Opérateurs temporels sur l'historique des observations enregistrées (et non sur la seule valeur courante)."""
        var, op = n["var"], n["op"]
        hist = [o for o in self.ctx.history.get(var, []) if o["status"] == "recorded" and o["observed_at"]]
        ref = self.ctx.reference_date
        res, detail = None, None
        if op == "observed_within":
            if hist:
                age = (ref - hist[-1]["observed_at"]).days
                res, detail = age <= n["days"], "dernière observation il y a %d j (délai %d j)" % (age, n["days"])
            else:
                self.missing[var] = self.ctx.get(var).status
        else:
            last = {}
            for o in hist:   # une valeur par date (la dernière saisie de la date)
                last[o["observed_at"]] = o
            pts = [last[d] for d in sorted(last)]
            if len(pts) < 2 or pts[-1]["unit"] != pts[-2]["unit"]:
                self.missing[var] = "history_insufficient"
                detail = "moins de deux observations datées comparables"
            else:
                a, b = pts[-2]["value"], pts[-1]["value"]
                res = b > a if op == "rising" else b < a
                detail = "%s (%s) -> %s (%s)" % (a, pts[-2]["observed_at"], b, pts[-1]["observed_at"])
                self.used[var] = {"var": var, "status": "recorded", "value": b, "unit": pts[-1]["unit"],
                                  "observed_at": pts[-1]["observed_at"].isoformat(), "previous": a}
        self.trace.append({"var": var, "op": op, "detail": detail, "result": res})
        return res

    def _leaf(self, n) -> Optional[bool]:
        var, op = n["var"], n["op"]
        if op in ("observed_within", "rising", "falling"):
            return self._temporal(n)
        v = self._value(var)
        res = None
        if op == "known":
            res = v.known
        elif not v.known:
            res = None
        elif op == "is_true":
            res = v.value is True
        elif op == "is_false":
            res = v.value is False
        elif op == "in":
            res = v.value in n["values"]
        else:
            spec = n
            if "by_unit" in n:
                spec = n["by_unit"].get(v.unit)
                if spec is None:
                    self.trace.append({"var": var, "error": "unité %r non prise en charge par la règle" % v.unit})
                    self.missing[var] = "unit_not_supported"
                    return None
            elif n.get("unit") and v.unit != n["unit"]:
                self.trace.append({"var": var, "error": "unité %r ≠ %r" % (v.unit, n["unit"])})
                self.missing[var] = "unit_not_supported"
                return None
            x = v.value
            if op == "between":
                res = spec["min"] <= x <= spec["max"]
            else:
                t = spec["value"]
                res = {">=": x >= t, ">": x > t, "<=": x <= t, "<": x < t, "==": x == t, "!=": x != t}[op]
        self.trace.append({"var": var, "op": op, "value": v.value if v.known else None, "status": v.status,
                           "threshold": {k: n[k] for k in ("value", "min", "max", "values", "unit") if k in n}
                           or ({"by_unit": v.unit} if "by_unit" in n else None),
                           "result": res})
        return res


def triggered(rule: dict, ctx: PatientContext) -> bool:
    """Activation dynamique : une règle n'est évaluée que si au moins une de ses variables déclenchantes est documentée
    (valeur, inconnue, non faite, périmée…). Sans `trigger_variables`, la règle est toujours évaluée."""
    tv = rule.get("trigger_variables")
    return not tv or any(ctx.get(v).status != "not_documented" for v in tv)


DEP_FALSE = {"not_met", "not_applicable", "excluded", "not_triggered"}


def dependency_state(rule: dict, prior: Optional[Dict[str, str]]):
    """Règles dont celle-ci dépend : toutes « met » -> True ; une écartée -> False ; sinon None (inconnu)."""
    deps = rule.get("depends_on") or []
    if not deps:
        return True, {}
    prior = prior or {}
    states = {d: prior.get(d, "inactive") for d in deps}
    if any(o in DEP_FALSE for o in states.values()):
        return False, states
    return (True if all(o == "met" for o in states.values()) else None), states


def choose_branch(rule: dict, ev) -> Optional[dict]:
    """Branches d'action conditionnelles : la première branche vraie ; une branche inconnue avant elle bloque le choix."""
    for i, b in enumerate(rule.get("action_branches", [])):
        r = ev.check(b["when"])
        if r is True:
            return dict(b, index=i)
        if r is None:
            return {"index": None, "undetermined": True}
    return {"index": None, "no_match": True}


def evaluate_rule(rule: dict, ctx: PatientContext, prior: Optional[Dict[str, str]] = None) -> dict:
    if not triggered(rule, ctx):
        return {"rule_id": rule["rule_id"], "version": rule["version"], "outcome": "not_triggered", "applicable": None,
                "criteria": None, "excluded": None, "missing": {}, "missing_required": [], "used": [], "trace": []}
    ev = Evaluator(ctx)
    dep_ok, dep_states = dependency_state(rule, prior)
    applicable = _and([dep_ok, ev.check(rule["applicability"])])
    criteria = ev.check(rule["criteria"])
    excl = [ev.check(x) for x in rule.get("exclusions", [])]
    excluded = _or(excl) if excl else False
    if applicable is False:
        outcome = "not_applicable"
    elif excluded is True:
        outcome = "excluded"
    elif criteria is False:
        outcome = "not_met"
    elif applicable is True and criteria is True and excluded is False:
        outcome = "met"
    elif criteria is True and rule["kind"] == "emergency":
        outcome = "possible"   # critères atteints, applicabilité ou exclusion non établies : ne pas retarder l'alerte
    else:
        outcome = "indeterminate"
    missing_required = sorted(v for v in rule["required_variables"] if v in ev.missing)
    extra = {}
    if dep_states:
        extra["dependencies"] = dep_states
    if outcome in ("met", "possible") and rule.get("action_branches"):
        extra["branch"] = choose_branch(rule, ev)
    return {**extra, "rule_id": rule["rule_id"], "version": rule["version"], "outcome": outcome,
            "applicable": applicable, "criteria": criteria, "excluded": excluded,
            "missing": dict(sorted(ev.missing.items())), "missing_required": missing_required,
            "used": [ev.used[k] for k in sorted(ev.used)], "trace": ev.trace}


# ---------------------------------------------------------------------- dépôt
class RuleRepository:
    def __init__(self, rules: List[dict], rejected: List[dict], files: List[str]):
        self.rules = rules
        self.rejected = rejected
        self.files = files
        self.by_id = {r["rule_id"]: r for r in rules}

    @property
    def ruleset_sha256(self) -> str:
        h = hashlib.sha256()
        for r in sorted(self.rules, key=lambda r: r["rule_id"]):
            h.update((r["rule_id"] + r["version"] + r["_sha256"] + r["_effective_status"]).encode("utf-8"))
        return h.hexdigest()

    @classmethod
    def load(cls, sources: SourceIndex, vd, base_dir: str = DEFAULT_DIR):
        rules_dir = os.path.join(base_dir, "rules")
        loaded, rejected, files, seen = [], [], [], set()
        for fn in sorted(os.listdir(rules_dir)):
            if not fn.endswith(".json"):
                continue
            files.append(fn)
            with open(os.path.join(rules_dir, fn), encoding="utf-8") as f:
                data = json.load(f)
            for raw in data["rules"]:
                rule = copy.deepcopy(raw)
                errs = check_rule(rule, sources, vd)
                if rule.get("rule_id") in seen:
                    errs.append("identifiant de règle en double")
                if errs:
                    rejected.append({"rule_id": rule.get("rule_id"), "file": fn, "errors": errs})
                    continue
                seen.add(rule["rule_id"])
                rule["_sha256"] = content_sha256(rule)
                rule["_file"] = fn
                eff = rule["status"]
                if eff == "validated" and rule["validated_sha256"] != rule["_sha256"]:
                    eff = "pending_validation"
                    rule["_status_note"] = "contenu modifié après signature : validation à renouveler"
                rule["_effective_status"] = eff
                loaded.append(rule)
        loaded, rejected = cls._check_links(loaded, rejected)
        return cls(loaded, rejected, files)

    @staticmethod
    def _check_links(loaded: List[dict], rejected: List[dict]):
        """Liens entre règles : identifiants connus, absence de cycle de dépendances, supersession."""
        changed = True
        while changed:   # refuser une règle peut casser les liens d'une autre : itérer jusqu'à stabilité
            changed = False
            ids = {r["rule_id"] for r in loaded}
            keep = []
            for r in loaded:
                errs = ["dépendance inconnue ou refusée : %s" % d for d in r.get("depends_on", []) if d not in ids]
                errs += ["conflit déclaré avec une règle inconnue : %s" % d for d in r.get("conflicts_with", []) if d not in ids]
                if r.get("supersedes") and r["supersedes"] not in ids:
                    errs.append("règle remplacée inconnue : %s" % r["supersedes"])
                if errs:
                    rejected.append({"rule_id": r["rule_id"], "file": r["_file"], "errors": errs})
                    changed = True
                else:
                    keep.append(r)
            loaded = keep
        by_id = {r["rule_id"]: r for r in loaded}
        state = {}

        def visit(rid, stack):   # détection de cycle (parcours en profondeur)
            if state.get(rid) == 2:
                return False
            if rid in stack:
                return True
            stack.append(rid)
            cyc = any(visit(d, stack) for d in by_id[rid].get("depends_on", []))
            stack.pop()
            state[rid] = 2
            return cyc

        cyclic = [rid for rid in sorted(by_id) if visit(rid, [])]
        if cyclic:
            for rid in cyclic:
                rejected.append({"rule_id": rid, "file": by_id[rid]["_file"], "errors": ["cycle de dépendances"]})
            return RuleRepository._check_links([r for r in loaded if r["rule_id"] not in cyclic], rejected)
        for r in loaded:   # supersession : la règle remplacée est désactivée si la nouvelle est elle-même active
            old = r.get("supersedes")
            if old and r["_effective_status"] not in ("deprecated", "superseded"):
                by_id[old]["_effective_status"] = "superseded"
                by_id[old]["_status_note"] = "remplacée par %s" % r["rule_id"]
        return loaded, rejected

    def inactive(self) -> List[dict]:
        """Règles chargées mais désactivées (dépréciées ou remplacées), pour traçabilité."""
        return [{"rule_id": r["rule_id"], "version": r["version"], "status": r["_effective_status"],
                 "note": r.get("_status_note")} for r in self.rules
                if r["_effective_status"] in ("deprecated", "superseded")]

    def active(self, include_pending: bool) -> List[dict]:
        """Règles actives, dans un ordre d'exécution déterministe : dépendances d'abord (ordre topologique), puis
        urgences, puis priorité décroissante, puis identifiant."""
        ok = {"validated"} | ({"pending_validation", "draft"} if include_pending else set())
        act = {r["rule_id"]: r for r in self.rules if r["_effective_status"] in ok}
        key = lambda r: (r["kind"] != "emergency", -r["priority"], r["rule_id"])  # noqa: E731
        done, order = set(), []
        pending = sorted(act.values(), key=key)
        while pending:
            ready = [r for r in pending if all(d in done or d not in act for d in r.get("depends_on", []))]
            nxt = ready[0] if ready else pending[0]   # pas de cycle (refusé au chargement)
            order.append(nxt)
            done.add(nxt["rule_id"])
            pending.remove(nxt)
        return order
