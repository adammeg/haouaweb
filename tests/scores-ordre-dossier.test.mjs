import test from "node:test";
import assert from "node:assert/strict";
import { scoresOrdonnes, ordreGroupes } from "../src/lib/scores/ordre-dossier.ts";

const TABS = [
  { id: "mfmu", group: "obst" }, { id: "flamm", group: "obst" }, { id: "bishop", group: "obst" }, { id: "lus", group: "obst" }, { id: "hpp", group: "obst" },
  { id: "rasrm", group: "gyn" }, { id: "annexe", group: "gyn" }, { id: "menopause", group: "menop" }, { id: "figo-col", group: "figo" },
];
const ids = (r) => r.flatMap((g) => g.items.map((t) => t.id));

test("aucun score n'est retiré, quel que soit le contexte", () => {
  for (const c of [{}, { enceinte: true, parite: 0 }, { specialite: "gyn" }, { postMenopause: true }, { specialite: "inf", cesariennes: 1 }]) {
    assert.deepEqual(ids(scoresOrdonnes(TABS, c)).sort(), TABS.map((t) => t.id).sort());
  }
});

test("le domaine du parcours passe en tête", () => {
  assert.deepEqual(ordreGroupes({ enceinte: true }), ["obst", "gyn", "menop", "figo"]);
  assert.deepEqual(ordreGroupes({ specialite: "gyn" }), ["gyn", "obst", "menop", "figo"]);
  assert.deepEqual(ordreGroupes({ specialite: "inf" }), ["gyn", "obst", "menop", "figo"]);
  assert.deepEqual(ordreGroupes({ specialite: "gyn", postMenopause: true }), ["menop", "obst", "gyn", "figo"]);
});

test("sans césarienne antérieure, AVAC, Flamm et cicatrice passent en fin de domaine", () => {
  assert.deepEqual(scoresOrdonnes(TABS, { enceinte: true, parite: 0 })[0].items.map((t) => t.id), ["bishop", "hpp", "mfmu", "flamm", "lus"]);
  assert.deepEqual(scoresOrdonnes(TABS, { enceinte: true, cesariennes: 0 })[0].items.map((t) => t.id), ["bishop", "hpp", "mfmu", "flamm", "lus"]);
  // Césarienne antérieure ou information absente : ordre d'origine.
  assert.deepEqual(scoresOrdonnes(TABS, { enceinte: true, cesariennes: 1 })[0].items.map((t) => t.id), ["mfmu", "flamm", "bishop", "lus", "hpp"]);
  assert.deepEqual(scoresOrdonnes(TABS, { enceinte: true })[0].items.map((t) => t.id), ["mfmu", "flamm", "bishop", "lus", "hpp"]);
});
