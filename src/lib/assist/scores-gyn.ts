import { insufficient, scoreOut } from "./helpers";
import type { AssistProfile, RiskLevel } from "./types";
import { DOMAIN, RISK } from "./types";
import { categorieOrads } from "@/lib/workflow/orads";
import { IOTA_ADNEX_URL } from "@/lib/scores/adnex";
import { ROMA_THRESHOLDS, type RomaAssay } from "@/lib/scores/roma";

export function scoreROMA(p: AssistProfile) {
  if (!p.ca125 || !p.he4) return null;
  if (p.ca125 <= 0 || p.he4 <= 0 || !Number.isFinite(p.ca125) || !Number.isFinite(p.he4)) return insufficient("ROMA", DOMAIN.GYN, ["ca125", "he4"]);
  if (p.is_postmenopause == null) return insufficient("ROMA", DOMAIN.GYN, ["is_postmenopause"]);
  // Seuils selon la technique de dosage (décision du médecin du 29/11/2026) : même table que le calculateur ;
  // sans technique renseignée, aucun seuil n'est choisi à la place du médecin.
  const assay = p.roma_assay && p.roma_assay in ROMA_THRESHOLDS ? (p.roma_assay as RomaAssay) : null;
  if (!assay) return insufficient("ROMA", DOMAIN.GYN, ["roma_assay"]);
  const post = p.is_postmenopause;
  const pi = post
    ? -8.09 + 1.04 * Math.log(p.he4) + 0.732 * Math.log(p.ca125)
    : -12.0 + 2.38 * Math.log(p.he4) + 0.0626 * Math.log(p.ca125);
  const roma = (Math.exp(pi) / (1 + Math.exp(pi))) * 100;
  const tech = ROMA_THRESHOLDS[assay];
  const thr = post ? tech.post : tech.pre;
  const mnm = post ? "post" : "pré";
  if (roma >= thr)
    return scoreOut(
      "ROMA",
      DOMAIN.GYN,
      `${roma.toFixed(1)}%`,
      RISK.HIGH,
      `🔴 ROMA ÉLEVÉ ${roma.toFixed(1)}% ≥ seuil ${thr}% (${mnm}-ménopause, ${tech.label})`,
      "high",
      ["🔴 RCP oncologique dans les 2 semaines", "IRM pelvienne si non faite"],
      [],
      { roma: +roma.toFixed(2), threshold: thr, assay },
    );
  return scoreOut(
    "ROMA",
    DOMAIN.GYN,
    `${roma.toFixed(1)}%`,
    RISK.LOW,
    `✅ ROMA faible ${roma.toFixed(1)}% < ${thr}% (${mnm}-ménopause, ${tech.label})`,
    "high",
    ["Suivi échographique 3 mois"],
    [],
    { roma: +roma.toFixed(2), threshold: thr, assay },
  );
}

/**
 * ADNEX : aucun calcul local (décision du médecin du 29/11/2026). L'équation binaire du prototype, qui n'était pas le modèle
 * IOTA, est retirée ; Assist rappelle les données disponibles et renvoie au calculateur officiel, comme pour la FMF.
 */
export function scoreADNEX(p: AssistProfile) {
  if (!p.cyst_max_diameter_mm) return null;
  const missing = (["age", "ca125", "cyst_solid_pct", "cyst_papillary_projections", "cyst_acoustic_shadows", "cyst_ascites", "oncology_center"] as const).filter((f) => p[f] == null);
  return scoreOut("ADNEX_IOTA", DOMAIN.GYN, null, RISK.UNKNOWN,
    "ADNEX non calculé localement : utiliser le calculateur officiel IOTA", "low",
    ["Reporter les données échographiques et le CA-125 dans le calculateur officiel IOTA ADNEX"], [...missing],
    { validation_status: "unavailable", source_url: IOTA_ADNEX_URL },
    "L'ancienne estimation locale n'était pas le modèle ADNEX publié (Van Calster, BMJ 2014) ; aucun pourcentage n'est déduit ici.");
}

export function scorePOPQ(p: AssistProfile) {
  if (!p.is_prolapse && p.popq_ba == null) return null;
  const REQ = [
    "popq_aa",
    "popq_ba",
    "popq_c",
    "popq_gh",
    "popq_pb",
    "popq_tvl",
    "popq_ap",
    "popq_bp",
    "popq_d",
  ] as const;
  const missing = REQ.filter((f) => p[f] == null);
  if (missing.length) return insufficient("POP_Q", DOMAIN.GYN, [...missing]);
  const tvl = p.popq_tvl!;
  const dis = Math.max(
    ...[p.popq_aa, p.popq_ba, p.popq_c, p.popq_ap, p.popq_bp].filter(
      (v): v is number => v != null,
    ),
  );
  let stage = 0;
  if (dis >= tvl - 2) stage = 4;
  else if (dis > 1) stage = 3;
  else if (dis >= -1) stage = 2;
  else if (dis > -tvl) stage = 1;
  const SD: Record<number, [RiskLevel, string, string[]]> = {
    0: [RISK.LOW, "Stade 0", ["Rééducation préventive"]],
    1: [RISK.LOW, "Stade I", ["Rééducation", "Surveillance annuelle"]],
    2: [
      RISK.INTERMEDIATE,
      "Stade II",
      ["Rééducation intensifiée", "Pessaire", "PFDI-20"],
    ],
    3: [
      RISK.HIGH,
      "Stade III",
      ["Pessaire correction", "Évaluation chirurgicale"],
    ],
    4: [
      RISK.CRITICAL,
      "Stade IV",
      ["Chirurgie quasi systématique", "Centre expert"],
    ],
  };
  const [risk, label, actions] = SD[stage];
  return scoreOut(
    "POP_Q",
    DOMAIN.GYN,
    `Stade ${stage}`,
    risk,
    `POP-Q ${label}`,
    "high",
    actions,
    [],
    { stage },
  );
}

export function scorePFDI20(p: AssistProfile) {
  const items = p.pfdi20_items;
  if (!items || !Array.isArray(items)) return null;
  if (items.length !== 20)
    return scoreOut(
      "PFDI_20_Scorer",
      DOMAIN.GYN,
      null,
      RISK.UNKNOWN,
      `PFDI-20: ${items.length} items fournis, 20 requis`,
      "low",
      [],
      ["pfdi20_items"],
    );
  if (items.some((v) => v != null && (!Number.isInteger(v) || v < 0 || v > 4))) return insufficient("PFDI_20_Scorer", DOMAIN.GYN, ["pfdi20_items"]);
  const sub = (arr: number[]) => {
    const answered = arr.filter((v) => v != null);
    if (!answered.length) return 0;
    const mean = answered.reduce((a, b) => a + b, 0) / answered.length;
    return +(mean * 25).toFixed(1);
  };
  const popdi = sub(items.slice(0, 6));
  const cradi = sub(items.slice(6, 14));
  const udi = sub(items.slice(14, 20));
  const total = +(popdi + cradi + udi).toFixed(1);
  if (total >= 150)
    return scoreOut(
      "PFDI_20_Scorer",
      DOMAIN.GYN,
      `${total}/300`,
      RISK.HIGH,
      `🔴 PFDI-20 SÉVÈRE — ${total}/300`,
      "high",
      ["Chirurgie à programmer si échec pessaire"],
      [],
      { total },
    );
  if (total >= 75)
    return scoreOut(
      "PFDI_20_Scorer",
      DOMAIN.GYN,
      `${total}/300`,
      RISK.INTERMEDIATE,
      `⚠️ PFDI-20 Modéré — ${total}/300`,
      "high",
      ["Rééducation périnéale 20 séances"],
    );
  return scoreOut(
    "PFDI_20_Scorer",
    DOMAIN.GYN,
    `${total}/300`,
    RISK.LOW,
    `🟢 PFDI-20 léger-normal — ${total}/300`,
    "high",
    ["Rééducation périnéale 10 séances"],
  );
}

/**
 * O-RADS US (ACR 2020) : restitue la catégorie saisie par l'échographiste et son risque de malignité, tels que publiés.
 * Aucune conduite : la figure 2 (conduite par catégorie) n'est pas encore dans le RAG.
 */
export function scoreORADS(p: AssistProfile) {
  const c = categorieOrads(p.orads_category);
  if (!c) return null;
  const risk = c.code === "5" ? RISK.HIGH : c.code === "4" ? RISK.INTERMEDIATE : c.code === "0" ? RISK.UNKNOWN : RISK.LOW;
  return scoreOut("ORADS_US", DOMAIN.GYN, `O-RADS ${c.code}`, risk,
    `O-RADS ${c.code} : ${c.libelle}${c.risque ? `, risque de malignité ${c.risque}` : ""}${p.orads_date ? ` (écho du ${p.orads_date})` : ""}`, "high",
    [], [], { category: c.code }, "Catégorie attribuée par l'échographiste ; la conduite par catégorie n'est pas encore sourcée dans le référentiel.");
}
