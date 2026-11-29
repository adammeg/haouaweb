import test from "node:test";
import assert from "node:assert/strict";
import { MEC_LIGNES } from "../src/lib/workflow/mec-tableau.ts";
import {
  CATEGORIES_MEC,
  categorieAge,
  ligneMec,
  METHODES,
  rang,
  suggestionsMec,
  syntheseMec,
  valeurCellule,
} from "../src/lib/workflow/contraception.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("the generated MEC table is exactly the RAG summary table (129 rows, every cell)", () => {
  const units = bundle.units.filter((u) => u.id.startsWith("WHO-MEC-2025-SUMM-"));
  assert.equal(units.length, 129);
  assert.equal(MEC_LIGNES.length, 129);
  for (const l of MEC_LIGNES) {
    const u = unit(l.ragId);
    assert.ok(u, l.ragId);
    assert.equal(u.status, "VERIFIED", l.ragId);
    const parts = METHODES.filter((m) => l.cellules[m.id]).map((m) => {
      const c = l.cellules[m.id];
      return `${m.source} ${typeof c === "string" ? c : `I ${c.I}, C ${c.C}`}`;
    });
    assert.ok(u.text.endsWith(`: ${parts.join("; ")}.`), l.ragId);
    assert.ok(u.question.endsWith(`${l.groupe}, ${l.libelle}`), l.ragId);
  }
});

test("category definitions come from Box 3.1", () => {
  assert.match(unit("WHO-MEC-2025-CAT1").text, /no restriction for the use of the contraceptive method/);
  assert.match(unit("WHO-MEC-2025-CAT2").text, /advantages of using the contraceptive method generally outweigh/);
  assert.match(unit("WHO-MEC-2025-CAT3").text, /risks usually outweigh the advantages/);
  assert.match(unit("WHO-MEC-2025-CAT4").text, /unacceptable health risk/);
  assert.match(unit("WHO-MEC-2025-PRATIQUE").text, /Category 3, use of that method is not usually recommended unless other more appropriate methods are not available or acceptable/);
  for (const c of CATEGORIES_MEC) assert.ok(unit(c.ragId), c.ragId);
});

test("age row: published bands are applied as printed", () => {
  const age = ligneMec("age").cellules;
  const cat = (m, a) => categorieAge(valeurCellule(age[m], "I"), a);
  assert.equal(cat("COC", 39), "1");
  assert.equal(cat("COC", 40), "2");
  assert.equal(cat("DMPA", 16), "2");
  assert.equal(cat("DMPA", 30), "1");
  assert.equal(cat("DMPA", 46), "2");
  assert.equal(cat("POP", 46), "1");
  assert.equal(cat("CU", 19), "2");
  assert.equal(cat("CU", 20), "1");
  assert.equal(categorieAge(valeurCellule(age.COC, "I"), null), null);
});

test("most restrictive category per method, initiation vs continuation, sub-rows inherit their parent", () => {
  const s = (codes, age, mode = "I") => Object.fromEntries(syntheseMec(codes, age, mode).map((x) => [x.methode, x.valeur]));
  const aura = s(["migraine_aura"], 30);
  assert.equal(aura.COC, "4");
  assert.equal(aura.POP, "2");
  assert.equal(aura.CU, "1");
  assert.equal(s(["migraine_aura"], 30, "C").POP, "3");
  const tabac = s(["tabac_35p_15p"], 38);
  assert.equal(tabac.COC, "4");
  assert.equal(tabac.CIC, "3");
  const pp = s(["pp_nonallait_21_sans"], 28);
  assert.equal(pp.COC, "3a");
  assert.equal(pp.POP, "1", "from the parent row");
  assert.equal(s(["grossesse"], 28).CU, "4");
  assert.equal(s(["grossesse"], 28).COC, "NA");
  assert.equal(s(["grossesse"], 28).DMPA, "1", "empty in the source: the age row is the only one left");
  assert.equal(rang("3/4a"), 3.5);
  assert.equal(rang("DMPA=1;NET-EN=2a"), 2);
  assert.equal(rang("3†"), 3);
  const why = syntheseMec(["migraine_aura", "tabac_35"], 30, "I").find((x) => x.methode === "COC");
  assert.deepEqual(why.raisons.map((r) => r.code), ["migraine_aura"]);
});

test("suggestions from the record use the MEC's own bands", () => {
  const codes = (d, age) => suggestionsMec({ id: "x", ...d }, age).map((x) => x.code);
  assert.deepEqual(codes({ imc: "32" }, 30), ["obesite"]);
  assert.deepEqual(codes({ imc: "31,5" }, 16), ["obesite_ado"]);
  assert.deepEqual(codes({ imc: "29.9" }, 30), []);
  assert.deepEqual(codes({ tabac: "oui" }, 34), ["tabac_35"]);
  assert.deepEqual(codes({ tabac: "oui" }, 35), ["tabac_35p_15"]);
  assert.deepEqual(codes({ tabac: "sevré" }, 40), []);
  assert.deepEqual(codes({ ec_ta: "150/85" }, 40), ["hta_140"]);
  assert.deepEqual(codes({ ec_ta: "135/95" }, 40), ["hta_140"]);
  assert.deepEqual(codes({ ec_ta: "165/90" }, 40), ["hta_160"]);
  assert.deepEqual(codes({ ec_ta: "130/80" }, 40), []);
  assert.match(unit("WHO-MEC-2025-SUMM-hta_140").text, /systolic 140–159 or diastolic 90–99 mm Hg/);
  assert.match(unit("WHO-MEC-2025-SUMM-hta_160").text, /systolic ≥ 160 or diastolic ≥ 100 mm Hg/);
  assert.match(unit("WHO-MEC-2025-SUMM-obesite").text, /≥ 30 kg\/m2 BMI/);
});
