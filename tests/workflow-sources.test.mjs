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
