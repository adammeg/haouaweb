import test from "node:test";
import assert from "node:assert/strict";
import { donneesHommeACopier, dossierConjoint, lienFemme, nouveauCoupleId } from "../src/lib/workflow/pma-couple.ts";
import { basculerVersGrossesse, cloreCycle, clotureCycleRefusee, cycleOuvert, ouvrirCycle } from "../src/lib/workflow/pma-cycle.ts";
import { deriverSansEmpreinte, idEpisode } from "../src/lib/workflow/derive-core.ts";

const at = new Date("2026-11-30T10:00:00Z");
const femme = { id: "f1", nom: "Ben Salah", prenom: "Amira", specialite: "inf", i_age_h: "38", i_spermo: "Oligospermie", i_spermo_res: "15 M/mL", i_cause_inf: "mixte" };

test("partner record: own record, sex M, linked both ways, male data copied and never removed from the woman's record", () => {
  const coupleId = nouveauCoupleId("f1", at);
  assert.equal(dossierConjoint(femme, { nom: "", prenom: "Karim" }, coupleId, at), null, "identity required");
  const h = dossierConjoint(femme, { nom: "Ben Salah", prenom: "Karim" }, coupleId, at);
  assert.equal(h.sexe, "M");
  assert.equal(h.specialite, "inf");
  assert.deepEqual(h.couple, { coupleId, conjointId: "f1", role: "homme", lieLe: "2026-11-30", copieLe: "2026-11-30" });
  assert.equal(h.i_age_h, "38");
  assert.equal(h.i_spermo_res, "15 M/mL");
  assert.equal(h.i_cause_inf, undefined, "only male fields are copied");
  const lien = lienFemme(femme, "h1", coupleId, at);
  assert.deepEqual(lien, { couple: { coupleId, conjointId: "h1", role: "femme", lieLe: "2026-11-30", copieLe: "2026-11-30" } });
  assert.ok(!("i_spermo" in lien), "the woman's own fields are untouched by the link");
  const liee = { ...femme, ...lien };
  assert.equal(liee.i_spermo, "Oligospermie", "kept in the woman's record");
  assert.equal(dossierConjoint(liee, { nom: "X", prenom: "Y" }, "c2", at), null, "already linked");
  assert.equal(lienFemme(liee, "h2", "c2", at), null);
  assert.deepEqual(donneesHommeACopier({ id: "x" }), {});
  assert.equal(lienFemme({ id: "x" }, "h", "c", at).couple.copieLe, undefined, "nothing to copy: no copy date");
});

test("PMA cycle: one open at a time, mandatory closing with an outcome, never on the man's record", () => {
  assert.equal(ouvrirCycle({ id: "h", sexe: "M" }, "fiv", "2026-11-01"), null);
  let d = { ...femme };
  d = { ...d, ...ouvrirCycle(d, "icsi", "2026-11-01", "c1") };
  assert.equal(cycleOuvert(d).id, "c1");
  assert.equal(ouvrirCycle(d, "fiv", "2026-11-02"), null, "one open cycle");
  assert.equal(clotureCycleRefusee(d, { date: "2026-11-20" }), "Choisissez l'issue du cycle.");
  assert.equal(clotureCycleRefusee(d, { code: "grossesse" }), "Indiquez la date de l'issue.");
  assert.equal(clotureCycleRefusee(d, { code: "grossesse", date: "2026-10-01" }), "L'issue ne peut pas précéder l'ouverture du cycle.");
  d = { ...d, ...cloreCycle(d, { code: "grossesse", date: "2026-11-20" }, at) };
  assert.equal(cycleOuvert(d), undefined);
  assert.deepEqual(d.pma_cycles[0], { id: "c1", ouvertLe: "2026-11-01", technique: "icsi", closLe: "2026-11-30", issue: { code: "grossesse", date: "2026-11-20" } });
  assert.equal(clotureCycleRefusee(d, { code: "annule", date: "2026-11-30" }), "Aucun cycle ouvert.");
});

test("switch to pregnancy: traced PMA term from transfer date and embryo age", () => {
  let d = { ...femme, ...ouvrirCycle(femme, "fiv", "2026-11-01", "c1") };
  assert.equal(basculerVersGrossesse(d, { dateTransfert: "2026-11-18", stadeEmbryonJours: 5 }, "médecin", at), null, "cycle not closed on pregnancy");
  d = { ...d, ...cloreCycle(d, { code: "grossesse", date: "2026-11-30" }, at) };
  assert.equal(basculerVersGrossesse(d, { dateTransfert: "2026-11-18", stadeEmbryonJours: 4 }, "médecin", at), null, "embryo age 2, 3, 5 or 6");
  const p = basculerVersGrossesse(d, { dateTransfert: "2026-11-18", stadeEmbryonJours: 5 }, "médecin", at);
  assert.equal(p.specialite, "obst");
  assert.equal(p.o_concept, "FIV / ICSI");
  assert.equal(p.o_terme_obst.retenu, "pma");
  assert.equal(p.o_terme_obst.dateOrigineSA, "2026-10-30", "transfer - (5 + 14) days");
  assert.equal(basculerVersGrossesse({ ...d, ...p }, { dateTransfert: "2026-11-18", stadeEmbryonJours: 5 }, "médecin", at), null, "term already exists");
  const ponction = basculerVersGrossesse(d, { datePonction: "2026-11-13" }, "médecin", at);
  assert.equal(ponction.o_terme_obst.dateOrigineSA, "2026-10-30", "retrieval - 14 days");
});

test("derivation: one episode per cycle with its outcome, coupleId, sex, couple document from the woman's record", () => {
  const coupleId = "couple-f1-x";
  let d = { ...femme, couple: { coupleId, conjointId: "h1", role: "femme", lieLe: "2026-11-30" } };
  d = { ...d, ...ouvrirCycle(d, "fiv", "2026-11-01", "c1") };
  assert.equal(idEpisode(d), "ep-f1-pma-c1");
  let r = deriverSansEmpreinte("doc", d);
  assert.equal(r.episode._id, "ep-f1-pma-c1");
  assert.equal(r.episode.etat, "ouvert");
  assert.equal(r.episode.ouvertLe, "2026-11-01");
  assert.equal(r.episode.coupleId, coupleId);
  assert.equal(r.episode.donnees.pma_technique.v, "fiv");
  assert.equal(r.patient.sexe, "F");
  assert.deepEqual(r.couple, { _id: coupleId, doctorId: "doc", femmePatientId: "f1", hommePatientId: "h1", createdAt: "2026-11-30" });
  assert.ok(!("h_couple" in r.episode.donnees) && !("h_pma_cycles" in r.episode.donnees) && !("h_sexe" in r.episode.donnees));
  d = { ...d, ...cloreCycle(d, { code: "pas_de_grossesse", date: "2026-11-28", resume: "βhCG négative" }, at) };
  r = deriverSansEmpreinte("doc", d);
  assert.equal(r.episode.etat, "clos");
  assert.equal(r.episode.issue.code, "pas_de_grossesse");
  assert.equal(r.episode.issue.details.resume.v, "βhCG négative");
  d = { ...d, ...ouvrirCycle(d, "tec", "2027-01-10", "c2") };
  assert.equal(idEpisode(d), "ep-f1-pma-c2", "a new cycle is a new episode");
  const homme = { id: "h1", sexe: "M", specialite: "inf", couple: { coupleId, conjointId: "f1", role: "homme", lieLe: "2026-11-30" } };
  const rh = deriverSansEmpreinte("doc", homme);
  assert.equal(rh.patient.sexe, "M");
  assert.equal(rh.couple, undefined, "the couple document is written once, from the woman's record");
  assert.equal(rh.episode.coupleId, coupleId);
  assert.equal(idEpisode({ id: "z", specialite: "inf" }), "ep-z-pma", "no cycle: previous identifier unchanged");
});
