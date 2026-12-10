# -*- coding: utf-8 -*-
"""Journal d'audit et observabilité (JSONL, ajout seul).

Aucune donnée patiente en clair : la référence patiente est pseudonymisée (HMAC-SHA256 avec la clé
HAWAEMD_AUDIT_KEY) ; ni valeurs cliniques, ni texte libre ne sont journalisés, seulement des identifiants de règles,
de scores, d'alertes, des comptes et des durées.
"""
import datetime as dt
import hashlib
import hmac
import json
import os
import secrets
import threading
from collections import Counter
from typing import Optional

_LOCK = threading.Lock()
_EPHEMERAL_KEY = secrets.token_bytes(32)


def pseudonym(patient_ref: Optional[str]) -> Optional[str]:
    if not patient_ref:
        return None
    key = os.environ.get("HAWAEMD_AUDIT_KEY")
    k = key.encode("utf-8") if key else _EPHEMERAL_KEY   # sans clé configurée : pseudonyme non réutilisable entre exécutions
    return hmac.new(k, str(patient_ref).encode("utf-8"), hashlib.sha256).hexdigest()[:24]


class AuditLog:
    def __init__(self, path: Optional[str]):
        self.path = path

    def write(self, event: str, **fields):
        if not self.path:
            return
        rec = {"ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "event": event}
        rec.update(fields)
        line = json.dumps(rec, ensure_ascii=False, sort_keys=True)
        with _LOCK:
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line + "\n")

    def assessment(self, a: dict, role: Optional[str]):
        self.write("assessment", role=role, patient=pseudonym(a.get("_patient_ref")),
                   assessment_sha256=a["assessment_sha256"], engine_version=a["engine"]["version"],
                   ruleset_sha256=a["engine"]["ruleset_sha256"],
                   rules_met=[r["rule_id"] for r in a["rules"] if r["outcome"] in ("met", "possible")],
                   rules_indeterminate=[r["rule_id"] for r in a["rules"] if r["outcome"] == "indeterminate"],
                   scores_computed=[s["score_id"] for s in a["scores"] if s.get("status") == "computed" or "min" in s],
                   alerts=[x["alert_id"] for x in a["alerts"]], n_missing=len(a["missing_information"]),
                   n_contradictions=len(a["contradictions"]), n_input_errors=len(a["input_errors"]),
                   validator_rejections=sum(1 for v in a["validation"] if v["verdict"] == "rejected"),
                   abstentions=len(a["abstentions"]), pending_rule_uses=a["engine"]["pending_rules_used"],
                   duration_ms=a["_duration_ms"])

    def acknowledge(self, alert_id: str, role: str, user_ref: Optional[str]):
        self.write("alert_acknowledged", alert_id=alert_id, role=role, user=pseudonym(user_ref))


def metrics(path: str) -> dict:
    """Tableau de bord d'administration (agrégats dé-identifiés) calculé à partir du journal."""
    c, rules, alerts, durations = Counter(), Counter(), Counter(), []
    if not os.path.exists(path):
        return {"events": 0}
    with open(path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            c[e["event"]] += 1
            if e["event"] == "assessment":
                rules.update(e["rules_met"])
                alerts.update(a.split(":")[0] for a in e["alerts"])
                durations.append(e["duration_ms"])
                c["missing_total"] += e["n_missing"]
                c["contradictions_total"] += e["n_contradictions"]
                c["validator_rejections"] += e["validator_rejections"]
                c["abstentions_total"] += e["abstentions"]
                c["pending_rule_uses"] += len(e["pending_rule_uses"])
                c["input_errors_total"] += e["n_input_errors"]
    durations.sort()
    return {"counts": dict(c), "rules_met": dict(rules), "alerts": dict(alerts),
            "duration_ms": {"n": len(durations), "median": durations[len(durations) // 2] if durations else None,
                            "max": durations[-1] if durations else None}}
