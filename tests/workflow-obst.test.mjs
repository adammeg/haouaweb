import test from "node:test";
import assert from "node:assert/strict";
import { appliquerTerme, lireTermeSaisi, synchroniserTermeDossier } from "../src/lib/workflow/terme-dossier.ts";
import { EXAMEN_NORMAL, NON_FAIT, verifierTa } from "../src/lib/workflow/consultation-obst.ts";
import { deriver } from "../src/lib/workflow/derive.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { gestationalWeeks } from "../src/lib/clinical/parse.ts";

const jour = "2026-11-29T10:00:00Z";

test("legacy term fields follow the retained term and stay current day after day", () => {
  const d = { id: "p", specialite: "obst", o_ddr: "2026-05-10", o_terme: "20 SA + 0j" };
  const p = synchroniserTermeDossier(d, jour);
  assert.deepEqual(p, { o_dpa: "2027-02-14", o_terme: "29 SA + 0j" }, "stale term text is refreshed");
  assert.equal(gestationalWeeks(p.o_terme), 29, "the Assist parser reads the refreshed format");
  assert.deepEqual(synchroniserTermeDossier({ ...d, ...p }, jour), {}, "nothing to do when current");
});

test("choosing the CRL dating updates the legacy DDR used by every existing calculation", () => {
  let d = { id: "p", specialite: "obst", o_concept: "Spontanée" };
  d = { ...d, ...appliquerTerme(d, { ddr: "2026-05-10", ddrCertitude: "certaine" }, "dr") };
  assert.equal(d.o_terme_obst.retenu, "ddr");
  d = { ...d, ...appliquerTerme(d, { datation: { date: "2026-08-02", lccMm: 60, termeEchoJours: lireTermeSaisi("12+4") } }, "dr") };
  assert.equal(d.o_ddr, "2026-05-10", "adding a dating alone changes nothing");
  d = { ...d, ...appliquerTerme(d, { retenu: "lcc" }, "dr", "écart LCC") };
  assert.equal(d.o_ddr, "2026-05-06");
  assert.equal(d.o_terme_obst.ddr, "2026-05-10", "the real DDR is kept in the traced term");
  assert.equal(d.o_terme_obst.historique.at(-1).motif, "écart LCC");
  assert.throws(() => appliquerTerme(d, { retenu: "pma" }, "dr"), /pma/);
});

test("an IVF pregnancy without DDR is dated on the transfer", () => {
  const d = { id: "p", specialite: "obst", o_concept: "FIV / ICSI" };
  const p = appliquerTerme(d, { dateTransfert: "2026-06-20", stadeEmbryonJours: 5 }, "dr");
  assert.equal(p.o_terme_obst.retenu, "pma");
  assert.equal(p.o_ddr, "2026-06-01");
});

test("term input parsing", () => {
  assert.equal(lireTermeSaisi("12+3"), 87);
  assert.equal(lireTermeSaisi("12 SA + 3 j"), 87);
  assert.equal(lireTermeSaisi("12"), 84);
  assert.equal(lireTermeSaisi("douze"), null);
});

test("blood pressure check proposes a one-tap fix for cmHg entries", () => {
  assert.deepEqual(verifierTa("135/85"), { ok: true });
  const r = verifierTa("13/8");
  assert.equal(r.ok, false);
  assert.equal(r.correction, "130/80");
  assert.equal(verifierTa("135").ok, false);
  assert.equal(verifierTa("500/80").correction, undefined, "no fake correction when none is plausible");
});

test("« examen normal » never prefills measurements or tests", () => {
  for (const k of ["o_ta", "o_poids", "o_hu", "o_bandelette"]) assert.ok(!(k in EXAMEN_NORMAL), k);
  assert.ok(NON_FAIT.length >= 4);
});

test("« non fait » reaches the episode as an explicit state, and the doctor's traced term wins", () => {
  let d = { id: "p", specialite: "obst", o_concept: "Spontanée", etatsChamps: { proteinurie_bandelette: "non_fait" } };
  d = { ...d, ...appliquerTerme(d, { ddr: "2026-05-10" }, "dr") };
  const r = deriver("doc", d);
  assert.deepEqual([r.episode.donnees.proteinurie_bandelette.v, r.episode.donnees.proteinurie_bandelette.etat], [null, "non_fait"]);
  assert.equal(r.termeSource, "dossier");
  assert.equal(r.episode.terme.historique[0].par, "dr");
  assert.ok(!("h_o_terme_obst" in r.episode.donnees) && !("h_etatsChamps" in r.episode.donnees));
});

test("Assist reads the current term from the refreshed legacy field", () => {
  const d = { id: "p", specialite: "obst", o_ddr: "2026-05-10" };
  const p = profileFromSnapshot({ ...d, ...synchroniserTermeDossier(d, jour) });
  assert.equal(p.gestational_age_weeks, 29);
});

test("an existing file's DDR is reused when the doctor first qualifies it", () => {
  const d = { id: "p", specialite: "obst", o_ddr: "2026-05-10" };
  const p = appliquerTerme(d, { ddrCertitude: "certaine" }, "dr");
  assert.equal(p.o_terme_obst.ddr, "2026-05-10");
  assert.equal(p.o_terme_obst.ddrCertitude, "certaine");
});
