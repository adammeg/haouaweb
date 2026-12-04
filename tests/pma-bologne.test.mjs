import test from "node:test";
import assert from "node:assert/strict";
import { BOLOGNE, FACTEURS_RISQUE_POR_REVUE, bologneClassification } from "../src/lib/clinical/bologna.ts";
import { analyseAJour, analyzeIVF, classifyBologna, VERSION_MOTEUR_PMA } from "../src/lib/pma/ivf-engine.ts";
import { EMPTY_IVF_PROFILE } from "../src/lib/pma/ivf-types.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("thresholds are those of the source (Younis 2015 citing ESHRE 2011), within its ranges", () => {
  for (const id of Object.values(BOLOGNE.ragIds)) assert.ok(unit(id), id);
  assert.match(unit(BOLOGNE.ragIds.criteres).text, /At least two of the following three criteria/);
  assert.match(unit(BOLOGNE.ragIds.criteres).text, /\(≤3 oocytes with a conventional stimulation protocol\)/);
  assert.match(unit(BOLOGNE.ragIds.age).text, /maternal age \(≥40 years\)/);
  assert.match(unit(BOLOGNE.ragIds.seuils).text, /from less than 5 to less than 7.*from less than 0\.5 to less than 1\.1 ng\/mL/s);
  assert.equal(BOLOGNE.ageMin, 40);
  assert.equal(BOLOGNE.ovocytesMax, 3);
  assert.deepEqual([...BOLOGNE.fourchetteCfa], [5, 7]);
  assert.deepEqual([...BOLOGNE.fourchetteAmh], [0.5, 1.1]);
  assert.equal(BOLOGNE.cfaSeuil, BOLOGNE.fourchetteCfa[1], "upper bound (doctor's decision)");
  assert.equal(BOLOGNE.amhSeuil, BOLOGNE.fourchetteAmh[1], "upper bound (doctor's decision)");
  const f = unit(BOLOGNE.ragIds.facteurs).text;
  for (const k of ["short menstrual cycle", "single ovary", "previous ovarian cystectomy", "chronic smoking", "unexplained infertility", "FMR1"]) assert.ok(f.includes(k), k);
  assert.equal(FACTEURS_RISQUE_POR_REVUE.length, 9);
});

test("2 of 3 criteria; age ≥ 40 inclusive; ≤ 3 oocytes; strict < on AMH and AFC", () => {
  const base = { age: 35, facteurRisque: false, ovocytesAnterieurs: null, amhNgml: 2, cfa: 12 };
  assert.equal(bologneClassification(base).criteria, 0);
  assert.equal(bologneClassification({ ...base, age: 40 }).criteria, 1);
  assert.equal(bologneClassification({ ...base, age: 40, amhNgml: 1.0 }).positive, true);
  assert.equal(bologneClassification({ ...base, age: 40, amhNgml: 1.1 }).positive, false, "AMH 1.1 is not < 1.1");
  assert.equal(bologneClassification({ ...base, age: 40, cfa: 7 }).positive, false, "AFC 7 is not < 7");
  assert.equal(bologneClassification({ ...base, ovocytesAnterieurs: 3, cfa: 6 }).positive, true);
  assert.equal(bologneClassification({ ...base, ovocytesAnterieurs: 4, cfa: 6 }).positive, false);
  assert.equal(bologneClassification({ ...base, amhNgml: 0.3, cfa: 3 }).criteria, 1, "AMH and AFC are one criterion");
});

test("the risk factor counts only when the doctor ticks it; nothing is inferred from the record", () => {
  const p = { ...EMPTY_IVF_PROFILE, age: 32, amh: 0.8, afc: 10, chirOv: "kyste", endo: "stade34", prevCycles: 0 };
  const sans = classifyBologna(p);
  assert.equal(sans.criteria, 1, "ovarian surgery and endometriosis no longer count automatically");
  assert.equal(sans.positive, false);
  const avec = classifyBologna({ ...p, facteurRisquePor: true });
  assert.equal(avec.positive, true);
  assert.ok(avec.details.includes("Facteur de risque de mauvaise réponse (médecin)"));
});

test("an analysis from the previous engine is recomputed with the new criteria, without rewriting", () => {
  const p = { ...EMPTY_IVF_PROFILE, age: 32, amh: 0.8, afc: 10, chirOv: "kyste", prevCycles: 0 };
  const neuve = analyzeIVF(p, "f");
  assert.equal(neuve.version, VERSION_MOTEUR_PMA);
  const ancienne = { ...neuve, version: "eshre-os-2025", bologna: { positive: true, criteria: 2, details: ["Chirurgie ovarienne"], extremePor: false } };
  const vue = analyseAJour(ancienne, p, "f");
  assert.equal(vue.bologna.positive, false);
  assert.equal(ancienne.bologna.positive, true, "stored analysis untouched");
});

test("Bologna consensus (Ferraretti 2011): two POR after maximal stimulation suffice; no stimulated cycle = expected POR", () => {
  const base = { age: 32, facteurRisquePor: false, prevCycles: 0, prevOocytes: null, amh: 2, afc: 12 };
  assert.equal(classifyBologna({ ...base, porStimMaximale: 1 }).positive, false);
  const deux = classifyBologna({ ...base, prevCycles: 2, prevOocytes: 3, porStimMaximale: 2 });
  assert.equal(deux.positive, true);
  assert.equal(deux.attendue, false);
  const attendue = classifyBologna({ ...base, age: 41, amh: 0.4, afc: 4 });
  assert.equal(attendue.positive, true, "age ≥ 40 and abnormal ovarian reserve test");
  assert.equal(attendue.attendue, true, "no stimulated cycle: expected POR");
  assert.equal(classifyBologna({ ...base, age: 41, amh: 0.4, prevCycles: 1, prevOocytes: 2 }).attendue, false);
});
