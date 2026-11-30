import test from "node:test";
import assert from "node:assert/strict";
import { bouclesOuvertes, bouclesPatiente, dernierContact } from "../src/lib/workflow/a-traiter.ts";
import { ajouterMois, echeanceCol } from "../src/lib/workflow/col.ts";
import { ARBRES_COL } from "../src/lib/workflow/col-arbres.ts";

const AUJ = "2026-11-30";
const ex = (id, date, panel, values, kind = "bio") => ({ id, date, kind, panel, values, origin: "saisie" });
const terme = (ddr) => ({ ddr, ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", dateOrigineSA: ddr, dpa: "", historique: [] });

test("overdue pregnancy biology uses today's term and the source of the expected exam", () => {
  // Origine 2026-05-01 : 30 SA + 3 j au 2026-11-30 ; aucun examen daté.
  const d = { id: "g", prenom: "Amel", nom: "Test", o_ddr: "2026-05-01", o_terme_obst: terme("2026-05-01") };
  const b = bouclesPatiente(d, [], AUJ).filter((x) => x.type === "bio_grossesse");
  assert.ok(b.length > 0);
  const rai = b.find((x) => x.id === "g-bio-rai_t1");
  assert.ok(rai, "first-trimester RAI overdue");
  assert.equal(rai.urgence, "haute", "mandatory exam");
  assert.equal(rai.echeance, "2026-08-14", "origin + 15 SA");
  assert.equal(rai.retardJours, 108);
  assert.ok(rai.ragId.startsWith("HAS-SUIVI-GROSSESSE-2016"));
  assert.equal(rai.sansContact, true);
  const close = { ...d, o_episode_cloture: { date: "2026-11-01", issue: "naissance_vivante", le: "x" } };
  assert.equal(bouclesPatiente(close, [], AUJ).filter((x) => x.type === "bio_grossesse").length, 0, "closed pregnancy");
  const fait = { ...d, examens: [ex("r", "2026-06-10", "prenatal_t1", { rai: "negatif" })] };
  assert.ok(!bouclesPatiente(fait, [], AUJ).some((x) => x.id === "g-bio-rai_t1"), "done in the window");
});

test("col: the same rule as the col card (CNGOF step high, HAS routine low)", () => {
  const routine = { id: "c", ddn: "1984-01-01", examens: [ex("a", "2020-06-01", "depistage_col", { col_hpv: "negatif" })] };
  const b = bouclesPatiente(routine, [], AUJ).find((x) => x.type === "col");
  assert.equal(b.echeance, "2025-06-01", "HPV negative: 5 years");
  assert.equal(b.urgence, "basse");
  assert.equal(b.echeance, echeanceCol(routine, 42, AUJ).echeance.date);
  const etapes = ARBRES_COL[1].branches.flatMap((x) => x.etapes.map((e) => ({ ragId: x.ragId, mois: e.mois })));
  const br = etapes.sort((x, y) => x.mois - y.mois)[0];
  assert.ok(ajouterMois("2020-01-10", br.mois) < AUJ, "the scheduled step is overdue");
  const anormal = { id: "c2", ddn: "1999-01-01", examens: [ex("a", "2020-01-10", "depistage_col", { col_cyto: "ascus", col_contexte: "initiale", col_suivi: `${br.ragId}|${br.mois}` })] };
  const b2 = bouclesPatiente(anormal, [], AUJ).find((x) => x.type === "col");
  assert.equal(b2.urgence, "haute");
  assert.equal(b2.echeance, ajouterMois("2020-01-10", br.mois));
  assert.equal(b2.ragId, br.ragId);
  const ajour = { id: "c3", ddn: "1984-01-01", examens: [ex("a", "2025-06-01", "depistage_col", { col_hpv: "negatif" })] };
  assert.equal(bouclesPatiente(ajour, [], AUJ).filter((x) => x.type === "col").length, 0, "not yet due");
});

test("dated exam without any result is an open loop; a filled or future one is not", () => {
  const d = {
    id: "e",
    examens: [
      ex("vide", "2026-11-01", "nfs", {}),
      ex("plein", "2026-11-01", "nfs", { hb: "12" }),
      ex("futur", "2026-12-15", "nfs", {}),
      { ...ex("doc", "2026-11-01", "nfs", {}), documentId: "d1" },
    ],
  };
  const b = bouclesPatiente(d, [], AUJ).filter((x) => x.type === "examen_sans_resultat");
  assert.deepEqual(b.map((x) => x.id), ["e-exam-vide"]);
  assert.equal(b[0].sansContact, false, "an exam dated on the due day counts as contact");
});

test("no contact since the due date, without any arbitrary delay", () => {
  assert.equal(dernierContact({ id: "x", examens: [ex("a", "2026-03-01", "nfs", { hb: "1" })] }, [{ id: "h", date: "2026-05-02T10:00:00Z" }]), "2026-05-02");
  const d = { id: "c", ddn: "1984-01-01", examens: [ex("a", "2020-06-01", "depistage_col", { col_hpv: "negatif" })] };
  assert.equal(bouclesPatiente(d, [], AUJ).find((x) => x.type === "col").sansContact, true);
  assert.equal(bouclesPatiente(d, [{ id: "h", date: "2025-09-01" }], AUJ).find((x) => x.type === "col").sansContact, false);
});

test("all patients and overdue manual reminders, sorted by urgency then delay; upcoming appointment shown", () => {
  const patients = [
    { id: "c", prenom: "Sonia", nom: "Ben Ali", ddn: "1984-01-01", examens: [ex("a", "2020-06-01", "depistage_col", { col_hpv: "negatif" })] },
    { id: "g", prenom: "Amel", nom: "Test", o_ddr: "2026-05-01", o_terme_obst: terme("2026-05-01") },
  ];
  const rappels = [
    { id: "r1", desc: "Rappeler pour résultat", date: "2026-11-20", urgence: "high", patient: "X", done: false },
    { id: "r2", desc: "Fait", date: "2026-11-20", urgence: "high", patient: "X", done: true },
    { id: "r3", desc: "Futur", date: "2026-12-20", urgence: "high", patient: "X", done: false },
  ];
  const rdvs = [{ patient: "ben ali sonia", date: "2026-12-05", statut: "confirme" }];
  const b = bouclesOuvertes(patients, {}, rappels, rdvs, AUJ);
  const rangs = b.map((x) => x.urgence);
  assert.deepEqual([...rangs].sort((a, c) => ["haute", "moyenne", "basse"].indexOf(a) - ["haute", "moyenne", "basse"].indexOf(c)), rangs, "sorted by urgency");
  assert.ok(b.some((x) => x.id === "rappel-r1"));
  assert.ok(!b.some((x) => x.id === "rappel-r2" || x.id === "rappel-r3"));
  assert.equal(b.find((x) => x.type === "col").rdvPrevu, "2026-12-05", "name matched regardless of order and case");
  const hautes = b.filter((x) => x.urgence === "haute").map((x) => x.retardJours);
  assert.deepEqual(hautes, [...hautes].sort((x, y) => y - x), "longest delay first");
});

test("an exam without result is named by its panel label", () => {
  const b = bouclesPatiente({ id: "e", examens: [{ id: "v", date: "2026-11-01", kind: "echo", panel: "echo_pelvienne", values: {}, origin: "saisie" }] }, [], AUJ);
  assert.equal(b[0].libelle, "Écho pelvienne du 2026-11-01 : aucun résultat saisi");
});
