// Signes d'urgence du dossier : saisie horodatée, contexte, transmission au moteur Python et au moteur TypeScript.
// Dossiers SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { SIGNES_URGENCE, contexteUrgence, saisirSigne, signeDuJour, signesAffiches } from "../src/lib/workflow/signes-urgence.ts";
import { casDepuisDossier } from "../src/lib/moteur/adaptateur.ts";
import { RuleRegistry, RULE_CATALOG, buildFactSnapshot, evaluateRules } from "../src/lib/rules/index.ts";
import { GOVERNANCE_DECISIONS } from "../src/lib/rules/governance-decisions.ts";

const VARS = new Map(JSON.parse(readFileSync(new URL("../moteur/data/clinical_engine/variables.json", import.meta.url), "utf8")).variables.map((v) => [v.id, v]));
const terme = (o) => ({ ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: o, dateOrigineSA: o, dpa: "2027-05-01", convention: "40SA", historique: [] });
const obst = (x = {}) => ({ id: "synth-urg", specialite: "obst", o_terme_obst: terme("2026-07-25"), ...x });
const T = new Date("2026-12-10T09:30:00Z");

test("every sign is a boolean engine variable with a short validity, and feeds existing engine rules", () => {
  const dir = new URL("../moteur/data/clinical_engine/rules/", import.meta.url);
  const rules = new Set(readdirSync(dir).filter((f) => f.endsWith(".json")).flatMap((f) => JSON.parse(readFileSync(new URL(f, dir), "utf8")).rules.map((r) => r.rule_id)));
  for (const s of SIGNES_URGENCE) {
    const v = VARS.get(s.id);
    assert.ok(v, `variable inconnue du moteur : ${s.id}`);
    assert.equal(v.type, "boolean", s.id);
    assert.ok(v.validity_days === null || v.validity_days <= 2, `${s.id} : validité ${v.validity_days}`);
    for (const r of s.regles) assert.ok(rules.has(r), `${s.id} : règle inconnue ${r}`);
  }
});

test("an answer is timestamped; clearing removes it; an unknown sign is ignored", () => {
  const p = saisirSigne(obst(), "cord_prolapse", "oui", T);
  assert.deepEqual(p.ec_signes_urgence, { cord_prolapse: { v: "oui", le: "2026-12-10T09:30:00.000Z" } });
  assert.deepEqual(saisirSigne({ ...obst(), ...p }, "cord_prolapse", null, T).ec_signes_urgence, {});
  assert.deepEqual(saisirSigne(obst(), "inconnu", "oui", T), {});
  assert.equal(signeDuJour({ ...obst(), ...p }, "cord_prolapse", "2026-12-10"), "oui");
  assert.equal(signeDuJour({ ...obst(), ...p }, "cord_prolapse", "2026-12-11"), null, "le lendemain, la réponse n'est plus actuelle");
});

test("signs follow the clinical context, and a sign already answered is never hidden", () => {
  const ids = (d) => signesAffiches(d).map((s) => s.id);
  assert.equal(contexteUrgence({ id: "g", specialite: "gyn" }), "hors_grossesse");
  assert.ok(ids({ id: "g", specialite: "gyn" }).includes("adnexal_torsion_suspected"));
  assert.ok(!ids({ id: "g", specialite: "gyn" }).includes("cord_prolapse"));
  assert.ok(ids(obst()).includes("cord_prolapse"));
  const pp = obst({ o_accouchement: { naissance: "2026-12-05T10:00", valideLe: "2026-12-05" } });
  assert.equal(contexteUrgence(pp), "post_partum");
  assert.ok(ids(pp).includes("postpartum_haemorrhage") && !ids(pp).includes("antepartum_haemorrhage"));
  assert.ok(ids({ ...pp, ec_signes_urgence: { antepartum_haemorrhage: { v: "oui", le: T.toISOString() } } }).includes("antepartum_haemorrhage"));
});

test("the adapter sends each answer with the day it was entered (the engine applies the one-day validity)", () => {
  const d = obst({ ec_signes_urgence: { cord_prolapse: { v: "oui", le: "2026-12-10T08:00:00Z" }, eclampsia: { v: "non", le: "2026-12-08T08:00:00Z" } } });
  const obs = casDepuisDossier(d, { asOf: "2026-12-10" }).cas.observations;
  assert.deepEqual(obs.find((o) => o.var === "cord_prolapse"), { var: "cord_prolapse", value: true, observed_at: "2026-12-10", source: "signe d'urgence saisi au dossier" });
  assert.equal(obs.find((o) => o.var === "eclampsia").observed_at, "2026-12-08", "réponse ancienne transmise avec sa date : le moteur la juge périmée");
  assert.equal(obs.some((o) => o.var === "haemodynamically_unstable"), false, "non évalué = non transmis");
});

test("same-day haemodynamic instability raises the existing critical TypeScript alert; an older answer does not", () => {
  const reg = new RuleRegistry(RULE_CATALOG, GOVERNANCE_DECISIONS);
  const run = (le) => evaluateRules(buildFactSnapshot(obst({ ec_signes_urgence: { haemodynamically_unstable: { v: "oui", le } } }), { now: T }), reg, { at: T });
  const today = run("2026-12-10T08:00:00Z");
  assert.equal(today.trace.find((f) => f.ruleId === "OBS-URG-001").outcome, "triggered");
  assert.ok(today.safety.alerts.some((a) => a.ruleId === "OBS-URG-001"));
  const hier = run("2026-12-09T08:00:00Z");
  assert.notEqual(hier.trace.find((f) => f.ruleId === "OBS-URG-001").outcome, "triggered");
});
