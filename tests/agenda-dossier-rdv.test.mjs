import test from "node:test";
import assert from "node:assert/strict";
import { dossierDuRdv } from "../src/lib/agenda/dossier-du-rdv.ts";

// Données fictives.
const P = [
  { id: "a", prenom: "Amira", nom: "Ben Salah" },
  { id: "b", prenom: "Amel", nom: "Ben Salah" },
  { id: "c", prenom: "Émna", nom: "Trabelsi" },
  { id: "d", prenom: "Emna", nom: "Trabelsi" },
  { id: "e", prenom: "Sonia", nom: "Ayari" },
];

test("nom exact, dans les deux ordres, sans accents ni casse", () => {
  assert.deepEqual(dossierDuRdv(P, "Amira Ben Salah"), { statut: "trouve", id: "a" });
  assert.deepEqual(dossierDuRdv(P, "ben salah  amira"), { statut: "trouve", id: "a" });
  assert.deepEqual(dossierDuRdv(P, "AYARI Sonia"), { statut: "trouve", id: "e" });
});

test("jamais le dossier d'une autre patiente sur un nom partiel", () => {
  assert.deepEqual(dossierDuRdv(P, "Ben"), { statut: "aucun" });
  assert.deepEqual(dossierDuRdv(P, "Amira"), { statut: "aucun" });
  assert.deepEqual(dossierDuRdv(P, "Amira Ben"), { statut: "aucun" });
  assert.deepEqual(dossierDuRdv(P, ""), { statut: "aucun" });
});

test("homonymes : rien n'est ouvert automatiquement", () => {
  assert.deepEqual(dossierDuRdv(P, "Emna Trabelsi"), { statut: "plusieurs", ids: ["c", "d"] });
});
