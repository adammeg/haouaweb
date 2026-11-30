import test from "node:test";
import assert from "node:assert/strict";
import { aideRaccourcis, cibleDeSaisie, interpreterTouche } from "../src/lib/raccourcis.ts";

const t = (key, extra = {}) => ({ key, ctrl: false, meta: false, alt: false, enSaisie: false, modaleOuverte: false, ...extra });
const medecin = { secretaire: false, dossierOuvert: true };

test("« g » then a letter goes to a screen; the sequence is consumed", () => {
  const g = interpreterTouche(t("g"), medecin, false);
  assert.deepEqual(g, { action: null, attenteG: true });
  assert.deepEqual(interpreterTouche(t("t"), medecin, true), { action: { type: "aller", href: "/a-traiter" }, attenteG: false });
  assert.deepEqual(interpreterTouche(t("z"), medecin, true), { action: null, attenteG: false });
  assert.equal(interpreterTouche(t("t"), medecin, false).action, null, "no « g » before: nothing");
});

test("no single key acts while typing or with a modal open; Alt is never used", () => {
  for (const extra of [{ enSaisie: true }, { modaleOuverte: true }, { alt: true }]) {
    assert.equal(interpreterTouche(t("?", extra), medecin, false).action, null);
    assert.equal(interpreterTouche(t("o", extra), medecin, false).action, null);
    assert.equal(interpreterTouche(t("t", extra), medecin, true).action, null);
  }
});

test("Ctrl+S saves the open record, even while typing, never for the secretary", () => {
  assert.deepEqual(interpreterTouche(t("s", { ctrl: true, enSaisie: true }), medecin, false).action, { type: "sauvegarder" });
  assert.deepEqual(interpreterTouche(t("S", { meta: true }), medecin, false).action, { type: "sauvegarder" });
  assert.equal(interpreterTouche(t("s", { ctrl: true }), { ...medecin, dossierOuvert: false }, false).action, null);
  assert.equal(interpreterTouche(t("s", { ctrl: true }), { secretaire: true, dossierOuvert: true }, false).action, null);
  assert.equal(interpreterTouche(t("s", { ctrl: true, modaleOuverte: true }), medecin, false).action, null);
});

test("record commands only with a record open; secretary limited to her screens", () => {
  assert.deepEqual(interpreterTouche(t("o"), medecin, false).action, { type: "dossier", commande: "ordonnance" });
  assert.deepEqual(interpreterTouche(t("3"), medecin, false).action, { type: "dossier", commande: "etape-3" });
  assert.equal(interpreterTouche(t("o"), { ...medecin, dossierOuvert: false }, false).action, null);
  const sec = { secretaire: true, dossierOuvert: false };
  assert.deepEqual(interpreterTouche(t("a"), sec, true).action, { type: "aller", href: "/agenda" });
  assert.equal(interpreterTouche(t("d"), sec, true).action, null, "no record list for the secretary");
  assert.deepEqual(interpreterTouche(t("?"), sec, false).action, { type: "aide" });
});

test("help lists only what the role can use", () => {
  const med = aideRaccourcis(false).flatMap((g) => g.lignes.map((l) => l.touches));
  assert.ok(med.includes("g puis t") && med.includes("Ctrl+S") && med.includes("o"));
  const sec = aideRaccourcis(true).flatMap((g) => g.lignes.map((l) => l.touches));
  assert.ok(!sec.includes("g puis t") && !sec.includes("Ctrl+S") && sec.includes("g puis s"));
});

test("typing targets are recognised", () => {
  assert.equal(cibleDeSaisie({ tagName: "INPUT", type: "text" }), true);
  assert.equal(cibleDeSaisie({ tagName: "INPUT", type: "checkbox" }), false);
  assert.equal(cibleDeSaisie({ tagName: "TEXTAREA" }), true);
  assert.equal(cibleDeSaisie({ tagName: "DIV", isContentEditable: true }), true);
  assert.equal(cibleDeSaisie({ tagName: "BUTTON" }), false);
  assert.equal(cibleDeSaisie(null), false);
});
