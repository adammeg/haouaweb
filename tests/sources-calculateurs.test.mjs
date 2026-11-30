import test from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { SOURCES_CALCULATEURS } from "../src/lib/scores/sources-calculateurs.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const dir = new URL("../src/components/scores/", import.meta.url);
const fichiers = readdirSync(dir).filter((f) => f.endsWith(".tsx")).map((f) => [f, readFileSync(new URL(f, dir), "utf8")]);

test("every calculator card shows its source status; every status is used", () => {
  const utilises = new Set();
  for (const [f, src] of fichiers) {
    const shells = (src.match(/<ScoreShell\b/g) ?? []).length;
    const ids = [...src.matchAll(/(?:sourceId|<SourceCalculateur id)="([a-z]+)"/g)].map((m) => m[1]);
    ids.forEach((i) => utilises.add(i));
    assert.ok(ids.length >= shells, `${f}: a ScoreShell without sourceId`);
    for (const i of ids) assert.ok(i in SOURCES_CALCULATEURS, `${f}: unknown id ${i}`);
  }
  for (const f of ["figo-score.tsx", "annexe-score.tsx"]) {
    assert.match(fichiers.find(([n]) => n === f)[1], /<SourceCalculateur id=/, f);
  }
  assert.deepEqual([...utilises].sort(), Object.keys(SOURCES_CALCULATEURS).sort());
});

test("no calculator claims a verified source; every cited RAG unit exists", () => {
  for (const [id, e] of Object.entries(SOURCES_CALCULATEURS)) {
    assert.notEqual(e.statut, "source_verifiee", `${id}: no calculator is fully sourced yet`);
    for (const r of e.ragIds ?? []) assert.ok(unit(r), `${id}: ${r}`);
    if (e.statut === "ecart") assert.ok(e.ragIds?.length, `${id}: a discrepancy must cite the source it differs from`);
  }
});

test("figures quoted in the notes are those of the RAG", () => {
  assert.match(unit("NICE-NG207-2021-1.3.7").text, /Bishop score of 6 or less/);
  assert.match(unit("NICE-NG207-2021-1.3.9").text, /Bishop score of more than 6, offer induction of labour with amniotomy and an intravenous oxytocin/);
  assert.match(unit("NICE-NG126-2026-1.15.2").text, /adnexal mass of 35 mm or larger[\s\S]*5,000 IU\/litre or more/);
  assert.match(unit("NICE-NG126-2026-1.14.1").text, /1,000 IU\/L or less/);
  assert.match(unit("NICE-NG126-2026-1.15.3").text, /at least 1,500 IU\/litre and less than 5,000 IU\/litre/);
  assert.match(unit("NICE-NG25-2022-1.4.1").text, /erythromycin 250 mg 4 times a day for a maximum of 10 days/);
  assert.match(unit("NICE-NG25-2022-1.4.3").text, /Do not offer women with P-PROM co-amoxiclav/);
  assert.match(unit("NICE-NG25-2022-1.9.2").text, /between 24\+0 and 33\+6 weeks/);
  assert.match(unit("NICE-NG235-2026-1.11.1").text, /Apgar score routinely at 1 minute and 5 minutes/);
  assert.match(unit("CNGOF-RCIU-2013-S039").text, /Hadlock à 3 paramètres/);
  assert.match(unit("NICE-NG229-2026-1.4.15").text, /white/);
});
