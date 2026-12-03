import test from "node:test";
import assert from "node:assert/strict";
import { blocSignatureHtml, dateCourteFr, dateFr, enTetePraticienHtml, escHtml, STYLE_FONDS_IMPRIMES } from "../src/lib/print/document-commun.ts";
import { sectionsDossierPdf } from "../src/lib/dossier/dossier-pdf.ts";

// Données fictives.
const P = { prenom: "Démo", nom: "FICTIF", titre: "Dr", specialite: "Gynécologue-Obstétricien", matriculeOrdre: "00000", etablissement: "Cabinet <FICTIF>", service: "", adresse: "1 rue Imaginaire", ville: "Villefictive", codePostal: "0000", telephone: "+216 00 000 000", email: "", cnam: "", logoBase64: "", signatureBase64: "", tamponTexte: "Cachet FICTIF" };

test("dates en français, texte non daté rendu tel quel", () => {
  assert.equal(dateCourteFr("2026-05-05"), "05/05/2026");
  assert.equal(dateCourteFr("2026-12-12T21:00"), "12/12/2026 à 21 h 00");
  assert.equal(dateFr("2026-05-05"), "5 mai 2026");
  assert.equal(dateCourteFr("30 SA + 2j"), "30 SA + 2j");
  assert.equal(dateCourteFr(undefined), "");
});

test("en-tête et signature : n° d'ordre, date, cachet ; textes échappés ; fonds imprimés", () => {
  const h = enTetePraticienHtml(P);
  assert.ok(h.includes("Dr Démo FICTIF") && h.includes("N° d'ordre : 00000") && h.includes("Cabinet &lt;FICTIF&gt;"));
  const s = blocSignatureHtml(P, new Date(2026, 11, 3));
  assert.ok(s.includes("Fait à Villefictive, le 3 décembre 2026") && s.includes("Cachet FICTIF") && s.includes("Signature et cachet"));
  assert.ok(!blocSignatureHtml({ ...P, ville: "…………" }).includes(" à …"));
  assert.ok(!blocSignatureHtml({ ...P, signatureBase64: 'x" onerror="alert(1)' }).includes("onerror"));
  assert.match(STYLE_FONDS_IMPRIMES, /print-color-adjust:exact/);
  assert.equal(escHtml('<a href="x">&'), "&lt;a href=&quot;x&quot;&gt;&amp;");
});

test("PDF du dossier : allergies, traitements, groupe et ordonnance présents ; rien de vide ; parcours en clair", () => {
  const s = sectionsDossierPdf({
    id: "x", specialite: "obst", nom: "FICTIVE", prenom: "Amina", ddn: "1994-03-10", allergies: "Pénicilline", traitements: "Fer", o_grp: "O Rh+",
    o_ddr: "2026-05-05", o_terme: "30 SA + 2j",
    ordonnanceLines: [{ id: "l", dci: "Sulfate ferreux", dose: "80 mg", posologie: "1 cp/j", duree: "3 mois", boites: 3 }],
  });
  const tout = Object.fromEntries(s.flatMap((x) => x.lignes.map((l) => [l.label, l.value])));
  assert.equal(tout.Allergies, "Pénicilline");
  assert.equal(tout["Traitements en cours"], "Fer");
  assert.equal(tout["Groupe sanguin"], "O Rh+");
  assert.equal(tout.Parcours, "Obstétrique");
  assert.equal(tout.DDR, "05/05/2026");
  assert.equal(tout["Sulfate ferreux 80 mg"], "1 cp/j · 3 mois · 3 boîtes");
  assert.ok(!s.some((x) => x.titre === "Échographie T2" || x.titre === "Biologie"), "sections vides retirées");
  assert.ok(s.every((x) => x.lignes.every((l) => l.value.trim())));
});

test("PDF du dossier : allergies inconnues signalées comme non renseignées", () => {
  const s = sectionsDossierPdf({ id: "y", specialite: "gyn", nom: "FICTIVE", prenom: "Sonia" });
  assert.equal(s.find((x) => x.titre === "Sécurité").lignes[0].value, "Non renseignées");
});
