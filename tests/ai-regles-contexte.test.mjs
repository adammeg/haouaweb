// Les alertes du moteur de règles entrent dans le contexte de Hawae (IA). Dossiers SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import { buildRulesContextBlock } from "../src/lib/rules/context-block.ts";
import { buildDossierContextForIa } from "../src/lib/ia/build-dossier-context.ts";
import { SYSTEM_PROMPT_CHAT, SYSTEM_PROMPT_DIAGNOSTIC, SYSTEM_PROMPT_QUESTION } from "../src/lib/ia/ia-prompts.ts";

const terme = (origine) => ({ ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: origine, dateOrigineSA: origine, dpa: "2027-05-01", convention: "40SA", historique: [] });
const obst = (extra = {}) => ({ id: "synth-ctx", specialite: "obst", o_terme_obst: terme("2026-07-25"), updatedAt: "2026-12-04T08:00:00Z", ...extra });
const at = new Date("2026-12-04T09:00:00Z");

test("severe hypertension appears in the rules block with its rule id, severity and source", () => {
  const block = buildRulesContextBlock(obst({ o_ta: "165/112" }), at);
  assert.match(block, /Règles cliniques HawaeMD/);
  assert.match(block, /OBS-HTA-001/);
  assert.match(block, /\[CRITICAL\]/);
  assert.match(block, /ESC/);
});

test("no triggered rule: the block says so without turning missing data into normal data", () => {
  const block = buildRulesContextBlock(obst({ o_ta: "118/72" }), at);
  assert.match(block, /Aucune règle déclenchée/);
  assert.match(block, /ne signifie pas que les données absentes sont normales/);
});

test("BP in cmHg is reported as a data problem, never silently converted", () => {
  const block = buildRulesContextBlock(obst({ o_ta: "16/11" }), at);
  assert.match(block, /cmHg/);
});

test("the AI dossier context carries the rules block, and every system prompt tells the model not to contradict it", () => {
  const context = buildDossierContextForIa(obst({ o_ta: "170/100", nom: "SyntheticSurname" }));
  assert.match(context, /Règles cliniques HawaeMD/);
  assert.match(context, /OBS-HTA-001/);
  assert.ok(!context.includes("SyntheticSurname"));
  for (const prompt of [SYSTEM_PROMPT_CHAT, SYSTEM_PROMPT_DIAGNOSTIC, SYSTEM_PROMPT_QUESTION]) {
    assert.match(prompt, /Règles cliniques HawaeMD/);
  }
});
