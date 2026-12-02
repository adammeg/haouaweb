import test from "node:test";
import assert from "node:assert/strict";
import { dureesAccouchement, facteursPostnatalsVte, validerAccouchement, OPTIONS_ACCOUCHEMENT, SOURCE_PERINEE, SOURCE_APGAR } from "../src/lib/workflow/accouchement.ts";
import { scoreVTE } from "../src/lib/assist/scores-cross.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { FACTEURS_VTE } from "../src/lib/workflow/cotation-vte.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const unit = (id) => bundle.units.find((u) => u.id === id);

test("perineal degrees and Apgar timing come from NICE NG235", () => {
  const t = unit(SOURCE_PERINEE.ragId).text;
  for (const k of ["first degree", "second degree", "3a", "3b", "3c", "fourth degree"]) assert.ok(t.includes(k), k);
  assert.deepEqual(OPTIONS_ACCOUCHEMENT.perinee.map((o) => o.value), ["intact", "d1", "d2", "d3a", "d3b", "d3c", "d4"]);
  assert.match(unit(SOURCE_APGAR.ragId).text, /1 minute and 5 minutes/);
});

const base = { id: "p", specialite: "obst", o_ddr: "2026-03-01", o_gest: "2", o_par: "1", o_abort: "0", o_ncs: "0" };

test("durations are computed, never entered", () => {
  const d = dureesAccouchement({ debutTravail: "2026-12-01T02:00", dilatationComplete: "2026-12-01T10:30", debutEfforts: "2026-12-01T11:00", naissance: "2026-12-01T11:20", delivranceHeure: "2026-12-01T11:35" });
  assert.equal(d.travail, 9 + 20 / 60);
  assert.equal(d.premiereEtape, 8.5);
  assert.equal(d.effortsExpulsifs, 20 / 60);
  assert.equal(d.delivrance, 0.25);
  assert.equal(dureesAccouchement({ debutTravail: "2026-12-01T10:00", naissance: "2026-12-01T09:00" }).travail, null, "inconsistent order");
});

test("validation updates the common anamnesis once (G/P, caesareans, last delivery date)", () => {
  const d = { ...base, o_accouchement: { naissance: "2026-12-01T11:20", mode: "cesarienne_travail", indication: "stagnation" } };
  const p = validerAccouchement(d, new Date("2026-12-01T12:00:00Z"));
  assert.equal(p.o_par, "2");
  assert.equal(p.o_ncs, "1");
  assert.equal(p.o_date_dernier_acc, "2026-12-01");
  assert.match(p.o_atcd_gross, /2026 : Accouchement, 39 SA, césarienne/);
  assert.ok(p.o_accouchement.valideLe);
  assert.equal(validerAccouchement({ ...d, ...p }), null, "never applied twice");
  assert.equal(validerAccouchement({ ...base, o_accouchement: { naissance: "2026-12-01T11:20" } }), null, "mode required");
});

test("postnatal RCOG factors read from the delivery", () => {
  assert.equal(facteursPostnatalsVte(base), null);
  const f = facteursPostnatalsVte({ ...base, o_accouchement: { debutTravail: "2026-11-30T08:00", naissance: "2026-12-01T10:00", mode: "forceps", rotation: "oui", perteSanguineMl: "1200" } });
  assert.deepEqual(f, ["extraction_instrumentale", "travail_prolonge", "hpp"]);
  for (const id of f) assert.ok(FACTEURS_VTE[id] && FACTEURS_VTE[id].phase === "postnatal", id);
  assert.deepEqual(facteursPostnatalsVte({ ...base, o_ddr: "2026-04-01", o_accouchement: { naissance: "2026-12-01T10:00", mode: "cesarienne_avant_travail", nouveauNes: [{ mortNe: "oui" }] } }),
    ["cesarienne_programmee", "premature", "mort_foetale"]);
});

test("after delivery the VTE score switches to the postnatal threshold (≥ 2)", () => {
  const vte = { age: 30, bmi: 23, weight_kg: 65, parity: 1, previous_vte: false, thrombophilia_high: false, thrombophilia_low: false, sle: false, antiphospholipid: false,
    smoking: false, multiple_pregnancy: false, family_vte: false, conception_method: "Spontanée", vte_varicose_veins: false, vte_comorbidity: false, hyperemesis: false,
    current_ohss: false, vte_current_infection: false, vte_immobility: false, vte_surgical: false, is_pregnant: true };
  const s = scoreVTE({ ...vte, postnatal_vte_factors: ["cesarienne_travail"] });
  assert.equal(s.metadata.phase, "postnatal");
  assert.equal(s.metadata.score, 2);
  assert.equal(s.risk_level, "high");
  assert.match(s.interpretation, /au moins 10 jours/);
  assert.equal(scoreVTE({ ...vte, postnatal_vte_factors: ["cesarienne_programmee"] }).risk_level, "low");
  assert.equal(scoreVTE({ ...vte, conception_method: "FIV / ICSI", postnatal_vte_factors: [] }).metadata.score, 0, "ART counts antenatally only");
  const prof = profileFromSnapshot({ ...base, o_accouchement: { naissance: "2026-12-01T10:00", mode: "cesarienne_travail" } });
  assert.deepEqual(prof.postnatal_vte_factors, ["cesarienne_travail"]);
});
