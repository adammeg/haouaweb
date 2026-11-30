import test from "node:test";
import assert from "node:assert/strict";
import {
  ajouterComplication,
  alerteEndometre,
  bhcgApresTransfert,
  CATEGORIES_SHO,
  CONDUITES_SHO,
  embryonsVitrifies,
  enregistrerSoutienLuteal,
  enregistrerTransfert,
  gradeSho,
  REPERES_SOUTIEN,
  REPERES_TRANSFERT,
} from "../src/lib/workflow/pma-transfert.ts";
import { ouvrirCycle, cycleOuvert, cloreCycle } from "../src/lib/workflow/pma-cycle.ts";
import { creerEmbryons, definirDevenir, enregistrerFecondation, enregistrerPonction } from "../src/lib/workflow/pma-labo.ts";
import { deriverSansEmpreinte } from "../src/lib/workflow/derive-core.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const appl = (d, r) => {
  assert.equal(typeof r, "object", typeof r === "string" ? r : "");
  return { ...d, ...r };
};
const avecEmbryons = () => {
  let d = { id: "f", specialite: "inf" };
  d = appl(d, ouvrirCycle(d, "icsi", "2026-11-01", "c1"));
  d = appl(d, enregistrerPonction(d, { date: "2026-11-14", ovocytes: 4 }));
  d = appl(d, enregistrerFecondation(d, { date: "2026-11-14", technique: "icsi", origineSperme: "ejacule_frais" }));
  return appl(d, creerEmbryons(d, 3));
};

test("every reference shown is in the RAG with its published strength", () => {
  for (const r of [...REPERES_TRANSFERT, ...REPERES_SOUTIEN, ...Object.values(CONDUITES_SHO).flat()]) {
    const u = unit(r.ragId);
    assert.ok(u, r.ragId);
    assert.equal(r.force, u.grade, r.ragId);
  }
  assert.match(unit("NICE-NG257-2026-1.49.3").text, /endometrium of less than 5 mm thickness is unlikely to result in a pregnancy/);
  assert.match(unit("ESHRE-OS-2025-R105").text, /90 mg once daily for vaginal progesterone gel/);
  assert.match(unit("RCOG-GTG5-2016-R9.7-HBPM").text, /severe or critical OHSS and those admitted with OHSS should receive LMWH prophylaxis/);
});

test("OHSS signs are those of RCOG Table 3; any sign of a worse category classifies there", () => {
  const t = (c) => unit(`RCOG-GTG5-2016-T3-${c}`).text;
  assert.match(t("SEVERE"), /Haematocrit > 0\.45; Hyponatraemia \(sodium < 135 mmol\/l\)/);
  assert.match(t("CRITIQUE"), /Haematocrit > 0\.55; White cell count > 25 000\/ml/);
  assert.match(t("LEGER"), /any feature of severe or critical OHSS should be classified in that category/);
  assert.deepEqual(CATEGORIES_SHO.map((c) => c.signes.length), [3, 4, 8, 6], "same number of features as the source table");
  assert.equal(gradeSho([]), null);
  assert.equal(gradeSho(["ballonnement"]).code, "leger");
  assert.equal(gradeSho(["ballonnement", "nausees"]).code, "modere");
  assert.equal(gradeSho(["douleur_legere", "ht_045"]).code, "severe", "one severe feature is enough");
  assert.equal(gradeSho(["ascite_echo", "thrombose"]).code, "critique");
  assert.ok(CONDUITES_SHO.critique.some((r) => r.ragId === "RCOG-GTG5-2016-R9.2-REA"));
});

test("fresh transfer marks the embryos; frozen transfer uses vitrified embryos of an earlier cycle", () => {
  let d = avecEmbryons();
  assert.equal(enregistrerTransfert(d, { date: "2026-11-19", type: "frais", embryons: [] }), "Choisissez le ou les embryons transférés.");
  assert.equal(enregistrerTransfert(d, { date: "2026-11-13", type: "frais", embryons: ["f-c1-E01"] }), "Le transfert précède la ponction.");
  d = appl(d, definirDevenir(d, "f-c1-E02", { statut: "vitrifie", date: "2026-11-19", support: "Paillette", localisation: "Cuve 1" }));
  d = appl(d, enregistrerTransfert(d, { date: "2026-11-19", type: "frais", embryons: ["f-c1-E01"], echoguide: true, endometreMm: 4.5 }));
  const c = cycleOuvert(d);
  assert.equal(c.embryons[0].devenir.statut, "transfere");
  assert.equal(c.embryons[1].devenir.statut, "vitrifie", "others untouched");
  assert.equal(alerteEndometre(c.transfert).ragId, "NICE-NG257-2026-1.49.3");
  assert.equal(alerteEndometre({ ...c.transfert, endometreMm: 8 }), null);
  d = appl(d, cloreCycle(d, { code: "pas_de_grossesse", date: "2026-12-05" }, new Date("2026-12-05T10:00:00Z")));
  assert.deepEqual(embryonsVitrifies(d), ["f-c1-E02"]);
  d = appl(d, ouvrirCycle(d, "tec", "2027-01-05", "c2"));
  assert.equal(enregistrerTransfert(d, { date: "2027-01-20", type: "congele", embryons: ["f-c1-E01"] }), "Transfert congelé : embryons vitrifiés d'un cycle antérieur uniquement.");
  d = appl(d, enregistrerTransfert(d, { date: "2027-01-20", type: "congele", embryons: ["f-c1-E02"] }));
  assert.equal(d.pma_cycles[0].embryons[1].devenir.statut, "vitrifie", "the closed cycle is not modified");
  assert.deepEqual(cycleOuvert(d).transfert.embryons, ["f-c1-E02"]);
});

test("luteal support, β-hCG read from dated exams, complications and derived events", () => {
  let d = avecEmbryons();
  assert.equal(enregistrerSoutienLuteal(d, { produit: "Progestérone", voie: "vaginale", dose: "", debutLe: "2026-11-14" }), "Indiquez le produit et la dose.");
  d = appl(d, enregistrerSoutienLuteal(d, { produit: "Progestérone", voie: "vaginale", dose: "90 mg/j", debutLe: "2026-11-14" }));
  d = appl(d, enregistrerTransfert(d, { date: "2026-11-19", type: "frais", embryons: ["f-c1-E01"] }));
  d = { ...d, examens: [
    { id: "b0", date: "2026-11-10", kind: "bio", panel: "grossesse", values: { bhcg: "2" }, origin: "saisie" },
    { id: "b1", date: "2026-12-01", kind: "bio", panel: "grossesse", values: { bhcg: "180" }, origin: "saisie" },
  ] };
  assert.deepEqual(bhcgApresTransfert(d, cycleOuvert(d).transfert), [{ date: "2026-12-01", valeur: "180" }]);
  assert.equal(ajouterComplication(d, { date: "2026-11-25", type: "sho" }), "SHO : cochez au moins un signe pour la gradation.");
  d = appl(d, ajouterComplication(d, { date: "2026-11-25", type: "sho", signesSho: ["nausees", "ht_045"] }, "x1"));
  const r = deriverSansEmpreinte("doc", d);
  const cx = r.evenements.find((e) => e.type === "complication");
  assert.equal(cx.donnees.grade_sho.v, "severe");
  assert.equal(cx.episodeId, "ep-f-pma-c1");
  assert.ok(r.evenements.some((e) => e.type === "transfert" && e.date === "2026-11-19"));
  assert.match(r.episode.donnees.pma_soutien_luteal.v, /90 mg\/j/);
});
