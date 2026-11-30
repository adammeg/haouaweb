import test from "node:test";
import assert from "node:assert/strict";
import { resultatAValider, validerExamen } from "../src/lib/dossier/examens.ts";
import { bouclesPatiente, LIBELLE_TYPE } from "../src/lib/workflow/a-traiter.ts";
import { decisionsAudit, lignesEntree } from "../src/lib/workflow/journal.ts";

const importe = { id: "x1", date: "2026-11-20", kind: "bio", panel: "grossesse", values: { bhcg: "250" }, origin: "import", documentName: "labo.pdf", createdAt: "2026-11-21T09:00:00Z" };
const saisi = { id: "x2", date: "2026-11-20", kind: "bio", values: { hb: "11" }, origin: "saisie" };
const d = { id: "p1", prenom: "A", nom: "B", specialite: "gyn", examens: [importe, saisi] };

test("only an imported exam without validation is to be validated", () => {
  assert.equal(resultatAValider(importe), true);
  assert.equal(resultatAValider(saisi), false, "a typed-in exam counts as validated");
  assert.equal(resultatAValider({ ...importe, valideLe: "2026-11-22T10:00:00Z" }), false);
});

test("validation sets date and author, nothing else", () => {
  const p = validerExamen(d, "x1", "Dr Test", new Date("2026-11-22T10:00:00Z"));
  const e = p.examens.find((x) => x.id === "x1");
  assert.deepEqual([e.valideLe, e.validePar], ["2026-11-22T10:00:00.000Z", "Dr Test"]);
  assert.deepEqual(e.values, importe.values);
  assert.deepEqual(p.examens.find((x) => x.id === "x2"), saisi);
  assert.equal(validerExamen({ ...d, examens: p.examens }, "x1", "Dr Test"), null, "already validated");
  assert.equal(validerExamen(d, "x2", "Dr Test"), null, "typed-in exam");
});

test("« À traiter » lists the imported result until it is validated", () => {
  const b = bouclesPatiente(d, [], "2026-11-30").filter((x) => x.type === "resultat_a_valider");
  assert.equal(b.length, 1);
  assert.equal(LIBELLE_TYPE.resultat_a_valider, "Résultat importé à valider");
  assert.match(b[0].libelle, /βhCG du 2026-11-20 \(« labo\.pdf »\) : valeurs importées à valider/);
  assert.equal(b[0].echeance, "2026-11-21");
  const valide = { ...d, examens: validerExamen(d, "x1", "Dr Test").examens };
  assert.equal(bouclesPatiente(valide, [], "2026-11-30").filter((x) => x.type === "resultat_a_valider").length, 0);
});

test("the validation is an audit decision", () => {
  const valide = { ...d, examens: validerExamen(d, "x1", "Dr Test", new Date("2026-11-22T10:00:00Z")).examens };
  const a = decisionsAudit("doc1", valide).find((x) => x._id.startsWith("audit-validation-x1"));
  assert.equal(a.action, "decision");
  assert.match(lignesEntree(a)[0], /^Valeurs importées validées : βhCG du 20\/11\/2026 \(Dr Test\)$/);
});
