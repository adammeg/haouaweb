# -*- coding: utf-8 -*-
"""Module 1 — contexte patient temporel.

Principes :
  * une valeur absente n'est jamais une valeur négative : elle a le statut `not_documented` ;
  * statuts distincts : recorded (valeur saisie ; pour un booléen, False = négatif documenté), unknown,
    not_documented, not_performed, not_applicable, outdated (valeur trop ancienne), conflicting (valeurs actuelles
    discordantes), invalid (saisie hors bornes techniques ou d'unité inconnue) ;
  * l'âge gestationnel est vieilli jusqu'à la date de référence (temporalité) ;
  * les variables dérivées (âge, IMC, AG en semaines, multiparité) gardent la trace de leurs sources.
Aucune valeur manquante n'est complétée.
"""
import datetime as dt
import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

RECORDED, UNKNOWN, NOT_DOCUMENTED, NOT_PERFORMED, NOT_APPLICABLE = (
    "recorded", "unknown", "not_documented", "not_performed", "not_applicable")
OUTDATED, CONFLICTING, INVALID = "outdated", "conflicting", "invalid"
INPUT_STATUSES = {RECORDED, UNKNOWN, NOT_DOCUMENTED, NOT_PERFORMED, NOT_APPLICABLE}

DEFAULT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "clinical_engine"))


def _date(s) -> Optional[dt.date]:
    if s is None or isinstance(s, dt.date):
        return s
    return dt.date.fromisoformat(str(s)[:10])


@dataclass
class Value:
    """Valeur courante d'une variable, telle que le moteur l'utilise."""
    var: str
    status: str
    value: Any = None
    unit: Optional[str] = None
    observed_at: Optional[str] = None
    source: Optional[str] = None
    derived_from: List[str] = field(default_factory=list)
    note: Optional[str] = None
    date_approximate: bool = False

    @property
    def known(self) -> bool:
        return self.status == RECORDED

    def to_dict(self) -> dict:
        d = {"var": self.var, "status": self.status, "value": self.value, "unit": self.unit,
             "observed_at": self.observed_at, "source": self.source}
        if self.derived_from:
            d["derived_from"] = self.derived_from
        if self.note:
            d["note"] = self.note
        if self.date_approximate:
            d["date_approximate"] = True
        return d


def check_implications(imp: dict, vars_: Dict[str, dict]) -> List[str]:
    """Relations entre variables (implications.json) : variables connues et booléennes, pas d'implication circulaire."""
    errs = []
    def boolean(v):
        return v in vars_ and vars_[v].get("type") == "boolean"
    for e in imp.get("implies", []):
        for v in [e.get("if")] + list(e.get("then", [])):
            if not boolean(v):
                errs.append("implication : variable inconnue ou non booléenne : %s" % v)
    for e in imp.get("ask", []):
        if not boolean(e.get("if")):
            errs.append("question liée : variable de départ inconnue ou non booléenne : %s" % e.get("if"))
        for v in e.get("ask", []):
            if v not in vars_:
                errs.append("question liée : variable inconnue : %s" % v)
    graph = {}
    for e in imp.get("implies", []):
        graph.setdefault(e.get("if"), set()).update(e.get("then", []))
    def reach(a, seen):
        for b in graph.get(a, ()):
            if b not in seen:
                seen.add(b)
                reach(b, seen)
        return seen
    for a in graph:
        if a in reach(a, set()):
            errs.append("implication circulaire depuis %s" % a)
    return errs


class VariableDictionary:
    def __init__(self, data: dict, implications: Optional[dict] = None):
        self.version = data.get("version")
        self.vars: Dict[str, dict] = {v["id"]: v for v in data["variables"]}
        self.implications = implications or {"implies": [], "ask": []}
        self.implications_errors = check_implications(self.implications, self.vars)
        if self.implications_errors:   # fichier non conforme : aucune implication appliquée
            self.implications = {"implies": [], "ask": []}

    @classmethod
    def load(cls, base_dir: str = DEFAULT_DIR):
        with open(os.path.join(base_dir, "variables.json"), encoding="utf-8") as f:
            data = json.load(f)
        imp = None
        path = os.path.join(base_dir, "implications.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                imp = json.load(f)
        return cls(data, imp)

    def __contains__(self, k):
        return k in self.vars

    def __getitem__(self, k):
        return self.vars[k]


class InputError(ValueError):
    pass


def parse_ga(v) -> int:
    """Âge gestationnel saisi en jours, en « 24+3 » ou en {"weeks": 24, "days": 3}."""
    if isinstance(v, bool):
        raise InputError("âge gestationnel invalide")
    if isinstance(v, int):
        return v
    if isinstance(v, dict):
        w, d = v.get("weeks"), v.get("days", 0)
        if not isinstance(w, int) or not isinstance(d, int) or not 0 <= d <= 6:
            raise InputError("âge gestationnel invalide (semaines entières, jours 0-6)")
        return 7 * w + d
    if isinstance(v, str) and "+" in v:
        w, d = v.split("+", 1)
        return parse_ga({"weeks": int(w), "days": int(d)})
    raise InputError("âge gestationnel invalide")


class PatientContext:
    """Contexte d'une patiente à une date de référence, construit à partir d'observations datées.

    Format d'entrée :
      {"patient_ref": "...", "reference_date": "AAAA-MM-JJ",
       "observations": [{"var": "sbp", "value": 165, "unit": "mmHg", "observed_at": "AAAA-MM-JJ", "source": "...",
                         "status": "recorded", "dating_reference": false}, ...]}
    """

    def __init__(self, data: dict, vd: VariableDictionary):
        if not isinstance(data, dict):
            raise InputError("objet JSON attendu")
        self.vd = vd
        self.patient_ref = data.get("patient_ref")
        self.reference_date = _date(data.get("reference_date")) or dt.date.today()
        self.raw: List[dict] = list(data.get("observations") or [])
        self.input_errors: List[dict] = []
        self.conflicts: List[dict] = []
        self.history: Dict[str, List[dict]] = {}
        self.values: Dict[str, Value] = {}
        self._build()

    # ------------------------------------------------------------------
    def _normalize(self, o: dict) -> Optional[dict]:
        var = o.get("var")
        if var not in self.vd:
            self.input_errors.append({"var": var, "error": "variable inconnue du dictionnaire"})
            return None
        spec = self.vd[var]
        if spec.get("derived_from") and var not in ("age_years", "bmi"):
            self.input_errors.append({"var": var, "error": "variable dérivée : saisir ses sources"})
            return None
        if o.get("provenance") == "llm_extraction" and o.get("confirmed_by_clinician") is not True:
            self.input_errors.append({"var": var, "error": "valeur proposée par extraction LLM, non confirmée par le "
                                                          "médecin : ignorée"})
            return None
        status = o.get("status", RECORDED)
        if status not in INPUT_STATUSES:
            self.input_errors.append({"var": var, "error": "statut inconnu : %r" % status})
            return None
        try:
            obs_at = _date(o.get("observed_at"))
        except ValueError:
            self.input_errors.append({"var": var, "error": "date d'observation invalide"})
            return None
        if obs_at and obs_at > self.reference_date:
            self.input_errors.append({"var": var, "error": "observation postérieure à la date de référence"})
            return None
        n = {"var": var, "status": status, "observed_at": obs_at, "source": o.get("source"),
             "provenance": o.get("provenance", "manual"),
             "dating_reference": bool(o.get("dating_reference")), "date_approximate": bool(o.get("date_approximate")),
             "value": None, "unit": None}
        if status != RECORDED:
            return n
        v, unit = o.get("value"), o.get("unit") or spec.get("unit")
        t = spec["type"]
        try:
            if var == "ga_days":
                v, unit = parse_ga(v), "days"
            elif t == "boolean":
                if not isinstance(v, bool):
                    raise InputError("booléen attendu (true/false)")
            elif t in ("number", "integer"):
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise InputError("nombre attendu")
                if t == "integer" and int(v) != v:
                    raise InputError("entier attendu")
            elif t == "enum":
                v = str(v)
                if v not in spec["values"]:
                    raise InputError("valeur hors liste %s" % spec["values"])
            elif t == "enum_set":
                if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                    raise InputError("liste de valeurs attendue")
                bad = [x for x in v if x not in spec["values"]]
                if bad:
                    raise InputError("valeur(s) hors liste : %s" % ", ".join(bad[:5]))
                v = sorted(set(v))
            elif t == "date":
                v = _date(v).isoformat()
            bounds = spec.get("technical_bounds")
            if bounds is not None and t in ("number", "integer"):
                if unit not in bounds:
                    raise InputError("unité %r non acceptée (unités : %s)" % (unit, sorted(bounds)))
                lo, hi = bounds[unit]
                if not lo <= v <= hi:
                    raise InputError("valeur hors des bornes techniques de saisie [%s ; %s] %s" % (lo, hi, unit))
        except (InputError, ValueError, TypeError) as e:
            self.input_errors.append({"var": var, "error": str(e)})
            return None
        n.update(value=v, unit=unit)
        return n

    def _build(self):
        by_var: Dict[str, List[dict]] = {}
        for o in self.raw:
            n = self._normalize(o)
            if n:
                by_var.setdefault(n["var"], []).append(n)
        for var, obs in by_var.items():
            self.history[var] = sorted(obs, key=lambda x: (x["observed_at"] or dt.date.min))
            self.values[var] = self._current(var, obs)
        self._derive()

    def _age_value(self, n: dict) -> Any:
        """Vieillit l'âge gestationnel jusqu'à la date de référence."""
        if n["var"] == "ga_days" and n["observed_at"]:
            return n["value"] + (self.reference_date - n["observed_at"]).days
        return n["value"]

    def _current(self, var: str, obs: List[dict]) -> Value:
        spec = self.vd[var]
        dated = [o for o in obs if o["observed_at"]]
        undated = [o for o in obs if not o["observed_at"]]
        if spec.get("temporal") == "ages_with_time":
            rec = [o for o in obs if o["status"] == RECORDED]
            if undated and any(o["status"] == RECORDED for o in undated):
                return Value(var, INVALID, note="âge gestationnel sans date d'observation : impossible de le vieillir")
            refs = [o for o in rec if o["dating_reference"]]
            pool = refs[-1:] if refs else rec
            aged = {self._age_value(o) for o in pool}
            if len(aged) > 1:
                self.conflicts.append({"var": var, "kind": "dating_disagreement",
                                       "values_at_reference_date": sorted(aged),
                                       "detail": "Âges gestationnels discordants une fois ramenés à la date de référence ; "
                                                 "marquer l'observation de datation retenue (dating_reference)."})
                return Value(var, CONFLICTING, note="datations discordantes")
            if pool:
                o = pool[-1]
                return Value(var, RECORDED, self._age_value(o), "days", o["observed_at"].isoformat(), o["source"],
                             note="vieilli depuis le %s" % o["observed_at"].isoformat())
            o = obs[-1]
            return Value(var, o["status"], observed_at=o["observed_at"] and o["observed_at"].isoformat())
        # dernière date d'observation ; les observations sans date passent après les datées
        if dated:
            last_day = max(o["observed_at"] for o in dated)
            latest = [o for o in dated if o["observed_at"] == last_day]
        else:
            latest = undated
        recorded = [o for o in latest if o["status"] == RECORDED]
        if len({json.dumps([o["value"], o["unit"]]) for o in recorded}) > 1:
            self.conflicts.append({"var": var, "kind": "conflicting_values",
                                   "values": [{"value": o["value"], "unit": o["unit"], "source": o["source"]} for o in recorded],
                                   "observed_at": latest[0]["observed_at"] and latest[0]["observed_at"].isoformat(),
                                   "detail": "Valeurs différentes à la même date : non résolu automatiquement."})
            return Value(var, CONFLICTING, note="valeurs discordantes à la même date")
        o = recorded[-1] if recorded else latest[-1]
        obs_at = o["observed_at"].isoformat() if o["observed_at"] else None
        vd_days = spec.get("validity_days")
        if o["status"] == RECORDED and vd_days is not None:
            if o["observed_at"] is None:
                return Value(var, OUTDATED, o["value"], o["unit"], None, o["source"],
                             note="valeur non datée pour une variable à durée de validité (%d j)" % vd_days)
            age = (self.reference_date - o["observed_at"]).days
            if age > vd_days:
                return Value(var, OUTDATED, o["value"], o["unit"], obs_at, o["source"],
                             note="valeur de %d j, au-delà de la durée de validité configurée (%d j)" % (age, vd_days), date_approximate=o["date_approximate"])
        # D8 (10/12/2026) : date de mesure non recueillie (date de sauvegarde du dossier) : signalée, jamais corrigée.
        return Value(var, o["status"], o["value"], o["unit"], obs_at, o["source"], date_approximate=o["date_approximate"])

    def _derive(self):
        V = self.values
        if "age_years" not in V and "birth_date" in V and V["birth_date"].known:
            b = _date(V["birth_date"].value)
            r = self.reference_date
            years = r.year - b.year - ((r.month, r.day) < (b.month, b.day))
            V["age_years"] = Value("age_years", RECORDED, years, "years", r.isoformat(), "dérivé", ["birth_date"])
        if "bmi" not in V:
            w, h = V.get("weight_kg"), V.get("height_cm")
            if w and h and w.known and h.known:
                bmi = w.value / (h.value / 100.0) ** 2
                V["bmi"] = Value("bmi", RECORDED, round(bmi, 2), "kg/m2", w.observed_at, "dérivé (poids / taille²)",
                                 ["weight_kg", "height_cm"], note="arrondi à 2 décimales (précision du tableau OMS)")
            elif w and w.status == OUTDATED:
                V["bmi"] = Value("bmi", OUTDATED, note="poids hors durée de validité")
        ga = V.get("ga_days")
        if ga and ga.known:
            V["ga_weeks"] = Value("ga_weeks", RECORDED, round(ga.value / 7.0, 4), "weeks", ga.observed_at, "dérivé", ["ga_days"])
            V["ga_completed_weeks"] = Value("ga_completed_weeks", RECORDED, ga.value // 7, "weeks", ga.observed_at, "dérivé",
                                            ["ga_days"])
            tri, preg = V.get("pregnancy_trimester"), V.get("pregnant")
            if (tri is None or not tri.known) and preg is not None and preg.known and preg.value is True and ga.value >= 0:
                # D6 (10/12/2026) : convention sans source dans la base, validée par le relecteur le 04/12/2026
                # (1er trimestre jusqu'à 13+6 SA, 2e de 14+0 à 27+6, 3e à partir de 28+0) ; un trimestre saisi reste prioritaire.
                t = "1" if ga.value < 98 else ("2" if ga.value < 196 else "3")
                V["pregnancy_trimester"] = Value("pregnancy_trimester", RECORDED, t, None, ga.observed_at,
                                                 "dérivé du terme (convention 14+0 / 28+0 SA)", ["ga_days"],
                                                 note="convention validée par le relecteur le 04/12/2026 (aucune définition sourcée)")
        p = V.get("parity")
        if p and p.known and "multiparous" not in V:
            V["multiparous"] = Value("multiparous", RECORDED, p.value >= 1, None, p.observed_at, "dérivé (parité ≥ 1)", ["parity"])
        self._derive_hcg_change()
        self._apply_implications()

    def _derive_hcg_change(self):
        """Variation de l'hCG sérique entre les deux derniers dosages datés (NICE NG126 1.8.5 : deux dosages « as near
        as possible to 48 hours apart (but no earlier) »). Les dates ne portent pas l'heure : seul un écart d'exactement
        2 jours est interprété ; sinon la variation reste inconnue, avec la raison (aucune extrapolation à 48 h).
        Sens et amplitude sont deux variables, pour que les seuils de la source (63 %, 50 %) s'écrivent tels qu'imprimés."""
        V = self.values
        if "serum_hcg_change_48h_direction" in V or "serum_hcg_change_48h_magnitude_pct" in V:
            return
        pts = [o for o in self.history.get("serum_hcg", []) if o["status"] == RECORDED and o["observed_at"]]
        if len(pts) < 2:
            return
        by_day = {}
        for o in pts:
            by_day.setdefault(o["observed_at"], []).append(o)
        days = sorted(by_day)
        if len(days) < 2:
            return
        d1, d2 = days[-2], days[-1]
        if len(by_day[d1]) > 1 or len(by_day[d2]) > 1:
            note = "plusieurs dosages d'hCG le même jour : variation non calculée"
            for var in ("serum_hcg_change_48h_direction", "serum_hcg_change_48h_magnitude_pct"):
                V[var] = Value(var, UNKNOWN, derived_from=["serum_hcg"], note=note)
            return
        a, b = by_day[d1][0], by_day[d2][0]
        gap = (d2 - d1).days
        src = "dérivé (hCG du %s et du %s)" % (d1.isoformat(), d2.isoformat())
        if gap != 2 or a["unit"] != b["unit"] or not a["value"]:
            note = ("dosages espacés de %d jour(s) : la variation à 48 heures n'est pas calculée (NICE NG126 1.8.5)" % gap
                    if gap != 2 else "unités différentes ou premier dosage nul : variation non calculée")
            for var in ("serum_hcg_change_48h_direction", "serum_hcg_change_48h_magnitude_pct"):
                V[var] = Value(var, UNKNOWN, observed_at=d2.isoformat(), source=src, derived_from=["serum_hcg"], note=note)
            return
        pct = round((b["value"] - a["value"]) / a["value"] * 100.0, 1)
        direction = "increase" if pct > 0 else "decrease" if pct < 0 else "unchanged"
        V["serum_hcg_change_48h_direction"] = Value("serum_hcg_change_48h_direction", RECORDED, direction, None,
                                                    d2.isoformat(), src, ["serum_hcg"])
        V["serum_hcg_change_48h_magnitude_pct"] = Value("serum_hcg_change_48h_magnitude_pct", RECORDED, abs(pct), "%",
                                                        d2.isoformat(), src, ["serum_hcg"],
                                                        note="(hCG2 − hCG1) / hCG1, valeur absolue arrondie au dixième de %")

    def _apply_implications(self):
        """Implications sûres (implications.json, défaut D5) : une donnée précise vraie rend vraie la donnée générale
        non saisie ; une donnée générale saisie n'est jamais modifiée (« non » contraire = contradiction signalée)."""
        V = self.values
        self.implication_conflicts: List[dict] = []
        changed = True
        while changed:   # jusqu'au point fixe (chaînes d'implications ; pas de cycle : contrôlé au chargement)
            changed = False
            for e in self.vd.implications.get("implies", []):
                a = V.get(e["if"])
                if not (a and a.known and a.value is True):
                    continue
                for b in e["then"]:
                    cur = V.get(b)
                    if cur is None or cur.status in (NOT_DOCUMENTED, UNKNOWN):
                        V[b] = Value(b, RECORDED, True, None, a.observed_at, "dérivé (implication : %s)" % e["if"], [e["if"]],
                                     note="déduit de « %s » (implications.json)" % self.vd[e["if"]]["label"])
                        changed = True
                    elif cur.known and cur.value is False and \
                            not any(c["then"] == b and c["if"] == e["if"] for c in self.implication_conflicts):
                        self.implication_conflicts.append({"if": e["if"], "then": b})

    # ------------------------------------------------------------------
    def get(self, var: str) -> Value:
        v = self.values.get(var)
        if v is not None:
            return v
        if var not in self.vd:
            raise KeyError("variable inconnue : %s" % var)
        return Value(var, NOT_DOCUMENTED)

    def phase(self) -> Value:
        """Phase grossesse / post-partum (pour les règles et scores qui en dépendent)."""
        p, pp = self.get("pregnant"), self.get("postpartum")
        if p.known and p.value is True:
            return Value("phase", RECORDED, "antenatal")
        if pp.known and pp.value is True:
            return Value("phase", RECORDED, "postnatal")
        if p.known and pp.known:
            return Value("phase", RECORDED, "none")
        return Value("phase", UNKNOWN, note="statut grossesse / post-partum non documenté")

    def summary(self) -> List[dict]:
        return [self.values[k].to_dict() for k in sorted(self.values)]
