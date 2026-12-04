import test from "node:test";
import assert from "node:assert/strict";
import { IG_PFE, IG_PC, INTERGROWTH_TABLES } from "../src/lib/growth-curves/intergrowth-data.ts";
import { estimatePercentile } from "../src/lib/growth-curves/percentile-engine.ts";
import { computeDpaFromDdr, computeDdrFromDpa } from "../src/lib/documents/smart-fields.ts";
import { JOURS_DPA, ajouterJours } from "../src/lib/workflow/terme.ts";
import { buildObstCalendar } from "../src/lib/obst/obst-calendar-config.ts";
import { clesSante, effacerCopiesLocales, toutEnregistrer } from "../src/lib/storage/logout-cleanup.ts";
import { useSyncStatus } from "../src/stores/sync-status.ts";

test("estimated fetal weight reference is the INTERGROWTH table, never the head-circumference copy", () => {
  assert.notEqual(IG_PFE[30].p50, IG_PC[30].p50, "the old table was a copy of head circumference (mm)");
  assert.equal(estimatePercentile("pfe", 20, 300), null, "no reference before 22 weeks");
  assert.ok(estimatePercentile("pfe", 36, 2800));
  // Les autres tables ne sont pas des copies l'une de l'autre.
  const p50 = (t) => t[30]?.p50;
  const valeurs = Object.values(INTERGROWTH_TABLES).map(p50).filter((v) => v != null);
  assert.equal(new Set(valeurs).size, valeurs.length);
  assert.ok(IG_PC[40].p50 > 300 && IG_PC[40].p50 < 360);
});

test("one due-date convention everywhere: documents and calendar use workflow/terme", () => {
  assert.equal(computeDpaFromDdr("2026-03-29"), ajouterJours("2026-03-29", JOURS_DPA), "across the spring time change");
  assert.equal(computeDdrFromDpa(computeDpaFromDdr("2026-10-20")), "2026-10-20");
  assert.equal(computeDpaFromDdr("pas une date"), "");
  const { summary } = buildObstCalendar("2026-03-29");
  const iso = `${summary.dpa.getFullYear()}-${String(summary.dpa.getMonth() + 1).padStart(2, "0")}-${String(summary.dpa.getDate()).padStart(2, "0")}`;
  assert.equal(iso, ajouterJours("2026-03-29", JOURS_DPA));
});

test("logout clears only the four synced health stores of that doctor", () => {
  const removed = [];
  effacerCopiesLocales("d1", { removeItem: (k) => removed.push(k) });
  assert.deepEqual(removed, clesSante("d1"));
  assert.deepEqual(removed, ["hawae:doc:d1:hawae-md-v1", "hawae:doc:d1:hawae-modules-v1", "hawae:doc:d1:hawae-rdv-v1", "hawae:doc:d1:hawae-rappels-v1"]);
  effacerCopiesLocales(undefined, { removeItem: () => assert.fail("no doctor, nothing removed") });
});

test("logout never pushes or clears when the initial load did not succeed", async () => {
  for (const [state, clinical] of [["idle", "saved"], ["error", "saved"], ["saved", "idle"], ["saved", "error"]]) {
    useSyncStatus.setState({ state, clinical });
    assert.equal(await toutEnregistrer(), false, `${state}/${clinical}`);
  }
  useSyncStatus.setState({ state: "saved", clinical: "saved" });
  assert.equal(await toutEnregistrer(), true, "everything already confirmed by the server");
});
