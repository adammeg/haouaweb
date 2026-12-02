import test from "node:test";
import assert from "node:assert/strict";
import { scoreVTE } from "../src/lib/assist/scores-cross.ts";
import { FACTEURS_VTE, SEUILS_VTE, DOSES_HBPM, IMC_VTE, doseHbpm, RCOG_37A_2015_APL } from "../src/lib/workflow/cotation-vte.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";
import { estAffichable, versSuggestion } from "../src/lib/workflow/suggestions.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const flat = (s) => s.replace(/–/g, "-").replace(/\s+/g, " ");

test("every factor of the configuration has the printed label and score of the amended RCOG Appendix I in the RAG", () => {
  const t = flat(unit("RCOG-GTG37A-PS-K01").text);
  const lines = t.split(/ (?=- \[)/);
  for (const f of Object.values(FACTEURS_VTE)) {
    const line = lines.find((l) => l.includes(flat(f.intituleSource)));
    assert.ok(line, `${f.id}: label not found in the RAG annex`);
    assert.match(line, new RegExp(` : ${f.scoreImprime.replace("*", "\\*")}(\\s|$)`), `${f.id}: printed score ${f.scoreImprime}`);
    assert.equal(f.points, Number(f.scoreImprime[0]));
  }
  assert.equal(Object.keys(FACTEURS_VTE).length, 28, "the amended annex lists 28 factors");
  assert.match(t, /BMI 30-39 kg\/m2/);
  assert.deepEqual([IMC_VTE.classe1, IMC_VTE.classe2, IMC_VTE.classe3], [30, 40, 50]);
});

test("thresholds and doses are those of the RAG units", () => {
  assert.match(unit(SEUILS_VTE.antenatal_t1.source.ragId).text, /≥ 4 antenatally consider thromboprophylaxis from the first trimester/);
  assert.match(unit(SEUILS_VTE.antenatal_28.source.ragId).text, /score 3 antenatally consider thromboprophylaxis from 28 weeks/);
  assert.match(unit(SEUILS_VTE.postnatal.source.ragId).text, /≥ 2 postnatally consider thromboprophylaxis for at least 10 days/);
  const doses = flat(unit("RCOG-GTG37A-PS-K02").text);
  for (const [w, enox] of [["< 100 kg", "40 mg daily"], ["100-129 kg", "60 mg daily*"], ["130-169 kg", "80 mg daily*"], ["170+ kg", "0.6 mg/kg/day*"]])
    assert.ok(doses.includes(`${w} | ${enox}`), `${w} ${enox}`);
  assert.equal(DOSES_HBPM.length, 4);
  assert.equal(doseHbpm(99.9).enoxaparine, "40 mg/j");
  assert.equal(doseHbpm(100).enoxaparine, "60 mg/j*");
  assert.equal(doseHbpm(169).enoxaparine, "80 mg/j*");
  assert.equal(doseHbpm(170).enoxaparine, "0,6 mg/kg/j*");
  assert.equal(doseHbpm(null), null);
  assert.match(unit(RCOG_37A_2015_APL.ragId).text, /antiphospholipid antibodies are considered as risk factors for thrombosis in asymptomatic women/);
});

const base = {
  is_pregnant: true, age: 30, bmi: 23, weight_kg: 62, parity: 0, previous_vte: false, thrombophilia_high: false, thrombophilia_low: false,
  sle: false, antiphospholipid: false, smoking: false, multiple_pregnancy: false, family_vte: false, conception_method: "Spontanée",
  vte_varicose_veins: false, vte_comorbidity: false, hyperemesis: false, current_ohss: false,
  vte_current_infection: false, vte_immobility: false, vte_surgical: false,
};

test("scoring follows the amended annex", () => {
  assert.equal(scoreVTE({ ...base }).metadata.score, 0);
  assert.equal(scoreVTE({ ...base }).risk_level, "low");
  assert.equal(scoreVTE({ ...base, age: 35 }).metadata.score, 0, "> 35 years is strict");
  assert.equal(scoreVTE({ ...base, age: 36 }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, bmi: 39.9 }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, bmi: 40 }).metadata.score, 2);
  assert.equal(scoreVTE({ ...base, bmi: 52 }).metadata.score, 4);
  assert.equal(scoreVTE({ ...base, conception_method: "FIV / ICSI" }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, vte_current_infection: true }).metadata.score, 4);
  assert.equal(scoreVTE({ ...base, vte_immobility: true }).metadata.score, 4);
  assert.equal(scoreVTE({ ...base, vte_surgical: true }).metadata.score, 4);
  // anticorps antiphospholipides sans MTEV = thrombophilie à bas risque, jamais cotés deux fois
  assert.equal(scoreVTE({ ...base, antiphospholipid: true }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, antiphospholipid: true, thrombophilia_low: true }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, antiphospholipid: true, previous_vte: true }).metadata.score, 4);
  assert.equal(scoreVTE({ ...base, sle: true, vte_comorbidity: null }).metadata.score, 3, "known lupus counts when comorbidities are not filled");
  assert.equal(scoreVTE({ ...base, sle: true }).metadata.score, 0, "the comorbidity answer wins (lupus not active)");
  assert.equal(scoreVTE({ ...base, vte_comorbidity: true }).metadata.score, 3);
  assert.equal(scoreVTE({ ...base, previous_vte: true, previous_vte_surgery_only: true }).metadata.score, 3);
  assert.equal(scoreVTE({ ...base, previous_vte: true, previous_vte_surgery_only: false }).metadata.score, 4);
  assert.equal(scoreVTE({ ...base, vte_varicose_veins: true }).metadata.score, 1);
  assert.equal(scoreVTE({ ...base, hyperemesis: true }).metadata.score, 3);
  assert.equal(scoreVTE({ ...base, current_ohss: true }).metadata.score, 4);
  // les facteurs retirés ne comptent plus : HTA chronique, néphropathie, antécédent de césarienne, antécédent de SHO
  assert.equal(scoreVTE({ ...base, chronic_hypertension: true, chronic_kidney_disease: true, previous_cs: 2, previous_ohss: true }).metadata.score, 0);
});

test("thresholds drive the output and the dose follows the weight", () => {
  const t1 = scoreVTE({ ...base, age: 37, parity: 3, smoking: true, multiple_pregnancy: true });
  assert.equal(t1.metadata.score, 4);
  assert.equal(t1.risk_level, "high");
  assert.match(t1.interpretation, /dès le 1er trimestre/);
  assert.ok(t1.recommended_actions.some((a) => a.includes("énoxaparine 40 mg/j")));
  const w28 = scoreVTE({ ...base, thrombophilia_high: true, weight_kg: 110 });
  assert.equal(w28.risk_level, "intermediate");
  assert.match(w28.interpretation, /28 SA/);
  assert.ok(w28.recommended_actions.some((a) => a.includes("énoxaparine 60 mg/j*")));
  assert.ok(!JSON.stringify(scoreVTE({ ...base, previous_vte: true })).includes("contention"), "no unsourced action");
});

test("missing data and non-collected factors are explicit", () => {
  const low = scoreVTE({ ...base, family_vte: null });
  assert.equal(low.risk_level, "unknown");
  assert.ok(low.missing_inputs.includes("family_vte"));
  const hi = scoreVTE({ ...base, previous_vte: true, age: null });
  assert.ok(hi.missing_inputs.includes("previous_vte_surgery_only"));
  assert.equal(hi.risk_level, "high", "a threshold reached is shown even when other data are missing");
  assert.ok(hi.missing_inputs.includes("age"));
  assert.match(hi.disclaimer, /Score minimal/);
  assert.deepEqual(hi.metadata.facteurs_non_recueillis, [FACTEURS_VTE.preeclampsie.libelle]);
  assert.equal(scoreVTE({ ...base, hyperemesis: null }).risk_level, "unknown");
  assert.ok(scoreVTE({ ...base, hyperemesis: true }).metadata.notes.some((n) => /une semaine après sa résolution/.test(n)));
  assert.ok(hi.metadata.notes.some((n) => /épisode unique provoqué par une chirurgie majeure/.test(n)));
  assert.equal(scoreVTE({ ...base, is_pregnant: false }), null);
});

test("the VTE score passes the source gate", () => {
  const s = versSuggestion(scoreVTE({ ...base, previous_vte: true }));
  assert.ok(estAffichable(s));
  assert.ok(s.sources.some((x) => x.ragId === "RCOG-GTG37A-PS-K01"));
});

test("dossier fields feed the VTE profile", async () => {
  const { profileFromSnapshot } = await import("../src/lib/assist/profile.ts");
  const p = profileFromSnapshot({ id: "x", specialite: "obst", o_atcd_vte: "oui", o_vte_atcd_type: "chirurgie", o_vte_varices: "oui", o_vte_comorbidites: "non", o_hyperemese: "oui", o_sho_actuel: "non", fam_thrombose: "oui" });
  assert.deepEqual([p.previous_vte, p.previous_vte_surgery_only, p.vte_varicose_veins, p.vte_comorbidity, p.hyperemesis, p.current_ohss, p.family_vte], [true, true, true, false, true, false, true]);
  const empty = profileFromSnapshot({ id: "y", specialite: "obst" });
  assert.deepEqual([empty.previous_vte_surgery_only, empty.vte_varicose_veins, empty.hyperemesis, empty.current_ohss], [null, null, null, null]);
});
