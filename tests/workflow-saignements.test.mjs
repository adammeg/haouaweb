import test from "node:test";
import assert from "node:assert/strict";
import {
  CYCLE_OVULATOIRE,
  ecartCycleNormalMax,
  FIGO_AUB_2018,
  MYOME_TYPES,
  NG88_FORCE,
  orientationPalm,
  PALM_COEIN,
  RCOG_GTG62_MARQUEURS,
  rappelMarqueursGerminaux,
  reperesBilanSua,
} from "../src/lib/workflow/saignements.ts";
import { MEASURES, ECHO_PANELS, BIO_PANELS } from "../src/lib/dossier/examens.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const flat = (id) => unit(id).text.replace(/\s+/g, " ");

test("PALM-COEIN: nine categories in the source order, PALM structural and COEI-N not", () => {
  assert.ok(unit(FIGO_AUB_2018.ragId));
  const t = flat("FIGO-AUB-2018-PALM-COEIN");
  let pos = -1;
  for (const c of PALM_COEIN) {
    const i = t.indexOf(c.termeSource);
    assert.ok(i > pos, `${c.termeSource} in order`);
    pos = i;
  }
  assert.equal(PALM_COEIN.map((c) => c.code).join(""), "PALMCOEIN");
  assert.deepEqual(PALM_COEIN.filter((c) => c.structurelle).map((c) => c.code), ["P", "A", "L", "M"]);
  assert.match(flat("FIGO-AUB-2018-STRUCTURE"), /four that are unrelated to structural anomalies \(COEI/);
});

test("FIGO myoma types 0-8 match the figure 4 caption; types 0-3 are submucous", () => {
  const t = flat("FIGO-AUB-2018-MYOME-TYPES");
  assert.deepEqual(MYOME_TYPES.map((m) => m.type), ["0", "1", "2", "3", "4", "5", "6", "7", "8"]);
  assert.match(t, /narrow stalk \(≤10% .*classified as Type 0/);
  assert.match(t, /Type 1 being less than 50% of the mean diameter and Type 2 at least 50%/);
  assert.match(t, /Type 3 lesions are totally intramural but also abut the endometrium/);
  assert.match(t, /Type 4 lesions are intramural leiomyomas that are entirely within the myometrium/);
  assert.match(t, /Type 5 being at least 50% intramural, Type 6 being less than 50% intramural, and Type 7 being attached to the serosa by a stalk/);
  assert.match(t, /Type 8, is reserved for leiomyomas that do not relate to the myometrium at all, and would include cervical lesions/);
  assert.match(flat("FIGO-AUB-2018-MYOME-TYPE3"), /Type 3 myomas, where contact with the endometrium is a feature shared by other submucous leiomyomas \(Types 0, 1, and 2\)/);
  assert.deepEqual(MYOME_TYPES.filter((m) => m.sousMuqueux).map((m) => m.type), ["0", "1", "2", "3"]);
  assert.match(flat("FIGO-AUB-2018-MYOME-DONNEES"), /\(1, 2, 3, 4, or greater than 4\)/);
  assert.deepEqual(MEASURES.myomes_nombre.options.map((o) => o.value), ["1", "2", "3", "4", "plus4"]);
  assert.ok(ECHO_PANELS.find((p) => p.id === "echo_pelvienne").analytes.includes("myome_type"));
  assert.ok(MEASURES.myome_type.examOnly && MEASURES.hystero_constat.examOnly && MEASURES.biopsie_histo.examOnly);
});

test("cycle regularity by age and the 24-38 day range come from FIGO System 1", () => {
  assert.match(flat("FIGO-AUB-2018-REGULARITE"), /18–25 years ≤9 days; 26–41 years ≤7 days; 42–45 years ≤9 days/);
  assert.equal(ecartCycleNormalMax(18), 9);
  assert.equal(ecartCycleNormalMax(25), 9);
  assert.equal(ecartCycleNormalMax(26), 7);
  assert.equal(ecartCycleNormalMax(41), 7);
  assert.equal(ecartCycleNormalMax(45), 9);
  assert.equal(ecartCycleNormalMax(17), null, "not defined by the source");
  assert.equal(ecartCycleNormalMax(46), null);
  assert.match(flat(CYCLE_OVULATOIRE.ragId), /every 24–38 days are usually \(but not always\) associated with ovulation/);
});

test("structural orientation follows the most recent dated exams", () => {
  const ex = (id, date, kind, panel, values) => ({ id, date, kind, panel, values, origin: "saisie" });
  assert.deepEqual(orientationPalm({ id: "x", examens: [] }), []);
  const d = {
    id: "x",
    examens: [
      ex("a", "2026-01-01", "echo", "echo_pelvienne", { myome_type: "5" }),
      ex("b", "2026-06-01", "echo", "echo_pelvienne", { myome_type: "2" }),
      ex("c", "2026-07-01", "echo", "hysteroscopie", { hystero_constat: "polype", biopsie_histo: "hyperplasie_atypique" }),
    ],
  };
  const o = orientationPalm(d);
  assert.deepEqual(o.map((x) => x.code), ["LSM", "P", "M"]);
  assert.equal(o[0].examen, "2026-06-01", "latest echo wins");
  for (const x of o) assert.ok(unit(x.ragId), x.ragId);
  assert.deepEqual(orientationPalm({ id: "x", examens: [d.examens[0]] }).map((x) => x.code), ["LO"]);
  assert.match(flat("FIGO-AUB-2018-AUB-M"), /atypical endometrial hyperplasia .* are categorized as having AUB-M/);
});

test("NICE NG88 reminders exist in the RAG with the published strength", () => {
  const r = reperesBilanSua({ id: "x", g_metro: "oui", g_dysmen: "Légère" });
  assert.equal(r.length, 7);
  for (const x of r) assert.equal(x.force, unit(x.ragId).grade, x.ragId);
  assert.match(flat("NICE-NG88-2026-1.3.11"), /Do not offer 'blind' endometrial biopsy to women with HMB/);
  assert.match(flat("NICE-NG88-2026-1.2.6"), /full blood count test for all women with HMB/);
  assert.equal(r.find((x) => x.ragId === "NICE-NG88-2026-1.3.4").pertinent, true, "intermenstrual bleeding recorded");
  assert.equal(r.find((x) => x.ragId === "NICE-NG88-2026-1.3.13").pertinent, false, "mild dysmenorrhoea");
  assert.ok(Object.values(NG88_FORCE).length === 5);
});

test("germ-cell markers before 40 with an adnexal mass (RCOG GTG 62, R002)", () => {
  const u = unit(RCOG_GTG62_MARQUEURS.ragId);
  assert.match(u.text, /LDH\), α-FP and hCG should be measured in all women under age 40 with a complex ovarian mass/);
  assert.equal(u.grade, RCOG_GTG62_MARQUEURS.force);
  const ex = (id, date, kind, panel, values) => ({ id, date, kind, panel, values, origin: "saisie" });
  const d = { id: "x", examens: [ex("e", "2026-05-01", "echo", "echo_pelvienne", { masse: "45" }), ex("m", "2026-05-03", "bio", "marqueurs", { afp: "3" })] };
  const r = rappelMarqueursGerminaux(d, 32);
  assert.equal(r.echo, "2026-05-01");
  assert.deepEqual(r.dosages.map((x) => [x.id, x.date]), [["ldh", null], ["afp", "2026-05-03"], ["bhcg", null]]);
  assert.equal(rappelMarqueursGerminaux(d, 40), null, "under 40 only");
  assert.equal(rappelMarqueursGerminaux({ id: "x", examens: [] }, 30), null);
  assert.deepEqual(BIO_PANELS.find((p) => p.id === "marqueurs").analytes.slice(-3), ["afp", "ldh", "bhcg"]);
});
