import test from "node:test";
import assert from "node:assert/strict";
import { comparerOms2021, dernierSpermogramme, MISES_EN_GARDE_SPERME, OMS_2021_P5 } from "../src/lib/workflow/spermogramme.ts";
import { poseidonClassification } from "../src/lib/clinical/poseidon.ts";
import { ivfProfileFromPatient } from "../src/lib/pma/ivf-profile-mapper.ts";
import { MEASURES, BIO_PANELS } from "../src/lib/dossier/examens.ts";
import { SOURCES_SCORES } from "../src/lib/workflow/sources.ts";
import { estAffichable, versSuggestion } from "../src/lib/workflow/suggestions.ts";
import { scorePOSEIDON } from "../src/lib/assist/scores-pma.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("WHO 2021 fifth percentiles in the app are those of Table 8.3 in the RAG", () => {
  for (const p of OMS_2021_P5) {
    const u = unit(p.ragId);
    assert.ok(u, p.ragId);
    assert.equal(u.status, "VERIFIED");
    const ic = p.ic.replace(/,/g, ".").replace(" à ", "–");
    assert.ok(u.text.includes(`fifth percentile ${p.p5} (${ic})`), `${p.ragId}: ${u.text}`);
    assert.ok(MEASURES[p.analyse]?.examOnly, p.analyse);
  }
  for (const id of MISES_EN_GARDE_SPERME) assert.ok(unit(id), id);
  assert.match(unit("WHO-SEMEN-2021-INTERP").text, /interpreted as a true limit between fertile and infertile men/);
  assert.deepEqual(BIO_PANELS.find((p) => p.id === "spermogramme").analytes, OMS_2021_P5.map((p) => p.analyse));
  assert.ok(MEASURES.caryotype.text && MEASURES.caryotype.examOnly);
});

test("semen analysis: each entered value compared with its fifth percentile, no diagnosis", () => {
  const c = comparerOms2021({ sp_volume: "2,1", sp_concentration: "12", sp_mob_prog: "30", sp_formes: "" });
  const by = Object.fromEntries(c.map((x) => [x.analyse, x]));
  assert.equal(by.sp_volume.valeur, 2.1);
  assert.equal(by.sp_volume.sousP5, false);
  assert.equal(by.sp_concentration.sousP5, true);
  assert.equal(by.sp_mob_prog.sousP5, false, "equal to the fifth percentile is not below it");
  assert.equal(by.sp_formes.sousP5, null, "not entered");
  const d = { id: "h", examens: [
    { id: "a", date: "2026-01-01", kind: "bio", panel: "spermogramme", values: { sp_concentration: "20" }, origin: "saisie" },
    { id: "b", date: "2026-06-01", kind: "bio", panel: "spermogramme", values: { sp_concentration: "9" }, origin: "saisie" },
  ] };
  assert.equal(dernierSpermogramme(d).id, "b");
  assert.equal(dernierSpermogramme(undefined), null);
});

test("POSEIDON thresholds in the code are those of Figure 1 (RAG), and the score now passes the source gate", () => {
  const t = (g) => unit(`POSEIDON-2016-${g}`).text;
  assert.match(t("G1"), /<35 years with adequate ovarian reserve parameters \(AFC≥5; AMH≥1\.2 ng\/ml\)/);
  assert.match(t("G1"), /Subgroup 1a: <4 oocytes; subgroup 1b: 4-9 oocytes retrieved/);
  assert.match(t("G4"), /≥35 years\) with poor ovarian reserve pre-stimulation parameters \(AFC<5; AMH<1\.2 ng\/ml\)/);
  const g = (x) => poseidonClassification(x);
  assert.equal(g({ age: 34, amhNgml: 0.8, afc: 3 }).group, 3);
  assert.equal(g({ age: 35, amhNgml: 0.8, afc: 3 }).group, 4);
  assert.equal(g({ age: 34, amhNgml: 2, afc: 10, previousOocytes: 3 }).subgroup, "1a");
  assert.equal(g({ age: 36, amhNgml: 2, afc: 10, previousOocytes: 9 }).subgroup, "2b");
  assert.equal(g({ age: 36, amhNgml: 2, afc: 10, previousOocytes: 10 }).group, null, "10 oocytes: not low prognosis");
  assert.equal(g({ age: 30, amhNgml: 1.2, afc: 5 }).lowReserve, false, "1.2 and 5 are adequate (≥)");
  assert.equal(g({ age: 30, amhNgml: 0.9, afc: 8 }).lowReserve, true, "discordant markers: flagged, one low marker suffices in the app");
  assert.deepEqual(SOURCES_SCORES.POSEIDON.map((s) => s.ragId), ["POSEIDON-2016-G1"]);
  const out = scorePOSEIDON({ is_infertility: true, age: 34, amh_ngml: 0.8, afc: 3 });
  assert.ok(estAffichable(versSuggestion(out)));
});

test("FIV profile reads the partner's record when the couple is linked", () => {
  const femme = { id: "f", ddn: "1992-01-01", i_age_h: "38", i_spermo: "Normal", couple: { coupleId: "c", conjointId: "h", role: "femme", lieLe: "2026-11-30" } };
  const homme = { id: "h", ddn: "1980-06-15", sexe: "M", i_spermo_res: "oligo" };
  const avec = ivfProfileFromPatient(femme, homme);
  assert.ok(avec.ageH >= 45, "age from his date of birth");
  assert.equal(avec.spermo, "oligo");
  const sans = ivfProfileFromPatient(femme);
  assert.equal(sans.ageH, 38, "no partner record: the woman's historical field");
});
