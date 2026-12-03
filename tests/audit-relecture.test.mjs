import test from "node:test";
import assert from "node:assert/strict";
import { calcSein, SEIN_DEFAULT } from "../src/lib/scores/sein.ts";
import { FIGO_DATA } from "../src/lib/scores/figo.ts";
import { calcGreene, calcKupperman, greeneDefault, kuppermanDefault, GREENE_ITEMS, KUPPERMAN_ITEMS } from "../src/lib/scores/menopause.ts";
import { hysterectomieMentionnee } from "../src/lib/workflow/menopause.ts";

const sein = (p) => calcSein({ ...SEIN_DEFAULT, T: "T1c", N: "N0", M: "M0", re: "pos", rp: "pos", her2: "neg", ki67: "low", meno: "post", ...p });

test("breast: nothing before TNM and profile; Saint-Gallen surrogate subtype", () => {
  assert.equal(calcSein(SEIN_DEFAULT), null);
  assert.equal(sein({ grade: "2" }).soustype, "Luminal A", "grade no longer required");
  assert.equal(sein({ rp: "neg" }).soustype, "Luminal B (HER2−)", "PR negative is Luminal B-like");
  assert.equal(sein({ ki67: "high" }).soustype, "Luminal B (HER2−)");
});

test("breast: neoadjuvant first for TNBC or HER2+ from T2 or N+, consistent across lines", () => {
  const tnbc = sein({ T: "T2", re: "neg", rp: "neg", her2: "neg" });
  assert.match(tnbc.therapeutic.chir, /néoadjuvant d'abord/);
  assert.match(tnbc.therapeutic.chemo, /néoadjuvante/);
  assert.match(sein({ T: "T1c", N: "N0", re: "neg", rp: "neg", her2: "pos" }).therapeutic.chir, /^Chirurgie conservatrice/);
  assert.match(sein({ N: "N1", her2: "pos" }).therapeutic.chir, /néoadjuvant d'abord/);
});

test("breast: DCIS endocrine therapy is optional, not the invasive 5–10 year schedule", () => {
  const ccis = sein({ T: "Tis", histo: "ccis" });
  assert.equal(ccis.stade, "0");
  assert.match(ccis.therapeutic.hormono, /optionnelle/);
  assert.doesNotMatch(ccis.therapeutic.hormono, /5–10 ans/);
});

test("FIGO: no unsourced survival, FIGO 2018 cervical bounds, curative IVA, molecular endometrial stages", () => {
  for (const t of Object.values(FIGO_DATA)) for (const st of Object.values(t)) assert.equal(st.surv5, undefined);
  assert.match(FIGO_DATA.col.IA1.desc, /< 3 mm/);
  assert.match(FIGO_DATA.col.IA2.desc, /≥ 3 mm et < 5 mm/);
  assert.match(FIGO_DATA.col.IVA.pec, /curative/);
  assert.match(FIGO_DATA.ovaire.IIIA2.pec, /cytoréduction complète d'emblée/);
  assert.ok(FIGO_DATA.endo["IAm POLEmut"] && FIGO_DATA.endo["IICm p53abn"]);
});

test("menopause scales show nothing until every item is scored", () => {
  assert.equal(calcGreene(greeneDefault()), null);
  assert.equal(calcKupperman(kuppermanDefault()), null);
  const zeros = (items) => Object.fromEntries(items.map((i) => [i.id, 0]));
  assert.equal(calcGreene(zeros(GREENE_ITEMS)).value, "0 / 63");
  assert.equal(calcKupperman(zeros(KUPPERMAN_ITEMS)).label, "Non significatif (< 15)");
});

test("hysterectomy is not read from a negated mention", () => {
  assert.equal(hysterectomieMentionnee("Hystérectomie totale en 2019"), true);
  assert.equal(hysterectomieMentionnee("Appendicectomie ; hystérectomie subtotale"), true);
  for (const t of ["Pas d'hystérectomie", "Sans antécédent d'hystérectomie", "Aucune hystérectomie", "Hystérectomie : non", "pas d’hystérectomie"]) {
    assert.equal(hysterectomieMentionnee(t), false, t);
  }
});
