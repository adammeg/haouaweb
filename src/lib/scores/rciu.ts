import type { ScoreLevel, ScoreResult } from "./types";

import { IG_PFE, IG_PFE_P5_P95 } from "@/lib/growth-curves/intergrowth-data";
import { interpPercentiles } from "@/lib/growth-curves/interpolate";

/**
 * Référence du poids fœtal estimé : INTERGROWTH-21st (Stirnemann et al., UOG 2016), 22 à 40 SA, décision du médecin du
 * 04/12/2026 (une seule référence de croissance dans l'application, comme la page Courbes). Remplace la table
 * Hadlock 1991 et son écart-type de 12,7 %, sans source dans le RAG.
 */
export const RCIU_SA_MIN = 22;
export const RCIU_SA_MAX = 40;

type CentilesPfe = { p3: number; p5: number; p10: number; p50: number; p90: number; p95: number; p97: number };

/** Centiles du PFE interpolés linéairement entre deux semaines exactes ; null hors de la table. */
function centilesPfe(sa: number): CentilesPfe | null {
  if (!Number.isFinite(sa) || sa < RCIU_SA_MIN || sa > RCIU_SA_MAX) return null;
  const ref = interpPercentiles(IG_PFE, sa);
  const lo = Math.floor(sa);
  const hi = Math.min(RCIU_SA_MAX, lo + 1);
  const a = IG_PFE_P5_P95[lo];
  const b = IG_PFE_P5_P95[hi];
  if (!ref || !a || !b) return null;
  const t = sa - lo;
  return { ...ref, p5: a.p5 + (b.p5 - a.p5) * t, p95: a.p95 + (b.p95 - a.p95) * t };
}

export type DopOmb = "normal" | "eleve" | "absent" | "reverse";
export type DopAcm = "normal" | "bas";
export type DopRcp = "normal" | "bas";
export type DopDv = "normal" | "anormal";
export type LaStatus = "normal" | "oligo" | "anhydr";

export interface RCIUInput {
  sa: number;
  pfe: number;
  dopOmb: DopOmb;
  dopAcm: DopAcm;
  rcp: DopRcp;
  dopDv: DopDv;
  la: LaStatus;
}

export const RCIU_DEFAULT: RCIUInput = {
  sa: 0,
  pfe: 0,
  dopOmb: "normal",
  dopAcm: "normal",
  rcp: "normal",
  dopDv: "normal",
  la: "normal",
};

export interface PercentileInfo {
  pc: string;
  label: string;
  severity: number;
}

export function pfePercentile(sa: number, pfe: number): PercentileInfo | null {
  const c = centilesPfe(sa);
  if (!c) return null;
  if (pfe < c.p3) return { pc: "<3e", label: "< 3e percentile", severity: 4 };
  if (pfe < c.p5) return { pc: "3–5e", label: "3e–5e percentile", severity: 3 };
  if (pfe < c.p10) return { pc: "5–10e", label: "5e–10e percentile", severity: 2 };
  if (pfe <= c.p90) return { pc: "10–90e", label: "10e–90e percentile — Normal", severity: 0 };
  if (pfe <= c.p97) return { pc: ">90e", label: "90e–97e percentile", severity: 0 };
  return { pc: ">90e", label: "> 97e percentile", severity: 0 };
}

export interface RCIUFullResult extends ScoreResult {
  sa: number;
  pfe: number;
  p50: number;
  percentile: PercentileInfo;
  diagnosis: string;
  diagnosisDesc: string;
  conduite: string;
  urgence: "surveillance" | "planifie" | "urgent";
  dopSummary: { label: string; text: string; ok: boolean }[];
  growthBars: { label: string; poids: number }[];
  pfeMarkerPct: number;
}

export function calcRCIU(input: RCIUInput): RCIUFullResult | null {
  const { sa, pfe, dopOmb, dopAcm, rcp, dopDv, la } = input;
  if (!sa || !pfe || pfe < 100) return null;

  const centiles = centilesPfe(sa);
  const perc = pfePercentile(sa, pfe);
  if (!centiles || !perc) return null;
  const p50 = Math.round(centiles.p50);

  const dopSev =
    dopOmb === "reverse"
      ? 4
      : dopOmb === "absent"
        ? 3
        : dopDv === "anormal"
          ? 3
          : dopOmb === "eleve"
            ? 2
            : rcp === "bas" || dopAcm === "bas"
              ? 1
              : 0;

  const laAnormal = la !== "normal";

  let diagnosis = "";
  let diagnosisDesc = "";
  let conduite = "";
  let urgence: RCIUFullResult["urgence"] = "surveillance";
  let level: ScoreLevel = "ok";

  const corticoides = sa < 34 ? " Corticothérapie anténatale si une naissance avant 34 SA est envisagée." : "";

  if (dopSev >= 3) {
    // Diastole ombilicale nulle/inversée ou ductus venosus anormal : urgence quel que soit le percentile.
    const signe =
      dopOmb === "reverse"
        ? "diastole ombilicale inversée"
        : dopOmb === "absent"
          ? "diastole ombilicale nulle"
          : "ductus venosus anormal";
    diagnosis =
      perc.severity >= 2
        ? `RCIU avec ${signe}`
        : `Doppler critique (${signe}) — PFE ${perc.label}`;
    diagnosisDesc =
      "Altération hémodynamique sévère : le Doppler prime sur le percentile du poids estimé.";
    conduite = `URGENCE : évaluation hospitalière immédiate en maternité de niveau adapté, contrôle du Doppler, RCF, avis spécialisé.${corticoides} Terme de naissance selon le stade (ISUOG 2020).`;
    urgence = "urgent";
    level = "critical";
  } else if (perc.severity === 0) {
    if (dopSev > 0 || laAnormal) {
      diagnosis = "PFE normal avec Doppler ou liquide anormal";
      diagnosisDesc = `PFE ${perc.label} pour ${sa} SA, mais ${dopSev > 0 ? "anomalie Doppler" : "liquide amniotique diminué"}.`;
      conduite =
        "Contrôle du Doppler et de la quantité de liquide, recherche d'une rupture des membranes et d'une cassure de la courbe de croissance. Surveillance rapprochée.";
      urgence = "planifie";
      level = "medium";
    } else if (perc.pc === ">90e") {
      diagnosis = "PFE > 90e percentile";
      diagnosisDesc =
        "Fœtus gros pour l'âge gestationnel (la macrosomie se définit par un poids ≥ 4 000 g).";
      conduite =
        "Rechercher un diabète gestationnel. Contrôle biométrique. Voie d'accouchement à discuter si PFE > 4 500 g (4 250 g en cas de diabète).";
      urgence = "planifie";
      level = "medium";
    } else {
      diagnosis = "Croissance normale";
      diagnosisDesc = `PFE ${perc.label} pour ${sa} SA.`;
      conduite = "Surveillance échographique habituelle selon terme.";
      urgence = "surveillance";
      level = "ok";
    }
  } else if (perc.severity === 2 || perc.severity === 3) {
    const tranche = perc.severity === 2 ? "5e–10e" : "3e–5e";
    if (dopSev >= 1 || laAnormal) {
      diagnosis = `RCIU probable (PFE ${tranche} pc avec Doppler ou liquide anormal)`;
      diagnosisDesc = "PFE < 10e percentile associé à un critère Doppler : restriction de croissance (critères Delphi).";
      conduite = `Surveillance rapprochée (Doppler et RCF au moins hebdomadaires, plus si résistances ombilicales élevées), avis spécialisé.${corticoides} Naissance à discuter à partir de 36–37 SA selon le Doppler (ISUOG 2020).`;
      urgence = "urgent";
      level = "high";
    } else {
      diagnosis = `PAG (PFE ${tranche} pc), Doppler normaux`;
      diagnosisDesc = "Petit poids pour l'âge gestationnel sans critère de restriction avec les éléments saisis.";
      conduite =
        "Doppler (ombilical, cérébral, utérines) et biométrie de contrôle à 2 semaines. Naissance à envisager à partir de 38 SA, sans dépasser 39 SA (ISUOG 2020).";
      urgence = "planifie";
      level = "medium";
    }
  } else {
    diagnosis = "RCIU (PFE < 3e percentile)";
    diagnosisDesc = "Un PFE < 3e percentile suffit au diagnostic de restriction de croissance (critères Delphi).";
    conduite =
      dopSev >= 1 || laAnormal
        ? `Doppler ou liquide anormal : surveillance au moins bihebdomadaire, avis spécialisé, hospitalisation à discuter.${corticoides} Terme de naissance selon le Doppler (ISUOG 2020).`
        : `Doppler normaux : surveillance hebdomadaire (Doppler, RCF), recherche étiologique.${corticoides} Naissance à envisager vers 37 SA.`;
    urgence = dopSev >= 1 ? "urgent" : "planifie";
    level = "high";
  }

  const growthBars = [
    { label: "3e", poids: Math.round(centiles.p3) },
    { label: "10e", poids: Math.round(centiles.p10) },
    { label: "50e", poids: p50 },
    { label: "90e", poids: Math.round(centiles.p90) },
    { label: "97e", poids: Math.round(centiles.p97) },
  ];
  const maxPoids = growthBars[growthBars.length - 1]!.poids;
  const pfeMarkerPct = Math.min(100, Math.round((pfe / maxPoids) * 100));

  const dopSummary = [
    {
      label: "Doppler ombilicale",
      ok: dopOmb === "normal",
      text:
        dopOmb === "reverse"
          ? "Reverse flow — urgence"
          : dopOmb === "absent"
            ? "Diastole absente"
            : dopOmb === "eleve"
              ? "Résistances élevées"
              : "Normal",
    },
    {
      label: "Doppler ACM",
      ok: dopAcm === "normal",
      text: dopAcm === "bas" ? "Vasodilatation cérébrale" : "Normal",
    },
    {
      label: "Ratio RCP",
      ok: rcp === "normal",
      text: rcp === "bas" ? "Redistribution cérébrale (RCP ≤ 1.0)" : "Normal (> 1.0)",
    },
    {
      label: "Ductus venosus",
      ok: dopDv === "normal",
      text: dopDv === "anormal" ? "Onde a anormale" : "Normal",
    },
    {
      label: "Liquide amniotique",
      ok: la === "normal",
      text:
        la === "anhydr" ? "Anhydramnios" : la === "oligo" ? "Oligoamnios" : "Normal",
    },
  ];

  return {
    value: perc.pc,
    raw: perc.severity,
    max: 4,
    level,
    label: diagnosis,
    interpretation: `${diagnosisDesc}<br><br><strong>Conduite :</strong> ${conduite}`,
    details: [
      { label: "SA", value: `${sa}` },
      { label: "PFE", value: `${pfe} g` },
      { label: "P50 attendu (INTERGROWTH-21st)", value: `${p50} g` },
    ],
    sa,
    pfe,
    p50,
    percentile: perc,
    diagnosis,
    diagnosisDesc,
    conduite,
    urgence,
    dopSummary,
    growthBars,
    pfeMarkerPct,
  };
}
