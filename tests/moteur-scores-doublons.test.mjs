// Phase 6 : un score évalué par le moteur clinique Python n'est jamais affiché une seconde fois par Hawae Assist.
// Profils et évaluations SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import { runAssist } from "../src/lib/assist/run.ts";
import { retirerDoublonsMoteur } from "../src/lib/assist/sans-doublons.ts";
import { DOUBLONS_ASSIST, blocContexteMoteur, vueDepuisEvaluation } from "../src/lib/moteur/affichage.ts";
import { buildDossierContextForIa } from "../src/lib/ia/build-dossier-context.ts";

const profil = { patient_id: "x", age: 38, weight_kg: 90, height_cm: 165, bmi: 33, is_pregnant: true, gestational_age_weeks: 32, parity: 0, sbp_mmhg: 165, dbp_mmhg: 112, orads_category: "4", is_infertility: true, amh_ngml: 0.8, afc: 4, previous_vte: true, smoking: true };
const SHA = "d".repeat(64);
const evaluation = (scores) => ({ engine: { version: "0.2.0", ruleset_sha256: "e".repeat(64), mode: "strict", pending_rules_used: [] }, reference_date: "2026-12-10", rules: [], alerts: [], recommendations: [], diagnostic_criteria_met: [], scores, contradictions: [], missing_information: [], differential: [], abstentions: [], disclaimer: "Aide à la décision, décision du médecin.", assessment_sha256: SHA });

test("the duplicate map only names real Assist scores and real engine scores", () => {
  const noms = new Set(runAssist(profil).executed.map((s) => s.score_name));
  for (const [assist, moteur] of Object.entries(DOUBLONS_ASSIST)) {
    assert.ok(noms.has(assist), `score Assist inconnu : ${assist}`);
    assert.match(moteur, /^[a-z_]+_\d{4}$/);
  }
});

test("engine scores are summarised from the fields the engine publishes (no recalculation)", () => {
  const v = vueDepuisEvaluation(evaluation([
    { score_id: "who_bmi_2000", name: "OMS — IMC", status: "computed", value: 33.79, unit: "kg/m2", classification: "Obese class I", source_refs: ["WHO-BMI"] },
    { score_id: "minipiers_2014", name: "miniPIERS", status: "computed", probability: 0.137046, threshold: 0.25, positive_test: false, source_refs: [] },
    { score_id: "rcog_vte_2026", name: "RCOG MTEV", min: 5, max: 45, complete: false, conclusions: [{ status: "indeterminate", detail: "l'intervalle [5 ; 45] chevauche les seuils 3 et 4" }], source_refs: [] },
    { score_id: "poseidon_2016", name: "POSEIDON", status: "computed", group: "4", source_label: "POSEIDON group 4", source_refs: [] },
    { score_id: "figo_gtn_2026", name: "FIGO", status: "not_triggered", source_refs: [] },
  ]));
  const par = Object.fromEntries(v.scores.map((s) => [s.id, s]));
  assert.equal(par.figo_gtn_2026, undefined, "score non déclenché : non affiché");
  assert.equal(par.who_bmi_2000.resultat, "33.79 kg/m2 · Obese class I");
  assert.match(par.minipiers_2014.resultat, /probabilité 13,7 % \(seuil 25 %, test négatif\)/);
  assert.match(par.rcog_vte_2026.resultat, /entre 5 et 45 points \(facteurs non documentés\)/);
  assert.equal(par.rcog_vte_2026.doublonAssist, "VTE_RCOG");
  assert.equal(par.poseidon_2016.doublonAssist, "POSEIDON");
  assert.match(blocContexteMoteur(v, []), /Scores du moteur clinique/);
  const reco = vueDepuisEvaluation({ ...evaluation([{ score_id: "rcog_vte_2026", name: "RCOG MTEV", min: 4, max: 4, source_refs: [] }]), recommendations: [{ rule_id: "rcog_vte_2026", message: "Prophylaxie à discuter.", quotes: [] }] });
  assert.equal(reco.recommandations[0].titre, "RCOG MTEV", "une recommandation issue d'un score porte le nom du score");
});

test("Assist duplicates are removed only for the scores the engine actually evaluated; report and overall risk recomputed", () => {
  const r = runAssist(profil);
  assert.ok(r.executed.some((s) => s.score_name === "VTE_RCOG"));
  const sans = retirerDoublonsMoteur(r, ["VTE_RCOG", "BMI_Classification"]);
  assert.ok(!sans.executed.some((s) => s.score_name === "VTE_RCOG" || s.score_name === "BMI_Classification"));
  assert.ok(sans.executed.some((s) => s.score_name === "POSEIDON"), "score non couvert par le moteur : gardé");
  assert.ok(!sans.alerts.some((s) => s.score_name === "VTE_RCOG"));
  assert.ok(!sans.report.priority_actions.some((a) => a.startsWith("[VTE_RCOG]")));
  assert.equal(retirerDoublonsMoteur(r, []), r, "moteur indisponible : Assist intact (secours)");
});

test("chat context: a score given by the engine is not repeated by Assist", () => {
  const d = { id: "s", specialite: "obst", ec_poids: "90", ec_taille: "165" };
  assert.match(buildDossierContextForIa(d), /\[BMI_Classification\]/);
  const ctx = buildDossierContextForIa(d, { blocRegles: "--- Règles cliniques HawaeMD (moteur clinique) ---", scoresAssistCouverts: ["BMI_Classification"] });
  assert.doesNotMatch(ctx, /\[BMI_Classification\]/);
});
