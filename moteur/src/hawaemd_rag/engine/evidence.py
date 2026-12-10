# -*- coding: utf-8 -*-
"""Politique de preuves (data/clinical_engine/evidence_policy.json).

Classe l'organisme de chaque source citée (portée du glossaire du référentiel : FR, EU, INT, UK, US, CA, TN) et
ordonne les citations d'un bloc. Aucune source n'est jamais retirée : la politique désigne la source de rang le plus
élevé, les autres positions restent affichées, et la décision reste au médecin.
"""
import json
import os
import re
from typing import Dict, List, Optional

from .context import DEFAULT_DIR

ROOT = os.path.abspath(os.path.join(DEFAULT_DIR, "..", ".."))


class EvidencePolicy:
    def __init__(self, policy: dict, societies: Dict[str, str]):
        self.policy = policy
        self.version = policy["version"]
        self.scope_of = dict(societies)                      # acronyme -> portée
        self.aliases = policy.get("aliases", {})
        self.extra = policy.get("extra_organisations", {})
        self.unclassified = policy["unclassified_tier"]
        self.tier_of_org: Dict[str, int] = {}
        self.tier_of_scope: Dict[str, int] = {}
        for t in policy["tiers"]:
            for o in t.get("organisations", []):
                self.tier_of_org[o] = t["tier"]
            for s in t.get("scopes", []):
                self.tier_of_scope.setdefault(s, t["tier"])
        self.labels = {t["tier"]: t["label"] for t in policy["tiers"]}
        self.status = {t["tier"]: t["status"] for t in policy["tiers"]}
        # acronymes multi-mots d'abord (« Endocrine Society » avant « ES… »)
        names = sorted(set(self.scope_of) | set(self.aliases), key=len, reverse=True)
        self._re = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(n) for n in names))

    @classmethod
    def load(cls, base_dir: str = DEFAULT_DIR, kb_dir: Optional[str] = None):
        with open(os.path.join(base_dir, "evidence_policy.json"), encoding="utf-8") as f:
            policy = json.load(f)
        kb_dir = kb_dir or os.path.join(ROOT, "data", "kb")
        socs = {}
        with open(os.path.join(kb_dir, "societes.jsonl"), encoding="utf-8") as f:
            for line in f:
                s = json.loads(line)
                socs[s["acronym"]] = s["scope"]
        return cls(policy, socs)

    def classify(self, source_society: Optional[str]) -> dict:
        """Organismes reconnus dans le libellé de la source, et rang (le meilleur des organismes reconnus)."""
        text = source_society or ""
        for name, scope in self.extra.items():
            if name in text:
                return {"organisations": [name], "scope": scope, "tier": self.tier_of_scope.get(scope, self.unclassified)}
        orgs = []
        for m in self._re.finditer(text):
            o = self.aliases.get(m.group(1), m.group(1))
            if o not in orgs:
                orgs.append(o)
        if not orgs:
            return {"organisations": [], "scope": None, "tier": self.unclassified}
        best = min(orgs, key=lambda o: (self.tier_of_org.get(o) or self.tier_of_scope.get(self.scope_of.get(o), self.unclassified)))
        tier = self.tier_of_org.get(best) or self.tier_of_scope.get(self.scope_of.get(best), self.unclassified)
        return {"organisations": orgs, "scope": self.scope_of.get(best), "tier": tier}

    def annotate(self, quotes: List[Optional[dict]]) -> dict:
        """Ajoute le rang à chaque citation, les ordonne (tri stable) et rend l'annotation du bloc."""
        qs = [q for q in quotes if q]
        for q in qs:
            c = self.classify(q.get("source_society"))
            q["policy_tier"], q["policy_organisations"] = c["tier"], c["organisations"]
        qs.sort(key=lambda q: q["policy_tier"])
        quotes[:] = qs
        tiers = sorted({q["policy_tier"] for q in qs})
        ann = {"policy_version": self.version, "tiers_cited": tiers,
               "tier1_cited": 1 in tiers, "unclassified_sources": [q["ref"] for q in qs if q["policy_tier"] == self.unclassified]}
        if len(tiers) > 1:
            top = qs[0]
            ann.update(preferred_ref=top["ref"], preferred_tier_label=self.labels.get(top["policy_tier"]),
                       preferred_tier_status=self.status.get(top["policy_tier"]),
                       note="Sources de rangs différents : citées dans l'ordre de la politique de preuves ; aucune n'est "
                            "écartée. Décision du médecin.")
        if not ann["tier1_cited"]:
            ann["tier1_note"] = "Aucune source HAS / CNGOF citée par cet élément."
        return ann
