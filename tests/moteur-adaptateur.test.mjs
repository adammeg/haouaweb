// Adaptateur dossier → cas du moteur clinique Python. Dossiers SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CORRESPONDANCES, POSTPARTUM_JOURS, casDepuisDossier } from "../src/lib/moteur/adaptateur.ts";

const VARS = new Map(JSON.parse(readFileSync(new URL("../moteur/data/clinical_engine/variables.json", import.meta.url), "utf8")).variables.map((v) => [v.id, v]));
const terme = (origine) => ({ ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: origine, dateOrigineSA: origine, dpa: "2027-05-01", convention: "40SA", historique: [] });
const obst = (extra = {}) => ({ id: "synth-ad", specialite: "obst", o_terme_obst: terme("2026-07-25"), updatedAt: "2026-12-09T08:00:00Z", ...extra });
const ASOF = { asOf: "2026-12-10" };
const obs = (r, v) => r.cas.observations.find((o) => o.var === v);

test("every correspondence targets a real engine variable, with a value of the right type", () => {
  for (const c of CORRESPONDANCES) assert.ok(VARS.has(c.var), `variable inconnue du moteur : ${c.var}`);
  const d = obst({ ddn: "1990-03-14", o_ta: "150/95", o_par: "1", o_gest: "2", o_ncs: "1", tabac: "non", o_grp: "O-", o_type: "Gémellaire MCBA", o_concept: "FIV / ICSI", o_bandelette: "2+", o_cephalees: "oui", o_vih: "neg", o_toxo: "Immune", imc: "31", ec_poids: "82", ec_taille: "165", hta: "non", o_thrombophilie: "basse", o_atcd_vte: "oui", o_vte_atcd_type: "chirurgie" });
  const r = casDepuisDossier(d, ASOF);
  for (const o of r.cas.observations) {
    const spec = VARS.get(o.var);
    if (spec.type === "boolean") assert.equal(typeof o.value, "boolean", o.var);
    if (spec.type === "number" || spec.type === "integer") assert.equal(typeof o.value, "number", o.var);
    if (spec.type === "enum") assert.ok(spec.values.includes(o.value), `${o.var} : ${o.value}`);
    if (o.unit && spec.technical_bounds) assert.ok(o.unit in spec.technical_bounds, `${o.var} : unité ${o.unit}`);
  }
  assert.deepEqual(r.ecarts, []);
});

test("an empty field is never sent; nothing is turned into « no »", () => {
  const r = casDepuisDossier({ id: "synth-vide", specialite: "gyn" }, ASOF);
  assert.deepEqual(r.cas.observations, []);
  const o = casDepuisDossier(obst(), ASOF);
  assert.deepEqual(o.cas.observations.map((x) => x.var).sort(), ["ga_days", "postpartum", "pregnant"]);
  assert.equal(obs(o, "pregnant").value, true);
  assert.equal(obs(o, "postpartum").value, false, "grossesse en cours, pas d'accouchement : post-partum documenté faux");
});

test("no identity data: no name, no birth date; the reconstructed date gives the same age", () => {
  const d = obst({ nom: "SyntheticSurname", prenom: "Prenom", cin: "12345678", tel: "0600000000", ddn: "1990-12-25" });
  const r = casDepuisDossier(d, ASOF);
  const json = JSON.stringify(r.cas);
  for (const s of ["SyntheticSurname", "Prenom", "12345678", "0600000000", "1990-12-25"]) assert.ok(!json.includes(s), s);
  assert.equal(obs(r, "birth_date").value, "1991-12-10", "35 ans révolus au 10/12/2026 (anniversaire le 25/12)");
  assert.equal(obs(casDepuisDossier(d, { asOf: "2027-01-05" }), "birth_date").value, "1991-01-05", "36 ans au 05/01/2027 : âge à la date de référence, pas à aujourd'hui");
  assert.equal(r.cas.patient_ref, "synth-ad");
});

test("measures keep the entered value and unit, and their date", () => {
  const exam = { id: "e1", date: "2026-12-01", kind: "bio", values: { hb: "9,8", hgpo0: "0.95", hgpo1: "1.85", hgpo2: "1.40" }, origin: "saisie" };
  const r = casDepuisDossier(obst({ o_ta: "165/112", examens: [exam] }), ASOF);
  assert.deepEqual(obs(r, "haemoglobin"), { var: "haemoglobin", value: 9.8, unit: "g/dL", observed_at: "2026-12-01", source: "examen e1" });
  assert.deepEqual({ v: obs(r, "sbp").value, u: obs(r, "sbp").unit, at: obs(r, "sbp").observed_at }, { v: 165, u: "mmHg", at: "2026-12-09" });
  assert.equal(obs(r, "ogtt_75g_fasting").value, 0.95);
  assert.equal(obs(r, "ogtt_75g_fasting").unit, "g/L");
  assert.equal(obs(r, "ogtt_75g_ga_completed_weeks").value, 18, "terme à la date de l'HGPO, pas aujourd'hui");
  assert.equal(obs(r, "ga_days").value, 138);
});

test("an ambiguous unit, an unreadable value or an unvalidated import is not sent, and is reported", () => {
  const imp = { id: "i1", date: "2026-12-01", kind: "bio", values: { hb: "10.2" }, origin: "import" };
  const r = casDepuisDossier(obst({ o_ta: "16/11", examens: [imp], tabac: "peut-être", o_type: "Quadruplés" }), ASOF);
  for (const v of ["sbp", "dbp", "haemoglobin", "smoker", "multiple_pregnancy"]) assert.equal(obs(r, v), undefined, v);
  const vars = r.ecarts.map((e) => e.var);
  for (const v of ["sbp", "haemoglobin", "smoker", "multiple_pregnancy"]) assert.ok(vars.includes(v), v);
  assert.ok(r.anomalies.some((a) => /cmHg/.test(a)), "la PA en cmHg reste signalée");
  const ambigu = casDepuisDossier(obst({ o_hb: "98" }), ASOF);
  assert.equal(obs(ambigu, "haemoglobin"), undefined);
});

test("value tables: « unknown » choices are not sent, partial knowledge is not completed", () => {
  const r = casDepuisDossier(obst({ o_grp: "Inconnu", o_toxo: "Infection active (IgM+)", o_vih: "nd", o_cicatrice_uterine: "cesarienne", o_atcd_vte: "oui" }), ASOF);
  for (const v of ["rhd_negative", "toxoplasma_status", "hiv_positive", "prior_uterine_surgery", "vte_previous_major_surgery", "vte_previous_non_surgical"]) assert.equal(obs(r, v), undefined, v);
  assert.equal(obs(r, "previous_caesarean").value, true);
  assert.deepEqual(r.ecarts, []);
});

test("delivery and closure: pregnancy ends, post-partum window is the documented convention", () => {
  const accouche = (naissance) => obst({ o_accouchement: { naissance: `${naissance}T10:00`, valideLe: naissance } });
  const r = casDepuisDossier(accouche("2026-11-20"), ASOF);
  assert.equal(obs(r, "pregnant").value, false);
  assert.equal(obs(r, "postpartum").value, true);
  assert.equal(obs(r, "ga_days"), undefined, "plus de terme après la naissance");
  assert.equal(POSTPARTUM_JOURS, 42);
  assert.equal(obs(casDepuisDossier(accouche("2026-09-01"), ASOF), "postpartum").value, false);
  const nonValide = casDepuisDossier(obst({ o_accouchement: { naissance: "2026-12-01T10:00" } }), ASOF);
  assert.equal(obs(nonValide, "pregnant").value, true, "accouchement non validé : la grossesse reste en cours");
  const mfiu = casDepuisDossier(obst({ o_episode_cloture: { date: "2026-12-05", issue: "mort_foetale", le: "2026-12-05" } }), ASOF);
  assert.equal(obs(mfiu, "stillbirth_current").value, true);
  const fc = casDepuisDossier(obst({ o_episode_cloture: { date: "2026-12-05", issue: "fausse_couche", le: "2026-12-05" } }), ASOF);
  assert.equal(obs(fc, "post_abortion").value, true);
  assert.equal(obs(fc, "pregnant").value, false);
});

test("every dated hCG level is sent (the engine derives the 48-hour change); workstation inputs with the same meaning only", () => {
  const ex = (id, date, v, origin = "saisie") => ({ id, date, kind: "bio", values: { bhcg: v }, origin });
  const r = casDepuisDossier(obst({ examens: [ex("a", "2026-12-06", "1 000"), ex("b", "2026-12-08", "1100"), ex("c", "2026-12-09", "1500", "import")] }),
    { ...ASOF, poste: { pregnancy_unknown_location: { value: true }, in_labour: { value: true }, haemodynamic_instability: { value: false } } });
  assert.deepEqual(r.cas.observations.filter((o) => o.var === "serum_hcg").map((o) => [o.value, o.observed_at]), [[1000, "2026-12-06"], [1100, "2026-12-08"]]);
  assert.ok(r.ecarts.some((e) => e.var === "serum_hcg" && /non validé/.test(e.raison)));
  assert.equal(obs(r, "pregnancy_unknown_location").value, true);
  assert.equal(obs(r, "haemodynamically_unstable").value, false);
  assert.equal(r.cas.observations.some((o) => /labour/.test(o.var)), false, "« travail établi » n'a pas d'équivalent exact : non transmis");
});

test("D8: flat consultation fields are flagged as approximately dated, dated exams are not", () => {
  const r = casDepuisDossier(obst({ o_ta: "150/95" }), ASOF);
  const sbp = obs(r, "sbp");
  assert.equal(sbp.date_approximate, true);
  assert.match(sbp.source, /^champ /);
  for (const o of r.cas.observations) if (!String(o.source ?? "").startsWith("champ ")) assert.equal(o.date_approximate, undefined, o.var);
});

test("delivery blood loss is sent with the birth date, measured or estimated, only once the delivery is validated", () => {
  const acc = (extra) => ({ o_accouchement: { naissance: "2026-12-10T03:00:00Z", valideLe: "2026-12-10", perteSanguineMl: "1100", ...extra } });
  const m = obs(casDepuisDossier(obst(acc({ perteMesuree: "mesuree" })), ASOF), "postpartum_blood_loss_ml");
  assert.deepEqual([m.value, m.unit, m.observed_at], [1100, "mL", "2026-12-10"]);
  assert.match(m.source, /perte mesurée/);
  assert.match(obs(casDepuisDossier(obst(acc({ perteMesuree: "estimee" })), ASOF), "postpartum_blood_loss_ml").source, /estimée/);
  assert.equal(obs(casDepuisDossier(obst({ o_accouchement: { naissance: "2026-12-10", perteSanguineMl: "1100" } }), ASOF), "postpartum_blood_loss_ml"), undefined);
  assert.equal(obs(casDepuisDossier(obst(acc({ perteSanguineMl: "beaucoup" })), ASOF), "postpartum_blood_loss_ml"), undefined);
});

test("fields already in the dossier are sent: perineum, instrumental birth, delivery complications, infertility, violence, discharge, EFW", () => {
  const acc = { naissance: "2026-12-09", valideLe: "2026-12-09", perinee: "d3b", mode: "ventouse", complicationsMaternelles: ["hpp", "eclampsie"] };
  let r = casDepuisDossier(obst({ o_accouchement: acc, o_violences: "oui", t2_pfe: "1450", t2_date: "2026-12-01" }), ASOF);
  assert.deepEqual([obs(r, "perineal_tear_degree").value, obs(r, "perineal_tear_degree").observed_at], ["3b", "2026-12-09"]);
  assert.equal(obs(r, "instrumental_vaginal_birth").value, true);
  assert.equal(obs(r, "postpartum_haemorrhage").value, true);
  assert.equal(obs(r, "eclampsia").value, true);
  assert.equal(obs(r, "intimate_partner_violence_disclosed").value, true);
  assert.equal(obs(r, "intimate_partner_violence_disclosed").date_approximate, true);
  assert.deepEqual([obs(r, "efw_g").value, obs(r, "efw_g").observed_at], [1450, "2026-12-01"]);
  // une liste de complications non cochée n'est pas un « non » ; la carte d'urgence fait foi quand elle est renseignée
  r = casDepuisDossier(obst({ o_accouchement: { ...acc, complicationsMaternelles: ["hpp"] }, ec_signes_urgence: { postpartum_haemorrhage: { v: "non", le: "2026-12-09T10:00:00Z" } } }), ASOF);
  assert.equal(r.cas.observations.filter((o) => o.var === "postpartum_haemorrhage").length, 1);
  assert.equal(obs(r, "postpartum_haemorrhage").source, "signe d'urgence saisi au dossier");
  assert.equal(obs(r, "eclampsia"), undefined);
  // accouchement non validé : rien n'est transmis
  r = casDepuisDossier(obst({ o_accouchement: { ...acc, valideLe: undefined } }), ASOF);
  assert.equal(obs(r, "perineal_tear_degree"), undefined);
  // valeurs ambiguës non transmises
  r = casDepuisDossier(obst({ o_violences: "refus", g_leuco: "Abondantes", i_cause_inf: "" }), ASOF);
  for (const v of ["intimate_partner_violence_disclosed", "abnormal_vaginal_discharge", "unexplained_infertility"]) assert.equal(obs(r, v), undefined, v);
  r = casDepuisDossier(obst({ g_leuco: "Purulentes", i_cause_inf: "inexpliquee" }), ASOF);
  assert.equal(obs(r, "abnormal_vaginal_discharge").value, true);
  assert.equal(obs(r, "unexplained_infertility").value, true);
});

test("breech presentation and breastfeeding come from the existing fields", () => {
  let r = casDepuisDossier(obst({ ec_presentation: "Siège" }), ASOF);
  assert.equal(obs(r, "breech_presentation").value, true);
  r = casDepuisDossier(obst({ o_pres: "Céphalique" }), ASOF);
  assert.equal(obs(r, "breech_presentation").value, false);
  r = casDepuisDossier(obst({ ec_presentation: "Non précisée" }), ASOF);
  assert.equal(obs(r, "breech_presentation"), undefined);
  const pp = [{ id: "c1", date: "2026-12-01", allaitement: "artificiel" }, { id: "c2", date: "2026-12-08", allaitement: "mixte" }];
  r = casDepuisDossier(obst({ o_postpartum: pp }), ASOF);
  assert.deepEqual([obs(r, "breastfeeding").value, obs(r, "breastfeeding").observed_at], [true, "2026-12-08"]);
});
