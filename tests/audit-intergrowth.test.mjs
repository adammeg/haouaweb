import test from "node:test";
import assert from "node:assert/strict";
import { IG_PFE, IG_PFE_P5_P95 } from "../src/lib/growth-curves/intergrowth-data.ts";
import { estimatePercentile } from "../src/lib/growth-curves/percentile-engine.ts";
import { calcRCIU, RCIU_DEFAULT, pfePercentile } from "../src/lib/scores/rciu.ts";
import { calcManning } from "../src/lib/scores/manning.ts";

// Lignes de la table officielle INTERGROWTH-21st « Estimated Fetal Weight » (Stirnemann et al., UOG 2016) :
// semaine, 3e, 5e, 10e, 50e, 90e, 95e, 97e centiles (g).
const TABLE = [
  [22, 463, 470, 481, 525, 578, 596, 607],
  [28, 892, 915, 951, 1097, 1277, 1335, 1376],
  [32, 1356, 1401, 1472, 1755, 2090, 2195, 2267],
  [36, 1951, 2024, 2146, 2594, 3086, 3237, 3331],
  [40, 2554, 2670, 2805, 3338, 3871, 4006, 4121],
];

test("INTERGROWTH-21st EFW table matches the official PDF, 22 to 40 weeks", () => {
  assert.deepEqual(Object.keys(IG_PFE).map(Number), Array.from({ length: 19 }, (_, i) => 22 + i));
  for (const [w, p3, p5, p10, p50, p90, p95, p97] of TABLE) {
    assert.deepEqual(IG_PFE[w], { p3, p10, p50, p90, p97 }, `${w} SA`);
    assert.deepEqual(IG_PFE_P5_P95[w], { p5, p95 }, `${w} SA`);
  }
  for (let w = 23; w <= 40; w++) assert.ok(IG_PFE[w].p50 > IG_PFE[w - 1].p50, `monotone at ${w}`);
});

test("growth curves and the FGR score share the same INTERGROWTH reference", () => {
  assert.equal(estimatePercentile("pfe", 36, 2594).percentile, 50);
  assert.equal(pfePercentile(36, 1900).pc, "<3e");
  assert.equal(pfePercentile(36, 2000).pc, "3–5e");
  assert.equal(pfePercentile(36, 2100).pc, "5–10e");
  assert.equal(pfePercentile(36, 2594).pc, "10–90e");
  assert.equal(pfePercentile(36, 3200).pc, ">90e");
  assert.equal(pfePercentile(21, 400), null, "outside the table");
  const r = calcRCIU({ ...RCIU_DEFAULT, sa: 36, pfe: 1900 });
  assert.equal(r.label, "RCIU (PFE < 3e percentile)");
  assert.deepEqual(r.growthBars.map((b) => b.poids), [1951, 2146, 2594, 3086, 3331]);
});

test("Manning: score without unsourced management, CNGOF 2024 cited", () => {
  const r = calcManning({ rcf: 2, resp: 2, mov: 2, tonus: 0, la: 0 });
  assert.equal(r.value, "6 / 10");
  assert.doesNotMatch(r.interpretation, /36 SA|24 ?h|extraction|déclenchement/i);
  assert.match(r.interpretation, /CNGOF 2024/);
  assert.match(r.interpretation, /rupture des membranes/);
});
