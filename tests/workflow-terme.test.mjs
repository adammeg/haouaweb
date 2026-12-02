import test from "node:test";
import assert from "node:assert/strict";
import { creerTerme, ecartDdrLcc, modifierTerme, originesPossibles, termeA } from "../src/lib/workflow/terme.ts";

const base = { ddr: "2026-05-10", ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr" };

test("term counted from the chosen origin, due date at 280 days (40 SA)", () => {
  const t = creerTerme(base, "dr", "2026-06-01T10:00:00Z");
  assert.equal(t.dateOrigineSA, "2026-05-10");
  assert.equal(t.dpa, "2027-02-14");
  assert.deepEqual(termeA(t.dateOrigineSA, "2026-08-02"), { jours: 84, sa: 12, j: 0, libelle: "12 SA + 0 j" });
  assert.equal(termeA(t.dateOrigineSA, "2026-04-01"), null, "no negative term");
  assert.equal(t.historique.length, 1);
});

test("the DDR / CRL gap is shown but never applied automatically", () => {
  const datation = { date: "2026-08-02", lccMm: 60, termeEchoJours: 88 }; // l'écho donne 12 SA + 4 j
  const t = creerTerme({ ...base, datation }, "dr");
  assert.equal(ecartDdrLcc(t), 4);
  assert.equal(t.retenu, "ddr");
  assert.equal(t.dateOrigineSA, "2026-05-10", "still dated on the DDR until the doctor chooses");
  const r = modifierTerme(t, { retenu: "lcc" }, "dr", "écart échographique", "2026-08-02T11:00:00Z");
  assert.equal(r.dateOrigineSA, "2026-05-06");
  assert.equal(r.dpa, "2027-02-10");
  const last = r.historique.at(-1);
  assert.deepEqual(last.avant, { retenu: "ddr", dateOrigineSA: "2026-05-10", dpa: "2027-02-14" });
  assert.equal(last.motif, "écart échographique");
  assert.equal(last.par, "dr");
});

test("IVF pregnancy: origin from transfer date and embryo age, or from retrieval", () => {
  const o = originesPossibles({ ...base, conception: "pma", dateTransfert: "2026-06-20", stadeEmbryonJours: 5, convention: "40SA" });
  assert.equal(o.pma, "2026-06-01");
  assert.equal(originesPossibles({ ...base, conception: "pma", datePonction: "2026-06-15", convention: "40SA" }).pma, "2026-06-01");
  assert.equal(originesPossibles({ ...base, convention: "40SA" }).pma, null, "spontaneous pregnancy has no IVF origin");
});

test("a base that is not filled cannot be retained, and no-op edits are not logged", () => {
  assert.throws(() => creerTerme({ ...base, retenu: "lcc" }, "dr"), /lcc/);
  const t = creerTerme(base, "dr");
  assert.equal(modifierTerme(t, { ddrCertitude: "certaine" }, "dr").historique.length, 1);
});
