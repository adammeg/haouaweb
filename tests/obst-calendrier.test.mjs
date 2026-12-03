import test from "node:test";
import assert from "node:assert/strict";
import { CAL_PLANNING } from "../src/lib/obst/obst-calendar-config.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("every pregnancy calendar step cites RAG units that exist", () => {
  for (const item of CAL_PLANNING) {
    assert.ok(item.ragIds.length, item.titre);
    for (const id of item.ragIds) assert.ok(unit(id), `${item.titre}: ${id}`);
  }
});

test("the calendar no longer carries the audited errors", () => {
  const texte = JSON.stringify(CAL_PLANNING);
  assert.doesNotMatch(texte, /biquotidien|41\+6|anesthésie prénatale|Score biophysique de Manning"/i);
  assert.doesNotMatch(texte, /Monitoring CTG si terme/);
  // L'anti-D n'est pas un vaccin.
  for (const item of CAL_PLANNING) assert.ok(!item.vaccins.some((v) => /anti-D/i.test(v)), item.titre);
  const dpt = CAL_PLANNING.find((i) => i.sa[0] === 41);
  assert.match(dpt.note, /42\+0/);
  assert.ok(dpt.ragIds.includes("NICE-NG207-2021-1.2.4"));
});
