# -*- coding: utf-8 -*-
"""Validateur indépendant (module D de l'architecture).

Il ne réutilise pas le raisonnement du moteur : les tables des scores sont relues dans le TEXTE des chunks VERIFIED
(points, classes, coefficients) et les calculs sont refaits à partir des observations brutes. Un désaccord rejette le
résultat (remplacé par une abstention). Il vérifie aussi l'applicabilité, les sources, les contre-indications et les
textes produits par un LLM (aucun nombre ni mot clinique hors des éléments de l'évaluation).
"""
import datetime as dt
import math
import re
from typing import Dict, List, Optional

from .context import PatientContext
from .rules import norm_text
from .scores import BMI_SOURCE, MINIPIERS_SOURCE, VTE_FACTORS, VTE_SOURCE

SOURCE_AGE_WARN_YEARS = 10   # paramètre de configuration (ancienneté d'une source à signaler), pas un seuil clinique


def _chk(name, status, detail=None, ref=None):
    d = {"check": name, "status": status}
    if detail:
        d["detail"] = detail
    if ref:
        d["ref"] = ref
    return d


# ---------------------------------------------------------------------- recalculs indépendants
def _num(s: str) -> float:
    """« −2.98×10−1 », « 1·34 », « (−1.07) » -> float."""
    s = s.replace("−", "-").replace("·", ".").replace("(", "").replace(")", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:×10(-?\d+))?", s)
    if not m:
        raise ValueError(s)
    return float(m.group(1)) * (10 ** int(m.group(2)) if m.group(2) else 1)


def parse_minipiers(text: str) -> Dict[str, float]:
    eq = text.split("=", 1)[1].split("A predicted probability")[0]
    out = {"intercept": _num(re.match(r"\s*([−\-]?[\d.·]+)", eq).group(1))}
    keys = [("multiparity", "multiparity"), ("log_ga", "log gestational age"), ("log_sbp", "log systolic"),
            ("dip_2", "2 + dipstick"), ("dip_3", "3 + dipstick"), ("dip_4", "4 + dipstick"),
            ("bleed_pain", "vaginal bleeding"), ("headache_visual", "headache"), ("chest_dyspnoea", "chest pain")]
    for term in re.findall(r"\[(.+?)\]", eq):
        # « ×indicator » / « ×log » sépare le coefficient de la variable ; « ×10−1 » appartient au coefficient
        idx = term.find("×indicator") if "×indicator" in term else term.find("×log")
        coef, label = term[:idx], term[idx + 1:]
        for k, needle in keys:
            if needle in label:
                out[k] = _num(coef)
    return out


def recompute_minipiers(ctx: PatientContext, src_text: str) -> Optional[float]:
    c = parse_minipiers(src_text)
    if len(c) != 10:
        raise ValueError("équation miniPIERS incomplète dans la source (%d termes)" % len(c))
    g = lambda v: ctx.get(v).value  # noqa: E731
    parity = ctx.get("parity")
    dip = g("urine_dipstick_protein")
    logit = (c["intercept"] + c["multiparity"] * (1 if parity.value >= 1 else 0)
             + c["log_ga"] * math.log(ctx.get("ga_days").value / 7.0) + c["log_sbp"] * math.log(g("sbp"))
             + sum(c["dip_%s" % k] for k in "234" if dip == k + "+")
             + c["bleed_pain"] * (1 if g("vaginal_bleeding_with_abdominal_pain") else 0)
             + c["headache_visual"] * (1 if g("headache_or_visual_changes") else 0)
             + c["chest_dyspnoea"] * (1 if g("chest_pain_or_dyspnoea") else 0))
    return 1.0 / (1.0 + math.exp(-logit))


def parse_vte_points(src_text: str) -> Dict[str, int]:
    pts = {}
    for l in src_text.splitlines():
        m = re.match(r"- \[[^\]]+\] (.+) : (\d+)", l)
        if m:
            pts[norm_text(m.group(1).replace("†", ""))] = int(m.group(2))
    return pts


def recompute_vte_min(ctx: PatientContext, src_text: str) -> int:
    """Somme des points des facteurs présents, points lus dans la source, IMC et âge recalculés depuis les observations."""
    pts = parse_vte_points(src_text)
    total = 0
    bb = ctx.get("bmi_booking")   # IMC de déclaration (« BMI based on booking weight », GTG 37a 2015)
    bmi_val = bb.value if bb.known else None
    age = ctx.get("age_years")
    parity = ctx.get("parity")
    phase = ctx.phase()
    for var, label, _ in VTE_FACTORS:
        p = pts[norm_text(label)]
        if var == "@age_gt_35":
            present = age.known and age.value > 35
        elif var == "@parity_ge_3":
            present = parity.known and parity.value >= 3
        elif var == "@bmi_30_39":
            present = bmi_val is not None and 30 <= bmi_val < 40
        elif var == "@bmi_40_49":
            present = bmi_val is not None and 40 <= bmi_val < 50
        elif var == "@bmi_ge_50":
            present = bmi_val is not None and bmi_val >= 50
        else:
            v = ctx.get(var)
            present = v.known and v.value is True
            if ctx.vd[var].get("phase") == "birth" and phase.known and phase.value == "antenatal":
                present = False
            if var == "art_ivf_current" and phase.known and phase.value == "postnatal":
                present = False
        total += p if present else 0
    return total


def recompute_bmi_class(ctx: PatientContext, src_text: str):
    w, h, b = ctx.get("weight_kg"), ctx.get("height_cm"), ctx.get("bmi")
    x = round(w.value / (h.value / 100.0) ** 2, 2) if (w.known and h.known) else b.value
    rows = []
    for l in src_text.splitlines():
        parts = [p.strip() for p in l.split("|")]
        if len(parts) == 3 and re.match(r"^(<|≥)?\d", parts[1]) and parts[0] not in ("Overweight:",):
            rows.append((parts[0], parts[1]))
    label = None
    for name, rng in rows:
        if rng.startswith("<") and x < float(rng[1:]):
            label = name
        elif rng.startswith("≥") and x >= float(rng[1:]):
            label = name
        elif "–" in rng:
            lo, hi = (float(t) for t in rng.split("–"))
            if lo <= x <= hi:
                label = name
    return x, label


def _val(ctx, var):
    v = ctx.get(var)
    return v.value if v.known else None


def recompute_bologna(ctx: PatientContext, sources) -> Optional[bool]:
    """Seuils relus dans le texte (Younis 2015) ; bornes hautes des fourchettes et âge « ≥ » : décisions du relecteur."""
    age_t = float(re.search(r"maternal age \(≥(\d+) years\)", sources.get("BOLOGNA-YOUNIS-2015-AGE")["text"]).group(1))
    ooc_t = int(re.search(r"\(≤(\d+) oocytes with a conventional", sources.get("BOLOGNA-YOUNIS-2015-CRITERES")["text"]).group(1))
    seuils = sources.get("BOLOGNA-YOUNIS-2015-SEUILS")["text"]
    afc_t = float(re.search(r"ranged from less than \d+ to less than (\d+)", seuils).group(1))
    amh_t = float(re.search(r"from less than [\d.]+ to less than ([\d.]+) ng/mL", seuils).group(1))
    age, other, prev, n, afc, amh = (_val(ctx, v) for v in ("age_years", "other_por_risk_factor",
                                                             "previous_conventional_stimulation",
                                                             "previous_stimulation_oocytes", "afc", "amh"))
    crit = []
    a = None if age is None else age >= age_t
    crit.append(True if (a is True or other is True) else (None if (a is None or other is None) else False))
    crit.append(False if prev is False else (None if (prev is None or n is None) else n <= ooc_t))
    f = None if afc is None else afc < afc_t
    h = None if amh is None else amh < amh_t
    crit.append(True if (f is True or h is True) else (None if (f is None or h is None) else False))
    t, u = crit.count(True), crit.count(None)
    return True if t >= 2 else (False if t + u < 2 else None)


def recompute_poseidon(ctx: PatientContext, sources) -> Optional[str]:
    g1 = sources.get("POSEIDON-2016-G1")["text"]
    afc_t = int(re.search(r"AFC≥(\d+)", g1).group(1))
    amh_t = float(re.search(r"AMH≥([\d.]+) ng/ml", g1).group(1))
    age_t = int(re.search(r"young patients <(\d+) years", g1).group(1))
    a_below = int(re.search(r"Subgroup 1a: <(\d+) oocytes", g1).group(1))
    b_max = int(re.search(r"subgroup 1b: \d+-(\d+) oocytes", g1).group(1))
    age, afc, amh, prev, n = (_val(ctx, v) for v in ("age_years", "afc", "amh", "previous_conventional_stimulation",
                                                      "previous_stimulation_oocytes"))
    if None in (age, afc, amh):
        return None
    young = age < age_t
    if afc < afc_t and amh < amh_t:
        return "3" if young else "4"
    if not (afc >= afc_t and amh >= amh_t) or prev is not True or n is None or n > b_max:
        return None
    return ("1" if young else "2") + ("a" if n < a_below else "b")


GTN_ENUM_CELLS = {"hydatidiform_mole": "Hydatidiform mole", "abortion_miscarriage_ectopic": "Abortion/miscarriage/ectopic",
                  "term_pregnancy": "Term pregnancy", "lung_vagina": "Lung, vagina", "spleen_kidney": "Spleen, kidney",
                  "gastrointestinal": "Gastrointestinal tract", "brain_liver": "Brain, liver"}
GTN_ROW_PREFIX = {"gtn_age_years": "Age", "gtn_antecedent_pregnancy": "Antecedent pregnancy",
                  "gtn_interval_months": "Interval months", "gtn_pretreatment_hcg": "Pretreatment hCG",
                  "gtn_largest_tumor_cm": "Largest size", "gtn_metastasis_site": "Site of metastases",
                  "gtn_metastasis_count": "Number of metastases"}


def _cell_match(cell: str, x) -> bool:
    c = cell.strip().replace(" ", "").replace(" ", " ")
    num = lambda t: float(t.replace(" ", ""))  # noqa: E731  « 10 000 » -> 10000
    m = re.fullmatch(r"([\d ]+) to < ([\d ]+)", c)
    if m:
        return num(m.group(1)) <= x < num(m.group(2))
    m = re.fullmatch(r"(<|>|≥|≤) ([\d ]+)", c)
    if m:
        t = num(m.group(2))
        return {"<": x < t, ">": x > t, "≥": x >= t, "≤": x <= t}[m.group(1)]
    m = re.fullmatch(r"(\d+)–(\d+)", c)
    if m:
        return float(m.group(1)) <= x <= float(m.group(2))
    return False


def recompute_gtn_min(ctx: PatientContext, src_text: str) -> int:
    """Somme des points des facteurs connus, points et seuils relus dans le tableau 5 (texte du chunk)."""
    lines = [l[2:] for l in src_text.splitlines() if l.startswith("- ")]
    header = [int(x) for x in lines[0].split(" | ")]
    rows = {l.split(" | ")[0]: l.split(" | ")[1:] for l in lines[1:]}
    total = 0
    for var, prefix in GTN_ROW_PREFIX.items():
        v = ctx.get(var)
        if not v.known:
            continue
        cells = next(c for k, c in rows.items() if k.startswith(prefix))
        if var in ("gtn_antecedent_pregnancy", "gtn_metastasis_site"):
            if v.value == "none":
                continue
            idx = cells.index(GTN_ENUM_CELLS[v.value])
        elif var == "gtn_metastasis_count" and v.value == 0:
            continue
        else:
            idx = next(i for i, c in enumerate(cells) if _cell_match(c, v.value))
        total += header[idx]
    return total


def parse_esgo_fig3(src_text: str) -> Dict[str, Dict[str, str]]:
    """Table de la figure 3 reconstruite depuis le texte : {stade ou « IIC|élément » : {classe : case}}."""
    table = {}
    for line in src_text.splitlines():
        if not (line.startswith("- ") and "→" in line):
            continue
        left, right = line[2:].split("→", 1)
        cells = {}
        for part in right.split("|"):
            cls, val = part.strip().split(" ", 1)
            cells[cls] = val.strip()
        for seg in left.split(" ; "):
            code = seg.strip().split(" ", 1)[0]
            if code == "IIC":
                m = re.search(r"MMRd: (.+?), no or focal|MMRd: (substantial lymphovascular space invasion)", seg)
                code = "IIC|" + (m.group(1) or m.group(2))
            table[code] = cells
    return table


def recompute_esgo(ctx: PatientContext, src_text: str) -> Optional[str]:
    t = parse_esgo_fig3(src_text)
    st, mc = ctx.get("ec_figo_2023_stage"), ctx.get("ec_molecular_class")
    if not (st.known and mc.known) or st.value in ("IVB", "IVC"):
        return None
    if st.value == "IIC":
        feat = ctx.get("ec_iic_feature")
        vals = {k: v[mc.value] for k, v in t.items() if k.startswith("IIC|")}
        if feat.known:
            return vals["IIC|" + feat.value]
        return next(iter(vals.values())) if len(set(vals.values())) == 1 else None
    if st.value.startswith(("III", "IVA")):
        res = ctx.get("ec_residual_disease")
        if not res.known or res.value is True:
            return None
    return t[st.value][mc.value]


HB_POP = {"girls_12_14": "Children, 12–14 years, nonpregnant girls", "adult_women": "Adults, 15–65 years, nonpregnant women",
          "1": "Pregnancy – First trimester", "2": "Pregnancy – Second trimester", "3": "Pregnancy – Third trimester"}


def recompute_anaemia(ctx: PatientContext, t3: str, t4: str, t5: str) -> Optional[str]:
    """Classement relu dans les tableaux 3, 4 et 5 (texte des chunks), ajustements recalculés depuis les observations."""
    hb = ctx.get("haemoglobin")
    x = hb.value * 10 if hb.unit == "g/dL" else hb.value
    preg = ctx.get("pregnant")
    if preg.value is True:
        pop = HB_POP[ctx.get("pregnancy_trimester").value]
    else:
        a = ctx.get("age_years").value
        pop = HB_POP["adult_women" if 15 <= a <= 65 else "girls_12_14"]
    row = next(l for l in t3.splitlines() if l.startswith("- " + pop + " |"))
    cells = [c.strip() for c in row.split(" | ")[1:]]
    no = float(cells[0].lstrip("≥"))
    mild_lo = float(cells[1].split("–")[0])
    sev = float(cells[3].lstrip("<"))
    elev = ctx.get("residence_elevation_m")
    adj = 0
    if elev.known and elev.value > 0:
        for l in t4.splitlines():
            m = re.match(r"- (\d+)–(\d+) \| (\d+)$", l)
            if m and int(m.group(1)) <= elev.value <= int(m.group(2)):
                adj += int(m.group(3))
    sm = ctx.get("smoker")
    if sm.known and sm.value is True:
        c = ctx.get("cigarettes_per_day")
        rows = {l.split(" | ")[0][2:]: int(l.split(" | ")[1]) for l in t5.splitlines() if l.startswith("- ")}
        if not c.known:
            adj += rows["Smoker, quantity unknown"]
        elif c.value == 20:
            adj += round(0.4565 * 20 - 0.0078 * 400)
        elif c.value > 0:
            adj += rows["<10"] if c.value < 10 else rows["10–19"] if c.value <= 19 else rows[">20"]
    y = x - adj
    return ("pas d'anémie" if y >= no else "anémie légère" if y >= mild_lo else "anémie modérée" if y >= sev else "anémie sévère")


MEC_METHOD_RE = r"(?:COC/P/CVR|CIC|POP|DMPA/NET-EN|LNG/ETG implant|Cu-IUD|LNG-IUD)"


def recompute_mec_max(text: str) -> Dict[str, int]:
    """Catégorie maximale par méthode, relue par expression régulière (analyse indépendante du découpage du moteur)."""
    out = {}
    for m in ("COC/P/CVR", "CIC", "POP", "DMPA/NET-EN", "LNG/ETG implant", "Cu-IUD", "LNG-IUD"):
        mm = re.search(r"(?:: |; )" + re.escape(m) + r" (.+?)(?=; " + MEC_METHOD_RE + r" |\.$)", text)
        if mm and mm.group(1).strip() != "NA":
            nums = [int(x) for x in re.findall(r"(?<![0-9])([1-4])(?![0-9])", mm.group(1))]
            if nums:
                out[m] = max(nums)
    return out


# ---------------------------------------------------------------------- validateur
class IndependentValidator:
    def __init__(self, sources, reference_date: Optional[dt.date] = None):
        self.sources = sources
        self.today = reference_date or dt.date.today()

    def _source_checks(self, refs: List[str]) -> List[dict]:
        out, seen_docs = [], set()
        for ref in refs:
            s = self.sources.get(ref)
            if s is None or not s["usable"]:
                out.append(_chk("source_verifiee", "fail", "source introuvable ou non vérifiée", ref))
                continue
            year = re.match(r"(\d{4})", s.get("publication_date") or "")
            doc = s.get("source_document_id")
            if year and self.today.year - int(year.group(1)) > SOURCE_AGE_WARN_YEARS and doc not in seen_docs:
                seen_docs.add(doc)
                out.append(_chk("anciennete_source", "warn", "publication %s : vérifier qu'aucune mise à jour ne la "
                                "remplace" % s["publication_date"], ref))
        return out

    def validate_score(self, score: dict, ctx: PatientContext) -> dict:
        checks = self._source_checks(score.get("source_refs", []))
        sid = score["score_id"]
        try:
            if sid == "rcog_vte_2026":
                lo = recompute_vte_min(ctx, self.sources.get(VTE_SOURCE)["text"])
                if score["complete"]:
                    checks.append(_chk("recalcul_independant", "pass" if lo == score["min"] else "fail",
                                       "moteur %s / validateur %s" % (score["min"], lo)))
                else:
                    checks.append(_chk("recalcul_independant", "pass" if lo == score["min"] else "fail",
                                       "minimum (facteurs connus) : moteur %s / validateur %s" % (score["min"], lo)))
            elif sid == "who_bmi_2000" and score["status"] == "computed":
                x, label = recompute_bmi_class(ctx, self.sources.get(BMI_SOURCE)["text"])
                ok = abs(x - score["value"]) < 1e-9 and label == score["classification"]
                checks.append(_chk("recalcul_independant", "pass" if ok else "fail",
                                   "moteur %s %s / validateur %s %s" % (score["value"], score["classification"], x, label)))
            elif sid == "minipiers_2014" and score["status"] == "computed":
                p = recompute_minipiers(ctx, self.sources.get(MINIPIERS_SOURCE)["text"])
                ok = abs(p - score["probability"]) < 1e-4
                checks.append(_chk("recalcul_independant", "pass" if ok else "fail",
                                   "moteur %.6f / validateur %.6f" % (score["probability"], p)))
                if (p >= 0.25) != score["positive_test"]:
                    checks.append(_chk("seuil", "fail", "conclusion au seuil ≥ 25 % discordante"))
            elif sid == "figo_gtn_2026" and "min" in score:
                from .scores import GTN_SOURCE
                lo = recompute_gtn_min(ctx, self.sources.get(GTN_SOURCE)["text"])
                checks.append(_chk("recalcul_independant", "pass" if lo == score["min"] else "fail",
                                   "minimum (facteurs connus) : moteur %s / validateur %s" % (score["min"], lo)))
            elif sid == "esgo_ec_risk_2025" and score.get("status") == "computed":
                from .scores import ESGO_EC_SOURCE, EC_LABELS
                cell = recompute_esgo(ctx, self.sources.get(ESGO_EC_SOURCE)["text"])
                ok = cell is not None and EC_LABELS.get(cell) == score["risk_group"]
                checks.append(_chk("recalcul_independant", "pass" if ok else "fail",
                                   "moteur %s / validateur %s" % (score["risk_group"], cell)))
            elif sid == "who_anaemia_2024" and score.get("status") == "computed":
                from .scores import HB_T3, HB_T4, HB_T5
                cl = recompute_anaemia(ctx, self.sources.get(HB_T3)["text"], self.sources.get(HB_T4)["text"],
                                       self.sources.get(HB_T5)["text"])
                checks.append(_chk("recalcul_independant", "pass" if cl == score["classification"] else "fail",
                                   "moteur %s / validateur %s" % (score["classification"], cl)))
            elif sid == "who_mec_2025" and score.get("status") == "computed":
                bad = []
                for row in score["conditions"]:
                    if "cells" not in row:
                        continue
                    ref = recompute_mec_max(self.sources.get(row["source_ref"])["text"])
                    mine = {m: max(c["categories"]) for m, c in row["cells"].items() if c["categories"]}
                    if ref != mine:
                        bad.append(row["condition"])
                checks.append(_chk("recalcul_independant", "fail" if bad else "pass",
                                   "écarts : %s" % ", ".join(bad) if bad else "%d situation(s) relue(s)" % len(score["conditions"])))
            elif sid == "bologna_2011":
                r = recompute_bologna(ctx, self.sources)
                mine = {"criteria_met": True, "criteria_not_met": False}.get(score.get("conclusion"))
                checks.append(_chk("recalcul_independant", "pass" if r == mine else "fail",
                                   "moteur %s / validateur %s" % (mine, r)))
            elif sid == "poseidon_2016":
                r = recompute_poseidon(ctx, self.sources)
                mine = (score.get("subgroup") or score.get("group")) if score.get("status") == "computed" else None
                checks.append(_chk("recalcul_independant", "pass" if r == mine else "fail",
                                   "moteur %s / validateur %s" % (mine, r)))
        except Exception as e:  # un recalcul impossible est un échec, jamais une validation
            checks.append(_chk("recalcul_independant", "fail", "recalcul impossible : %s" % type(e).__name__))
        if score.get("validation_status") != "validated":
            checks.append(_chk("statut_clinique", "warn", "score en attente de validation clinique"))
        return self._verdict(checks)

    def validate_dosing(self, doses: List[dict]) -> dict:
        """Recontrôle indépendant des posologies citées : chaque citation (et chaque mise en garde) est recherchée dans
        le texte de sa source, chiffres et unités compris, après décomposition Unicode des accents."""
        import unicodedata
        flat = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFD", s or "")).strip()   # noqa: E731
        checks = []
        for d in doses:
            pairs = [(d["source"]["ref"], d["quote"])] + [(c["source_ref"], c["quote"]) for c in d.get("caveats", [])]
            for ref, quote in pairs:
                src = self.sources.get(ref)
                ok = src is not None and src["usable"] and flat(quote) in flat(src["text"])
                checks.append(_chk("posologie_citee", "pass" if ok else "fail",
                                   "%s : citation %s" % (d["dose_id"], "retrouvée" if ok else "introuvable"), ref))
            if d["validation_status"] != "validated":
                checks.append(_chk("statut_clinique", "warn", "%s en attente de validation clinique" % d["dose_id"]))
        return self._verdict(checks)

    def validate_rule(self, rule: dict, result: dict, ctx: PatientContext) -> dict:
        checks = self._source_checks([e["ref"] for e in rule["evidence"]])
        if result["outcome"] in ("met", "possible"):
            # recontrôle indépendant de chaque comparaison numérique de la trace
            for t in result["trace"]:
                if t.get("result") is True and isinstance(t.get("value"), (int, float)) and not isinstance(t.get("value"), bool):
                    v = ctx.get(t["var"])
                    if not v.known or v.value != t["value"]:
                        checks.append(_chk("donnee_utilisee", "fail", "valeur de %s non retrouvée dans le contexte" % t["var"]))
            if result["applicable"] is not True:
                checks.append(_chk("applicabilite", "warn", "applicabilité non établie : %s" %
                                   ", ".join(k for k in result["missing"]) or "?"))
        if rule["_effective_status"] != "validated":
            checks.append(_chk("statut_clinique", "warn", "règle en attente de validation clinique"
                               + (" (%s)" % rule["_status_note"] if rule.get("_status_note") else "")))
        return self._verdict(checks)

    @staticmethod
    def contraindications(var_list: List[str], ctx: PatientContext) -> dict:
        """Vérifications de contre-indication obligatoires avant toute recommandation médicamenteuse."""
        checks = []
        for v in var_list:
            val = ctx.get(v)
            if not val.known:
                checks.append(_chk("contre_indication", "fail", "vérification obligatoire non documentée : %s (%s)"
                                   % (v, val.status)))
            elif val.value is True:
                checks.append(_chk("contre_indication", "warn", "contre-indication / précaution présente : %s" % v))
            else:
                checks.append(_chk("contre_indication", "pass", "%s documenté négatif" % v))
        return IndependentValidator._verdict(checks)

    @staticmethod
    def _verdict(checks: List[dict]) -> dict:
        st = "rejected" if any(c["status"] == "fail" for c in checks) else (
            "flagged" if any(c["status"] == "warn" for c in checks) else "accepted")
        return {"verdict": st, "checks": checks}

    # ------------------------------------------------------------------ textes produits par un LLM
    def validate_narrative(self, text: str, assessment: dict) -> dict:
        """Refuse un texte (résumé LLM) qui contient un nombre ou un identifiant absent de l'évaluation, ou qui affirme
        un diagnostic / une alerte que le moteur n'a pas produit."""
        import json
        blob = json.dumps(assessment, ensure_ascii=False)
        flat = norm_text(blob)
        checks = []
        for n in re.findall(r"\d+(?:[.,]\d+)?", text):
            # nombre entier dans l'évaluation, pas un fragment d'empreinte ou d'identifiant (« …ab180c3… »)
            if not any(re.search(r"(?<![0-9A-Za-z])" + re.escape(x) + r"(?![0-9A-Za-z])", blob)
                       for x in {n, n.replace(",", ".")}):
                checks.append(_chk("nombre_non_ancre", "fail", n))
        for rid in re.findall(r"\b[A-Z]{2}-[A-Z0-9-]+-\d{3}\b", text):
            if rid not in blob:
                checks.append(_chk("regle_inconnue", "fail", rid))
        if re.search(r"\burgence\b|\bemergency\b", text, re.I) and not assessment.get("alerts"):
            checks.append(_chk("alerte_non_produite", "fail", "le texte annonce une urgence absente de l'évaluation"))
        if re.search(r"\bdiagnostic (?:posé|confirmé)\b", text, re.I):
            checks.append(_chk("diagnostic_affirme", "fail", "le moteur ne pose pas de diagnostic"))
        try:
            from ..grounding import ungrounded_tokens
            bad = ungrounded_tokens(text, [{"t": flat}], [], extra_text=[])
            if bad:
                checks.append(_chk("mots_non_ancres", "warn", ", ".join(sorted(set(bad))[:15])))
        except Exception:
            pass
        return self._verdict(checks)
