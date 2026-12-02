import test from "node:test";
import assert from "node:assert/strict";
import { chronologie } from "../src/lib/workflow/chronologie.ts";

// Dossier SYNTHÉTIQUE : grossesse en cours, aucun examen saisi.
const d = { id: "g1", specialite: "obst", o_ddr: "2026-05-01" };

test("grossesse en cours : origine, DPA et bilans attendus apparaissent, marqués prévus", () => {
  const { elements } = chronologie(d, [], "2026-12-02");
  const origine = elements.find((e) => e.id === "jalon-g1-origine");
  const dpa = elements.find((e) => e.id === "jalon-g1-dpa");
  assert.equal(origine.date, "2026-05-01");
  assert.equal(dpa.date, "2027-02-05");
  assert.equal(dpa.prevu, true);
  const attendus = elements.filter((e) => e.nature === "attendu");
  assert.ok(attendus.length > 0);
  assert.ok(attendus.every((e) => e.prevu && e.episodes.length === 1));
  assert.ok(attendus.some((e) => e.detail.startsWith("En retard")));
});

test("sans grossesse en cours, aucun jalon n'est ajouté", () => {
  const { elements } = chronologie({ id: "x", specialite: "gyn" }, [], "2026-12-02");
  assert.equal(elements.filter((e) => e.nature === "jalon" || e.nature === "attendu").length, 0);
});
