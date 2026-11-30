import test from "node:test";
import assert from "node:assert/strict";
import { NON_GRADE, reperesMotif } from "../src/lib/workflow/reperes-motifs.ts";
import { MEASURES, ECHO_PANELS } from "../src/lib/dossier/examens.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);
const MOTIFS = ["douleur_endometriose", "prolapsus_incontinence", "sein", "infections", "suspicion_cancer"];

test("every reminder exists in the RAG with its published strength (or is declared ungraded)", () => {
  for (const m of MOTIFS) {
    const r = reperesMotif(m, { id: "x" }, 35);
    assert.ok(r && r.reperes.length, m);
    for (const x of r.reperes) {
      const u = unit(x.ragId);
      assert.ok(u, x.ragId);
      if (u.grade) assert.equal(x.force, u.grade, x.ragId);
      else assert.equal(x.force, NON_GRADE, x.ragId);
    }
  }
  assert.equal(reperesMotif("contraception", { id: "x" }, 35), null);
  assert.equal(reperesMotif(undefined, { id: "x" }, 35), null);
});

test("key statements say what the reminders say", () => {
  const t = (id) => unit(id).text.replace(/\s+/g, " ");
  assert.match(t("HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S001"), /échographie endovaginale est recommandée en examen de première intention/i);
  assert.match(t("HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S003"), /IRM pelvienne à visée diagnostique est recommandée en seconde intention/);
  assert.match(t("ESHRE-ENDO-2022-T3.1"), /should not use measurement of biomarkers/);
  assert.match(t("NICE-NG123-2019-1.3.10"), /Measure post-void residual volume by bladder scan or catheterisation/);
  assert.match(t("NICE-NG123-2019-1.3.19"), /Do not use ultrasound other than for the assessment of residual urine volume/);
  assert.match(t("NICE-NG123-2019-1.4.4"), /at least 3 months' duration/);
  assert.match(t("NICE-NG123-2019-1.7.5"), /at least 16 weeks .*stage 1 or stage 2/);
  assert.match(t("CDC-STI-2021-K144"), /60 days preceding/);
  assert.match(t("CDC-STI-2021-K143"), /Test of cure .* is not advised for nonpregnant persons/);
  assert.match(t("CNGOF-SPILF-IGH-2018-S043"), /non-réponse après 72 heures/);
  for (const id of ["V1-01", "V1-02", "V1-03", "V1-04", "V1-05", "V1-06"]) assert.match(t(`ACR-AC-BREAST-PAIN-${id}`), /Usually not appropriate/);
  assert.match(t("ACR-AC-BREAST-PAIN-V2-07"), /Age less than 30.*US breast : Usually appropriate/);
  assert.match(t("ACR-AC-BREAST-PAIN-V3-13"), /Age 30 to 39.*US breast : Usually appropriate/);
  assert.match(t("ACR-AC-BREAST-PAIN-V4-20"), /greater than or equal to 40.*tomosynthesis diagnostic : Usually appropriate/);
  assert.match(t("ESGO-ESTRO-ESP-EC-2025-R001"), /multidisciplinary basis/);
  assert.equal(bundle.units.filter((u) => /BI-?RADS/i.test(u.text)).length, 0, "BI-RADS still absent: nothing displayed");
});

test("record context: age band for breast pain, dysmenorrhoea for endometriosis", () => {
  const ctx = (m, d, age) => reperesMotif(m, { id: "x", ...d }, age).reperes.filter((x) => x.contexte).map((x) => x.ragId);
  assert.deepEqual(ctx("sein", {}, 25), ["ACR-AC-BREAST-PAIN-V2-07"]);
  assert.deepEqual(ctx("sein", {}, 30), ["ACR-AC-BREAST-PAIN-V3-15"]);
  assert.deepEqual(ctx("sein", {}, 40), ["ACR-AC-BREAST-PAIN-V4-21"]);
  assert.deepEqual(ctx("sein", {}, null), []);
  assert.deepEqual(ctx("douleur_endometriose", { g_dysmen: "Sévère (invalidante)" }, 30), ["ESHRE-ENDO-2022-T1.1"]);
  assert.deepEqual(ctx("douleur_endometriose", { g_dysmen: "Absente" }, 30), []);
});

test("post-void residual is a dated echo measurement without a threshold", () => {
  assert.ok(MEASURES.residu.examOnly);
  assert.equal(MEASURES.residu.unit, "mL");
  assert.deepEqual(ECHO_PANELS.find((p) => p.id === "echo_residu").analytes, ["residu"]);
});
