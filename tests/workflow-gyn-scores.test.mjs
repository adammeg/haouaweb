import test from "node:test";
import assert from "node:assert/strict";
import { ORADS_CATEGORIES, ORADS_SOURCE, derniereOrads } from "../src/lib/workflow/orads.ts";
import { scoreORADS, scoreROMA, scoreADNEX } from "../src/lib/assist/scores-gyn.ts";
import { calcROMA, ROMA_THRESHOLDS } from "../src/lib/scores/roma.ts";
import { calcADNEX } from "../src/lib/scores/adnex.ts";
import { ANALYTES, ECHO_MEASURES } from "../src/lib/dossier/examens.ts";
import { ETAT_SOURCES } from "../src/lib/workflow/sources.ts";
import { estAffichable, versSuggestion } from "../src/lib/workflow/suggestions.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("O-RADS categories and risks are those of the RAG unit (ACR 2020)", () => {
  const t = unit(ORADS_SOURCE.ragId).text;
  for (const c of ORADS_CATEGORIES) assert.ok(t.includes(c.intituleSource), c.code);
  assert.deepEqual(ORADS_CATEGORIES.map((c) => c.risque), [null, null, "< 1 %", "1 % à < 10 %", "10 % à < 50 %", "≥ 50 %"]);
  const opts = (ECHO_MEASURES.orads ?? ANALYTES.orads).options.map((o) => o.value);
  assert.deepEqual(opts, ["0", "1", "2", "3", "4", "5"], "0 (incomplete) is now selectable");
});

test("O-RADS in Assist: latest dated echo, sourced, no conduct", () => {
  const d = { id: "x", examens: [
    { id: "a", date: "2026-10-01", kind: "echo", panel: "echo_pelvienne", values: { orads: "3" }, origin: "saisie" },
    { id: "b", date: "2026-11-20", kind: "echo", panel: "echo_pelvienne", values: { orads: "4" }, origin: "saisie" }] };
  assert.deepEqual(derniereOrads(d), { code: "4", date: "2026-11-20" });
  const s = scoreORADS({ orads_category: "4", orads_date: "2026-11-20" });
  assert.equal(s.risk_level, "intermediate");
  assert.match(s.interpretation, /10 % à < 50 %/);
  assert.deepEqual(s.recommended_actions, []);
  assert.ok(estAffichable(versSuggestion(s)));
  assert.equal(scoreORADS({ orads_category: null }), null);
  assert.equal(ETAT_SOURCES.ORADS_US.statut, "source_verifiee");
});

test("parity audit of duplicated calculators (documented, not silently changed)", () => {
  // ROMA : même équation et, désormais, mêmes seuils selon la technique ; sans technique, aucun seuil n'est choisi.
  for (const assay of ["roche", "abbott", "fujirebio"]) for (const post of [true, false]) {
    const a = scoreROMA({ ca125: 80, he4: 90, is_postmenopause: post, roma_assay: assay });
    const c = calcROMA({ ca125: 80, he4: 90, postmenopause: post, assay });
    assert.equal(a.value, c.value, "same probability");
    assert.equal(a.metadata.threshold, post ? ROMA_THRESHOLDS[assay].post : ROMA_THRESHOLDS[assay].pre, `${assay} ${post}`);
    assert.equal(a.risk_level === "high", c.level === "high", `same conclusion ${assay} ${post}`);
  }
  const noAssay = scoreROMA({ ca125: 80, he4: 90, is_postmenopause: true });
  assert.equal(noAssay.risk_level, "unknown");
  assert.ok(noAssay.missing_inputs.includes("roma_assay"));
  assert.match(ETAT_SOURCES.ROMA.note, /selon la technique/);
  // ADNEX : plus aucun calcul local (renvoi au calculateur officiel IOTA), ni dans Assist ni dans le calculateur.
  const p = { age: 50, ca125: 60, cyst_max_diameter_mm: 70, cyst_solid_pct: 30, cyst_papillary_projections: 2, cyst_acoustic_shadows: false, cyst_ascites: false, oncology_center: true };
  const a = scoreADNEX(p);
  assert.equal(a.score_name, "ADNEX_IOTA");
  assert.equal(a.value, null);
  assert.equal(a.risk_level, "unknown");
  assert.equal(a.metadata.source_url, "https://www.iotagroup.org/adnexmodel/");
  const c = calcADNEX({ age: 50, ca125: 60, cystMaxMm: 70, solidPct: 30, papillaryProjections: 2, acousticShadows: false, ascites: false, oncologyCenter: true });
  assert.equal(c.value, "IOTA");
  assert.ok(!/%<|\d+\.\d%/.test(c.interpretation), "no percentage");
  assert.equal(ETAT_SOURCES.ADNEX_IOTA.statut, "hors_rag");
  assert.equal(ETAT_SOURCES.ADNEX_Simplified, undefined);
});
