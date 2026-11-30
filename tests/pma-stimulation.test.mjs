import test from "node:test";
import assert from "node:assert/strict";
import {
  ajouterJourStimulation,
  ajouterMonitorage,
  comptesFollicules,
  definirDeclenchement,
  lireDiametres,
  planInjections,
  retirerJourStimulation,
  signerConsentements,
} from "../src/lib/workflow/pma-stimulation.ts";
import { ouvrirCycle, cycleOuvert } from "../src/lib/workflow/pma-cycle.ts";
import { deriverSansEmpreinte } from "../src/lib/workflow/derive-core.ts";

const base = () => {
  const d = { id: "f", specialite: "inf" };
  return { ...d, ...ouvrirCycle(d, "icsi", "2026-11-01", "c1") };
};
const appl = (d, r) => {
  assert.equal(typeof r, "object", typeof r === "string" ? r : "");
  return { ...d, ...r };
};

test("consents must be signed before any stimulation day", () => {
  let d = base();
  assert.equal(ajouterJourStimulation(d, { date: "2026-11-02", doseUI: 150 }), "Consentements non signés : la stimulation ne peut pas être enregistrée.");
  assert.equal(signerConsentements({ id: "x" }, "2026-11-01"), "Aucun cycle ouvert.");
  d = appl(d, signerConsentements(d, "2026-11-02"));
  assert.equal(ajouterJourStimulation(d, { date: "2026-11-01", doseUI: 150 }), "Ce jour précède la signature des consentements.");
  d = appl(d, ajouterJourStimulation(d, { date: "2026-11-03", gonadotrophine: "FSH recombinante", doseUI: 150 }, "j1"));
  d = appl(d, ajouterJourStimulation(d, { date: "2026-11-02", gonadotrophine: "FSH recombinante", doseUI: 150 }, "j0"));
  assert.deepEqual(cycleOuvert(d).jours.map((j) => j.date), ["2026-11-02", "2026-11-03"], "sorted by date");
  d = appl(d, ajouterJourStimulation(d, { date: "2026-11-03", gonadotrophine: "FSH recombinante", doseUI: 175 }, "j1b"));
  assert.equal(cycleOuvert(d).jours.length, 2, "one entry per day (replaced)");
  assert.equal(signerConsentements(d, "2026-11-03"), "Des jours de stimulation précèdent cette date.");
  assert.equal(ajouterJourStimulation(d, { date: "2026-11-04", doseUI: -5 }), "Dose invalide.");
  d = appl(d, retirerJourStimulation(d, "j0"));
  assert.equal(cycleOuvert(d).jours.length, 1);
});

test("monitoring: diameters per ovary, counts at 10, 14 and 18 mm", () => {
  assert.deepEqual(lireDiametres("12, 18 16"), [18, 16, 12]);
  assert.deepEqual(lireDiametres("14,5; 9"), [14.5, 9]);
  assert.equal(lireDiametres("12, abc"), null);
  assert.equal(lireDiametres("70"), null);
  let d = base();
  d = appl(d, ajouterMonitorage(d, { date: "2026-11-08", folliculesD: [18, 16, 12, 9], folliculesG: [14, 10] }, "m1"));
  const k = comptesFollicules(cycleOuvert(d).monitorages[0]);
  assert.deepEqual(k.D, { ge10: 3, ge14: 2, ge18: 1 });
  assert.deepEqual(k.G, { ge10: 2, ge14: 1, ge18: 0 });
  assert.deepEqual(k.total, { ge10: 5, ge14: 3, ge18: 1 });
  assert.equal(ajouterMonitorage(d, { date: "2026-10-30", folliculesD: [], folliculesG: [] }), "Date invalide ou antérieure à l'ouverture du cycle.");
});

test("trigger: product, dose, exact time; one endometrial measurement; injection plan", () => {
  let d = appl(base(), signerConsentements(base(), "2026-11-01"));
  d = appl(d, ajouterJourStimulation(d, { date: "2026-11-02", gonadotrophine: "FSH recombinante", doseUI: 150, autres: "Antagoniste" }, "j1"));
  assert.equal(definirDeclenchement(d, { produit: "agoniste", dose: "0,2 mg", heure: "2026-11-12" }), "Indiquez la date et l'heure exactes.");
  assert.equal(definirDeclenchement(d, { produit: "agoniste", dose: " ", heure: "2026-11-12T21:30" }), "Indiquez la dose administrée.");
  assert.equal(definirDeclenchement(d, { produit: "agoniste", dose: "0,2 mg", heure: "2026-11-12T21:30", endometreMm: 80 }), "Épaisseur de l'endomètre invalide.");
  d = appl(d, definirDeclenchement(d, { produit: "agoniste", dose: "0,2 mg", heure: "2026-11-12T21:30", endometreMm: 9.5 }));
  const plan = planInjections(cycleOuvert(d));
  assert.deepEqual(plan, [
    { date: "2026-11-02", produit: "FSH recombinante", dose: "150 UI" },
    { date: "2026-11-02", produit: "Antagoniste", dose: "" },
    { date: "2026-11-12 à 21:30", produit: "Déclenchement : Agoniste de la GnRH", dose: "0,2 mg" },
  ]);
});

test("derivation: stimulation, monitoring and trigger are dated events of their cycle's episode", () => {
  let d = appl(base(), signerConsentements(base(), "2026-11-01"));
  d = appl(d, ajouterJourStimulation(d, { date: "2026-11-02", gonadotrophine: "FSH", doseUI: 150 }, "j1"));
  d = appl(d, ajouterMonitorage(d, { date: "2026-11-08", folliculesD: [18, 16], folliculesG: [14] }, "m1"));
  d = appl(d, definirDeclenchement(d, { produit: "hcg_recombinante", dose: "250 µg", heure: "2026-11-12T21:30", endometreMm: 9 }));
  const r = deriverSansEmpreinte("doc", d);
  const ev = Object.fromEntries(r.evenements.map((e) => [e.type, e]));
  assert.equal(ev.stimulation.episodeId, "ep-f-pma-c1");
  assert.equal(ev.stimulation.donnees.dose_ui.v, 150);
  assert.equal(ev.monitorage.donnees.follicules_d_mm.v, "[18,16]");
  assert.equal(ev.declenchement.date, "2026-11-12");
  assert.equal(ev.declenchement.donnees.heure.v, "2026-11-12T21:30");
  assert.equal(ev.declenchement.donnees.endometre_mm.v, 9);
  assert.equal(r.episode.donnees.pma_consentements_signes_le.v, "2026-11-01");
});
