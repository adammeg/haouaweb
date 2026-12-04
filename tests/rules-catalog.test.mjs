// Catalogue du moteur de règles : schéma, cas de test déclarés, sources confrontées mot pour mot au RAG vérifié.
import test from "node:test";
import assert from "node:assert/strict";
import { RULE_CATALOG, getRuleRegistry, runRuleTests, snapshotFromInputs, validateRule, THRESHOLDS, CONVENTIONS } from "../src/lib/rules/index.ts";
import { verifyRuleReferences } from "../src/lib/rules/rag-link.ts";
import { evaluateRules } from "../src/lib/rules/engine.ts";
import { GOVERNANCE_DECISIONS } from "../src/lib/rules/governance-decisions.ts";
import { SEUILS } from "../src/lib/workflow/seuils.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const registry = getRuleRegistry();

test("every rule passes the static schema check", () => {
  const ids = new Set(RULE_CATALOG.map((r) => r.id));
  for (const r of RULE_CATALOG) assert.deepEqual(validateRule(r, ids), [], r.id);
  assert.equal(ids.size, RULE_CATALOG.length, "duplicate rule id");
});

test("every declared test case passes (positive, negative and missing-data cases)", () => {
  let n = 0;
  for (const r of registry.current()) {
    for (const t of runRuleTests(registry, r.id, (facts) => snapshotFromInputs(facts, "2026-12-04"))) {
      n++;
      assert.ok(t.pass, `${r.id} — ${t.name}: expected ${t.expected}, got ${t.got}`);
    }
  }
  assert.ok(n >= 30, `only ${n} test cases`);
});

test("every reference exists in the verified RAG, its quote is verbatim, strength and level are those of the RAG", () => {
  const checks = verifyRuleReferences(registry.current(), bundle, new Date("2026-12-04T00:00:00Z"));
  assert.ok(checks.length >= RULE_CATALOG.length);
  for (const c of checks) assert.deepEqual(c.problems, [], `${c.ruleId} → ${c.ragId}`);
  for (const r of RULE_CATALOG) for (const ref of r.references) {
    const u = unit(ref.ragId);
    assert.equal(u.status, "VERIFIED", ref.ragId);
    assert.equal(ref.strength, u.grade ?? null, `${ref.ragId} strength`);
    assert.equal(ref.evidenceLevel, u.level ?? null, `${ref.ragId} level`);
  }
});

test("negative control: an altered quote, threshold or strength is rejected", () => {
  const r = structuredClone(RULE_CATALOG.find((x) => x.id === "OBS-HTA-001"));
  r.references[0].quote = r.references[0].quote.replace("160", "150");
  r.references[0].strength = "Classe IIa";
  const [c] = verifyRuleReferences([r], bundle);
  assert.ok(c.problems.some((p) => /extrait/.test(p)));
  assert.ok(c.problems.some((p) => /force/.test(p)));
  const missing = verifyRuleReferences([{ ...r, references: [{ ...r.references[0], ragId: "NOPE-1" }] }], bundle);
  assert.ok(missing[0].problems.includes("unité absente du RAG"));
});

test("every threshold quote is in its RAG unit and contains the value (or documents its unit conversion)", () => {
  const norm = (s) => s.replace(/\s+/g, " ");
  for (const t of Object.values(THRESHOLDS)) {
    const u = unit(t.ragId);
    assert.ok(u, `${t.id}: ${t.ragId} missing`);
    assert.ok(norm(u.text).includes(norm(t.quote)), `${t.id}: quote not in ${t.ragId}`);
    if (t.conversion) assert.ok(t.conversion.includes(String(t.value)), `${t.id}: conversion must state ${t.value}`);
    else assert.ok(t.quote.includes(String(t.value)), `${t.id}: ${t.value} not in quote`);
  }
  // Seuils du diabète gestationnel : repris du registre seuils.ts (une seule valeur dans l'application).
  assert.equal(THRESHOLDS["seuils.dg_hgpo_1h"].value, SEUILS.dg_hgpo_1h.valeur);
  assert.equal(THRESHOLDS["seuils.dg_glycemie_jeun"].ragId, SEUILS.dg_glycemie_jeun.source.ragId);
  // Les trois trimestres du tableau 3 de l'OMS donnent bien < 70 g/L pour l'anémie sévère.
  for (const tri of ["First", "Second", "Third"]) assert.match(unit("WHO-HB-CUTOFFS-2024-T3").text, new RegExp(`Pregnancy – ${tri} trimester \\| ≥1\\d\\d \\| [\\d–]+ \\| 70–\\d\\d \\| <70`));
  assert.equal(CONVENTIONS.trimester.validated, true, "trimester convention validated by the clinical reviewer on 2026-12-04");
  assert.match(CONVENTIONS.trimester.note, /sans unité du RAG/, "its lack of RAG source stays documented");
});

test("governance: both lots are approved then activated, with a traceable journal", () => {
  assert.equal(GOVERNANCE_DECISIONS.length, 2 * RULE_CATALOG.length);
  for (const r of registry.current()) {
    const st = registry.status(r.id);
    assert.equal(st.status, "ACTIVE", r.id);
    assert.deepEqual(st.history.map((h) => [h.from, h.to, h.role]), [["UNDER_REVIEW", "APPROVED", "clinical_reviewer"], ["APPROVED", "ACTIVE", "rule_admin"]], r.id);
    assert.equal(r.lastReviewDate, "2026-12-04", r.id);
  }
  for (const d of GOVERNANCE_DECISIONS.filter((x) => x.to === "APPROVED")) assert.notEqual(d.by, d.authoredBy, "four-eyes rule");
  const snap = snapshotFromInputs({ pregnancy: { value: true }, sbp: { value: 180 }, dbp: { value: 120 } });
  const res = evaluateRules(snap, registry);
  assert.equal(res.underReview.length, 0);
  const f = res.findings.find((x) => x.ruleId === "OBS-HTA-001");
  assert.ok(f.actionable);
  assert.equal(res.safety.alerts.find((a) => a.ruleId === "OBS-HTA-001").unvalidatedRule, false);
});

test("every critical rule has an urgency of « immediate » and every rule a documented limitation", () => {
  for (const r of RULE_CATALOG) {
    if (r.severity === "CRITICAL") assert.equal(r.urgency, "immediate", r.id);
    assert.ok(r.limitations.length, r.id);
    assert.ok(r.references.every((x) => x.lastVerified === "2026-12-04"), r.id);
  }
});
