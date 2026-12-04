// Bibliothèque de scénarios cliniques synthétiques (tests/fixtures/rules-scenarios.json) et mesures de performance.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { RuleRegistry, RULE_CATALOG, buildFactSnapshot, evaluateRules } from "../src/lib/rules/index.ts";
import { GOVERNANCE_DECISIONS } from "../src/lib/rules/governance-decisions.ts";

const lib = JSON.parse(readFileSync(new URL("./fixtures/rules-scenarios.json", import.meta.url), "utf8"));
const reg = new RuleRegistry(RULE_CATALOG, GOVERNANCE_DECISIONS);
const run = (sc) => evaluateRules(buildFactSnapshot(sc.dossier, { asOf: sc.asOf, now: new Date(`${sc.asOf}T09:00:00Z`) }), reg, { at: new Date(`${sc.asOf}T09:00:00Z`) });

for (const sc of lib.scenarios) {
  test(`${sc.id} — ${sc.titre}`, () => {
    const r = run(sc);
    for (const [rule, expected] of Object.entries(sc.attendu)) {
      assert.equal(r.trace.find((f) => f.ruleId === rule).outcome, expected, `${sc.id} ${rule}`);
    }
    assert.equal(r.safety.highest, sc.plusHauteSeverite, `${sc.id} highest severity`);
    assert.equal(r.underReview.length, 0, "every rule of the catalogue is ACTIVE");
    for (const f of r.findings) assert.equal(f.actionable, f.outcome === "triggered" && f.certainty === "confirmed", `${sc.id} ${f.ruleId}`);
  });
}

test("scenario library is synthetic and its clinical review status is explicit", () => {
  assert.equal(lib.revue_medicale, null, "update this assertion when a physician signs the review");
  for (const sc of lib.scenarios) assert.match(sc.dossier.id, /^sc\d\d$/);
});

test("performance: evaluation latency, incremental reuse, many patients", (t) => {
  const N = 2000;
  const snaps = lib.scenarios.map((sc) => buildFactSnapshot(sc.dossier, { asOf: sc.asOf }));
  const t0 = performance.now();
  for (let i = 0; i < N; i++) evaluateRules(snaps[i % snaps.length], reg);
  const meanMs = (performance.now() - t0) / N;
  const tb = performance.now();
  for (let i = 0; i < N; i++) buildFactSnapshot(lib.scenarios[i % lib.scenarios.length].dossier, { asOf: "2026-12-04" });
  const buildMs = (performance.now() - tb) / N;
  const first = evaluateRules(snaps[0], reg);
  const ti = performance.now();
  for (let i = 0; i < N; i++) evaluateRules(snaps[0], reg, { previous: { snapshot: snaps[0], result: first } });
  const incMs = (performance.now() - ti) / N;
  const heap = process.memoryUsage().heapUsed / 1048576;
  t.diagnostic(`evaluation: ${meanMs.toFixed(3)} ms/patient · facts: ${buildMs.toFixed(3)} ms · incremental (no change): ${incMs.toFixed(3)} ms · ${RULE_CATALOG.length} rules · heap ${heap.toFixed(0)} MB`);
  assert.ok(meanMs < 5, `mean ${meanMs} ms`);
  assert.ok(buildMs < 5, `facts ${buildMs} ms`);
  assert.equal(evaluateRules(snaps[0], reg, { previous: { snapshot: snaps[0], result: first } }).metrics.rulesEvaluated, 0);
});
