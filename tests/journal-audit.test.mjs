import test from "node:test";
import assert from "node:assert/strict";
import { decisionsAudit, lignesEntree, LIBELLES_ACTIONS } from "../src/lib/workflow/journal.ts";
import { deriverSansEmpreinte } from "../src/lib/workflow/derive-core.ts";
import { lireJournal, synchroniserWorkflow } from "../src/lib/db/workflow-repository.ts";

/** Base MongoDB SIMULÉE en mémoire : $set, $inc, $setOnInsert, filtre à clés pointées, tri et limite. */
function fausseBase() {
  const cols = new Map();
  const lire = (doc, cle) => cle.split(".").reduce((o, k) => o?.[k], doc);
  const col = (name) => {
    if (!cols.has(name)) cols.set(name, new Map());
    const m = cols.get(name);
    const apply = (doc, u) => {
      const next = { ...(doc ?? {}), ...(u.$set ?? {}), ...(doc ? {} : u.$setOnInsert ?? {}) };
      for (const [k, v] of Object.entries(u.$inc ?? {})) next[k] = (doc?.[k] ?? 0) + v;
      return next;
    };
    const filtrer = (q) => [...m.values()].filter((d) => Object.entries(q).every(([k, v]) => lire(d, k) === v));
    return {
      find: (q) => {
        let r = filtrer(q);
        const curseur = {
          sort: (s) => {
            const [[k, dir]] = Object.entries(s);
            r = [...r].sort((a, b) => (lire(a, k) < lire(b, k) ? -dir : dir));
            return curseur;
          },
          limit: (n) => ((r = r.slice(0, n)), curseur),
          toArray: async () => r,
        };
        return curseur;
      },
      findOne: async (q) => m.get(q._id) ?? null,
      updateOne: async (f, u) => m.set(f._id, { _id: f._id, ...apply(m.get(f._id), u) }),
      bulkWrite: async (ops) => ops.forEach(({ updateOne: o }) => m.set(o.filter._id, { _id: o.filter._id, ...apply(m.get(o.filter._id), o.update) })),
      insertMany: async (docs) => docs.forEach((d, i) => m.set(`${m.size}-${i}`, d)),
    };
  };
  return { collection: col, cols };
}

const dossier = (extra = {}) => ({ id: "p1", nom: "Fictive", specialite: "gyn", updatedAt: "2026-11-20T09:00:00Z", ...extra });

test("dated decisions of the record become audit entries with stable ids", () => {
  assert.deepEqual(decisionsAudit("doc1", dossier()), []);
  const d = dossier({
    o_episode_cloture: { date: "2026-10-01", issue: "naissance vivante", le: "2026-10-02T10:00:00Z" },
    g_episodes: [{ motif: "saignements", ouvertLe: "2026-09-01", closLe: "2026-11-01", resolution: "polype réséqué" }, { motif: "col", ouvertLe: "2026-09-02" }],
    pma_cycles: [{ id: "c1", ouvertLe: "2026-06-01", consentementsSignesLe: "2026-06-02", closLe: "2026-07-01", issue: { code: "pas_de_grossesse", date: "2026-07-01" } }],
    examensPrescrits: [{ id: "rx1", kind: "bio", panel: "grossesse", prescritLe: "2026-11-01", annuleLe: "2026-11-03T08:00:00Z" }, { id: "rx2", kind: "bio", panel: "grossesse", prescritLe: "2026-11-01" }],
  });
  const e = decisionsAudit("doc1", d);
  assert.deepEqual(e.map((x) => [x._id, x.action]), [
    ["audit-cloture-grossesse-p1-2026-10-01", "cloture"],
    ["audit-cloture-gyn-p1-saignements-2026-09-01", "cloture"],
    ["audit-consentements-c1", "decision"],
    ["audit-cloture-c1", "cloture"],
    ["audit-annulation-rx1", "decision"],
  ]);
  assert.equal(e[1].motif, "polype réséqué");
  assert.equal(e[3].entite.id, "ep-p1-pma-c1");
  assert.ok(!JSON.stringify(e).includes("Fictive"), "no identity in decision entries");
  assert.deepEqual(deriverSansEmpreinte("doc1", d).decisions.map((x) => x._id), e.map((x) => x._id));
  assert.equal(deriverSansEmpreinte("doc1", dossier()).decisions, undefined);
});

test("entries read as plain French lines", () => {
  assert.equal(LIBELLES_ACTIONS.cloture, "Clôture");
  assert.deepEqual(lignesEntree({ changements: [{ champ: "pma.issue", avant: null, apres: "sans_transfert" }] }), ["Issue du cycle : pas de transfert"]);
  assert.match(lignesEntree({ changements: [{ champ: "prescription.annulee", avant: "bio:grossesse", apres: "2026-11-03" }] })[0], /^Prescription annulée : /);
  assert.deepEqual(lignesEntree({ changements: [{ champ: "ta_systolique", avant: { v: 130 }, apres: { v: 150 } }] }), ["ta_systolique : 130 → 150"]);
  assert.match(lignesEntree({ changements: [{ champ: "note", avant: null, apres: "x".repeat(200) }] })[0], /…$/);
});

test("decisions are written once with the session actor, then read back for this doctor only", async () => {
  const db = fausseBase();
  const avec = dossier({ examensPrescrits: [{ id: "rx1", kind: "bio", panel: "grossesse", prescritLe: "2026-11-01", annuleLe: "2026-11-03T08:00:00Z" }] });
  const ws = (d) => ({ patientsByUser: { u1: { p1: d } }, historyByUser: { u1: { p1: [] } } });
  await synchroniserWorkflow("doc1", ws(avec), { doctorId: "doc1", userId: "u1", role: "doctor" }, { db });
  const ecrite = db.cols.get("journal_audit").get("audit-annulation-rx1");
  assert.equal(ecrite.acteur.userId, "u1", "actor of the session that saved it");
  // Nouvelle sauvegarde par une autre personne : l'entrée n'est pas réécrite.
  await synchroniserWorkflow("doc1", ws({ ...avec, updatedAt: "2026-11-22T09:00:00Z", nom: "Fictive2" }), { doctorId: "doc1", userId: "u2", role: "doctor" }, { db });
  assert.equal(db.cols.get("journal_audit").get("audit-annulation-rx1").acteur.userId, "u1");
  const journal = await lireJournal("doc1", "p1", 200, db);
  assert.ok(journal.length >= 3);
  assert.ok(journal.every((e, i) => i === 0 || journal[i - 1].at >= e.at), "most recent first");
  assert.deepEqual(await lireJournal("doc2", "p1", 200, db), [], "another doctor sees nothing");
});

test("decision fields read in French with French dates", () => {
  assert.deepEqual(lignesEntree({ changements: [{ champ: "pma.cloture", avant: null, apres: "2026-07-01" }] }), ["Cycle clos le 01/07/2026"]);
  assert.deepEqual(lignesEntree({ changements: [{ champ: "pma.consentements_signes", avant: null, apres: "2026-06-02" }] }), ["Consentements signés le 02/06/2026"]);
  assert.deepEqual(lignesEntree({ changements: [{ champ: "grossesse.issue", avant: null, apres: "naissance vivante" }] }), ["Issue de la grossesse : naissance vivante"]);
});

test("gynecology motif reads as its label", () => {
  assert.deepEqual(lignesEntree({ changements: [{ champ: "gynecologie.motif", avant: null, apres: "saignements" }] }), ["Motif : Saignements anormaux"]);
});
