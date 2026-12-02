import test from "node:test";
import assert from "node:assert/strict";
import { deriver, differences, typeEpisode } from "../src/lib/workflow/derive.ts";
import { construireContexte, champsManquants } from "../src/lib/workflow/contexte.ts";
import { CHAMP_PAR_ID, verifierSaisie } from "../src/lib/workflow/champs.ts";

const dossier = {
  id: "p1", nom: "Fictive", prenom: "Salma", ddn: "1993-09-02", cin: "09876543", specialite: "obst",
  o_ddr: "2026-05-10", o_concept: "Spontanée", ec_ta: "135/85", ec_poids: "72", o_hu: "26", o_bcf: "142",
  allergies: "Pénicilline", o_grp: "O-", motif: "Suivi de grossesse", o_cephalees: "non", updatedAt: "2026-11-20T09:00:00Z",
  examens: [{ id: "e1", date: "2026-08-02", kind: "bio", panel: "prenatal_t1", values: { hb: "11.2", rai: "neg" }, origin: "saisie" }],
  hawaeIaHistory: [{ q: "x" }],
};

test("a pregnancy file becomes an obstetric episode with a traced term and dated events", () => {
  const r = deriver("doc1", dossier, [{ id: "c1", date: "2026-07-01T10:00:00Z", specialite: "obst", motif: "Suivi", symptomes: "", data: { ...dossier, ec_ta: "120/70" } }]);
  assert.equal(r.episode._id, "ep-p1-obstetrique");
  assert.equal(r.episode.terme.dateOrigineSA, "2026-05-10");
  assert.equal(r.episode.terme.ddrCertitude, "inconnue", "certainty is not invented");
  assert.equal(r.episode.terme.historique[0].par, "reprise");
  assert.equal(r.episode.donnees.ta_systolique.v, 135);
  assert.equal(r.episode.donnees.ta_diastolique.v, 85);
  assert.equal(r.episode.donnees.ta_systolique.unite, "mmHg");
  assert.equal(r.episode.donnees.h_motif.v, "Suivi de grossesse", "unregistered fields are kept, prefixed h_");
  assert.ok(!("h_hawaeIaHistory" in r.episode.donnees) && !("h_ec_ta" in r.episode.donnees));
  assert.equal(r.patient.socle.allergies.v, "Pénicilline");
  assert.equal(r.patient.socle.o_grp.v, "O-");
  assert.ok(!("allergies" in r.episode.donnees), "socle data is not duplicated in the episode");
  const bio = r.evenements.find((e) => e._id === "ev-e1");
  assert.deepEqual([bio.type, bio.date, bio.donnees.hb.v], ["bio", "2026-08-02", "11.2"]);
  const consult = r.evenements.find((e) => e._id === "ev-c1");
  assert.equal(consult.donnees.ta_systolique.v, 120);
  assert.equal(deriver("doc1", dossier).empreinte, deriver("doc1", { ...dossier }).empreinte, "stable fingerprint");
});

test("episode type follows the file's data", () => {
  assert.equal(typeEpisode({ id: "x", specialite: "inf" }), "pma");
  assert.equal(typeEpisode({ id: "x", specialite: "gyn" }), "gynecologie");
  assert.equal(typeEpisode({ id: "x", specialite: "gyn", o_ddr: "2026-01-01" }), "obstetrique");
});

test("audit differences ignore dates and authors, and report explicit states", () => {
  const a = { ta_systolique: { v: 135, etat: "renseigne", origine: "reprise", le: "2026-01-01", par: "reprise" } };
  const b = { ta_systolique: { v: 135, etat: "renseigne", origine: "saisie", le: "2026-02-01", par: "dr" }, bcf_bpm: { v: null, etat: "non_fait", origine: "saisie", le: "2026-02-01", par: "dr" } };
  assert.deepEqual(differences(a, b), [{ champ: "bcf_bpm", avant: null, apres: "non_fait" }]);
});

test("structured context: term at the visit date, no direct identity, blocking vs recommended missing fields", () => {
  const r = deriver("doc1", dossier);
  const ep = { ...r.episode, version: 1 };
  const ctx = construireContexte({ episode: ep, socle: r.patient.socle, date: "2026-11-29", usages: ["miniPIERS", "consultation_prenatale"] });
  assert.equal(ctx.episode.terme_libelle, "29 SA + 0 j"); // 203 jours après la DDR
  assert.equal(ctx.patiente.age, 33);
  for (const k of ["nom", "prenom", "cin", "ddn"]) assert.ok(!(k in ctx.patiente.socle), k);
  assert.equal(ctx.mesures.ta_systolique.v, 135);
  assert.deepEqual(ctx.manquants.bloquants, []);
  const sansTa = { ...ep, donnees: { ...ep.donnees } };
  delete sansTa.donnees.ta_systolique;
  assert.deepEqual(champsManquants(sansTa, ["miniPIERS"]).bloquants.map((m) => m.champ), ["ta_systolique"]);
  sansTa.donnees.ta_systolique = { v: null, etat: "non_fait", origine: "saisie", le: "2026-11-29", par: "dr" };
  assert.deepEqual(champsManquants(sansTa, ["miniPIERS"]).bloquants, [], "« non fait » is an answer");
});

test("input checks give a short message and a one-tap correction for unit slips", () => {
  const ta = CHAMP_PAR_ID.get("ta_systolique");
  assert.deepEqual(verifierSaisie(ta, "135"), { ok: true, valeur: 135 });
  const r = verifierSaisie(ta, "13,5");
  assert.equal(r.ok, false);
  assert.match(r.message, /Vouliez-vous dire 135 mmHg/);
  assert.match(verifierSaisie(ta, "abc").message, /nombre attendu/);
});
