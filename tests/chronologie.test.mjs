import test from "node:test";
import assert from "node:assert/strict";
import { chronologie, episodesChrono } from "../src/lib/workflow/chronologie.ts";

const d = {
  id: "p1",
  specialite: "inf",
  examens: [
    { id: "a", date: "2025-03-10", kind: "bio", panel: "grossesse", values: { hb: "11" }, origin: "saisie" },
    { id: "b", date: "2026-06-15", kind: "echo", values: { cfa: "8" }, origin: "saisie" },
    { id: "c", date: "2026-11-25", kind: "bio", values: { tsh: "2" }, origin: "saisie" },
  ],
  g_episodes: [{ motif: "saignements", ouvertLe: "2026-01-05", closLe: "2026-02-01" }],
  pma_cycles: [
    { id: "c1", ouvertLe: "2026-06-01", technique: "icsi", closLe: "2026-07-01", issue: { code: "pas_de_grossesse", date: "2026-07-01" }, ponction: { date: "2026-06-20", ovocytes: 5 } },
  ],
  examensPrescrits: [{ id: "rx1", kind: "bio", panel: "grossesse", prescritLe: "2026-11-01", annuleLe: "2026-11-03T08:00:00Z" }],
};

test("episodes of the record, most recent first, with their dates", () => {
  const e = episodesChrono(d);
  assert.deepEqual(e.map((x) => [x.id, x.debut, x.fin]), [
    ["ep-p1-pma-c1", "2026-06-01", "2026-07-01"],
    ["ep-p1-gyn-saignements", "2026-01-05", "2026-02-01"],
  ]);
  assert.match(e[0].libelle, /Cycle PMA ICSI du .* \(clos le /);
  assert.match(e[1].libelle, /^Saignements anormaux/);
});

test("events are dated, sorted and attached to the episode that contains them", () => {
  const { elements } = chronologie(d, [{ id: "h1", date: "2026-01-20", data: { specialite: "gyn", g_motif_code: "saignements" } }]);
  assert.ok(elements.every((e, i) => i === 0 || elements[i - 1].date >= e.date), "most recent first");
  const par = Object.fromEntries(elements.map((e) => [e.id, e]));
  assert.deepEqual(par["ev-b"].episodes, ["ep-p1-pma-c1"], "an ultrasound during the cycle");
  assert.deepEqual(par["ev-c1-ponction"].episodes, ["ep-p1-pma-c1"]);
  assert.deepEqual(par["ev-a"].episodes, [], "an exam before any known episode is not filed in the current one");
  assert.deepEqual(par["ev-c"].episodes, []);
  assert.deepEqual(par["ev-h1"].episodes, ["ep-p1-gyn-saignements"]);
  assert.match(par["ev-a"].libelle, /^Bilan biologique : /);
  assert.equal(par["audit-cloture-c1"].nature, "decision");
  assert.deepEqual(par["audit-cloture-c1"].episodes, ["ep-p1-pma-c1"]);
  assert.match(par["audit-cloture-c1"].detail, /Issue du cycle : pas de grossesse/);
  assert.match(par["audit-annulation-rx1"].detail, /Prescription annulée/);
});

test("an ongoing pregnancy runs from its origin date and holds the exams after it", () => {
  const g = { id: "p2", specialite: "obst", o_ddr: "2026-05-10", examens: [{ id: "x", date: "2026-08-02", kind: "bio", values: { hb: "11" }, origin: "saisie" }, { id: "y", date: "2026-04-01", kind: "bio", values: { hb: "12" }, origin: "saisie" }] };
  const { episodes, elements } = chronologie(g);
  assert.deepEqual(episodes.map((e) => [e.id, e.libelle]), [["ep-p2-obstetrique", "Grossesse en cours"]]);
  assert.deepEqual(elements.find((e) => e.id === "ev-x").episodes, ["ep-p2-obstetrique"]);
  assert.deepEqual(elements.find((e) => e.id === "ev-y").episodes, [], "before the pregnancy");
});
