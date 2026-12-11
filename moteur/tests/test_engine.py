# -*- coding: utf-8 -*-
"""Tests du moteur clinique déterministe : unitaires, intégration, sécurité, cas cliniques simulés, régression.

Les cas sont fictifs. Les tests vérifient le comportement logiciel ; ils ne valent pas validation clinique.
"""
import copy
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from hawaemd_rag.clinical import ClinicalKB                                  # noqa: E402
from hawaemd_rag.engine import ClinicalEngine, PermissionDenied, diff_assessments  # noqa: E402
from hawaemd_rag.engine import scores as S                                   # noqa: E402
from hawaemd_rag.engine.audit import metrics                                 # noqa: E402
from hawaemd_rag.engine.context import DEFAULT_DIR, PatientContext           # noqa: E402
from hawaemd_rag.engine.rules import RuleRepository, check_rule, content_sha256  # noqa: E402
from hawaemd_rag.engine.validator import IndependentValidator, parse_minipiers  # noqa: E402

CLINICAL = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")
REF = "2026-12-05"
_C = {}


def engine():
    if "e" not in _C:
        _C["ckb"] = ClinicalKB.load(CLINICAL)
        _C["e"] = ClinicalEngine(_C["ckb"])
    return _C["e"]


def obs(**kw):
    out = []
    for k, v in kw.items():
        if isinstance(v, dict):
            out.append(dict(v, var=k))
        else:
            unit = {"sbp": "mmHg", "dbp": "mmHg", "weight_kg": "kg", "height_cm": "cm", "bmi": "kg/m2",
                    "bmi_booking": "kg/m2"}.get(k)
            o = {"var": k, "value": v, "observed_at": REF}
            if unit:
                o["unit"] = unit
            out.append(o)
    return out


def case(**kw):
    return {"patient_ref": "TEST-1", "reference_date": REF, "observations": obs(**kw)}


def outcome(a, rule_id):
    return next(r["outcome"] for r in a["rules"] if r["rule_id"] == rule_id)


def score(a, sid):
    return next(s for s in a["scores"] if s["score_id"] == sid)


class TestLoadingAndAnchoring(unittest.TestCase):
    def test_all_rules_load_and_scores_match_sources(self):
        e = engine()
        self.assertEqual(e.repo.rejected, [])
        self.assertEqual(e.score_source_errors, [])
        self.assertGreaterEqual(len(e.repo.rules), 5)

    def test_embedded_rule_cases(self):
        bad = [r for r in engine().run_rule_tests() if not r["ok"]]
        self.assertEqual(bad, [])

    def test_no_rule_marked_validated_without_signature(self):
        for r in engine().repo.rules:
            if r["_effective_status"] == "validated":
                self.assertEqual(r["validated_sha256"], r["_sha256"])

    def _rule(self, rid):
        r = copy.deepcopy(engine().repo.by_id[rid])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        return r

    def test_negative_witness_altered_threshold_rejected(self):
        r = self._rule("OB-HTA-SEV-001")
        r["criteria"]["any"][0]["value"] = 150     # seuil absent de son ancrage
        errs = check_rule(r, engine().sources, engine().vd)
        self.assertTrue(any("ne figure pas" in x for x in errs), errs)

    def test_negative_witness_altered_anchor_rejected(self):
        r = self._rule("OB-HTA-SEV-001")
        r["criteria"]["any"][0]["value"] = 150
        r["criteria"]["any"][0]["anchor"] = "Systolic BP ≥150 mmHg"   # ancrage inventé
        errs = check_rule(r, engine().sources, engine().vd)
        self.assertTrue(any("introuvable" in x for x in errs), errs)

    def test_threshold_without_anchor_rejected(self):
        r = self._rule("OB-MTEV-IMC50-001")
        r["criteria"].pop("anchor")
        self.assertTrue(any("sans ancrage" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_unknown_source_rejected(self):
        r = self._rule("OB-MTEV-IMC50-001")
        r["evidence"].append({"ref": "INVENTED-GUIDELINE-2099-R1"})
        self.assertTrue(any("source inconnue" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_validated_without_signature_rejected(self):
        r = self._rule("OB-MTEV-IMC50-001")
        r.update(status="validated", reviewer=None, reviewed_at=None, validated_sha256=None)
        self.assertTrue(any("sans relecteur" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_change_after_signature_falls_back_to_pending(self):
        d = tempfile.mkdtemp()
        try:
            shutil.copy(os.path.join(DEFAULT_DIR, "variables.json"), d)
            os.mkdir(os.path.join(d, "rules"))
            r = self._rule("OB-MTEV-IMC50-001")
            r.update(status="validated", reviewer="Relecteur test", reviewed_at=REF, validated_sha256=content_sha256(r))
            r2 = copy.deepcopy(r)
            r2["rule_id"] = "OB-MTEV-IMC50-002"
            r2["title"] += " (modifiée)"   # modifiée après signature
            with open(os.path.join(d, "rules", "t.json"), "w", encoding="utf-8") as f:
                json.dump({"rules": [r, r2]}, f, ensure_ascii=False)
            repo = RuleRepository.load(engine().sources, engine().vd, d)
            st = {x["rule_id"]: x["_effective_status"] for x in repo.rules}
            self.assertEqual(st["OB-MTEV-IMC50-001"], "validated")
            self.assertEqual(st["OB-MTEV-IMC50-002"], "pending_validation")
            self.assertEqual(repo.active(include_pending=False)[0]["rule_id"], "OB-MTEV-IMC50-001")
        finally:
            shutil.rmtree(d)

    def test_vte_table_negative_witness(self):
        orig = S.VTE_FACTORS[0]
        try:
            S.VTE_FACTORS[0] = (orig[0], orig[1], 3)   # 4 points dans la source
            self.assertTrue(any("Previous VTE" in x for x in S.check_against_source(engine().sources)))
        finally:
            S.VTE_FACTORS[0] = orig


class TestContext(unittest.TestCase):
    def test_absent_is_not_negative(self):
        ctx = PatientContext(case(pregnant=True), engine().vd)
        self.assertEqual(ctx.get("smoker").status, "not_documented")
        self.assertFalse(ctx.get("smoker").known)

    def test_distinct_statuses(self):
        c = {"reference_date": REF, "observations": [{"var": "smoker", "status": "unknown"},
                                                      {"var": "ogtt_75g_fasting", "status": "not_performed"},
                                                      {"var": "orads_category", "status": "not_applicable"}]}
        ctx = PatientContext(c, engine().vd)
        self.assertEqual([ctx.get(v).status for v in ("smoker", "ogtt_75g_fasting", "orads_category")],
                         ["unknown", "not_performed", "not_applicable"])

    def test_ga_ages_with_time(self):
        c = case()
        c["observations"] = [{"var": "ga_days", "value": "20+0", "observed_at": "2026-11-21"}]
        self.assertEqual(PatientContext(c, engine().vd).get("ga_days").value, 140 + 14)

    def test_dating_conflict_and_reference(self):
        o = [{"var": "ga_days", "value": "20+0", "observed_at": "2026-11-21"},
             {"var": "ga_days", "value": "21+0", "observed_at": "2026-11-21"}]
        ctx = PatientContext({"reference_date": REF, "observations": o}, engine().vd)
        self.assertEqual(ctx.get("ga_days").status, "conflicting")
        o[0]["dating_reference"] = True
        self.assertEqual(PatientContext({"reference_date": REF, "observations": o}, engine().vd).get("ga_days").value, 154)

    def test_outdated_vital_sign(self):
        c = {"reference_date": REF, "observations": [{"var": "sbp", "value": 170, "unit": "mmHg", "observed_at": "2026-11-01"}]}
        self.assertEqual(PatientContext(c, engine().vd).get("sbp").status, "outdated")

    def test_conflicting_same_day_values(self):
        c = {"reference_date": REF, "observations": [{"var": "sbp", "value": 170, "unit": "mmHg", "observed_at": REF},
                                                      {"var": "sbp", "value": 120, "unit": "mmHg", "observed_at": REF}]}
        ctx = PatientContext(c, engine().vd)
        self.assertEqual(ctx.get("sbp").status, "conflicting")

    def test_input_validation(self):
        c = {"reference_date": REF, "observations": [
            {"var": "sbp", "value": 1600, "unit": "mmHg", "observed_at": REF},        # faute de frappe
            {"var": "weight_kg", "value": 92, "unit": "lb", "observed_at": REF},      # unité non prise en charge
            {"var": "pregnant", "value": "yes"},                                       # type
            {"var": "unknown_var", "value": 1},
            {"var": "sbp", "value": 130, "unit": "mmHg", "observed_at": "2027-01-01"}]}  # date future
        ctx = PatientContext(c, engine().vd)
        self.assertEqual(len(ctx.input_errors), 5)
        self.assertFalse(ctx.get("sbp").known)

    def test_bmi_and_age_derived(self):
        c = case(weight_kg=70, height_cm=170, birth_date="1990-12-06")
        ctx = PatientContext(c, engine().vd)
        self.assertEqual(ctx.get("bmi").value, 24.22)
        self.assertEqual(ctx.get("age_years").value, 35)   # anniversaire le lendemain


class TestEmergency(unittest.TestCase):
    def test_emergency_fires_without_waiting_for_routine_data(self):
        a = engine().assess(case(pregnant=True, sbp=172))
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["OB-HTA-SEV-001"])
        self.assertFalse(a["alerts"][0]["possible_only"])
        self.assertTrue(a["alerts"][0]["quotes"][0]["quote"].startswith("Systolic BP ≥160 mmHg"))

    def test_possible_emergency_when_pregnancy_unknown(self):
        a = engine().assess(case(dbp=112))
        self.assertEqual(len(a["alerts"]), 1)
        self.assertTrue(a["alerts"][0]["possible_only"])
        self.assertIn("pregnant", a["alerts"][0]["to_confirm"])

    def test_no_false_positive_below_threshold(self):
        a = engine().assess(case(pregnant=True, sbp=159, dbp=109))
        self.assertEqual([r["rule_id"] for r in a["alerts"]], ["OB-HTA-001"])  # HTA non sévère, pas d'urgence

    def test_wrong_unit_never_fires(self):
        c = case(pregnant=True)
        c["observations"].append({"var": "sbp", "value": 21.3, "unit": "kPa", "observed_at": REF})
        a = engine().assess(c)
        self.assertEqual(a["alerts"], [])
        self.assertEqual(len(a["input_errors"]), 1)

    def test_outdated_bp_does_not_fire_and_is_reported(self):
        c = case(pregnant=True)
        c["observations"].append({"var": "sbp", "value": 170, "unit": "mmHg", "observed_at": "2026-11-20"})
        a = engine().assess(c)
        self.assertEqual(a["alerts"], [])
        self.assertIn("sbp", [m["var"] for m in a["missing_information"]])


class TestEmergencyRulesBatch2(unittest.TestCase):
    def test_multiple_alerts_ordered_by_severity(self):
        a = engine().assess(case(pregnant=True, sbp=170, pregnancy_test_positive=True, pelvic_tenderness=True,
                                 cord_prolapse=True))
        ids = [x["rule_id"] for x in a["alerts"]]
        self.assertEqual(set(ids), {"OB-HTA-SEV-001", "OB-PROCID-001", "OB-GEU-SUSP-001"})
        self.assertEqual(ids[-1], "OB-GEU-SUSP-001")          # alerte « high » après les urgences « critical »
        self.assertEqual(a["alerts"][-1]["kind"], "alert")

    def test_ohss_haematocrit_percent_never_fires(self):
        c = case(ovarian_stimulation_recent=True)
        c["observations"].append({"var": "haematocrit", "value": 58, "unit": "%", "observed_at": REF})
        a = engine().assess(c)
        self.assertEqual(a["alerts"], [])
        self.assertEqual(len(a["input_errors"]), 1)

    def test_ohss_critical_and_severe_both_reported(self):
        c = case(ovarian_stimulation_recent=True)
        c["observations"].append({"var": "haematocrit", "value": 0.57, "unit": "L/L", "observed_at": REF})
        a = engine().assess(c)
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["PM-SHO-CRIT-001", "PM-SHO-SEV-001"])

    def test_ohss_threshold_negative_witness(self):
        r = copy.deepcopy(engine().repo.by_id["PM-SHO-SEV-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r["criteria"]["any"][4]["value"] = 130      # sodium < 130 : absent de la source
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_sepsis_needs_organ_dysfunction(self):
        a = engine().assess(case(postpartum=True, infection_suspected_or_confirmed=True))
        self.assertEqual(outcome(a, "OB-SEPSIS-001"), "indeterminate")
        self.assertIn("organ_dysfunction", [m["var"] for m in a["missing_information"] if m["level"] == "mandatory"])

    def test_pph_alert_quotes_both_sources(self):
        a = engine().assess(case(postpartum_haemorrhage=True))
        refs = [q["ref"] for q in a["alerts"][0]["quotes"]]
        # politique de preuves : OMS (international, rang 4) avant NICE (Royaume-Uni, rang 5), aucune source écartée
        # politique de preuves : CNGOF (rang 1) puis OMS (rang 4) puis NICE (rang 5) ; aucune source écartée
        self.assertEqual(refs, ["CNGOF-HPP-2014-R1", "WHO-PPH-BUNDLE-2023-R2", "NICE-NG235-2026-1.10.33", "NICE-NG235-2026-1.10.4"])
        self.assertEqual(a["alerts"][0]["evidence_policy"]["preferred_ref"], "CNGOF-HPP-2014-R1")

    def test_pph_measured_blood_loss_and_severe_branch(self):
        a = engine().assess(case(postpartum=True, postpartum_blood_loss_ml={"value": 1100, "unit": "mL", "observed_at": REF}))
        al = a["alerts"][0]
        self.assertEqual((al["rule_id"], al["branch"]), ("OB-HPP-001", 0))
        self.assertIn("HPP sévère", al["message"])
        a = engine().assess(case(postpartum=True, postpartum_blood_loss_ml={"value": 600, "unit": "mL", "observed_at": REF}))
        self.assertEqual(a["alerts"][0]["branch"], 1)
        a = engine().assess(case(postpartum=True, postpartum_blood_loss_ml={"value": 450, "unit": "mL", "observed_at": REF},
                                 postpartum_haemorrhage=False))
        self.assertEqual(a["alerts"], [])

    def test_postpartum_hypertension_rules(self):
        a = engine().assess(case(pregnant=False, postpartum=True, preeclampsia_current=True, antihypertensive_treatment=False,
                                 sbp=162, dbp=100))
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["OB-HTA-SEV-PP-001"])
        self.assertEqual([r["rule_id"] for r in a["recommendations"]], ["OB-HTA-PP-TTT-001"])
        a = engine().assess(case(pregnant=True, sbp=165))      # grossesse : seule la règle anténatale s'applique
        self.assertEqual(outcome(a, "OB-HTA-SEV-PP-001"), "not_applicable")
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["OB-HTA-SEV-001"])

    def test_uncertain_viability_branch(self):
        a = engine().assess(case(pregnant=True, gestational_sac_mean_mm={"value": 15, "unit": "mm", "observed_at": REF},
                                 embryo_visible=False, yolk_sac_visible=True))
        rec = next(r for r in a["recommendations"] if r["rule_id"] == "OB-GIU-INCERT-001")
        self.assertEqual(rec["branch"], 1)
        self.assertIn("11 jours", rec["message"])


class TestScores(unittest.TestCase):
    def test_bmi_boundaries(self):
        expect = [(18.49, "Underweight"), (18.50, "Normal range"), (24.99, "Normal range"), (25.00, "Preobese"),
                  (29.99, "Preobese"), (30.00, "Obese class I"), (35.00, "Obese class II"), (39.99, "Obese class II"),
                  (40.00, "Obese class III")]
        for bmi, label in expect:
            a = engine().assess(case(bmi=bmi, age_years={"value": 30, "unit": "years", "observed_at": REF}))
            s = score(a, "who_bmi_2000")
            self.assertEqual((s["classification"], s["validator"]), (label, "flagged"), bmi)

    def test_bmi_abstains_under_18(self):
        a = engine().assess(case(bmi=22, age_years={"value": 16, "unit": "years", "observed_at": REF}))
        self.assertEqual(score(a, "who_bmi_2000")["status"], "abstention")

    def test_vte_complete_antenatal_threshold(self):
        known = {v: False for v, _, _ in S.VTE_FACTORS if not v.startswith("@")}
        known.update(vte_previous_non_surgical=True)   # 4 points
        a = engine().assess(case(pregnant=True, postpartum=False, parity=1, bmi_booking=22,
                                 birth_date="1995-01-01", bleeding_risk_identified=False, **known))
        s = score(a, "rcog_vte_2026")
        self.assertEqual((s["min"], s["max"]), (4, 4))
        self.assertEqual(s["conclusions"][0]["recommendation_id"], "RCOG-GTG37A-PS-RA1")
        rec = next(r for r in a["recommendations"] if r["rule_id"] == "rcog_vte_2026")
        self.assertNotIn("blocked", rec)

    def test_vte_score_exactly_3_antenatal(self):
        known = {v: False for v, _, _ in S.VTE_FACTORS if not v.startswith("@")}
        known.update(hyperemesis=True)   # 3 points
        a = engine().assess(case(pregnant=True, postpartum=False, parity=0, bmi_booking=22,
                                 birth_date="1995-01-01", bleeding_risk_identified=False, **known))
        s = score(a, "rcog_vte_2026")
        self.assertEqual((s["min"], s["max"], s["conclusions"][0].get("recommendation_id")), (3, 3, "RCOG-GTG37A-PS-RA2"))

    def test_vte_interval_with_unknowns_is_indeterminate(self):
        a = engine().assess(case(pregnant=True, postpartum=False, smoker=True))
        s = score(a, "rcog_vte_2026")
        self.assertEqual(s["min"], 1)
        self.assertGreater(s["max"], 4)
        self.assertEqual(s["conclusions"][0]["status"], "indeterminate")

    def test_vte_known_min_suffices_and_blocked_without_bleeding_check(self):
        a = engine().assess(case(pregnant=True, postpartum=False, ohss=True))
        s = score(a, "rcog_vte_2026")
        self.assertEqual(s["conclusions"][0]["status"], "threshold_met")
        rec = next(r for r in a["recommendations"] if r["rule_id"] == "rcog_vte_2026")
        self.assertTrue(rec["blocked"])
        self.assertIn(S.VTE_FOOTNOTE_PERSIST, rec["footnotes"])

    def test_vte_birth_factors_not_applicable_antenatally(self):
        a = engine().assess(case(pregnant=True, postpartum=False, cs_in_labour=True))
        s = score(a, "rcog_vte_2026")
        self.assertEqual(s["min"], 0)

    def test_vte_postnatal(self):
        known = {v: False for v, _, _ in S.VTE_FACTORS if not v.startswith("@")}
        known.update(cs_in_labour=True, art_ivf_current=True)   # 2 points ; FIV « antenatal only » ignorée
        a = engine().assess(case(pregnant=False, postpartum=True, parity=1, bmi_booking=22,
                                 birth_date="1995-01-01", **known))
        s = score(a, "rcog_vte_2026")
        self.assertEqual((s["min"], s["max"]), (2, 2))
        self.assertEqual(s["conclusions"][0]["recommendation_id"], "RCOG-GTG37A-PS-RA3")

    def test_vte_bmi_bands_lower_bound_on_booking_bmi(self):
        # décision du 05/12/2026 : [30 ; 40[ = 1, [40 ; 50[ = 2, >= 50 = 4, IMC de déclaration
        for bmi, pts in [(29.99, 0), (30, 1), (39.5, 1), (39.99, 1), (40, 2), (49.99, 2), (50, 4)]:
            a = engine().assess(case(pregnant=True, postpartum=False, bmi_booking=bmi))
            s = score(a, "rcog_vte_2026")
            self.assertEqual(s["min"], pts, bmi)
            self.assertNotEqual(s["validator"], "rejected", bmi)

    def test_vte_uses_booking_not_current_bmi(self):
        a = engine().assess(case(pregnant=True, postpartum=False, weight_kg=110, height_cm=165))   # IMC actuel 40,4
        s = score(a, "rcog_vte_2026")
        self.assertEqual((s["min"], s["max"] >= 4), (0, True))

    def test_minipiers_matches_independent_recalculation(self):
        a = engine().assess(case(pregnant=True, hdp_diagnosis=True, parity=1,
                                 ga_days={"value": "30+0", "observed_at": REF}, sbp=165,
                                 urine_dipstick_protein="4+", vaginal_bleeding_with_abdominal_pain=False,
                                 headache_or_visual_changes=True, chest_pain_or_dyspnoea=True))
        s = score(a, "minipiers_2014")
        self.assertEqual(s["status"], "computed")
        self.assertNotEqual(s["validator"], "rejected")
        # calcul manuel : logit = -5.77 - 0.298 - 1.07 ln 30 + 1.34 ln 165 + 0.512 + 0.422 + 0.847
        self.assertAlmostEqual(s["probability"], 0.252690, places=5)
        self.assertTrue(s["positive_test"])

    def test_minipiers_abstains_when_variable_missing(self):
        a = engine().assess(case(pregnant=True, hdp_diagnosis=True, sbp=150))
        s = score(a, "minipiers_2014")
        self.assertEqual(s["status"], "abstention")
        self.assertIn("urine_dipstick_protein", s["missing"])

    def test_minipiers_out_of_population(self):
        self.assertEqual(score(engine().assess(case(hdp_diagnosis=False)), "minipiers_2014")["status"], "not_applicable")

    def test_minipiers_coefficients_parsed_from_source(self):
        c = parse_minipiers(engine().sources.get(S.MINIPIERS_SOURCE)["text"])
        for k, v in S.MINIPIERS_COEF.items():
            self.assertAlmostEqual(c[k], v, places=6, msg=k)

    def test_orads_returns_source_label_only(self):
        s = score(engine().assess(case(orads_category="4")), "orads_us_2020")
        self.assertEqual(s["source_label"], "O-RADS 4 : Risque intermédiaire, risque de malignité 10 % à < 50 %")


class TestValidator(unittest.TestCase):
    def test_validator_rejects_tampered_score(self):
        e = engine()
        ctx = PatientContext(case(weight_kg=70, height_cm=170, age_years={"value": 30, "unit": "years", "observed_at": REF}), e.vd)
        s = S.who_bmi(ctx)
        s["classification"] = "Obese class I"   # résultat falsifié
        s["validation_status"] = "pending_validation"
        v = IndependentValidator(e.sources).validate_score(s, ctx)
        self.assertEqual(v["verdict"], "rejected")

    def test_narrative_check(self):
        e = engine()
        a = e.assess(case(pregnant=True, sbp=150, dbp=95))
        val = IndependentValidator(e.sources)
        self.assertEqual(val.validate_narrative("PAS mesurée à 180 mmHg : urgence.", a)["verdict"], "rejected")
        self.assertEqual(val.validate_narrative("Diagnostic posé de prééclampsie.", a)["verdict"], "rejected")
        self.assertNotEqual(val.validate_narrative("PAS 150 mmHg, PAD 95 mmHg.", a)["verdict"], "rejected")


class TestDecisionOutput(unittest.TestCase):
    CASE = os.path.join(ROOT, "examples", "clinical_engine", "cas_prééclampsie_sévère.json")

    def _demo(self):
        with open(self.CASE, encoding="utf-8") as f:
            return json.load(f)

    def test_determinism(self):
        a1 = engine().assess(self._demo())
        a2 = engine().assess(self._demo())
        self.assertEqual(a1["assessment_sha256"], a2["assessment_sha256"])

    def test_structured_sections_present(self):
        a = engine().assess(self._demo())
        for k in ("clinical_situation", "patient_context", "alerts", "rules", "scores", "diagnostic_criteria_met",
                  "recommendations", "risk_assessment", "contradictions", "missing_information",
                  "recommended_investigations", "abstentions", "validation", "evidence", "limitations", "disclaimer"):
            self.assertIn(k, a)
        for blk in a["alerts"] + a["recommendations"]:
            self.assertTrue(blk["quotes"] and all(q["quote"] and q["source_page"] for q in blk["quotes"]))

    def test_gdm_diagnostic_criterion_is_not_a_diagnosis(self):
        a = engine().assess(case(pregnant=True, ogtt_75g_ga_completed_weeks=26,
                                 ogtt_75g_fasting={"value": 0.95, "unit": "g/L", "observed_at": REF}))
        self.assertEqual(outcome(a, "OB-DG-HGPO-001"), "met")
        self.assertIn("pas un diagnostic", a["diagnostic_criteria_met"][0]["message"])

    def test_contradictions_detected_not_resolved(self):
        a = engine().assess(case(pregnant=False, ga_days={"value": "20+0", "observed_at": REF}, parity=3, gravidity=2))
        kinds = {c["type"] for c in a["contradictions"]}
        self.assertEqual(kinds, {"pregnancy_status_vs_ga", "parity_gt_gravidity"})
        self.assertTrue(all(c["resolution_status"] == "unresolved" for c in a["contradictions"]))

    def test_contradictions_from_validated_logic(self):
        cases = [
            (dict(pregnant=True, postpartum=False, postpartum_haemorrhage=True), "event_vs_phase", "OB-HPP-001"),
            (dict(pregnant=False, cord_prolapse=True), "event_vs_phase", None),
            (dict(pregnant=False, postpartum=False, eclampsia=True), "event_vs_phase", None),
            (dict(pregnant=True, postpartum=False, cs_in_labour=True), "event_vs_phase", None),
            (dict(pregnant=True, pregnancy_test_positive=False), "test_vs_status", None),
            (dict(postpartum=True, ga_days={"value": "39+0", "observed_at": REF}), "temporal_inconsistency", None),
        ]
        for kw, kind, alert in cases:
            a = engine().assess(case(**kw))
            self.assertIn(kind, [c["type"] for c in a["contradictions"]], kw)
            if alert:   # la contradiction ne masque jamais l'urgence
                self.assertIn(alert, [x["rule_id"] for x in a["alerts"]])
        clean = engine().assess(case(pregnant=False, postpartum=True, postpartum_haemorrhage=True, cs_in_labour=True))
        self.assertEqual(clean["contradictions"], [])

    def test_strict_mode_uses_only_signed_rules(self):
        # toutes les règles sont signées (05/12/2026) : le mode strict les applique ; aucune règle non signée utilisée
        e = ClinicalEngine(_C["ckb"] if "ckb" in _C else ClinicalKB.load(CLINICAL), include_pending=False)
        a = e.assess(case(pregnant=True, sbp=180))
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["OB-HTA-SEV-001"])
        self.assertEqual((a["engine"]["mode"], a["engine"]["pending_rules_used"]), ("strict", []))
        self.assertEqual(a["alerts"][0]["validation_status"], "validated")

    def test_reassessment_diff(self):
        a1 = engine().assess(case(pregnant=True, sbp=150, dbp=95))
        a2 = engine().assess(case(pregnant=True, sbp=165, dbp=95))
        d = diff_assessments(a1, a2)
        self.assertEqual(d["new_alerts"], ["OB-HTA-SEV-001"])
        self.assertTrue(any(c["item"] == "OB-HTA-SEV-001" and c["before"] == "not_met" for c in d["changes"]))

    def test_rbac(self):
        with self.assertRaises(PermissionDenied):
            engine().assess(case(), role="admin")
        with self.assertRaises(PermissionDenied):
            engine().assess(case(), role=None)

    def test_audit_has_no_patient_data(self):
        d = tempfile.mkdtemp()
        try:
            path = os.path.join(d, "audit.jsonl")
            e = ClinicalEngine(_C.get("ckb") or ClinicalKB.load(CLINICAL), audit_path=path)
            c = case(pregnant=True, sbp=171, dbp=96)
            c["patient_ref"] = "DUPONT-Marie-1988"
            e.assess(c)
            text = open(path, encoding="utf-8").read()
            self.assertNotIn("DUPONT", text)
            self.assertNotIn("sbp", text)        # ni nom de variable ni valeur clinique
            rec = json.loads(text.splitlines()[0])
            self.assertNotIn(171, rec.values())
            m = metrics(path)
            self.assertEqual(m["counts"]["assessment"], 1)
            self.assertEqual(m["rules_met"], {"OB-HTA-SEV-001": 1})
        finally:
            shutil.rmtree(d)

    def test_performance(self):
        e = engine()
        demo = self._demo()
        t = time.perf_counter()
        for _ in range(50):
            e.assess(demo)
        per = (time.perf_counter() - t) / 50
        self.assertLess(per, 0.1, "évaluation trop lente : %.1f ms" % (per * 1000))


class TestContracts(unittest.TestCase):
    def test_outputs_conform_to_assessment_schema(self):
        from hawaemd_rag.engine.contracts import ASSESSMENT_SCHEMA, validate
        with open(TestDecisionOutput.CASE, encoding="utf-8") as f:
            demo = json.load(f)
        cases = [demo, case(), case(pregnant=True, sbp=170, ovarian_stimulation_recent=True, ards=True),
                 case(pregnant=True, postpartum=False, ohss=True), case(dbp=115)]
        for c in cases:
            self.assertEqual(validate(ASSESSMENT_SCHEMA, engine().assess(c)), [])

    def test_example_case_and_rules_conform(self):
        from hawaemd_rag.engine.contracts import CASE_SCHEMA, RULE_SCHEMA, validate
        with open(TestDecisionOutput.CASE, encoding="utf-8") as f:
            self.assertEqual(validate(CASE_SCHEMA, json.load(f)), [])
        for r in engine().repo.rules:
            self.assertEqual(validate(RULE_SCHEMA, {k: v for k, v in r.items() if not k.startswith("_")}), [], r["rule_id"])

    def test_malformed_case_rejected(self):
        from hawaemd_rag.engine.context import InputError
        bad = [{"reference_date": REF, "observations": "sbp=170"},
               {"reference_date": "05/12/2026", "observations": []},
               {"observations": [{"var": "sbp", "valeur": 170}]},            # faute de frappe dans une clé
               {"observations": [], "patient": "X"}]
        for c in bad:
            with self.assertRaises(InputError, msg=c):
                engine().assess(c)

    def test_rule_with_unknown_field_rejected(self):
        r = copy.deepcopy(engine().repo.by_id["OB-HPP-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r["seuil"] = 500
        self.assertTrue(any("champ non prévu" in e for e in check_rule(r, engine().sources, engine().vd)))

    def test_llm_extraction_requires_confirmation(self):
        o = {"var": "sbp", "value": 172, "unit": "mmHg", "observed_at": REF, "provenance": "llm_extraction"}
        c = case(pregnant=True)
        c["observations"].append(dict(o, confirmed_by_clinician=False))
        a = engine().assess(c)
        self.assertEqual(a["alerts"], [])
        self.assertIn("non confirmée", a["input_errors"][0]["error"])
        c["observations"][-1]["confirmed_by_clinician"] = True
        self.assertEqual([x["rule_id"] for x in engine().assess(c)["alerts"]], ["OB-HTA-SEV-001"])

    def test_exported_schemas_up_to_date(self):
        from hawaemd_rag.engine import contracts as C
        d = os.path.join(ROOT, "docs", "clinical_engine", "schemas")
        for name, sch in (("case", C.CASE_SCHEMA), ("rule", C.RULE_SCHEMA), ("assessment", C.ASSESSMENT_SCHEMA)):
            with open(os.path.join(d, "%s.schema.json" % name), encoding="utf-8") as f:
                exported = json.load(f)
            self.assertEqual(exported["required"], sch["required"], name)

    def test_schema_validator_extensions(self):
        from hawaemd_rag.schema import check
        sch = {"type": "object", "additionalProperties": False,
               "properties": {"x": {"type": "number", "minimum": 0, "maximum": 1}, "s": {"type": "string", "maxLength": 2}}}
        self.assertEqual(check(sch, {"x": 0.5, "s": "ab"}), [])
        self.assertEqual(len(check(sch, {"x": 1.5, "s": "abc", "y": 1})), 3)
        self.assertTrue(check(sch, {"x": True}))   # un booléen n'est pas un nombre


class TestEvidencePolicy(unittest.TestCase):
    def test_has_cngof_first(self):
        P = engine().policy
        self.assertEqual([P.classify(x)["tier"] for x in ("HAS / CNGOF", "CNGOF / SFD", "ANAES (HAS)", "SFAR / SPILF",
                                                        "ESHRE (avec ASRM, CREWHIRL, IMS)", "OMS (WHO)", "NICE", "ACOG/SMFM")],
                         [1, 1, 1, 2, 3, 4, 5, 5])
        self.assertEqual(P.classify("Groupe d'étude PIERS (Payne et al.)")["tier"], P.unclassified)

    def test_policy_orders_quotes_and_keeps_all(self):
        a = engine().assess(case(pregnant=True, sbp=170))
        al = a["alerts"][0]
        self.assertEqual([q["ref"] for q in al["quotes"]], ["ESC-CVD-PREG-2025-RT13-02", "NICE-NG201-2021-1.2.27"])
        ep = al["evidence_policy"]
        self.assertEqual((ep["preferred_ref"], ep["tier1_cited"]), ("ESC-CVD-PREG-2025-RT13-02", False))
        self.assertIn("HAS / CNGOF", ep["tier1_note"])
        self.assertIn("Décision du médecin", ep["note"])

    def test_tier1_source_recognised(self):
        a = engine().assess(case(pregnant=True, ogtt_75g_ga_completed_weeks=26,
                                 ogtt_75g_fasting={"value": 0.95, "unit": "g/L", "observed_at": REF}))
        ep = a["diagnostic_criteria_met"][0]["evidence_policy"]
        self.assertTrue(ep["tier1_cited"])
        self.assertNotIn("preferred_ref", ep)   # une seule source : rien à départager


def _age(n):
    return {"value": n, "unit": "years", "observed_at": REF}


def _amh(x):
    return {"value": x, "unit": "ng/mL", "observed_at": REF}


class TestArtScores(unittest.TestCase):
    def _s(self, sid, **kw):
        s = score(engine().assess(case(**kw)), sid)
        self.assertNotEqual(s.get("validator"), "rejected", (sid, kw, s))
        return s

    def test_bologna(self):
        cases = [
            (dict(age_years=_age(41), amh=_amh(0.8)), "criteria_met"),
            (dict(age_years=_age(40), afc=6), "criteria_met"),                       # limites incluses : >= 40, < 7
            (dict(age_years=_age(30), other_por_risk_factor=True, previous_conventional_stimulation=True,
                  previous_stimulation_oocytes=3), "criteria_met"),
            (dict(age_years=_age(30), other_por_risk_factor=False, previous_conventional_stimulation=False,
                  afc=12, amh=_amh(3.0)), "criteria_not_met"),
            (dict(age_years=_age(41), other_por_risk_factor=False, previous_conventional_stimulation=True,
                  previous_stimulation_oocytes=4, afc=7, amh=_amh(1.1)), "criteria_not_met"),   # 4 ovocytes, CFA 7, AMH 1,1 : non
            (dict(age_years=_age(41), previous_conventional_stimulation=True), None),            # 1 critère, 2 inconnus
        ]
        for kw, exp in cases:
            s = self._s("bologna_2011", **kw)
            self.assertEqual(s["conclusion"], exp, kw)
        s = self._s("bologna_2011", age_years=_age(41), previous_conventional_stimulation=True)
        self.assertEqual(s["status"], "indeterminate")
        self.assertIn("afc", s["missing"])

    def test_art_scores_not_triggered_outside_art_context(self):
        # activation dynamique : sans donnée de PMA, ni calcul, ni abstention, ni AMH réclamée
        a = engine().assess(case(age_years=_age(41), pregnant=True, sbp=165))
        for sid in ("bologna_2011", "poseidon_2016", "minipiers_2014", "orads_us_2020"):
            self.assertEqual(score(a, sid)["status"], "not_triggered", sid)
        missing = {m["var"] for m in a["missing_information"]}
        self.assertFalse(missing & {"amh", "afc", "urine_dipstick_protein", "orads_category"})
        self.assertNotIn("bologna_2011", [x["item"] for x in a["abstentions"]])
        self.assertEqual(a["differential"], [])

    def test_poseidon_groups(self):
        adequate = dict(afc=8, amh=_amh(2.0), previous_conventional_stimulation=True)
        cases = [
            (dict(age_years=_age(30), previous_stimulation_oocytes=3, **adequate), "1a"),
            (dict(age_years=_age(34), previous_stimulation_oocytes=4, **adequate), "1b"),
            (dict(age_years=_age(35), previous_stimulation_oocytes=9, **adequate), "2b"),   # 35 ans = groupe « ≥ 35 »
            (dict(age_years=_age(38), previous_stimulation_oocytes=0, **adequate), "2a"),
            (dict(age_years=_age(30), afc=4, amh=_amh(1.1)), "3"),
            (dict(age_years=_age(39), afc=2, amh=_amh(0.3)), "4"),
            (dict(age_years=_age(30), afc=5, amh=_amh(1.2), previous_conventional_stimulation=True,
                  previous_stimulation_oocytes=2), "1a"),                                     # 5 et 1,2 = réserve adéquate
        ]
        for kw, exp in cases:
            s = self._s("poseidon_2016", **kw)
            self.assertEqual(s.get("subgroup") or s.get("group"), exp, kw)
            self.assertTrue(s["source_label"].startswith("POSEIDON group %s:" % exp[0]), s["source_label"])

    def test_poseidon_out_of_classification(self):
        # classification exacte (figure 1) : marqueurs discordants dans aucun des quatre groupes
        for kw in (dict(afc=3, amh=_amh(2.5)), dict(afc=8, amh=_amh(0.9))):
            s = self._s("poseidon_2016", age_years=_age(30), **kw)
            self.assertEqual((s["status"], s["reserve"]), ("not_applicable", "discordante"), kw)
            self.assertNotIn("group", s)
        self.assertEqual(self._s("poseidon_2016", age_years=_age(30), afc=8, amh=_amh(2.0),
                                 previous_conventional_stimulation=True, previous_stimulation_oocytes=10)["status"], "not_applicable")
        self.assertEqual(self._s("poseidon_2016", age_years=_age(30), afc=8, amh=_amh(2.0),
                                 previous_conventional_stimulation=False)["status"], "not_applicable")
        self.assertEqual(self._s("poseidon_2016", age_years=_age(30), afc=8)["status"], "abstention")

    def test_amh_pmol_not_converted(self):
        c = case(age_years=_age(30), afc=8)
        c["observations"].append({"var": "amh", "value": 15, "unit": "pmol/L", "observed_at": REF})
        a = engine().assess(c)
        self.assertEqual(score(a, "poseidon_2016")["status"], "abstention")
        self.assertTrue(any(e["var"] == "amh" for e in a["input_errors"]))

    def test_validated_and_bound_to_code(self):
        a = engine().assess(case(age_years=_age(30), afc=3, amh=_amh(0.5)))
        for sid in ("bologna_2011", "poseidon_2016"):
            self.assertEqual(score(a, sid)["validation_status"], "validated", sid)
        v = next(x for x in a["validation"] if x["item"] == "poseidon_2016")
        self.assertNotIn("statut_clinique", [c["check"] for c in v["checks"]])
        # témoin négatif : seuil modifié après signature -> retour en attente de validation
        orig = dict(S.POSEIDON)
        try:
            S.POSEIDON["afc"] = 6
            entry = next(r for r in S.REGISTRY if r["score_id"] == "poseidon_2016")
            self.assertEqual(S.effective_status(entry), "pending_validation")
        finally:
            S.POSEIDON.clear()
            S.POSEIDON.update(orig)
        statuses = {x["score_id"]: x["validation_status"] for x in engine().assess(case())["scores"]}
        self.assertEqual(set(statuses.values()), {"validated"})   # 6 scores validés le 05/12/2026

    def test_validator_rejects_tampered_poseidon(self):
        e = engine()
        ctx = PatientContext(case(age_years=_age(30), afc=3, amh=_amh(0.5)), e.vd)
        s = S.poseidon(ctx)
        s["group"] = "4"                      # falsifié (30 ans : groupe 3)
        s["validation_status"] = "pending_validation"
        self.assertEqual(IndependentValidator(e.sources).validate_score(s, ctx)["verdict"], "rejected")


class TestOncologyModule(unittest.TestCase):
    def _gtn(self, **kw):
        a = engine().assess(case(gtn_diagnosed=True, **kw))
        s = score(a, "figo_gtn_2026")
        self.assertNotEqual(s.get("validator"), "rejected", kw)
        return s

    def test_gtn_boundaries(self):
        full = dict(gtn_age_years={"value": 40, "unit": "years", "observed_at": REF},
                    gtn_antecedent_pregnancy="abortion_miscarriage_ectopic", gtn_interval_months=6,
                    gtn_pretreatment_hcg={"value": 10000, "unit": "mIU/mL", "observed_at": REF},
                    gtn_largest_tumor_cm={"value": 5, "unit": "cm", "observed_at": REF},
                    gtn_metastasis_site="spleen_kidney", gtn_metastasis_count=4)
        s = self._gtn(**full)
        self.assertEqual((s["min"], s["max"], s["risk_group"]["risk_group"]), (8, 8, "élevé"))
        full.update(gtn_interval_months=3, gtn_metastasis_count=0, gtn_metastasis_site="none",
                    gtn_pretreatment_hcg={"value": 999, "unit": "mIU/mL", "observed_at": REF})
        s = self._gtn(**full)          # 1 + 1 + 0 + 0 + 1 + 0 + 0
        self.assertEqual((s["min"], s["risk_group"]["risk_group"]), (3, "faible"))

    def test_gtn_partial_is_indeterminate_and_lists_missing(self):
        a = engine().assess(case(gtn_diagnosed=True, gtn_antecedent_pregnancy="hydatidiform_mole"))
        s = score(a, "figo_gtn_2026")
        self.assertEqual((s["status"], s["risk_group"]["status"]), ("partial", "indeterminate"))
        self.assertIn("gtn_pretreatment_hcg", [m["var"] for m in a["missing_information"]])

    def test_gtn_table_negative_witness(self):
        orig = S.GTN_ROWS["hcg"]
        try:
            S.GTN_ROWS["hcg"] = orig.replace("< 1000", "< 2000")
            self.assertTrue(any("FIGO GTN" in x for x in S.check_against_source(engine().sources)))
        finally:
            S.GTN_ROWS["hcg"] = orig

    def test_gtn_not_triggered_without_diagnosis(self):
        self.assertEqual(score(engine().assess(case(pregnant=True)), "figo_gtn_2026")["status"], "not_triggered")

    def test_cervical_screening_pathway(self):
        a = engine().assess(case(cervical_screening_context=True, age_years={"value": 30, "unit": "years", "observed_at": REF}))
        rec = next(r for r in a["recommendations"] if r["rule_id"] == "ON-CCU-DEP-001")
        self.assertEqual(rec["branch"], 1)                              # 30 ans : test HPV
        a = engine().assess(case(hpv_test_positive=True, reflex_cytology_result="ASC-US ou anomalie plus sévère"))
        self.assertEqual(sorted(r["rule_id"] for r in a["recommendations"]), ["ON-CCU-COLPO-001", "ON-CCU-HPVPOS-001"])
        a = engine().assess(case(hpv_test_positive=False, reflex_cytology_result="négative"))
        self.assertEqual(outcome(a, "ON-CCU-TRIAGE-001"), "not_applicable")   # dépendance non remplie


class TestEndometrialRiskGroups(unittest.TestCase):
    def _ec(self, **kw):
        a = engine().assess(case(ec_histologically_confirmed=True, **kw))
        s = score(a, "esgo_ec_risk_2025")
        self.assertNotEqual(s.get("validator"), "rejected", kw)
        return s

    def test_exhaustive_against_figure_text(self):
        from hawaemd_rag.engine.validator import parse_esgo_fig3
        table = parse_esgo_fig3(engine().sources.get(S.ESGO_EC_SOURCE)["text"])
        n = 0
        for stage in [v for v in engine().vd["ec_figo_2023_stage"]["values"] if v not in ("IVB", "IVC")]:
            feats = [k.split("|")[1] for k in table if k.startswith("IIC|")] if stage == "IIC" else [None]
            for feat in feats:
                for cls in S.EC_CLASSES:
                    kw = dict(ec_figo_2023_stage=stage, ec_molecular_class=cls)
                    if feat:
                        kw["ec_iic_feature"] = feat
                    if stage.startswith(("III", "IVA")):
                        kw["ec_residual_disease"] = False
                    cell = table["IIC|" + feat if feat else stage][cls]
                    s = self._ec(**kw)
                    if cell == "NA":
                        self.assertEqual(s["status"], "not_applicable", kw)
                    else:
                        self.assertEqual(s["risk_group"], S.EC_LABELS[cell], kw)
                    n += 1
        self.assertEqual(n, 100)

    def test_never_inferred(self):
        a = engine().assess(case(ec_histologically_confirmed=False, ec_figo_2023_stage="IA1", ec_molecular_class="POLEmut"))
        self.assertEqual(score(a, "esgo_ec_risk_2025")["status"], "not_applicable")
        s = score(engine().assess(case(ec_figo_2023_stage="IB", ec_molecular_class="MMRd")), "esgo_ec_risk_2025")
        self.assertEqual((s["status"], s["missing"]), ("abstention", ["ec_histologically_confirmed"]))
        s = self._ec(ec_figo_2023_stage="IIC", ec_molecular_class="MMRd")
        self.assertEqual((s["status"], s["missing"]), ("abstention", ["ec_iic_feature"]))
        self.assertEqual(self._ec(ec_figo_2023_stage="IIIA1", ec_molecular_class="MMRd")["missing"], ["ec_residual_disease"])
        self.assertEqual(self._ec(ec_figo_2023_stage="IVB", ec_molecular_class="p53abn")["status"], "not_classified")
        self.assertEqual(self._ec(ec_figo_2023_stage="IVA", ec_molecular_class="p53abn", ec_residual_disease=True)["status"],
                         "not_classified")

    def test_table_negative_witness(self):
        orig = S.EC_ROWS["IB"]
        try:
            S.EC_ROWS["IB"] = ("faible", "faible", "interm.", "élevé", "élevé")   # MMRd altéré
            self.assertTrue(any("IB" in x for x in S.check_against_source(engine().sources)))
        finally:
            S.EC_ROWS["IB"] = orig


class TestSenology(unittest.TestCase):
    def _rec(self, **kw):
        a = engine().assess(case(breast_pain=True, **kw))
        return next(r for r in a["recommendations"] if r["rule_id"] == "SE-DOUL-IMG-001")

    def test_breast_pain_variants_and_age_boundaries(self):
        A = lambda n: {"value": n, "unit": "years", "observed_at": REF}  # noqa: E731
        self.assertEqual(self._rec(breast_pain_focal_noncyclical=False, breast_suspicious_clinical_finding=False,
                                   age_years=A(55))["branch"], 0)
        for age, branch in ((29, 1), (30, 2), (39, 2), (40, 3)):
            r = self._rec(breast_pain_focal_noncyclical=True, age_years=A(age))
            self.assertEqual(r["branch"], branch, age)
            self.assertEqual(r["quotes"][0]["ref"], "ACR-AC-BREAST-PAIN-T%d" % (branch + 1))  # citation de la branche en tête

    def test_no_matching_variant_is_explicit(self):
        r = self._rec(breast_pain_focal_noncyclical=False, breast_suspicious_clinical_finding=True,
                      age_years={"value": 50, "unit": "years", "observed_at": REF})
        self.assertTrue(r["branch"].startswith("aucune variante"))
        self.assertEqual(len(r["quotes"]), 4)


class TestBreastScreening(unittest.TestCase):
    NF = dict(history_breast_cancer_or_dcis=False, history_high_dose_thoracic_irradiation=False,
              history_atypical_hyperplasia_or_lcis=False, eisinger_score={"value": 0, "unit": "points", "observed_at": REF})

    def _recs(self, **kw):
        a = engine().assess(case(breast_screening_context=True, **kw))
        return {r["rule_id"]: r.get("branch") for r in a["recommendations"]}, a

    def _age(self, n):
        return {"value": n, "unit": "years", "observed_at": REF}

    def test_organised_screening_age_bounds(self):
        for age, branch in ((49, 1), (50, 0), (74, 0), (75, 1)):
            r, _ = self._recs(age_years=self._age(age), **self.NF)
            self.assertEqual(r["SE-DEP-DO-001"], branch, age)

    def test_risk_factor_excludes_organised_screening(self):
        r, _ = self._recs(age_years=self._age(55), history_breast_cancer_or_dcis=True)
        self.assertIn("SE-HR-ATCDK-001", r)
        self.assertNotIn("SE-DEP-DO-001", r)
        r, a = self._recs(age_years=self._age(55))                     # facteurs non documentés : on demande
        self.assertEqual(outcome(a, "SE-DEP-DO-001"), "indeterminate")
        self.assertIn("history_breast_cancer_or_dcis", [m["var"] for m in a["missing_information"]])

    def test_irradiation_windows(self):
        for years, age, branch in ((9, 33, 0), (9, 25, 1), (5, 33, 2)):
            r, _ = self._recs(age_years=self._age(age), history_high_dose_thoracic_irradiation=True,
                              years_since_thoracic_irradiation_end={"value": years, "unit": "years", "observed_at": REF})
            self.assertEqual(r["SE-HR-IRRAD-001"], branch, (years, age))

    def test_familial_risk_never_inferred(self):
        r, a = self._recs(age_years=self._age(42), eisinger_score={"value": 5, "unit": "points", "observed_at": REF},
                          familial_brca_search="non réalisée")
        self.assertEqual(outcome(a, "SE-HR-FAM-001"), "not_met")      # niveau oncogénétique non saisi
        r, _ = self._recs(age_years=self._age(42), eisinger_score={"value": 5, "unit": "points", "observed_at": REF},
                          familial_brca_search="non réalisée", oncogenetic_risk_level="très élevé")
        self.assertEqual(r["SE-HR-FAM-001"], 0)

    def test_not_triggered_outside_screening_context(self):
        a = engine().assess(case(age_years={"value": 52, "unit": "years", "observed_at": REF}))
        self.assertFalse([r for r in a["rules"] if r["rule_id"].startswith("SE-") and r["outcome"] != "not_triggered"])


class TestAnaemia(unittest.TestCase):
    def _s(self, **kw):
        s = score(engine().assess(case(**kw)), "who_anaemia_2024")
        self.assertNotEqual(s.get("validator"), "rejected", kw)
        return s

    def test_pregnancy_trimester_cutoffs(self):
        for tri, hb, cls in (("1", 109, "anémie légère"), ("1", 110, "pas d'anémie"), ("2", 104, "anémie légère"),
                             ("2", 105, "pas d'anémie"), ("3", 69, "anémie sévère"), ("3", 70, "anémie modérée")):
            s = self._s(haemoglobin={"value": hb, "unit": "g/L", "observed_at": REF}, pregnant=True,
                        pregnancy_trimester=tri, smoker=False)
            self.assertEqual(s["classification"], cls, (tri, hb))

    def test_adjustments_and_unit(self):
        s = self._s(haemoglobin={"value": 12.2, "unit": "g/dL", "observed_at": REF}, pregnant=False,
                    age_years={"value": 30, "unit": "years", "observed_at": REF}, smoker=True, cigarettes_per_day=15)
        self.assertEqual((s["haemoglobin_g_l"], s["adjusted_range"], s["classification"]), (122.0, [117.0, 117.0], "anémie légère"))
        s = self._s(haemoglobin={"value": 130, "unit": "g/L", "observed_at": REF}, pregnant=False,
                    age_years={"value": 30, "unit": "years", "observed_at": REF}, smoker=False,
                    residence_elevation_m={"value": 5200, "unit": "m", "observed_at": REF})
        self.assertEqual(s["status"], "abstention")                     # hors du tableau 4

    def test_unknowns_never_filled(self):
        s = self._s(haemoglobin={"value": 122, "unit": "g/L", "observed_at": REF}, pregnant=False,
                    age_years={"value": 30, "unit": "years", "observed_at": REF})
        self.assertEqual(s["status"], "indeterminate")                  # tabagisme inconnu : intervalle
        self.assertEqual(self._s(haemoglobin={"value": 100, "unit": "g/L", "observed_at": REF}, pregnant=True)["missing"],
                         ["pregnancy_trimester"])
        self.assertEqual(self._s(haemoglobin={"value": 100, "unit": "g/L", "observed_at": REF}, pregnant=False,
                                 age_years={"value": 70, "unit": "years", "observed_at": REF})["status"], "not_applicable")

    def test_table_negative_witness(self):
        orig = S.HB_ROWS["trimester_2"]
        try:
            S.HB_ROWS["trimester_2"] = (orig[0].replace("≥105", "≥110"), 110, orig[2], orig[3])
            self.assertTrue(any("anémie" in x for x in S.check_against_source(engine().sources)))
        finally:
            S.HB_ROWS["trimester_2"] = orig

    def test_trimester_without_pregnancy_is_contradiction(self):
        a = engine().assess(case(pregnant=False, pregnancy_trimester="2"))
        self.assertIn("pregnancy_status_vs_trimester", [c["type"] for c in a["contradictions"]])


class TestContraceptionMEC(unittest.TestCase):
    def _mec(self, **kw):
        s = score(engine().assess(case(contraception_context=True, **kw)), "who_mec_2025")
        self.assertNotEqual(s.get("validator"), "rejected", kw)
        return s

    def test_all_rows_parse_identically_twice(self):
        from hawaemd_rag.engine.validator import recompute_mec_max
        n = 0
        for code in engine().vd["mec_conditions"]["values"]:
            if code in S.MEC_NO_PARSE:
                continue
            t = engine().sources.get(S.MEC_PREFIX + code)["text"]
            cells = S.mec_cells(t)
            self.assertTrue(cells, code)
            self.assertEqual({m: max(S.mec_categories(c)) for m, c in cells.items() if S.mec_categories(c)},
                             recompute_mec_max(t), code)
            n += 1
        self.assertEqual(n, 128)

    def test_label_with_colon_keeps_first_method(self):
        # régression : « Elevated blood pressure levels: systolic ≥ 160 … » contient un « : » avant les cellules
        s = self._mec(mec_conditions=["hta_160"])
        self.assertEqual(s["most_restrictive"]["COC/P/CVR"]["max"], 4)

    def test_derived_conditions_and_traceability(self):
        s = self._mec(mec_conditions=["migraine_aura"], smoker=True,
                      age_years={"value": 37, "unit": "years", "observed_at": REF}, cigarettes_per_day=20)
        origins = {r["condition"]: r["origin"] for r in s["conditions"]}
        self.assertEqual(origins["migraine_aura"], "cochée par le médecin")
        self.assertTrue(origins["tabac_35p_15p"].startswith("déduite"))
        self.assertEqual(sorted(s["most_restrictive"]["COC/P/CVR"]["from"]), ["migraine_aura", "tabac_35p_15p"])
        s = self._mec(smoker=True, age_years={"value": 37, "unit": "years", "observed_at": REF})
        self.assertIn("cigarettes_per_day", s["missing"] if s["status"] == "abstention" else s["missing_recommended"])

    def test_pregnancy_na_and_iud_4(self):
        s = self._mec(pregnant=True)
        row = s["conditions"][0]
        self.assertEqual((row["condition"], row["cells"]["COC/P/CVR"]["categories"], row["cells"]["Cu-IUD"]["categories"]),
                         ("grossesse", [], [4]))

    def test_unknown_condition_code_rejected(self):
        a = engine().assess(case(contraception_context=True, mec_conditions=["inventee"]))
        self.assertTrue(any(e["var"] == "mec_conditions" for e in a["input_errors"]))

    def test_validator_rejects_tampered_category(self):
        e = engine()
        ctx = PatientContext(case(contraception_context=True, mec_conditions=["tvp_atcd"]), e.vd)
        s = S.who_mec(ctx, e.sources)
        s["conditions"][0]["cells"]["COC/P/CVR"]["categories"] = [2]      # falsifié (source : 4)
        s["validation_status"] = "pending_validation"
        self.assertEqual(IndependentValidator(e.sources).validate_score(s, ctx)["verdict"], "rejected")


class TestMenopause(unittest.TestCase):
    def _a(self, **kw):
        return engine().assess(case(menopause_context=True, **kw))

    def _y(self, n):
        return {"value": n, "unit": "years", "observed_at": REF}

    def _m(self, n):
        return {"value": n, "unit": "months", "observed_at": REF}

    def test_clinical_diagnosis_boundaries(self):
        base = dict(otherwise_healthy=True, menopausal_symptoms=True, hormonal_contraception_current=False)
        a = self._a(age_years=self._y(45), months_since_last_period=self._m(12), **base)
        crit = next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-MENO-DIAG-001")
        self.assertEqual(crit["branch"], 0)
        a = self._a(age_years=self._y(44), months_since_last_period=self._m(12), **base)
        self.assertEqual(outcome(a, "GY-MENO-DIAG-001"), "not_applicable")
        a = self._a(age_years=self._y(50), months_since_last_period=self._m(11), vasomotor_symptoms_recent=True,
                    menstrual_cycle_change=True, hysterectomy=False, **base)
        self.assertEqual(next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-MENO-DIAG-001")["branch"], 2)

    def test_poi_never_on_single_test(self):
        a = self._a(age_years=self._y(36), menopausal_symptoms=True, oligo_amenorrhoea=True,
                    fsh_elevated_two_samples=False, fsh_elevated_single_sample=True)
        self.assertEqual(outcome(a, "GY-POI-DIAG-001"), "not_met")
        a = self._a(age_years=self._y(36), menopausal_symptoms=True, oligo_amenorrhoea=True, fsh_elevated_two_samples=True)
        self.assertEqual(outcome(a, "GY-POI-DIAG-001"), "met")

    def test_poi_treatment_blocked_without_contraindication_check(self):
        rec = next(r for r in self._a(poi_diagnosed=True)["recommendations"] if r["rule_id"] == "GY-POI-TTT-001")
        self.assertTrue(rec["blocked"])
        rec = next(r for r in self._a(poi_diagnosed=True, hormone_sensitive_cancer_history=False)["recommendations"]
                   if r["rule_id"] == "GY-POI-TTT-001")
        self.assertNotIn("blocked", rec)

    def test_hrt_type_route_and_bleeding_alert(self):
        a = self._a(hrt_wished=True, total_hysterectomy=True, breast_cancer_history_or_high_risk=False,
                    bmi={"value": 31, "unit": "kg/m2", "observed_at": REF})
        recs = {r["rule_id"]: r.get("branch") for r in a["recommendations"]}
        self.assertEqual(recs["GY-THM-TYPE-001"], 1)                  # œstrogène seul
        self.assertIn("GY-THM-VTE-001", recs)                         # IMC > 30 : voie transdermale
        a = self._a(systemic_hrt_current=True, total_hysterectomy=False, unscheduled_vaginal_bleeding=True,
                    systemic_hrt_months=self._m(6), months_since_hrt_change=self._m(6))
        self.assertEqual(a["alerts"], [])                             # 6 mois : encore dans le délai attendu
        a = self._a(systemic_hrt_current=True, total_hysterectomy=False, unscheduled_vaginal_bleeding=True,
                    systemic_hrt_months=self._m(7), months_since_hrt_change=self._m(7))
        self.assertEqual([x["rule_id"] for x in a["alerts"]], ["GY-THM-SAIGN-001"])


class TestEndometriosisPCOS(unittest.TestCase):
    def _q(self, n, unit):
        return {"value": n, "unit": unit, "observed_at": REF}

    def test_irregular_cycle_definition_boundaries(self):
        y, d = (lambda n: self._q(n, "years")), (lambda n: self._q(n, "days"))
        a = engine().assess(case(pcos_context=True, years_since_menarche=y(2), cycle_shortest_days=d(21),
                                 cycle_longest_days=d(45)))
        self.assertEqual(outcome(a, "GY-SOPK-CYCLE-001"), "not_met")          # bornes « <21 or >45 » non incluses
        a = engine().assess(case(pcos_context=True, years_since_menarche=y(3), cycle_shortest_days=d(21),
                                 cycle_longest_days=d(36), cycles_per_year=self._q(9, "count")))
        crit = next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-SOPK-CYCLE-001")
        self.assertEqual(crit["branch"], 2)                                    # à 3 ans : seuil de 35 jours
        a = engine().assess(case(pcos_context=True, years_since_menarche=self._q(0.5, "years"), cycle_shortest_days=d(20),
                                 cycle_longest_days=d(95)))
        self.assertEqual(outcome(a, "GY-SOPK-CYCLE-001"), "not_met")          # 1re année : normal

    def test_menarche_contradiction(self):
        a = engine().assess(case(pcos_context=True, menarche_occurred=False, years_since_menarche=self._q(2, "years")))
        self.assertIn("menarche_inconsistency", [c["type"] for c in a["contradictions"]])

    def test_pcos_never_inferred_and_adolescent_rules(self):
        base = dict(pcos_context=True, other_aetiologies_excluded=True)
        a = engine().assess(case(adolescent=False, hyperandrogenism=True, pcom_ultrasound=True, **base))
        crit = next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-SOPK-DIAG-001")
        self.assertIsInstance(crit["branch"], str)                  # critères remplis ; branche indéterminée (DO inconnue)
        a = engine().assess(case(adolescent=False, hyperandrogenism=True, ovulatory_dysfunction=False, pcom_ultrasound=True,
                                 **base))
        self.assertEqual(next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-SOPK-DIAG-001")["branch"], 1)
        a = engine().assess(case(adolescent=True, hyperandrogenism=True, amh_pcom=True, ovulatory_dysfunction=False, **base))
        self.assertEqual(outcome(a, "GY-SOPK-DIAG-001"), "not_met")
        self.assertEqual(outcome(a, "GY-SOPK-ADO-001"), "met")
        # l'âge inconnu n'empêche pas le diagnostic simplifié (HA + DO valent à tout âge)
        a = engine().assess(case(hyperandrogenism=True, ovulatory_dysfunction=True, **base))
        self.assertEqual(next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-SOPK-DIAG-001")["branch"], 0)
        # critères seuls, sans exclusion des autres étiologies : jamais conclu
        a = engine().assess(case(pcos_context=True, hyperandrogenism=True, ovulatory_dysfunction=True))
        self.assertEqual(outcome(a, "GY-SOPK-DIAG-001"), "indeterminate")
        # un FNPO au seuil ne vaut pas morphologie polykystique pour la règle diagnostique
        a = engine().assess(case(adolescent=False, hyperandrogenism=True, ovulatory_dysfunction=False, pcom_ultrasound=False,
                                 amh_pcom=False, fnpo_max=self._q(25, "count"), **base))
        self.assertEqual(outcome(a, "GY-SOPK-PCOM-001"), "met")
        self.assertEqual(outcome(a, "GY-SOPK-DIAG-001"), "not_met")

    def test_pcom_threshold_negative_witness(self):
        r = copy.deepcopy(engine().repo.by_id["GY-SOPK-PCOM-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        self.assertEqual(check_rule(r, engine().sources, engine().vd), [])
        r["criteria"]["any"][0]["value"] = 12      # FNPO ≥ 12 : seuil de 2003, absent de la source citée
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_endometriosis_pathway(self):
        a = engine().assess(case(dyschezia=True))
        self.assertIn("GY-ENDO-SUSP-001", [r["rule_id"] for r in a["recommendations"]])
        a = engine().assess(case(endometriosis_suspected=True, adolescent=True, imaging_negative_endometriosis=True))
        self.assertEqual(outcome(a, "GY-ENDO-LAP-001"), "indeterminate")      # échec du traitement non renseigné
        a = engine().assess(case(endometriosis_suspected=True, adolescent=False, empirical_treatment_inappropriate=True))
        recs = {r["rule_id"]: r.get("branch") for r in a["recommendations"]}
        self.assertEqual((recs["GY-ENDO-LAP-001"], recs["GY-ENDO-BILAN-001"]), (1, 1))
        self.assertFalse(any(r.get("blocked") for r in a["recommendations"]))
        # la scapulalgie du tableau de GEU ne déclenche pas la règle endométriose
        a = engine().assess(case(pregnant=True, pregnancy_test_positive=True, shoulder_tip_pain=True))
        self.assertNotIn("GY-ENDO-SUSP-001", [r["rule_id"] for r in a["recommendations"]])


class TestPelvicInfection(unittest.TestCase):
    def test_pregnancy_guard_and_signs(self):
        a = engine().assess(case(abdominal_or_pelvic_pain=True, cervical_motion_tenderness=True))
        self.assertEqual(outcome(a, "GY-IGH-DIAG-001"), "indeterminate")     # grossesse non écartée : donnée demandée
        a = engine().assess(case(abdominal_or_pelvic_pain=True, cervical_motion_tenderness=True, pregnant=True,
                                 pregnancy_test_positive=True, early_pregnancy_consultation=True))
        self.assertEqual(outcome(a, "GY-IGH-DIAG-001"), "not_applicable")
        self.assertIn("OB-GEU-SUSP-001", [x["rule_id"] for x in a["alerts"]])
        a = engine().assess(case(abdominal_or_pelvic_pain=True, adnexal_tenderness=True, pregnancy_test_positive=False,
                                 abnormal_vaginal_discharge=True))
        self.assertEqual(next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "GY-IGH-DIAG-001")["branch"], 0)

    def test_antibiotics_blocked_until_allergy_documented(self):
        rec = lambda a, rid: next(r for r in a["recommendations"] if r["rule_id"] == rid)   # noqa: E731
        a = engine().assess(case(igh_clinically_probable=True, microbiological_samples_taken=True))
        self.assertTrue(rec(a, "GY-IGH-ATB-001")["blocked"])
        a = engine().assess(case(igh_clinically_probable=True, microbiological_samples_taken=False,
                                 antibiotic_allergy_history=True))
        r = rec(a, "GY-IGH-ATB-001")
        self.assertNotIn("blocked", r)
        self.assertIn("precaution", r)                                  # allergie : précaution, indication maintenue
        self.assertEqual(r["branch"], 1)                                # prélèvements d'abord
        a = engine().assess(case(gyn_procedure="cesarienne"))
        self.assertTrue(rec(a, "OB-ATBP-CES-001")["blocked"])
        a = engine().assess(case(gyn_procedure="pose_diu", sti_risk=True))
        self.assertEqual(outcome(a, "GY-DIU-IST-001"), "met")
        self.assertNotIn("OB-ATBP-CES-001", [r["rule_id"] for r in a["recommendations"]])

    def test_tubo_ovarian_abscess_range(self):
        q = lambda n: {"value": n, "unit": "cm", "observed_at": REF}   # noqa: E731
        branch = lambda n: next(r for r in engine().assess(case(tubo_ovarian_abscess=True, tubo_ovarian_abscess_size_cm=q(n)))[
            "recommendations"] if r["rule_id"] == "GY-ATO-DRAIN-001")["branch"]   # noqa: E731
        self.assertEqual((branch(4.5), branch(4), branch(3.1)), (0, 1, 1))
        a = engine().assess(case(tubo_ovarian_abscess=True, tubo_ovarian_abscess_size_cm=q(3)))
        self.assertEqual(outcome(a, "GY-ATO-DRAIN-001"), "not_met")
        r = copy.deepcopy(engine().repo.by_id["GY-ATO-DRAIN-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r["criteria"]["all"][0]["value"] = 5          # 5 cm : absent de l'ancrage
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_postpartum_endometritis(self):
        t = lambda n: {"value": n, "unit": "°C", "observed_at": REF}   # noqa: E731
        base = dict(postpartum=True, pregnant=False, foul_lochia=True, uterine_tenderness=True)
        self.assertEqual(outcome(engine().assess(case(temperature_c=t(37.9), **base)), "OB-ENDOM-PP-001"), "not_met")
        self.assertEqual(outcome(engine().assess(case(temperature_c=t(38), **base)), "OB-ENDOM-PP-001"), "met")

    def test_no_dose_in_infection_rules(self):
        import re
        rules = [r for r in engine().repo.rules if r["rule_id"].startswith(("GY-IGH", "GY-ATO", "OB-ENDOM", "GY-ATBP", "OB-ATBP",
                                                                             "GY-DIU")) and r["rule_id"] != "GY-DIU-IST-RF-001"
                 and r.get("subdomain") != "contraception"]
        self.assertEqual(len(rules), 15)                                # 14 du lot IGH + traitement de l'endométrite
        for r in rules:
            for m in [r["action"]["message"]] + [b["message"] for b in r.get("action_branches", [])]:
                self.assertIsNone(re.search(r"\d\s*(mg|g\b|UI|ml/kg|mg/kg)", m), (r["rule_id"], m))


class TestLowerSTI(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_discharge_pathway_and_blocking(self):
        a = engine().assess(case(abnormal_vaginal_discharge=True, naat_same_day_available=False, cervicitis_on_speculum=True))
        self.assertTrue(self._rec(a, "GY-IST-LEUCO-TTT-001")["blocked"])     # allergie non documentée
        self.assertEqual(self._rec(a, "GY-IST-LEUCO-TTT-001")["branch"], 1)
        a = engine().assess(case(abnormal_vaginal_discharge=True, naat_same_day_available=True, antibiotic_allergy_history=False))
        r = self._rec(a, "GY-IST-LEUCO-TTT-001")
        self.assertNotIn("blocked", r)
        self.assertEqual(r["branch"], 0)
        self.assertIn("GY-IST-LEUCO-001", [x["rule_id"] for x in a["recommendations"]])

    def test_ulcer_branches(self):
        a = engine().assess(case(anogenital_ulcer=True, ulcer_recurrent_or_vesicular=False, syphilis_treated_last_3_months=False,
                                 antibiotic_allergy_history=False))
        self.assertEqual(self._rec(a, "GY-IST-ULC-TTT-001")["branch"], 2)
        a = engine().assess(case(anogenital_ulcer=True, ulcer_recurrent_or_vesicular=True, syphilis_treated_last_3_months=False,
                                 antibiotic_allergy_history=False))
        self.assertEqual(self._rec(a, "GY-IST-ULC-TTT-001")["branch"], 0)

    def test_lower_abdominal_pain_referral_alert(self):
        a = engine().assess(case(sexually_active=True, abdominal_or_pelvic_pain=True, missed_or_overdue_period=True))
        self.assertIn("GY-IST-DAB-ORIENT-001", [x["rule_id"] for x in a["alerts"]])

    def test_iud_sti_risk_factors(self):
        y = lambda n: {"value": n, "unit": "years", "observed_at": REF}   # noqa: E731
        rf = dict(recent_partner_lt_3_months=False, multiple_partners_last_year=False, sti_history=False, unprotected_sex=False)
        self.assertEqual(outcome(engine().assess(case(gyn_procedure="pose_diu", age_years=y(24), **rf)), "GY-DIU-IST-RF-001"), "met")
        self.assertEqual(outcome(engine().assess(case(gyn_procedure="pose_diu", age_years=y(25), **rf)), "GY-DIU-IST-RF-001"),
                         "not_met")
        r = copy.deepcopy(engine().repo.by_id["GY-DIU-IST-RF-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r["criteria"]["any"][0]["value"] = 26
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_no_dose_in_sti_rules(self):
        import re
        rules = [r for r in engine().repo.rules if r["rule_id"].startswith(("GY-IST", "GY-DIU-IST-RF"))]
        self.assertEqual(len(rules), 8)
        for r in rules:
            for m in [r["action"]["message"]] + [b["message"] for b in r.get("action_branches", [])]:
                self.assertIsNone(re.search(r"\d\s*(mg|g\b|UI|ml/kg|mg/kg)", m), (r["rule_id"], m))


class TestEndometriosisTreatment(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_first_line_blocked_until_contraindication_documented(self):
        base = dict(endometriosis_suspected=True, adolescent=False, endometriosis_associated_pain=True)
        self.assertTrue(self._rec(engine().assess(case(**base)), "GY-ENDO-TTT-001")["blocked"])
        r = self._rec(engine().assess(case(hormonal_treatment_contraindication=True, **base)), "GY-ENDO-TTT-001")
        self.assertNotIn("blocked", r)
        self.assertIn("precaution", r)

    def test_second_line_and_refractory(self):
        base = dict(endometriosis_confirmed=True, adolescent=False, endometriosis_associated_pain=True,
                    hormonal_treatment_contraindication=False, first_line_hormonal_failed=True)
        a = engine().assess(case(pain_refractory_medical_surgical=False, **base))
        self.assertEqual(self._rec(a, "GY-ENDO-TTT-L2-001")["branch"], 1)
        a = engine().assess(case(pain_refractory_medical_surgical=True, **base))
        self.assertEqual(self._rec(a, "GY-ENDO-TTT-L2-001")["branch"], 0)

    def test_adolescent_pathway_separate_from_adult(self):
        a = engine().assess(case(adolescent=True, endometriosis_suspected=True, endometriosis_associated_pain=True,
                                 hormonal_treatment_contraindication=False))
        ids = [r["rule_id"] for r in a["recommendations"]]
        self.assertIn("GY-ENDO-ADO-TTT-001", ids)
        self.assertNotIn("GY-ENDO-TTT-001", ids)
        self.assertEqual(outcome(a, "GY-ENDO-TTT-001"), "not_applicable")
        a = engine().assess(case(adolescent=True, endometriosis_suspected=True, first_line_hormonal_failed=True))
        self.assertEqual(outcome(a, "GY-ENDO-ADO-L2-001"), "indeterminate")   # confirmation cœlioscopique non renseignée

    def test_deep_endometriosis_referral(self):
        a = engine().assess(case(deep_endometriosis=True))
        self.assertIn("GY-ENDO-PROF-001", [r["rule_id"] for r in a["recommendations"]])

    def test_no_dose_in_endometriosis_treatment_rules(self):
        import re
        rules = [r for r in engine().repo.rules if r["rule_id"] in (
            "GY-ENDO-TTT-001", "GY-ENDO-TTT-L2-001", "GY-ENDO-CHIR-001", "GY-ENDO-PROF-001", "GY-ENDO-HYST-001",
            "GY-ENDO-ADO-TTT-001", "GY-ENDO-ADO-L2-001")]
        self.assertEqual(len(rules), 7)
        for r in rules:
            for m in [r["action"]["message"]] + [b["message"] for b in r.get("action_branches", [])]:
                self.assertIsNone(re.search(r"\d\s*(mg|µg|g\b|UI|mg/j)", m), (r["rule_id"], m))


class TestPregestationalDiabetes(unittest.TestCase):
    def _q(self, n, unit):
        return {"value": n, "unit": unit, "observed_at": REF}

    def test_preconception_target_boundaries_and_witness(self):
        base = dict(preconception_context=True, diabetes_pregestational_type="type_1")
        self.assertEqual(outcome(engine().assess(case(hba1c=self._q(6.5, "%"), **base)), "OB-DPG-PRECONC-OBJ-001"), "met")
        self.assertEqual(outcome(engine().assess(case(hba1c=self._q(6.4, "%"), cgm_tir_70_180_percent=self._q(70, "%"), **base)),
                         "OB-DPG-PRECONC-OBJ-001"), "not_met")
        r = copy.deepcopy(engine().repo.by_id["OB-DPG-PRECONC-OBJ-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r["criteria"]["any"][0]["value"] = 7      # 7 % : absent de l'ancrage
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_pregnancy_targets_by_type_and_units(self):
        base = dict(pregnant=True, plasma_glucose_fasting=self._q(5.2, "mmol/L"), plasma_glucose_2h_postprandial=self._q(1.1, "g/L"),
                    hba1c=self._q(5.8, "%"), cgm_tir_63_140_percent=self._q(80, "%"))
        self.assertEqual(outcome(engine().assess(case(diabetes_pregestational_type="type_1", **base)), "OB-DPG-GROSS-OBJ-001"),
                         "not_met")
        self.assertEqual(outcome(engine().assess(case(diabetes_pregestational_type="type_2", **base)), "OB-DPG-GROSS-OBJ-001"),
                         "met")                                         # type 2 : cible > 90 %

    def test_ketoacidosis_alert_and_teratogens(self):
        a = engine().assess(case(pregnant=True, diabetes_pregestational_type="type_1", blood_glucose_current=self._q(11, "mmol/L")))
        self.assertIn("OB-DPG-CETO-001", [x["rule_id"] for x in a["alerts"]])
        a = engine().assess(case(preconception_context=True, diabetes_pregestational_type="type_2", statin_current=True))
        self.assertIn("OB-DPG-PRECONC-TERATO-001", [x["rule_id"] for x in a["alerts"]])

    def test_end_of_pregnancy_and_not_applicable_without_diabetes(self):
        a = engine().assess(case(pregnant=True, diabetes_pregestational_type="type_1", ga_days="37+1",
                                 efw_g=self._q(4600, "g")))
        recs = {r["rule_id"]: r.get("branch") for r in a["recommendations"]}
        self.assertEqual(recs["OB-DPG-NAISS-001"], 0)
        self.assertIn("OB-DPG-MACRO-001", recs)
        a = engine().assess(case(pregnant=True, sbp=150, dbp=95))
        self.assertEqual(outcome(a, "OB-DPG-PA-001"), "not_applicable")   # type de diabète non saisi : rien d'imposé
        a = engine().assess(case(preconception_context=True, pregnant=True, diabetes_pregestational_type="type_1"))
        self.assertIn("preconception_vs_pregnancy", [c["type"] for c in a["contradictions"]])

    def test_no_dose_in_diabetes_rules(self):
        import re
        rules = [r for r in engine().repo.rules if r["rule_id"].startswith("OB-DPG")]
        self.assertEqual(len(rules), 11)
        for r in rules:
            for m in [r["action"]["message"]] + [b["message"] for b in r.get("action_branches", [])]:
                self.assertIsNone(re.search(r"\d\s*(mg|µg|UI|U/kg)\b", m), (r["rule_id"], m))


class TestFetalGrowth(unittest.TestCase):
    def _p(self, n):
        return {"value": n, "unit": "percentile", "observed_at": REF}

    def test_sga_definitions_and_fgr_evocation(self):
        a = engine().assess(case(pregnant=True, efw_percentile=self._p(10)))
        self.assertEqual(outcome(a, "OB-RCIU-PAG-001"), "not_met")
        a = engine().assess(case(pregnant=True, efw_percentile=self._p(2), growth_arrest_or_decline=True))
        self.assertEqual(next(r for r in a["diagnostic_criteria_met"] if r["rule_id"] == "OB-RCIU-PAG-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, ac_percentile=self._p(8)))
        self.assertEqual(outcome(a, "OB-RCIU-BILAN-001"), "met")          # PA à défaut d'EPF

    def test_urgent_alert_and_delivery_branches(self):
        a = engine().assess(case(pregnant=True, efw_percentile=self._p(2), umbilical_artery_doppler="reverse_flow"))
        self.assertIn("OB-RCIU-URG-001", [x["rule_id"] for x in a["alerts"]])
        rec = lambda a: next(r for r in a["recommendations"] if r["rule_id"] == "OB-RCIU-NAISS-001")["branch"]   # noqa: E731
        self.assertEqual(rec(engine().assess(case(pregnant=True, fgr_diagnosed=True, ga_days="31+6"))), 0)
        self.assertEqual(rec(engine().assess(case(pregnant=True, fgr_diagnosed=True, ga_days="34+0",
                                                  umbilical_aredf_persistent=True))), 1)
        self.assertEqual(rec(engine().assess(case(pregnant=True, fgr_diagnosed=True, ga_days="33+0"))), 2)

    def test_medication_rules_blocked_until_checked(self):
        a = engine().assess(case(pregnant=True, fgr_diagnosed=True, extraction_considered_before_34=True))
        self.assertTrue(next(r for r in a["recommendations"] if r["rule_id"] == "OB-RCIU-CORT-001")["blocked"])
        a = engine().assess(case(pregnant=True, ga_days="12+0", prior_pe_lt34_or_fgr_lt5_vascular=True))
        r = next(r for r in a["recommendations"] if r["rule_id"] == "OB-RCIU-ASP-001")
        self.assertTrue(r["blocked"])
        self.assertEqual(r["branch"], 0)

    def test_thousands_separator_anchor_and_witness(self):
        from hawaemd_rag.engine.rules import number_forms
        self.assertIn("1 500", number_forms(1500))
        r = copy.deepcopy(engine().repo.by_id["OB-RCIU-URG-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        self.assertEqual(check_rule(r, engine().sources, engine().vd), [])
        r["criteria"]["any"][3]["value"] = 1600   # 1 600 g : absent de l'ancrage « < 1 500 g »
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))

    def test_no_dose_in_fgr_rules(self):
        import re
        rules = [r for r in engine().repo.rules if r["rule_id"].startswith("OB-RCIU")]
        self.assertEqual(len(rules), 10)
        for r in rules:
            for m in [r["action"]["message"]] + [b["message"] for b in r.get("action_branches", [])]:
                self.assertIsNone(re.search(r"\d\s*(mg|µg|UI)\b", m), (r["rule_id"], m))


class TestCitedDosing(unittest.TestCase):
    def _entry(self, dose_id):
        e = copy.deepcopy(next(x for x in engine().dosing.entries if x["dose_id"] == dose_id))
        for k in [k for k in e if k.startswith("_")]:
            e.pop(k)
        return e

    def _errs(self, e):
        from hawaemd_rag.engine.dosing import check_entry
        return check_entry(e, engine().sources, engine().vd, set(engine().repo.by_id))

    def test_registry_loads_without_touching_signed_rules(self):
        self.assertEqual(engine().dosing.rejected, [])
        self.assertGreaterEqual(len(engine().dosing.entries), 20)
        signed = [r for r in engine().repo.rules if r["status"] == "validated"]   # signées : empreinte toujours valable
        self.assertTrue(signed and all(r["_effective_status"] == "validated" for r in signed))

    def test_negative_witnesses(self):
        e = self._entry("DOSE-IGH-EXT-001")
        self.assertEqual(self._errs(e), [])
        bad = dict(e, quote=e["quote"].replace("ceftriaxone 1 g", "ceftriaxone 2 g"))      # dose altérée
        self.assertTrue(any("introuvable" in x for x in self._errs(bad)))
        bad = dict(e, quote="la ceftriaxone")                                                # aucune posologie chiffrée
        self.assertTrue(any("aucune posologie" in x for x in self._errs(bad)))
        bad = dict(e, when={"var": "age_years", "op": ">=", "value": 18})                    # seuil dans when : refusé
        self.assertTrue(any("non autorisé" in x for x in self._errs(bad)))
        bad = dict(e, rule_ids=["GY-INCONNUE-001"])
        self.assertTrue(any("inconnue" in x for x in self._errs(bad)))
        bad = dict(e, caveats=[{"source_ref": "CNGOF-SPILF-IGH-2018-T1", "quote": "poids < 90 kg"}])
        self.assertTrue(any("introuvable" in x for x in self._errs(bad)))

    def test_withheld_until_contraindications_documented(self):
        a = engine().assess(case(igh_clinically_probable=True))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "GY-IGH-ATB-001")
        self.assertTrue(r["blocked"])
        self.assertNotIn("cited_dosing", r)
        self.assertGreater(r["cited_dosing_withheld"]["count"], 0)
        a = engine().assess(case(igh_clinically_probable=True, antibiotic_allergy_history=False, igh_treated_outpatient=True))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "GY-IGH-ATB-001")
        ids = [d["dose_id"] for d in r["cited_dosing"]]
        self.assertIn("DOSE-IGH-EXT-001", ids)
        self.assertNotIn("DOSE-IGH-HOSP-001", ids)                     # condition fausse : masquée
        self.assertNotIn("DOSE-IGH-ALT-EXT-001", ids)                  # pas d'allergie : alternatives non affichées
        d = next(d for d in r["cited_dosing"] if d["dose_id"] == "DOSE-IGH-EXT-001")
        self.assertEqual(d["source"]["ref"], "CNGOF-SPILF-IGH-2018-S023")
        self.assertIn("1 g", d["quote"])

    def test_dose_checks_apply_even_on_non_medication_rule(self):
        q = {"value": 5, "unit": "cm", "observed_at": REF}
        a = engine().assess(case(tubo_ovarian_abscess=True, tubo_ovarian_abscess_size_cm=q))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "GY-ATO-DRAIN-001")
        self.assertNotIn("blocked", r)                                  # règle de drainage, non médicamenteuse
        self.assertNotIn("cited_dosing", r)                             # mais antibiotiques retenus : allergie inconnue
        self.assertIn("antibiotic_allergy_history", r["cited_dosing_withheld"]["reason"])
        a = engine().assess(case(tubo_ovarian_abscess=True, tubo_ovarian_abscess_size_cm=q, antibiotic_allergy_history=False))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "GY-ATO-DRAIN-001")
        self.assertIn("DOSE-IGH-COMPL-001", [d["dose_id"] for d in r["cited_dosing"]])

    def test_postpartum_endometritis_treatment_and_doses(self):
        base = dict(postpartum=True, pregnant=False, postpartum_endometritis=True)
        r = next(x for x in engine().assess(case(**base))["recommendations"] if x["rule_id"] == "OB-ENDOM-PP-TTT-001")
        self.assertTrue(r["blocked"])                                   # allergie non documentée
        a = engine().assess(case(antibiotic_allergy_history=False, severe_penicillin_allergy=False, **base))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "OB-ENDOM-PP-TTT-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (1, ["DOSE-ENDOM-PP-001"]))
        a = engine().assess(case(antibiotic_allergy_history=True, severe_penicillin_allergy=True, **base))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "OB-ENDOM-PP-TTT-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (0, ["DOSE-ENDOM-PP-ALL-001"]))
        self.assertIn("600 mg x 4/j", r["cited_dosing"][0]["quote"])

    def test_validator_rejects_tampered_quote_at_assessment(self):
        from hawaemd_rag.engine.validator import IndependentValidator
        v = IndependentValidator(engine().sources)
        dose = {"dose_id": "X", "quote": "la ceftriaxone 3 g", "caveats": [], "validation_status": "validated",
                "source": {"ref": "CNGOF-SPILF-IGH-2018-S023"}}
        self.assertEqual(v.validate_dosing([dose])["verdict"], "rejected")

    def test_strict_mode_hides_unsigned_dosing(self):
        e = ClinicalEngine(_C["ckb"] if "ckb" in _C else ClinicalKB.load(CLINICAL), include_pending=False)
        unsigned = [d for d in e.dosing.entries if d["_effective_status"] != "validated"]
        a = e.assess(case(igh_clinically_probable=True, antibiotic_allergy_history=False, igh_treated_outpatient=True))
        r = next(x for x in a["recommendations"] if x["rule_id"] == "GY-IGH-ATB-001")
        shown = {d["dose_id"] for d in r.get("cited_dosing", [])}
        self.assertFalse(shown & {d["dose_id"] for d in unsigned})


class TestPregnancyUTI(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_screening_branches(self):
        a = engine().assess(case(pregnant=True, ga_days="20+0", diabetes_pregestational_type="type_1"))
        self.assertEqual(self._rec(a, "OB-IU-DEP-001")["branch"], 0)     # diabète antérieur : ECBU
        a = engine().assess(case(pregnant=True, ga_days="20+0", known_uropathy=False, diabetes_any=False,
                                 recurrent_cystitis_history=False))
        self.assertEqual(self._rec(a, "OB-IU-DEP-001")["branch"], 1)

    def test_colonisation_vs_cystitis_vs_pyelonephritis(self):
        base = dict(pregnant=True, antibiotic_allergy_history=False)
        a = engine().assess(case(bacteriuria_significant=True, urinary_symptoms=False, pyelonephritis_suspected=False, **base))
        r = self._rec(a, "OB-IU-COLO-001")
        self.assertEqual([d["dose_id"] for d in r["cited_dosing"]], ["DOSE-IU-COLO-001"])
        a = engine().assess(case(cystitis_suspected=True, pyelonephritis_suspected=True, **base))
        self.assertEqual(outcome(a, "OB-IU-CYST-001"), "not_met")
        self.assertEqual(outcome(a, "OB-IU-PNA-001"), "met")

    def test_pyelonephritis_severity_and_allergy_branches(self):
        base = dict(pregnant=True, pyelonephritis_suspected=True, antibiotic_allergy_history=True)
        a = engine().assess(case(qsofa_score={"value": 2, "unit": "points", "observed_at": REF}, **base))
        self.assertEqual(self._rec(a, "OB-IU-PNA-001")["branch"], 0)
        a = engine().assess(case(qsofa_score={"value": 1, "unit": "points", "observed_at": REF}, septic_shock=False,
                                 betalactam_allergy=True, **base))
        r = self._rec(a, "OB-IU-PNA-001")
        self.assertEqual(r["branch"], 1)
        self.assertIn("precaution", r)                                  # allergie notée : précaution, pas de blocage

    def test_gbs_any_titre(self):
        a = engine().assess(case(pregnant=True, urine_culture_gbs=True, bacteriuria_significant=False,
                                 antibiotic_allergy_history=False))
        self.assertEqual(self._rec(a, "OB-IU-SGB-001")["branch"], 1)


class TestSyphilisHBV(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def _doses(self, a, rid):
        return [d["dose_id"] for d in self._rec(a, rid).get("cited_dosing", [])]

    def test_screening_until_both_results(self):
        a = engine().assess(case(pregnant=True, ga_days="10+0", hbsag_positive=False))
        self.assertEqual(outcome(a, "OB-SYPH-VHB-DEP-001"), "met")
        a = engine().assess(case(pregnant=True, ga_days="10+0", hbsag_positive=False, syphilis_serology_positive=False))
        self.assertEqual(outcome(a, "OB-SYPH-VHB-DEP-001"), "not_met")

    def test_syphilis_blocked_until_penicillin_allergy_documented(self):
        base = dict(pregnant=True, syphilis_serology_positive=True, syphilis_previously_adequately_treated=False,
                    syphilis_stage="precoce")
        a = engine().assess(case(**base))
        r = self._rec(a, "OB-SYPH-TTT-001")
        self.assertTrue(r.get("blocked"))
        self.assertEqual(self._doses(a, "OB-SYPH-TTT-001"), [])                 # doses masquées tant que suspendue

    def test_syphilis_stage_doses(self):
        base = dict(pregnant=True, syphilis_serology_positive=True, syphilis_previously_adequately_treated=False,
                    penicillin_allergy=False)
        a = engine().assess(case(syphilis_stage="precoce", **base))
        self.assertEqual(self._rec(a, "OB-SYPH-TTT-001")["branch"], 1)
        self.assertEqual(self._doses(a, "OB-SYPH-TTT-001"), ["DOSE-SYPH-GR-PRECOCE-001", "DOSE-SYPH-GR-PRECOCE-2-001"])
        a = engine().assess(case(syphilis_stage="inconnu", **base))
        self.assertEqual(self._rec(a, "OB-SYPH-TTT-001")["branch"], 2)
        self.assertEqual(self._doses(a, "OB-SYPH-TTT-001"), ["DOSE-SYPH-GR-TARDIVE-001"])

    def test_penicillin_allergy_desensitization_and_alternatives(self):
        a = engine().assess(case(pregnant=True, syphilis_serology_positive=True, syphilis_previously_adequately_treated=False,
                                 penicillin_allergy=True, syphilis_stage="tardive"))
        r = self._rec(a, "OB-SYPH-TTT-001")
        self.assertEqual(r["branch"], 0)
        self.assertIn("precaution", r)
        doses = {d["dose_id"]: d for d in r["cited_dosing"]}
        self.assertEqual(sorted(doses), ["DOSE-SYPH-GR-ALT-TARDIVE-001", "DOSE-SYPH-GR-TARDIVE-001"])
        self.assertIn("precaution", doses["DOSE-SYPH-GR-TARDIVE-001"])        # pénicilline après désensibilisation

    def test_previously_treated_not_retreated(self):
        a = engine().assess(case(pregnant=True, syphilis_serology_positive=True, syphilis_previously_adequately_treated=True))
        self.assertEqual(outcome(a, "OB-SYPH-TTT-001"), "not_met")

    def test_newborn_branches(self):
        base = dict(pregnant=False, postpartum=True, syphilis_serology_positive=True)
        a = engine().assess(case(maternal_syphilis_treatment_adequate=False, **base))
        self.assertEqual(self._rec(a, "OB-SYPH-NN-001")["branch"], 0)
        a = engine().assess(case(maternal_syphilis_treatment_adequate=True, newborn_congenital_syphilis_confirmed=False, **base))
        self.assertEqual(self._rec(a, "OB-SYPH-NN-001")["branch"], 1)
        self.assertEqual(self._doses(a, "OB-SYPH-NN-001"), ["DOSE-SYPH-NN-001"])

    def test_hbv_dna_threshold_and_hbeag_fallback(self):
        def br(**kw):
            return self._rec(engine().assess(case(pregnant=True, hbsag_positive=True, **kw)), "OB-VHB-PROPH-001")["branch"]
        U = lambda v: {"value": v, "unit": "log10 UI/mL", "observed_at": REF}
        self.assertEqual(br(hbv_dna_log10=U(5.3)), 0)                         # seuil inclus (« ≥ 5.3 »)
        self.assertEqual(br(hbv_dna_log10=U(5.2)), 1)
        self.assertEqual(br(), 2)
        self.assertEqual(br(hbeag_positive=True), 3)
        self.assertEqual(br(hbeag_positive=False), 4)


class TestPretermLabour(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def _doses(self, r):
        return [d["dose_id"] for d in r.get("cited_dosing", [])]

    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def test_diagnosis_branches(self):
        def br(ga, **kw):
            a = engine().assess(case(pregnant=True, ga_days=ga, preterm_labour_status="suspecte", pprom=False, **kw))
            return self._rec(a, "OB-MAP-DIAG-001")["branch"]
        self.assertEqual(br("29+6"), 0)                                        # jusqu'à 29+6 : traitement d'emblée
        self.assertEqual(br("30+0", cervical_length_mm=self._u(15, "mm")), 1)  # « 15 mm or less » : inclus
        self.assertEqual(br("30+0", cervical_length_mm=self._u(15.5, "mm")), 2)
        self.assertEqual(br("31+0", fetal_fibronectin_ng_ml=self._u(51, "ng/mL")), 3)
        self.assertEqual(br("31+0", fetal_fibronectin_ng_ml=self._u(50, "ng/mL")), 4)
        self.assertEqual(br("31+0"), 5)

    def test_tocolysis_blocked_then_branches(self):
        base = dict(pregnant=True, pprom=False)
        a = engine().assess(case(ga_days="30+0", preterm_labour_status="diagnostique", **base))
        self.assertTrue(self._rec(a, "OB-MAP-TOCO-001").get("blocked"))
        a = engine().assess(case(ga_days="25+6", preterm_labour_status="suspecte", nifedipine_contraindicated=False, **base))
        self.assertEqual(self._rec(a, "OB-MAP-TOCO-001")["branch"], 2)
        a = engine().assess(case(ga_days="25+6", preterm_labour_status="diagnostique", nifedipine_contraindicated=False,
                                 **base))
        self.assertTrue(str(self._rec(a, "OB-MAP-TOCO-001")["branch"]).startswith("aucune variante"))   # 1.8.2 : suspecté
        a = engine().assess(case(ga_days="33+6", preterm_labour_status="suspecte", nifedipine_contraindicated=True, **base))
        r = self._rec(a, "OB-MAP-TOCO-001")
        self.assertEqual(r["branch"], 0)
        self.assertIn("precaution", r)
        a = engine().assess(case(ga_days="34+0", preterm_labour_status="suspecte", nifedipine_contraindicated=False, **base))
        self.assertEqual(outcome(a, "OB-MAP-TOCO-001"), "not_met")

    def test_corticosteroid_windows_and_repeat(self):
        def br(ga):
            a = engine().assess(case(pregnant=True, ga_days=ga, pprom=True, antenatal_corticosteroids_given=False,
                                     antenatal_treatment_contraindication=False))
            return self._rec(a, "OB-MAP-CORT-001")["branch"]
        self.assertEqual((br("22+0"), br("24+0"), br("33+6"), br("35+6")), (2, 0, 0, 1))
        a = engine().assess(case(pregnant=True, ga_days="36+0", pprom=True, antenatal_corticosteroids_given=False))
        self.assertEqual(outcome(a, "OB-MAP-CORT-001"), "not_met")
        rep = dict(pregnant=True, antenatal_corticosteroids_given=True, birth_within_48h_very_high_risk=True,
                   corticosteroid_courses_count=self._u(1, "cures"), antenatal_treatment_contraindication=False)
        a = engine().assess(case(ga_days="30+0", days_since_last_corticosteroid_course=self._u(7, "days"), **rep))
        self.assertEqual(outcome(a, "OB-MAP-CORT-REP-001"), "not_met")              # « more than 7 days » : 7 exclu
        a = engine().assess(case(ga_days="30+0", days_since_last_corticosteroid_course=self._u(8, "days"), **rep))
        self.assertEqual(outcome(a, "OB-MAP-CORT-REP-001"), "met")

    def test_magnesium_dose_with_caveats(self):
        a = engine().assess(case(pregnant=True, ga_days="27+0", preterm_labour_status="etabli",
                                 antenatal_treatment_contraindication=False))
        r = self._rec(a, "OB-MAP-MGSO4-001")
        self.assertEqual(r["branch"], 0)
        self.assertEqual(self._doses(r), ["DOSE-MAP-MGSO4-001"])
        self.assertEqual(len(r["cited_dosing"][0]["caveats"]), 2)
        a = engine().assess(case(pregnant=True, ga_days="23+3", planned_preterm_birth_within_24h=True,
                                 antenatal_treatment_contraindication=False))
        self.assertEqual(self._rec(a, "OB-MAP-MGSO4-001")["branch"], 2)

    def test_pprom_antibiotics(self):
        base = dict(pregnant=True, pprom=True, antibiotic_allergy_history=False)
        a = engine().assess(case(erythromycin_contraindicated=False, **base))
        r = self._rec(a, "OB-RPM-ATB-001")
        self.assertEqual((r["branch"], self._doses(r)), (1, ["DOSE-RPM-ERY-001"]))
        a = engine().assess(case(erythromycin_contraindicated=True, **base))
        r = self._rec(a, "OB-RPM-ATB-001")
        self.assertEqual((r["branch"], self._doses(r)), (0, []))                 # pas de dose d'érythromycine

    def test_emergency_cerclage_contraindications(self):
        a = engine().assess(case(pregnant=True, ga_days="22+0", dilated_cervix_exposed_membranes=True,
                                 uterine_contractions=True))
        self.assertEqual(self._rec(a, "OB-MAP-CERCL-URG-001")["branch"], 0)

    def test_prevention_window(self):
        base = dict(pregnant=True, previous_spontaneous_preterm_birth_or_loss=True, cervical_length_mm=self._u(20, "mm"))
        a = engine().assess(case(ga_days="24+0", **base))
        self.assertEqual(self._rec(a, "OB-MAP-PREV-001")["branch"], 0)
        a = engine().assess(case(ga_days="24+1", **base))
        self.assertEqual(outcome(a, "OB-MAP-PREV-001"), "not_applicable")


class TestThyroidPregnancy(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    @staticmethod
    def _tsh(v):
        return {"value": v, "unit": "mU/L", "observed_at": REF}

    def _br(self, rid, **kw):
        return self._rec(engine().assess(case(pregnant=True, **kw)), rid)["branch"]

    def test_hypothyroidism_thresholds(self):
        f = dict(thyroid_status="hypothyroidie_franche", levothyroxine_treatment=False)
        self.assertEqual(self._br("OB-THY-HYPO-001", tsh_mu_l=self._tsh(6), **f), 0)          # « equal or above 6 »
        self.assertEqual(self._br("OB-THY-HYPO-001", tsh_mu_l=self._tsh(5.9), **f), 1)
        s = dict(thyroid_status="hypothyroidie_infraclinique", levothyroxine_treatment=False)
        self.assertEqual(self._br("OB-THY-HYPO-001", tsh_mu_l=self._tsh(10.1), **s), 2)
        self.assertEqual(self._br("OB-THY-HYPO-001", tsh_mu_l=self._tsh(10), thyroid_dx_first_trimester=True, **s), 3)
        self.assertEqual(self._br("OB-THY-HYPO-001", tsh_mu_l=self._tsh(10), thyroid_dx_first_trimester=False, **s), 4)
        self.assertEqual(self._br("OB-THY-HYPO-001", thyroid_status="hypothyroxinemie_isolee", levothyroxine_treatment=False),
                         5)

    def test_levothyroxine_target_and_postpartum(self):
        self.assertEqual(self._br("OB-THY-LT4-SUIVI-001", levothyroxine_treatment=True, tsh_mu_l=self._tsh(2.5)), 1)
        self.assertEqual(self._br("OB-THY-LT4-SUIVI-001", levothyroxine_treatment=True, tsh_mu_l=self._tsh(2.4)), 2)
        a = engine().assess(case(pregnant=False, postpartum=True, levothyroxine_treatment=True))
        self.assertEqual(self._rec(a, "OB-THY-LT4-SUIVI-001")["branch"], 0)

    def test_hyperthyroidism_branches_and_ptu_ratio(self):
        self.assertEqual(self._br("OB-THY-HYPER-001", thyroid_status="hyperthyroidie_infraclinique",
                                  tsh_mu_l=self._tsh(0.05)), 0)
        self.assertEqual(self._br("OB-THY-HYPER-001", thyroid_status="hyperthyroidie_franche",
                                  hyperthyroidism_cause="thyrotoxicose_gestationnelle_transitoire"), 1)
        a = engine().assess(case(pregnant=True, ga_days="10+0", thyroid_status="hyperthyroidie_franche",
                                 hyperthyroidism_cause="basedow", antithyroid_drug="methimazole"))
        r = self._rec(a, "OB-THY-HYPER-001")
        self.assertEqual(r["branch"], 2)
        self.assertEqual([d["dose_id"] for d in r["cited_dosing"]], ["DOSE-THY-PTU-001"])
        self.assertEqual(self._br("OB-THY-HYPER-001", ga_days="16+0", thyroid_status="hyperthyroidie_franche",
                                  hyperthyroidism_cause="nodule_autonome"), 3)

    def test_graves_trab(self):
        g = dict(graves_history=True, antithyroid_drug="aucun")
        self.assertEqual(self._br("OB-THY-BASEDOW-001", trab_x_uln={"value": 3.1, "unit": "x LSN", "observed_at": REF}, **g), 1)
        self.assertEqual(self._br("OB-THY-BASEDOW-001", trab_x_uln={"value": 2.9, "unit": "x LSN", "observed_at": REF}, **g), 2)
        self.assertEqual(self._br("OB-THY-BASEDOW-001", **g), 3)

    def test_euthyroid_antibodies_no_treatment_and_hyperemesis(self):
        a = engine().assess(case(pregnant=True, thyroid_antibodies_positive=True, thyroid_status="euthyroidie"))
        self.assertEqual(outcome(a, "OB-THY-AC-001"), "met")
        a = engine().assess(case(pregnant=True, hyperemesis=True, hyperthyroid_clinical_signs=False))
        self.assertEqual(outcome(a, "OB-THY-HEG-001"), "met")

    def test_tsh_anchor_negative_witness(self):
        r = copy.deepcopy(engine().repo.by_id["OB-THY-HYPO-001"])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        self.assertEqual(check_rule(r, engine().sources, engine().vd), [])
        r["action_branches"][0]["when"]["all"][1]["value"] = 7      # 7 mU/L : absent de l'ancrage « above 6 mU/L »
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r, engine().sources, engine().vd)))


class TestInductionOfLabour(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def _br(self, rid, **kw):
        return self._rec(engine().assess(case(pregnant=True, **kw)), rid)["branch"]

    def test_term_windows(self):
        u = dict(uncomplicated_pregnancy=True)
        self.assertEqual(self._br("OB-DECL-TERME-001", ga_days="40+6", **u), 0)
        self.assertEqual(self._br("OB-DECL-TERME-001", ga_days="41+0", **u), 1)      # « from 41+0 weeks » : inclus
        self.assertEqual(self._br("OB-DECL-TERME-001", ga_days="42+0", **u), 2)
        a = engine().assess(case(pregnant=True, ga_days="38+6", **u))
        self.assertEqual(outcome(a, "OB-DECL-TERME-001"), "not_met")

    def test_prom_term_and_preterm_gbs(self):
        self.assertEqual(self._br("OB-DECL-RPM-TERME-001", ga_days="37+0", prelabour_rom_term=True,
                                  gbs_positive_pregnancy=True), 0)
        self.assertEqual(self._br("OB-DECL-RPM-TERME-001", ga_days="40+0", prelabour_rom_term=True,
                                  gbs_positive_pregnancy=False), 1)
        self.assertEqual(self._br("OB-DECL-RPM-PRET-001", ga_days="33+6", pprom=True), 0)
        self.assertEqual(self._br("OB-DECL-RPM-PRET-001", ga_days="34+0", pprom=True, gbs_positive_pregnancy=True), 1)
        self.assertEqual(self._br("OB-DECL-RPM-PRET-001", ga_days="35+0", pprom=True, gbs_positive_pregnancy=False), 2)

    def test_method_by_bishop_and_scar(self):
        pts = lambda v: {"value": v, "unit": "points", "observed_at": REF}
        base = dict(induction_planned=True)
        a = engine().assess(case(pregnant=True, bishop_score=pts(6), **base))
        self.assertTrue(self._rec(a, "OB-DECL-METH-001").get("blocked"))          # césarienne non documentée
        a = engine().assess(case(pregnant=True, bishop_score=pts(6), previous_caesarean=False, **base))
        r = self._rec(a, "OB-DECL-METH-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (1, ["DOSE-DECL-MISO-001"]))
        self.assertEqual(self._br("OB-DECL-METH-001", bishop_score=pts(7), previous_caesarean=False, **base), 2)
        a = engine().assess(case(pregnant=True, bishop_score=pts(3), previous_caesarean=True, **base))
        r = self._rec(a, "OB-DECL-METH-001")
        self.assertEqual(r["branch"], 0)
        self.assertEqual(r.get("cited_dosing", []), [])                           # pas de prostaglandine sur utérus cicatriciel

    def test_contraindication_alert(self):
        a = engine().assess(case(pregnant=True, induction_planned=True, fgr_diagnosed=True, fetal_compromise=True))
        self.assertEqual(outcome(a, "OB-DECL-CI-001"), "met")

    def test_fetal_death_branches_and_dose(self):
        base = dict(stillbirth_current=True)
        self.assertEqual(self._br("OB-DECL-MFIU-001", membranes_ruptured=True, previous_caesarean=False, **base), 0)
        a = engine().assess(case(pregnant=True, membranes_ruptured=False, intrauterine_infection_signs=False,
                                 vaginal_bleeding=False, previous_caesarean=False, **base))
        r = self._rec(a, "OB-DECL-MFIU-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (2, ["DOSE-DECL-MFIU-001"]))


class TestFetalDeath(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def _doses(self, r):
        return [d["dose_id"] for d in r.get("cited_dosing", [])]

    def test_delivery_branches_and_misoprostol_by_scar(self):
        base = dict(pregnant=True, stillbirth_current=True, placental_abruption=False, hdp_diagnosis=False,
                    maternal_sepsis=False, maternal_vital_risk=False)
        a = engine().assess(case(**base))
        self.assertTrue(self._rec(a, "OB-MFIU-ACC-001").get("blocked"))         # utérus cicatriciel non documenté
        a = engine().assess(case(previous_caesarean=False, **base))
        r = self._rec(a, "OB-MFIU-ACC-001")
        self.assertEqual((r["branch"], self._doses(r)), (2, ["DOSE-MFIU-MIFE-001", "DOSE-MFIU-MISO-001"]))
        a = engine().assess(case(previous_caesarean=True, **base))
        r = self._rec(a, "OB-MFIU-ACC-001")
        self.assertEqual((r["branch"], self._doses(r)), (1, ["DOSE-MFIU-MIFE-001", "DOSE-MFIU-MISO-CIC-001"]))
        self.assertTrue(r.get("divergences") or engine().repo.by_id["OB-MFIU-ACC-001"]["divergences"])
        a = engine().assess(case(pregnant=True, stillbirth_current=True, hdp_diagnosis=True, previous_caesarean=False))
        self.assertEqual(self._rec(a, "OB-MFIU-ACC-001")["branch"], 0)

    def test_workup_haemostasis_branch(self):
        a = engine().assess(case(stillbirth_current=True, placental_abruption=True))
        self.assertEqual(self._rec(a, "OB-MFIU-BILAN-001")["branch"], 0)

    def test_decreased_movements(self):
        a = engine().assess(case(pregnant=True, decreased_fetal_movements=True, fetal_evaluation_normal=True))
        self.assertEqual(self._rec(a, "OB-MFIU-DMAF-001")["branch"], 0)

    def test_history_cause_branches(self):
        def br(cause):
            a = engine().assess(case(pregnant=True, stillbirth_history=True, stillbirth_history_cause=cause))
            return self._rec(a, "OB-MFIU-ATCD-001")["branch"]
        self.assertEqual([br(c) for c in ("sapl", "vasculaire", "inexpliquee", "autre")], [0, 1, 2, 3])

    def test_twin_death_alert_and_contradiction(self):
        a = engine().assess(case(pregnant=True, twin_single_fetal_death=True, twin_chorionicity="bichoriale"))
        self.assertEqual(self._rec(a, "OB-MFIU-GEM-001")["branch"], 1)
        a = engine().assess(case(pregnant=True, twin_single_fetal_death=True, stillbirth_current=True))
        self.assertIn("twin_fetal_death_vs_stillbirth", [c["type"] for c in a["contradictions"]])

    def test_postpartum_cabergoline_no_dose(self):
        a = engine().assess(case(pregnant=False, postpartum=True, stillbirth_current=True))
        self.assertEqual(self._doses(self._rec(a, "OB-MFIU-PP-001")), [])


class TestPerinealTrauma(unittest.TestCase):
    PP = dict(pregnant=False, postpartum=True)

    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_tear_degree_routes(self):
        a = engine().assess(case(perineal_tear_degree="2", **self.PP))
        r = self._rec(a, "OB-PER-SUTURE-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (1, ["DOSE-PER-LIDO-001"]))
        self.assertEqual(outcome(a, "OB-PER-LOSA-REP-001"), "not_met")
        for deg, br in (("3a", 0), ("3b", 1), ("3c", 2), ("4", 2)):
            a = engine().assess(case(perineal_tear_degree=deg, **self.PP))
            self.assertEqual(self._rec(a, "OB-PER-LOSA-REP-001")["branch"], br)
            self.assertEqual(outcome(a, "OB-PER-SUTURE-001"), "not_met")

    def test_oasis_aftercare_blocked_until_allergy(self):
        a = engine().assess(case(perineal_tear_degree="3b", **self.PP))
        self.assertTrue(self._rec(a, "OB-PER-LOSA-SUITES-001").get("blocked"))

    def test_exam_reminder_until_degree_entered(self):
        a = engine().assess(case(vaginal_birth_current=True, **self.PP))
        self.assertEqual(outcome(a, "OB-PER-EXAM-001"), "met")
        a = engine().assess(case(vaginal_birth_current=True, perineal_tear_degree="aucune", **self.PP))
        self.assertEqual(outcome(a, "OB-PER-EXAM-001"), "not_met")

    def test_instrumental_and_allergy(self):
        a = engine().assess(case(instrumental_vaginal_birth=True, penicillin_allergy=True, **self.PP))
        r = self._rec(a, "OB-PER-INSTR-001")
        self.assertEqual(r["branch"], 0)
        self.assertIn("precaution", r)

    def test_previous_oasis_and_perianal(self):
        a = engine().assess(case(pregnant=True, previous_oasis=True, oasis_sequelae=True))
        self.assertEqual(self._rec(a, "OB-PER-ATCD-LOSA-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, perianal_lesion="symptomatique"))
        self.assertEqual(self._rec(a, "OB-PER-PERIANAL-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, crohn_disease=True, perianal_lesion="aucune"))
        self.assertEqual(self._rec(a, "OB-PER-PERIANAL-001")["branch"], 2)


class TestAntiD(unittest.TestCase):
    NEG = dict(rhd_negative=True, rhd_sensitised=False)

    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def _doses(self, r):
        return [d["dose_id"] for d in r.get("cited_dosing", [])]

    def test_routine_28_weeks(self):
        def br(ga, **kw):
            return self._rec(engine().assess(case(pregnant=True, ga_days=ga, **self.NEG, **kw)), "OB-RH-SURV-001")["branch"]
        self.assertEqual(br("27+6"), 0)
        self.assertEqual(br("28+0", anti_d_28_given=False), 1)
        self.assertEqual(br("33+0", anti_d_28_given=True), 2)

    def test_gestational_windows_for_bleeding(self):
        ev = dict(rh_sensitising_event="metrorragies")
        a = engine().assess(case(pregnant=True, ga_days="11+6", **self.NEG, **ev))
        self.assertEqual(outcome(a, "OB-RH-T1-001"), "met")
        self.assertEqual(outcome(a, "OB-RH-12SA-001"), "not_met")
        a = engine().assess(case(pregnant=True, ga_days="12+6", heavy_or_recurrent_bleeding=True, **self.NEG, **ev))
        r = self._rec(a, "OB-RH-12SA-001")
        self.assertEqual((r["branch"], self._doses(r)), (1, ["DOSE-RH-250-MENACE-001"]))
        a = engine().assess(case(pregnant=True, ga_days="19+6", **self.NEG, **ev))
        self.assertEqual(outcome(a, "OB-RH-SAIGN-T2-001"), "met")
        self.assertEqual(outcome(a, "OB-RH-SAIGN-20-001"), "not_met")
        a = engine().assess(case(pregnant=True, ga_days="20+0", **self.NEG, **ev))
        r = self._rec(a, "OB-RH-SAIGN-20-001")
        self.assertEqual(self._doses(r), ["DOSE-RH-500-001"])
        self.assertEqual(outcome(a, "OB-RH-SAIGN-T2-001"), "not_met")

    def test_ectopic_first_trimester_and_12_weeks(self):
        a = engine().assess(case(ga_days="8+0", rhd_negative=True, rh_sensitising_event="grossesse_extra_uterine"))
        self.assertEqual(self._rec(a, "OB-RH-T1-001")["branch"], 1)
        a = engine().assess(case(ga_days="12+2", rh_sensitising_event="grossesse_extra_uterine",
                                 medical_or_surgical_management=True, **self.NEG))
        r = self._rec(a, "OB-RH-12SA-001")
        self.assertEqual((r["branch"], self._doses(r)), (0, ["DOSE-RH-250-001"]))

    def test_sensitised_no_prophylaxis(self):
        a = engine().assess(case(pregnant=True, ga_days="30+0", rhd_negative=True, rhd_sensitised=True,
                                 rh_sensitising_event="metrorragies"))
        self.assertEqual(outcome(a, "OB-RH-ALLO-001"), "met")
        self.assertEqual(outcome(a, "OB-RH-SAIGN-20-001"), "not_met")
        self.assertEqual(outcome(a, "OB-RH-SURV-001"), "not_met")


class TestTwinPregnancy(unittest.TestCase):
    TW = dict(pregnant=True, twin_pregnancy=True)

    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def test_follow_up_by_chorionicity(self):
        def br(**kw):
            return self._rec(engine().assess(case(**self.TW, **kw)), "OB-GEM-SUIVI-001")["branch"]
        self.assertEqual([br(), br(twin_chorionicity="bichoriale"), br(twin_chorionicity="monochoriale_biamniotique"),
                          br(twin_chorionicity="monochoriale_monoamniotique")], [0, 1, 2, 3])

    def test_cervix_thresholds(self):
        def br(cl):
            a = engine().assess(case(ga_days="20+0", cervical_length_mm=self._u(cl, "mm"), **self.TW))
            return self._rec(a, "OB-GEM-COL-001")["branch"]
        self.assertEqual([br(15), br(25), br(26)], [0, 1, 2])
        a = engine().assess(case(ga_days="24+0", cervical_length_mm=self._u(10, "mm"), **self.TW))
        self.assertEqual(outcome(a, "OB-GEM-COL-001"), "not_met")

    def test_selective_fgr(self):
        a = engine().assess(case(twin_efw_discordance_pct=self._u(25, "%"), twin_chorionicity="monochoriale_biamniotique",
                                 **self.TW))
        self.assertEqual(self._rec(a, "OB-GEM-RCIUS-001")["branch"], 1)
        a = engine().assess(case(twin_efw_discordance_pct=self._u(24, "%"), twin_smaller_efw_percentile=self._u(12, "percentile"),
                                 **self.TW))
        self.assertEqual(outcome(a, "OB-GEM-RCIUS-001"), "not_met")

    def test_ttts_stages(self):
        def br(**kw):
            return self._rec(engine().assess(case(**self.TW, **kw)), "OB-GEM-STT-001")["branch"]
        self.assertEqual([br(ttts_quintero_stage="III"), br(ttts_quintero_stage="I"), br(ttts_quintero_stage="V"),
                          br(mc_af_discordance=True)], [0, 1, 2, 3])

    def test_singleton_not_applicable(self):
        a = engine().assess(case(pregnant=True, twin_pregnancy=False, ttts_quintero_stage="II"))
        self.assertEqual(outcome(a, "OB-GEM-STT-001"), "not_applicable")


class TestContraception(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _cu(self, hours, **kw):
        a = engine().assess(case(unprotected_sex=True, hours_since_unprotected_sex=self._u(hours, "hours"), **kw))
        return a

    def test_emergency_contraception_branches(self):
        a = self._cu(48, hormonal_contraception_current=True)
        self.assertEqual(self._rec(a, "GY-CU-001")["branch"], 0)                 # jamais d'ulipristal sous contraception
        a = self._cu(48, hormonal_contraception_current=False, weight_kg=self._u(95, "kg"), height_cm=self._u(165, "cm"))
        self.assertEqual(self._rec(a, "GY-CU-001")["branch"], 1)                 # IMC > 30
        a = self._cu(72, hormonal_contraception_current=False)
        self.assertEqual(self._rec(a, "GY-CU-001")["branch"], 2)                 # 72 h inclus
        a = self._cu(73, hormonal_contraception_current=False)
        self.assertEqual(self._rec(a, "GY-CU-001")["branch"], 3)
        a = self._cu(121, hormonal_contraception_current=False)
        self.assertEqual(outcome(a, "GY-CU-001"), "not_met")
        self.assertEqual(self._rec(self._cu(48, hormonal_contraception_current=False), "GY-CU-001").get("cited_dosing", []), [])

    def test_iud_insertion_and_complications(self):
        a = engine().assess(case(iud_insertion_planned=True, severe_valvular_disease=True))
        self.assertEqual(self._rec(a, "GY-DIU-POSE-001")["branch"], 0)
        a = engine().assess(case(iud_in_place=True, iud_complication="perforation_suspectee"))
        self.assertEqual(self._rec(a, "GY-DIU-COMPL-001")["branch"], 0)

    def test_after_40_and_50(self):
        a = engine().assess(case(contraception_context=True, age_years=self._u(50, "years")))
        self.assertEqual(self._rec(a, "GY-CONTRA-40-001")["branch"], 0)
        a = engine().assess(case(contraception_context=True, age_years=self._u(39, "years")))
        self.assertEqual(outcome(a, "GY-CONTRA-40-001"), "not_met")

    def test_migraine_dose_only_for_menstrual_migraine(self):
        a = engine().assess(case(menstrual_migraine_pill_free=True, migraine_new_or_worse_on_coc=False))
        r = self._rec(a, "GY-CONTRA-MIGR-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (1, ["DOSE-CONTRA-MIGR-001"]))
        a = engine().assess(case(menstrual_migraine_pill_free=True, migraine_new_or_worse_on_coc=True))
        r = self._rec(a, "GY-CONTRA-MIGR-001")
        self.assertEqual((r["branch"], r.get("cited_dosing", [])), (0, []))


class TestAbortionCare(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def _doses(self, r):
        return [d["dose_id"] for d in r.get("cited_dosing", [])]

    def test_medical_regimen_by_gestation(self):
        a = engine().assess(case(ga_days="11+6", abortion_method="medicamenteuse"))
        self.assertEqual(self._doses(self._rec(a, "GY-IVG-MED-T1-001")), ["DOSE-IVG-MED-T1-001"])
        self.assertEqual(outcome(a, "GY-IVG-MED-T2-001"), "not_met")
        a = engine().assess(case(ga_days="12+0", abortion_method="medicamenteuse"))
        r = self._rec(a, "GY-IVG-MED-T2-001")
        self.assertEqual(self._doses(r), ["DOSE-IVG-MED-T2-001"])
        self.assertEqual(len(r["cited_dosing"][0]["caveats"]), 2)
        self.assertEqual(outcome(a, "GY-IVG-MED-T1-001"), "not_met")

    def test_surgical_by_gestation(self):
        a = engine().assess(case(ga_days="10+0", abortion_method="chirurgicale"))
        self.assertEqual(self._doses(self._rec(a, "GY-IVG-CHIR-T1-001")), ["DOSE-IVG-COL-001"])
        def br(ga):
            return self._rec(engine().assess(case(ga_days=ga, abortion_method="chirurgicale")), "GY-IVG-CHIR-T2-001")["branch"]
        self.assertEqual([br("13+6"), br("14+0"), br("18+6"), br("19+0")], [0, 1, 1, 2])

    def test_incomplete_abortion_dose_by_uterine_size(self):
        a = engine().assess(case(incomplete_abortion=True, uterine_size_lt_14_weeks=True))
        self.assertEqual(self._doses(self._rec(a, "GY-IVG-INCOMP-001")), ["DOSE-IVG-INCOMP-001"])
        a = engine().assess(case(incomplete_abortion=True, uterine_size_lt_14_weeks=False))
        self.assertEqual(self._doses(self._rec(a, "GY-IVG-INCOMP-001")), ["DOSE-IVG-INCOMP-14-001"])

    def test_post_abortion_septic_no_iud(self):
        a = engine().assess(case(post_abortion=True, septic_abortion=True))
        self.assertEqual(self._rec(a, "GY-IVG-POST-001")["branch"], 0)


class TestHeavyMenstrualBleeding(unittest.TestCase):
    HMB = dict(pregnant=False, heavy_menstrual_bleeding=True)

    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_workup_branches(self):
        a = engine().assess(case(hmb_related_symptoms=True, **self.HMB))
        self.assertEqual(self._rec(a, "GY-SUA-BILAN-001")["branch"], 0)
        a = engine().assess(case(hmb_related_symptoms=False, **self.HMB))
        self.assertEqual(self._rec(a, "GY-SUA-BILAN-001")["branch"], 1)

    def test_treatment_by_finding(self):
        def br(f):
            return self._rec(engine().assess(case(hmb_finding=f, **self.HMB)), "GY-SUA-TTT-001")["branch"]
        self.assertEqual([br("aucune"), br("adenomyose"), br("myome_sous_muqueux"), br("myome_3cm_ou_plus")], [0, 0, 1, 2])

    def test_ulipristal_requires_no_liver_injury(self):
        base = dict(hmb_finding="myome_3cm_ou_plus", fibroid_surgery_uae_not_option=True, **self.HMB)
        a = engine().assess(case(**base))
        self.assertEqual(outcome(a, "GY-SUA-UPA-001"), "indeterminate")         # atteinte hépatique non documentée
        a = engine().assess(case(liver_injury=False, haemoglobin={"value": 102, "unit": "g/L", "observed_at": REF}, **base))
        r = self._rec(a, "GY-SUA-UPA-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (0, ["DOSE-SUA-UPA-001"]))
        a = engine().assess(case(liver_injury=True, **base))
        self.assertEqual(outcome(a, "GY-SUA-UPA-001"), "not_met")


class TestGenitourinarySyndrome(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_breast_cancer_split(self):
        a = engine().assess(case(gsm_symptoms=True, history_breast_cancer_or_dcis=False))
        self.assertEqual(outcome(a, "GY-SGUM-001"), "met")
        self.assertEqual(outcome(a, "GY-SGUM-SEIN-001"), "not_met")
        a = engine().assess(case(gsm_symptoms=True))
        self.assertEqual(outcome(a, "GY-SGUM-001"), "indeterminate")             # antécédent à documenter

    def test_breast_cancer_branches(self):
        base = dict(gsm_symptoms=True, history_breast_cancer_or_dcis=True)
        a = engine().assess(case(aromatase_inhibitor_current=True, **base))
        self.assertEqual(self._rec(a, "GY-SGUM-SEIN-001")["branch"], 0)
        a = engine().assess(case(aromatase_inhibitor_current=False, breast_cancer_er_status="positif", **base))
        self.assertEqual(self._rec(a, "GY-SGUM-SEIN-001")["branch"], 2)

    def test_urinary(self):
        a = engine().assess(case(postmenopausal=True, recurrent_cystitis_history=True))
        self.assertEqual(outcome(a, "GY-SGUM-URO-001"), "met")


class TestUrogynaecology(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_first_line_by_type(self):
        def br(t):
            return self._rec(engine().assess(case(urinary_incontinence=True, ui_type=t)), "GY-IU-TTT-001")["branch"]
        self.assertEqual([br("effort"), br("mixte_effort"), br("urgenturie"), br("mixte_urgenturie")], [0, 0, 1, 1])

    def test_botox_only_if_self_catheterisation_accepted(self):
        a = engine().assess(case(oab_refractory_detrusor_overactivity=True, self_catheterisation_accepted=True))
        r = self._rec(a, "GY-IU-BOTOX-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (0, ["DOSE-IU-BOTOX-001"]))
        a = engine().assess(case(oab_refractory_detrusor_overactivity=True, self_catheterisation_accepted=False))
        r = self._rec(a, "GY-IU-BOTOX-001")
        self.assertEqual((r["branch"], r.get("cited_dosing", [])), (1, []))

    def test_prolapse_stage_and_surgery(self):
        a = engine().assess(case(pelvic_organ_prolapse=True, pop_q_stage="3"))
        self.assertEqual(self._rec(a, "GY-PROLAPSUS-001")["branch"], 1)
        a = engine().assess(case(prolapse_surgery_type="voute"))
        self.assertEqual(self._rec(a, "GY-PROLAPSUS-CHIR-001")["branch"], 2)

    def test_mesh_and_urodynamics(self):
        a = engine().assess(case(mesh_complication_suspected=True, mesh_exposure_small_isolated=False))
        self.assertEqual(self._rec(a, "GY-MESH-001")["branch"], 1)
        a = engine().assess(case(sui_surgery_considered=True, urodynamics_criteria=True))
        self.assertEqual(self._rec(a, "GY-IU-CHIR-001")["branch"], 0)


class TestPostnatalCare(unittest.TestCase):
    PP = dict(pregnant=False, postpartum=True)

    def _any(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_warning_signs(self):
        def br(sign):
            return self._any(engine().assess(case(pp_warning_sign=sign, **self.PP)), "OB-PP-ALERTE-001")["branch"]
        self.assertEqual([br("saignement"), br("infection"), br("douleur_thoracique"), br("cephalee"), br("sein_rouge_24h")],
                         [0, 1, 2, 3, 4])

    def test_newborn_and_perineum(self):
        a = engine().assess(case(newborn_concern="signe_de_gravite", **self.PP))
        self.assertEqual(self._any(a, "OB-PP-NN-001")["branch"], 0)
        a = engine().assess(case(perineal_wound_breakdown=True, **self.PP))
        self.assertEqual(outcome(a, "OB-PP-PERINEE-001"), "met")

    def test_not_during_pregnancy(self):
        a = engine().assess(case(pregnant=True, pp_warning_sign="cephalee"))
        self.assertEqual(outcome(a, "OB-PP-ALERTE-001"), "not_applicable")


class TestPerinatalMentalHealth(unittest.TestCase):
    def _any(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_gad2_threshold_and_whooley(self):
        g = lambda v: {"value": v, "unit": "points", "observed_at": REF}
        a = engine().assess(case(pregnant=True, gad2_score=g(3)))
        self.assertEqual(self._any(a, "OB-PSY-REPERAGE-001")["branch"], 0)             # « 3 or more »
        a = engine().assess(case(pregnant=True, gad2_score=g(2), whooley_positive=True))
        self.assertEqual(self._any(a, "OB-PSY-REPERAGE-001")["branch"], 1)
        a = engine().assess(case(pregnant=True, gad2_score=g(2), whooley_positive=False))
        self.assertEqual(self._any(a, "OB-PSY-REPERAGE-001")["branch"], 2)

    def test_psychosis_alert_and_valproate(self):
        a = engine().assess(case(pregnant=False, postpartum=True, perinatal_mh_emergency="psychose_post_partum"))
        self.assertEqual(self._any(a, "OB-PSY-URGENCE-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, psychotropic_drug="valproate"))
        self.assertEqual(self._any(a, "OB-PSY-MED-001")["branch"], 0)

    def test_treatment_by_diagnosis(self):
        a = engine().assess(case(pregnant=True, perinatal_mh_diagnosis="usage_substances"))
        self.assertEqual(self._any(a, "OB-PSY-TTT-001")["branch"], 5)


class TestHyperprolactinaemia(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_drug_induced_branch(self):
        a = engine().assess(case(hyperprolactinemia=True, prolactin_raising_drug=True))
        self.assertEqual(self._rec(a, "GY-PRL-BILAN-001")["branch"], 0)

    def test_adenoma_branches(self):
        a = engine().assess(case(prolactinoma="micro", hyperprolactinemia_symptomatic=False))
        self.assertEqual(self._rec(a, "GY-PRL-ADENOME-001")["branch"], 0)
        a = engine().assess(case(prolactinoma="macro"))
        self.assertEqual(self._rec(a, "GY-PRL-ADENOME-001")["branch"], 2)

    def test_echocardiography_threshold(self):
        w = lambda v: {"value": v, "unit": "mg/week", "observed_at": REF}
        a = engine().assess(case(cabergoline_mg_week=w(2.0)))
        self.assertEqual(self._rec(a, "GY-PRL-ECHO-001")["branch"], 1)               # « ≤2.0 » : 2,0 inclus
        a = engine().assess(case(cabergoline_mg_week=w(2.5)))
        self.assertEqual(self._rec(a, "GY-PRL-ECHO-001")["branch"], 0)

    def test_pregnancy(self):
        a = engine().assess(case(pregnant=True, prolactinoma="micro"))
        self.assertEqual(self._rec(a, "GY-PRL-GROSSESSE-001")["branch"], 0)


class TestCholestasis(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    @staticmethod
    def _ba(v):
        return {"value": v, "unit": "µmol/L", "observed_at": REF}

    def test_diagnosis_threshold(self):
        a = engine().assess(case(pregnant=True, pruritus_normal_skin=True, bile_acids_peak_umol_l=self._ba(19)))
        self.assertEqual(self._rec(a, "OB-PIG-DIAG-001")["branch"], 0)                  # « 19 micromol/L or more »
        a = engine().assess(case(pregnant=True, pruritus_normal_skin=True, bile_acids_peak_umol_l=self._ba(18)))
        self.assertEqual(self._rec(a, "OB-PIG-DIAG-001")["branch"], 1)

    def test_severity_bands(self):
        def br(v):
            a = engine().assess(case(pregnant=True, icp_diagnosed=True, bile_acids_peak_umol_l=self._ba(v)))
            return self._rec(a, "OB-PIG-PEC-001")["branch"]
        self.assertEqual([br(100), br(99), br(40), br(39), br(19)], [0, 1, 1, 2, 2])


class TestRecurrentPregnancyLoss(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_aps_dose_only_with_three_losses(self):
        a = engine().assess(case(rpl_finding="sapl", rpl_losses="trois_ou_plus"))
        r = self._rec(a, "OB-FCSR-TTT-001")
        self.assertEqual((r["branch"], [d["dose_id"] for d in r["cited_dosing"]]), (0, ["DOSE-FCSR-SAPL-001"]))
        a = engine().assess(case(rpl_finding="sapl", rpl_losses="deux"))
        r = self._rec(a, "OB-FCSR-TTT-001")
        self.assertEqual((r["branch"], r.get("cited_dosing", [])), (1, []))

    def test_unexplained(self):
        a = engine().assess(case(rpl_finding="inexpliquee", rpl_losses="deux"))
        self.assertEqual(self._rec(a, "OB-FCSR-TTT-001")["branch"], 9)


class TestCMVVaricella(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    @staticmethod
    def _h(v):
        return {"value": v, "unit": "hours", "observed_at": REF}

    def test_cmv_screening(self):
        a = engine().assess(case(pregnant=True, cmv_serostatus="negatif"))
        self.assertEqual(self._rec(a, "OB-CMV-001")["branch"], 0)

    def test_varicella_aciclovir_windows(self):
        base = dict(pregnant=True, chickenpox_current=True, chickenpox_severe=False)
        a = engine().assess(case(ga_days="20+0", hours_since_rash_onset=self._h(24), **base))
        self.assertEqual(self._rec(a, "OB-VZV-VARICELLE-001")["branch"], 1)
        a = engine().assess(case(ga_days="19+6", hours_since_rash_onset=self._h(24), **base))
        self.assertEqual(self._rec(a, "OB-VZV-VARICELLE-001")["branch"], 2)
        a = engine().assess(case(ga_days="30+0", hours_since_rash_onset=self._h(25), **base))
        self.assertEqual(self._rec(a, "OB-VZV-VARICELLE-001")["branch"], 3)

    def test_exposure_prophylaxis(self):
        a = engine().assess(case(pregnant=True, vzv_significant_exposure=True, vzv_immunity="non_immune",
                                 antiviral_contraindicated=False))
        self.assertEqual(self._rec(a, "OB-VZV-EXPO-001")["branch"], 2)


class TestHerpesPregnancy(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    def test_doses_by_situation(self):
        def doses(sit):
            r = self._rec(engine().assess(case(pregnant=True, hsv_situation=sit)), "OB-HSV-001")
            return [d["dose_id"] for d in r["cited_dosing"]]
        self.assertEqual(doses("antecedent_herpes_genital"), ["DOSE-HSV-GR-SUPPR-001"])
        self.assertEqual(doses("primo_ou_premier_episode"), ["DOSE-HSV-GR-PRIMO-001"])
        self.assertEqual(doses("forme_severe"), ["DOSE-HSV-GR-SEVERE-001"])

    def test_delivery_route(self):
        a = engine().assess(case(pregnant=True, hsv_lesions_or_prodrome_at_labour=True))
        self.assertEqual(self._rec(a, "OB-HSV-ACC-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, hsv_lesions_or_prodrome_at_labour=False, hsv_nongenital_lesions_only=True))
        self.assertEqual(self._rec(a, "OB-HSV-ACC-001")["branch"], 1)


class TestIntrapartumCTG(unittest.TestCase):
    def _br(self, bl=140, ctx=3, var="blanc", dec="blanc", rise=False, hyper=False, second=False):
        u = lambda v, unit: {"value": v, "unit": unit, "observed_at": REF}
        a = engine().assess(case(pregnant=True, fhr_baseline_bpm=u(bl, "bpm"), contractions_per_10min=u(ctx, "/10 min"),
                                 ctg_variability_category=var, ctg_deceleration_category=dec, fhr_baseline_rise_20=rise,
                                 uterine_hypertonus=hyper, second_stage_active=second))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == "OB-RCF-CTG-001")["branch"]

    def test_categorisation(self):
        self.assertEqual(self._br(), 2)                                    # normal
        self.assertEqual(self._br(ctx=5), 1)                               # « 5 or more contractions » : ambre
        self.assertEqual(self._br(bl=105), 1)
        self.assertEqual(self._br(bl=105, ctx=5), 0)                       # deux ambres : pathologique
        self.assertEqual(self._br(bl=99), 0)                               # rouge
        self.assertEqual(self._br(bl=161), 0)
        self.assertEqual(self._br(bl=160, ctx=4), 2)                       # 110 à 160 inclus
        self.assertEqual(self._br(rise=True), 1)
        self.assertEqual(self._br(rise=True, second=True), 0)              # deuxième stade actif : rouge
        self.assertEqual(self._br(var="rouge"), 0)


class TestInfertility(unittest.TestCase):
    def _rec(self, a, rid):
        return next(r for r in a["recommendations"] if r["rule_id"] == rid)

    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def test_referral(self):
        def br(age, years):
            a = engine().assess(case(fertility_concern=True, age_years=self._u(age, "years"),
                                     ttc_duration_years=self._u(years, "years"), infertility_known_cause=False))
            return self._rec(a, "PM-INF-ORIENT-001")["branch"]
        self.assertEqual([br(36, 0.2), br(30, 1), br(30, 0.5)], [0, 1, 2])

    def test_semen(self):
        base = dict(semen_analysis_done=True, azoospermia=False)
        a = engine().assess(case(sperm_concentration_m_ml=self._u(0.5, "M/mL"), **base))
        self.assertEqual(self._rec(a, "PM-INF-SPERME-001")["branch"], 1)
        a = engine().assess(case(sperm_concentration_m_ml=self._u(16, "M/mL"), semen_volume_ml=self._u(1.4, "mL"),
                                 progressive_motility_pct=self._u(30, "%"), normal_forms_pct=self._u(4, "%"), **base))
        self.assertEqual(self._rec(a, "PM-INF-SPERME-001")["branch"], 4)          # valeurs de référence incluses
        a = engine().assess(case(sperm_concentration_m_ml=self._u(20, "M/mL"), semen_volume_ml=self._u(1.3, "mL"),
                                 progressive_motility_pct=self._u(40, "%"), normal_forms_pct=self._u(5, "%"), **base))
        self.assertEqual(self._rec(a, "PM-INF-SPERME-001")["branch"], 3)


class TestCardiacPregnancy(unittest.TestCase):
    def _any(self, a, rid):
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_mwho_and_valve(self):
        a = engine().assess(case(pregnant=True, mwho_class="IV"))
        self.assertEqual(self._any(a, "OB-CARDIO-MWHO-001")["branch"], 0)
        a = engine().assess(case(pregnant=True, mechanical_heart_valve=True, anticoagulant_current="hbpm_curative"))
        self.assertEqual(self._any(a, "OB-CARDIO-VALVE-001")["branch"], 1)

    def test_aortic_thresholds(self):
        def br(mm):
            a = engine().assess(case(pregnant=True, aortopathy=True, aortic_dissection=False,
                                     aortic_diameter_mm={"value": mm, "unit": "mm", "observed_at": REF}))
            return self._any(a, "OB-CARDIO-AORTE-001")["branch"]
        self.assertEqual([br(39), br(40), br(44), br(45)], [3, 2, 2, 1])


class TestNauseaVomiting(unittest.TestCase):
    def test_branches(self):
        def br(**kw):
            a = engine().assess(case(pregnant=True, **kw))
            return next(r for r in a["recommendations"] if r["rule_id"] == "OB-NVG-001")["branch"]
        self.assertEqual(br(hyperemesis=True, cannot_tolerate_oral_or_dehydrated=True), 0)
        self.assertEqual(br(nausea_vomiting_pregnancy=True, hyperemesis=False), 1)


class TestLots39To42(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _br(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)["branch"]

    def test_macrosomia_thresholds(self):
        def br(diab, g):
            return self._br("OB-DE-MACRO-001", pregnant=True, suspected_macrosomia=True, diabetes_any=diab,
                            efw_g=self._u(g, "g"))
        self.assertEqual([br(True, 4500), br(True, 4501), br(False, 5000), br(False, 5001)], [2, 0, 2, 1])

    def test_toxo_and_hiv(self):
        self.assertEqual(self._br("OB-TOXO-001", pregnant=True, toxoplasma_status="seroconversion"), 1)
        self.assertEqual(self._br("OB-TOXO-001", pregnant=True, toxoplasma_status="seroconversion",
                                  fetal_toxoplasmosis=True), 0)
        self.assertEqual(self._br("OB-VIH-TTT-001", pregnant=True, hiv_positive=True,
                                  cd4_count=self._u(350, "cells/mm3")), 0)

    def test_second_stage(self):
        def br(parity, h):
            return self._br("OB-T2-DUREE-001", pregnant=True, second_stage_active=True, parity=parity,
                            active_pushing_hours=self._u(h, "hours"))
        self.assertEqual([br(0, 1.5), br(0, 2), br(1, 1), br(1, 0.5)], [2, 0, 1, 2])


class TestLots43To45(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _br(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)["branch"]

    def test_endometrial_thickness(self):
        base = dict(menopause_context=True, systemic_hrt_current=True, total_hysterectomy=False,
                    unscheduled_vaginal_bleeding=True)
        def br(regimen, mm):
            return self._br("GY-THM-ECHO-001", mht_regimen=regimen, endometrial_thickness_mm=self._u(mm, "mm"), **base)
        self.assertEqual([br("continu_combine", 4), br("continu_combine", 4.5), br("sequentiel", 7), br("sequentiel", 8)],
                         [3, 1, 3, 2])

    def test_vwd_and_vbac(self):
        self.assertEqual(self._br("OB-VWD-001", pregnant=True, von_willebrand_disease=True,
                                  vwf_activity_iu_ml=self._u(0.5, "IU/mL")), 1)
        self.assertEqual(self._br("OB-AVAC-001", pregnant=True, previous_caesarean=True, number_of_caesareans=4), 0)


class TestLots46To49(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_age_thresholds(self):
        def br(age):
            return self._rec("OB-AGE-001", pregnant=True, age_years=self._u(age, "years"))["branch"]
        self.assertEqual([br(35), br(39), br(40)], [1, 1, 0])

    def test_third_stage(self):
        def br(mgmt, minutes):
            return self._rec("OB-DELIV-001", third_stage_management=mgmt, placenta_delivered=False,
                             minutes_since_birth=self._u(minutes, "min"), excessive_bleeding_now=False)["branch"]
        self.assertEqual([br("active", 29), br("active", 30), br("physiologique", 45), br("physiologique", 60)],
                         [2, 1, 2, 1])

    def test_osteoporosis_age(self):
        def br(age):
            return self._rec("GY-OP-001", postmenopausal=True, prior_fragility_fracture=True,
                             age_years=self._u(age, "years"), dxa_category="osteopenie")["branch"]
        self.assertEqual([br(65), br(66)], [2, 0])


class TestLots50To52(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_cystitis(self):
        self.assertEqual(self._rec("GY-CYST-001", pregnant=False, cystitis_suspected=True,
                                   cystitis_complication_risk=True)["branch"], 0)
        a = engine().assess(case(pregnant=True, cystitis_suspected=True, cystitis_complication_risk=False))
        self.assertNotIn("GY-CYST-001", [r["rule_id"] for r in a["recommendations"]])

    def test_sterilisation_delay(self):
        def br(m, conf):
            return self._rec("GY-STERIL-001", sterilisation_method_requested="feminine",
                             months_since_sterilisation_request=m, sterilisation_written_confirmation=conf)["branch"]
        self.assertEqual([br(3, False), br(4, False), br(4, True)], [0, 1, 3])


class TestLots53To57(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_tobacco_pregnancy_vs_breastfeeding(self):
        self.assertEqual(self._rec("OB-TABAC-001", pregnant=True, smoker=True)["branch"], 0)
        self.assertEqual(self._rec("OB-TABAC-001", pregnant=False, breastfeeding=True, smoker=True)["branch"], 1)

    def test_pms_diary_first(self):
        self.assertEqual(self._rec("GY-SPM-001", pregnant=False, premenstrual_syndrome=True, pms_severe=True)["branch"], 0)

    def test_surgery_pregnancy(self):
        self.assertEqual(self._rec("OB-CHIR-001", pregnant=True, biliary_disease_type="lithiase_voie_biliaire")["branch"], 4)


class TestLots58To60(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_assault_72h(self):
        def br(h):
            return self._rec("GY-AGRSEX-001", sexual_assault=True, hours_since_unprotected_sex=h)["branch"]
        self.assertEqual([br(72), br(73)], [0, 1])

    def test_hpv_ages(self):
        def br(age, **kw):
            return self._rec("GY-HPV-VAC-001", hpv_vaccinated=False, age_years=self._u(age, "years"), **kw)["branch"]
        self.assertEqual([br(9), br(14.9), br(15), br(20, immunocompromised=True)], [2, 2, 3, 1])


class TestLots61To64(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_fertility_preservation(self):
        def br(**kw):
            return self._rec("ON-FP-001", gonadotoxic_treatment_planned=True, **kw)["branch"]
        self.assertEqual([br(poi_diagnosed=True), br(poi_diagnosed=False, amh=self._u(0.4, "ng/mL")),
                          br(poi_diagnosed=False, amh=self._u(0.5, "ng/mL"))], [0, 1, 2])

    def test_caffeine_threshold(self):
        def br(mg):
            return self._rec("OB-NUTR-001", pregnant=True, caffeine_mg_day=self._u(mg, "mg/day"))["branch"]
        self.assertEqual(br(301), 0)
        self.assertNotEqual(br(300), 0)                                          # seuil strict

    def test_first_trimester_window(self):
        a = engine().assess(case(pregnant=True, ga_days="14+1"))
        st = {r["rule_id"]: r for r in a["recommendations"]}
        self.assertNotIn("EC-T1-001", st)


class TestLots65To68(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_pcos_bmi_threshold(self):
        def br(bmi):
            return self._rec("GY-SOPK-TTT-001", pregnant=False, pcos_diagnosed=True, hirsutism=False,
                             bmi=self._u(bmi, "kg/m2"))["branch"]
        self.assertEqual([br(24.9), br(25)], [2, 1])

    def test_hyperplasia_branches(self):
        self.assertEqual(self._rec("GY-HYPER-001", endometrial_hyperplasia="atypique", wishes_to_conceive=True)["branch"], 0)
        self.assertEqual(self._rec("GY-HYPER-001", endometrial_hyperplasia="atypique", wishes_to_conceive=False)["branch"], 1)
        a = engine().assess(case(endometrial_hyperplasia="sans_atypie"))
        self.assertIn("DOSE-HYPER-PROG-001", json.dumps(a, ensure_ascii=False))

    def test_pelvic_exam_context(self):
        self.assertEqual(self._rec("GY-EXAMEN-001", pelvic_exam_context="grossesse_perte_liquide")["branch"], 7)


class TestLots69To71(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_cervical_stage_branches(self):
        def br(stage, **kw):
            return self._rec("ON-COL-001", cervical_cancer_figo_stage=stage, **kw)["branch"]
        self.assertEqual([br("IA2"), br("IB1", cervical_cancer_low_risk_ib1=True),
                          br("IB1", cervical_cancer_low_risk_ib1=False), br("IIB"), br("IIIC1")], [0, 1, 2, 3, 4])
        self.assertNotIn(br("IB1"), (1, 2))                                     # risque non renseigné

    def test_fertility_sparing(self):
        def br(stage, lvsi):
            return self._rec("ON-COL-FERT-001", fertility_sparing_wished=True, cervical_cancer_figo_stage=stage,
                             cervical_cancer_lvsi=lvsi)["branch"]
        self.assertEqual([br("IA1", True), br("IA2", True), br("IB1", False)], [0, 1, 2])

    def test_viral_mar(self):
        self.assertEqual(self._rec("PM-VIRAL-001", mar_viral_infection="vhc")["branch"], 1)


class TestLots72To75(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_turner_asi(self):
        def br(asi, rf=False):
            return self._rec("GY-TURNER-PREG-001", turner_syndrome=True, pregnancy_or_art_planned=True,
                             aortic_size_index=self._u(asi, "cm/m2"), turner_dissection_risk_factor=rf)["branch"]
        # 1.1.0 (10/12/2026) : ASI exactement 2,0 rangée dans le groupe le plus surveillé (branche 1)
        self.assertEqual([br(2.6), br(2.5), br(2.1), br(2.0), br(1.9), br(1.8, True)], [0, 1, 1, 1, 2, 1])

    def test_hysteroscopy_fluid(self):
        # 1.1.0 (10/12/2026) : alerte critique au seuil seulement ; surveillance dans GY-HYSTERO-FLUID-SURV-001
        def run(medium, ml, hr=False):
            a = engine().assess(case(hysteroscopy_distension_medium=medium, hysteroscopy_fluid_deficit_ml=self._u(ml, "mL"),
                                     hysteroscopy_high_risk_patient=hr))
            crit = [x for x in a["alerts"] if x["rule_id"] == "GY-HYSTERO-FLUID-001"]
            surv = next(x for x in a["recommendations"] + a["alerts"] if x["rule_id"] == "GY-HYSTERO-FLUID-SURV-001")
            return bool(crit), surv["branch"]
        self.assertEqual([run("hypotonique", 999), run("hypotonique", 1000), run("isotonique", 2499),
                          run("isotonique", 1500, True), run("isotonique", 200)],
                         [(False, 0), (True, 1), (False, 1), (True, 1), (False, 1)])


class TestLots76To79(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_abp_allergy_dose_gated(self):
        a = engine().assess(case(surgical_antibioprophylaxis_planned=True, betalactam_allergy=False))
        self.assertNotIn("DOSE-ABP-ALLERGIE-OBESE-001", json.dumps(a, ensure_ascii=False))
        a = engine().assess(case(surgical_antibioprophylaxis_planned=True, betalactam_allergy=True))
        self.assertIn("DOSE-ABP-ALLERGIE-OBESE-001", json.dumps(a, ensure_ascii=False))

    def test_sexual_dysfunction_and_sarcoma(self):
        self.assertEqual(self._rec("GY-SEXDYS-001", sexual_dysfunction_type="desir_excitation")["branch"], 1)
        self.assertEqual(self._rec("ON-SARC-001", fibroid_suspicious_features=True,
                                   unexpected_uterine_sarcoma=True)["branch"], 0)


class TestLots80To82(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_surgery_viability(self):
        def br(kind, viable):
            return self._rec("OB-CHIRNO-001", pregnant=True, nonobstetric_surgery=kind, fetus_viable=viable)["branch"]
        self.assertEqual([br("programmee", True), br("necessaire", True), br("necessaire", False)], [0, 1, 2])

    def test_malaria_and_carriers(self):
        self.assertEqual(self._rec("OB-PALU-001", pregnant=True, malaria_pregnancy="vivax_ovale")["branch"], 2)
        self.assertEqual(self._rec("OB-PORTEURS-001", carrier_screening_context=True, carrier_status_found=False,
                                   consanguinity=True)["branch"], 1)


class TestLots83To85(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_praevia(self):
        self.assertEqual(self._rec("EC-PRAEVIA-001", pregnant=True, placenta_previa="majeur",
                                   previous_caesarean=True)["branch"], 0)
        self.assertEqual(self._rec("EC-PRAEVIA-001", pregnant=True, placenta_previa="mineur",
                                   previous_caesarean=False, prior_uterine_surgery=False)["branch"], 3)
        self.assertEqual(self._rec("EC-PRAEVIA-001", pregnant=True, vasa_previa_risk=True)["branch"], 4)

    def test_termination_22_weeks(self):
        def br(ga):
            return self._rec("OB-IMG-001", pregnant=True, ga_days=ga, fetal_anomaly_diagnosed=True,
                             termination_for_fetal_anomaly_decided=True, fetal_anomaly_lethal=False)["branch"]
        self.assertEqual([br("21+6"), br("22+0")], [2, 1])


class TestLots86To88(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_antenatal_visits(self):
        self.assertEqual(self._rec("OB-SUIVI-HAS-001", pregnant=True, prenatal_visit="mois_8")["branch"], 6)
        def br(ga):
            return self._rec("OB-SUIVI-NICE-001", pregnant=True, prenatal_visit="mois_7", ga_days=ga)["branch"]
        self.assertEqual([br("23+6"), br("24+0"), br("28+0"), br("36+0")], [3, 2, 1, 0])

    def test_first_stage(self):
        def br(dil, gain):
            return self._rec("OB-T1-001", pregnant=True, labour_first_stage=True,
                             cervical_dilatation_cm=self._u(dil, "cm"), dilatation_gain_4h_cm=self._u(gain, "cm"))["branch"]
        self.assertEqual([br(3, 1), br(5, 1.9), br(5, 2)], [0, 1, 2])

    def test_chemotherapy_windows(self):
        def br(ga, sched):
            return self._rec("ON-PREG-001", pregnant=True, gyn_cancer_in_pregnancy=True, ga_days=ga,
                             chemotherapy_schedule=sched)["branch"]
        self.assertEqual([br("11+6", "hebdomadaire"), br("35+1", "toutes_3_semaines"), br("35+1", "hebdomadaire"),
                          br("36+1", "hebdomadaire")], [0, 1, 3, 2])


class TestLots89To91(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_branches(self):
        self.assertEqual(self._rec("PM-DON-001", gamete_donation_role="donneuse_donneur")["branch"], 0)
        self.assertEqual(self._rec("PM-PGT-MOSA-001", pgt_mosaic_result="haut_niveau")["branch"], 1)
        self.assertEqual(self._rec("ON-AJA-001", aya_ovarian_mass_suspicious=True, ovarian_tumour_bilateral=True)["branch"], 0)


class TestLots92To95(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_tubal_age(self):
        def br(grade, age):
            return self._rec("PM-TUBE-001", pregnant=False, tubal_disease_grade=grade, hydrosalpinx=False,
                             proximal_tubal_obstruction=False, age_years=self._u(age, "years"))["branch"]
        self.assertEqual([br("leger_modere", 34), br("severe", 34), br("leger_modere", 35)], [3, 4, 2])

    def test_cardiac_arrest_20_weeks(self):
        self.assertEqual(self._rec("OB-ACR-001", pregnant=True, maternal_cardiac_arrest=True, ga_days="20+0")["branch"], 0)
        self.assertNotEqual(self._rec("OB-ACR-001", pregnant=True, maternal_cardiac_arrest=True,
                                      ga_days="19+6")["branch"], 0)


class TestLots96To98(unittest.TestCase):
    @staticmethod
    def _u(v, unit):
        return {"value": v, "unit": unit, "observed_at": REF}

    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_atrial_width(self):
        def br(mm):
            return self._rec("EC-SNC-001", pregnant=True, fetal_atrial_width_mm=self._u(mm, "mm"))["branch"]
        self.assertEqual([br(9.9), br(10)], [1, 0])

    def test_endometriosis_imaging(self):
        self.assertEqual(self._rec("GY-ENDO-IMG-001", endometriosis_imaging_stage="discordance_preoperatoire")["branch"], 3)


class TestLots99To101(unittest.TestCase):
    def _rec(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["recommendations"] + a.get("alerts", []) if r["rule_id"] == rid)

    def test_branches(self):
        self.assertEqual(self._rec("GY-TRANS-001", gender_diverse_person=True, gender_affirming_testosterone=False,
                                   gender_affirming_estrogen=True)["branch"], 1)
        self.assertEqual(self._rec("PM-PSY-001", fertility_treatment_ongoing=True, psychosocial_risk_identified=True)["branch"], 0)


class TestHtaPreeclampsie(unittest.TestCase):
    @staticmethod
    def _mm(v):
        return {"value": v, "unit": "mmHg", "observed_at": REF}

    def _out(self, rid, **kw):
        a = engine().assess(case(**kw))
        return next(r for r in a["rules"] if r["rule_id"] == rid)["outcome"], next(
            (r for r in a["recommendations"] + a["alerts"] if r["rule_id"] == rid), None)

    def test_non_severe_hypertension_branches(self):
        o, r = self._out("OB-HTA-001", pregnant=True, sbp=self._mm(150), dbp=self._mm(95), ga_days="36+2")
        self.assertEqual((o, r["branch"]), ("met", 2))
        o, r = self._out("OB-HTA-001", pregnant=True, sbp=self._mm(150), dbp=self._mm(95), ga_days="12+0")
        self.assertEqual(r["branch"], 3)
        o, r = self._out("OB-HTA-001", pregnant=True, sbp=self._mm(150), dbp=self._mm(95), ga_days="34+0",
                         preeclampsia_current=True)
        self.assertEqual(r["branch"], 1)

    def test_thresholds_and_severity(self):
        self.assertEqual(self._out("OB-HTA-001", pregnant=True, sbp=self._mm(140), dbp=self._mm(80))[0], "met")
        self.assertEqual(self._out("OB-HTA-001", pregnant=True, sbp=self._mm(139), dbp=self._mm(89))[0], "not_met")
        self.assertEqual(self._out("OB-HTA-001", pregnant=True, sbp=self._mm(160), dbp=self._mm(95))[0], "not_met")
        self.assertEqual(self._out("OB-HTA-001", pregnant=True, sbp=self._mm(150))[0], "indeterminate")  # PAD inconnue
        self.assertEqual(self._out("OB-HTA-001", pregnant=True, sbp=self._mm(150), dbp=self._mm(95),
                                   preeclampsia_severe=True)[0], "not_met")

    def test_severe_preeclampsia_by_term(self):
        def br(ga, **kw):
            return self._out("OB-PE-SEV-001", pregnant=True, preeclampsia_severe=True, ga_days=ga, **kw)[1]["branch"]
        self.assertEqual([br("31+0", fetus_viable=True), br("34+0", fetus_viable=True), br("36+6", fetus_viable=True),
                          br("37+0", fetus_viable=True), br("31+0", fetus_viable=True, pulmonary_oedema=True)], [1, 2, 2, 3, 1])
        # 1.1.0 (10/12/2026) : l'OAP ne masque plus la conduite selon le terme (trinitrine citée dans le message général)

    def test_pph_tranexamic_acid_cited(self):
        a = engine().assess(case(postpartum_haemorrhage=True))
        r = next(x for x in a["alerts"] if x["rule_id"] == "OB-HPP-001")
        self.assertEqual([d["dose_id"] for d in r["cited_dosing"]], ["DOSE-HPP-TXA-NICE-001"])
        self.assertIn("1 g by intravenous injection over 10 minutes", r["cited_dosing"][0]["quote"])

    def test_aspirin_doses_cited(self):
        o, r = self._out("OB-PE-ASP-001", pregnant=True, preeclampsia_risk_high=True, ga_days="14+0",
                         aspirin_contraindication=False)
        self.assertEqual((o, r["branch"]), ("met", 0))
        self.assertEqual(sorted(d["dose_id"] for d in r["cited_dosing"]), ["DOSE-PE-ASP-ESC-001", "DOSE-PE-ASP-OMS-001"])


class TestRemindersAndImplications(unittest.TestCase):
    """Défauts D4 (rappels de suivi) et D5 (relations entre variables) de la batterie de cas, 10/12/2026."""

    def test_reminders_last_and_deferred_in_emergency(self):
        a = engine().assess(case(pregnant=True, ga_days="34+0", preeclampsia_severe=True))
        rem = [r for r in a["recommendations"] if r.get("display_group") == "rappel"]
        self.assertTrue(rem)
        self.assertTrue(all(r.get("deferred") for r in rem))
        groups = [r.get("display_group") == "rappel" for r in a["recommendations"]]
        self.assertEqual(groups, sorted(groups))                                   # rappels en dernier
        a = engine().assess(case(pregnant=True, ga_days="20+0"))                   # pas d'urgence : rappel simple
        rem = [r for r in a["recommendations"] if r.get("display_group") == "rappel"]
        self.assertTrue(rem and not any(r.get("deferred") for r in rem))

    def test_safe_implication_derived_and_traced(self):
        a = engine().assess(case(adnexal_tenderness=True))
        v = next(x for x in a["patient_context"] if x["var"] == "pelvic_tenderness")
        self.assertEqual((v["value"], v["derived_from"]), (True, ["adnexal_tenderness"]))

    def test_explicit_entry_wins_and_is_flagged(self):
        a = engine().assess(case(adnexal_tenderness=True, pelvic_tenderness=False))
        v = next(x for x in a["patient_context"] if x["var"] == "pelvic_tenderness")
        self.assertIs(v["value"], False)
        self.assertIn("implication_contradicted", [c["type"] for c in a["contradictions"]])

    def test_related_question_without_deduction(self):
        a = engine().assess(case(sexual_assault=True))
        self.assertNotIn("unprotected_sex", [x["var"] for x in a["patient_context"]])
        m = next(x for x in a["missing_information"] if x["var"] == "unprotected_sex")
        self.assertTrue(any(n.startswith("question liée à sexual_assault") for n in m["needed_for"]))

    def test_bad_implications_rejected(self):
        from hawaemd_rag.engine.context import check_implications
        vars_ = {"a": {"type": "boolean"}, "b": {"type": "boolean"}, "n": {"type": "number"}}
        self.assertEqual(check_implications({"implies": [{"if": "a", "then": ["b"]}]}, vars_), [])
        self.assertTrue(check_implications({"implies": [{"if": "a", "then": ["n"]}]}, vars_))
        self.assertTrue(check_implications({"implies": [{"if": "a", "then": ["b"]}, {"if": "b", "then": ["a"]}]}, vars_))
        self.assertTrue(check_implications({"implies": [{"if": "a", "then": ["zz"]}]}, vars_))


class TestTrimesterFromGa(unittest.TestCase):
    """D6 (10/12/2026) : trimestre déduit du terme si non saisi (convention 14+0 / 28+0 SA validée le 04/12/2026)."""
    def ctx(self, *obs):
        o = [{"var": v, "value": x, "observed_at": "2026-12-10"} for v, x in obs]
        return PatientContext({"reference_date": "2026-12-10", "observations": o}, engine().vd)

    def test_bounds(self):
        for ga, tri in [("13+6", "1"), ("14+0", "2"), ("27+6", "2"), ("28+0", "3")]:
            t = self.ctx(("pregnant", True), ("ga_days", ga)).get("pregnancy_trimester")
            self.assertEqual((t.value, t.derived_from), (tri, ["ga_days"]), ga)

    def test_entered_trimester_wins(self):
        t = self.ctx(("pregnant", True), ("ga_days", "19+0"), ("pregnancy_trimester", "3")).get("pregnancy_trimester")
        self.assertEqual((t.value, t.derived_from), ("3", []))

    def test_not_derived_without_pregnancy(self):
        self.assertFalse(self.ctx(("ga_days", "19+0")).get("pregnancy_trimester").known)
        self.assertFalse(self.ctx(("pregnant", False), ("ga_days", "19+0")).get("pregnancy_trimester").known)

    def test_anaemia_score_computed(self):
        out = engine().assess({"reference_date": "2026-12-10", "observations": [
            {"var": "pregnant", "value": True, "observed_at": "2026-12-10"},
            {"var": "ga_days", "value": "19+0", "observed_at": "2026-12-10"},
            {"var": "haemoglobin", "value": 8.9, "unit": "g/dL", "observed_at": "2026-12-10"}]})
        s = [x for x in out["scores"] if x["score_id"] == "who_anaemia_2024"][0]
        self.assertEqual((s["status"], s["population"], s["classification"]), ("computed", "Pregnancy – Second trimester", "anémie modérée"))
        self.assertTrue(any(x.startswith("Trimestre déduit du terme") for x in s["limitations"]))
        self.assertEqual(s["validation_status"], "validated")


class TestAnaemiaAlert(unittest.TestCase):
    """Décision du relecteur (11/12/2026) : une anémie établie par le score OMS 2024 produit une alerte."""
    def run_(self, hb, unit="g/L", **extra):
        obs = [{"var": "haemoglobin", "value": hb, "unit": unit, "observed_at": "2026-12-10"}]
        obs += [{"var": k, "value": v, "observed_at": "2026-12-10"} for k, v in extra.items()]
        out = engine().assess({"reference_date": "2026-12-10", "observations": obs})
        score = next(x for x in out["scores"] if x["score_id"] == "who_anaemia_2024")
        return score, [a for a in out["alerts"] if a["rule_id"] == "who_anaemia_2024"]

    def test_alert_by_severity(self):
        s, a = self.run_(8.9, "g/dL", pregnant=True, ga_days="19+0", smoker=False)
        self.assertEqual((s["classification"], a[0]["severity"]), ("anémie modérée", "moderate"))
        self.assertIn("grossesse, 2e trimestre", a[0]["message"])
        self.assertEqual([q["ref"] if "ref" in q else q.get("id") for q in a[0]["quotes"]][:1], ["WHO-HB-CUTOFFS-2024-T2"])
        _, a = self.run_(65, pregnant=True, ga_days="30+0", smoker=False)
        self.assertEqual(a[0]["severity"], "high")
        _, a = self.run_(108, pregnant=True, ga_days="30+0", smoker=False)
        self.assertEqual(a[0]["severity"], "low")

    def test_no_alert_without_established_anaemia(self):
        _, a = self.run_(125, pregnant=True, ga_days="30+0", smoker=False)
        self.assertEqual(a, [])
        s, a = self.run_(112, pregnant=True, ga_days="30+0")      # tabac inconnu : fourchette à cheval sur le seuil
        self.assertEqual((s["status"], a), ("indeterminate", []))

    def test_established_anaemia_with_uncertain_severity(self):
        s, a = self.run_(101, pregnant=True, ga_days="30+0")      # tabac inconnu : anémie certaine, légère ou modérée
        self.assertEqual(s["status"], "indeterminate")
        self.assertEqual(a[0]["severity"], "moderate")
        self.assertIn("sévérité à préciser", a[0]["message"])
        self.assertEqual(s["validation_status"], "validated")   # signature du score intacte


class TestApproximateDate(unittest.TestCase):
    """D8 (10/12/2026) : date de mesure non recueillie, signalée dans le contexte et les limites, jamais corrigée."""
    def test_flag_reported(self):
        out = engine().assess({"reference_date": "2026-12-10", "observations": [
            {"var": "pregnant", "value": True, "observed_at": "2026-12-10"},
            {"var": "sbp", "value": 150, "unit": "mmHg", "observed_at": "2026-12-10", "date_approximate": True}]})
        sbp = [v for v in out["patient_context"] if v["var"] == "sbp"][0]
        self.assertTrue(sbp["date_approximate"])
        self.assertTrue(any(x.startswith("Date approximative") and "sbp" in x for x in out["limitations"]))

    def test_no_flag_no_mention(self):
        out = engine().assess({"reference_date": "2026-12-10", "observations": [
            {"var": "pregnant", "value": True, "observed_at": "2026-12-10"},
            {"var": "sbp", "value": 150, "unit": "mmHg", "observed_at": "2026-12-10"}]})
        self.assertFalse(any(x.startswith("Date approximative") for x in out["limitations"]))
        self.assertNotIn("date_approximate", [v for v in out["patient_context"] if v["var"] == "sbp"][0])


class TestDifferential(unittest.TestCase):
    PID = "DDX-DOUL-PELV-HCG-001"

    def _ddx(self, **kw):
        a = engine().assess(case(pregnancy_test_positive=True, abdominal_or_pelvic_pain=True, **kw))
        d = next(x for x in a["differential"] if x["presentation_id"] == self.PID)
        return a, d, {h["id"]: h for h in d["hypotheses"]}

    def test_loaded_and_embedded_cases(self):
        from hawaemd_rag.engine.differential import run_tests
        e = engine()
        self.assertEqual(e.ddx.rejected, [])
        self.assertEqual([r for r in run_tests(e.ddx, e.vd, e.sources) if not r["ok"]], [])

    def test_not_triggered_without_presentation(self):
        a = engine().assess(case(pregnancy_test_positive=False, abdominal_or_pelvic_pain=True))
        self.assertEqual(a["differential"], [])

    def test_must_not_miss_never_dismissed(self):
        # tous les éléments de GEU documentés absents sauf la douleur : la GEU reste listée, « à exclure activement »
        neg = {v: False for v in ("amenorrhoea_or_missed_period", "vaginal_bleeding", "pelvic_tenderness",
                                  "adnexal_tenderness", "cervical_motion_tenderness", "shock_or_collapse")}
        a, d, h = self._ddx(**neg)
        self.assertIn("geu", h)
        self.assertTrue(h["geu"]["status"].startswith("à exclure activement"))
        self.assertTrue(h["geu"]["reassurance_guard"]["quote"].startswith("Exclude the possibility of ectopic pregnancy"))
        self.assertEqual(len(h["geu"]["supporting_documented_absent"]), 6)

    def test_ranking_by_established_findings_only(self):
        a, d, h = self._ddx(sudden_onset_abdominal_pain=True, nausea_or_vomiting=True, pain_intermittent_nonradiating=True)
        self.assertEqual([x["id"] for x in d["hypotheses"]], ["torsion", "geu", "fausse_couche"])
        self.assertIn("ni une probabilité ni un diagnostic", d["ranking_rule"])
        self.assertIn("NON exhaustive", d["scope_note"])

    def test_numeric_finding_and_missing_data(self):
        c = case(pregnancy_test_positive=True, abdominal_or_pelvic_pain=True, dbp={"value": 55, "unit": "mmHg", "observed_at": REF})
        a = engine().assess(c)
        geu = next(h for h in a["differential"][0]["hypotheses"] if h["id"] == "geu")
        self.assertIn("hypotension (less than 100/60 mmHg)", [x["finding"] for x in geu["supporting_present"]])
        self.assertIn("shoulder_tip_pain", [m["var"] for m in a["missing_information"]])
        self.assertEqual([q["ref"] for q in a["recommended_investigations"]],
                         ["ACR-AC-PELVIC-PAIN-T1", "CNGOF-PERTES-GROSSESSE-2014-R-ECHO", "NICE-NG126-2026-1.5.1"])

    def test_negative_witness_invented_finding_rejected(self):
        from hawaemd_rag.engine.differential import check_presentation
        e = engine()
        p = copy.deepcopy({k: v for k, v in e.ddx.presentations[0].items() if not k.startswith("_")})
        p["hypotheses"][0]["supporting"][0]["anchor"] = "fever above 38 degrees"     # absent de la source
        errs = check_presentation(p, e.sources, e.vd, set(e.repo.by_id))
        self.assertTrue(any("introuvable" in x for x in errs), errs)
        p = copy.deepcopy({k: v for k, v in e.ddx.presentations[0].items() if not k.startswith("_")})
        p["hypotheses"][1].pop("reassurance_guard_ref")
        self.assertTrue(any("garde" in x for x in check_presentation(p, e.sources, e.vd, set(e.repo.by_id))))


class TestRuleEngineCore(unittest.TestCase):
    """Phase 3 : dépendances, ordre, cycles, conflits, supersession, désactivation, opérateurs temporels, branches."""

    def _raw(self, rid):
        r = copy.deepcopy(engine().repo.by_id[rid])
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
        r.update(status="pending_validation", reviewer=None, reviewed_at=None, validated_sha256=None, review_note=None)
        return r

    def _engine_with(self, rules):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        for fn in ("variables.json", "evidence_policy.json"):
            shutil.copy(os.path.join(DEFAULT_DIR, fn), d)
        os.mkdir(os.path.join(d, "rules"))
        with open(os.path.join(d, "rules", "t.json"), "w", encoding="utf-8") as f:
            json.dump({"rules": rules}, f, ensure_ascii=False)
        return ClinicalEngine(_C.get("ckb") or ClinicalKB.load(CLINICAL), base_dir=d)

    def _dep_rules(self):
        hta = self._raw("OB-HTA-SEV-001")
        dep = self._raw("OB-MTEV-HOSP-AN-001")
        dep.update(rule_id="OB-TEST-DEP-001", depends_on=["OB-HTA-SEV-001"], priority=99)
        return hta, dep

    def test_dependencies_and_order(self):
        hta, dep = self._dep_rules()
        e = self._engine_with([dep, hta])
        self.assertEqual(e.repo.active(True)[0]["rule_id"], "OB-HTA-SEV-001")   # dépendance évaluée d'abord
        base = dict(pregnant=True, admitted_antenatal=True)
        self.assertEqual(outcome(e.assess(case(sbp=165, **base)), "OB-TEST-DEP-001"), "met")
        self.assertEqual(outcome(e.assess(case(sbp=150, dbp=90, **base)), "OB-TEST-DEP-001"), "not_applicable")
        r = next(x for x in e.assess(case(sbp=150, **base))["rules"] if x["rule_id"] == "OB-TEST-DEP-001")
        self.assertEqual((r["outcome"], r["dependencies"]), ("indeterminate", {"OB-HTA-SEV-001": "indeterminate"}))

    def test_cycle_and_unknown_dependency_rejected(self):
        hta, dep = self._dep_rules()
        hta["depends_on"] = ["OB-TEST-DEP-001"]
        e = self._engine_with([hta, dep])
        self.assertEqual(sorted(x["rule_id"] for x in e.repo.rejected), ["OB-HTA-SEV-001", "OB-TEST-DEP-001"])
        _, dep = self._dep_rules()
        dep["depends_on"] = ["OB-NEXISTE-PAS-001"]
        e = self._engine_with([dep])
        self.assertIn("dépendance inconnue", e.repo.rejected[0]["errors"][0])

    def test_rule_conflict_reported_not_resolved(self):
        hta, dep = self._dep_rules()
        dep.pop("depends_on")
        dep["conflicts_with"] = ["OB-HTA-SEV-001"]
        a = self._engine_with([hta, dep]).assess(case(pregnant=True, admitted_antenatal=True, sbp=170))
        c = [x for x in a["contradictions"] if x["type"] == "rule_conflict"]
        self.assertEqual(c[0]["rules"], ["OB-HTA-SEV-001", "OB-TEST-DEP-001"])
        self.assertEqual(len(a["alerts"]), 1)          # les deux conduites restent affichées
        self.assertEqual(len(a["recommendations"]), 1)

    def test_supersession_and_deprecation(self):
        old = self._raw("OB-MTEV-IMC50-001")
        new = self._raw("OB-MTEV-IMC50-001")
        new.update(rule_id="OB-MTEV-IMC50-002", version="2.0.0", supersedes="OB-MTEV-IMC50-001")
        dead = self._raw("OB-MTEV-HOSP-AN-001")
        dead["status"] = "deprecated"
        e = self._engine_with([old, new, dead])
        self.assertEqual({x["rule_id"]: x["status"] for x in e.repo.inactive()},
                         {"OB-MTEV-IMC50-001": "superseded", "OB-MTEV-HOSP-AN-001": "deprecated"})
        a = e.assess(case(pregnant=True, bmi_booking=52, admitted_antenatal=True))
        self.assertEqual([r["rule_id"] for r in a["rules"]], ["OB-MTEV-IMC50-002"])
        self.assertEqual(len(a["engine"]["rules_inactive"]), 2)

    def test_temporal_operators(self):
        r = self._raw("OB-HTA-SEV-001")
        r.update(rule_id="OB-TEST-TEMP-001", kind="alert", severity="high", trigger_variables=["sbp"],
                 criteria={"var": "sbp", "op": "rising"}, tests=[{"name": "x", "observations": [], "expect": "met"}])
        r2 = self._raw("OB-GEU-SUSP-001")   # source NICE NG126 : « persists beyond 14 days » (1.9.1)
        r2["evidence"].append({"ref": "NICE-NG126-2026-1.9.1"})
        r2.update(rule_id="OB-TEST-TEMP-002", trigger_variables=["vaginal_bleeding"],
                  criteria={"var": "vaginal_bleeding", "op": "observed_within", "days": 14, "anchor": "persists beyond 14 days"})
        e = self._engine_with([r, r2])
        self.assertEqual(e.repo.rejected, [])
        def bp(*vals):
            return {"reference_date": REF, "observations": [{"var": "pregnant", "value": True, "observed_at": REF}] + [
                {"var": "sbp", "value": v, "unit": "mmHg", "observed_at": d} for v, d in vals]}
        self.assertEqual(outcome(e.assess(bp((140, "2026-12-01"), (152, REF))), "OB-TEST-TEMP-001"), "met")
        self.assertEqual(outcome(e.assess(bp((152, "2026-12-01"), (140, REF))), "OB-TEST-TEMP-001"), "not_met")
        self.assertEqual(outcome(e.assess(bp((152, REF))), "OB-TEST-TEMP-001"), "indeterminate")   # une seule mesure
        c = {"reference_date": REF, "observations": [{"var": "pregnancy_test_positive", "value": True, "observed_at": REF},
                                                      {"var": "vaginal_bleeding", "value": True, "observed_at": "2026-11-15"}]}
        self.assertEqual(outcome(e.assess(c), "OB-TEST-TEMP-002"), "not_met")                        # 20 j > 14 j
        r2["criteria"]["days"] = 10                                                               # délai absent de l'ancrage
        self.assertTrue(any("ne figure pas" in x for x in check_rule(r2, engine().sources, engine().vd)))

    def test_conditional_action_branches(self):
        r = self._raw("OB-HTA-SEV-001")
        r["action_branches"] = [
            {"when": {"var": "dbp", "op": ">=", "value": 110, "unit": "mmHg", "anchor": "diastolic BP ≥110 mmHg"},
             "message": "Branche diastolique : conduite selon la recommandation ESC citée.",
             "quote_refs": ["ESC-CVD-PREG-2025-RT13-02"]},
            {"when": {"always": True}, "message": "Branche générale : conduite selon NICE NG201 citée.",
             "quote_refs": ["NICE-NG201-2021-1.2.27"]}]
        e = self._engine_with([r])
        a = e.assess(case(pregnant=True, sbp=150, dbp=112))
        al = a["alerts"][0]                                    # branche d'abord, puis citations du message général
        self.assertEqual((al["branch"], al["quotes"][0]["ref"]), (0, "ESC-CVD-PREG-2025-RT13-02"))
        self.assertTrue(al["message"].startswith(al["general_message"]) and al["message"].endswith(al["branch_message"]))
        a = e.assess(case(pregnant=True, sbp=170, dbp=95))
        self.assertEqual(a["alerts"][0]["branch"], 1)
        a = e.assess(case(pregnant=True, sbp=170))                                    # PAD inconnue : choix impossible
        self.assertTrue(str(a["alerts"][0]["branch"]).startswith("indéterminée"))
        self.assertEqual(len(a["alerts"][0]["quotes"]), 2)                            # action générale conservée


class TestVersioningAndRegression(unittest.TestCase):
    def test_regression_suite(self):
        from hawaemd_rag.engine.regression import run
        self.assertEqual(run(engine()), [])

    @unittest.skipUnless(shutil.which("git") and os.path.isdir(os.path.join(ROOT, ".git")), "git indisponible")
    def test_history_and_rollback(self):
        from hawaemd_rag.engine.versioning import history, materialize
        h = history("OB-HTA-SEV-001")
        self.assertGreaterEqual(len(h), 3)
        self.assertEqual((h[0]["version"], h[0]["status"]), ("1.0.0", "pending_validation"))
        src = materialize("caaa369")
        self.addCleanup(shutil.rmtree, src["dir"])
        e = ClinicalEngine(_C.get("ckb") or ClinicalKB.load(CLINICAL), base_dir=src["dir"])
        self.assertEqual(len(e.repo.rules), 5)                       # jeu de règles de la première version
        self.assertEqual(src["fallback_files"], ["evidence_policy.json"])
        self.assertEqual([x["rule_id"] for x in e.assess(case(pregnant=True, sbp=170))["alerts"]], ["OB-HTA-SEV-001"])


class TestHcgChange(unittest.TestCase):
    """Variation de l'hCG à 48 h dérivée par le contexte (NICE NG126 1.8.5) : jamais extrapolée."""
    def ctx(self, *pts):
        obs = [{"var": "serum_hcg", "value": v, "unit": u, "observed_at": d} for v, d, u in pts]
        return PatientContext({"reference_date": "2026-12-05", "observations": obs}, engine().vd)

    def test_two_days_apart(self):
        c = self.ctx((1000, "2026-12-03", "IU/L"), (1700, "2026-12-05", "IU/L"))
        self.assertEqual(c.get("serum_hcg_change_48h_direction").value, "increase")
        self.assertEqual(c.get("serum_hcg_change_48h_magnitude_pct").value, 70.0)
        self.assertEqual(c.get("serum_hcg_change_48h_magnitude_pct").derived_from, ["serum_hcg"])
        d = self.ctx((1000, "2026-12-03", "IU/L"), (400, "2026-12-05", "IU/L"))
        self.assertEqual((d.get("serum_hcg_change_48h_direction").value, d.get("serum_hcg_change_48h_magnitude_pct").value), ("decrease", 60.0))
        e = self.ctx((1000, "2026-12-03", "IU/L"), (1000, "2026-12-05", "IU/L"))
        self.assertEqual(e.get("serum_hcg_change_48h_direction").value, "unchanged")

    def test_last_two_dates_only(self):
        c = self.ctx((200, "2026-11-20", "IU/L"), (1000, "2026-12-03", "IU/L"), (1500, "2026-12-05", "IU/L"))
        self.assertEqual(c.get("serum_hcg_change_48h_magnitude_pct").value, 50.0)

    def test_never_extrapolated(self):
        for pts in [((1000, "2026-12-02", "IU/L"), (1700, "2026-12-05", "IU/L")),        # 3 jours
                    ((1000, "2026-12-04", "IU/L"), (1700, "2026-12-05", "IU/L")),        # 1 jour : « no earlier »
                    ((1000, "2026-12-03", "IU/L"), (1700, "2026-12-05", "IU/L"), (1650, "2026-12-05", "IU/L"))]:
            c = self.ctx(*pts)
            for var in ("serum_hcg_change_48h_direction", "serum_hcg_change_48h_magnitude_pct"):
                self.assertEqual(c.get(var).status, "unknown", pts)
        self.assertEqual(self.ctx((1000, "2026-12-05", "IU/L")).get("serum_hcg_change_48h_direction").status, "not_documented")

    def test_derived_variable_cannot_be_entered(self):
        c = PatientContext({"reference_date": "2026-12-05", "observations": [
            {"var": "serum_hcg_change_48h_magnitude_pct", "value": 80, "unit": "%", "observed_at": "2026-12-05"}]}, engine().vd)
        self.assertTrue(c.input_errors)


class TestHttp(unittest.TestCase):
    def test_engine_routes(self):
        import threading
        import urllib.error
        import urllib.request
        from http.server import ThreadingHTTPServer
        from hawaemd_rag.server import make_handler
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(object(), engine=engine()))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % httpd.server_port
        try:
            body = json.dumps(case(pregnant=True, sbp=170)).encode("utf-8")
            r = json.loads(urllib.request.urlopen(urllib.request.Request(base + "/engine/assess", data=body)).read())
            self.assertEqual([a["rule_id"] for a in r["alerts"]], ["OB-HTA-SEV-001"])
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(urllib.request.Request(base + "/engine/assess", data=b"{bad"))
            self.assertEqual(cm.exception.code, 400)
            st = json.loads(urllib.request.urlopen(base + "/engine/status").read())
            self.assertEqual(st["rules_rejected"], [])
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_engine_service_token_and_no_cors(self):
        """Jeton de service exigé sur /engine/* (401 sinon, sans évaluer) ; aucun en-tête CORS ; /health reste ouvert."""
        import threading
        import urllib.error
        import urllib.request
        from http.server import ThreadingHTTPServer
        from hawaemd_rag.server import make_handler
        token = "t" * 40
        svc = type("Svc", (), {"kb": type("Kb", (), {"doc_label": "test"})()})()
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(svc, allow_origin=None, engine=engine(), engine_token=token))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % httpd.server_port
        body = json.dumps(case(pregnant=True, sbp=170)).encode("utf-8")
        try:
            for headers in ({}, {"Authorization": "Bearer " + "x" * 40}, {"Authorization": token}):
                for req in (urllib.request.Request(base + "/engine/assess", data=body, headers=headers),
                            urllib.request.Request(base + "/engine/acknowledge", data=b'{"alert_id": "a"}', headers=headers),
                            urllib.request.Request(base + "/engine/status", headers=headers)):
                    with self.assertRaises(urllib.error.HTTPError) as cm:
                        urllib.request.urlopen(req)
                    self.assertEqual(cm.exception.code, 401)
            ok = {"Authorization": "Bearer " + token}
            resp = urllib.request.urlopen(urllib.request.Request(base + "/engine/assess", data=body, headers=ok))
            self.assertIsNone(resp.headers.get("Access-Control-Allow-Origin"))
            self.assertEqual([a["rule_id"] for a in json.loads(resp.read())["alerts"]], ["OB-HTA-SEV-001"])
            self.assertEqual(urllib.request.urlopen(base + "/health").status, 200)
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_serve_refuses_production_without_token(self):
        import os
        from unittest import mock
        from hawaemd_rag.engine.__main__ import main
        with mock.patch.dict(os.environ, {"HAWAEMD_ENGINE_TOKEN": ""}), mock.patch("hawaemd_rag.server.serve") as srv:
            self.assertEqual(main(["serve", "--strict"]), 2)
            self.assertEqual(main(["serve", "--host", "0.0.0.0"]), 2)
        with mock.patch.dict(os.environ, {"HAWAEMD_ENGINE_TOKEN": "court"}), mock.patch("hawaemd_rag.server.serve") as srv:
            self.assertEqual(main(["serve", "--strict"]), 2)
        srv.assert_not_called()


if __name__ == "__main__":
    unittest.main()
