# -*- coding: utf-8 -*-
"""Orchestrateur du moteur clinique déterministe (modules 1, 2, 9, 11-15).

Ordre d'exécution : contexte -> règles d'urgence (priorité maximale, jamais retardées par des données manquantes) ->
autres règles -> scores -> validateur indépendant -> contradictions -> données manquantes -> évaluation structurée.
Même entrée + même version des règles = même `assessment_sha256` (aucune horloge ni aléa dans le résultat).
Le moteur ne pose pas de diagnostic et ne décide pas : il signale des critères de sources vérifiées atteints.
"""
import hashlib
import json
import os
import time
from typing import Dict, List, Optional

from . import contradictions, differential as ddx_mod, scores as score_mod
from .audit import AuditLog
from .context import DEFAULT_DIR, InputError, PatientContext, VariableDictionary
from .contracts import CASE_SCHEMA, validate as validate_schema
from .dosing import DosingRepository
from .evidence import EvidencePolicy
from .rules import RuleRepository, SourceIndex, evaluate_rule
from .validator import IndependentValidator

ENGINE_VERSION = "0.1.0"
DISCLAIMER = ("Aide à la décision : le moteur signale des critères issus de sources vérifiées ; il ne pose pas de "
              "diagnostic. La décision clinique finale appartient au médecin.")
ROLES = {"physician": {"assess", "acknowledge"}, "reviewer": {"assess", "acknowledge", "sign_rule", "metrics"},
         "admin": {"metrics"}}
SEVERITY_RANK = {"critical": 0, "high": 1, "moderate": 2, "low": 3, "info": 4}


class PermissionDenied(PermissionError):
    pass


def require(role: Optional[str], action: str):
    if action not in ROLES.get(role or "", set()):
        raise PermissionDenied("rôle %r non autorisé pour %s" % (role, action))


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def load_display_policy(base_dir: str, rule_ids) -> dict:
    """display_policy.json (défaut D4) : liste des rappels de suivi systématique ; identifiants contrôlés au chargement."""
    path = os.path.join(base_dir, "display_policy.json")
    if not os.path.exists(path):
        return {"reminders": set(), "errors": []}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    ids = list(data.get("reminders", []))
    errors = ["règle inconnue dans display_policy.json : %s" % r for r in ids if r not in rule_ids]
    return {"reminders": {r for r in ids if r in rule_ids}, "errors": errors}


class ClinicalEngine:
    def __init__(self, ckb, base_dir: str = DEFAULT_DIR, include_pending: bool = True, audit_path: Optional[str] = None):
        """`include_pending` : True = développement/validation (les règles non signées sont évaluées et étiquetées) ;
        False = production stricte (seules les règles signées par le relecteur sont actives)."""
        self.sources = SourceIndex(ckb)
        self.vd = VariableDictionary.load(base_dir)
        self.repo = RuleRepository.load(self.sources, self.vd, base_dir)
        self.include_pending = include_pending
        self.score_source_errors = score_mod.check_against_source(self.sources)
        self.policy = EvidencePolicy.load(base_dir)
        self.ddx = ddx_mod.DifferentialRepository.load(self.sources, self.vd, set(self.repo.by_id), base_dir)
        self.dosing = DosingRepository.load(self.sources, self.vd, set(self.repo.by_id), base_dir)
        self.display_policy = load_display_policy(base_dir, set(self.repo.by_id))
        self.audit = AuditLog(audit_path)

    @classmethod
    def from_dirs(cls, clinical_dir: str, **kw):
        from ..clinical import ClinicalKB
        return cls(ClinicalKB.load(clinical_dir), **kw)

    # ------------------------------------------------------------------
    def assess(self, data: dict, role: Optional[str] = "physician") -> dict:
        require(role, "assess")
        errs = validate_schema(CASE_SCHEMA, data)
        if errs:   # structure du cas invalide : refus global (les erreurs de valeur restent dans input_errors)
            raise InputError("cas non conforme au schéma : " + " ; ".join(errs[:10]))
        t0 = time.perf_counter()
        ctx = PatientContext(data, self.vd)
        validator = IndependentValidator(self.sources, ctx.reference_date)
        rules = self.repo.active(self.include_pending)
        rule_results, alerts, recs, validation, abstentions, pending_used = [], [], [], [], [], []
        pending_dosing: List[str] = []
        # 1) ordre déterministe du dépôt : dépendances d'abord, puis urgences, puis priorité décroissante
        prior: Dict[str, str] = {}
        for rule in rules:
            res = evaluate_rule(rule, ctx, prior)
            prior[rule["rule_id"]] = res["outcome"]
            res.update(kind=rule["kind"], severity=rule["severity"], title=rule["title"], domain=rule["domain"],
                       validation_status=rule["_effective_status"], rule_sha256=rule["_sha256"])
            v = validator.validate_rule(rule, res, ctx)
            validation.append(dict(v, item=rule["rule_id"]))
            rule_results.append(res)
            if res["outcome"] in ("met", "possible"):
                if rule["_effective_status"] != "validated":
                    pending_used.append(rule["rule_id"])
                general_message = rule["action"]["message"]
                message, quote_refs = general_message, list(rule["action"].get("quote_refs", []))
                branch = res.get("branch")
                branch_message = None
                if branch and not (branch.get("undetermined") or branch.get("no_match")):
                    # Décision du relecteur (10/12/2026) : le message général de la règle reste affiché et la branche
                    # le complète ; citations des deux, sans doublon.
                    branch_message = branch["message"]
                    if branch_message != general_message:
                        message = general_message + " — " + branch_message
                    quote_refs = list(branch["quote_refs"]) + [q for q in quote_refs if q not in branch["quote_refs"]]
                block = {"rule_id": rule["rule_id"], "outcome": res["outcome"], "message": message,
                         "general_message": general_message, "branch_message": branch_message,
                         "action_type": rule["action"]["type"], "validator": v["verdict"],
                         "validation_status": rule["_effective_status"],
                         "quotes": [self.sources.citation(q) for q in quote_refs],
                         "divergences": rule.get("divergences"), "limitations": rule["limitations"],
                         "interpretation_notes": rule.get("interpretation_notes")}
                if branch is not None:
                    block["branch"] = ("indéterminée : données manquantes pour choisir la conduite ; action générale affichée"
                                       if branch.get("undetermined") else
                                       "aucune variante de la source ne correspond à cette situation ; action générale affichée"
                                       if branch.get("no_match") else branch["index"])
                block["evidence_policy"] = self.policy.annotate(block["quotes"])
                self._contraindications(block, rule.get("contraindication_checks", []), ctx, validator, abstentions)
                self._cited_dosing(block, ctx, validator, abstentions, pending_dosing)
                if v["verdict"] == "rejected":
                    abstentions.append({"item": rule["rule_id"], "reason": "rejeté par le validateur indépendant",
                                        "checks": [c for c in v["checks"] if c["status"] == "fail"]})
                    if rule["kind"] not in ("emergency", "alert"):
                        continue   # une urgence ou une alerte rejetée reste affichée (jamais masquée), avec le motif
                if rule["kind"] in ("emergency", "alert"):
                    alerts.append(dict(block, kind=rule["kind"], alert_id="%s:%s" % (rule["rule_id"], _sha([ctx.reference_date, res["used"]])[:12]),
                                       priority=rule["priority"], severity=rule["severity"], acknowledged=False,
                                       possible_only=res["outcome"] == "possible",
                                       to_confirm=sorted(res["missing"]) if res["outcome"] == "possible" else []))
                else:
                    recs.append(block)
            elif res["outcome"] in ("indeterminate",):
                abstentions.append({"item": rule["rule_id"], "reason": "données insuffisantes pour conclure",
                                    "missing": res["missing"]})
        # 2) scores
        score_results = []
        if self.score_source_errors:
            abstentions.append({"item": "scores", "reason": "tables des scores non conformes aux sources",
                                "errors": self.score_source_errors})
        else:
            for s in score_mod.compute_all(ctx, self.sources):
                if s.get("status") == "not_triggered":
                    score_results.append(s)
                    continue
                v = validator.validate_score(s, ctx)
                validation.append(dict(v, item=s["score_id"]))
                s["validator"] = v["verdict"]
                if v["verdict"] == "rejected" and (s.get("status") == "computed" or "min" in s):
                    s = {"score_id": s["score_id"], "name": s["name"], "status": "abstention",
                         "reason": "rejeté par le validateur indépendant",
                         "checks": [c for c in v["checks"] if c["status"] == "fail"], "source_refs": s["source_refs"]}
                tri = ctx.get("pregnancy_trimester")
                if s["score_id"] == "who_anaemia_2024" and s.get("status") == "computed" and tri.known and tri.derived_from:
                    # D6 : hors du code signé du score (la phrase de limite du score parle du trimestre saisi).
                    s["limitations"] = [x for x in s.get("limitations", []) if not x.startswith("Trimestre saisi")] + [
                        "Trimestre déduit du terme (convention 14+0 / 28+0 SA validée par le relecteur le 04/12/2026, "
                        "sans définition sourcée dans la base) ; un trimestre saisi par le médecin est prioritaire."]
                if s.get("status") in ("abstention", "indeterminate"):
                    abstentions.append({"item": s["score_id"], "reason": s.get("reason")})
                score_results.append(s)
                anaemia_alert = self._anaemia_alert(s, ctx)
                if anaemia_alert:
                    alerts.append(anaemia_alert)
                for c in s.get("conclusions", []):
                    if c.get("status") == "threshold_met" and s.get("validator") != "rejected":
                        block = {"rule_id": s["score_id"], "outcome": "met", "action_type": "consider_treatment",
                                 "message": "Seuil du score atteint (intervalle [%d ; %d]). Vérification des "
                                            "contre-indications obligatoire ; décision du médecin." % (s["min"], s["max"]),
                                 "validator": s["validator"], "validation_status": s["validation_status"],
                                 "quotes": [self.sources.citation(c["recommendation_id"]),
                                            self.sources.citation("RCOG-GTG37A-PS-RA6")],
                                 "footnotes": s.get("footnotes", []), "limitations": "Contexte britannique (NHS MCB)."}
                        block["evidence_policy"] = self.policy.annotate(block["quotes"])
                        self._contraindications(block, s.get("contraindication_checks", []), ctx, validator, abstentions)
                        recs.append(block)
        # 3) diagnostic différentiel (présentations déclenchées)
        outcomes = {r["rule_id"]: r["outcome"] for r in rule_results}
        differential = [ddx_mod.evaluate(p, ctx, self.sources, outcomes, self.policy)
                        for p in self.ddx.active(self.include_pending)]
        # présentation affichée si établie, ou si son déclencheur est partiellement documenté (complément à demander)
        differential = [d for d in differential if d["triggered"] is True or
                        (d["triggered"] is None and self._ddx_partly_documented(d["presentation_id"], ctx))]
        # 4) contradictions (données, puis conflits entre règles) et données manquantes
        contra = contradictions.detect(ctx) + self._rule_conflicts(rule_results)
        missing = self._missing(rules, rule_results, score_results, ctx)
        for d in differential:   # éléments inconnus du différentiel : données recommandées
            seen = {m["var"] for m in missing}
            for h in d.get("hypotheses", []):
                for u in h["supporting_unknown"]:
                    for var in u.get("missing", []):
                        v = ctx.get(var)
                        if var in seen:
                            e = next(m for m in missing if m["var"] == var)
                            tag = "%s (%s)" % (d["presentation_id"], h["id"])
                            if tag not in e["needed_for"]:
                                e["needed_for"].append(tag)
                            continue
                        seen.add(var)
                        missing.append({"var": var, "label": self.vd[var]["label"], "status": v.status, "note": v.note,
                                        "level": "recommended", "needed_for": ["%s (%s)" % (d["presentation_id"], h["id"])]})
        alerts.sort(key=lambda a: (SEVERITY_RANK[a["severity"]], -a["priority"], a["rule_id"]))
        # Rappels de suivi systématique (display_policy.json, défaut D4) : affichés après les autres recommandations ;
        # en situation urgente, marqués « à reprendre » (jamais masqués).
        urgent = any(a["kind"] == "emergency" or a["severity"] == "critical" for a in alerts)
        for r in recs:
            if r["rule_id"] in self.display_policy["reminders"]:
                r["display_group"] = "rappel"
                if urgent:
                    r["deferred"] = ("situation urgente : rappel de suivi systématique à reprendre une fois l'urgence "
                                     "prise en charge")
        recs.sort(key=lambda r: (r.get("display_group") == "rappel", r["rule_id"]))
        for e in self.vd.implications.get("ask", []):   # questions liées (implications.json, défaut D5)
            a = ctx.get(e["if"])
            if not (a.known and a.value is True):
                continue
            for var in e["ask"]:
                v = ctx.get(var)
                if v.known:
                    continue
                m = next((x for x in missing if x["var"] == var), None)
                if m is None:
                    m = {"var": var, "label": self.vd[var]["label"], "status": v.status, "note": v.note,
                         "level": "recommended", "needed_for": []}
                    missing.append(m)
                tag = "question liée à %s : %s" % (e["if"], e["reason"])
                if tag not in m["needed_for"]:
                    m["needed_for"].append(tag)
        evidence = sorted({q["ref"]: q for blk in alerts + recs for q in blk["quotes"] if q}.values(), key=lambda q: q["ref"])
        result = {
            "engine": {"version": ENGINE_VERSION, "ruleset_sha256": self.repo.ruleset_sha256,
                       "variables_version": self.vd.version, "mode": "development" if self.include_pending else "strict",
                       "rules_loaded": len(self.repo.rules), "rules_rejected_at_load": self.repo.rejected,
                       "presentations_loaded": len(self.ddx.presentations), "presentations_rejected_at_load": self.ddx.rejected,
                       "rules_inactive": self.repo.inactive(), "execution_order": [r["rule_id"] for r in rules],
                       "pending_rules_used": sorted(pending_used),
                       "dosing_loaded": len(self.dosing.entries), "dosing_rejected_at_load": self.dosing.rejected,
                       "implications_rejected_at_load": self.vd.implications_errors,
                       "display_policy_rejected_at_load": self.display_policy["errors"],
                       "pending_dosing_used": sorted(set(pending_dosing)),
                       "evidence_policy": {"version": self.policy.version, "jurisdiction": self.policy.policy["jurisdiction"]}},
            "reference_date": ctx.reference_date.isoformat(),
            "clinical_situation": {"phase": ctx.phase().value, "pregnant": ctx.get("pregnant").to_dict(),
                                   "ga_days": ctx.get("ga_days").to_dict()},
            "patient_context": ctx.summary(),
            "input_errors": ctx.input_errors,
            "alerts": alerts,
            "rules": sorted(rule_results, key=lambda r: r["rule_id"]),
            "scores": score_results,
            "diagnostic_criteria_met": [r for r in recs if r["action_type"] == "diagnostic_criterion_met"],
            "recommendations": [r for r in recs if r["action_type"] != "diagnostic_criterion_met"],
            "risk_assessment": [{"score_id": s["score_id"], "min": s.get("min"), "max": s.get("max"),
                                 "conclusions": s.get("conclusions")} for s in score_results if "min" in s],
            "contradictions": contra,
            "missing_information": missing,
            "differential": differential,
            "recommended_investigations": sorted({q["ref"]: q for d in differential for h in d.get("hypotheses", [])
                                                  for q in h["investigations"] if q}.values(), key=lambda q: q["ref"]),
            "investigations_note": "Examens cités par les sources des hypothèses du différentiel ; aucune autre "
                                   "investigation n'est proposée automatiquement.",
            "abstentions": abstentions,
            "validation": validation,
            "evidence": evidence,
            "limitations": ["Couverture partielle : seules les règles et scores listés sont encodés (voir docs/clinical_engine).",
                            "Règles et scores en attente de validation clinique tant qu'ils ne sont pas signés."]
                           + (["Date approximative (date de mesure non recueillie, par exemple date de sauvegarde du dossier) : "
                               + ", ".join(sorted(v.var for v in ctx.values.values() if v.date_approximate and v.known))
                               + " ; vérifier que ces valeurs sont récentes."]
                              if any(v.date_approximate and v.known for v in ctx.values.values()) else []),
            "disclaimer": DISCLAIMER,
        }
        result["assessment_sha256"] = _sha(result)
        result["_duration_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        result["_patient_ref"] = ctx.patient_ref
        self.audit.assessment(result, role)
        result.pop("_patient_ref")
        return result

    def _ddx_partly_documented(self, pid, ctx) -> bool:
        from .rules import _walk
        p = next(x for x in self.ddx.presentations if x["presentation_id"] == pid)
        leaves = []
        _walk(p["trigger"], leaves)
        return any(ctx.get(l["var"]).status != "not_documented" for l in leaves)

    def _rule_conflicts(self, rule_results) -> List[dict]:
        """Deux règles déclarées en conflit (conflicts_with, dans un sens ou dans l'autre) et toutes deux atteintes :
        signalé, jamais résolu automatiquement."""
        met = {r["rule_id"] for r in rule_results if r["outcome"] in ("met", "possible")}
        pairs = set()
        for rid in met:
            for other in self.repo.by_id[rid].get("conflicts_with", []):
                if other in met:
                    pairs.add(tuple(sorted((rid, other))))
        return [{"type": "rule_conflict", "severity": "high", "rules": list(p), "variables": [],
                 "detail": "Règles déclarées en conflit, toutes deux atteintes : %s et %s." % p,
                 "consequence": "les deux conduites restent affichées ; décision du médecin",
                 "resolution_status": "unresolved", "source": "dépôt de règles"} for p in sorted(pairs)]

    def _cited_dosing(self, block, ctx, validator, abstentions, pending_dosing):
        """Posologies citées par les sources (registre `dosing/`) : jamais calculées ; affichées seulement si la
        recommandation n'est pas suspendue et si le validateur indépendant retrouve chaque citation dans sa source."""
        doses = self.dosing.for_rule(block["rule_id"], ctx, self.sources, self.include_pending)
        if not doses:
            return
        if block.get("blocked"):
            block["cited_dosing_withheld"] = {
                "count": len(doses),
                "reason": "posologie citée par la source affichée après documentation des contre-indications"}
            return
        # vérifications propres à chaque posologie (même si la règle qui l'affiche n'est pas médicamenteuse)
        withheld = {}
        for d in doses:
            ci = validator.contraindications(d["contraindication_checks"], ctx)
            if ci["verdict"] == "rejected":
                for c in ci["checks"]:
                    if c["status"] == "fail":
                        withheld.setdefault(d["dose_id"], []).append(c["detail"].split(" : ", 1)[1])
            elif ci["verdict"] == "flagged":
                d["precaution"] = "Contre-indication ou précaution notée : voir les mises en garde et la source."
        doses = [d for d in doses if d["dose_id"] not in withheld]
        if withheld:
            block["cited_dosing_withheld"] = {
                "count": len(withheld), "dose_ids": sorted(withheld),
                "reason": "vérification obligatoire non documentée : " + ", ".join(sorted({x for v in withheld.values() for x in v}))}
        if not doses:
            return
        v = validator.validate_dosing(doses)
        if v["verdict"] == "rejected":
            abstentions.append({"item": block["rule_id"], "reason": "posologie citée non retrouvée dans sa source",
                                "checks": [c for c in v["checks"] if c["status"] == "fail"]})
            return
        block["cited_dosing"] = doses
        pending_dosing.extend(d["dose_id"] for d in doses if d["validation_status"] != "validated")

    @staticmethod
    def _contraindications(block, var_list, ctx, validator, abstentions):
        """Recommandation médicamenteuse : suspendue (pas masquée) tant qu'une vérification obligatoire manque."""
        ci = validator.contraindications(var_list, ctx)
        block["contraindication_checks"] = ci["checks"]
        if ci["verdict"] == "rejected":
            block["blocked"] = True
            block["blocked_reason"] = ("Recommandation suspendue : vérification des contre-indications non documentée "
                                       "(%s)." % ", ".join(c["detail"].split(" : ", 1)[1] for c in ci["checks"]
                                                           if c["status"] == "fail"))
            abstentions.append({"item": block["rule_id"], "reason": "recommandation suspendue (contre-indications à vérifier)"})
        elif ci["verdict"] == "flagged":
            block["precaution"] = "Contre-indication ou précaution présente : voir les citations de la source."

    def _missing(self, rules, rule_results, score_results, ctx) -> List[dict]:
        by_id = {r["rule_id"]: r for r in rules}
        out: Dict[str, dict] = {}

        def add(var, level, needed_for):
            if var == "phase":
                var = "pregnant"
            v = ctx.get(var)
            if v.known:
                return
            e = out.setdefault(var, {"var": var, "label": self.vd[var]["label"] if var in self.vd else var,
                                     "status": v.status, "note": v.note, "level": level, "needed_for": []})
            if level == "mandatory":
                e["level"] = "mandatory"
            if needed_for not in e["needed_for"]:
                e["needed_for"].append(needed_for)

        for r in rule_results:
            rule = by_id[r["rule_id"]]
            if r["outcome"] in ("indeterminate", "possible"):
                for var in r["missing"]:
                    add(var, "mandatory" if var in rule["required_variables"] else "recommended", r["rule_id"])
            if r["outcome"] in ("met", "possible"):
                for var in rule.get("contraindication_checks", []):
                    add(var, "mandatory", r["rule_id"] + " (contre-indication)")
        for s in score_results:
            for var in s.get("missing", []):
                add(var, "mandatory", s["score_id"])
            if s["score_id"] == "rcog_vte_2026" and "items" in s:
                if any(c.get("status") in ("threshold_met", "indeterminate") for c in s["conclusions"]):
                    for var in s.get("contraindication_checks", []):
                        add(var, "mandatory", s["score_id"] + " (contre-indication)")
                for (var, label, _), it in zip(score_mod.VTE_FACTORS, s["items"]):
                    if it.get("present") is None and it["status"] != "not_applicable":
                        src = {"@age_gt_35": "birth_date", "@parity_ge_3": "parity"}.get(var, "weight_kg" if var.startswith("@bmi") else var)
                        add(src, "recommended", s["score_id"])
        return sorted(out.values(), key=lambda e: (e["level"] != "mandatory", e["var"]))

    # ------------------------------------------------------------------
    def acknowledge(self, alert_id: str, role: str, user_ref: Optional[str] = None) -> dict:
        require(role, "acknowledge")
        self.audit.acknowledge(alert_id, role, user_ref)
        return {"alert_id": alert_id, "acknowledged": True}

    def _dependency_outcomes(self, rule, ctx, acc=None) -> Dict[str, str]:
        """Résultats des règles dont `rule` dépend (récursivement), évaluées dans le même contexte (cas de test)."""
        acc = {} if acc is None else acc
        for dep in rule.get("depends_on", []):
            if dep not in acc and dep in self.repo.by_id:
                d = self.repo.by_id[dep]
                acc[dep] = evaluate_rule(d, ctx, self._dependency_outcomes(d, ctx, acc))["outcome"]
        return acc

    # Décision du relecteur (11/12/2026) : une anémie établie par le score OMS 2024 produit une alerte. Code hors du score
    # signé (sa signature reste valable) ; aucune conduite ni dose : le message renvoie aux seuils cités et au médecin.
    ANAEMIA_SEVERITY = {"anémie sévère": "high", "anémie modérée": "moderate", "anémie légère": "low"}
    ANAEMIA_POP_FR = {"Children, 12–14 years, nonpregnant girls": "fille de 12 à 14 ans hors grossesse",
                      "Adults, 15–65 years, nonpregnant women": "femme de 15 à 65 ans hors grossesse",
                      "Pregnancy – First trimester": "grossesse, 1er trimestre",
                      "Pregnancy – Second trimester": "grossesse, 2e trimestre",
                      "Pregnancy – Third trimester": "grossesse, 3e trimestre"}

    def _anaemia_alert(self, s: dict, ctx) -> Optional[dict]:
        if s.get("score_id") != "who_anaemia_2024" or s.get("validator") == "rejected":
            return None
        rng, cutoff = s.get("adjusted_range"), s.get("cutoff_g_l")
        if s.get("status") not in ("computed", "indeterminate") or not rng or cutoff is None or not rng[1] < cutoff:
            return None   # pas d'anémie, ou anémie seulement possible (fourchette à cheval sur le seuil) : pas d'alerte
        cls = s.get("classification") if s.get("status") == "computed" else None
        severity = self.ANAEMIA_SEVERITY.get(cls, "moderate")
        what = cls or "anémie (sévérité à préciser : %s)" % (s.get("reason") or "données manquantes")
        fr = lambda x: ("%g" % x).replace(".", ",")
        pop = self.ANAEMIA_POP_FR.get(s.get("population"), s.get("population"))
        msg = ("ALERTE : %s selon les seuils de l'OMS 2024 (%s : seuil %s g/L ; Hb %s g/L%s). Recherche de la cause et "
               "conduite : décision du médecin." % (what, pop, fr(cutoff), fr(s.get("haemoglobin_g_l")),
                                                     "" if rng[0] == rng[1] else ", valeur ajustée %s à %s g/L" % (fr(rng[0]), fr(rng[1]))))
        quotes = [self.sources.citation(q) for q in s.get("source_refs", [])]
        block = {"rule_id": "who_anaemia_2024", "outcome": "met", "message": msg, "general_message": msg, "branch_message": None,
                 "action_type": "alert", "validator": s.get("validator"), "validation_status": s.get("validation_status"),
                 "quotes": quotes, "divergences": None, "limitations": s.get("limitations"),
                 "interpretation_notes": "Alerte dérivée du score who_anaemia_2024 (décision du relecteur, 11/12/2026) ; gravité : "
                                         "sévère = élevée, modérée = modérée, légère = faible ; sévérité incertaine = modérée."}
        block["evidence_policy"] = self.policy.annotate(quotes)
        used = [s.get("haemoglobin_g_l"), s.get("population"), rng]
        return dict(block, kind="alert", alert_id="who_anaemia_2024:%s" % _sha([ctx.reference_date, used])[:12],
                    priority=55, severity=severity, acknowledged=False, possible_only=False, to_confirm=[])

    def run_rule_tests(self) -> List[dict]:
        """Exécute les cas de test embarqués dans chaque règle (observations datées du jour de référence)."""
        out = []
        for rule in self.repo.rules:
            for tc in rule["tests"]:
                obs = [dict(o, observed_at=o.get("observed_at", "2026-12-05")) for o in tc["observations"]]
                ctx = PatientContext({"reference_date": "2026-12-05", "observations": obs}, self.vd)
                got = evaluate_rule(rule, ctx, self._dependency_outcomes(rule, ctx))["outcome"]
                out.append({"rule_id": rule["rule_id"], "test": tc["name"], "expected": tc["expect"], "got": got,
                            "ok": got == tc["expect"] and not ctx.input_errors, "input_errors": ctx.input_errors})
        return out


def diff_assessments(old: dict, new: dict) -> dict:
    """Réévaluation contextuelle : ce qui a changé entre deux évaluations, et pourquoi (données utilisées)."""
    o = {r["rule_id"]: r for r in old.get("rules", [])}
    changes = []
    for r in new.get("rules", []):
        prev = o.get(r["rule_id"])
        if prev is None or prev["outcome"] != r["outcome"]:
            changes.append({"item": r["rule_id"], "before": prev and prev["outcome"], "after": r["outcome"],
                            "data_used_now": r["used"]})
    os_ = {s["score_id"]: s for s in old.get("scores", [])}
    for s in new.get("scores", []):
        p = os_.get(s["score_id"], {})
        keys = ("status", "value", "classification", "probability", "min", "max", "category")
        if any(p.get(k) != s.get(k) for k in keys):
            changes.append({"item": s["score_id"], "before": {k: p.get(k) for k in keys if k in p},
                            "after": {k: s.get(k) for k in keys if k in s}})
    oa = {a["rule_id"] for a in old.get("alerts", [])}
    na = {a["rule_id"] for a in new.get("alerts", [])}
    return {"previous_assessment_sha256": old.get("assessment_sha256"), "assessment_sha256": new.get("assessment_sha256"),
            "new_alerts": sorted(na - oa), "resolved_alerts": sorted(oa - na), "changes": changes}
