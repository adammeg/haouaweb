import test from "node:test";
import assert from "node:assert/strict";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";
import { SEED_KB } from "../src/lib/rag/knowledge-base.ts";
import { decrireExtraits, idsDemandes, indexerSources, EXTRAITS_MAX_IDS } from "../src/lib/rag/extraits.ts";

const sources = indexerSources(loadClinicalBundle(), SEED_KB);

test("identifiants : dédoublonnés, filtrés et plafonnés", () => {
  assert.deepEqual(idsDemandes("a, a,b<script>,c"), ["a", "c"]);
  assert.deepEqual(idsDemandes(null), []);
  const beaucoup = Array.from({ length: 80 }, (_, i) => `x${i}`).join(",");
  assert.equal(idsDemandes(beaucoup).length, EXTRAITS_MAX_IDS);
});

test("une recommandation vérifiée garde société, document et grade tels que publiés", () => {
  const [e] = decrireExtraits(["ESHRE-OS-2025-R001"], sources);
  assert.equal(e.nature, "recommandation_publiee");
  assert.equal(e.verifie, true);
  assert.ok(e.societe && e.document && e.texte);
  const u = loadClinicalBundle().units.find((x) => x.id === "ESHRE-OS-2025-R001");
  assert.equal(e.grade, u.grade ?? undefined);
  assert.equal(e.niveauPreuve, u.level ?? undefined);
});

test("une fiche de synthèse n'est jamais présentée comme vérifiée", () => {
  const fiche = SEED_KB.find((f) => !f.kind || f.kind === "synthese");
  const [e] = decrireExtraits([fiche.id], sources);
  assert.equal(e.verifie, false);
  assert.equal(e.relu, false);
  assert.equal(e.nature, "synthese");
  assert.equal(e.grade, undefined);
});

test("un identifiant inconnu reste introuvable, sans référence approchante", () => {
  const [e] = decrireExtraits(["ID-INVENTE-999"], sources);
  assert.deepEqual(e, { id: "ID-INVENTE-999", nature: "introuvable", verifie: false, relu: false });
});
