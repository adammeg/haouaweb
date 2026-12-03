import test from "node:test";
import assert from "node:assert/strict";
import { calcBishop, BISHOP_SEUIL_NICE } from "../src/lib/scores/bishop.ts";
import { calcGEU, GEU_DEFAULT, GEU_NICE } from "../src/lib/scores/geu.ts";
import { calcCtgNice, categorieNice, couleurRythme, CTG_NICE_DEFAULT } from "../src/lib/scores/ctg-nice.ts";
import { loadClinicalBundle } from "../src/lib/rag/clinical/store.ts";

const bundle = loadClinicalBundle();
const t = (id) => bundle.units.find((u) => u.id === id).text;

test("Bishop: one NICE NG207 threshold, two outcomes", () => {
  assert.match(t("NICE-NG207-2021-1.3.7"), new RegExp(`Bishop score of ${BISHOP_SEUIL_NICE} or less`));
  const bas = calcBishop({ dil: 2, eff: 2, cons: 1, pos: 1, haut: 0 });
  assert.equal(bas.raw, 6);
  assert.match(bas.interpretation, /dinoprostone[\s\S]*misoprostol[\s\S]*NICE NG207, 1\.3\.7/);
  const haut = calcBishop({ dil: 2, eff: 2, cons: 1, pos: 1, haut: 1 });
  assert.match(haut.interpretation, /amniotomie et perfusion intraveineuse d'ocytocine \(NICE NG207, 1\.3\.9/);
  for (const r of [bas, haut]) assert.doesNotMatch(r.interpretation, /ocytocine seule suffisante|risque élevé d'échec/i);
});

test("GEU: NICE NG126 thresholds are those of the RAG", () => {
  assert.match(t("NICE-NG126-2026-1.14.1"), new RegExp(`less than ${GEU_NICE.masseMm} mm[\\s\\S]*1,000 IU/L or less`));
  assert.match(t("NICE-NG126-2026-1.14.2"), /above 1,000 IU\/L and below 1,500 IU\/L/);
  assert.match(t("NICE-NG126-2026-1.15.1"), /less than 1,500 IU\/litre/);
  assert.match(t("NICE-NG126-2026-1.15.2"), /35 mm or larger[\s\S]*5,000 IU\/litre or more/);
  assert.match(t("NICE-NG126-2026-1.8.7"), new RegExp(`greater than ${GEU_NICE.hausse48h}%`));
  assert.match(t("NICE-NG126-2026-1.8.8"), new RegExp(`greater than ${GEU_NICE.baisse48h}%`));
});

test("GEU: decision follows NICE NG126", () => {
  assert.equal(calcGEU({ ...GEU_DEFAULT, masse: "visible", bhcg: 800 }), null, "no orientation without the haemodynamic state");
  const tubaire = { ...GEU_DEFAULT, hemody: "stable", masse: "visible", diamMm: 20, suiviPossible: true };
  assert.match(calcGEU({ ...tubaire, bhcg: 800 }).interpretation, /méthotrexate proposé[\s\S]*Expectative proposée comme option[\s\S]*1\.14\.1/);
  assert.match(calcGEU({ ...tubaire, bhcg: 1200 }).interpretation, /Expectative à envisager[\s\S]*1\.14\.2/);
  assert.match(calcGEU({ ...tubaire, bhcg: 1200, douleur: "non_significative" }).interpretation, /Expectative non proposée/);
  assert.equal(calcGEU({ ...tubaire, bhcg: 2000 }).label, "Choix : méthotrexate ou chirurgie");
  assert.equal(calcGEU({ ...tubaire, bhcg: 5000 }).label, "Chirurgie en première intention", "5 000 is « or more »");
  assert.equal(calcGEU({ ...tubaire, bhcg: 800, diamMm: 35 }).label, "Chirurgie en première intention", "35 mm is « or larger »");
  assert.equal(calcGEU({ ...tubaire, bhcg: 800, suiviPossible: false }).label, "Chirurgie en première intention");
  assert.equal(calcGEU({ ...tubaire, bhcg: 800, douleur: "significative" }).label, "Chirurgie en première intention");
  assert.match(calcGEU({ ...tubaire, bhcg: 800 }).interpretation, /Posologie non sourcée dans le RAG/);
  assert.match(calcGEU({ ...GEU_DEFAULT, bhcg: 800, hemody: "instable" }).interpretation, /1\.4\.1/);
  const gli = { ...GEU_DEFAULT, hemody: "stable", bhcg: 1000 };
  assert.match(calcGEU({ ...gli, bhcgJ2: 1700 }).interpretation, /1\.8\.7/);
  assert.match(calcGEU({ ...gli, bhcgJ2: 400 }).interpretation, /1\.8\.8/);
  assert.match(calcGEU({ ...gli, bhcgJ2: 1300 }).interpretation, /1\.8\.9/);
  assert.match(calcGEU(gli).interpretation, /1\.8\.5/);
});

test("CTG NICE NG229: feature colours and overall category as in the RAG", () => {
  assert.match(t("NICE-NG229-2026-1.4.15"), /white － stable baseline of 110 to 160[\s\S]*100 to 109[\s\S]*red － below 100 beats a minute, or － above 160/);
  assert.match(t("NICE-NG229-2026-1.4.32"), /pathological － any 1 feature is red, or － 2 or more features are amber/);
  assert.equal(couleurRythme({ rythme: 110, hausse20: false, indetermine: false }), "blanche");
  assert.equal(couleurRythme({ rythme: 160, hausse20: false, indetermine: false }), "blanche");
  assert.equal(couleurRythme({ rythme: 161, hausse20: false, indetermine: false }), "rouge");
  assert.equal(couleurRythme({ rythme: 105, hausse20: false, indetermine: false }), "orange");
  assert.equal(couleurRythme({ rythme: 99, hausse20: false, indetermine: false }), "rouge");
  assert.equal(couleurRythme({ rythme: 140, hausse20: true, indetermine: false }), "orange");
  assert.equal(categorieNice(["blanche", "blanche", "blanche", "blanche"]), "normal");
  assert.equal(categorieNice(["orange", "blanche", "blanche", "blanche"]), "suspect");
  assert.equal(categorieNice(["orange", "orange", "blanche", "blanche"]), "pathologique");
  assert.equal(categorieNice(["rouge", "blanche", "blanche", "blanche"]), "pathologique");
  const base = { ...CTG_NICE_DEFAULT, rythme: 140 };
  assert.equal(calcCtgNice(base).label, "NORMAL");
  assert.match(calcCtgNice({ ...base, contractions: "ge5" }).interpretation, /1\.5\.5/);
  assert.match(calcCtgNice({ ...base, contractions: "ge5", facteursRisque: true }).interpretation, /1\.5\.6/);
  assert.equal(calcCtgNice({ ...base, decelerations: "tardives" }).label, "PATHOLOGIQUE");
  assert.equal(calcCtgNice({ ...base, variabilite: "lt5_30_50", contractions: "ge5" }).label, "PATHOLOGIQUE", "two amber");
  assert.equal(calcCtgNice({ ...CTG_NICE_DEFAULT }), null, "no baseline, no result");
});

test("HPP: NICE NG235 risk factors, no risk levels", async () => {
  const { calcHPP, FACTEURS_HPP_ANTENATAUX, FACTEURS_HPP_TRAVAIL, HPP_DEFAULT } = await import("../src/lib/scores/hpp.ts");
  const ante = t("NICE-NG235-2026-1.10.29");
  for (const k of ["1,000 mL", "placenta accreta spectrum", "pre-eclampsia", "below 85 g/litre", "BMI greater than 35", "parity 4 or more", "placental abruption", "polyhydramnios", "fibroids", "low-lying placenta"]) assert.ok(ante.includes(k), k);
  const pendant = t("NICE-NG235-2026-1.10.30");
  for (const k of ["induction or augmentation", "prolonged first or second stage", "sepsis", "oxytocin use", "precipitate labour", "forceps or ventouse", "caesarean birth", "shoulder dystocia", "delay in delivery of the placenta"]) assert.ok(pendant.includes(k), k);
  assert.equal(FACTEURS_HPP_ANTENATAUX.length, 10);
  assert.equal(FACTEURS_HPP_TRAVAIL.length, 9);
  const r = calcHPP({ ...HPP_DEFAULT, facteurs: ["preeclampsie"] });
  assert.match(r.interpretation, /1\.10\.29[\s\S]*1\.10\.32/);
  assert.doesNotMatch(r.label + r.interpretation, /élevé|intermédiaire|CMQCC/);
  assert.match(calcHPP(HPP_DEFAULT).interpretation, /Aucun facteur/);
  assert.match(calcHPP({ ...HPP_DEFAULT, isrs: true }).interpretation, /1\.10\.31/);
});

test("Adnexal mass: O-RADS category chosen by the sonographer, ACR 2020 wording", async () => {
  const { calcAnnexeUnified } = await import("../src/lib/scores/annexe.ts");
  const iota = { b1: false, b2: false, b3: false, b4: false, b5: false, m1: false, m2: false, m3: false, m4: false, m5: false };
  const base = { age: 45, menopause: true, ca125: 0, he4: 0, dmax: 0, oncologyCenter: false, iota, adnex: { solidPct: 0, pap: "0", acousticShadows: false, ascites: false } };
  assert.equal(calcAnnexeUnified({ ...base, orads: { categorie: "" } }).orads, null);
  const un = calcAnnexeUnified({ ...base, orads: { categorie: "1" } }).orads;
  assert.equal(un.risk, null, "O-RADS 1 is physiologic, no percentage");
  assert.match(t("ACR-ORADS-US-2020-CAT"), /O-RADS 1, the physiologic category/);
  assert.equal(calcAnnexeUnified({ ...base, orads: { categorie: "4" } }).orads.risk, "10 % à < 50 %");
  assert.equal(calcAnnexeUnified({ ...base, orads: { categorie: "5" } }).verdictLevel, "critical");
});
