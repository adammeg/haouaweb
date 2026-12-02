import { calcROMA } from "./roma";
import { categorieOrads } from "@/lib/workflow/orads";

export type IotaCriteria = {
  b1: boolean;
  b2: boolean;
  b3: boolean;
  b4: boolean;
  b5: boolean;
  m1: boolean;
  m2: boolean;
  m3: boolean;
  m4: boolean;
  m5: boolean;
};

/** Catégorie O-RADS attribuée par l'échographiste (décision du médecin du 30/11/2026) ; vide = non renseignée. */
export type OradsInput = { categorie: "" | "0" | "1" | "2" | "3" | "4" | "5" };

export type AnnexeInput = {
  age: number;
  menopause: boolean;
  ca125: number;
  he4: number;
  dmax: number;
  oncologyCenter: boolean;
  iota: IotaCriteria;
  adnex: {
    solidPct: number;
    pap: "0" | "1_3" | "4plus";
    acousticShadows: boolean;
    ascites: boolean;
  };
  orads: OradsInput;
};

export type AnnexeSubResult = {
  iota: { verdict: string; level: "low" | "medium" | "high" };
  adnex: { pMalin: number } | null;
  roma: { prob: number; risk: string } | null;
  /** Catégorie et intitulé de l'ACR O-RADS US 2020 (RAG) ; null si non renseignée. */
  orads: { cat: number; label: string; risk: string | null } | null;
  verdict: string;
  verdictLevel: "low" | "medium" | "high" | "critical";
};

export function calcAnnexeUnified(input: AnnexeInput): AnnexeSubResult {
  const nB = [
    input.iota.b1,
    input.iota.b2,
    input.iota.b3,
    input.iota.b4,
    input.iota.b5,
  ].filter(Boolean).length;
  const nM = [
    input.iota.m1,
    input.iota.m2,
    input.iota.m3,
    input.iota.m4,
    input.iota.m5,
  ].filter(Boolean).length;

  let iotaVerdict = "INDÉTERMINÉ";
  let iotaLevel: AnnexeSubResult["iota"]["level"] = "medium";
  if (nB >= 1 && nM === 0) {
    iotaVerdict = "BÉNIN";
    iotaLevel = "low";
  } else if (nM >= 1 && nB === 0) {
    iotaVerdict = "MALIN";
    iotaLevel = "high";
  }

  // ADNEX : plus de calcul local (renvoi au calculateur officiel IOTA) ; il ne pèse plus dans le verdict.
  const adnexResult: AnnexeSubResult["adnex"] = null;

  let romaResult: AnnexeSubResult["roma"] = null;
  if (input.ca125 > 0 && input.he4 > 0) {
    const roma = calcROMA({
      postmenopause: input.menopause,
      he4: input.he4,
      ca125: input.ca125,
    });
    if (roma) {
      romaResult = {
        prob: roma.raw,
        risk: roma.level === "high" ? "HAUT RISQUE" : "FAIBLE RISQUE",
      };
    }
  }

  const c = categorieOrads(input.orads.categorie);
  const oradsResult: AnnexeSubResult["orads"] = c ? { cat: Number(c.code), label: c.libelle, risk: c.risque } : null;
  const romaHaut = romaResult?.risk === "HAUT RISQUE";
  const oradsHaut = (oradsResult?.cat ?? 0) >= 4;
  const iotaMalin = iotaVerdict === "MALIN";

  let verdict: string;
  let verdictLevel: AnnexeSubResult["verdictLevel"];
  if (romaHaut || oradsHaut || iotaMalin) {
    verdict = "RCP oncogynécologique recommandée";
    verdictLevel = "critical";
  } else if (oradsResult?.cat === 3) {
    verdict = "Zone grise — avis oncogynécologique à considérer";
    verdictLevel = "medium";
  } else {
    verdict = "Probablement bénin — surveillance écho + marqueurs 3 mois";
    verdictLevel = "low";
  }

  return {
    iota: { verdict: iotaVerdict, level: iotaLevel },
    adnex: adnexResult,
    roma: romaResult,
    orads: oradsResult,
    verdict,
    verdictLevel,
  };
}
