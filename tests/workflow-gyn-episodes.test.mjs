import test from "node:test";
import assert from "node:assert/strict";
import { MOTIFS_GYN, choisirMotif, cloreMotif, motifCourant, motifDepuisTexte, episodeOuvert } from "../src/lib/workflow/gyn-episodes.ts";
import { deriver, idEpisode } from "../src/lib/workflow/derive.ts";
import { emptyConsultFields } from "../src/lib/patient-utils.ts";
import { GYN_MOTIFS } from "../src/lib/dossier/anamnese-config.ts";

test("the twelve motifs of § 7.1, and every legacy motif maps to one of them", () => {
  assert.equal(MOTIFS_GYN.length, 12);
  for (const o of GYN_MOTIFS) assert.ok(motifDepuisTexte(o.label), o.label);
  assert.equal(motifDepuisTexte("Métrorragies / Ménorragies"), "saignements");
  assert.equal(motifDepuisTexte("Dépistage (frottis)"), "col");
  assert.equal(motifDepuisTexte("Masse pelvienne"), "masse_annexielle");
});

const base = { id: "g1", specialite: "gyn", createdAt: "2026-01-01T00:00:00Z" };

test("choosing a motif opens its episode once; closing records the resolution", () => {
  const at = new Date("2026-11-29T10:00:00Z");
  const p1 = choisirMotif(base, "saignements", at);
  assert.equal(p1.g_motif_code, "saignements");
  assert.equal(p1.motif, "Saignements anormaux", "free-text motif filled only when empty");
  assert.deepEqual(p1.g_episodes, [{ motif: "saignements", ouvertLe: "2026-11-29" }]);
  const d1 = { ...base, ...p1 };
  assert.equal(choisirMotif(d1, "saignements", at).g_episodes, undefined, "no duplicate open episode");
  assert.equal(choisirMotif({ ...base, motif: "texte du médecin" }, "col", at).motif, undefined, "never overwrites the free text");
  const c = cloreMotif(d1, "saignements", "polype réséqué", new Date("2026-12-20T10:00:00Z"));
  assert.deepEqual(c.g_episodes, [{ motif: "saignements", ouvertLe: "2026-11-29", closLe: "2026-12-20", resolution: "polype réséqué" }]);
  assert.equal(cloreMotif({ ...d1, ...c }, "saignements"), null);
  assert.equal(episodeOuvert({ ...d1, ...c }, "saignements"), undefined);
});

test("double write: one gynecology episode per motif, closed with its resolution", () => {
  assert.equal(idEpisode({ ...base, g_motif_code: "col" }), "ep-g1-gyn-col");
  assert.equal(idEpisode({ ...base, motif: "Contraception" }), "ep-g1-gyn-contraception", "legacy motif inferred");
  assert.equal(idEpisode(base), "ep-g1-gynecologie", "no motif: previous single episode id");
  assert.equal(idEpisode({ id: "o1", specialite: "obst" }), "ep-o1-obstetrique");
  const d = { ...base, g_motif_code: "saignements", g_episodes: [{ motif: "saignements", ouvertLe: "2026-11-29", closLe: "2026-12-20", resolution: "polype réséqué" }] };
  const r = deriver("doc", d);
  assert.equal(r.episode._id, "ep-g1-gyn-saignements");
  assert.equal(r.episode.motif, "saignements");
  assert.equal(r.episode.etat, "clos");
  assert.equal(r.episode.issue.details.resolution.v, "polype réséqué");
  assert.ok(!Object.keys(r.episode.donnees).some((k) => /g_episodes|g_motif_code/.test(k)));
  assert.equal(deriver("doc", { ...d, g_episodes: [...d.g_episodes, { motif: "saignements", ouvertLe: "2027-03-01" }] }).episode.etat, "ouvert", "reopened");
});

test("a new consultation resets the motif code but keeps the episodes", () => {
  const f = emptyConsultFields();
  assert.equal(f.g_motif_code, "");
  assert.ok(!("g_episodes" in f));
  assert.equal(motifCourant({ ...base, g_motif_code: "", motif: "" }), undefined);
});
