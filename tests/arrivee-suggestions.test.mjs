import test from "node:test";
import assert from "node:assert/strict";
import { suggestionsArrivee } from "../src/lib/waiting-room/utils.ts";
import { registerArrival } from "../src/lib/waiting-room/register-arrival.ts";

const P = {
  a: { id: "a", nom: "Ben Salah", prenom: "Amira", specialite: "obst" },
  b: { id: "b", nom: "Ben Salah", prenom: "Amel", specialite: "gyn" },
  c: { id: "c", nom: "Trabelsi", prenom: "Émna", specialite: "inf" },
};

test("suggestions : début du nom et du prénom, sans accents ni casse", () => {
  assert.deepEqual(suggestionsArrivee(P, "ben", "").map((p) => p.id), ["b", "a"]);
  assert.deepEqual(suggestionsArrivee(P, "ben", "ami").map((p) => p.id), ["a"]);
  assert.deepEqual(suggestionsArrivee(P, "", "emna").map((p) => p.id), ["c"]);
  assert.deepEqual(suggestionsArrivee(P, "b", ""), []);
});

test("le dossier choisi dans les suggestions est utilisé, sans en créer un nouveau", () => {
  const ajouts = [];
  const r = registerArrival(
    { nom: "Ben Salh", prenom: "Amira", motif: "Consultation", patientId: "a" },
    { patientsMap: P, queueToday: [], createPatientFromForm: () => assert.fail("aucune création attendue"), addWaiting: (e) => (ajouts.push(e), "w1") },
  );
  assert.deepEqual(r, { ok: true, patientId: "a", created: false });
  assert.equal(ajouts[0].patientId, "a");
});
