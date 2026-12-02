import test from "node:test";
import assert from "node:assert/strict";
import { grouperParPatiente } from "../src/lib/workflow/a-traiter.ts";

const b = (id, patientId, patient, urgence, retardJours, extra = {}) => ({ id, type: "bio_grossesse", patientId, patient, libelle: id, echeance: "2026-08-14", retardJours, urgence, source: "HAS 2016", ...extra });

test("une carte par patiente, la plus urgente en tête, aucune boucle perdue", () => {
  const boucles = [
    b("rai", "p1", "Amira", "haute", 109),
    b("toxo", "p1", "Amira", "haute", 109),
    b("col", "p2", "Emna", "moyenne", 300),
    b("rubeole", "p1", "Amira", "moyenne", 40, { sansContact: true }),
    b("rappel", undefined, "Sonia Ben", "basse", 5),
  ];
  const g = grouperParPatiente(boucles);
  assert.deepEqual(g.map((x) => x.patient), ["Amira", "Emna", "Sonia Ben"]);
  assert.deepEqual(g[0].boucles.map((x) => x.id), ["rai", "toxo", "rubeole"]);
  assert.equal(g[0].urgence, "haute");
  assert.equal(g[0].retardMax, 109);
  assert.equal(g[0].sansContact, true);
  assert.equal(g.reduce((n, x) => n + x.boucles.length, 0), boucles.length);
});
