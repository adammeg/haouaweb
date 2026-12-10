# -*- coding: utf-8 -*-
"""Module 9 — registre des scores et classifications.

Chaque score est rattaché à un chunk VERIFIED de la base clinique ; ses tables (points, coefficients, classes) sont
contrôlées contre le texte de ce chunk au chargement (`check_against_source`). Un score dont une variable essentielle
manque n'est pas calculé (abstention) ; pour un score additif (RCOG MTEV), le moteur rend un intervalle
[minimum ; maximum] et ne conclut sur un seuil que si l'intervalle entier est du même côté.
"""
import math
from typing import Dict, List, Optional

from .context import NOT_APPLICABLE, RECORDED, PatientContext, Value
from .rules import norm_text

# ---------------------------------------------------------------------- RCOG GTG 37a, annexe I amendée (2026)
VTE_SOURCE = "RCOG-GTG37A-PS-K01"
# (variable, libellé imprimé dans la source, points). Libellés recopiés à l'identique : contrôlés contre le chunk.
VTE_FACTORS = [
    ("vte_previous_non_surgical", "Previous VTE (except a single event related to major surgery)", 4),
    ("vte_previous_major_surgery", "Previous VTE provoked by major surgery", 3),
    ("thrombophilia_high_risk", "Known high-risk thrombophilia", 3),
    ("medical_comorbidity_vte", "Medical comorbidities, e.g. cancer, heart failure; active systemic lupus erythematosus, "
                                "inflammatory polyarthropathy or inflammatory bowel disease; nephrotic syndrome; type 1 diabetes "
                                "mellitus with nephropathy; sickle cell disease; current intravenous drug user", 3),
    ("family_history_vte_first_degree", "Family history of unprovoked or estrogen-related VTE in first-degree relative", 1),
    ("thrombophilia_low_risk", "Known low risk thrombophilia (no VTE)", 1),
    ("@age_gt_35", "Age (> 35 years)", 1),
    ("@bmi_30_39", "BMI 30–39 kg/m2", 1),
    ("@bmi_40_49", "BMI 40–49 kg/m2", 2),
    ("@bmi_ge_50", "BMI ≥ 50 kg/m2", 4),
    ("@parity_ge_3", "Parity ≥ 3", 1),
    ("smoker", "Smoker", 1),
    ("gross_varicose_veins", "Gross varicose veins", 1),
    ("preeclampsia_current", "Pre-eclampsia in current pregnancy", 1),
    ("art_ivf_current", "Assisted reproduction/In vitro fertilisation (antenatal only)", 1),
    ("multiple_pregnancy", "Multiple pregnancy", 1),
    ("cs_in_labour", "Caesarean section in labour", 2),
    ("elective_cs", "Elective caesarean birth", 1),
    ("midcavity_rotational_birth", "Mid-cavity or rotational operative birth", 1),
    ("prolonged_labour_over_24h", "Prolonged labour (> 24 hours)", 1),
    ("pph_over_1l_or_transfusion", "Postpartum haemorrhage (> 1 litre or transfusion)", 1),
    ("preterm_birth_current", "Preterm birth < 37+0 weeks of gestation in current pregnancy", 1),
    ("stillbirth_current", "Stillbirth in current pregnancy", 1),
    ("surgery_in_pregnancy_or_puerperium", "Any surgical procedure in pregnancy or puerperium, except immediate repair of the "
                                           "perineum, e.g. appendicectomy, postpartum sterilisation", 4),
    ("hyperemesis", "Hyperemesis", 3),
    ("ohss", "Ovarian hyperstimulation syndrome", 4),
    ("systemic_infection_iv_or_admission", "Current systemic infection (requiring intravenous antibiotics or admission to hospital)", 4),
    ("immobility_dehydration", "Immobility, dehydration", 4),
]
VTE_THRESHOLDS = {  # recommandation citée -> texte exact (contrôlé contre la source)
    "RCOG-GTG37A-PS-RA1": "If total score ≥ 4 antenatally consider thromboprophylaxis from the first trimester.",
    "RCOG-GTG37A-PS-RA2": "If total score 3 antenatally consider thromboprophylaxis from 28 weeks of gestation.",
    "RCOG-GTG37A-PS-RA3": "If total score ≥ 2 postnatally consider thromboprophylaxis for at least 10 days",
}
# Les bornes d'IMC et d'âge ci-dessous reprennent les libellés de la source (30–39, 40–49, ≥ 50 ; > 35 ans).
# L'IMC est comparé à 2 décimales ; un IMC entre 39 et 40 (ex. 39,5) n'est couvert par aucun libellé : signalé.


VTE_PERSIST_VARS = {"surgery_in_pregnancy_or_puerperium", "ohss", "systemic_infection_iv_or_admission", "immobility_dehydration"}
VTE_FOOTNOTE_PERSIST = "‡ LMWH should be started and continued as long as the risk factor persists and for 7 days thereafter."
VTE_FOOTNOTE_LOWRISK = ("* If the known low-risk thrombophilia is in a woman with a family history of VTE in a first-degree "
                        "relative postpartum thromboprophylaxis should be continued for 6 weeks.")
BMI_GROUP = ("@bmi_30_39", "@bmi_40_49", "@bmi_ge_50")


# Décision du 05/12/2026 (question du relecteur : IMC entre 39 et 40) : les libellés 30–39 / 40–49 / ≥ 50 de l'annexe
# amendée sont lus par leur borne inférieure, [30 ; 40[, [40 ; 50[, ≥ 50, et l'IMC est celui de la déclaration de
# grossesse. Justification, dans la GTG 37a de 2015 que l'annexe amendée remplace (PDF archivé
# data/clinical_kb/sources/_scores_obst_batch/gtg37a.pdf, p. 37, annexe I, note b : « BMI ≥ 30 = 1; BMI ≥ 40 = 2 » ;
# légende de l'algorithme : « BMI based on booking weight ») ; recommandation R024 de 2015 : « class 3 obesity (BMI
# greater than or equal to 40 kg/m2) ». L'amendement 2026 ajoute la classe ≥ 50 sans redéfinir les bornes. Ces deux
# passages de 2015 ne sont pas des chunks de la base (annexe non transcrite) ; décision validée par le relecteur le 05/12/2026.
VTE_BMI_DECISION = ("Bandes d'IMC lues par leur borne inférieure ([30 ; 40[ = 1, [40 ; 50[ = 2, ≥ 50 = 4) sur l'IMC de "
                    "déclaration, d'après la GTG 37a 2015 (annexe I, note b « BMI ≥ 30 = 1; BMI ≥ 40 = 2 », « BMI based "
                    "on booking weight ») : décision validée par le relecteur clinique le 05/12/2026.")


def vte_bmi_band(x: float) -> str:
    if x >= 50:
        return "@bmi_ge_50"
    if x >= 40:
        return "@bmi_40_49"
    if x >= 30:
        return "@bmi_30_39"
    return ""


def _bmi_group(ctx: PatientContext):
    """Groupe IMC (facteurs mutuellement exclusifs) : (clé retenue ou None si inconnue, points maximaux si inconnue)."""
    b = ctx.get("bmi_booking")
    if not b.known:
        return None, 4, "IMC de déclaration (bmi_booking) non documenté : facteur IMC inconnu (au plus 4 points)"
    return vte_bmi_band(b.value), 0, None


def _vte_derived(key: str, ctx: PatientContext):
    if key == "@age_gt_35":
        a = ctx.get("age_years")
        return a.value > 35 if a.known else None
    p = ctx.get("parity")
    return p.value >= 3 if p.known else None


def rcog_vte(ctx: PatientContext) -> dict:
    phase = ctx.phase()
    items, notes = [], []
    lo = hi = 0
    bmi_key, bmi_max, bmi_note = _bmi_group(ctx)
    if bmi_note:
        notes.append(bmi_note)
    notes.append(VTE_BMI_DECISION)
    for var, label, pts in VTE_FACTORS:
        if var in BMI_GROUP:
            if bmi_key is None:   # IMC inconnu ou non classable : un seul maximum pour le groupe
                val, status = None, "unknown"
                if var == BMI_GROUP[-1]:
                    hi += bmi_max
                items.append({"factor": label, "points": pts, "present": None, "status": status, "group": "IMC"})
                continue
            val, status = (var == bmi_key), RECORDED
        elif var.startswith("@"):
            val = _vte_derived(var, ctx)
            status = RECORDED if val is not None else "unknown"
        else:
            v = ctx.get(var)
            spec = ctx.vd[var]
            if spec.get("phase") == "birth" and phase.known and phase.value == "antenatal":
                val, status = None, NOT_APPLICABLE   # événement de l'accouchement : impossible avant la naissance
            elif var == "art_ivf_current" and phase.known and phase.value == "postnatal":
                val, status = None, NOT_APPLICABLE   # « antenatal only » (source)
            elif v.known:
                val, status = bool(v.value), RECORDED
            else:
                val, status = None, v.status
        if status == NOT_APPLICABLE:
            items.append({"factor": label, "points": pts, "status": NOT_APPLICABLE})
            continue
        if val is True:
            lo += pts
            hi += pts
        elif val is None:
            hi += pts
        items.append({"factor": label, "points": pts, "present": val, "status": status})
    unknown = [i["factor"] for i in items if i.get("present") is None and i["status"] != NOT_APPLICABLE]
    conclusions = []
    if not phase.known or phase.value == "none":
        conclusions.append({"status": "abstention", "reason": "phase anténatale / postnatale non établie : seuils non applicables"})
    elif phase.value == "antenatal":
        if lo >= 4:
            conclusions.append({"status": "threshold_met", "recommendation_id": "RCOG-GTG37A-PS-RA1"})
        elif lo == hi == 3:
            conclusions.append({"status": "threshold_met", "recommendation_id": "RCOG-GTG37A-PS-RA2"})
        elif hi < 3:
            conclusions.append({"status": "below_thresholds", "detail": "score maximal possible < 3"})
        else:
            conclusions.append({"status": "indeterminate", "detail": "l'intervalle [%d ; %d] chevauche les seuils 3 et 4" % (lo, hi)})
    else:
        if lo >= 2:
            conclusions.append({"status": "threshold_met", "recommendation_id": "RCOG-GTG37A-PS-RA3"})
        elif hi < 2:
            conclusions.append({"status": "below_thresholds", "detail": "score maximal possible < 2"})
        else:
            conclusions.append({"status": "indeterminate", "detail": "l'intervalle [%d ; %d] chevauche le seuil 2" % (lo, hi)})
    present_vars = {var for (var, _, _), i in zip(VTE_FACTORS, items) if i.get("present") is True}
    footnotes = []
    if present_vars & VTE_PERSIST_VARS:
        footnotes.append(VTE_FOOTNOTE_PERSIST)
    fh = ctx.get("family_history_vte_first_degree")
    lr = ctx.get("thrombophilia_low_risk")
    if lr.known and lr.value is True and fh.known and fh.value is True:
        footnotes.append(VTE_FOOTNOTE_LOWRISK)
    return {"score_id": "rcog_vte_2026", "name": "RCOG GTG 37a — évaluation du risque de MTEV (annexe I amendée, 2026)",
            "phase": phase.value if phase.known else None, "min": lo, "max": hi, "complete": lo == hi,
            "items": items, "unknown_factors": unknown, "conclusions": conclusions, "notes": notes, "footnotes": footnotes,
            "source_refs": [VTE_SOURCE] + [c["recommendation_id"] for c in conclusions if c.get("recommendation_id")],
            "contraindication_checks": ["bleeding_risk_identified"]}


# ---------------------------------------------------------------------- OMS TRS 894, tableau 2.1 (IMC)
BMI_SOURCE = "WHO-TRS894-2000-T2.1"
BMI_CLASSES = [  # (borne inférieure incluse, libellé imprimé) — bornes à 2 décimales comme dans le tableau
    (None, "Underweight"), (18.50, "Normal range"), (25.00, "Preobese"), (30.00, "Obese class I"),
    (35.00, "Obese class II"), (40.00, "Obese class III"),
]


def who_bmi(ctx: PatientContext) -> dict:
    b = ctx.get("bmi")
    base = {"score_id": "who_bmi_2000", "name": "OMS TRS 894 — classification de l'IMC de l'adulte", "source_refs": [BMI_SOURCE]}
    if not b.known:
        return dict(base, status="abstention", reason="IMC non disponible (%s)" % b.status, missing=["weight_kg", "height_cm"])
    a = ctx.get("age_years")
    limits = ["Classification de l'adulte (source) ; pendant la grossesse, le poids varie avec le terme : interpréter avec "
              "l'IMC de début de grossesse."]
    if a.known and a.value < 18:
        return dict(base, status="abstention", reason="patiente de moins de 18 ans : hors population de la classification adulte")
    if not a.known:
        limits.append("Âge non documenté : population adulte non vérifiée.")
    x = round(b.value, 2)
    cls = BMI_CLASSES[0][1]
    for lo, label in BMI_CLASSES[1:]:
        if x >= lo:
            cls = label
    return dict(base, status="computed", value=x, unit="kg/m2", classification=cls, derived_from=b.derived_from,
                limitations=limits)


# ---------------------------------------------------------------------- miniPIERS (Payne 2014)
MINIPIERS_SOURCE = "PAYNE-MINIPIERS-2014-MODEL"
MINIPIERS_COEF = {
    "intercept": -5.77, "multiparity": -0.298, "log_ga": -1.07, "log_sbp": 1.34,
    "dip_2": -0.218, "dip_3": 0.424, "dip_4": 0.512, "bleed_pain": 1.18, "headache_visual": 0.422, "chest_dyspnoea": 0.847,
}
MINIPIERS_THRESHOLD = 0.25
MINIPIERS_VARS = ["hdp_diagnosis", "multiparous", "ga_weeks", "sbp", "urine_dipstick_protein",
                  "vaginal_bleeding_with_abdominal_pain", "headache_or_visual_changes", "chest_pain_or_dyspnoea"]


def minipiers(ctx: PatientContext) -> dict:
    base = {"score_id": "minipiers_2014", "name": "miniPIERS — probabilité prédite d'issue maternelle défavorable (Payne 2014)",
            "source_refs": [MINIPIERS_SOURCE],
            "limitations": ["Modèle de prédiction issu d'une étude de cohorte (pays à ressources limitées), pas une "
                            "recommandation ; population : troubles hypertensifs de la grossesse à l'admission.",
                            "« log » = logarithme népérien (méthodes de l'article : « log-transformed (natural log) ») ; "
                            "âge gestationnel en semaines (tableau 3) ; seuil ≥ 25 % : validés par le relecteur clinique le 05/12/2026."]}
    hdp = ctx.get("hdp_diagnosis")
    if hdp.known and hdp.value is False:
        return dict(base, status="not_applicable", reason="pas de trouble hypertensif de la grossesse : hors population du modèle")
    missing = [v for v in MINIPIERS_VARS if not ctx.get(v).known]
    if missing:
        return dict(base, status="abstention", reason="variables essentielles manquantes : aucun calcul", missing=missing)
    g = {v: ctx.get(v).value for v in MINIPIERS_VARS}
    c = MINIPIERS_COEF
    dip = g["urine_dipstick_protein"]
    logit = (c["intercept"] + c["multiparity"] * g["multiparous"] + c["log_ga"] * math.log(g["ga_weeks"])
             + c["log_sbp"] * math.log(g["sbp"]) + c["dip_2"] * (dip == "2+") + c["dip_3"] * (dip == "3+")
             + c["dip_4"] * (dip == "4+") + c["bleed_pain"] * g["vaginal_bleeding_with_abdominal_pain"]
             + c["headache_visual"] * g["headache_or_visual_changes"] + c["chest_dyspnoea"] * g["chest_pain_or_dyspnoea"])
    p = 1.0 / (1.0 + math.exp(-logit))
    return dict(base, status="computed", logit=round(logit, 6), probability=round(p, 6),
                positive_test=p >= MINIPIERS_THRESHOLD, threshold=MINIPIERS_THRESHOLD, inputs=g)


# ---------------------------------------------------------------------- O-RADS US (catégorie -> libellé de la source)
ORADS_SOURCE = "ACR-ORADS-US-2020-T-CAT"


def orads(ctx: PatientContext, sources) -> dict:
    base = {"score_id": "orads_us_2020", "name": "O-RADS US — catégorie de risque (libellé de la source)",
            "source_refs": [ORADS_SOURCE],
            "limitations": ["Le moteur n'attribue pas la catégorie : il restitue le libellé de la catégorie saisie par "
                            "l'échographiste. La conduite (figure 2 de la source) n'est pas transcrite."]}
    v = ctx.get("orads_category")
    if not v.known:
        return dict(base, status="abstention", reason="catégorie O-RADS non saisie (%s)" % v.status)
    text = sources.get(ORADS_SOURCE)["text"]
    line = next((l.strip("- ").strip() for l in text.splitlines() if l.strip().startswith("- O-RADS %s :" % v.value)), None)
    if line is None:
        return dict(base, status="abstention", reason="catégorie absente du tableau de la source")
    return dict(base, status="computed", category=v.value, source_label=line)


# ---------------------------------------------------------------------- PMA : Bologne (ESHRE 2011, via Younis 2015)
BOLOGNA_REFS = ["BOLOGNA-YOUNIS-2015-CRITERES", "BOLOGNA-YOUNIS-2015-AGE", "BOLOGNA-YOUNIS-2015-SEUILS",
                "BOLOGNA-YOUNIS-2015-FACTEURS"]
# Seuils retenus par le relecteur le 30/11/2026 (clinical_review.json) : âge ≥ 40 ; ≤ 3 ovocytes ; bornes hautes des
# fourchettes (CFA < 7, AMH < 1,1 ng/mL) ; « autre facteur de risque » coché par le médecin, jamais déduit.
BOLOGNA = {"age": 40, "oocytes": 3, "afc": 7, "amh": 1.1}
BOLOGNA_ANCHORS = {  # (recommandation, texte) contrôlés contre la source
    "age": ("BOLOGNA-YOUNIS-2015-AGE", "maternal age (≥40 years)"),
    "oocytes": ("BOLOGNA-YOUNIS-2015-CRITERES", "(≤3 oocytes with a conventional stimulation protocol)"),
    "afc": ("BOLOGNA-YOUNIS-2015-SEUILS", "ranged from less than 5 to less than 7"),
    "amh": ("BOLOGNA-YOUNIS-2015-SEUILS", "range from less than 0.5 to less than 1.1 ng/mL"),
    "rule": ("BOLOGNA-YOUNIS-2015-CRITERES", "At least two of the following three criteria had to be present"),
}


def _or3(vals):
    return True if any(v is True for v in vals) else (None if any(v is None for v in vals) else False)


def _known(ctx, var):
    v = ctx.get(var)
    return v.value if v.known else None


def bologna(ctx: PatientContext) -> dict:
    base = {"score_id": "bologna_2011", "name": "Critères de Bologne (ESHRE 2011) — mauvaise réponse ovarienne",
            "source_refs": BOLOGNA_REFS,
            "limitations": ["Source secondaire (revue de Younis et al. 2015) acceptée par le relecteur, le consensus "
                            "original n'étant pas disponible.",
                            "Décisions du relecteur (30/11/2026) : âge ≥ 40 ans ; CFA < 7 ; AMH < 1,1 ng/mL ; « autre facteur "
                            "de risque » saisi par le médecin (liste de la revue : rappel seulement). Stimulation "
                            "« conventionnelle » saisie avec la même variable que la stimulation « standard » de POSEIDON "
                            "(décision du 05/12/2026)."]}
    age, other = _known(ctx, "age_years"), _known(ctx, "other_por_risk_factor")
    c1 = _or3([None if age is None else age >= BOLOGNA["age"], other])
    prev = _known(ctx, "previous_conventional_stimulation")
    n = _known(ctx, "previous_stimulation_oocytes")
    c2 = False if prev is False else (None if prev is None or n is None else n <= BOLOGNA["oocytes"])
    afc, amh = _known(ctx, "afc"), _known(ctx, "amh")
    c3 = _or3([None if afc is None else afc < BOLOGNA["afc"], None if amh is None else amh < BOLOGNA["amh"]])
    crit = {"1_age_ou_facteur_de_risque": c1, "2_mauvaise_reponse_anterieure": c2, "3_test_de_reserve_anormal": c3}
    true_n = sum(v is True for v in crit.values())
    unk_n = sum(v is None for v in crit.values())
    missing = [v for v, x in (("age_years", age), ("other_por_risk_factor", other), ("previous_conventional_stimulation", prev),
                              ("afc", afc), ("amh", amh)) if x is None]
    if prev is True and n is None:
        missing.append("previous_stimulation_oocytes")
    if true_n >= 2:
        status, conclusion = "computed", "criteria_met"
    elif true_n + unk_n < 2:
        status, conclusion = "computed", "criteria_not_met"
    else:
        status, conclusion = "indeterminate", None
    return dict(base, status=status, conclusion=conclusion, criteria=crit, criteria_met_count=true_n,
                criteria_unknown_count=unk_n, missing=sorted(set(missing)) if status == "indeterminate" else [],
                missing_recommended=sorted(set(missing)))


# ---------------------------------------------------------------------- PMA : POSEIDON 2016
POSEIDON_REFS = ["POSEIDON-2016-STRAT", "POSEIDON-2016-G1", "POSEIDON-2016-G2", "POSEIDON-2016-G3", "POSEIDON-2016-G4"]
POSEIDON = {"age": 35, "afc": 5, "amh": 1.2, "sub_a_below": 4, "sub_b_max": 9}
POSEIDON_ANCHORS = {
    "adequate": ("POSEIDON-2016-G1", "(AFC≥5; AMH≥1.2 ng/ml)"),
    "poor": ("POSEIDON-2016-G3", "(AFC<5; AMH<1.2 ng/ml)"),
    "young": ("POSEIDON-2016-G1", "young patients <35 years"),
    "older": ("POSEIDON-2016-G2", "older patients ≥35 years"),
    "sub": ("POSEIDON-2016-G1", "Subgroup 1a: <4 oocytes; subgroup 1b: 4-9 oocytes retrieved, after standard ovarian stimulation"),
    "prev": ("POSEIDON-2016-STRAT", "provided a previous stimulation cycle was performed"),
}


def poseidon(ctx: PatientContext, sources=None) -> dict:
    base = {"score_id": "poseidon_2016", "name": "POSEIDON 2016 — groupes de patientes à faible pronostic",
            "source_refs": POSEIDON_REFS,
            "limitations": ["Classification exacte de la figure 1 (POSEIDON 2016), décision du relecteur du 05/12/2026 : "
                            "réserve adéquate « (AFC≥5; AMH≥1.2 ng/ml) », réserve basse « (AFC<5; AMH<1.2 ng/ml) » ; "
                            "une patiente qui ne remplit aucun des quatre cadres n'est rattachée à aucun groupe.",
                            "Âge actuel utilisé, et une même variable pour la stimulation « standard » (POSEIDON) et "
                            "« conventionnelle » (Bologne) : décisions du relecteur du 05/12/2026. AMH en ng/mL seulement "
                            "(pas de conversion)."]}
    age, afc, amh = _known(ctx, "age_years"), _known(ctx, "afc"), _known(ctx, "amh")
    missing = [v for v, x in (("age_years", age), ("afc", afc), ("amh", amh)) if x is None]
    if missing:
        return dict(base, status="abstention", reason="variables essentielles manquantes", missing=missing)
    P = POSEIDON
    young = age < P["age"]
    adequate, poor = afc >= P["afc"] and amh >= P["amh"], afc < P["afc"] and amh < P["amh"]
    def label(g):
        src = sources.get("POSEIDON-2016-G%s" % g) if sources is not None else None
        return src["text"] if src else None

    if poor:
        g = "3" if young else "4"
        return dict(base, status="computed", group=g, subgroup=None, reserve="basse",
                    recommendation_id="POSEIDON-2016-G%s" % g, source_label=label(g))
    if not adequate:
        return dict(base, status="not_applicable", reserve="discordante",
                    reason="CFA et AMH discordants : hors des quatre groupes de la classification POSEIDON (figure 1 : "
                           "« AFC≥5; AMH≥1.2 ng/ml » ou « AFC<5; AMH<1.2 ng/ml »)")
    g = "1" if young else "2"
    prev = _known(ctx, "previous_conventional_stimulation")
    n = _known(ctx, "previous_stimulation_oocytes")
    if prev is False:
        return dict(base, status="not_applicable", reserve="adéquate",
                    reason="réserve adéquate sans stimulation standard antérieure : groupes 1 et 2 non applicables")
    if prev is None or n is None:
        return dict(base, status="abstention", reserve="adéquate", reason="réponse à une stimulation standard antérieure "
                    "non documentée", missing=[v for v, x in (("previous_conventional_stimulation", prev),
                                                              ("previous_stimulation_oocytes", n)) if x is None])
    if n < P["sub_a_below"]:
        sub = g + "a"
    elif n <= P["sub_b_max"]:
        sub = g + "b"
    else:
        return dict(base, status="not_applicable", reserve="adéquate",
                    reason="%d ovocytes : réponse non faible ni sous-optimale au sens des sous-groupes (< 4 ; 4 à 9)" % n)
    return dict(base, status="computed", group=g, subgroup=sub, reserve="adéquate", recommendation_id="POSEIDON-2016-G%s" % g,
                source_label=label(g))


# ---------------------------------------------------------------------- Oncologie : score de risque FIGO 2026 (GTN)
GTN_SOURCE, GTN_CLASS_SOURCE = "FIGO-GTN-STAGING-2026-T5", "FIGO-GTN-STAGING-2026-T6"
# Lignes du tableau 5 telles qu'imprimées (contrôlées contre le chunk) ; points des colonnes : 0, 1, 2, 4.
GTN_ROWS = {
    "age": "Age ^a (years) | < 40 | ≥ 40 | - | -",
    "antecedent": "Antecedent pregnancy ^b | Hydatidiform mole | Abortion/miscarriage/ectopic | Term pregnancy | -",
    "interval": "Interval months from index pregnancy ^b | < 4 | 4–6 | 7–12 | > 12",
    "hcg": "Pretreatment hCG ^c (mIU/mL) | < 1000 | 1000 to < 10 000 | 10 000 to < 100 000 | ≥ 100 000",
    "size": "Largest size of tumor ^d (in uterus/metastatic site) (cm) | < 3 | 3–5 | > 5 | -",
    "site": "Site of metastases ^e | Lung, vagina | Spleen, kidney | Gastrointestinal tract | Brain, liver",
    "count": "Number of metastases identified ^f | – | 1–4 | 5–8 | > 8",
}
GTN_CLASSES = [(0, 6, "0–6: Low risk", "faible"), (7, 12, "7–12: High risk", "élevé"), (13, None, "≥ 13: Ultra‐high risk", "ultra-élevé")]


def _gtn_points(factor: str, v):
    """Points d'un facteur connu, selon le tableau 5. Absence de métastase : 0 (déduction logique, la ligne ne cote
    que des métastases présentes)."""
    if factor == "age":
        return 0 if v < 40 else 1
    if factor == "antecedent":
        return {"hydatidiform_mole": 0, "abortion_miscarriage_ectopic": 1, "term_pregnancy": 2}[v]
    if factor == "interval":
        return 0 if v < 4 else 1 if v <= 6 else 2 if v <= 12 else 4
    if factor == "hcg":
        return 0 if v < 1000 else 1 if v < 10000 else 2 if v < 100000 else 4
    if factor == "size":
        return 0 if v < 3 else 1 if v <= 5 else 2
    if factor == "site":
        return {"none": 0, "lung_vagina": 0, "spleen_kidney": 1, "gastrointestinal": 2, "brain_liver": 4}[v]
    if factor == "count":
        return 0 if v == 0 else 1 if v <= 4 else 2 if v <= 8 else 4


GTN_VARS = {"age": "gtn_age_years", "antecedent": "gtn_antecedent_pregnancy", "interval": "gtn_interval_months",
            "hcg": "gtn_pretreatment_hcg", "size": "gtn_largest_tumor_cm", "site": "gtn_metastasis_site",
            "count": "gtn_metastasis_count"}
GTN_MAX = {"age": 1, "antecedent": 2, "interval": 4, "hcg": 4, "size": 2, "site": 4, "count": 4}


def gtn_class(total: int):
    for lo, hi, label, fr in GTN_CLASSES:
        if total >= lo and (hi is None or total <= hi):
            return label, fr


def figo_gtn(ctx: PatientContext) -> dict:
    base = {"score_id": "figo_gtn_2026", "name": "Score de risque FIGO 2026 (OMS modifié) — néoplasie trophoblastique gestationnelle",
            "source_refs": [GTN_SOURCE, GTN_CLASS_SOURCE],
            "limitations": ["Valeurs au diagnostic de GTN et avant traitement (hCG, taille tumorale), selon les notes du tableau 5.",
                            "Plusieurs sites métastatiques : le site saisi est celui retenu par le médecin (la source ne décrit "
                            "pas le calcul) ; absence de métastase cotée 0.",
                            "hCG en mIU/mL seulement (pas de conversion)."]}
    d = ctx.get("gtn_diagnosed")
    if d.known and d.value is False:
        return dict(base, status="not_applicable", reason="GTN non diagnostiquée")
    items, lo, hi = [], 0, 0
    for f, var in GTN_VARS.items():
        v = ctx.get(var)
        if v.known:
            pts = _gtn_points(f, v.value)
            lo += pts
            hi += pts
            items.append({"factor": GTN_ROWS[f].split(" | ")[0], "value": v.value, "points": pts})
        else:
            hi += GTN_MAX[f]
            items.append({"factor": GTN_ROWS[f].split(" | ")[0], "value": None, "points": None, "status": v.status})
    c_lo, c_hi = gtn_class(lo), gtn_class(hi)
    unknown = [i["factor"] for i in items if i["points"] is None]
    if c_lo == c_hi:
        concl = {"status": "classified", "risk_group": c_lo[1], "source_label": c_lo[0]}
    else:
        concl = {"status": "indeterminate", "detail": "intervalle [%d ; %d] à cheval sur deux groupes de risque" % (lo, hi)}
    return dict(base, status="computed" if lo == hi else "partial", min=lo, max=hi, items=items, unknown_factors=unknown,
                risk_group=concl, missing=[GTN_VARS[f] for f in GTN_VARS if not ctx.get(GTN_VARS[f]).known] if c_lo != c_hi else [])


# ---------------------------------------------------------------------- Oncologie : groupes de risque ESGO 2025 (endomètre)
ESGO_EC_SOURCE = "ESGO-ESTRO-ESP-EC-2025-RG-FIG3"
EC_CLASSES = ["POLEmut", "MMRd", "NSMP-BG/RE+", "NSMP-HG/RE-", "p53abn"]
# Figure 3 : cases par stade (lignes) et classe moléculaire (colonnes), libellés imprimés dans le chunk (contrôlés au
# démarrage). Les lignes IIC ne diffèrent que pour MMRd selon l'élément qui définit le stade.
EC_ROWS = {
    "IA1": ("faible", "faible", "faible", "incertain", "incertain"),
    "IA2": ("faible", "faible", "faible", "élevé", "élevé"),
    "IA3": ("faible", "faible", "faible", "élevé", "élevé"),
    "IB": ("faible", "interm.", "interm.", "élevé", "élevé"),
    "IC": ("faible", "faible", "NA", "incertain", "incertain"),
    "IIA": ("faible", "interm.-élevé", "interm.", "élevé", "élevé"),
    "IIB": ("faible", "interm.-élevé", "interm.-élevé", "élevé", "élevé"),
    "IIC|myoinvasion <50%": ("faible", "interm.", "NA", "élevé", "élevé"),
    "IIC|myoinvasion ≥50%": ("faible", "interm.", "NA", "élevé", "élevé"),
    "IIC|cervical stromal invasion": ("faible", "interm.-élevé", "NA", "élevé", "élevé"),
    "IIC|substantial lymphovascular space invasion": ("faible", "interm.-élevé", "NA", "élevé", "élevé"),
}
EC_STAGE_III_IVA = ("IIIA1", "IIIA2", "IIIB1", "IIIB2", "IIIC1i", "IIIC1ii", "IIIC2i", "IIIC2ii", "IVA")
EC_ROW_III_IVA = ("incertain", "élevé", "élevé", "élevé", "élevé")
EC_LABELS = {"faible": "faible", "interm.": "intermédiaire", "interm.-élevé": "intermédiaire-élevé", "élevé": "élevé",
             "incertain": "incertain (données insuffisantes selon la source)", "NA": None}


def esgo_ec(ctx: PatientContext) -> dict:
    base = {"score_id": "esgo_ec_risk_2025", "name": "ESGO-ESTRO-ESP 2025 — groupe de risque pronostique du cancer de l'endomètre (figure 3)",
            "source_refs": [ESGO_EC_SOURCE],
            "limitations": ["Classification de la figure 3 (stade FIGO 2023 × classe moléculaire) ; stade et classe saisis par le "
                            "médecin, jamais déduits.",
                            "Stades III ou IVA avec maladie résiduelle, IVB et IVC : non classés par la figure.",
                            "Stades moléculaires FIGO : IAm POLEmut (stades I-II avec mutation POLE), IICm p53abn (stades I-II p53abn "
                            "avec invasion myométriale) — note de la figure."]}
    conf = ctx.get("ec_histologically_confirmed")
    if conf.known and conf.value is False:
        return dict(base, status="not_applicable", reason="cancer non confirmé histologiquement : aucune classification sur une suspicion")
    st, mc = ctx.get("ec_figo_2023_stage"), ctx.get("ec_molecular_class")
    missing = [v for v, x in (("ec_histologically_confirmed", conf), ("ec_figo_2023_stage", st), ("ec_molecular_class", mc))
               if not x.known]
    if missing:
        return dict(base, status="abstention", reason="données de classification manquantes : aucun groupe déduit", missing=missing)
    stage, cls = st.value, mc.value
    col = EC_CLASSES.index(cls)
    if stage in ("IVB", "IVC"):
        return dict(base, status="not_classified", reason="stade %s non classé par la figure 3" % stage)
    if stage in EC_STAGE_III_IVA:
        res = ctx.get("ec_residual_disease")
        if not res.known:
            return dict(base, status="abstention", reason="maladie résiduelle non documentée (stades III-IVA)",
                        missing=["ec_residual_disease"])
        if res.value is True:
            return dict(base, status="not_classified", reason="stade III ou IVA avec maladie résiduelle : non classé par la figure 3")
        cell = EC_ROW_III_IVA[col]
    elif stage == "IIC":
        cells = {k: v[col] for k, v in EC_ROWS.items() if k.startswith("IIC|")}
        feat = ctx.get("ec_iic_feature")
        if feat.known:
            cell = cells["IIC|" + feat.value]
        elif len(set(cells.values())) == 1:
            cell = next(iter(cells.values()))
        else:
            return dict(base, status="abstention", reason="stade IIC, classe %s : le groupe dépend de l'élément qui définit le "
                        "stade (%s)" % (cls, " / ".join(sorted(set(cells.values())))), missing=["ec_iic_feature"])
    else:
        cell = EC_ROWS[stage][col]
    if cell == "NA":
        return dict(base, status="not_applicable", stage=stage, molecular_class=cls,
                    reason="combinaison stade × classe sans objet dans la figure 3 (NA) : vérifier stade, histologie et classe")
    return dict(base, status="computed", stage=stage, molecular_class=cls, risk_group=EC_LABELS[cell],
                source_label="%s × %s → %s" % (stage, cls, cell))


# ---------------------------------------------------------------------- Transversal : anémie (OMS 2024)
HB_T2, HB_T3, HB_T4, HB_T5 = ("WHO-HB-CUTOFFS-2024-T2", "WHO-HB-CUTOFFS-2024-T3", "WHO-HB-CUTOFFS-2024-T4",
                              "WHO-HB-CUTOFFS-2024-T5")
# Tableau 3 (femmes) : libellé de ligne imprimé, seuil « pas d'anémie » (≥), borne basse « légère », seuil « sévère » (<)
HB_ROWS = {
    "girls_12_14": ("Children, 12–14 years, nonpregnant girls | ≥120 | 110–119 | 80–109 | <80", 120, 110, 80),
    "adult_women": ("Adults, 15–65 years, nonpregnant women | ≥120 | 110–119 | 80–109 | <80", 120, 110, 80),
    "trimester_1": ("Pregnancy – First trimester | ≥110 | 100–109 | 70–99 | <70", 110, 100, 70),
    "trimester_2": ("Pregnancy – Second trimester | ≥105 | 95–104 | 70–94 | <70", 105, 95, 70),
    "trimester_3": ("Pregnancy – Third trimester | ≥110 | 100–109 | 70–99 | <70", 110, 100, 70),
}
HB_ELEVATION = [(1, 499, 0), (500, 999, 4), (1000, 1499, 8), (1500, 1999, 11), (2000, 2499, 14), (2500, 2999, 18),
                (3000, 3499, 21), (3500, 3999, 25), (4000, 4499, 29), (4500, 4999, 33)]
HB_SMOKING = {"unknown_quantity": 3, "lt10": 3, "10_19": 5, "gt20": 6}
HB_SMOKING_ROWS = ["- Smoker, quantity unknown | 3", "- <10 | 3", "- 10–19 | 5", "- >20 | 6"]


def _hb_elevation_adj(m: int):
    """Tableau 4 ; 0 m ou moins : formule de la note b du tableau (0 au niveau de la mer) ; ≥ 5000 m : hors tableau."""
    if m <= 0:
        return 0, "altitude ≤ 0 m : ajustement nul (formule de la note b du tableau 4)"
    for lo, hi, adj in HB_ELEVATION:
        if lo <= m <= hi:
            return adj, None
    return None, "altitude ≥ 5000 m : hors du tableau 4"


def _hb_smoking_adj(n):
    """Tableau 5 ; 20 cigarettes/j (ni « 10–19 » ni « >20 ») : formule de la note b, autorisée « in place of the categorical
    adjustments »."""
    if n is None:
        return HB_SMOKING["unknown_quantity"], None
    if n == 0:
        return 0, None
    if n < 10:
        return HB_SMOKING["lt10"], None
    if n <= 19:
        return HB_SMOKING["10_19"], None
    if n > 20:
        return HB_SMOKING["gt20"], None
    return round(0.4565 * n - 0.0078 * n * n), "20 cigarettes/j : formule de la note b du tableau 5"


def _hb_class(x, row):
    _, no, mild_lo, sev_lt = row
    if x >= no:
        return "pas d'anémie"
    if x >= mild_lo:
        return "anémie légère"
    if x >= sev_lt:
        return "anémie modérée"
    return "anémie sévère"


def who_anaemia(ctx: PatientContext) -> dict:
    base = {"score_id": "who_anaemia_2024", "name": "OMS 2024 — anémie : seuil d'hémoglobine et sévérité (femmes et grossesse)",
            "source_refs": [HB_T2, HB_T3, HB_T4, HB_T5],
            "limitations": ["Seuils fondés sur le 5e percentile (tableau 2) ; sévérité selon le tableau 3, classée par bornes inférieures "
                            "(sévère < seuil imprimé ; légère à partir de la borne basse imprimée).",
                            "Trimestre saisi par le médecin (la base ne définit pas les trimestres en semaines).",
                            "Pas d'ajustement pour l'inflammation ni pour l'origine (OMS 2024, NS2.b et NS2.c)."]}
    hb = ctx.get("haemoglobin")
    if not hb.known:
        return dict(base, status="abstention", reason="hémoglobine non documentée (%s)" % hb.status, missing=["haemoglobin"])
    x = hb.value * 10 if hb.unit == "g/dL" else hb.value
    preg = ctx.get("pregnant")
    notes = []
    if hb.unit == "g/dL":
        notes.append("hémoglobine convertie de g/dL en g/L (× 10, conversion exacte)")
    if preg.known and preg.value is True:
        tri = ctx.get("pregnancy_trimester")
        if not tri.known:
            return dict(base, status="abstention", reason="trimestre non saisi", missing=["pregnancy_trimester"])
        key = "trimester_" + tri.value
    elif preg.known and preg.value is False:
        age = ctx.get("age_years")
        if not age.known:
            return dict(base, status="abstention", reason="âge non documenté", missing=["age_years"])
        if 15 <= age.value <= 65:
            key = "adult_women"
        elif 12 <= age.value <= 14:
            key = "girls_12_14"
        else:
            return dict(base, status="not_applicable", reason="âge hors des populations féminines du tableau (12-14 et 15-65 ans)")
    else:
        return dict(base, status="abstention", reason="statut de grossesse non documenté", missing=["pregnant"])
    row = HB_ROWS[key]
    missing_rec = []
    elev = ctx.get("residence_elevation_m")
    adj_e = 0
    if elev.known:
        adj_e, n = _hb_elevation_adj(elev.value)
        if n:
            notes.append(n)
        if adj_e is None:
            return dict(base, status="abstention", reason=n)
    else:
        notes.append("altitude de résidence non documentée : aucun ajustement d'altitude appliqué")
        missing_rec.append("residence_elevation_m")
    sm = ctx.get("smoker")
    if sm.known and sm.value is False:
        adj_s = (0, 0)
    elif sm.known:
        c = ctx.get("cigarettes_per_day")
        a, n = _hb_smoking_adj(c.value if c.known else None)
        if n:
            notes.append(n)
        adj_s = (a, a)
    else:
        adj_s = (0, HB_SMOKING["gt20"])
        missing_rec.append("smoker")
    lo_val, hi_val = x - adj_e - adj_s[1], x - adj_e - adj_s[0]
    c_lo, c_hi = _hb_class(lo_val, row), _hb_class(hi_val, row)
    res = dict(base, population=row[0].split(" | ")[0], cutoff_g_l=row[1], haemoglobin_g_l=x,
               adjustments={"altitude": adj_e, "tabac": list(adj_s)}, adjusted_range=[lo_val, hi_val], notes=notes,
               missing_recommended=missing_rec)
    if c_lo == c_hi:
        return dict(res, status="computed", classification=c_lo)
    return dict(res, status="indeterminate", classification=None,
                reason="tabagisme non documenté : classement entre « %s » et « %s »" % (c_lo, c_hi), missing=["smoker"])


# ---------------------------------------------------------------------- Contraception : OMS MEC 2025 (tableau de synthèse)
MEC_PREFIX = "WHO-MEC-2025-SUMM-"
MEC_METHODS = ["COC/P/CVR", "CIC", "POP", "DMPA/NET-EN", "LNG/ETG implant", "Cu-IUD", "LNG-IUD"]
MEC_CATEGORY_REFS = ["WHO-MEC-2025-CAT1", "WHO-MEC-2025-CAT2", "WHO-MEC-2025-CAT3", "WHO-MEC-2025-CAT4"]
MEC_NOTE_REFS = ["WHO-MEC-2025-PRATIQUE", "WHO-MEC-2025-NOTE-IC", "WHO-MEC-2025-NOTE-A"]
MEC_NO_PARSE = {"age"}   # cellules de la ligne « Age » collées par l'extraction : libellé affiché, aucune catégorie calculée
# Situations déduites des données (libellés de la source contrôlés au démarrage)
MEC_DERIVED_LABELS = {
    "grossesse": "Pregnancy:",
    "tabac_35": "Smoking – Age < 35 years:",
    "tabac_35p_15": "Smoking – Age ≥ 35 years, < 15 cigarettes/day:",
    "tabac_35p_15p": "Smoking – Age ≥ 35 years, ≥ 15 cigarettes/day:",
    "obesite": "Obesity – ≥ 30 kg/m2 BMI:",
    "obesite_ado": "Obesity – Menarche to < 18 years and ≥ 30 kg/m2 BMI:",
    "hta_140": "Hypertension – Elevated blood pressure levels: systolic 140–159 or diastolic 90–99 mm Hg:",
    "hta_160": "Hypertension – Elevated blood pressure levels: systolic ≥ 160 or diastolic ≥ 100 mm Hg:",
}


def mec_cells_start(text: str) -> int:
    """Début des cellules : premier « : » suivi d'un nom de méthode (un libellé peut lui-même contenir « : »)."""
    idx = [text.find(": " + m + " ") for m in MEC_METHODS]
    idx = [i for i in idx if i >= 0]
    return (min(idx) + 2) if idx else len(text)


def mec_cells(text: str) -> dict:
    """Cellules d'une ligne du tableau de synthèse : {méthode : texte de la cellule}."""
    body = text[mec_cells_start(text):].rstrip(".")
    cells = {}
    for part in body.split("; "):
        for m in sorted(MEC_METHODS, key=len, reverse=True):
            if part.startswith(m + " "):
                cells[m] = part[len(m) + 1:]
                break
    return cells


def mec_categories(cell: str):
    """Catégories citées dans une cellule (1 à 4) ; « NA » -> aucune."""
    if cell.strip() == "NA":
        return []
    import re as _re
    return sorted({int(x) for x in _re.findall(r"(?<![0-9])([1-4])(?![0-9])", cell)})


def _mec_derived(ctx: PatientContext):
    """Situations déduites des données saisies, avec leur origine ; et données manquantes pour trancher."""
    out, missing = {}, []
    g = ctx.get
    if g("pregnant").known and g("pregnant").value is True:
        out["grossesse"] = "grossesse en cours"
    sm, age = g("smoker"), g("age_years")
    if sm.known and sm.value is True:
        if not age.known:
            missing.append("age_years")
        elif age.value < 35:
            out["tabac_35"] = "tabagisme, âge < 35 ans"
        else:
            c = g("cigarettes_per_day")
            if not c.known:
                missing.append("cigarettes_per_day")
            else:
                out["tabac_35p_15p" if c.value >= 15 else "tabac_35p_15"] = "tabagisme, âge ≥ 35 ans, %d cigarettes/j" % c.value
    bmi = g("bmi")
    if bmi.known and bmi.value >= 30:
        if age.known and age.value < 18:
            out["obesite_ado"] = "IMC %.1f, âge < 18 ans" % bmi.value
        else:
            out["obesite"] = "IMC %.1f" % bmi.value
    sbp, dbp = g("sbp"), g("dbp")
    if sbp.known or dbp.known:
        hi = (sbp.known and sbp.value >= 160) or (dbp.known and dbp.value >= 100)
        mid = (sbp.known and 140 <= sbp.value <= 159) or (dbp.known and 90 <= dbp.value <= 99)
        if hi:
            out["hta_160"] = "PA mesurée (mesure unique)"
        elif mid:
            out["hta_140"] = "PA mesurée (mesure unique)"
    return out, missing


def who_mec(ctx: PatientContext, sources) -> dict:
    base = {"score_id": "who_mec_2025", "name": "OMS MEC 2025 — catégories de recevabilité des méthodes contraceptives",
            "source_refs": MEC_CATEGORY_REFS + MEC_NOTE_REFS,
            "limitations": ["Tableau de synthèse : les renvois « a » et « † » imposent la lecture de la section 5 de la source.",
                            "Plusieurs situations : chaque catégorie est affichée avec sa situation ; la « plus restrictive » est un "
                            "repère d'affichage, la source ne décrivant pas d'agrégation.",
                            "Situations déduites des données : grossesse, tabac (âge, cigarettes/j), IMC ≥ 30, niveau tensionnel "
                            "(mesure unique) ; les autres situations sont cochées par le médecin."]}
    chosen = ctx.get("mec_conditions")
    selected = {c: "cochée par le médecin" for c in (chosen.value if chosen.known else [])}
    derived, missing = _mec_derived(ctx)
    for c, why in derived.items():
        selected.setdefault(c, "déduite : " + why)
    if not selected:
        return dict(base, status="abstention", reason="aucune situation MEC saisie ni déduite", missing=["mec_conditions"] + missing)
    rows, summary = [], {m: {"max": None, "from": []} for m in MEC_METHODS}
    for code in sorted(selected):
        src = sources.get(MEC_PREFIX + code)
        text = src["text"]
        row = {"condition": code, "origin": selected[code], "label": text.split(" – ", 1)[1][:mec_cells_start(text.split(" – ", 1)[1]) - 2],
               "source_ref": MEC_PREFIX + code, "source_text": text}
        if code in MEC_NO_PARSE:
            row["note"] = "ligne « Age » : libellé de la source à lire (cellules non analysées)"
            rows.append(row)
            continue
        cells = mec_cells(text)
        row["cells"] = {m: {"text": c, "categories": mec_categories(c), "see_section_5": ("a" in c or "†" in c)}
                        for m, c in cells.items()}
        for m, c in row["cells"].items():
            if c["categories"]:
                top = max(c["categories"])
                cur = summary[m]["max"]
                if cur is None or top > cur:
                    summary[m] = {"max": top, "from": [code]}
                elif top == cur:
                    summary[m]["from"].append(code)
        rows.append(row)
    for m in MEC_METHODS:
        if summary[m]["max"] is None:
            summary[m] = {"max": None, "from": [], "note": "aucune catégorie chiffrée pour cette méthode dans les situations retenues"}
    return dict(base, status="computed", conditions=rows, most_restrictive=summary, missing_recommended=missing)


# ---------------------------------------------------------------------- registre et contrôle contre les sources
REGISTRY = [
    {"score_id": "rcog_vte_2026", "domain": "obstetrique", "purpose": "Risque de MTEV pendant la grossesse et le post-partum",
     "source_ref": VTE_SOURCE, "fn": "rcog_vte", "validation_status": "validated", "critical": True,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "9dc854d2164671c9b028e6738cd247b131c70e9a1f378a6b72445a76066db6b1"},
    {"score_id": "who_bmi_2000", "domain": "transversal", "purpose": "Classe d'IMC de l'adulte",
     "source_ref": BMI_SOURCE, "fn": "who_bmi", "validation_status": "validated", "critical": False,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "ec07dbd371ba98f17624666eaee9dbb4be93a629b69c99d076ec9c930e2f8adf"},
    {"score_id": "minipiers_2014", "domain": "obstetrique", "purpose": "Prédiction d'issue maternelle défavorable (HDP)",
     "source_ref": MINIPIERS_SOURCE, "fn": "minipiers", "validation_status": "validated", "critical": True,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "c4b0d664749e0e849d7ba45478d9e823a7b45f8bf0a5c3bcf039903966ee92a4",
     "scope_decision": "Usage dans HawaeMD voulu par le relecteur clinique (05/12/2026) ; calcul et seuil validés le 05/12/2026."},
    {"score_id": "orads_us_2020", "domain": "echographie", "purpose": "Libellé de risque d'une catégorie O-RADS US",
     "source_ref": ORADS_SOURCE, "fn": "orads", "validation_status": "validated", "critical": False,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "8e81f0839e0391426687fd3acc53985867b663c9157cf8029d59d1f490326afc"},
    {"score_id": "figo_gtn_2026", "domain": "oncologie", "purpose": "Score de risque FIGO 2026 de la néoplasie trophoblastique",
     "source_ref": GTN_SOURCE, "fn": "figo_gtn", "validation_status": "validated", "critical": True,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "cbe0b67b2f013e5c39edbfb161d5aa193c758151a737d7a7afa63f8a4f83da5e",
     "scope_decision": "Validé le 05/12/2026 : site métastatique retenu saisi par le médecin, absence de métastase = 0, hCG en mIU/mL."},
    {"score_id": "esgo_ec_risk_2025", "domain": "oncologie", "purpose": "Groupe de risque ESGO 2025 du cancer de l'endomètre",
     "source_ref": ESGO_EC_SOURCE, "fn": "esgo_ec", "validation_status": "validated", "critical": True,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "8924528dec3720a07d469014bbf08eaf50bbcf44a301699c676491e870f738db",
     "scope_decision": "Validé le 05/12/2026 : classes selon les libellés de la figure 3 ; conduite adjuvante non encodée."},
    {"score_id": "who_anaemia_2024", "domain": "transversal", "purpose": "Anémie : seuil d'hémoglobine et sévérité (OMS 2024)",
     "source_ref": HB_T3, "fn": "who_anaemia", "validation_status": "validated", "critical": False,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-06",
     "validated_sha256": "5d4e0b13ca80f77b6034f7d69c5ce7bbba2e5b4880488fef58815ab6a9b181d9",
     "scope_decision": "Validé le 06/12/2026 : trimestre saisi, bornes inférieures du tableau 3, g/dL × 10, tabac inconnu en intervalle, altitude non documentée signalée."},
    {"score_id": "who_mec_2025", "domain": "gynecologie", "purpose": "Recevabilité des méthodes contraceptives (OMS MEC 2025)",
     "source_ref": "WHO-MEC-2025-CAT1", "fn": "who_mec", "validation_status": "validated", "critical": False,
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-06",
     "validated_sha256": "2e05470b06e00eeabff9d2d468480d22346c759f55a359293773c221defcdd0a",
     "scope_decision": "Validé le 06/12/2026 : « plus restrictive » = repère d'affichage ; ligne Age non calculée ; PA sur une mesure."},
    {"score_id": "bologna_2011", "domain": "pma", "purpose": "Mauvaise réponse ovarienne (au moins 2 critères sur 3)",
     "source_ref": "BOLOGNA-YOUNIS-2015-CRITERES", "fn": "bologna", "validation_status": "validated", "critical": False,
     "scope_decision": "Source et seuils validés par le relecteur le 30/11/2026 ; calcul validé le 05/12/2026.",
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "d48ae323fe8d60083019197d74bef45caa7652b57c0945be80e97d0b58130be5"},
    {"score_id": "poseidon_2016", "domain": "pma", "purpose": "Groupes POSEIDON de patientes à faible pronostic",
     "source_ref": "POSEIDON-2016-G1", "fn": "poseidon", "validation_status": "validated", "critical": False,
     "scope_decision": "Source validée par le relecteur le 30/11/2026 ; classification exacte de la figure 1 retenue le "
                       "05/12/2026 (marqueurs discordants hors groupes) ; calcul validé le 05/12/2026.",
     "validated_by": "Gynécologue-obstétricien responsable du projet HawaeMD", "validated_at": "2026-12-05",
     "validated_sha256": "9d56e8c372cc0cc3dc722c8dc110667090f8e40106a1c520a20cadd873e738a1"},
]


def check_against_source(sources) -> List[str]:
    """Contrôle les tables codées contre les chunks VERIFIED. Rend la liste des écarts (vide si conforme)."""
    errs = []
    t = sources.get(VTE_SOURCE)
    if t is None or not t["usable"]:
        return ["source du score MTEV indisponible"]
    lines = {}
    for l in t["text"].splitlines():
        if l.startswith("- [") and " : " in l:
            label, pts = l.split("] ", 1)[1].rsplit(" : ", 1)
            lines[norm_text(label.replace("†", ""))] = int(pts.strip("*‡ "))
    if len(lines) != len(VTE_FACTORS):
        errs.append("MTEV : %d facteurs dans la source, %d codés" % (len(lines), len(VTE_FACTORS)))
    for _, label, pts in VTE_FACTORS:
        got = lines.get(norm_text(label))
        if got != pts:
            errs.append("MTEV : « %s » = %s dans la source, %s codé" % (label, got, pts))
    for fn in (VTE_FOOTNOTE_PERSIST, VTE_FOOTNOTE_LOWRISK):
        if norm_text(fn) not in norm_text(t["text"]):
            errs.append("MTEV : note de bas de tableau non retrouvée : %s" % fn[:40])
    for ref, txt in VTE_THRESHOLDS.items():
        s = sources.get(ref)
        if s is None or norm_text(txt) not in norm_text(s["text"]):
            errs.append("MTEV : seuil %s non retrouvé dans la source" % ref)
    w = sources.get(BMI_SOURCE)
    wt = norm_text(w["text"]) if w else ""
    for lo, label in BMI_CLASSES:
        if norm_text(label) not in wt or (lo is not None and "%.2f" % lo not in wt):
            errs.append("IMC : classe « %s » (%s) non retrouvée" % (label, lo))
    for name, table, anchors in (("Bologne", BOLOGNA, BOLOGNA_ANCHORS), ("POSEIDON", POSEIDON, POSEIDON_ANCHORS)):
        for key, (ref, txt) in anchors.items():
            src = sources.get(ref)
            if src is None or not src["usable"] or norm_text(txt) not in norm_text(src["text"]):
                errs.append("%s : « %s » non retrouvé dans %s" % (name, txt, ref))
    for key, num in BOLOGNA.items():
        if str(num) not in BOLOGNA_ANCHORS[key][1]:
            errs.append("Bologne : seuil %s absent de son ancrage" % num)
    for key, anchor_key in (("age", "young"), ("afc", "adequate"), ("amh", "adequate"), ("sub_a_below", "sub"), ("sub_b_max", "sub")):
        if str(POSEIDON[key]) not in POSEIDON_ANCHORS[anchor_key][1]:
            errs.append("POSEIDON : seuil %s absent de son ancrage" % POSEIDON[key])
    for ref in MEC_CATEGORY_REFS + MEC_NOTE_REFS:
        x = sources.get(ref)
        if x is None or not x["usable"]:
            errs.append("OMS MEC : %s indisponible" % ref)
    for code, label in MEC_DERIVED_LABELS.items():
        x = sources.get(MEC_PREFIX + code)
        if x is None or not x["usable"] or ("– " + label) not in x["text"]:
            errs.append("OMS MEC : libellé de « %s » non retrouvé" % code)
    t3, t2 = sources.get(HB_T3), sources.get(HB_T2)
    t4, t5 = sources.get(HB_T4), sources.get(HB_T5)
    if not all(x and x["usable"] for x in (t2, t3, t4, t5)):
        errs.append("OMS anémie : tableau source indisponible")
    else:
        for key, row in HB_ROWS.items():
            if norm_text(row[0]) not in norm_text(t3["text"]):
                errs.append("OMS anémie : ligne « %s » non retrouvée (tableau 3)" % row[0][:40])
            label = row[0].split(" | ")[0]
            if norm_text("%s | <%d" % (label, row[1])) not in norm_text(t2["text"]):
                errs.append("OMS anémie : seuil %s non retrouvé (tableau 2)" % label)
        for lo, hi, adj in HB_ELEVATION:
            if norm_text("- %d–%d | %d" % (lo, hi, adj)) not in norm_text(t4["text"]):
                errs.append("OMS anémie : altitude %d-%d non retrouvée (tableau 4)" % (lo, hi))
        for line in HB_SMOKING_ROWS:
            if norm_text(line) not in norm_text(t5["text"]):
                errs.append("OMS anémie : « %s » non retrouvé (tableau 5)" % line)
        if "0.4565 x cigarette_number" not in t5["text"] or "0.0056384 x elevation" not in t4["text"]:
            errs.append("OMS anémie : formules des notes non retrouvées")
    e = sources.get(ESGO_EC_SOURCE)
    if e is None or not e["usable"]:
        errs.append("ESGO endomètre : source indisponible")
    else:
        lines = [l for l in e["text"].splitlines() if l.startswith("- ") and "→" in l]
        def cells_of(line):
            return tuple(c.strip().split(" ", 1)[1] for c in line.split("→", 1)[1].split("|"))
        for key, row in list(EC_ROWS.items()) + [("IIIA1", EC_ROW_III_IVA)]:
            code, _, sub = key.partition("|")
            ok = any(cells_of(l) == row and ("- " + code + " (") in l.replace(" ; ", " - ").replace("- - ", "- ")
                     and (not sub or ("MMRd: " + sub) in l) for l in lines)
            if not ok:
                errs.append("ESGO endomètre : ligne %s non retrouvée telle que codée" % key)
    g = sources.get(GTN_SOURCE)
    gt = norm_text(g["text"]) if g and g["usable"] else ""
    if not gt or norm_text("- 0 | 1 | 2 | 4") not in gt:
        errs.append("FIGO GTN : en-tête des points (0, 1, 2, 4) non retrouvé")
    for key, row in GTN_ROWS.items():
        if norm_text(row) not in gt:
            errs.append("FIGO GTN : ligne « %s » non retrouvée" % row[:40])
    c = sources.get(GTN_CLASS_SOURCE)
    for _, _, label, _ in GTN_CLASSES:
        if c is None or norm_text(label) not in norm_text(c["text"]):
            errs.append("FIGO GTN : classe « %s » non retrouvée" % label)
    m = sources.get(MINIPIERS_SOURCE)
    if m is None or not m["usable"]:
        errs.append("source miniPIERS indisponible")
    elif "≥25%" not in m["text"]:
        errs.append("miniPIERS : seuil ≥25% non retrouvé")
    return errs


SIGNED_PARTS = {  # éléments couverts par la signature d'un score : code du calcul et tables
    "bologna_2011": ("bologna", "BOLOGNA", "BOLOGNA_ANCHORS", "BOLOGNA_REFS", "_or3", "_known"),
    "poseidon_2016": ("poseidon", "POSEIDON", "POSEIDON_ANCHORS", "POSEIDON_REFS", "_known"),
    "rcog_vte_2026": ("rcog_vte", "_bmi_group", "vte_bmi_band", "_vte_derived", "VTE_FACTORS", "VTE_THRESHOLDS",
                      "VTE_PERSIST_VARS", "VTE_FOOTNOTE_PERSIST", "VTE_FOOTNOTE_LOWRISK", "VTE_BMI_DECISION", "BMI_GROUP",
                      "VTE_SOURCE"),
    "who_bmi_2000": ("who_bmi", "BMI_CLASSES", "BMI_SOURCE"),
    "minipiers_2014": ("minipiers", "MINIPIERS_COEF", "MINIPIERS_THRESHOLD", "MINIPIERS_VARS", "MINIPIERS_SOURCE"),
    "orads_us_2020": ("orads", "ORADS_SOURCE"),
    "figo_gtn_2026": ("figo_gtn", "_gtn_points", "gtn_class", "GTN_ROWS", "GTN_CLASSES", "GTN_VARS", "GTN_MAX", "GTN_SOURCE",
                      "GTN_CLASS_SOURCE"),
    "esgo_ec_risk_2025": ("esgo_ec", "EC_CLASSES", "EC_ROWS", "EC_STAGE_III_IVA", "EC_ROW_III_IVA", "EC_LABELS", "ESGO_EC_SOURCE"),
    "who_anaemia_2024": ("who_anaemia", "_hb_class", "_hb_elevation_adj", "_hb_smoking_adj", "HB_ROWS", "HB_ELEVATION",
                         "HB_SMOKING", "HB_SMOKING_ROWS", "HB_T2", "HB_T3", "HB_T4", "HB_T5"),
    "who_mec_2025": ("who_mec", "mec_cells", "mec_cells_start", "mec_categories", "_mec_derived", "MEC_PREFIX", "MEC_METHODS",
                     "MEC_CATEGORY_REFS", "MEC_NOTE_REFS", "MEC_NO_PARSE", "MEC_DERIVED_LABELS"),
}


def score_sha256(score_id: str) -> str:
    """Empreinte du code et des tables d'un score : une modification après signature annule la validation.
    Fins de ligne normalisées (le fichier peut être en CRLF ou en LF selon le poste)."""
    import hashlib
    import inspect
    import json as _json
    g, h = globals(), hashlib.sha256()
    for name in SIGNED_PARTS[score_id]:
        obj = g[name]
        text = inspect.getsource(obj) if callable(obj) else _json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                                                         default=sorted)   # ensembles : triés
        h.update("\n".join(text.splitlines()).encode("utf-8"))
    return h.hexdigest()


def effective_status(entry: dict) -> str:
    if entry["validation_status"] != "validated":
        return entry["validation_status"]
    if entry.get("validated_sha256") and entry["validated_sha256"] == score_sha256(entry["score_id"]):
        return "validated"
    return "pending_validation"   # code ou tables modifiés après signature, ou signature absente


# Activation dynamique des scores (comme les règles) : un score n'est calculé que si au moins une de ses variables
# déclenchantes est documentée ; sinon il n'est ni calculé, ni compté en abstention, ni source de données manquantes.
SCORE_TRIGGERS = {
    "rcog_vte_2026": ("pregnant", "postpartum"),
    "who_bmi_2000": ("bmi", "weight_kg", "height_cm"),
    "minipiers_2014": ("hdp_diagnosis",),
    "orads_us_2020": ("orads_category",),
    "bologna_2011": ("afc", "amh", "previous_conventional_stimulation", "previous_stimulation_oocytes", "other_por_risk_factor"),
    "poseidon_2016": ("afc", "amh", "previous_conventional_stimulation", "previous_stimulation_oocytes"),
    "figo_gtn_2026": ("gtn_diagnosed",),
    "esgo_ec_risk_2025": ("ec_figo_2023_stage", "ec_molecular_class", "ec_histologically_confirmed"),
    "who_anaemia_2024": ("haemoglobin",),
    "who_mec_2025": ("contraception_context",),
}


def score_triggered(score_id: str, ctx: PatientContext) -> bool:
    return any(ctx.get(v).status != "not_documented" for v in SCORE_TRIGGERS[score_id])


def compute_all(ctx: PatientContext, sources) -> List[dict]:
    fns = {"rcog_vte_2026": lambda: rcog_vte(ctx), "who_bmi_2000": lambda: who_bmi(ctx),
           "minipiers_2014": lambda: minipiers(ctx), "orads_us_2020": lambda: orads(ctx, sources),
           "bologna_2011": lambda: bologna(ctx), "poseidon_2016": lambda: poseidon(ctx, sources),
           "figo_gtn_2026": lambda: figo_gtn(ctx), "esgo_ec_risk_2025": lambda: esgo_ec(ctx),
           "who_anaemia_2024": lambda: who_anaemia(ctx), "who_mec_2025": lambda: who_mec(ctx, sources)}
    out = []
    for r in REGISTRY:
        sid = r["score_id"]
        if score_triggered(sid, ctx):
            out.append(fns[sid]())
        else:
            out.append({"score_id": sid, "name": r["purpose"], "status": "not_triggered", "source_refs": [r["source_ref"]],
                        "reason": "aucune variable déclenchante documentée (%s)" % ", ".join(SCORE_TRIGGERS[sid])})
    by_id = {r["score_id"]: r for r in REGISTRY}
    for s in out:
        entry = by_id[s["score_id"]]
        s["validation_status"] = effective_status(entry)
        if s["validation_status"] == "validated":
            s["validated_by"], s["validated_at"] = entry.get("validated_by"), entry.get("validated_at")
    return out
