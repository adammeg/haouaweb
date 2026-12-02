import test from "node:test";
import assert from "node:assert/strict";
import { synchroniserWorkflow } from "../src/lib/db/workflow-repository.ts";
import { modifierTerme } from "../src/lib/workflow/terme.ts";

/** Base MongoDB SIMULÉE en mémoire (aucune base réelle sur ce poste) : seules les opérations utilisées. */
function fausseBase() {
  const cols = new Map();
  const col = (name) => {
    if (!cols.has(name)) cols.set(name, new Map());
    const m = cols.get(name);
    const apply = (doc, u) => {
      const next = { ...(doc ?? {}), ...(u.$set ?? {}) };
      for (const [k, v] of Object.entries(u.$inc ?? {})) next[k] = (doc?.[k] ?? 0) + v;
      return next;
    };
    return {
      find: (q) => ({ toArray: async () => [...m.values()].filter((d) => Object.entries(q).every(([k, v]) => d[k] === v)) }),
      findOne: async (q) => m.get(q._id) ?? null,
      updateOne: async (f, u) => m.set(f._id, { _id: f._id, ...apply(m.get(f._id), u) }),
      bulkWrite: async (ops) => ops.forEach(({ updateOne: o }) => m.set(o.filter._id, { _id: o.filter._id, ...apply(m.get(o.filter._id), o.update) })),
      insertMany: async (docs) => docs.forEach((d, i) => m.set(`${m.size}-${i}`, d)),
    };
  };
  return { collection: col, cols };
}

const dossier = (extra = {}) => ({
  id: "p1", nom: "Fictive", specialite: "obst", o_ddr: "2026-05-10", ec_ta: "130/80", updatedAt: "2026-11-20T09:00:00Z",
  examens: [{ id: "e1", date: "2026-08-02", kind: "bio", values: { hb: "11" }, origin: "saisie" }], ...extra,
});
const ws = (d) => ({ patientsByUser: { u1: { p1: d } }, historyByUser: { u1: { p1: [] } } });
const acteur = { doctorId: "doc1", userId: "doc1", role: "doctor" };

test("first sync creates patient, episode, events and audit entries", async () => {
  const db = fausseBase();
  const b = await synchroniserWorkflow("doc1", ws(dossier()), acteur, { db });
  assert.deepEqual(b, { dossiers: 1, inchanges: 0, ecrits: 1, evenements: 1, audit: 2 });
  assert.equal(db.cols.get("patients").get("doc1:p1").version, 1);
  assert.equal(db.cols.get("episodes").get("ep-p1-obstetrique").donnees.ta_systolique.v, 130);
  assert.equal(db.cols.get("episode_evenements").get("ev-e1").donnees.hb.v, "11");
  const audit = [...db.cols.get("journal_audit").values()];
  assert.deepEqual(audit.map((a) => a.action), ["creation", "creation"]);
  // L'audit de la patiente trace aussi l'identité (collection en base, accès contrôlé) ; celui de l'épisode jamais.
  assert.ok(!JSON.stringify(audit.filter((a) => a.entite.type === "episode")).includes("Fictive"));
});

test("unchanged files are skipped; a change is versioned and audited field by field", async () => {
  const db = fausseBase();
  await synchroniserWorkflow("doc1", ws(dossier()), acteur, { db });
  const again = await synchroniserWorkflow("doc1", ws(dossier()), acteur, { db });
  assert.deepEqual([again.inchanges, again.ecrits], [1, 0]);
  await synchroniserWorkflow("doc1", ws(dossier({ ec_ta: "150/95", updatedAt: "2026-11-21T09:00:00Z" })), acteur, { db });
  assert.equal(db.cols.get("episodes").get("ep-p1-obstetrique").version, 2);
  const last = [...db.cols.get("journal_audit").values()].at(-1);
  assert.equal(last.action, "modification");
  assert.deepEqual(last.changements.filter((c) => c.champ.startsWith("ta_")), [
    { champ: "ta_diastolique", avant: 80, apres: 95 },
    { champ: "ta_systolique", avant: 130, apres: 150 },
  ]);
});

test("simulation writes nothing", async () => {
  const db = fausseBase();
  const b = await synchroniserWorkflow("doc1", ws(dossier()), acteur, { db, simulation: true });
  assert.equal(b.ecrits, 1);
  assert.equal(db.cols.get("episodes")?.size ?? 0, 0);
  assert.equal(db.cols.get("journal_audit")?.size ?? 0, 0);
});

test("a term changed by the doctor is never overwritten by the transitional sync", async () => {
  const db = fausseBase();
  await synchroniserWorkflow("doc1", ws(dossier()), acteur, { db });
  const ep = db.cols.get("episodes").get("ep-p1-obstetrique");
  ep.terme = modifierTerme({ ...ep.terme, datation: { date: "2026-08-02", lccMm: 60, termeEchoJours: 88 } }, { retenu: "lcc" }, "dr", "écart écho");
  await synchroniserWorkflow("doc1", ws(dossier({ ec_poids: "70", updatedAt: "2026-11-22T09:00:00Z" })), acteur, { db });
  const after = db.cols.get("episodes").get("ep-p1-obstetrique");
  assert.equal(after.terme.retenu, "lcc");
  assert.equal(after.terme.dateOrigineSA, "2026-05-06");
});
