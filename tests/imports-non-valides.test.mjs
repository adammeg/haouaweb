// Un résultat importé (PDF, photo, OCR ou DICOM de l'échographe) n'est pris en compte qu'après validation par le
// médecin : ni moteur clinique, ni Assist, ni alertes, ni chat avant. Dossiers SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import { projectLatest, resultatsEnAttente, sansResultatsNonValides, saveExam, validerExamen } from "../src/lib/dossier/examens.ts";
import { casDepuisDossier } from "../src/lib/moteur/adaptateur.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { buildFactSnapshot } from "../src/lib/rules/facts.ts";
import { buildDossierContextForIa } from "../src/lib/ia/build-dossier-context.ts";
import { examensDepuisPont, parseOcrBlock } from "../src/lib/bridge/field-map.ts";

const d0 = { id: "synth-imp", specialite: "obst", o_terme_obst: { dateOrigineSA: "2026-06-01", retenu: "ddr" }, updatedAt: "2026-12-10T08:00:00Z" };
const importe = { id: "imp1", date: "2026-12-09", kind: "bio", panel: "bilan_t1", values: { tsh: "6.2", vih: "pos", hb: "8.1" }, origin: "import" };
const ASOF = { asOf: "2026-12-10" };
const vars = (d) => casDepuisDossier(d, ASOF).cas.observations.map((o) => o.var);
const SENSIBLES = ["tsh_mu_l", "hiv_positive", "haemoglobin"];

test("an imported, unvalidated exam is not copied into the dossier fields; validation copies it", () => {
  const d = { ...d0, ...saveExam(d0, importe) };
  assert.equal(d.bio_tsh, undefined);
  assert.equal(d.o_vih, undefined);
  assert.equal(d.o_hb, undefined);
  assert.deepEqual(projectLatest([importe]), {});
  const v = { ...d, ...validerExamen(d, "imp1", "dr") };
  assert.equal(v.bio_tsh, "6.2");
  assert.equal(v.o_vih, "pos");
  assert.ok(v.examens.find((e) => e.id === "imp1").valideLe);
});

test("engine: nothing from an unvalidated import is sent, before or after a save; everything after validation", () => {
  const d = { ...d0, ...saveExam(d0, importe) };
  assert.deepEqual(vars(d).filter((v) => SENSIBLES.includes(v)), []);
  const v = { ...d, ...validerExamen(d, "imp1", "dr") };
  assert.deepEqual(vars(v).filter((x) => SENSIBLES.includes(x)).sort(), [...SENSIBLES].sort());
});

test("dossiers saved before the fix: a field still holding an unvalidated imported value is read as empty (or the last validated value)", () => {
  const valide = { id: "v1", date: "2026-11-01", kind: "bio", panel: "bilan_t1", values: { tsh: "2.1" }, origin: "saisie" };
  const ancien = { ...d0, examens: [valide, importe], bio_tsh: "6.2", o_vih: "pos", o_hb: "8.1", bio_hb: "8.1", ec_poids: "70" };
  const s = sansResultatsNonValides(ancien);
  assert.equal(s.bio_tsh, "2.1", "ramené à la dernière valeur validée");
  assert.equal(s.o_vih, "");
  assert.equal(s.o_hb, "");
  assert.equal(s.ec_poids, "70", "les autres champs sont inchangés");
  assert.equal(sansResultatsNonValides(d0), d0, "rien à faire : même objet");
  assert.deepEqual(vars(ancien).filter((v) => ["hiv_positive", "haemoglobin"].includes(v)), []);
  assert.equal(casDepuisDossier(ancien, ASOF).cas.observations.find((o) => o.var === "tsh_mu_l").value, 2.1);
});

test("Assist and the TypeScript rules never use the copy; the imported exam itself stays visible as « suspected »", () => {
  const ancien = { ...d0, examens: [importe], o_hb: "8.1", bio_hb: "8.1", bio_tsh: "6.2" };
  const p = profileFromSnapshot(ancien);
  assert.ok(!JSON.stringify(p).includes("6.2"), "aucun score Assist sur la TSH non validée");
  const f = buildFactSnapshot(ancien, { now: new Date("2026-12-10T09:00:00Z") }).facts.hb;
  assert.equal(f.validated, false, "l'hémoglobine importée reste signalée, non validée");
});

test("chat: pending results are listed as pending, never mixed with the dossier values", () => {
  const ancien = { ...d0, examens: [importe], bio_tsh: "6.2", o_vih: "pos" };
  assert.deepEqual(resultatsEnAttente(ancien).length, 3);
  const ctx = buildDossierContextForIa(ancien);
  const [avant, attente] = ctx.split("EN ATTENTE DE VALIDATION");
  assert.ok(attente && /6\.2/.test(attente), "listé dans le bloc « en attente »");
  assert.ok(!/6\.2/.test(avant), "pas avant ce bloc");
});

test("ultrasound bridge: OCR lines are read (HC no longer crashes) and become imported exams to validate", () => {
  const champs = parseOcrBlock("BIP: 55\nHC: 200\nAC: 180,5\nEFW: 1450\nFHR: 142\nUA-PI");
  assert.deepEqual(champs, { t2_bip: "55", t2_pc: "200", t2_ca: "180.5", t2_pfe: "1450", t2_fcf: "142" });
  let n = 0;
  const { examens, restes } = examensDepuisPont({ ...champs, t2_ip_ao: "1.1" }, "2026-12-10", () => `e${++n}`, "OCR échographe");
  assert.equal(examens.length, 2);
  assert.ok(examens.every((e) => e.origin === "import" && !e.valideLe && e.kind === "echo"));
  assert.deepEqual(examens.find((e) => e.panel === "echo_croissance").values, { bip: "55", pc: "200", ca: "180.5", pfe: "1450" });
  assert.deepEqual(restes, { t2_fcf: "142" });
  const d = examens.reduce((acc, e) => ({ ...acc, ...saveExam(acc, e) }), d0);
  assert.ok(!vars(d).includes("efw_g"), "poids fœtal importé non transmis avant validation");
});
