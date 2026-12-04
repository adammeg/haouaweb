// Alertes du dossier : tension, hémoglobine, glycémie et BCF viennent du moteur de règles (unification du 04/12/2026).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { computeMLAlerts } from "../src/lib/dossier/ml-alerts.ts";

const terme = { ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: "2026-07-25", dateOrigineSA: "2026-07-25", dpa: "2027-05-01", convention: "40SA", historique: [] };
const obst = (x = {}) => ({ id: "synth-alertes", specialite: "obst", motif: "Suivi", ec_ta: "120/80", o_terme_obst: terme, ...x });
const find = (alerts, re) => alerts.find((a) => re.test(a.title));

test("severe BP: one danger alert from the rule, with its source", () => {
  const a = computeMLAlerts(obst({ o_ta: "168/112" }));
  const hta = a.filter((x) => /160\/110/.test(x.title));
  assert.equal(hta.length, 1, "no duplicate alert");
  assert.equal(hta[0].level, "danger");
  assert.match(hta[0].sub, /ESC-CVD-PREG-2025-RT13-02/);
  assert.ok(!a.some((x) => /Critère de sévérité HTA/.test(x.title)), "old hard-coded alert removed");
});

test("BP written in cmHg is no longer converted silently: data alert asking for confirmation", () => {
  const a = computeMLAlerts(obst({ o_ta: "16/11" }));
  const x = find(a, /Donnée à confirmer/);
  assert.equal(x.level, "danger");
  assert.match(x.sub, /160\/110 mmHg/);
  assert.ok(!a.some((y) => /160\/110 mmHg pendant/.test(y.title) && !/confirmer/.test(y.title)));
});

test("haemoglobin, glucose and fetal heart alerts come from the rules", () => {
  const exams = [{ id: "b", date: "2026-12-01", kind: "bio", values: { hb: "6.5", hgpo0: "0.95", hgpo2: "1.20" }, origin: "saisie" }];
  const a = computeMLAlerts(obst({ examens: exams, o_bcf: "abs" }));
  assert.equal(find(a, /anémie sévère/i).level, "danger");
  assert.equal(find(a, /diabète gestationnel/i).level, "warn");
  const bcf = find(a, /BCF non perçus/);
  assert.equal(bcf.level, "danger");
  assert.match(bcf.title, /population à confirmer/);
  assert.ok(!a.some((x) => x.title === "BCF absents"), "old hard-coded alert removed");
});

test("alerts without a rule equivalent are kept unchanged", () => {
  const a = computeMLAlerts(obst({ motif: "", o_grp: "A-", o_maf: "dim" }));
  for (const t of ["Motif non renseigné", "Rhésus négatif — RAI non documentée", "MAF diminués"]) assert.ok(a.some((x) => x.title === t), t);
});

test("no hard-coded BP, haemoglobin or BCF threshold remains in ml-alerts.ts", () => {
  const src = readFileSync(new URL("../src/lib/dossier/ml-alerts.ts", import.meta.url), "utf8");
  for (const re of [/>= ?160/, /< ?7\b/, /o_bcf/, /parseBloodPressure/, /o_hb/]) assert.ok(!re.test(src), String(re));
});

test("a normal pregnancy visit raises no rule alert", () => {
  const a = computeMLAlerts(obst({ o_ta: "118/72", examens: [{ id: "b", date: "2026-12-01", kind: "bio", values: { hb: "12.1" }, origin: "saisie" }] }));
  assert.deepEqual(a.map((x) => x.title), []);
});
