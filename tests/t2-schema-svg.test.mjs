import test from "node:test";
import assert from "node:assert/strict";
import { buildFetusSvgString } from "../src/lib/t2-echo/fetus-svg.ts";
import { collectT2FromSnapshot } from "../src/lib/t2-echo/collect.ts";

// Données fictives : biométrie basse et col court, cas où le schéma disparaissait du compte rendu.
const d = collectT2FromSnapshot(
  { id: "x", specialite: "obst", prenom: "Amina", nom: "FICTIVE", t2_ag: "22", t2_bip: "40", t2_col: "20", t2_placenta_loc: "Antérieur <bas> & fundique" },
  "Médecin",
);
const svg = buildFetusSvgString(d, d.check, 22);

test("schéma T2 : aucun « < » ni « & » brut dans les textes (SVG valide, donc affiché dans le PDF)", () => {
  const textes = [...svg.matchAll(/<text[^>]*>([^]*?)<\/text>/g)].map((m) => m[1]);
  assert.ok(textes.length > 5);
  for (const t of textes) {
    assert.ok(!t.includes("<"), t);
    assert.ok(!/&(?!amp;|lt;|gt;|quot;|#\d+;)/.test(t), t);
  }
  assert.ok(svg.includes("Col court (&lt; 25 mm)"));
  assert.ok(svg.includes("Antérieur &lt;bas&gt; &amp; fundique"));
});

test("schéma T2 : percentile sans « e » doublé", () => {
  assert.ok(svg.includes("(&lt; 5e)"));
  assert.ok(!svg.includes("ee)"));
});
