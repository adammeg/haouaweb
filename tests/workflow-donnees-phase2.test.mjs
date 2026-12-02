import test from "node:test";
import assert from "node:assert/strict";
import { palmRetenues, retenirPalm, PALM_RETENUES } from "../src/lib/workflow/saignements.ts";
import { choisirMotif } from "../src/lib/workflow/gyn-episodes.ts";
import { basculerSituationMec, situationsActives, syntheseMec } from "../src/lib/workflow/contraception.ts";
import { annulerPrescription, prescrire, prescriptionsOuvertes, statutPrescription } from "../src/lib/workflow/prescriptions.ts";
import { bouclesPatiente } from "../src/lib/workflow/a-traiter.ts";
import { deriverSansEmpreinte } from "../src/lib/workflow/derive-core.ts";

const AUJ = "2026-11-30";
const at = new Date("2026-11-30T10:00:00Z");

test("PALM-COEIN categories are kept on the open bleeding episode only, and reach the derived episode", () => {
  assert.equal(palmRetenues({ id: "x" }), null, "no open episode");
  assert.equal(retenirPalm({ id: "x" }, ["P"]), null);
  let d = { id: "x", specialite: "gyn" };
  d = { ...d, ...choisirMotif(d, "saignements", at) };
  assert.deepEqual(palmRetenues(d), []);
  d = { ...d, ...retenirPalm(d, ["LSM", "P", "inconnu"]) };
  assert.deepEqual(palmRetenues(d), ["P", "LSM"], "source order, unknown codes dropped");
  assert.equal(PALM_RETENUES.length, 10);
  const der = deriverSansEmpreinte("doc", d, []);
  const ep = der.workflow?.episodes?.find((e) => e.motif === "saignements") ?? der.episode ?? null;
  const donnees = ep?.donnees ?? der.episodes?.[0]?.donnees;
  assert.equal(donnees?.g_palm_coein?.v, "P, LSM");
  const clos = { ...d, g_episodes: d.g_episodes.map((e) => ({ ...e, closLe: "2026-11-30" })) };
  assert.equal(palmRetenues(clos), null, "closed episode: nothing to edit");
});

test("MEC situations are saved in the record; a dismissed suggestion stays dismissed", () => {
  let d = { id: "m", imc: "32" };
  assert.deepEqual(situationsActives(d, 30), ["obesite"], "suggestion from BMI");
  d = { ...d, ...basculerSituationMec(d, "migraine_aura", 30, at) };
  assert.deepEqual(d.g_mec, { situations: ["migraine_aura"], ecartees: [], le: AUJ });
  d = { ...d, ...basculerSituationMec(d, "obesite", 30, at) };
  assert.deepEqual(d.g_mec.ecartees, ["obesite"]);
  assert.deepEqual(situationsActives(d, 30), ["migraine_aura"]);
  d = { ...d, ...basculerSituationMec(d, "obesite", 30, at) };
  assert.deepEqual(situationsActives(d, 30).sort(), ["migraine_aura", "obesite"]);
  d = { ...d, ...basculerSituationMec(d, "migraine_aura", 30, at) };
  assert.deepEqual(d.g_mec.situations, []);
  assert.deepEqual(basculerSituationMec(d, "inconnu", 30, at), {});
  const s = Object.fromEntries(syntheseMec(situationsActives({ id: "m", g_mec: { situations: ["migraine_aura"], ecartees: [], le: AUJ } }, 30), 30, "I").map((x) => [x.methode, x.valeur]));
  assert.equal(s.COC, "4");
});

test("prescribed exams: open until a dated result of the same panel, overdue after the doctor's date, cancellable", () => {
  let d = { id: "p", prenom: "Nour", nom: "Test" };
  assert.equal(prescrire(d, { kind: "bio", panel: "nfs", prescritLe: "2026-11-20", attenduLe: "2026-11-10" }), null, "expected date before prescription");
  d = { ...d, ...prescrire(d, { kind: "bio", panel: "nfs", prescritLe: "2026-11-20", attenduLe: "2026-11-25" }, "rx1") };
  d = { ...d, ...prescrire(d, { kind: "echo", panel: "echo_pelvienne", prescritLe: "2026-11-20" }, "rx2") };
  assert.equal(statutPrescription(d, d.examensPrescrits[0], AUJ).etat, "en_retard");
  assert.equal(statutPrescription(d, d.examensPrescrits[1], AUJ).etat, "en_attente", "no expected date: never overdue");
  const b = bouclesPatiente(d, [], AUJ).filter((x) => x.type === "prescription");
  assert.deepEqual(b.map((x) => [x.id, x.echeance, x.retardJours]), [["p-rx-rx1", "2026-11-25", 5]]);
  assert.match(b[0].libelle, /NFS, fer, inflammation, prescrit le 2026-11-20/);
  const avant = { ...d, examens: [{ id: "e0", date: "2026-11-01", kind: "bio", panel: "nfs", values: { hb: "11" }, origin: "saisie" }] };
  assert.equal(statutPrescription(avant, d.examensPrescrits[0], AUJ).etat, "en_retard", "an older exam does not answer the prescription");
  const recu = { ...d, examens: [{ id: "e1", date: "2026-11-28", kind: "bio", panel: "nfs", values: { hb: "11" }, origin: "saisie" }] };
  assert.equal(statutPrescription(recu, d.examensPrescrits[0], AUJ).etat, "recue");
  assert.deepEqual(prescriptionsOuvertes(recu, AUJ).map((p) => p.id), ["rx2"]);
  const annule = { ...d, ...annulerPrescription(d, "rx1", at) };
  assert.equal(annule.examensPrescrits[0].annuleLe, AUJ, "kept, marked cancelled");
  assert.equal(annule.examensPrescrits.length, 2);
  assert.equal(bouclesPatiente(annule, [], AUJ).filter((x) => x.type === "prescription").length, 0);
  assert.equal(annulerPrescription(annule, "rx1", at), null);
});
