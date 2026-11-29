import test from "node:test";
import assert from "node:assert/strict";
import { reperesMenopause } from "../src/lib/workflow/menopause.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("every IMS 2025 menopause reminder exists in the RAG with the published strength", () => {
  const r = reperesMenopause({ id: "x" }, null);
  assert.equal(r.length, 12);
  for (const x of r) {
    const u = unit(x.ragId);
    assert.ok(u, x.ragId);
    assert.equal(x.force, u.grade, x.ragId);
  }
  assert.match(unit("IMS-MENOPAUSE-2025-S4a-03").text, /younger than 60 years old or within 10 years of menopause/);
  assert.match(unit("IMS-MENOPAUSE-2025-S10-04").text, /transdermal estrogen therapy does not increase the risk of VTE/);
  assert.match(unit("IMS-MENOPAUSE-2025-S10-06").text, /micronized progesterone, dydrogesterone or a levonorgestrel-releasing intrauterine system/);
  assert.match(unit("IMS-MENOPAUSE-2025-S5-53").text, /should not be used as the first line in breast cancer survivors/);
});

test("record context: age window, hysterectomy, BMI shown without classification", () => {
  const ctx = (d, age, id) => reperesMenopause({ id: "x", ...d }, age).find((x) => x.ragId === `IMS-MENOPAUSE-2025-${id}`).contexte;
  assert.match(ctx({}, 54, "S4a-03"), /critère d'âge rempli/);
  assert.match(ctx({}, 62, "S4a-03"), /vérifier l'ancienneté de la ménopause/);
  assert.equal(ctx({}, null, "S4a-03"), undefined);
  assert.match(ctx({ chir: "Hystérectomie totale 2019" }, 55, "S4a-06"), /Hystérectomie/);
  assert.equal(ctx({ chir: "Appendicectomie" }, 55, "S4a-06"), undefined);
  assert.equal(ctx({ imc: "33" }, 55, "S10-01"), "IMC du dossier : 33");
  assert.equal(ctx({ g_meno: "oui" }, 55, "S4a-02"), "Ménopause notée au dossier");
});
