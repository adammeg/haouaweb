import test from "node:test";
import assert from "node:assert/strict";
import {
  ajouterObservation,
  ajouterVerification,
  creerEmbryons,
  definirDevenir,
  definirPn,
  enregistrerFecondation,
  enregistrerPonction,
  idEmbryon,
  recapLabo,
  scoreGardner,
} from "../src/lib/workflow/pma-labo.ts";
import { ouvrirCycle, cycleOuvert } from "../src/lib/workflow/pma-cycle.ts";
import { definirDeclenchement } from "../src/lib/workflow/pma-stimulation.ts";
import { deriverSansEmpreinte } from "../src/lib/workflow/derive-core.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const appl = (d, r) => {
  assert.equal(typeof r, "object", typeof r === "string" ? r : "");
  return { ...d, ...r };
};
const cycle = () => {
  const d = { id: "f", specialite: "inf" };
  return { ...d, ...ouvrirCycle(d, "icsi", "2026-11-01", "c1") };
};

test("sources: Istanbul 2025 table 9 (Gardner) and ESHRE LAB 2026 witnessing are in the RAG", () => {
  assert.match(unit("ISTANBUL-2025-BLASTO-GARDNER").text, /The Gardner grading system for blastocyst scoring should be used/);
  assert.match(unit("ISTANBUL-2025-BLASTO-D").text, /Non-viable blastocysts should be graded as ‘D’/);
  assert.match(unit("ISTANBUL-2025-T9-EXPANSION").text, /6 = Hatched blastocyst/);
  assert.match(unit("ISTANBUL-2025-T9-ICM").text, /D = No visible cells, or presence of degenerating cells/);
  assert.match(unit("ISTANBUL-2025-T9-TE").text, /A = Many cells forming a cohesive epithelium/);
  assert.match(unit("ESHRE-LAB-2026-T12-02").text, /two qualified staff members \(double eyewitness\)/);
  assert.match(unit("ESHRE-LAB-2026-T12-03").text, /witnessing discrepancy should trigger a predefined escalation protocol/);
  assert.match(unit("ESHRE-LAB-2026-T04-01").text, /unique identification of patients and their reproductive cells/);
});

test("retrieval and fertilisation: consistent counts and dates", () => {
  let d = cycle();
  d = appl(d, definirDeclenchement(d, { produit: "agoniste", dose: "0,2 mg", heure: "2026-11-12T21:30" }));
  assert.equal(enregistrerFecondation(d, { date: "2026-11-14", technique: "icsi", origineSperme: "ejacule_frais" }), "Enregistrez d'abord la ponction.");
  assert.equal(enregistrerPonction(d, { date: "2026-11-11", ovocytes: 8 }), "La ponction précède le déclenchement.");
  assert.equal(enregistrerPonction(d, { date: "2026-11-14", ovocytes: 8, mii: 6, mi: 2, gv: 1 }), "MII + MI + GV + dégénérés dépasse le nombre d'ovocytes recueillis.");
  assert.equal(enregistrerPonction(d, { date: "2026-11-14", ovocytes: 7.5 }), "Les nombres d'ovocytes doivent être des entiers positifs.");
  d = appl(d, enregistrerPonction(d, { date: "2026-11-14", ovocytes: 8, mii: 6, mi: 1, gv: 1 }));
  assert.equal(enregistrerFecondation(d, { date: "2026-11-13", technique: "icsi", origineSperme: "ejacule_frais" }), "La fécondation ne peut pas précéder la ponction.");
  d = appl(d, enregistrerFecondation(d, { date: "2026-11-14", technique: "icsi", origineSperme: "chirurgical" }));
  assert.equal(cycleOuvert(d).fecondation.origineSperme, "chirurgical");
});

test("embryos: unique identifiers, observations with Gardner score, outcome with storage location", () => {
  let d = cycle();
  d = appl(d, enregistrerPonction(d, { date: "2026-11-14", ovocytes: 3, mii: 3 }));
  assert.equal(creerEmbryons(d, 1), "Enregistrez d'abord la ponction et la fécondation.");
  d = appl(d, enregistrerFecondation(d, { date: "2026-11-14", technique: "icsi", origineSperme: "ejacule_frais" }));
  d = appl(d, creerEmbryons(d, 2));
  assert.equal(creerEmbryons(d, 2), "Plus d'embryons que d'ovocytes recueillis.");
  d = appl(d, creerEmbryons(d, 1));
  const ids = cycleOuvert(d).embryons.map((e) => e.id);
  assert.deepEqual(ids, ["f-c1-E01", "f-c1-E02", "f-c1-E03"]);
  assert.equal(new Set(ids).size, 3);
  assert.equal(idEmbryon("f", "c1", 12), "f-c1-E12");
  d = appl(d, definirPn(d, "f-c1-E01", "2PN"));
  d = appl(d, ajouterObservation(d, "f-c1-E01", { jour: 3, date: "2026-11-17", cellules: 8, fragmentationPct: 5 }));
  assert.equal(ajouterObservation(d, "f-c1-E01", { jour: 5, date: "2026-11-19", icm: "A", te: "B" }), "Indiquez le stade d'expansion avec les grades ICM et TE.");
  assert.equal(ajouterObservation(d, "f-c1-E01", { jour: 5, date: "2026-11-19", expansion: 7 }), "Expansion de 1 à 6 (consensus d'Istanbul 2025, table 9).");
  assert.equal(ajouterObservation(d, "f-c1-E01", { jour: 8, date: "2026-11-22" }), "Jour d'observation de J1 à J7.");
  d = appl(d, ajouterObservation(d, "f-c1-E01", { jour: 5, date: "2026-11-19", expansion: 4, icm: "A", te: "B" }));
  const e1 = cycleOuvert(d).embryons[0];
  assert.deepEqual(e1.observations.map((o) => o.jour), [3, 5]);
  assert.equal(scoreGardner(e1.observations.at(-1)), "4AB");
  assert.equal(scoreGardner(e1.observations[0]), null);
  assert.equal(definirDevenir(d, "f-c1-E01", { statut: "vitrifie", date: "2026-11-19" }), "Vitrification : indiquez le support et la localisation.");
  d = appl(d, definirDevenir(d, "f-c1-E01", { statut: "vitrifie", date: "2026-11-19", support: "Paillette fermée", localisation: "Cuve 2, canister B, position 4" }));
  d = appl(d, definirDevenir(d, "f-c1-E02", { statut: "ecarte", date: "2026-11-19", motif: "Arrêt de développement" }));
  assert.deepEqual(
    (({ embryons, deuxPn, blastocystes, vitrifies, ecartes }) => ({ embryons, deuxPn, blastocystes, vitrifies, ecartes }))(recapLabo(cycleOuvert(d))),
    { embryons: 3, deuxPn: 1, blastocystes: 1, vitrifies: 1, ecartes: 1 },
  );
});

test("double witnessing: two distinct people, known embryos; discordance kept and counted", () => {
  let d = cycle();
  d = appl(d, enregistrerPonction(d, { date: "2026-11-14", ovocytes: 2 }));
  d = appl(d, enregistrerFecondation(d, { date: "2026-11-14", technique: "fiv", origineSperme: "ejacule_frais" }));
  d = appl(d, creerEmbryons(d, 2));
  const v = { etape: "vitrification", le: "2026-11-19T10:15", operateur1: "Embryologiste A", operateur2: "embryologiste a", concordant: true };
  assert.equal(ajouterVerification(d, v), "La double vérification exige deux personnes distinctes.");
  assert.equal(ajouterVerification(d, { ...v, operateur2: "Embryologiste B", embryons: ["inconnu"] }), "Embryon inconnu dans la vérification.");
  d = appl(d, ajouterVerification(d, { ...v, operateur2: "Embryologiste B", embryons: ["f-c1-E01"] }, "v1"));
  d = appl(d, ajouterVerification(d, { ...v, operateur2: "Embryologiste B", concordant: false, note: "Étiquette illisible" }, "v2"));
  assert.equal(recapLabo(cycleOuvert(d)).discordances, 1);
  const r = deriverSansEmpreinte("doc", d);
  assert.deepEqual(r.verifications.map((x) => x._id), ["audit-v1", "audit-v2"]);
  const a = r.verifications[1];
  assert.equal(a.action, "verification_identite");
  assert.equal(a.entite.id, "ep-f-pma-c1");
  assert.equal(a.at, "2026-11-19T10:15");
  assert.deepEqual(a.changements.find((c) => c.champ === "concordant").apres, false);
  assert.equal(a.motif, "Étiquette illisible");
  const types = r.evenements.map((e) => e.type);
  assert.ok(types.includes("ponction") && types.filter((t) => t === "laboratoire").length === 3, "fertilisation + 2 embryos");
  assert.ok(r.evenements.some((e) => e._id === "ev-f-c1-E01" && e.donnees.embryon_id.v === "f-c1-E01"));
});
