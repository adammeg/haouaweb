// Moteur de règles : logique à trois valeurs, dépendances, versions, gouvernance, suppressions, incrémental.
import test from "node:test";
import assert from "node:assert/strict";
import { RuleRegistry, evaluateRules, snapshotFromInputs, RULE_CATALOG } from "../src/lib/rules/index.ts";
import { evaluate, newTrace } from "../src/lib/rules/conditions.ts";
import { checkDecision } from "../src/lib/rules/governance.ts";

const snap = (facts) => snapshotFromInputs(facts, "2026-12-04");
const ctx = (facts) => ({ snapshot: snap(facts), outcomes: {} });
const clone = (id) => structuredClone(RULE_CATALOG.find((r) => r.id === id));

test("three-valued logic: missing data is UNKNOWN, never FALSE", () => {
  const sev = { fact: "sbp", op: ">=", threshold: "bp.severe.sbp" };
  assert.equal(evaluate(sev, ctx({}), newTrace()), "UNKNOWN");
  assert.equal(evaluate(sev, ctx({ sbp: { value: 150 } }), newTrace()), "FALSE");
  assert.equal(evaluate({ any: [sev, { fact: "dbp", op: ">=", threshold: "bp.severe.dbp" }] }, ctx({ sbp: { value: 150 } }), newTrace()), "UNKNOWN");
  assert.equal(evaluate({ any: [sev, { fact: "dbp", op: ">=", threshold: "bp.severe.dbp" }] }, ctx({ dbp: { value: 112 } }), newTrace()), "TRUE");
  assert.equal(evaluate({ all: [sev, { fact: "dbp", op: ">=", threshold: "bp.severe.dbp" }] }, ctx({ sbp: { value: 150 } }), newTrace()), "FALSE");
  assert.equal(evaluate({ not: sev }, ctx({}), newTrace()), "UNKNOWN");
  assert.equal(evaluate({ fact: "pregnancy", status: ["confirmed"] }, ctx({}), newTrace()), "UNKNOWN");
  assert.equal(evaluate({ fact: "pregnancy", status: ["confirmed"] }, ctx({ pregnancy: { value: false } }), newTrace()), "FALSE");
  const tr = newTrace();
  evaluate({ all: [sev, { fact: "hb", op: "<", threshold: "hb.severe.pregnancy" }] }, ctx({ sbp: { value: 170 } }), tr);
  assert.deepEqual([...tr.missing], ["hb"]);
});

test("a unit or operator mismatch with the threshold registry is an error, never a silent comparison", () => {
  assert.throws(() => evaluate({ fact: "sbp", op: ">=", threshold: "bp.severe.sbp" }, ctx({ sbp: { value: 21, unit: "cmHg" } }), newTrace()), /unité/);
  assert.throws(() => evaluate({ fact: "sbp", op: ">", threshold: "bp.severe.sbp" }, ctx({ sbp: { value: 170 } }), newTrace()), /opérateur/);
  // Dans le moteur : la règle critique en erreur remonte comme alerte (situation non exclue).
  const res = evaluateRules(snap({ pregnancy: { value: true }, sbp: { value: 21, unit: "cmHg" }, dbp: { value: 15, unit: "cmHg" } }), new RuleRegistry(RULE_CATALOG));
  const f = res.trace.find((x) => x.ruleId === "OBS-HTA-001");
  assert.equal(f.outcome, "error");
  assert.ok(res.safety.alerts.some((a) => a.ruleId === "OBS-HTA-001" && /erreur/.test(a.title)));
});

test("schema check rejects a rule without source, without missing-data test case or with an undeclared threshold", () => {
  const r = clone("OBS-ANE-001");
  r.references = [];
  r.tests = r.tests.filter((t) => t.expect !== "indeterminate");
  r.thresholds = [];
  assert.throws(() => new RuleRegistry([r]), (e) => /pas de source/.test(e.message) && /indéterminé/.test(e.message) && /non déclaré/.test(e.message));
});

test("dependencies are evaluated first and cycles are rejected", () => {
  const reg = new RuleRegistry(RULE_CATALOG);
  const order = reg.order();
  assert.ok(order.indexOf("OBS-DG-002") < order.indexOf("OBS-DG-001"));
  assert.ok(order.indexOf("OBS-HTA-001") < order.indexOf("OBS-HTA-002"));
  const a = clone("OBS-ANE-001");
  a.dependsOn = ["OBS-ANE-002"];
  assert.throws(() => new RuleRegistry([a, clone("OBS-ANE-002")]), /cycle/);
});

test("versions: a published version is immutable; a new version and a traced rollback are possible", () => {
  const reg = new RuleRegistry(RULE_CATALOG);
  assert.throws(() => reg.register(clone("OBS-COL-001"), "auteur", "doublon de version"), /déjà enregistrée/);
  const v2 = clone("OBS-COL-001");
  v2.version = "1.1.0";
  v2.limitations = [...v2.limitations, "Nouvelle limite documentée."];
  reg.register(v2, "auteur", "ajout d'une limite");
  assert.equal(reg.get("OBS-COL-001").version, "1.1.0");
  assert.throws(() => reg.rollback("OBS-COL-001", "1.0.0", "admin", ""), /justification/);
  reg.rollback("OBS-COL-001", "1.0.0", "admin", "retour arrière après relecture");
  assert.equal(reg.get("OBS-COL-001").version, "1.0.0");
  assert.deepEqual(reg.allVersions("OBS-COL-001").map((r) => r.version), ["1.0.0", "1.1.0"]);
  assert.equal(reg.changes.at(-1).action, "rollback");
  assert.ok(Object.isFrozen(reg.get("OBS-COL-001")));
});

test("governance: transitions, roles, justification and the four-eyes rule", () => {
  const base = { ruleId: "OBS-HTA-001", version: "1.0.0", at: "2026-12-05T10:00:00Z", justification: "relu sur la source ESC 2025" };
  assert.throws(() => checkDecision("UNDER_REVIEW", { ...base, by: "x", role: "author", to: "APPROVED", referencesVerified: true, testsPassed: true }), /rôle/);
  assert.throws(() => checkDecision("UNDER_REVIEW", { ...base, by: "dr", role: "clinical_reviewer", to: "ACTIVE" }), /interdite/);
  assert.throws(() => checkDecision("UNDER_REVIEW", { ...base, by: "dr", role: "clinical_reviewer", to: "APPROVED", testsPassed: true }), /références/);
  assert.throws(() => checkDecision("UNDER_REVIEW", { ...base, by: "dr", authoredBy: "dr", role: "clinical_reviewer", to: "APPROVED", referencesVerified: true, testsPassed: true }), /propre règle/);
  assert.throws(() => checkDecision("UNDER_REVIEW", { ...base, justification: "ok", by: "dr", role: "clinical_reviewer", to: "APPROVED", referencesVerified: true, testsPassed: true }), /justification/);
  assert.throws(() => checkDecision("DEPRECATED", { ...base, by: "dr", role: "clinical_reviewer", to: "UNDER_REVIEW" }), /interdite/);

  const journal = [
    { ...base, by: "relecteur", role: "clinical_reviewer", to: "APPROVED", referencesVerified: true, testsPassed: true },
    { ...base, at: "2026-12-05T10:05:00Z", by: "admin", role: "rule_admin", to: "ACTIVE", justification: "activation après approbation" },
  ];
  const reg = new RuleRegistry(RULE_CATALOG, journal);
  assert.equal(reg.status("OBS-HTA-001").status, "ACTIVE");
  assert.equal(reg.status("OBS-HTA-001").history.length, 2);
  const res = evaluateRules(snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 } }), reg);
  const f = res.findings.find((x) => x.ruleId === "OBS-HTA-001");
  assert.ok(f?.actionable, "an ACTIVE rule on validated data is actionable");
  assert.equal(res.safety.highest, "CRITICAL");
  // Même donnée non validée (import) : non actionnable, « suspecté ».
  const res2 = evaluateRules(snap({ pregnancy: { value: true }, sbp: { value: 170, validated: false, status: "suspected" }, dbp: { value: 100 } }), reg);
  const f2 = res2.findings.find((x) => x.ruleId === "OBS-HTA-001");
  assert.equal(f2.certainty, "suspected");
  assert.equal(f2.actionable, false);
  // Suspension : plus aucune alerte ni recommandation de cette règle.
  const reg3 = new RuleRegistry(RULE_CATALOG, [...journal, { ...base, at: "2026-12-06T08:00:00Z", by: "relecteur", role: "clinical_reviewer", to: "SUSPENDED", justification: "suspendue pendant la mise à jour ESC" }]);
  const res3 = evaluateRules(snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 } }), reg3);
  assert.ok(!res3.findings.some((x) => x.ruleId === "OBS-HTA-001"));
  assert.ok(!res3.safety.alerts.some((a) => a.ruleId === "OBS-HTA-001"));
  // Journal incohérent : refusé au chargement.
  assert.throws(() => new RuleRegistry(RULE_CATALOG, [journal[1]]), /interdite/);
});

test("suppressions: refused for CRITICAL, require a justification, always logged", () => {
  const reg = new RuleRegistry(RULE_CATALOG);
  const facts = snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 }, hb: { value: 100 } });
  const at = "2026-12-04T10:00:00Z";
  const res = evaluateRules(facts, reg, {
    suppressions: [
      { ruleId: "OBS-HTA-001", justification: "déjà hospitalisée en salle de naissance", by: "dr", at },
      { ruleId: "OBS-ANE-002", justification: "x", by: "dr", at },
    ],
  });
  assert.deepEqual(res.suppressionLog.map((s) => [s.ruleId, s.applied]), [["OBS-HTA-001", false], ["OBS-ANE-002", false]]);
  assert.ok(res.safety.alerts.some((a) => a.ruleId === "OBS-HTA-001"), "critical alert still present");
  const ok = evaluateRules(facts, reg, { suppressions: [{ ruleId: "OBS-ANE-002", justification: "anémie connue, traitement en cours", by: "dr", at }] });
  const f = ok.trace.find((x) => x.ruleId === "OBS-ANE-002");
  assert.equal(f.suppressed.by, "dr");
  assert.equal(f.outcome, "triggered", "suppression hides nothing from the trace");
});

test("incremental re-evaluation recomputes only rules whose facts changed, and flags findings that disappear", () => {
  const reg = new RuleRegistry(RULE_CATALOG);
  const s1 = snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 }, hb: { value: 100 } });
  const r1 = evaluateRules(s1, reg);
  const s2 = snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 }, hb: { value: 118 } });
  const r2 = evaluateRules(s2, reg, { previous: { snapshot: s1, result: r1 } });
  assert.ok(r2.metrics.rulesReused >= 5, `reused ${r2.metrics.rulesReused}`);
  assert.ok(r2.metrics.rulesEvaluated <= 3, `evaluated ${r2.metrics.rulesEvaluated}`);
  assert.equal(r2.trace.find((f) => f.ruleId === "OBS-ANE-002").outcome, "not_triggered");
  assert.ok(r2.conflicts.some((c) => c.kind === "invalidated_by_new_data" && c.rules[0] === "OBS-ANE-002" && c.resolution.status === "resolved"));
  // Donnée devenue illisible : la constatation ne disparaît pas en silence.
  const s3 = snap({ pregnancy: { value: true }, sbp: { value: 170 }, dbp: { value: 100 } });
  const r3 = evaluateRules(s3, reg, { previous: { snapshot: s1, result: r1 } });
  const c = r3.conflicts.find((x) => x.kind === "invalidated_by_new_data" && x.rules[0] === "OBS-ANE-002");
  assert.equal(c.resolution.status, "unresolved");
  assert.ok(c.escalateToPhysician);
  // Résultat identique avec et sans incrémental.
  const full = evaluateRules(s2, reg);
  assert.deepEqual(r2.trace.map((f) => [f.ruleId, f.outcome]), full.trace.map((f) => [f.ruleId, f.outcome]));
});

test("subsumption is declared, justified and keeps both findings visible", () => {
  const res = evaluateRules(snap({ pregnancy: { value: true }, hb: { value: 60 } }), new RuleRegistry(RULE_CATALOG));
  const mild = res.trace.find((f) => f.ruleId === "OBS-ANE-002");
  assert.equal(mild.outcome, "triggered");
  assert.equal(mild.subsumedBy.rule, "OBS-ANE-001");
  const c = res.conflicts.find((x) => x.kind === "subsumption");
  assert.match(c.resolution.justification, /sous-ensemble/);
  assert.equal(res.safety.highest, "HIGH");
});

test("the result identifies its snapshot, versions and timing", () => {
  const s = snap({ pregnancy: { value: true }, hb: { value: 60 } });
  const res = evaluateRules(s, new RuleRegistry(RULE_CATALOG), { at: new Date("2026-12-04T09:00:00Z") });
  assert.equal(res.snapshotId, s.snapshotId);
  assert.match(res.catalogVersion, /^rules-[0-9a-f]{8}$/);
  assert.equal(res.evaluatedAt, "2026-12-04T09:00:00.000Z");
  assert.equal(res.metrics.rulesConsidered, RULE_CATALOG.length);
  assert.equal(snap({ hb: { value: 60 }, pregnancy: { value: true } }).snapshotId, s.snapshotId, "stable hash, key order independent");
});
