// Situations cliniques retenues : registre aligné sur le dictionnaire du moteur, saisie horodatée, transmission au moteur.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { SITUATIONS_CLINIQUES, saisirSituation, situationValide, situationsAffichees } from "../src/lib/workflow/situations-cliniques.ts";
import { casDepuisDossier } from "../src/lib/moteur/adaptateur.ts";

const base = new URL("../moteur/data/clinical_engine/", import.meta.url);
const VARS = new Map(JSON.parse(readFileSync(new URL("variables.json", base), "utf8")).variables.map((v) => [v.id, v]));
const RULES = readdirSync(new URL("rules/", base)).filter((f) => f.endsWith(".json"))
  .flatMap((f) => JSON.parse(readFileSync(new URL(`rules/${f}`, base), "utf8")).rules);
const vars = (n, out = new Set()) => {
  if (Array.isArray(n)) n.forEach((x) => vars(x, out));
  else if (n && typeof n === "object") { if (typeof n.var === "string") out.add(n.var); Object.values(n).forEach((x) => vars(x, out)); }
  return out;
};

test("every situation matches the engine dictionary: type, values, validity and the rules that use it", () => {
  for (const s of SITUATIONS_CLINIQUES) {
    const v = VARS.get(s.id);
    assert.ok(v, `variable inconnue : ${s.id}`);
    assert.equal(s.type === "booleen" ? "boolean" : "enum", v.type, s.id);
    if (s.type === "choix") assert.deepEqual(s.options.map((o) => o.value).sort(), [...v.values].sort(), s.id);
    assert.equal(s.validiteJours, v.validity_days, s.id);
    const users = RULES.filter((r) => vars([r.required_variables, r.applicability, r.criteria, r.action_branches]).has(s.id)).map((r) => r.rule_id).sort();
    assert.deepEqual([...s.regles].sort(), users, s.id);
  }
});

const obst = (extra = {}) => ({ id: "synth-sit", specialite: "obst", updatedAt: "2026-12-11T08:00:00Z", ...extra });
const gyn = (extra = {}) => ({ id: "synth-sit-g", specialite: "gyn", updatedAt: "2026-12-11T08:00:00Z", ...extra });

test("entry is timestamped, refuses values outside the dictionary, and can be cleared", () => {
  const t = new Date("2026-12-11T09:00:00Z");
  let p = saisirSituation(obst(), "pprom", "oui", t);
  assert.deepEqual(p.ec_situations.pprom, { v: "oui", le: "2026-12-11T09:00:00.000Z" });
  assert.deepEqual(saisirSituation(obst(), "pprom", "peut-etre", t), {});
  assert.deepEqual(saisirSituation(obst(), "preterm_labour_status", "etabli", t).ec_situations.preterm_labour_status.v, "etabli");
  assert.deepEqual(saisirSituation(obst(), "inconnue", "oui", t), {});
  p = saisirSituation(obst(p), "pprom", null, t);
  assert.equal(p.ec_situations.pprom, undefined);
});

test("situations follow the clinical context; one already entered stays shown", () => {
  const ids = (d) => situationsAffichees(d).map((s) => s.id);
  assert.ok(ids(obst()).includes("pprom"));
  assert.ok(!ids(obst()).includes("igh_suspected"));
  assert.ok(ids(gyn()).includes("igh_suspected"));
  assert.ok(ids(gyn({ ec_situations: { pprom: { v: "oui", le: "2026-12-11T09:00:00Z" } } })).includes("pprom"));
  const s = SITUATIONS_CLINIQUES.find((x) => x.id === "fgr_diagnosed");
  assert.equal(situationValide(s, "2026-11-11T09:00:00Z", "2026-12-11"), true);
  assert.equal(situationValide(s, "2026-11-10T09:00:00Z", "2026-12-11"), false);
});

test("the adapter sends each answer with its entry day; booleans as true/false, choices as the dictionary value", () => {
  const r = casDepuisDossier(obst({ ec_situations: {
    pprom: { v: "oui", le: "2026-12-10T09:00:00Z" }, fgr_diagnosed: { v: "non", le: "2026-12-11T09:00:00Z" },
    preterm_labour_status: { v: "suspecte", le: "2026-12-11T09:00:00Z" }, inconnue: { v: "oui", le: "2026-12-11T09:00:00Z" },
    induction_planned: { v: "oui", le: "2026-12-12T09:00:00Z" } } }), { asOf: "2026-12-11" });
  const o = (v) => r.cas.observations.find((x) => x.var === v);
  assert.deepEqual([o("pprom").value, o("pprom").observed_at], [true, "2026-12-10"]);
  assert.equal(o("fgr_diagnosed").value, false);
  assert.equal(o("preterm_labour_status").value, "suspecte");
  assert.equal(o("inconnue"), undefined);
  assert.equal(o("induction_planned"), undefined, "réponse postérieure à la date de référence");
  assert.equal(o("pprom").date_approximate, undefined);
});

test("the card renders the situations of the context, the entry date, and the rules fed", async () => {
  const { renderToStaticMarkup } = await import("react-dom/server");
  const { createElement } = await import("react");
  const { SituationsCliniquesCard } = await import("../src/components/dossier/situations-cliniques-card.tsx");
  const today = new Date().toISOString();
  const html = renderToStaticMarkup(createElement(SituationsCliniquesCard, {
    draft: obst({ ec_situations: { pprom: { v: "oui", le: today }, fgr_diagnosed: { v: "oui", le: "2025-01-01T09:00:00Z" } } }), patchDraft: () => {} }));
  assert.match(html, /Situations cliniques retenues/);
  assert.match(html, /Rupture prématurée des membranes avant terme retenue/);
  assert.match(html, /retenu 7 j par le moteur/);
  assert.match(html, /À réévaluer/);
  assert.match(html, /OB-RPM-ATB-001/);
  assert.doesNotMatch(html, /Infection génitale haute suspectée/);
});
