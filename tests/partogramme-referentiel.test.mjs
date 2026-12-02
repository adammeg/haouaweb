import test from "node:test";
import assert from "node:assert/strict";
import { evaluateLabour } from "../src/lib/partogram/rules.ts";
import { REFERENTIELS_PARTOGRAMME } from "../src/lib/partogram/constants.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const at = (h) => new Date(Date.UTC(2026, 10, 29, 0, 0) + h * 3600e3).toISOString();
const pt = (h, dil) => ({ recordedAt: at(h), hoursFromAdmission: h, dilatationCm: dil });

test("OMS 2018 parameters are those of the RAG", () => {
  const o = REFERENTIELS_PARTOGRAMME.oms2018;
  assert.match(unit("WHO-INTRAPARTUM-2018-5").text, /up to 5 cm/);
  assert.equal(o.phaseActiveCm, 5);
  assert.match(unit("WHO-INTRAPARTUM-2018-6").text, /beyond 12 hours in first labours, and usually does not extend beyond 10 hours in subsequent labours/);
  assert.deepEqual(o.dureeMaxH, { premiere: 12, suivantes: 10 });
  assert.match(unit("WHO-INTRAPARTUM-2018-7").text, /1 cm\/hour .* not recommended/);
  assert.equal(o.lignes, false);
  for (const id of [...o.ragIds, ...REFERENTIELS_PARTOGRAMME.classique.ragIds]) assert.ok(unit(id), id);
});

test("same labour, two referentials: 4 cm is latent for OMS 2018, slow progress is not an alert", () => {
  const slow = [pt(0, 4), pt(3, 5), pt(7, 6)];
  const classic = evaluateLabour(slow);
  assert.equal(classic.phase, "active");
  assert.notEqual(classic.progress, "ok", "classic alert line crossed (1 cm/h)");
  const oms = evaluateLabour(slow, { referentiel: "oms2018", parite: "0" });
  assert.equal(oms.progress, "ok", "slower than 1 cm/h alone is not an alert (R8)");
  assert.equal(evaluateLabour([pt(0, 4)], { referentiel: "oms2018" }).phase, "latente");
  assert.equal(evaluateLabour([pt(0, 4)]).phase, "active");
});

test("OMS 2018 flags an active phase longer than its usual duration, by parity", () => {
  const long = [pt(0, 5), pt(6, 6), pt(11, 7)];
  assert.equal(evaluateLabour(long, { referentiel: "oms2018", parite: "0" }).progress, "ok", "11 h ≤ 12 h first labour");
  const multi = evaluateLabour(long, { referentiel: "oms2018", parite: "2" });
  assert.equal(multi.progress, "alerte", "11 h > 10 h subsequent labours");
  assert.match(multi.findings.map((f) => f.text).join(" "), /habituellement ≤ 10 h/);
  assert.ok(!multi.findings.some((f) => /inchangée/.test(f.text)), "no unsourced stagnation rule in OMS mode");
});
