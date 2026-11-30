import test from "node:test";
import assert from "node:assert/strict";
import {
  AVANT_STIMULATION,
  CONDUITES_FORTE_REPONSE,
  DECLENCHEMENT,
  DOSE_PAR_REPONSE,
  MONITORAGE,
  PRESERVATION_MEDICALE,
  PROTOCOLES_ESHRE,
  SOUTIEN_LUTEAL,
} from "../src/lib/pma/eshre-os-2025.ts";
import { analyseAJour, analyzeIVF, classifyOvarianResponse, evaluerForteReponse, VERSION_MOTEUR_PMA } from "../src/lib/pma/ivf-engine.ts";
import { EMPTY_IVF_PROFILE } from "../src/lib/pma/ivf-types.ts";
import { scoreOHSS } from "../src/lib/assist/scores-pma.ts";
import { versSuggestion, estAffichable } from "../src/lib/workflow/suggestions.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const tous = [
  ...Object.values(DOSE_PAR_REPONSE),
  AVANT_STIMULATION,
  ...CONDUITES_FORTE_REPONSE,
  ...Object.values(PROTOCOLES_ESHRE).flat(),
  PRESERVATION_MEDICALE,
  ...MONITORAGE,
  ...Object.values(DECLENCHEMENT),
  SOUTIEN_LUTEAL,
];
const profil = (x) => ({ ...EMPTY_IVF_PROFILE, age: 33, amh: 2.1, afc: 14, ...x });

test("every ESHRE 2025 reference used by the PMA engine exists in the RAG with its published strength", () => {
  for (const r of tous) {
    const u = unit(r.ragId);
    assert.ok(u, r.ragId);
    assert.equal(r.force, u.grade, r.ragId);
  }
  const t = (id) => unit(`ESHRE-OS-2025-${id}`).text.replace(/\s+/g, " ");
  assert.match(t("R013"), /reduced gonadotropin dose \(100 to <150 IU\)/);
  assert.match(t("R016"), /conventional gonadotrophin dose \(equivalent to 150-225 IU\)/);
  assert.match(t("R020"), /higher than 300 IU is not recommended for predicted low responders/);
  assert.match(t("R002"), /Age, BMI, basal FSH.* are not recommended for the prediction of ovarian response/);
  assert.match(t("R021"), /long GnRH agonist protocol is recommended over the short or ultrashort/);
  assert.match(t("R079"), /oestradiol measurements to ultrasound monitoring is probably not recommended/);
  assert.match(t("R043"), /Adjustment .* of the gonadotrophin dose in the mid-stimulation phase .* probably not recommended/);
  assert.match(t("R084"), /between 16-22 mm/);
  assert.match(t("R100"), /between 0\.1-0\.4 mg/);
});

test("no expected oocyte count, no age or BMI effect; dose follows the doctor's category", () => {
  const a = classifyOvarianResponse(profil({ age: 41, bmi: 34 }));
  assert.equal(a.expectedOocytes, null);
  assert.equal(a.ohssRisk, "unknown", "category not chosen");
  const sansCat = analyzeIVF(profil({ age: 41, bmi: 34 }), "p");
  assert.match(sansCat.protocols[0].dose, /à choisir/);
  const jeune = analyzeIVF(profil({ age: 25, bmi: 19, reponseAttendue: "normale" }), "p");
  const agee = analyzeIVF(profil({ age: 41, bmi: 34, reponseAttendue: "normale" }), "p");
  assert.equal(jeune.protocols[0].dose, agee.protocols[0].dose, "same category, same dose whatever age and BMI");
  assert.match(agee.protocols[0].dose, /150 à 225 UI\/j .*R016/);
  assert.match(analyzeIVF(profil({ reponseAttendue: "forte" }), "p").protocols[0].dose, /100 à < 150 UI\/j .*R013/);
  assert.match(analyzeIVF(profil({ reponseAttendue: "faible" }), "p").protocols[0].dose, /pas plus de 300 UI.*R020/);
});

test("protocols: antagonist first, no short agonist, every option carries its ESHRE source", () => {
  const a = analyzeIVF(profil({ reponseAttendue: "forte" }), "p");
  assert.equal(a.version, VERSION_MOTEUR_PMA);
  assert.equal(a.protocols.find((x) => x.recommended).id, "antagoniste");
  assert.ok(!a.protocols.some((x) => x.id === "court" || x.id === "mini"), "short agonist and unsourced mini-IVF removed");
  for (const x of a.protocols) assert.ok(x.sources.length > 0, x.id);
  const ant = a.protocols.find((x) => x.id === "antagoniste");
  assert.equal(ant.freezeAll, true, "high response: agonist trigger and freeze-all (R114)");
  assert.match(ant.trigger, /0,1 à 0,4 mg/);
  assert.equal(a.ohss.level, "high");
  assert.deepEqual(a.ohss.sources.map((s) => s.ragId).slice(0, 2), ["ESHRE-OS-2025-R121", "ESHRE-OS-2025-R014"]);
  assert.equal(evaluerForteReponse(profil({ reponseAttendue: "normale", ohssAtcd: "severe" })).level, "low", "history is shown, not scored");
  assert.deepEqual(evaluerForteReponse(profil({ ohssAtcd: "severe", sopk: "oui" })).factors, ["Antécédent de SHO sévère", "SOPK connu"]);
});

test("calendar: no oestradiol, no mid-stimulation dose change, no unsourced product doses or intervals", () => {
  for (const cat of ["faible", "normale", "forte"]) {
    const a = analyzeIVF(profil({ reponseAttendue: cat }), "p");
    for (const proto of a.protocols) {
      const cal = analyzeIVF(profil({ reponseAttendue: cat }), "p");
      const txt = JSON.stringify([proto, cal.calendar]);
      assert.doesNotMatch(txt, /E2 <|Dosage E2|Écho \+ E2|step-up|step-down|Ajuster dose|Adapter la dose/i, `${cat} ${proto.id}`);
      assert.doesNotMatch(txt, /H\+36|Ovitrelle|Décapeptyl|Orgalutran|Cetrotide|3\.75|600mg|200mg|MPA 10|Clomifène/, `${cat} ${proto.id}`);
    }
  }
  const cal = analyzeIVF(profil({ reponseAttendue: "normale" }), "p").calendar.map((d) => d.detail).join(" ");
  assert.match(cal, /Pas d'œstradiol en plus de l'échographie \(R079\)/);
  assert.match(cal, /source en attente dans le RAG/);
});

test("an analysis stored by the previous engine is recomputed for display, not rewritten", () => {
  const ancienne = { id: "old", patientId: "p", protocols: [{ id: "court" }], selectedProtocolId: "court", ohss: { score: 9 }, createdAt: "2026-01-01" };
  const neuve = analyseAJour(ancienne, profil({ reponseAttendue: "normale" }), "p");
  assert.equal(neuve.version, VERSION_MOTEUR_PMA);
  assert.equal(neuve.selectedProtocolId, "antagoniste", "removed protocol falls back to the recommended one");
  assert.equal(ancienne.ohss.score, 9, "stored object untouched");
  const ppos = { ...ancienne, selectedProtocolId: "ppos" };
  assert.equal(analyseAJour(ppos, profil({}), "p").selectedProtocolId, "ppos", "doctor's choice kept when it still exists");
  const courante = analyzeIVF(profil({}), "p");
  assert.equal(analyseAJour(courante, profil({}), "p"), courante);
});

test("Assist: OHSS is a sourced reminder without a numeric score, and passes the source gate", () => {
  const out = scoreOHSS({ is_infertility: true, afc: 25, amh_normalized_pmol: 40, age: 25, previous_ohss: true });
  assert.equal(out.value, null);
  assert.equal(out.risk_level, "unknown");
  assert.match(out.interpretation, /R121/);
  assert.match(out.interpretation, /Antécédent de SHO/);
  assert.ok(estAffichable(versSuggestion(out)));
  assert.equal(scoreOHSS({ is_infertility: false }), null);
});
