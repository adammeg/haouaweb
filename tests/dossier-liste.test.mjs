import test from "node:test";
import assert from "node:assert/strict";
import { motifRedondant, trierDossiers } from "../src/lib/dossier/liste.ts";

test("le motif n'est pas répété quand le titre de l'épisode le reprend", () => {
  assert.equal(motifRedondant("Saignements", "Saignements anormaux"), true);
  assert.equal(motifRedondant("douleurs PELVIENNES", "Douleurs pelviennes"), true);
  assert.equal(motifRedondant("Contraception", "Grossesse : 30 SA"), false);
  assert.equal(motifRedondant("Saignements", undefined), false);
  assert.equal(motifRedondant(undefined, "Saignements"), false);
});

// Données fictives.
const L = [
  { id: "a", nom: "Ben Salah Amira", age: 31, parcours: "Grossesse : 30 SA", urgence: "moyenne", maj: "2026-11-30" },
  { id: "b", nom: "Trabelsi Émna", age: null, parcours: "", urgence: null, maj: null },
  { id: "c", nom: "Ayari Sonia", age: 45, parcours: "Ménopause", urgence: "haute", maj: "2026-12-01" },
  { id: "d", nom: "Dridi Leila", age: 28, parcours: "Cycle PMA", urgence: "basse", maj: "2026-10-02" },
];
const ids = (r) => r.map((l) => l.id);

test("tri par urgence : la plus urgente d'abord, sans action en fin de liste", () => {
  assert.deepEqual(ids(trierDossiers(L, "urgence", "asc")), ["c", "a", "d", "b"]);
  assert.deepEqual(ids(trierDossiers(L, "urgence", "desc")), ["d", "a", "c", "b"]);
});

test("tri par nom sans accents, par âge et par date ; valeurs manquantes toujours en fin", () => {
  assert.deepEqual(ids(trierDossiers(L, "nom", "asc")), ["c", "a", "d", "b"]);
  assert.deepEqual(ids(trierDossiers(L, "age", "asc")), ["d", "a", "c", "b"]);
  assert.deepEqual(ids(trierDossiers(L, "age", "desc")), ["c", "a", "d", "b"]);
  assert.deepEqual(ids(trierDossiers(L, "maj", "desc")), ["c", "a", "d", "b"]);
  assert.deepEqual(ids(trierDossiers(L, "parcours", "asc")), ["d", "a", "c", "b"]);
});

test("le tableau reçu n'est pas modifié", () => {
  const avant = ids(L);
  trierDossiers(L, "age", "asc");
  assert.deepEqual(ids(L), avant);
});
