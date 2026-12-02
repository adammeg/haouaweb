import test from "node:test";
import assert from "node:assert/strict";
import { CONDUITES_ACCRETA, FENETRE_ECHO_CIBLEE, evaluerAccreta } from "../src/lib/workflow/accreta.ts";
import { ECHO_PANELS, MEASURES } from "../src/lib/dossier/examens.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("every conduct points to the RAG unit that states it", () => {
  const mots = { echo_ciblee: /greyscale ultrasound scan with colour doppler/, potentiel: /potential case of PAS/, centre: /specialist placenta accreta spectrum centre/,
    irm: /Consider an MRI scan/, senior: /senior obstetrician/ };
  for (const c of CONDUITES_ACCRETA) {
    const u = unit(c.ragId);
    assert.ok(u, `${c.id}: ${c.ragId}`);
    assert.match(u.text, mots[c.id], c.id);
  }
  assert.match(unit("NICE-NG192-2025-1.2.7").text, /around 28 weeks, but no later than 29 weeks/);
  assert.deepEqual([FENETRE_ECHO_CIBLEE.debutSa, FENETRE_ECHO_CIBLEE.finSa], [28, 29]);
});

test("targeted echo and MRI panels: every sign is present / absent / not assessed", () => {
  for (const id of ["echo_pas", "irm_pas"]) for (const a of ECHO_PANELS.find((p) => p.id === id).analytes) assert.ok(MEASURES[a], a);
  for (const a of ["pas_lacunes", "pas_lisere", "pas_myometre", "pas_vessie", "pas_hypervasc", "pas_bombement", "pas_pontants"])
    assert.deepEqual(MEASURES[a].options.map((o) => o.value), ["present", "absent", "non_evalue"], a);
});

const d = (extra = {}) => ({ id: "p", specialite: "obst", examens: [], ...extra });

test("trigger needs a low placenta AND a uterine scar", () => {
  assert.equal(evaluerAccreta(d({ t2_placenta_loc: "praevia" }), 24).declenche, false, "no scar");
  assert.equal(evaluerAccreta(d({ o_ncs: "1" }), 24).declenche, false, "no low placenta");
  const e = evaluerAccreta(d({ t2_placenta_loc: "praevia", o_ncs: "2" }), 24);
  assert.equal(e.declenche, true);
  assert.equal(e.raisonCicatrice, "2 césariennes");
  assert.equal(evaluerAccreta(d({ t2_placenta_loc: "bas", o_cicatrice_uterine: "myomectomie" }), 24).raisonCicatrice, "myomectomie");
  const fromEcho = d({ o_ncs: "1", examens: [{ id: "x", date: "2026-10-01", kind: "echo", panel: "echo_croissance", values: { placenta: "antérieur, bas inséré" }, origin: "saisie" }] });
  assert.equal(evaluerAccreta(fromEcho, 30).declenche, true, "low placenta read from a dated echo");
});

test("targeted echo state follows the 28-29 SA window, suspicion adds the referral", () => {
  const base = d({ t2_placenta_loc: "praevia", o_ncs: "1" });
  assert.equal(evaluerAccreta(base, 26).echoCiblee.etat, "a_venir");
  assert.equal(evaluerAccreta(base, 28.5).echoCiblee.etat, "a_faire");
  assert.equal(evaluerAccreta(base, 29.5).echoCiblee.etat, "en_retard", "NICE: no later than 29 weeks");
  assert.equal(evaluerAccreta(base, 33).echoCiblee.etat, "en_retard");
  const done = evaluerAccreta(d({ t2_placenta_loc: "praevia", o_ncs: "1", examens: [{ id: "a", date: "2026-11-01", kind: "echo", panel: "echo_pas", values: { pas_lacunes: "present", pas_conclusion: "suspecte" }, origin: "saisie" }] }), 30);
  assert.equal(done.echoCiblee.etat, "faite");
  assert.equal(done.suspecte, true);
});
