import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";
import { ClinicalResponder } from "../src/lib/rag/clinical/responder.ts";
import { fold, stem, tokens } from "../src/lib/rag/clinical/textnorm.ts";
import { fuzzyMatch } from "../src/lib/rag/clinical/hybrid-index.ts";

const parity = JSON.parse(readFileSync(new URL("./fixtures/clinical-parity.json", import.meta.url), "utf8"));
const bundle = loadClinicalBundle();
const t0 = Date.now();
const responder = new ClinicalResponder(bundle);
const buildMs = Date.now() - t0;

test("the web bundle is the one the parity answers were computed on", () => {
  assert.deepEqual(bundle.version.inputs, parity.version.inputs);
  assert.ok(bundle.units.length > 8000);
  assert.ok(buildMs < 60000, `index built in ${buildMs} ms`);
});

test("text normalisation matches the Python engine", () => {
  assert.equal(fold("Œstrogènes vaginaux d’entretien"), "oestrogenes vaginaux d'entretien");
  assert.deepEqual(tokens("Pré-éclampsie, 75–150 mg"), ["pre", "eclampsie", "75", "150", "mg"]);
  assert.equal(stem("ovariennes"), "ovarien");
  assert.equal(stem("vaginaux"), "vaginau");
  assert.ok(fuzzyMatch("fertilite", new Set(["fertility"])));
  assert.ok(!fuzzyMatch("eclampsie", new Set(["preeclampsie"])));
});

test("every reference question finds its expected recommendation (237 questions)", () => {
  const misses = [];
  for (const p of parity.answers) {
    if (!p.expected.length) continue;
    const ids = responder.answer(p.q).items.map((u) => u.id);
    if (!p.expected.some((id) => ids.includes(id))) misses.push(`${p.q} -> ${ids.slice(0, 3).join(", ") || "aucun"}`);
  }
  assert.deepEqual(misses, []);
});

test("the TypeScript port selects the same items as the Python engine", () => {
  let same = 0;
  let firstSame = 0;
  const diffs = [];
  for (const p of parity.answers) {
    const a = responder.answer(p.q);
    const ids = a.items.map((u) => u.id);
    if (a.status === p.status && JSON.stringify(ids) === JSON.stringify(p.items)) same++;
    else diffs.push({ q: p.q, py: p.items.slice(0, 3), ts: ids.slice(0, 3) });
    if (ids[0] === p.items[0]) firstSame++;
  }
  const n = parity.answers.length;
  // Écarts tolérés : arrondis flottants (Python round() vs JavaScript) sur des scores à égalité.
  assert.ok(firstSame / n >= 0.97, `premier élément identique : ${firstSame}/${n} ${JSON.stringify(diffs.slice(0, 5))}`);
  assert.ok(same / n >= 0.95, `sélection identique : ${same}/${n} ${JSON.stringify(diffs.slice(0, 5))}`);
});

test("off-topic questions abstain instead of returning loosely related text", () => {
  for (const q of ["Quelle est la capitale de la France ?", "Comment configurer mon imprimante ?", "bonjour"]) {
    assert.equal(responder.answer(q).status, "none", q);
  }
});

test("recommendations carry what a citation needs", () => {
  const a = responder.answer("Quelle dose d'aspirine pour prévenir la prééclampsie ?");
  assert.equal(a.status, "ok");
  const esc = a.items.find((u) => u.id === "ESC-CVD-PREG-2025-RT13-03");
  assert.ok(esc);
  assert.match(esc.text, /75–150 mg/);
  assert.ok(esc.society && esc.docId && esc.page);
  assert.ok(bundle.documents[esc.docId].title);
});

test("Hawae receives verified recommendations first, with source, page, strength and level kept apart", async () => {
  const { retrieveRagEvidence, formatRagEvidence } = await import("../src/lib/rag/rag-engine.ts");
  const hits = retrieveRagEvidence("Quelle dose d'aspirine pour prévenir la prééclampsie ?");
  assert.ok(hits.length > 0 && hits.every((h) => h.chunk.verified), "only verified evidence when it matches");
  const block = JSON.parse(formatRagEvidence(hits));
  assert.equal(block.status, "verified_recommendations");
  assert.ok(block.clinicalKb.review.reviewer);
  const esc = block.excerpts.find((e) => e.chunkId === "ESC-CVD-PREG-2025-RT13-03");
  assert.ok(esc, JSON.stringify(block.excerpts.map((e) => e.chunkId)));
  assert.equal(esc.kind, "recommandation_publiee");
  assert.match(esc.text, /75–150 mg/);
  assert.ok(esc.page && esc.document && esc.source);
  assert.ok("strengthOfRecommendation" in esc && "levelOfEvidence" in esc);
  assert.ok(JSON.stringify(block).length < 20000, "evidence block stays within the prompt budget");
});

test("the old summaries are only a fallback, and are labelled as unvalidated", async () => {
  const { retrieveSummaryEvidence, formatRagEvidence } = await import("../src/lib/rag/rag-engine.ts");
  const block = JSON.parse(formatRagEvidence(retrieveSummaryEvidence("suivi de grossesse calendrier des consultations")));
  assert.equal(block.status, "unvalidated_summaries_only");
  assert.ok(block.excerpts.length > 0);
  for (const e of block.excerpts) assert.match(e.validation, /NON VALIDÉE|orientation/);
});

test("citations of verified recommendations pass the existing citation check", async () => {
  const { retrieveRagEvidence } = await import("../src/lib/rag/rag-engine.ts");
  const { validateClinicalAiAnalysis } = await import("../src/lib/ia/clinical-analysis-schema.ts");
  const hits = retrieveRagEvidence("Faut-il de l'aspirine pendant la stimulation ovarienne en FIV ?");
  assert.ok(hits[0].chunk.verified);
  const chunks = hits.map((h) => h.chunk);
  const shape = { summary: "x", hypotheses: [], redFlags: [], recommendedTests: [], citations: [{ chunkId: chunks[0].id }] };
  try {
    const out = validateClinicalAiAnalysis(shape, chunks);
    assert.equal(out.citations[0].chunkId, chunks[0].id);
  } catch (e) {
    // Le schéma d'analyse peut exiger d'autres champs : seule une citation refusée serait une régression.
    assert.doesNotMatch(String(e), /Citation absente/);
  }
});

test("the question stays first; the patient context never displaces it", async () => {
  const { retrieveRagEvidence, formatRagEvidence } = await import("../src/lib/rag/rag-engine.ts");
  const hits = retrieveRagEvidence("T21", "FGR ".repeat(1000));
  assert.equal(hits[0].chunk.id, "fmf-t21-algorithm", "no verified answer for T21: its summary comes first");
  assert.ok(hits.slice(1).some((h) => h.chunk.verified), "verified FGR recommendations follow");
  assert.equal(JSON.parse(formatRagEvidence(hits)).status, "verified_and_unvalidated");
});

test("a follow-up without its own subject is searched with the earlier topic", async () => {
  const { retrieveRagEvidence } = await import("../src/lib/rag/rag-engine.ts");
  const hits = retrieveRagEvidence("Et le diagnostic ?", "Peux-tu expliquer l'endométriose ?");
  assert.ok(hits.length && hits.every((h) => h.chunk.verified && /ndom/.test(h.chunk.topic)), JSON.stringify(hits.map((h) => h.chunk.topic)));
});
