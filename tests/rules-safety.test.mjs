// Couche de sécurité et validation des données, à partir de dossiers SYNTHÉTIQUES (aucune donnée réelle).
import test from "node:test";
import assert from "node:assert/strict";
import { RuleRegistry, RULE_CATALOG, buildFactSnapshot, evaluateRules, explain } from "../src/lib/rules/index.ts";
import { acknowledge, unacknowledged } from "../src/lib/rules/safety.ts";
import { hbToGL, glucoseToMmol, readBloodPressure } from "../src/lib/rules/units.ts";
import { crossCheckAssist } from "../src/lib/rules/assist-bridge.ts";
import { runAssist, profileFromSnapshot } from "../src/lib/assist/index.ts";

const reg = new RuleRegistry(RULE_CATALOG);
const terme = (origine) => ({ ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: origine, dateOrigineSA: origine, dpa: "2027-05-01", convention: "40SA", historique: [] });
const obst = (extra = {}) => ({ id: "synth-1", specialite: "obst", o_terme_obst: terme("2026-07-25"), updatedAt: "2026-12-04T08:00:00Z", ...extra });
const run = (d, asOf = "2026-12-04") => {
  const s = buildFactSnapshot(d, { asOf, now: new Date(`${asOf}T09:00:00Z`) });
  return { s, r: evaluateRules(s, reg, { at: new Date(`${asOf}T09:00:00Z`) }) };
};
const outcome = (r, id) => r.trace.find((f) => f.ruleId === id).outcome;

test("unit normalisation keeps the original value and never converts an ambiguous unit", () => {
  assert.deepEqual(hbToGL("9,8"), { ok: true, value: 98, unit: "g/L", original: { raw: "9,8", unit: "g/dL" } });
  assert.equal(hbToGL("98").ok, false);
  assert.equal(hbToGL("98").reason, "ambiguous_unit");
  assert.equal(glucoseToMmol("1.80").value, 10, "1,80 g/L = 10,0 mmol/L (180 mg/dL)");
  assert.equal(glucoseToMmol("1.53").value, 8.5);
  assert.equal(glucoseToMmol("5.3").reason, "ambiguous_unit");
  assert.deepEqual(readBloodPressure("16/11").cmHgProposal, { sbp: 160, dbp: 110 });
  assert.equal(readBloodPressure("90/140").reason, "impossible");
});

test("BP written in cmHg compatible with severe hypertension raises a CRITICAL data alert, not a silent miss", () => {
  const { s, r } = run(obst({ o_ta: "16/11" }));
  assert.equal(s.facts.sbp.status, "unknown");
  assert.equal(outcome(r, "OBS-HTA-001"), "indeterminate");
  const a = r.safety.alerts.find((x) => x.key === "data:bp_cmhg");
  assert.equal(a.severity, "CRITICAL");
  assert.ok(a.requiresAcknowledgment);
  assert.match(a.explanation, /160\/110 mmHg/);
  assert.equal(r.safety.highest, "CRITICAL");
});

test("severe BP in a pregnant patient: critical alert with traceable trigger and explanation", () => {
  const { r } = run(obst({ o_ta: "165/112" }));
  const a = r.safety.alerts.find((x) => x.ruleId === "OBS-HTA-001");
  assert.equal(a.severity, "CRITICAL");
  assert.deepEqual(a.trigger.map((t) => [t.id, t.value]).sort(), [["dbp", 112], ["pregnancy", true], ["sbp", 165]]);
  assert.ok(a.unvalidatedRule, "rule still under review: flagged as such");
  const e = explain(r.underReview.find((f) => f.ruleId === "OBS-HTA-001"), "academic");
  assert.match(e.why, /165 mmHg >= 160 mmHg/);
  assert.match(e.academic.quotes[0], /is an emergency/);
  assert.match(e.academic.evidence[0], /Classe I/);
  assert.match(e.action, /non validée/);
});

test("non-obstetric record: pregnancy is « not assessed », never « excluded »; a severe BP still surfaces", () => {
  const { s, r } = run({ id: "synth-2", specialite: "gyn", ec_ta: "172/104" });
  assert.equal(s.facts.pregnancy.status, "not_assessed");
  const f = r.trace.find((x) => x.ruleId === "OBS-HTA-001");
  assert.equal(f.outcome, "indeterminate");
  assert.ok(f.triggerMet);
  assert.ok(r.safety.alerts.some((a) => a.ruleId === "OBS-HTA-001" && /population à confirmer/.test(a.title)));
});

test("absent fetal heart with labour status unknown: critical alert « to confirm »", () => {
  const { r } = run(obst({ o_bcf: "abs" }));
  assert.equal(outcome(r, "OBS-BCF-001"), "indeterminate");
  const a = r.safety.alerts.find((x) => x.ruleId === "OBS-BCF-001");
  assert.equal(a.severity, "CRITICAL");
  assert.match(a.explanation, /in_labour/);
});

test("imported, unvalidated haemoglobin: finding is « suspected » and a data issue asks for validation", () => {
  const exam = { id: "e1", date: "2026-12-01", kind: "bio", values: { hb: "6.4" }, origin: "import" };
  const { s, r } = run(obst({ examens: [exam] }));
  assert.equal(s.facts.hb.value, 64);
  assert.equal(s.facts.hb.validated, false);
  assert.equal(s.facts.hb.status, "suspected");
  const f = r.trace.find((x) => x.ruleId === "OBS-ANE-001");
  assert.equal(f.outcome, "triggered");
  assert.equal(f.certainty, "suspected");
  assert.ok(f.requiresPhysicianConfirmation);
  assert.ok(s.issues.some((i) => i.kind === "unvalidated_import"));
  const validated = run(obst({ examens: [{ ...exam, valideLe: "2026-12-02", validePar: "dr" }] }));
  assert.equal(validated.r.trace.find((x) => x.ruleId === "OBS-ANE-001").certainty, "confirmed");
});

test("gestational age progresses with the evaluation date (temporal reasoning) and drives the trimester", () => {
  const d = obst({ examens: [{ id: "h", date: "2026-10-01", kind: "bio", values: { hb: "10.7" }, origin: "saisie" }] });
  const early = run(d, "2026-10-01"); // 9 SA + 5 j : 1er trimestre
  assert.equal(early.s.facts.trimester.value, 1);
  assert.equal(outcome(early.r, "OBS-ANE-002"), "triggered", "107 g/L < 110 g/L in the 1st trimester");
  const mid = run(d, "2026-12-04"); // 19 SA : 2e trimestre
  assert.equal(mid.s.facts.ga_days.value, 132);
  assert.equal(mid.s.facts.trimester.value, 2);
  assert.equal(outcome(mid.r, "OBS-ANE-002"), "not_triggered", "107 g/L ≥ 105 g/L in the 2nd trimester");
  assert.equal(mid.s.facts.trimester.derivation.validated, true, "trimester convention validated on 2026-12-04");
});

test("cervical length uses the gestational age AT THE MEASUREMENT, not today's", () => {
  const exam = { id: "c1", date: "2026-11-20", kind: "echo", values: { col: "21" }, origin: "saisie" }; // 17 SA
  const now = run(obst({ examens: [exam] }), "2027-01-20"); // aujourd'hui : 25 SA
  const f = now.s.facts.cervical_length;
  assert.equal(f.gaDaysAtObservation, 118);
  assert.equal(outcome(now.r, "OBS-COL-001"), "triggered");
  const late = run(obst({ examens: [{ ...exam, date: "2027-01-28" }] }), "2027-02-01"); // mesure à 26 SA
  assert.equal(outcome(late.r, "OBS-COL-001"), "not_triggered");
  const undated = run(obst({ o_col: "21" }));
  assert.equal(outcome(undated.r, "OBS-COL-001"), "indeterminate", "flat field without measurement date");
  assert.ok(undated.r.missingData.some((m) => m.fact === "cervical_length.terme_a_la_mesure"));
});

test("data validation flags inconsistencies without correcting them", () => {
  const { s } = run(obst({ o_terme: "30 SA", o_gest: "1", o_par: "2", o_ncs: "3", g_meno: "oui" }));
  const ids = s.issues.map((i) => i.id);
  for (const id of ["ga_mismatch", "parity_gt_gravidity", "cs_gt_parity", "pregnancy_vs_menopause"]) assert.ok(ids.includes(id), id);
  assert.equal(s.facts.ga_days.value, 132, "traced term kept, typed term not applied");
  const noTerm = run({ id: "synth-3", specialite: "obst", o_ta: "120/80" });
  assert.ok(noTerm.s.issues.some((i) => i.id === "ga_missing"));
});

test("critical alerts require acknowledgment and are escalated until acknowledged", () => {
  const { r } = run(obst({ o_ta: "170/100" }));
  const pending = unacknowledged(r.safety.alerts, r.evaluationId, []);
  assert.ok(pending.length >= 1);
  const ack = acknowledge(pending[0], r.evaluationId, "dr-synth", "Patiente adressée en salle de naissance");
  assert.equal(unacknowledged(r.safety.alerts, r.evaluationId, [ack]).length, pending.length - 1);
  assert.throws(() => acknowledge(pending[0], r.evaluationId, " "), /auteur/);
});

test("a critical alert is never downgraded by lower-severity findings", () => {
  const { r } = run(obst({ o_ta: "170/100", examens: [{ id: "h", date: "2026-12-01", kind: "bio", values: { hb: "10.0", hgpo0: "0.95" }, origin: "saisie" }] }));
  assert.equal(r.safety.highest, "CRITICAL");
  assert.equal(r.safety.alerts[0].severity, "CRITICAL");
  assert.ok(r.underReview.length >= 2);
  assert.equal(r.underReview[0].severity, "CRITICAL", "sorted by severity first");
});

test("disagreement between the rules engine and Hawae Assist is reported, not resolved", () => {
  const d = obst({ examens: [{ id: "c1", date: "2026-12-01", kind: "echo", values: { col: "25" }, origin: "saisie" }], o_col: "25", o_terme: "18 SA" });
  const { r } = run(d);
  assert.equal(outcome(r, "OBS-COL-001"), "triggered");
  const assist = runAssist(profileFromSnapshot(d));
  // Assist classe 25 mm « intermédiaire » (seuil < 25 mm) : pas d'opposition franche, aucun conflit inventé.
  assert.equal(assist.executed.find((x) => x.score_name === "Preterm_CL_Risk").risk_level, "intermediate");
  assert.ok(!crossCheckAssist(r, assist).some((c) => c.rules.includes("OBS-COL-001")));
  // Opposition franche (score « faible » alors que la règle se déclenche) : conflit non résolu, escaladé.
  const low = { ...assist, executed: assist.executed.map((x) => (x.score_name === "Preterm_CL_Risk" ? { ...x, risk_level: "low" } : x)) };
  const c = crossCheckAssist(r, low).find((x) => x.kind === "engine_disagreement");
  assert.equal(c.resolution.status, "unresolved");
  assert.ok(c.escalateToPhysician);
  assert.match(c.description, /NICE NG25/);
});

test("no identity data enters the fact snapshot", () => {
  const { s } = run(obst({ nom: "SYNTH", prenom: "Test", cin: "00000000", tel: "000", ddn: "1990-01-01", o_ta: "120/80" }));
  const json = JSON.stringify(s);
  for (const v of ["SYNTH", "00000000", "1990-01-01"]) assert.ok(!json.includes(v), v);
});

test("hCG change over 48 h is derived from two dated assays; other intervals and limit values are flagged, never extrapolated", () => {
  const assay = (id, date, v) => ({ id, date, kind: "bio", panel: "grossesse", values: { bhcg: v }, origin: "saisie" });
  const d = { id: "synth-pul", specialite: "obst", examens: [assay("h1", "2026-12-01", "1000"), assay("h2", "2026-12-03", "1200")] };
  const pul = { pregnancy_unknown_location: { value: true } };
  const s = buildFactSnapshot(d, { asOf: "2026-12-04", extra: pul });
  assert.equal(s.facts.hcg_change_48h.value, 20);
  assert.equal(s.facts.hcg.value, 1200);
  const r = evaluateRules(s, reg);
  assert.equal(r.trace.find((f) => f.ruleId === "EP-PUL-003").outcome, "triggered");
  assert.equal(r.trace.find((f) => f.ruleId === "EP-PUL-001").outcome, "not_triggered");
  // Sans le diagnostic de localisation indéterminée : seuil atteint, population à confirmer.
  const r0 = evaluateRules(buildFactSnapshot(d, { asOf: "2026-12-04" }), reg);
  const f0 = r0.trace.find((f) => f.ruleId === "EP-PUL-003");
  assert.equal(f0.outcome, "indeterminate");
  assert.ok(f0.triggerMet);
  // Intervalle de 3 jours : pas de variation « à 48 h ».
  const s3 = buildFactSnapshot({ ...d, examens: [assay("h1", "2026-11-30", "1000"), assay("h2", "2026-12-03", "1800")] }, { asOf: "2026-12-04", extra: pul });
  assert.equal(s3.facts.hcg_change_48h.status, "unknown");
  assert.ok(s3.issues.some((i) => i.id === "hcg_interval"));
  assert.equal(evaluateRules(s3, reg).trace.find((f) => f.ruleId === "EP-PUL-001").outcome, "indeterminate");
  // Valeur limite (+63 %) : aucune des trois règles, anomalie signalée.
  const s63 = buildFactSnapshot({ ...d, examens: [assay("h1", "2026-12-01", "1000"), assay("h2", "2026-12-03", "1630")] }, { asOf: "2026-12-04", extra: pul });
  assert.ok(s63.issues.some((i) => i.id === "hcg_boundary" && i.requiresPhysicianConfirmation));
  assert.ok(evaluateRules(s63, reg).trace.filter((f) => f.ruleId.startsWith("EP-PUL")).every((f) => f.outcome === "not_triggered"));
});

test("rules that are only indeterminate for lack of data are summarised as missing data, not shown as cards", () => {
  const { r } = run(obst({ o_ta: "120/80" }));
  assert.ok(!r.underReview.some((f) => f.outcome === "indeterminate" && !f.triggerMet));
  assert.ok(r.trace.some((f) => f.ruleId === "OBS-URG-001" && f.outcome === "indeterminate"), "still traced");
  assert.ok(r.missingData.some((m) => m.fact === "haemodynamic_instability" && m.neededBy.includes("OBS-URG-001")));
});

test("an emergency and a routine follow-up at the same time raise an urgency conflict resolved by the safety principle", () => {
  const assay = (id, date, v) => ({ id, date, kind: "bio", values: { bhcg: v }, origin: "saisie" });
  const d = obst({ examens: [assay("h1", "2026-12-01", "2000"), assay("h2", "2026-12-03", "600")] });
  const s = buildFactSnapshot(d, { asOf: "2026-12-04", extra: { pregnancy_unknown_location: { value: true }, haemodynamic_instability: { value: true } } });
  const r = evaluateRules(s, reg);
  const c = r.conflicts.find((x) => x.kind === "urgency_conflict");
  assert.deepEqual(c.rules, ["OBS-URG-001", "EP-PUL-002"]);
  assert.equal(c.resolution.method, "principe de sécurité");
  assert.equal(r.safety.highest, "CRITICAL");
});
