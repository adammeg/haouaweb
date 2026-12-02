import test from "node:test";
import assert from "node:assert/strict";
import { runAssist } from "../src/lib/assist/run.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { analyzeIVF } from "../src/lib/pma/ivf-engine.ts";
import { EMPTY_IVF_PROFILE } from "../src/lib/pma/ivf-types.ts";

// Refonte du workflow, décision du 29/11/2026 : aucune probabilité de succès PMA avant validation (Hawae Predict).
test("Hawae Assist never outputs an IVF success probability, even with a complete infertility file", () => {
  const draft = {
    id: "p", specialite: "inf", ddn: "1990-01-01", i_duree: "24", i_cause_inf: "tubaire", i_spermo_res: "Normal",
    i_tentatives_fiv: "1", i_amh_ngml: "2.1", i_cfa: "12", ec_poids: "60", ec_taille: "165", imc: "22",
  };
  const out = runAssist(profileFromSnapshot(draft));
  const names = [...out.executed, ...out.alerts].map((s) => s.score_name);
  assert.ok(!names.includes("HAWAE_IVF_Prognosis"), names.join(", "));
  assert.doesNotMatch(JSON.stringify(out), /succès estimé|IVF_Prognosis/);
});

test("the PMA analysis text never contains a success percentage", () => {
  const a = analyzeIVF({ ...EMPTY_IVF_PROFILE, age: 32, amh: 2.5, afc: 14, bmi: 22, dureeInf: 24 }, "p");
  assert.equal(a.response.prognosis, null);
  assert.doesNotMatch(a.explanation, /Pronostic estimé|% par cycle/);
});
