import test from "node:test";
import assert from "node:assert/strict";
import { bouclesPma } from "../src/lib/workflow/pma-boucles.ts";
import { bouclesPatiente } from "../src/lib/workflow/a-traiter.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const AUJ = "2026-12-10";
const emb = (rang, devenir) => ({ id: `f-c1-E0${rang}`, rang, observations: [], ...(devenir ? { devenir } : {}) });
const base = (cycle, extra = {}) => ({ id: "f", prenom: "Amel", nom: "Test", specialite: "inf", pma_cycles: [cycle], ...extra });

test("witnessing discordance stays open until a later concordant check of the same step", () => {
  assert.match(loadClinicalBundle().units.find((u) => u.id === "ESHRE-LAB-2026-T12-03").text, /escalation protocol/);
  const v = (id, le, etape, concordant) => ({ id, le, etape, operateur1: "A", operateur2: "B", concordant });
  const c = { id: "c1", ouvertLe: "2026-11-01", verifications: [v("v1", "2026-11-20T10:00", "vitrification", false)] };
  const b = bouclesPma(base(c));
  assert.equal(b.length, 1);
  assert.equal(b[0].code, "discordance");
  assert.equal(b[0].urgence, "haute");
  assert.match(b[0].libelle, /\(vitrification\)/);
  assert.equal(bouclesPma(base({ ...c, verifications: [...c.verifications, v("v2", "2026-11-20T11:00", "fecondation", true)] })).length, 1, "another step does not resolve it");
  assert.equal(bouclesPma(base({ ...c, verifications: [...c.verifications, v("v3", "2026-11-20T11:00", "vitrification", true)] })).length, 0, "resolved by a later concordant check");
});

test("after a transfer: no βhCG received or prescribed is a loop; a received βhCG asks for closing", () => {
  const c = { id: "c1", ouvertLe: "2026-11-01", transfert: { date: "2026-11-19", type: "frais", embryons: ["f-c1-E01"] } };
  assert.deepEqual(bouclesPma(base(c)).map((b) => b.code), ["suivi_transfert"]);
  const prescrite = base(c, { examensPrescrits: [{ id: "rx", kind: "bio", panel: "grossesse", prescritLe: "2026-11-19", attenduLe: "2026-12-01" }] });
  assert.deepEqual(bouclesPma(prescrite), [], "a βhCG prescription covers the follow-up (its own loop handles the delay)");
  const recue = base(c, { examens: [{ id: "b", date: "2026-12-01", kind: "bio", panel: "grossesse", values: { bhcg: "250" }, origin: "saisie" }] });
  const b = bouclesPma(recue);
  assert.deepEqual(b.map((x) => x.code), ["cloture"]);
  assert.equal(b[0].echeance, "2026-12-01");
  assert.equal(bouclesPma(base({ ...c, closLe: "2026-12-02", issue: { code: "grossesse", date: "2026-12-01" } }, { examens: recue.examens })).length, 0, "closed cycle");
});

test("all embryos with an outcome and no transfer: closing expected; stored embryos after a closed cycle without pregnancy", () => {
  const ouvert = { id: "c1", ouvertLe: "2026-11-01", ponction: { date: "2026-11-14", ovocytes: 3 },
    embryons: [emb(1, { statut: "vitrifie", date: "2026-11-19", support: "P", localisation: "L" }), emb(2, { statut: "ecarte", date: "2026-11-18" })] };
  const b = bouclesPma(base(ouvert));
  assert.deepEqual(b.map((x) => x.code), ["cloture"]);
  assert.equal(b[0].echeance, "2026-11-19");
  assert.equal(bouclesPma(base({ ...ouvert, embryons: [...ouvert.embryons, emb(3)] })).length, 0, "an embryo still without outcome");
  const clos = { ...ouvert, closLe: "2026-11-20", issue: { code: "sans_transfert", date: "2026-11-20" } };
  const c = bouclesPma(base(clos));
  assert.deepEqual(c.map((x) => [x.code, x.urgence, x.echeance]), [["embryons_conserves", "basse", "2026-11-20"]]);
  const tec = { id: "c2", ouvertLe: "2027-01-05", closLe: "2027-02-01", issue: { code: "pas_de_grossesse", date: "2027-02-01" }, transfert: { date: "2027-01-20", type: "congele", embryons: ["f-c1-E01"] } };
  assert.equal(bouclesPma({ ...base(clos), pma_cycles: [clos, tec] }).length, 0, "the stored embryo was transferred later");
  assert.equal(bouclesPma({ ...base(clos), sexe: "M" }).length, 0, "never on the man's record");
});

test("PMA loops appear in the À traiter list with their urgency", () => {
  const c = { id: "c1", ouvertLe: "2026-11-01", transfert: { date: "2026-11-19", type: "frais", embryons: ["f-c1-E01"] } };
  const b = bouclesPatiente(base(c), [], AUJ).filter((x) => x.type === "pma");
  assert.equal(b.length, 1);
  assert.equal(b[0].retardJours, 21);
  assert.equal(b[0].patient, "Amel Test");
  assert.equal(b[0].sansContact, true);
});
