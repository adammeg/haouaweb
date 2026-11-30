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
  const tubaire = { ...GEU_DEFAULT, masse: "visible", diamMm: 20, suiviPossible: true };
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
  const gli = { ...GEU_DEFAULT, bhcg: 1000 };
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
