import test from "node:test";
import assert from "node:assert/strict";
import { REPERES_POSTPARTUM, CONTACTS_RECOMMANDES, cloturerGrossesse, clotureRefusee, epdsValide, jourPostnatal, contactsTries } from "../src/lib/workflow/postpartum.ts";
import { deriver } from "../src/lib/workflow/derive.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("postpartum landmarks are those of the RAG", () => {
  const mots = { contacts: /minimum of four postnatal care contacts/, depression: /Screening for postpartum depression and anxiety using a validated instrument/,
    allaitement: /exclusively breastfed from birth until 6 months/, bilan: /At each postnatal contact by a midwife, assess the woman's physical health/ };
  for (const r of REPERES_POSTPARTUM) assert.match(unit(r.ragId).text, mots[r.id], r.id);
  assert.equal(CONTACTS_RECOMMANDES, 4);
});

const base = { id: "p1", specialite: "obst", o_ddr: "2026-03-01", createdAt: "2026-04-01T00:00:00Z" };
const accouche = { ...base, o_accouchement: { naissance: "2026-12-01T07:10", mode: "vb_spontanee", valideLe: "2026-12-01T09:00:00Z" } };

test("postnatal day, ordering and EPDS bounds", () => {
  const d = { ...accouche, o_postpartum: [{ id: "b", date: "2026-12-08" }, { id: "a", date: "2026-12-03" }] };
  assert.deepEqual(contactsTries(d).map((c) => c.id), ["a", "b"]);
  assert.equal(jourPostnatal(d, { id: "x", date: "2026-12-03" }), 2);
  assert.equal(jourPostnatal(base, { id: "x", date: "2026-12-03" }), null);
  assert.ok(epdsValide("0") && epdsValide("30") && epdsValide(""));
  assert.ok(!epdsValide("31") && !epdsValide("12.5") && !epdsValide("-1"));
});

test("closure: birth issues need a validated delivery, never twice, nothing erased", () => {
  assert.match(clotureRefusee(base, "naissance_vivante"), /Validez d'abord l'accouchement/);
  assert.equal(clotureRefusee(base, "fausse_couche"), null, "a miscarriage can be closed without delivery");
  const p = cloturerGrossesse(accouche, "naissance_vivante", "2027-01-15", "suites simples", new Date("2027-01-15T10:00:00Z"));
  assert.deepEqual(Object.keys(p), ["o_episode_cloture"], "closure only adds, never removes");
  assert.equal(p.o_episode_cloture.issue, "naissance_vivante");
  assert.equal(cloturerGrossesse({ ...accouche, ...p }, "naissance_vivante", "2027-01-16"), null);
});

test("double write: delivery and contacts become events, closure closes the episode with its issue", () => {
  const d = { ...accouche, o_postpartum: [{ id: "pp1", date: "2026-12-03", epds: "8" }], o_episode_cloture: { date: "2027-01-15", issue: "naissance_vivante", resume: "RAS", le: "2027-01-15T10:00:00Z" } };
  const r = deriver("doc", d);
  assert.equal(r.episode.etat, "clos");
  assert.equal(r.episode.issue.code, "naissance_vivante");
  assert.equal(r.episode.issue.details.resume.v, "RAS");
  const types = r.evenements.map((e) => e.type);
  assert.ok(types.includes("accouchement") && types.includes("post_partum"));
  assert.equal(r.evenements.find((e) => e.type === "post_partum").donnees.epds.v, "8");
  assert.ok(!Object.keys(r.episode.donnees).some((k) => /h_o_(accouchement|postpartum|episode_cloture)/.test(k)), "not duplicated as raw fields");
  assert.equal(deriver("doc", accouche).episode.etat, "ouvert");
});

test("Hawae receives the structured clinical context: delivery, postpartum, issue; never identity nor violence screening", async () => {
  const { buildDossierContextForIa } = await import("../src/lib/ia/build-dossier-context.ts");
  const { contexteDepuisDossier, VERSION_CONTEXTE } = await import("../src/lib/workflow/contexte.ts");
  const d = { ...accouche, nom: "Testnom", prenom: "Testprenom", ddn: "1990-05-05", o_violences: "oui", o_soutien_social: "isolee",
    o_accouchement: { ...accouche.o_accouchement, perinee: "d2", nouveauNes: [{ poids: "3300", apgar5: "10" }] },
    o_postpartum: [{ id: "pp1", date: "2026-12-03", epds: "8", allaitement: "exclusif" }],
    o_episode_cloture: { date: "2027-01-15", issue: "naissance_vivante", le: "2027-01-15T10:00:00Z" } };
  const c = contexteDepuisDossier(d);
  assert.equal(c.version, "contexte-clinique-v2");
  assert.equal(c.episode.etat, "clos");
  assert.equal(c.issue.code, "naissance_vivante");
  assert.equal(c.accouchement.perinee, "d2");
  assert.equal(c.post_partum[0].epds, "8");
  assert.ok(!("depistage_violences" in c.mesures) && !JSON.stringify(c).includes("o_violences"));
  assert.ok(!("nom" in c.patiente.socle) && !("ddn" in c.patiente.socle));
  const txt = buildDossierContextForIa(d);
  assert.ok(txt.includes(`Contexte clinique structuré (${VERSION_CONTEXTE})`));
  assert.ok(!/violence/i.test(txt) && !txt.includes("Testnom") && !txt.includes("Testprenom"));
});
