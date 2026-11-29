import test from "node:test";
import assert from "node:assert/strict";
import { ARBRES_COL } from "../src/lib/workflow/col-arbres.ts";
import { arbrePour, ajouterMois, lireSuivi, prochaineEcheanceCol } from "../src/lib/workflow/col.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("the generated trees are exactly the RAG units (17 trees, every branch, every [Mxx] step)", () => {
  assert.equal(Object.keys(ARBRES_COL).length, 17);
  let n = 0;
  for (const a of Object.values(ARBRES_COL)) {
    assert.ok(unit(a.figureRagId), a.figureRagId);
    for (const b of a.branches) {
      n++;
      assert.equal(b.texte, unit(b.ragId).text.replace(/\s+/g, " ").trim(), b.ragId);
      for (const e of b.etapes) assert.ok(b.texte.includes(`[M${e.mois}]`), `${b.ragId} M${e.mois}`);
    }
  }
  assert.equal(n, 66);
});

test("tree chosen from the result, age, context, pregnancy and histology", () => {
  const t = (v, age) => arbrePour(v, age)?.numero ?? null;
  assert.equal(t({ col_cyto: "ascus", col_contexte: "initiale" }, 26), 1);
  assert.equal(t({ col_cyto: "ascus", col_contexte: "reflexe" }, 40), 2);
  assert.equal(t({ col_cyto: "lsil", col_contexte: "initiale" }, 25), 3);
  assert.equal(t({ col_cyto: "lsil", col_contexte: "reflexe" }, 45), 4);
  assert.equal(t({ col_cyto: "asch", col_contexte: "initiale" }, 27), 5);
  assert.equal(t({ col_cyto: "asch", col_contexte: "reflexe" }, 35), 6);
  assert.equal(t({ col_cyto: "asch", col_colpo: "jonction_non_vue" }, 35), 7);
  assert.equal(t({ col_cyto: "agc", col_contexte: "initiale" }, 28), 8);
  assert.equal(t({ col_cyto: "agc", col_contexte: "reflexe" }, 50), 9);
  assert.equal(t({ col_cyto: "hsil" }, 40), 10);
  assert.equal(t({ col_cyto: "ascus", col_contexte: "initiale", col_grossesse: "oui" }, 26), 11);
  assert.equal(t({ col_cyto: "lsil", col_contexte: "reflexe", col_grossesse: "oui" }, 33), 12);
  assert.equal(t({ col_cyto: "hsil", col_grossesse: "oui" }, 33), 13);
  assert.equal(t({ col_cyto: "lsil", col_histo: "lsil_ou_normal" }, 33), 14);
  assert.equal(t({ col_cyto: "asch", col_histo: "lsil_ou_normal" }, 33), 15);
  assert.equal(t({ col_cyto: "hsil", col_histo: "hsil" }, 33), 16);
  assert.equal(t({ col_histo: "ais" }, 33), 17);
  assert.equal(t({ col_cyto: "negative" }, 33), null, "no tree for a normal result");
  for (const n of [1, 3, 5, 8]) assert.match(ARBRES_COL[n].titre, /initiale avant 30 ans/, `title of tree ${n}`);
  for (const n of [2, 4, 6, 9]) assert.match(ARBRES_COL[n].titre, /reflexe sur test HPV\+ après 30 ans/, `title of tree ${n}`);
});

test("due date = initial exam date + [Mxx], scheduled per exam, late when passed", () => {
  assert.equal(ajouterMois("2026-01-31", 1), "2026-02-28");
  assert.equal(ajouterMois("2026-03-15", 60), "2031-03-15");
  const b = ARBRES_COL[1].branches.find((x) => x.etapes.some((e) => e.mois === 60));
  const d = { id: "c", examens: [{ id: "e", date: "2026-03-15", kind: "bio", panel: "depistage_col", values: { col_cyto: "ascus", col_contexte: "initiale", col_suivi: `${b.ragId}|60` }, origin: "saisie" }] };
  assert.deepEqual(lireSuivi(d.examens[0].values), { ragId: b.ragId, mois: 60 });
  const e = prochaineEcheanceCol(d, "2026-11-29");
  assert.equal(e.date, "2031-03-15");
  assert.match(e.etape, /Test HPV à 5 ans/);
  assert.equal(e.enRetard, false);
  assert.equal(prochaineEcheanceCol(d, "2031-04-01").enRetard, true);
  assert.equal(prochaineEcheanceCol({ id: "x", examens: [] }), null);
  assert.equal(lireSuivi({ col_suivi: "texte libre|12" }), null, "only a CNGOF branch can be scheduled");
});
