import test from "node:test";
import assert from "node:assert/strict";
import { ajouterHeures, calculerCalendrier, grilleMois, evenementsDuJour } from "../src/lib/pma/calendrier-stimulation.ts";
import { DELAIS_CENTRE_DEFAUT, delaisEffectifs } from "../src/lib/pma/delais-centre.ts";
import { SOUTIEN_LUTEAL_DEBUT, SOUTIEN_LUTEAL_DUREE } from "../src/lib/pma/eshre-os-2025.ts";
import { ajouterRendezVousPma, etiquettePma, rendezVousPma } from "../src/lib/pma/calendrier-agenda.ts";
import { htmlPlanPatiente, textePatiente } from "../src/lib/pma/calendrier-impression.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const cal = (x) => calculerCalendrier({ protocoleId: "antagoniste", freezeAll: false, forteReponse: false, delais: DELAIS_CENTRE_DEFAUT, ...x });
const evt = (c, cle) => c.evenements.find((e) => e.cle === cle);

test("R106 et R107 (soutien lutéal) existent dans le RAG avec leur force publiée", () => {
  const bundle = loadClinicalBundle();
  for (const r of [SOUTIEN_LUTEAL_DEBUT, SOUTIEN_LUTEAL_DUREE]) {
    const u = bundle.units.find((x) => x.id === r.ragId);
    assert.ok(u, r.ragId);
    assert.equal(r.force, u.grade, r.ragId);
  }
  assert.match(bundle.units.find((x) => x.id === "ESHRE-OS-2025-R106").text, /evening of the day of oocyte retrieval and day 3/);
  assert.match(bundle.units.find((x) => x.id === "ESHRE-OS-2025-R107").text, /until at least the day of the pregnancy test/);
});

test("sans point de départ ni fait saisi : aucune date", () => {
  assert.equal(cal({}).evenements.length, 0);
});

test("antagoniste à partir des règles : dates du protocole avec les délais du centre", () => {
  const c = cal({ depart: { depart: "regles", date: "2026-12-01" } });
  assert.equal(evt(c, "gonadotrophines").date, "2026-12-02");
  assert.equal(evt(c, "antagoniste").date, "2026-12-07");
  assert.equal(evt(c, "antagoniste").jourStim, 6);
  assert.deepEqual(c.evenements.filter((e) => e.type === "echo").map((e) => e.date), ["2026-12-07", "2026-12-09", "2026-12-11"]);
  assert.equal(evt(c, "declenchement").date, "2026-12-12");
  assert.equal(evt(c, "declenchement").statut, "estime");
  assert.equal(evt(c, "ponction").date, "2026-12-14");
  assert.equal(evt(c, "ponction").heure, "09:00");
  assert.equal(evt(c, "transfert").date, "2026-12-19");
  assert.equal(evt(c, "bhcg").date, "2026-12-28");
  assert.equal(evt(c, "soutien-luteal").fin, "2026-12-28");
  // Ordre chronologique.
  const dates = c.evenements.map((e) => e.date);
  assert.deepEqual(dates, [...dates].sort());
});

test("les faits saisis recalculent la suite : déclenchement réel, ponction 36 h après, en passant minuit", () => {
  const cycle = {
    id: "c1",
    ouvertLe: "2026-11-30",
    jours: [{ id: "j", date: "2026-12-03" }],
    monitorages: [{ id: "m", date: "2026-12-08", folliculesD: [], folliculesG: [] }],
    declenchement: { produit: "hcg_recombinante", dose: "x", heure: "2026-12-13T22:00" },
  };
  const c = cal({ depart: { depart: "regles", date: "2026-12-01" }, cycle });
  assert.equal(evt(c, "gonadotrophines").statut, "reel");
  assert.equal(evt(c, "gonadotrophines").date, "2026-12-03");
  assert.equal(evt(c, "declenchement").statut, "reel");
  assert.equal(evt(c, "ponction").date, "2026-12-15");
  assert.equal(evt(c, "ponction").heure, "10:00");
  assert.equal(evt(c, "ponction").statut, "prevu");
  assert.equal(evt(c, "echo-1").statut, "reel");
  assert.equal(evt(c, "echo-2").date, "2026-12-10");
  // Ponction et transfert réels.
  const c2 = cal({ depart: { depart: "regles", date: "2026-12-01" }, cycle: { ...cycle, ponction: { date: "2026-12-16", ovocytes: 9 }, transfert: { date: "2026-12-19", type: "frais", embryons: [] } } });
  assert.equal(evt(c2, "ponction").statut, "reel");
  assert.equal(evt(c2, "transfert").titre, "Transfert embryonnaire frais (J3)");
  assert.equal(evt(c2, "bhcg").date, "2026-12-30");
  assert.equal(ajouterHeures("2026-12-31", "22:00", 36).date, "2027-01-02");
});

test("protocole long : agoniste à J21 du cycle précédent, puis désensibilisation", () => {
  const c = cal({ protocoleId: "long", depart: { depart: "regles", date: "2026-11-01" } });
  assert.equal(evt(c, "agoniste").date, "2026-11-21");
  assert.equal(evt(c, "controle-desensibilisation").date, "2026-12-05");
  assert.equal(evt(c, "gonadotrophines").date, "2026-12-05");
  assert.ok(!evt(c, "antagoniste"));
  assert.equal(c.declenchementAgoniste, false);
  // Départ au premier jour d'injection : l'agoniste remonte de la durée de désensibilisation.
  const c2 = cal({ protocoleId: "long", depart: { depart: "stimulation", date: "2026-12-05" } });
  assert.equal(evt(c2, "agoniste").date, "2026-11-21");
});

test("freeze-all (PPOS, forte réponse) : pas de transfert frais ni de β-hCG datés, transfert congelé à programmer", () => {
  for (const x of [{ protocoleId: "ppos" }, { forteReponse: true }]) {
    const c = cal({ ...x, depart: { depart: "stimulation", date: "2026-12-05" } });
    assert.equal(c.freezeAll, true);
    assert.ok(!evt(c, "transfert") && !evt(c, "bhcg") && !evt(c, "soutien-luteal"));
    assert.equal(c.aProgrammer.length, 1);
    assert.equal(c.declenchementAgoniste, true);
  }
  // Protocole long et forte réponse : hCG (agoniste impossible sous agoniste), freeze-all.
  const l = cal({ protocoleId: "long", forteReponse: true, depart: { depart: "stimulation", date: "2026-12-05" } });
  assert.equal(l.declenchementAgoniste, false);
  assert.equal(l.freezeAll, true);
});

test("cycle naturel modifié et DuoStim", () => {
  const n = cal({ protocoleId: "naturel", depart: { depart: "stimulation", date: "2026-12-01" } });
  assert.match(n.avertissements[0], /premier jour des règles/);
  assert.ok(!evt(n, "gonadotrophines"));
  assert.equal(n.evenements.find((e) => e.type === "echo").date, "2026-12-08");
  assert.equal(evt(n, "declenchement").date, "2026-12-13");
  const d = cal({ protocoleId: "duostim", depart: { depart: "stimulation", date: "2026-12-02" } });
  // Ponction le 14/12 à 9 h, deuxième stimulation 5 j après.
  assert.equal(evt(d, "duostim-gonadotrophines").date, "2026-12-19");
  assert.equal(evt(d, "duostim-ponction").statut, "estime");
});

test("toute date non saisie porte son origine : délai du centre ou repère sourcé, jamais rien", () => {
  for (const p of ["antagoniste", "ppos", "long", "duostim", "naturel"]) {
    const c = cal({ protocoleId: p, depart: { depart: "regles", date: "2026-12-01" } });
    for (const e of c.evenements) {
      assert.ok(e.origines.length > 0, `${p} ${e.cle}`);
      if (e.statut !== "reel") assert.ok(e.origines.some((o) => o.kind === "centre" || o.kind === "depart" || o.kind === "eshre"), `${p} ${e.cle}`);
    }
    // Ponction et β-hCG : délai du centre affiché.
    assert.ok(evt(c, "ponction").origines.some((o) => o.kind === "centre"), p);
    // Aucune posologie de produit ni E2.
    assert.doesNotMatch(JSON.stringify(c), /Ovitrelle|Décapeptyl|Orgalutran|Cetrotide|Dosage E2|Adapter la dose/);
  }
});

test("délais du centre : valeurs hors bornes ignorées", () => {
  const d = delaisEffectifs({ ponctionHeuresApresDeclenchement: 60, bhcgJoursApresPonction: 12, soutienLutealDebutJours: 5, heureDeclenchement: "25:00", transfertJour: 4 });
  assert.equal(d.ponctionHeuresApresDeclenchement, 36);
  assert.equal(d.bhcgJoursApresPonction, 12);
  assert.equal(d.soutienLutealDebutJours, 0);
  assert.equal(d.heureDeclenchement, "21:00");
  assert.equal(d.transfertJour, 5);
});

test("agenda : rendez-vous à venir seulement, mis à jour au lieu d'être dupliqués", () => {
  const c = cal({ depart: { depart: "regles", date: "2026-12-01" } });
  const rdvs = rendezVousPma(c.evenements, "2026-12-08");
  assert.deepEqual(rdvs.map((r) => r.cle), ["echo-2", "echo-3", "ponction", "transfert", "bhcg"]);
  assert.equal(rdvs.find((r) => r.cle === "ponction").type, "chirurgie");
  const liste = [];
  const saveRdv = (d) => (liste.push({ ...d, id: `r${liste.length}`, createdAt: "" }), `r${liste.length - 1}`);
  const updateRdv = (id, p) => Object.assign(liste.find((r) => r.id === id), p);
  const a = { patientId: "p1", patientName: "Test Fictive", cycleId: "c1", saveRdv, updateRdv };
  assert.deepEqual(ajouterRendezVousPma({ ...a, rdvs, liste }), { ajoutes: 5, misAJour: 0, inchanges: 0 });
  assert.deepEqual(ajouterRendezVousPma({ ...a, rdvs, liste }), { ajoutes: 0, misAJour: 0, inchanges: 5 });
  // Règles un jour plus tard, vu le 09/12 : mêmes rendez-vous déplacés, aucun doublon.
  const decale = rendezVousPma(cal({ depart: { depart: "regles", date: "2026-12-02" } }).evenements, "2026-12-09");
  const n = ajouterRendezVousPma({ ...a, rdvs: decale, liste });
  assert.equal(n.ajoutes, 0);
  assert.equal(liste.length, 5);
  assert.ok(liste.find((r) => r.notes.includes(etiquettePma("p1", "c1", "ponction"))).date === "2026-12-15");
});

test("plan patiente : libellés simples, sans référence technique, nom échappé", () => {
  const c = cal({ depart: { depart: "regles", date: "2026-12-01" } });
  for (const e of c.evenements) assert.doesNotMatch(textePatiente(e), /R\d{3}|ESHRE|GnRH/, e.cle);
  const html = htmlPlanPatiente({ patientName: "<b>X</b>", protocole: "Protocole antagoniste", cal: c, praticien: { titre: "Dr", prenom: "A", nom: "B", telephone: "71 000 000" }, today: "2026-12-03" });
  assert.match(html, /&lt;b&gt;X&lt;\/b&gt;/);
  assert.match(html, /à confirmer/);
  // Déclenchement saisi à l'avance : « confirmé », pas « fait » ; « fait » une fois la date passée.
  const cycle = { id: "c", ouvertLe: "2026-11-30", declenchement: { produit: "hcg_recombinante", dose: "x", heure: "2026-12-13T22:00" } };
  const c2 = cal({ depart: { depart: "regles", date: "2026-12-01" }, cycle });
  const p = (today) => htmlPlanPatiente({ patientName: "X", protocole: "P", cal: c2, praticien: { titre: "Dr", prenom: "", nom: "" }, today });
  const ligne = /Injection de déclenchement[^<]*<\/td><td class="s"><span class="fait">([^<]+)/;
  assert.equal(p("2026-12-03").match(ligne)[1], "confirmé");
  assert.equal(p("2026-12-20").match(ligne)[1], "fait");
});

test("vue mois : grille du lundi au dimanche et traitements quotidiens", () => {
  const g = grilleMois("2026-12-15");
  assert.equal(g.cases.length % 7, 0);
  assert.equal(g.cases[1], "2026-12-01"); // 1er décembre 2026 : un mardi
  const c = cal({ depart: { depart: "regles", date: "2026-12-01" } });
  assert.ok(evenementsDuJour(c.evenements, "2026-12-05").some((e) => e.cle === "gonadotrophines"));
});
