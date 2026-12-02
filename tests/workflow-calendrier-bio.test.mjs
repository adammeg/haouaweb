import test from "node:test";
import assert from "node:assert/strict";
import { EXAMENS_ATTENDUS, evaluerBiologie, mois, contexteBio } from "../src/lib/workflow/calendrier-bio.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const flat = (s) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();

test("every expected test points to an existing RAG unit that names it", () => {
  const mots = { groupe: "groupe sanguin", rai: ["agglutinines", "rai :"], toxo: "toxoplasmose", rubeole: "rubeole", syphilis: "syphilis", hbs: "hbs", vih: "vih",
    ecbu: "ecbu", hemogramme: "hemogramme", gaj: "glycemie a jeun", vhc: "hcv", hgpo: "hyperglycemie provoquee", anti: "anti-d", sgb: "streptocoque b", echo: "chographie" };
  for (const e of EXAMENS_ATTENDUS) {
    const u = unit(e.ragId);
    assert.ok(u, `${e.id}: ${e.ragId} missing`);
    const key = Object.keys(mots).find((k) => e.id.startsWith(k));
    assert.ok(key, `${e.id}: no keyword`);
    assert.ok([mots[key]].flat().some((m) => flat(u.text).includes(flat(m))), `${e.id}: « ${mots[key]} » not in ${e.ragId}`);
  }
});

test("windows come from the sources (HAS months, CNGOF 24-28 SA, strep B 35-38 SA)", () => {
  assert.deepEqual(mois(6), { debut: 23.6, fin: 28 });
  assert.deepEqual(mois(8), { debut: 32.3, fin: 36.6 });
  const get = (id) => EXAMENS_ATTENDUS.find((e) => e.id === id);
  assert.deepEqual([get("hgpo").debutSa, get("hgpo").finSa], [24, 28]);
  assert.match(unit("CNGOF-SFD-DG-2010-R03").text, /entre 24 et 28 SA/);
  assert.deepEqual([get("sgb").debutSa, get("sgb").finSa], [35, 38]);
  assert.match(unit("HAS-SUIVI-GROSSESSE-2016-E8-08").text, /entre 35 et 38 SA\) - 8e mois/);
  assert.match(unit("HAS-SUIVI-GROSSESSE-2016-E8-05").text, /Hémogramme - 6e mois$/);
  assert.match(unit("HAS-SUIVI-GROSSESSE-2016-E8-03").text, /6e mois, 8e mois/);
  assert.match(unit("CNGOF-SFD-DG-2010-R01").text, /âge maternel ≥ 35 ans, IMC ≥ 25 kg\/m2/);
});

const dossier = (extra = {}) => ({ id: "p", specialite: "obst", ddn: "1996-01-01", o_ddr: "2026-06-01", o_grp: "O-", o_toxo: "Non immune", o_rubeo: "Immune",
  imc: "22", fam_diabete: "non", o_atcd_dg: "non", examens: [], ...extra });
const etat = (list, id) => list.find((e) => e.id === id).etat;

test("states follow the term and the dated exams", () => {
  const exams = [{ id: "e1", date: "2026-07-01", kind: "bio", values: { groupe: "O-", rai: "neg", toxo: "Non immune", syphilis: "neg", hbs: "neg", vih: "neg" }, origin: "saisie" }];
  const at26 = evaluerBiologie(dossier({ examens: exams }), 26);
  assert.equal(etat(at26, "rai_t1"), "fait");
  assert.equal(etat(at26, "rubeole_t1"), "en_retard", "mandatory and not done before 15 SA");
  assert.equal(etat(at26, "ecbu_t1"), "optionnel", "possible tests are never late");
  assert.equal(etat(at26, "rubeole_suivi"), "non_concerne", "immune");
  assert.equal(etat(at26, "toxo_m6"), "a_faire");
  assert.equal(etat(at26, "toxo_m5"), "en_retard");
  assert.equal(etat(at26, "rai_m6"), "a_faire", "Rh negative");
  assert.equal(etat(at26, "hgpo"), "non_concerne", "no CNGOF risk factor");
  assert.equal(etat(at26, "sgb"), "a_venir");
  assert.equal(etat(at26, "anti_d_28"), "a_verifier");
  assert.equal(etat(at26, "groupe_m8"), "a_venir", "only one blood group determination");
  const rhPos = evaluerBiologie(dossier({ o_grp: "A+", examens: exams }), 26);
  assert.equal(etat(rhPos, "rai_m6"), "non_concerne");
  assert.equal(etat(evaluerBiologie(dossier({ imc: "26" }), 25), "hgpo"), "a_faire", "IMC ≥ 25 (CNGOF-SFD 2010)");
  assert.equal(etat(evaluerBiologie(dossier({ imc: "", fam_diabete: "", o_atcd_dg: "" }), 25), "hgpo"), "a_verifier", "unknown risk factors");
});

test("an exam outside its window does not count, two blood groups complete the card", () => {
  const late = [{ id: "e2", date: "2026-11-20", kind: "bio", values: { toxo: "Non immune" }, origin: "saisie" }];
  const l = evaluerBiologie(dossier({ examens: late }), 25.5);
  assert.equal(etat(l, "toxo_m4"), "en_retard");
  assert.equal(etat(l, "toxo_m6"), "fait");
  const two = [1, 2].map((i) => ({ id: `g${i}`, date: `2026-0${6 + i}-01`, kind: "bio", values: { groupe: "O-" }, origin: "saisie" }));
  assert.equal(contexteBio(dossier({ examens: two })).groupeIncomplet, false);
  assert.equal(etat(evaluerBiologie(dossier({ examens: two }), 34), "groupe_m8"), "non_concerne");
});

test("expected echoes: dated T1 and T3 echoes, Morpho T2 date", () => {
  const ex = [
    { id: "t1", date: "2026-08-20", kind: "echo", panel: "echo_t1", values: { lcc: "62", cn: "1.8" }, origin: "saisie" },
    { id: "t3", date: "2026-12-30", kind: "echo", panel: "echo_croissance", values: { bip: "82" }, origin: "saisie" },
  ];
  const l = evaluerBiologie(dossier({ examens: ex, t2_date: "2026-10-20" }), 33);
  assert.equal(etat(l, "echo_t1"), "fait");
  assert.equal(l.find((e) => e.id === "echo_t1").faitLe, "2026-08-20");
  assert.equal(etat(l, "echo_t2"), "fait", "Morpho T2 module date at 20 SA");
  assert.equal(etat(l, "echo_t3"), "fait", "growth scan at 30+2 SA");
  assert.equal(etat(evaluerBiologie(dossier(), 36), "echo_t3"), "en_retard");
  assert.equal(etat(evaluerBiologie(dossier(), 12), "echo_t1"), "a_faire");
});
