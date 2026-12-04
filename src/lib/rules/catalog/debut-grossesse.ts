/**
 * Lot « début de grossesse » : grossesse de localisation indéterminée (NICE NG126, 1.8.7 à 1.8.9), à partir de la
 * variation de l'hCG entre deux dosages à 48 h (fait dérivé `hcg_change_48h`, voir facts.ts).
 *
 * Statut d'écriture : UNDER_REVIEW. Lot validé (sources, sévérités, intervalle de 2 jours, valeurs limites) puis activé
 * par le relecteur clinique le 04/12/2026 : décisions dans `governance-decisions.ts`.
 */
import type { Condition, Rule, RuleReference } from "../types";

const NG126 = {
  organisation: "NICE",
  document: "Ectopic pregnancy and miscarriage: diagnosis and initial management (NICE guideline NG126)",
  publicationDate: "2026-06-17",
  guidelineVersion: "NG126, publiée le 17 April 2019, dernière mise à jour le 17 June 2026",
};
const DECLARATIF = "Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider)";
const ref = (r: Omit<RuleReference, "lastVerified" | keyof typeof NG126>): RuleReference => ({ ...NG126, ...r, lastVerified: "2026-12-04" });

const PUL: Condition = {
  all: [
    { fact: "pregnancy", status: ["confirmed", "suspected"] },
    { fact: "pregnancy_unknown_location", op: "==", value: true },
  ],
};
const base = { domain: "obstetrique" as const, subdomain: "début de grossesse", topic: "grossesse_localisation_indeterminee", requiredFacts: ["pregnancy", "pregnancy_unknown_location", "hcg_change_48h"], optionalFacts: ["hcg"], applicability: PUL, authoredStatus: "UNDER_REVIEW" as const, effectiveDate: "2026-12-04", lastReviewDate: "2026-12-04", dependsOn: [] };
const LIMITES_COMMUNES = [
  "Intervalle de 48 h approché par 2 jours entre les dates d'examen (l'heure des prélèvements n'est pas recueillie) ; tout autre intervalle n'est pas interprété.",
  "Le diagnostic de grossesse de localisation indéterminée est posé par le médecin (donnée saisie au poste) ; la règle ne le déduit pas.",
  "Variation exactement égale à +63 % ou -50 % : non couverte par les trois recommandations, signalée comme anomalie de données.",
];

export const DEBUT_GROSSESSE_RULES: Rule[] = [
  {
    ...base,
    id: "EP-PUL-001",
    version: "1.0.0",
    name: "hCG en hausse de plus de 63 % à 48 h",
    objective: "Orienter la suite de la prise en charge d'une grossesse de localisation indéterminée dont l'hCG augmente de plus de 63 % à 48 h.",
    description: "NICE NG126 1.8.7 : grossesse intra-utérine évolutive probable (grossesse extra-utérine non exclue) ; échographie endovaginale 7 à 14 jours plus tard.",
    trigger: { fact: "hcg_change_48h", op: ">", threshold: "hcg.rise.pul" },
    thresholds: ["hcg.rise.pul"],
    exceptions: ["Intervalle entre les dosages différent de 48 h : variation non calculée, règle indéterminée."],
    output: {
      title: "hCG en hausse de plus de 63 % à 48 h (localisation indéterminée)",
      recommendation: "Informer d'une grossesse intra-utérine évolutive probable, la grossesse extra-utérine n'étant pas exclue ; proposer une échographie endovaginale 7 à 14 jours plus tard, plus tôt à envisager si hCG ≥ 1 500 UI/L ; sans grossesse intra-utérine viable confirmée, avis immédiat d'un gynécologue senior (NICE NG126 1.8.7).",
      action: "investigation",
    },
    severity: "MODERATE",
    priority: 55,
    urgency: "prompt",
    references: [ref({ ragId: "NICE-NG126-2026-1.8.7", recommendationNumber: "1.8.7", strength: "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider »", evidenceLevel: null, quote: "For a woman with an increase in serum hCG levels greater than 63% after 48 hours" })],
    tests: [
      { name: "+80 %", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: 80 } }, expect: "triggered" },
      { name: "+63 % (limite non couverte)", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: 63 } }, expect: "not_triggered" },
      { name: "variation inconnue", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true } }, expect: "indeterminate" },
      { name: "localisation connue", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: false }, hcg_change_48h: { value: 80 } }, expect: "not_applicable" },
    ],
    limitations: LIMITES_COMMUNES,
    requiresPhysicianConfirmation: true,
  },
  {
    ...base,
    id: "EP-PUL-002",
    version: "1.0.0",
    name: "hCG en baisse de plus de 50 % à 48 h",
    objective: "Orienter la suite d'une grossesse de localisation indéterminée dont l'hCG baisse de plus de 50 % à 48 h.",
    description: "NICE NG126 1.8.8 : grossesse peu susceptible d'évoluer (non confirmé) ; test urinaire 14 jours après le second dosage.",
    trigger: { fact: "hcg_change_48h", op: "<", threshold: "hcg.fall.pul" },
    thresholds: ["hcg.fall.pul"],
    exceptions: ["Intervalle entre les dosages différent de 48 h : variation non calculée, règle indéterminée."],
    output: {
      title: "hCG en baisse de plus de 50 % à 48 h (localisation indéterminée)",
      recommendation: "Informer que la grossesse est peu susceptible d'évoluer (non confirmé) ; informations sur le soutien ; test urinaire de grossesse 14 jours après le second dosage : négatif, rien d'autre ; positif, revoir en consultation de début de grossesse dans les 24 h (NICE NG126 1.8.8).",
      action: "routine_followup",
    },
    severity: "LOW",
    priority: 30,
    urgency: "routine",
    references: [ref({ ragId: "NICE-NG126-2026-1.8.8", recommendationNumber: "1.8.8", strength: DECLARATIF, evidenceLevel: null, quote: "For a woman with a decrease in serum hCG levels greater than 50% after 48 hours" })],
    tests: [
      { name: "-60 %", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: -60 } }, expect: "triggered" },
      { name: "-50 % (limite non couverte)", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: -50 } }, expect: "not_triggered" },
      { name: "variation inconnue", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true } }, expect: "indeterminate" },
    ],
    limitations: LIMITES_COMMUNES,
    requiresPhysicianConfirmation: true,
  },
  {
    ...base,
    id: "EP-PUL-003",
    version: "1.0.0",
    name: "hCG : baisse de moins de 50 % ou hausse de moins de 63 % à 48 h",
    objective: "Repérer une évolution de l'hCG qui impose une réévaluation clinique dans les 24 h.",
    description: "NICE NG126 1.8.9 : baisse < 50 % ou hausse < 63 % → réévaluation clinique en consultation de début de grossesse dans les 24 h.",
    trigger: { all: [{ fact: "hcg_change_48h", op: ">", threshold: "hcg.fall.lt50" }, { fact: "hcg_change_48h", op: "<", threshold: "hcg.rise.lt63" }] },
    thresholds: ["hcg.fall.lt50", "hcg.rise.lt63"],
    exceptions: ["Intervalle entre les dosages différent de 48 h : variation non calculée, règle indéterminée."],
    output: {
      title: "hCG à 48 h : ni hausse > 63 %, ni baisse > 50 %",
      recommendation: "Adresser pour une réévaluation clinique en consultation de début de grossesse dans les 24 h (NICE NG126 1.8.9).",
      action: "diagnosis_review",
    },
    severity: "HIGH",
    priority: 75,
    urgency: "urgent",
    references: [ref({ ragId: "NICE-NG126-2026-1.8.9", recommendationNumber: "1.8.9", strength: DECLARATIF, evidenceLevel: null, quote: "For a woman with a decrease in serum hCG levels less than 50%, or an increase less than 63%, refer her for clinical review in the early pregnancy assessment service within 24 hours." })],
    tests: [
      { name: "+20 %", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: 20 } }, expect: "triggered" },
      { name: "-30 %", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: -30 } }, expect: "triggered" },
      { name: "+70 %", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true }, hcg_change_48h: { value: 70 } }, expect: "not_triggered" },
      { name: "variation inconnue", facts: { pregnancy: { value: true }, pregnancy_unknown_location: { value: true } }, expect: "indeterminate" },
      { name: "localisation non renseignée, +20 % : population à confirmer", facts: { pregnancy: { value: true }, hcg_change_48h: { value: 20 } }, expect: "indeterminate" },
    ],
    limitations: LIMITES_COMMUNES,
    requiresPhysicianConfirmation: true,
  },
];
