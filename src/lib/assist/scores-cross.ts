import { SEUILS, atteint, type IdSeuil } from "@/lib/workflow/seuils";
import { FACTEURS_VTE, IMC_VTE, NOTES_VTE, NOTE_DOSES, SEUILS_VTE, VERSION_COTATION_VTE, doseHbpm, type FacteurVte } from "@/lib/workflow/cotation-vte";
import { Norm } from "./norm";
import { insufficient, scoreOut } from "./helpers";
import type { AssistProfile } from "./types";
import { DOMAIN, RISK } from "./types";

export function scoreBMI(p: AssistProfile) {
  if (!p.weight_kg || !p.height_cm) return null;
  const bmi = Norm.bmi(p.weight_kg, p.height_cm);
  if (bmi < 18.5)
    return scoreOut(
      "BMI_Classification",
      DOMAIN.CROSS,
      `${bmi}kg/m²`,
      RISK.INTERMEDIATE,
      `Sous-poids — IMC ${bmi}`,
      "high",
      ["Bilan nutritionnel"],
    );
  if (bmi < 25)
    return scoreOut(
      "BMI_Classification",
      DOMAIN.CROSS,
      `${bmi}kg/m²`,
      RISK.LOW,
      `Poids normal — IMC ${bmi}`,
      "high",
      ["Folates 0.4mg/j préconceptionnel"],
    );
  if (bmi < 30)
    return scoreOut(
      "BMI_Classification",
      DOMAIN.CROSS,
      `${bmi}kg/m²`,
      RISK.LOW,
      `Surpoids — IMC ${bmi}`,
      "high",
      ["Conseils diététiques"],
    );
  if (bmi < 35)
    return scoreOut(
      "BMI_Classification",
      DOMAIN.CROSS,
      `${bmi}kg/m²`,
      RISK.INTERMEDIATE,
      `Obésité Cl.I — IMC ${bmi}`,
      "high",
      ["Aspirine prophylactique 12 SA", "HGPO dès T1+24-28 SA"],
    );
  if (bmi < 40)
    return scoreOut(
      "BMI_Classification",
      DOMAIN.CROSS,
      `${bmi}kg/m²`,
      RISK.HIGH,
      `Obésité Cl.II — IMC ${bmi}`,
      "high",
      ["PEC multidisciplinaire"],
    );
  return scoreOut(
    "BMI_Classification",
    DOMAIN.CROSS,
    `${bmi}kg/m²`,
    RISK.HIGH,
    `Obésité morbide — IMC ${bmi}`,
    "high",
    ["PEC URGENTE multidisciplinaire"],
  );
}

export function scoreGDM(p: AssistProfile) {
  if (!p.is_pregnant) return null;
  // Seuils lus dans le registre sourcé (OMS 2013, recommandations 2 et 3) : mêmes valeurs qu'avant la refonte.
  const s = SEUILS;
  const criteria: string[] = [];
  const used: { id: string; valeur: number; unite: string }[] = [];
  const retenir = (id: IdSeuil) => used.push({ id, valeur: s[id].valeur, unite: s[id].unite });
  const overt = atteint("diabete_glycemie_jeun", p.ogtt_fasting);
  if (p.ogtt_fasting != null) {
    if (overt) {
      retenir("diabete_glycemie_jeun");
      criteria.push(`Glycémie jeûn ≥ ${s.diabete_glycemie_jeun.valeur} = DT2 manifeste`);
    } else if (atteint("dg_glycemie_jeun", p.ogtt_fasting)) {
      retenir("dg_glycemie_jeun");
      criteria.push(`Jeûn ${p.ogtt_fasting} ≥ ${s.dg_glycemie_jeun.valeur} mmol/L (IADPSG)`);
    }
  }
    if (atteint("dg_hgpo_1h", p.ogtt_1h)) {
      retenir("dg_hgpo_1h");
      criteria.push(`H1 ${p.ogtt_1h} ≥ ${s.dg_hgpo_1h.valeur.toFixed(1)}`);
    }
    if (atteint("dg_hgpo_2h", p.ogtt_2h)) {
      retenir("dg_hgpo_2h");
      criteria.push(`H2 ${p.ogtt_2h} ≥ ${s.dg_hgpo_2h.valeur}`);
    }
  // Dépistage ciblé : un seul facteur suffit (CNGOF-SFD 2010, comme le calendrier biologique `calendrier-bio.ts`) ;
  // évaluer les facteurs dès la 1re consultation (NICE NG201, 1.2.21), HGPO entre 24+0 et 28+0 SA s'il y en a (1.2.22).
  // L'antécédent d'enfant macrosome n'est pas encore recueilli par le dossier.
  const bmi = p.bmi_computed ?? p.bmi;
  const facteurs: [boolean | null, string][] = [
    [p.age == null ? null : p.age >= 35, `âge ${p.age} ans`],
    [bmi == null ? null : bmi >= 25, `IMC ${bmi}`],
    [p.previous_gdm ?? null, "antécédent de diabète gestationnel"],
    [p.family_diabetes ?? null, "diabète chez un apparenté du 1er degré"],
  ];
  const riskFactors = facteurs.filter(([v]) => v === true).map(([, l]) => l);
  const facteursInconnus = facteurs.some(([v]) => v == null);

  if (criteria.length)
    return scoreOut(
      "GDM_IADPSG",
      DOMAIN.CROSS,
      overt ? "Diabète manifeste à confirmer" : "DG=OUI",
      RISK.HIGH,
      `${overt ? "DIABÈTE MANIFESTE À CONFIRMER" : "DIABÈTE GESTATIONNEL"} — ${criteria.join("; ")}`,
      "high",
      [
        "Autosurveillance glycémique 4×/jour",
        "Consultation diabétologie+diéticien urgent",
      ],
      [],
      { seuils: used },
    );

  const missing = (["ogtt_fasting", "ogtt_1h", "ogtt_2h"] as const).filter((f) => p[f] == null);
  if (missing.length && riskFactors.length)
    return scoreOut(
      "GDM_IADPSG",
      DOMAIN.CROSS,
      "HGPO requise",
      RISK.INTERMEDIATE,
      `Facteur de risque de diabète gestationnel : ${riskFactors.join(", ")}. HGPO incomplète, aucune conclusion négative possible.`,
      "moderate",
      ["HGPO 75 g entre 24+0 et 28+0 SA (NICE NG201, 1.2.22)"],
      [...missing],
    );

  if (missing.length && facteursInconnus)
    return scoreOut(
      "GDM_IADPSG",
      DOMAIN.CROSS,
      "Non testé",
      RISK.UNKNOWN,
      "Facteurs de risque de diabète gestationnel à compléter (âge, IMC, antécédent de diabète gestationnel, diabète familial) ; HGPO non faite.",
      "low",
      ["Évaluer les facteurs de risque de diabète gestationnel (NICE NG201, 1.2.21)"],
      [
        ...(p.age == null ? ["age"] : []),
        ...(bmi == null ? ["bmi"] : []),
        ...(p.previous_gdm == null ? ["previous_gdm"] : []),
        ...(p.family_diabetes == null ? ["family_diabetes"] : []),
      ],
    );

  if (missing.length)
    return scoreOut(
      "GDM_IADPSG",
      DOMAIN.CROSS,
      "Non indiquée",
      RISK.UNKNOWN,
      "Aucun facteur de risque de diabète gestationnel : HGPO non indiquée en dépistage ciblé.",
      "moderate",
      [],
    );

  return scoreOut(
    "GDM_IADPSG",
    DOMAIN.CROSS,
    "DG=NON",
    RISK.LOW,
    "HGPO normale — Pas de diabète gestationnel",
    "high",
    ["Suivi standard"],
  );
}

/**
 * Risque thromboembolique veineux pendant la grossesse : annexe I amendée de la RCOG GTG 37a (position statement 2026).
 * Points, seuils et doses lus dans `@/lib/workflow/cotation-vte` (vérifiés contre le RAG). Les facteurs que le dossier
 * ne recueille pas encore sont listés : le score affiché est alors un minimum.
 */
export function scoreVTE(p: AssistProfile) {
  if (!p.is_pregnant) return null;
  const F = FACTEURS_VTE;
  const required = ["age", "bmi", "parity", "previous_vte", "thrombophilia_high", "thrombophilia_low", "sle", "antiphospholipid", "smoking", "multiple_pregnancy", "family_vte", "conception_method", "vte_varicose_veins", "vte_comorbidity", "hyperemesis", "current_ohss", "vte_current_infection", "vte_immobility", "vte_surgical"] as const;
  const missing: string[] = required.filter((f) => p[f] == null || p[f] === "");
  if (p.previous_vte && p.previous_vte_surgery_only == null) missing.push("previous_vte_surgery_only");
  const retenus: FacteurVte[] = [];
  const notes: string[] = [];
  const add = (f: FacteurVte, cond: unknown) => {
    if (cond) retenus.push(f);
  };

  if (p.previous_vte && p.previous_vte_surgery_only) retenus.push(F.atcd_mtev_chirurgie);
  else add(F.atcd_mtev, p.previous_vte);
  if (p.previous_vte && p.previous_vte_surgery_only == null)
    notes.push("Antécédent de MTEV coté 4 : coter 3 s'il s'agit d'un épisode unique provoqué par une chirurgie majeure (circonstances non renseignées).");
  add(F.thrombophilie_haut_risque, p.thrombophilia_high);
  // La comorbidité saisie fait foi (elle inclut le lupus actif) ; à défaut, un lupus connu est coté, avec une réserve.
  if (p.vte_comorbidity != null) add(F.comorbidite, p.vte_comorbidity);
  else {
    add(F.comorbidite, p.sle);
    if (p.sle) notes.push("Lupus coté comme comorbidité : la source vise un lupus actif (comorbidités non renseignées).");
  }
  // Anticorps antiphospholipides sans antécédent de MTEV : thrombophilie à bas risque (GTG 37a 2015) ; jamais cotés deux fois.
  const basRisque = !p.thrombophilia_high && (p.thrombophilia_low || (p.antiphospholipid && !p.previous_vte));
  add(F.thrombophilie_bas_risque, basRisque);
  if (p.antiphospholipid && p.previous_vte) notes.push("MTEV et anticorps antiphospholipides : la GTG 37a prévoit une HBPM à dose plus élevée, avis spécialisé.");
  add(F.atcd_familial, p.family_vte);
  if (p.family_vte) notes.push("Antécédent familial de thrombose coté 1 : la source vise une MTEV non provoquée ou liée aux estrogènes chez un apparenté du 1er degré.");
  if (basRisque && p.family_vte) notes.push(NOTES_VTE.thrombophilie_bas_risque_familial);
  add(F.age, p.age != null && p.age > 35);
  const bmi = p.bmi_computed ?? p.bmi;
  if (bmi != null) {
    if (bmi >= IMC_VTE.classe3) {
      retenus.push(F.imc_50);
      notes.push(NOTES_VTE.imc50);
    } else if (bmi >= IMC_VTE.classe2) retenus.push(F.imc_40_49);
    else if (bmi >= IMC_VTE.classe1) retenus.push(F.imc_30_39);
  }
  add(F.parite, p.parity != null && p.parity >= 3);
  add(F.tabac, p.smoking);
  add(F.grossesse_multiple, p.multiple_pregnancy);
  add(F.amp, typeof p.conception_method === "string" && /fiv|icsi/i.test(p.conception_method));
  add(F.varices, p.vte_varicose_veins);
  add(F.chirurgie, p.vte_surgical);
  add(F.hyperemese, p.hyperemesis);
  add(F.sho, p.current_ohss);
  add(F.infection, p.vte_current_infection);
  add(F.immobilisation, p.vte_immobility);
  if (retenus.some((f) => f.groupe === "transitoire")) notes.push(NOTES_VTE.transitoire);
  if (p.hyperemesis || p.vte_immobility) notes.push(NOTES_VTE.hospitalisation);

  const score = retenus.reduce((n, f) => n + f.points, 0);
  const factors = retenus.map((f) => `${f.libelle} (${f.scoreImprime})`);
  const nonRecueillis = [F.preeclampsie.libelle];
  const dose = doseHbpm(p.weight_kg);
  const doseAction = dose
    ? `Dose prophylactique (RCOG, tableau 1, poids ${dose.libelle}) : énoxaparine ${dose.enoxaparine}, daltéparine ${dose.dalteparine}, tinzaparine ${dose.tinzaparine}${[dose.enoxaparine, dose.dalteparine, dose.tinzaparine].some((x) => x.includes("*")) ? ` (${NOTE_DOSES})` : ""}`
    : "Dose d'HBPM selon le poids (RCOG, tableau 1) : poids non renseigné";
  const meta = {
    score,
    factors,
    facteurs_non_recueillis: nonRecueillis,
    notes,
    cotation: VERSION_COTATION_VTE,
    seuils: [SEUILS_VTE.antenatal_t1.valeur, SEUILS_VTE.antenatal_28.valeur],
  };
  const limite = `Score minimal : non recueilli dans le dossier : ${nonRecueillis.join(", ").toLowerCase()}. Le score postnatal (seuil ≥ ${SEUILS_VTE.postnatal.valeur}) sera calculé après la saisie de l'accouchement. ${NOTES_VTE.saignement}`;

  // Après l'accouchement : score postnatal (facteurs préexistants et transitoires, plus ceux de l'accouchement), seuil ≥ 2.
  if (p.postnatal_vte_factors) {
    const post = retenus.filter((f) => f.phase !== "antenatal").concat(p.postnatal_vte_factors.map((id) => F[id]).filter(Boolean));
    const scorePost = post.reduce((n, f) => n + f.points, 0);
    const metaPost = { ...meta, score: scorePost, factors: post.map((f) => `${f.libelle} (${f.scoreImprime})`), phase: "postnatal", seuils: [SEUILS_VTE.postnatal.valeur] };
    const limitePost = `${NOTES_VTE.saignement}`;
    if (scorePost >= SEUILS_VTE.postnatal.valeur)
      return scoreOut("VTE_RCOG", DOMAIN.CROSS, `Score postnatal ${scorePost}`, RISK.HIGH,
        `Risque thromboembolique postnatal : score ${scorePost} ≥ ${SEUILS_VTE.postnatal.valeur} → envisager une thromboprophylaxie d'au moins 10 jours`, "high",
        [SEUILS_VTE.postnatal.libelle, doseAction], [...missing], metaPost, limitePost);
    return scoreOut("VTE_RCOG", DOMAIN.CROSS, `Score postnatal ${scorePost}`, RISK.LOW,
      `Risque thromboembolique postnatal : score ${scorePost} < ${SEUILS_VTE.postnatal.valeur}`, "high",
      ["En cas de réhospitalisation pendant le post-partum : envisager une thromboprophylaxie"], [...missing], metaPost, limitePost);
  }

  if (score >= SEUILS_VTE.antenatal_t1.valeur)
    return scoreOut("VTE_RCOG", DOMAIN.CROSS, `Score ${score}`, RISK.HIGH,
      `Risque thromboembolique : score ${score} ≥ ${SEUILS_VTE.antenatal_t1.valeur} → envisager une thromboprophylaxie dès le 1er trimestre`, "high",
      [SEUILS_VTE.antenatal_t1.libelle, doseAction], [...missing], meta, limite);
  if (score === SEUILS_VTE.antenatal_28.valeur)
    return scoreOut("VTE_RCOG", DOMAIN.CROSS, `Score ${score}`, RISK.INTERMEDIATE,
      `Risque thromboembolique : score ${score} → envisager une thromboprophylaxie à partir de 28 SA`, "high",
      [SEUILS_VTE.antenatal_28.libelle, doseAction], [...missing], meta, limite);
  if (missing.length) return insufficient("VTE_RCOG", DOMAIN.CROSS, [...missing]);
  return scoreOut("VTE_RCOG", DOMAIN.CROSS, `Score ${score}`, RISK.LOW,
    `Risque thromboembolique : score ${score} < ${SEUILS_VTE.antenatal_28.valeur}, pas de seuil antenatal atteint`, "high",
    ["En cas d'hospitalisation antenatale : envisager une thromboprophylaxie", "Réévaluer le score à chaque nouveau facteur et après l'accouchement"],
    [], meta, limite);
}
