import test from "node:test";
import assert from "node:assert/strict";
import { scoreGDM } from "../src/lib/assist/scores-cross.ts";
import { SEUILS, atteint } from "../src/lib/workflow/seuils.ts";
import { SOURCES_SCORES } from "../src/lib/workflow/sources.ts";
import { estAffichable, versSuggestion } from "../src/lib/workflow/suggestions.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("every threshold and score source points to an existing verified RAG unit that states the value", () => {
  for (const s of Object.values(SEUILS)) {
    const u = unit(s.source.ragId);
    assert.ok(u, `${s.id}: ${s.source.ragId} missing from the RAG`);
    assert.ok(u.text.includes(s.valeur.toFixed(1)), `${s.id}: ${s.valeur} not found in ${u.id}`);
  }
  for (const [name, refs] of Object.entries(SOURCES_SCORES)) for (const r of refs) assert.ok(unit(r.ragId), `${name}: ${r.ragId}`);
});

test("thresholds keep the exact values the diabetes score used before the refactor", () => {
  assert.deepEqual([SEUILS.dg_glycemie_jeun.valeur, SEUILS.dg_hgpo_1h.valeur, SEUILS.dg_hgpo_2h.valeur, SEUILS.diabete_glycemie_jeun.valeur], [5.1, 10.0, 8.5, 7.0]);
  assert.ok(atteint("dg_glycemie_jeun", 5.1) && !atteint("dg_glycemie_jeun", 5.09) && !atteint("dg_glycemie_jeun", null));
  const p = { is_pregnant: true, ogtt_fasting: 4.9, ogtt_1h: 10.2, ogtt_2h: 8.0 };
  const out = scoreGDM(p);
  assert.equal(out.value, "DG=OUI");
  assert.match(out.interpretation, /H1 10.2 ≥ 10.0/);
  assert.deepEqual(out.metadata.seuils, [{ id: "dg_hgpo_1h", valeur: 10, unite: "mmol/L" }]);
  assert.equal(scoreGDM({ ...p, ogtt_fasting: 7.2 }).value, "Diabète manifeste à confirmer");
  assert.equal(scoreGDM({ is_pregnant: true, ogtt_fasting: 4.5, ogtt_1h: 7, ogtt_2h: 6 }).value, "DG=NON");
});

test("a suggestion is displayable only with a complete source", () => {
  const gdm = versSuggestion(scoreGDM({ is_pregnant: true, ogtt_fasting: 5.3, ogtt_1h: 8, ogtt_2h: 7 }));
  assert.ok(estAffichable(gdm));
  assert.equal(gdm.sources[0].ragId, "WHO-GDM-DIAG-2013-R3");
  assert.match(gdm.version_referentiel, /^seuils-.*\+rag-/);
  assert.equal(gdm.seuils_utilises[0].id, "dg_glycemie_jeun");
  const unsourced = versSuggestion({ score_name: "Score_Sans_Source", domain: "x", value: 1, risk_level: "low", interpretation: "x", confidence: "low", recommended_actions: [] });
  assert.equal(estAffichable(unsourced), false);
});

test("every score emitted by Assist has a documented source status", async () => {
  const { readFileSync, readdirSync } = await import("node:fs");
  const { ETAT_SOURCES } = await import("../src/lib/workflow/sources.ts");
  const dir = new URL("../src/lib/assist/", import.meta.url);
  const names = new Set();
  for (const f of readdirSync(dir).filter((x) => x.startsWith("scores-"))) {
    const src = readFileSync(new URL(f, dir), "utf8");
    for (const m of src.matchAll(/(?:scoreOut|insufficient)\(\s*"([A-Za-z0-9_]+)"/g)) names.add(m[1]);
  }
  names.delete("HAWAE_IVF_Prognosis"); // désactivé (jamais exécuté)
  assert.ok(names.size >= 14, [...names].join(", "));
  for (const n of names) assert.ok(ETAT_SOURCES[n], `missing source status for ${n}`);
  for (const [n, e] of Object.entries(ETAT_SOURCES)) {
    if (e.statut === "source_verifiee") assert.ok(SOURCES_SCORES[n]?.length, `${n} marked verified without a source`);
  }
});

test("miniPIERS coefficients and threshold are those of the verified RAG unit", async () => {
  const { readFileSync } = await import("node:fs");
  const u = unit("PAYNE-MINIPIERS-2014-MODEL");
  assert.ok(u, "PAYNE-MINIPIERS-2014-MODEL missing from the RAG");
  // la publication écrit « 2.98×10−1 » et « 1·34 » : on ramène chaque coefficient publié à sa valeur décimale
  const text = u.text.replace(/·/g, ".").replace(/−/g, "-");
  const published = [...text.matchAll(/(-?\(?-?\d+\.\d+)(×10-1)?/g)].map((m) => Number(m[1].replace("(", "")) / (m[2] ? 10 : 1));
  const code = readFileSync(new URL("../src/lib/assist/scores-obst.ts", import.meta.url), "utf8");
  const body = code.slice(code.indexOf("export function scoreMiniPIERS"), code.indexOf("export function scoreCPR"));
  const signed = { "5.77": -5.77, "0.298": -0.298, "1.07": -1.07, "1.34": 1.34, "0.218": -0.218, "0.424": 0.424, "0.512": 0.512, "1.18": 1.18, "0.422": 0.422, "0.847": 0.847 };
  for (const [lit, v] of Object.entries(signed)) {
    assert.ok(published.some((x) => Math.abs(x - v) < 1e-9), `${v} absent from the RAG unit`);
    assert.ok(body.includes(lit), `${lit} absent from the code`);
  }
  assert.match(text, /≥\s?25%/);
  assert.match(body, /risk >= 0\.25/);
});

test("source gate: miniPIERS and VTE pass with their source, BMI stays flagged as a gap", async () => {
  const { scoreMiniPIERS } = await import("../src/lib/assist/scores-obst.ts");
  const { scoreVTE, scoreBMI } = await import("../src/lib/assist/scores-cross.ts");
  const { ETAT_SOURCES } = await import("../src/lib/workflow/sources.ts");
  const mp = scoreMiniPIERS({ is_pregnant: true, sbp_mmhg: 160, dbp_mmhg: 105, gestational_age_weeks: 32, parity: 0, dipstick_protein: "3+", headache_visual: true, chest_pain_dyspnoea: false, vaginal_bleeding_abdominal_pain: false });
  const s = versSuggestion(mp);
  assert.ok(estAffichable(s));
  assert.equal(s.sources[0].ragId, "PAYNE-MINIPIERS-2014-MODEL");
  assert.ok(estAffichable(versSuggestion(scoreVTE({ is_pregnant: true, previous_vte: true }))));
  assert.equal(ETAT_SOURCES.VTE_RCOG.statut, "source_verifiee");
  assert.equal(estAffichable(versSuggestion(scoreBMI({ weight_kg: 80, height_cm: 165 }))), false);
  assert.equal(ETAT_SOURCES.BMI_Classification.statut, "ecart");
});
