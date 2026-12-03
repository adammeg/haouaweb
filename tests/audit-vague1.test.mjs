import test from "node:test";
import assert from "node:assert/strict";
import { calcHRP, HRP_DEFAULT } from "../src/lib/scores/hrp.ts";
import { calcRPM, RPM_DEFAULT } from "../src/lib/scores/rpm.ts";
import { calcApgar, APGAR_DEFAULT } from "../src/lib/scores/apgar.ts";
import { calcManning, MANNING_DEFAULT } from "../src/lib/scores/manning.ts";
import { calcCTG, CTG_DEFAULT } from "../src/lib/scores/ctg.ts";
import { calcROMA, ROMA_DEFAULT } from "../src/lib/scores/roma.ts";
import { scoreGDM } from "../src/lib/assist/scores-cross.ts";

test("HRP: Sher grade 2 for a living fetus whatever the FHR; grade 3b needs coagulopathy", () => {
  assert.equal(calcHRP(HRP_DEFAULT), null, "nothing before the clinical picture is chosen");
  assert.equal(calcHRP({ ...HRP_DEFAULT, tableau: "vivant" }).label, "HRP grade 2");
  assert.equal(calcHRP({ ...HRP_DEFAULT, tableau: "retrospectif" }).label, "HRP grade 1");
  assert.equal(calcHRP({ ...HRP_DEFAULT, tableau: "mfiu", fibrinogen: 3 }).label, "HRP grade 3a");
  assert.equal(calcHRP({ ...HRP_DEFAULT, tableau: "mfiu", fibrinogen: 1.5 }).label, "HRP grade 3b");
});

test("RPM: pooling confirms, nitrazine is gone, IGFBP-1/PAMG-1 negative makes it unlikely (NICE NG25)", () => {
  const base = { ...RPM_DEFAULT, sa: 30 };
  assert.ok(!("nitrazine" in RPM_DEFAULT));
  assert.equal(calcRPM({ ...base, speculum: "vu" }).value, "RPM confirmée");
  assert.equal(calcRPM({ ...base, testBio: "positif" }).value, "RPM probable");
  assert.equal(calcRPM({ ...base, speculum: "nonvu", testBio: "negatif" }).value, "RPM peu probable");
  assert.match(calcRPM(base).interpretation, /nitrazine/);
});

test("RPM: intra-uterine infection follows ACOG CO 712", () => {
  const base = { ...RPM_DEFAULT, sa: 30, speculum: "vu" };
  assert.equal(calcRPM({ ...base, temp: 39.2 }).level, "critical", "fever ≥ 39 °C alone");
  assert.equal(calcRPM({ ...base, temp: 38.4 }).level, "high", "38–38.9 °C alone is not enough");
  assert.equal(calcRPM({ ...base, temp: 38.4, hyperleucocytose: true }).level, "critical");
  assert.equal(calcRPM({ ...base, temp: 38.4, liquidePurulent: true }).level, "critical");
});

test("Apgar and Manning show nothing until every item is scored; Apgar never prescribes resuscitation", () => {
  assert.equal(calcApgar(APGAR_DEFAULT), null);
  assert.equal(calcManning(MANNING_DEFAULT), null);
  const un = { rcf: 2, resp: 1, tonus: 1, react: 1, color: 0 };
  const r = calcApgar({ one: un, five: { rcf: 2, resp: 1, tonus: 1, react: 1, color: 1 } });
  assert.match(r.value, /5\/10 \(1 min\) — 6\/10 \(5 min\)/);
  assert.doesNotMatch(r.interpretation, /Réanimation néonatale (nécessaire|urgente)/);
  assert.match(r.interpretation, /NICE NG235, 1\.11\.1/);
});

test("CTG FIGO 2015: duration criteria decide between suspicious and pathological", () => {
  const base = { ...CTG_DEFAULT, fcf: 140 };
  assert.equal(calcCTG({ ...base, varia: "sinusoidal", dureeVariaLt5: 20 }).label, "SUSPECT");
  assert.equal(calcCTG({ ...base, varia: "sinusoidal", dureeVariaLt5: 35 }).label, "PATHOLOGIQUE");
  assert.equal(calcCTG({ ...base, decel: "tardives_prolongees", dureeDecel: 25 }).label, "SUSPECT");
  assert.equal(calcCTG({ ...base, decel: "tardives_prolongees", dureeDecel: 35 }).label, "PATHOLOGIQUE");
  assert.equal(calcCTG({ ...base, varia: "lt5", dureeVariaLt5: 10, decel: "tardives_prolongees", dureeDecel: 25 }).label, "PATHOLOGIQUE", "> 20 min with reduced variability");
  assert.equal(calcCTG({ ...base, decel: "prolongee_unique", dureeDecel: 4 }).label, "SUSPECT");
  assert.equal(calcCTG({ ...base, decel: "prolongee_unique", dureeDecel: 6 }).label, "PATHOLOGIQUE");
  assert.equal(calcCTG({ ...base, decel: "non_repetees" }).label, "NORMAL");
});

test("ROMA needs the menopausal status", () => {
  assert.equal(calcROMA({ ...ROMA_DEFAULT, ca125: 40, he4: 80 }), null);
  assert.ok(calcROMA({ ...ROMA_DEFAULT, ca125: 40, he4: 80, postmenopause: false }));
});

test("gestational diabetes: one CNGOF-SFD factor is enough, a previous caesarean is not one", () => {
  const p = { is_pregnant: true, ogtt_fasting: null, ogtt_1h: null, ogtt_2h: null };
  const connu = { age: 30, bmi: 22, previous_gdm: false, family_diabetes: false };
  assert.equal(scoreGDM({ ...p, ...connu, age: 36 }).value, "HGPO requise", "age ≥ 35 alone");
  assert.equal(scoreGDM({ ...p, ...connu, bmi: 26 }).value, "HGPO requise", "BMI ≥ 25 alone");
  assert.equal(scoreGDM({ ...p, ...connu, previous_gdm: true }).value, "HGPO requise");
  assert.equal(scoreGDM({ ...p, ...connu, previous_cs: 2 }).value, "Non indiquée", "caesarean is not a risk factor");
  assert.equal(scoreGDM({ ...p, ...connu, family_diabetes: null }).value, "Non testé", "unknown factors are asked for");
  assert.match(scoreGDM({ ...p, ...connu, age: 36 }).recommended_actions[0], /24\+0 et 28\+0 SA/);
});
