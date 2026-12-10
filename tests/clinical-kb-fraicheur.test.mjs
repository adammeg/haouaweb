// L'export de la base clinique dans l'application (data/clinical-kb/clinical-kb.json) doit correspondre aux fichiers de
// moteur/ : sinon Hawae (chat, règles, extraits) s'appuie sur une base périmée sans que rien ne le signale.
// Correctif : cd moteur && python -P -E scripts/export_web_bundle.py ..  (voir docs/rag-clinique.md)
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";

const root = new URL("../", import.meta.url);
const CLIN = new URL("moteur/data/clinical_kb/updates_2025_2026/", root);
const LEXIQUE = new URL("moteur/data/clinical_kb/retrieval_lexicon_fr_en.json", root);
const bundle = JSON.parse(readFileSync(new URL("data/clinical-kb/clinical-kb.json", root), "utf8"));
const version = readFileSync(new URL("src/lib/rag/clinical/kb-version.ts", root), "utf8");

/**
 * Empreintes acceptées pour un fichier : telles quelles, et avec fins de ligne LF ou CRLF (git peut les convertir à
 * l'extraction sous Windows sans que le contenu change).
 */
function empreintes(url) {
  const brut = readFileSync(url);
  const lf = Buffer.from(brut.toString("utf8").replace(/\r\n/g, "\n"), "utf8");
  const crlf = Buffer.from(lf.toString("utf8").replace(/\n/g, "\r\n"), "utf8");
  return new Set([brut, lf, crlf].map((b) => createHash("sha256").update(b).digest("hex")));
}

const MESSAGE = "export de la base clinique périmé : relancer « cd moteur && python -P -E scripts/export_web_bundle.py .. » puis les tests";

test("every clinical source file of moteur/ matches the exported bundle", { skip: !existsSync(CLIN) && "moteur/ absent" }, () => {
  const inputs = bundle.version.inputs;
  assert.ok(inputs && Object.keys(inputs).length >= 4, "empreintes des sources absentes de l'export");
  for (const [nom, attendu] of Object.entries(inputs)) {
    assert.ok(empreintes(new URL(nom, CLIN)).has(attendu), `${nom} : ${MESSAGE}`);
  }
  assert.ok(empreintes(LEXIQUE).has(bundle.version.lexicon), `lexique FR → EN : ${MESSAGE}`);
});

test("kb-version.ts (cache key of Hawae's answers) comes from the same export as the bundle", () => {
  const inputs = bundle.version.inputs;
  assert.ok(version.includes(`"recommendations": "${inputs["recommendations.jsonl"].slice(0, 12)}"`), `kb-version.ts : ${MESSAGE}`);
  assert.ok(version.includes(`"chunks": "${inputs["clinical_chunks.jsonl"].slice(0, 12)}"`), `kb-version.ts : ${MESSAGE}`);
  assert.ok(version.includes(`"generatedAt": "${bundle.version.generatedAt}"`), `kb-version.ts : ${MESSAGE}`);
});

test("the parity fixture was produced by the same export", () => {
  const parite = JSON.parse(readFileSync(new URL("tests/fixtures/clinical-parity.json", root), "utf8"));
  assert.deepEqual(parite.version.inputs, bundle.version.inputs, `tests/fixtures/clinical-parity.json : ${MESSAGE}`);
});
