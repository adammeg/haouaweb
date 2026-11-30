import test from "node:test";
import assert from "node:assert/strict";
import { prochaineAction, progressionEpisode } from "../src/lib/workflow/progression.ts";

const AUJ = "2026-11-30";

test("pregnancy: term of the day and due date from the traced term", () => {
  const d = { id: "p", specialite: "obst", o_terme_obst: { dateOrigineSA: "2026-05-10", dpa: "2027-02-14", ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", convention: "40SA", historique: [] } };
  const p = progressionEpisode(d, AUJ);
  assert.equal(p.type, "obstetrique");
  assert.equal(p.titre, "Grossesse : 29 SA + 1 j");
  assert.match(p.detail, /^DPA 14\/02\/2027$/);
  assert.equal(Math.round(p.ratio * 280), 204);
  assert.equal(progressionEpisode({ ...d, o_episode_cloture: { date: "2026-11-01", issue: "x", le: "2026-11-01" } }, AUJ), null, "closed pregnancy");
});

test("PMA: steps recorded in the open cycle, next step named", () => {
  const d = { id: "f", specialite: "inf", pma_cycles: [{ id: "c1", ouvertLe: "2026-11-01", technique: "icsi", consentementsSignesLe: "2026-11-02", jours: [{ id: "j1", date: "2026-11-03" }, { id: "j2", date: "2026-11-04" }] }] };
  const p = progressionEpisode(d, AUJ);
  assert.equal(p.type, "pma");
  assert.match(p.titre, /^Cycle PMA \(ICSI\) ouvert le /);
  assert.deepEqual(p.etapes.filter((e) => e.faite).map((e) => e.libelle), ["Consentements", "Stimulation"]);
  assert.equal(p.detail, "Étape suivante : déclenchement (J2 de stimulation)");
  assert.equal(p.ratio, 2 / 7);
  assert.equal(progressionEpisode({ ...d, sexe: "M" }, AUJ), null, "never on the man's record");
});

test("gynecology: open episode of the current motif", () => {
  const d = { id: "g", specialite: "gyn", g_motif_code: "saignements", g_episodes: [{ motif: "saignements", ouvertLe: "2026-11-10" }] };
  const p = progressionEpisode(d, AUJ);
  assert.deepEqual([p.type, p.titre], ["gynecologie", "Saignements anormaux"]);
  assert.match(p.detail, /^Épisode ouvert le 10\/11\/2026$/);
  assert.equal(progressionEpisode({ id: "x", specialite: "gyn" }, AUJ), null);
});

test("next action: first open loop, most urgent first", () => {
  const c = { id: "c1", ouvertLe: "2026-11-01", transfert: { date: "2026-11-19", type: "frais", embryons: ["f-c1-E01"] },
    verifications: [{ id: "v1", le: "2026-11-20T10:00", etape: "vitrification", operateur1: "A", operateur2: "B", concordant: false }] };
  const a = prochaineAction({ id: "f", prenom: "A", nom: "B", specialite: "inf", pma_cycles: [c] }, [], AUJ);
  assert.equal(a.urgence, "haute");
  assert.match(a.libelle, /^Vérification discordante/);
  assert.equal(prochaineAction({ id: "x", specialite: "gyn" }, [], AUJ), null);
});

test("PMA: the next step follows the last recorded one, even if earlier ones were skipped", () => {
  const d = { id: "f", specialite: "inf", pma_cycles: [{ id: "c1", ouvertLe: "2026-11-01", transfert: { date: "2026-11-19", type: "frais", embryons: ["e"] } }] };
  assert.equal(progressionEpisode(d, AUJ).detail, "Étape suivante : β-hCG");
  const tout = { ...d, examens: [{ id: "b", date: "2026-12-01", kind: "bio", values: { bhcg: "120" }, origin: "saisie" }] };
  assert.match(progressionEpisode(tout, "2026-12-02").detail, /clôturer le cycle/);
});
