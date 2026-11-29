import test from "node:test";
import assert from "node:assert/strict";
import { scoreAspirine } from "../src/lib/assist/scores-obst.ts";
import { FACTEURS_PE, SEUILS_ASPIRINE, ESC_2025_T15, ESC_2025_ASPIRINE } from "../src/lib/workflow/facteurs-aspirine.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";
import { estAffichable, versSuggestion } from "../src/lib/workflow/suggestions.ts";
import { buildDossierContextForIa as buildDossierContext } from "../src/lib/ia/build-dossier-context.ts";
import { anonymizePatient } from "../src/lib/training/anonymize.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const flat = (s) => s.replace(/\s+/g, " ");

test("every factor and the rule are those printed in ESC 2025 (RAG)", () => {
  const t15 = flat(unit(ESC_2025_T15.ragId).text);
  const high = t15.slice(t15.indexOf("High risk factors"), t15.indexOf("Moderate risk factors"));
  const moderate = t15.slice(t15.indexOf("Moderate risk factors"));
  for (const f of FACTEURS_PE) assert.ok((f.niveau === "eleve" ? high : moderate).includes(f.intituleSource), `${f.id} (${f.niveau})`);
  assert.equal(FACTEURS_PE.filter((f) => f.niveau === "eleve").length, 6);
  assert.equal(FACTEURS_PE.filter((f) => f.niveau === "modere").length, 6);
  const rule = unit(ESC_2025_ASPIRINE.ragId).text;
  assert.match(rule, /75–150 mg daily/);
  assert.match(rule, /at least one high-risk factor or two moderate-risk factors/);
  assert.match(rule, /from weeks 12 to 36\/37/);
  assert.deepEqual([SEUILS_ASPIRINE.minEleves, SEUILS_ASPIRINE.minModeres, SEUILS_ASPIRINE.age, SEUILS_ASPIRINE.imc, SEUILS_ASPIRINE.intervalleAnnees], [1, 2, 40, 35, 10]);
});

const base = {
  is_pregnant: true, gestational_age_weeks: 10, age: 30, parity: 1, bmi_booking: 24, previous_hypertensive_pregnancy: false, chronic_hypertension: false,
  diabetes_type1: false, diabetes_type2: false, sle: false, antiphospholipid: false, conception_method: "Spontanée", pregnancy_interval_years: 3,
  family_pe: false, multiple_pregnancy: false,
};

test("1 high or 2 moderate factors → aspirin", () => {
  assert.equal(scoreAspirine({ ...base }).risk_level, "low");
  const high = scoreAspirine({ ...base, chronic_hypertension: true });
  assert.equal(high.risk_level, "high");
  assert.match(high.recommended_actions[0], /75-150 mg\/j à débuter à 12 SA/);
  assert.equal(scoreAspirine({ ...base, conception_method: "FIV / ICSI" }).risk_level, "high", "ART is a high factor in ESC 2025");
  const one = scoreAspirine({ ...base, parity: 0 });
  assert.equal(one.risk_level, "low");
  assert.match(one.interpretation, /1 facteur modéré : Nulliparité/);
  const two = scoreAspirine({ ...base, parity: 0, bmi_booking: 36, gestational_age_weeks: 20 });
  assert.equal(two.risk_level, "intermediate");
  assert.match(two.recommended_actions[0], /de 12 à 36-37 SA/);
  assert.equal(scoreAspirine({ ...base, age: 39, bmi_booking: 34.9, pregnancy_interval_years: 10 }).risk_level, "low", "thresholds: ≥ 40, ≥ 35, > 10");
  assert.equal(scoreAspirine({ ...base, age: 40, pregnancy_interval_years: 10.5 }).risk_level, "intermediate");
  assert.equal(scoreAspirine({ ...base, gestational_age_weeks: 37 }), null);
  assert.equal(scoreAspirine({ ...base, is_pregnant: false }), null);
});

test("missing data: indication shown if reached, otherwise insufficient", () => {
  const miss = scoreAspirine({ ...base, family_pe: null });
  assert.equal(miss.risk_level, "unknown");
  assert.ok(miss.missing_inputs.includes("family_pe"));
  const reached = scoreAspirine({ ...base, sle: true, family_pe: null });
  assert.equal(reached.risk_level, "high");
  assert.match(reached.disclaimer, /Maladie rénale chronique/);
  assert.ok(estAffichable(versSuggestion(reached)));
});

test("dossier fields feed the profile (interval, booking BMI, hypertensive history)", () => {
  const p = profileFromSnapshot({ id: "x", specialite: "obst", o_atcd_pe: "non", o_atcd_hta_gross: "oui", fam_pe: "non", imc: "36", o_date_dernier_acc: "2014-05-01", o_ddr: "2026-06-01" });
  assert.equal(p.previous_hypertensive_pregnancy, true);
  assert.equal(p.family_pe, false);
  assert.equal(p.bmi_booking, 36);
  assert.ok(p.pregnancy_interval_years > 12 && p.pregnancy_interval_years < 12.2);
  assert.equal(profileFromSnapshot({ id: "y", specialite: "obst", o_atcd_pe: "non" }).previous_hypertensive_pregnancy, null);
  assert.equal(profileFromSnapshot({ id: "z", specialite: "obst", o_atcd_pe: "non", o_atcd_hta_gross: "non" }).previous_hypertensive_pregnancy, false);
});

test("violence screening never leaves the dossier", () => {
  const d = { id: "v", specialite: "obst", nom: "X", prenom: "Y", o_violences: "oui", o_soutien_social: "isolee", o_desir: "desiree" };
  const ctx = JSON.stringify(buildDossierContext(d));
  assert.ok(!/violence/i.test(ctx) && !ctx.includes("o_violences"));
  assert.match(ctx, /Soutien social/);
  const rec = anonymizePatient("doc", "u", d, 0);
  assert.ok(!("o_violences" in rec.clinical));
  assert.equal(rec.clinical.o_soutien_social, "isolee");
});
