import type { ScoreResult } from "./types";

/**
 * Aide à l'orientation d'une grossesse extra-utérine tubaire : NICE NG126 (2026), aligné le 30/11/2026 sur décision du
 * médecin. Chaque sortie cite sa recommandation : 1.4.1 (instabilité), 1.7.5 et 1.15.1 (grossesse intra-utérine),
 * 1.8.5 à 1.8.9 (localisation indéterminée), 1.14.1 à 1.14.3 (expectative), 1.15.1 à 1.15.4 (méthotrexate, chirurgie).
 * La posologie du méthotrexate n'est pas dans le RAG : elle est affichée comme non sourcée.
 */

/** "" = non renseigné : aucune orientation sans l'état hémodynamique (audit du 03/12/2026). */
export type GeuHemody = "" | "stable" | "instable" | "choc";
export type GeuSiu = "non_visible" | "visible";
export type GeuMasse = "non_visible" | "visible";
export type GeuDouleur = "aucune" | "non_significative" | "significative";

export interface GEUInput {
  bhcg: number;
  bhcgJ2: number;
  siu: GeuSiu;
  masse: GeuMasse;
  diamMm: number;
  cardiacActivity: boolean;
  hemody: GeuHemody;
  /** Douleur : NICE distingue « pain free » (expectative) et « no significant pain » (méthotrexate). */
  douleur: GeuDouleur;
  /** La patiente peut revenir pour le suivi (exigé par l'expectative et le méthotrexate). Non coché par défaut. */
  suiviPossible: boolean;
  bodySurface: number;
}

export const GEU_DEFAULT: GEUInput = {
  bhcg: 0,
  bhcgJ2: 0,
  siu: "non_visible",
  masse: "non_visible",
  diamMm: 0,
  cardiacActivity: false,
  hemody: "",
  douleur: "aucune",
  suiviPossible: false,
  bodySurface: 1.7,
};

/** Seuils de NICE NG126 (configuration, vérifiés contre le RAG par les tests). */
export const GEU_NICE = { masseMm: 35, hcgExpectative: 1000, hcgExpectativeEnvisagee: 1500, hcgMtx: 1500, hcgChirurgie: 5000, hausse48h: 63, baisse48h: 50 } as const;

const fr = (n: number) => n.toLocaleString("fr-FR");

export function calcGEU(input: GEUInput): ScoreResult | null {
  const { bhcg, bhcgJ2, hemody } = input;
  if (!hemody) return null;
  const bhcgDetail = bhcg > 0 ? [{ label: "βhCG J0", value: `${bhcg} UI/L` }] : undefined;

  if (hemody === "instable" || hemody === "choc") {
    return {
      value: "Urgence",
      raw: 0,
      max: 1,
      level: "critical",
      label: "Instabilité hémodynamique",
      interpretation: "Patiente instable, ou inquiétude importante sur la douleur ou le saignement : orientation directe vers les urgences (NICE NG126, 1.4.1).",
      details: bhcgDetail,
    };
  }

  if (input.siu === "visible") {
    return {
      value: "GIU visible",
      raw: 0,
      max: 1,
      level: "medium",
      label: "Grossesse intra-utérine visible",
      interpretation:
        "Le méthotrexate n'est proposé qu'en l'absence de grossesse intra-utérine confirmée à l'échographie (NICE NG126, 1.15.1). Examiner aussi les annexes à la recherche d'une grossesse hétérotopique (1.7.5).",
      details: bhcgDetail,
    };
  }

  if (!bhcg || bhcg <= 0) return null;

  const variation = bhcgJ2 > 0 ? Math.round(((bhcgJ2 - bhcg) / bhcg) * 100) : null;

  if (input.masse !== "visible") {
    const base = {
      value: "GLI",
      raw: bhcg,
      max: GEU_NICE.hcgChirurgie,
      level: "medium" as const,
      label: "Grossesse de localisation indéterminée",
      details: bhcgDetail,
    };
    if (variation === null) {
      return {
        ...base,
        interpretation: `Ni sac intra-utérin ni masse annexielle (βhCG ${fr(bhcg)} UI/L) : une GEU reste possible tant que la localisation n'est pas établie (NICE NG126, 1.8.1). Deux dosages de βhCG aussi près que possible de 48 h d'intervalle, jamais avant (1.8.5) ; privilégier la clinique sur la βhCG (1.8.3).`,
      };
    }
    const signe = `${variation > 0 ? "+" : ""}${variation} % en 48 h`;
    if (variation > GEU_NICE.hausse48h) {
      return {
        ...base,
        interpretation: `βhCG ${signe} (hausse > ${GEU_NICE.hausse48h} %) : grossesse intra-utérine évolutive probable, GEU non exclue. Échographie endovaginale entre 7 et 14 jours, plus tôt à envisager si βhCG ≥ ${fr(GEU_NICE.hcgMtx)} UI/L ; sans grossesse intra-utérine viable, avis immédiat d'un gynécologue senior (NICE NG126, 1.8.7).`,
      };
    }
    if (variation < -GEU_NICE.baisse48h) {
      return {
        ...base,
        interpretation: `βhCG ${signe} (baisse > ${GEU_NICE.baisse48h} %) : grossesse peu susceptible de se poursuivre, sans certitude. Test urinaire 14 jours après le second dosage : négatif, rien de plus ; positif, revoir sous 24 h (NICE NG126, 1.8.8).`,
      };
    }
    return {
      ...base,
      level: "high",
      interpretation: `βhCG ${signe} (baisse < ${GEU_NICE.baisse48h} % ou hausse < ${GEU_NICE.hausse48h} %) : avis clinique dans l'unité de début de grossesse sous 24 h (NICE NG126, 1.8.9).`,
    };
  }

  const chirurgie: string[] = [];
  if (input.douleur === "significative") chirurgie.push("douleur significative");
  if (input.diamMm >= GEU_NICE.masseMm) chirurgie.push(`masse de ${input.diamMm} mm (≥ ${GEU_NICE.masseMm} mm)`);
  if (input.cardiacActivity) chirurgie.push("activité cardiaque visible");
  if (bhcg >= GEU_NICE.hcgChirurgie) chirurgie.push(`βhCG ${fr(bhcg)} UI/L (≥ ${fr(GEU_NICE.hcgChirurgie)})`);
  if (!input.suiviPossible) chirurgie.push("suivi impossible ou non confirmé");

  if (chirurgie.length) {
    return {
      value: "Chirurgie",
      raw: chirurgie.length,
      max: 5,
      level: "high",
      label: "Chirurgie en première intention",
      interpretation: `Chirurgie proposée en première intention : ${chirurgie.join(" ; ")} (NICE NG126, 1.15.2).`,
      details: bhcgDetail,
    };
  }

  const dose = Math.round(50 * input.bodySurface);
  const mtx = `Méthotrexate : dosages de βhCG à J4 et J7, puis chaque semaine jusqu'à négativation ; réévaluer si plateau ou hausse (NICE NG126, 1.15.4). Posologie non sourcée dans le RAG (usage : 50 mg/m², soit ${dose} mg pour ${input.bodySurface} m²).`;
  const expectative = `Expectative : βhCG à J2, J4 et J7 ; baisse d'au moins 15 % à chaque fois, puis chaque semaine jusqu'à < 20 UI/L ; sinon avis senior (NICE NG126, 1.14.3).`;

  if (bhcg >= GEU_NICE.hcgMtx) {
    return {
      value: "MTX ou chirurgie",
      raw: bhcg,
      max: GEU_NICE.hcgChirurgie,
      level: "medium",
      label: "Choix : méthotrexate ou chirurgie",
      interpretation: `βhCG de ${fr(GEU_NICE.hcgMtx)} à moins de ${fr(GEU_NICE.hcgChirurgie)} UI/L, sans douleur significative, masse < ${GEU_NICE.masseMm} mm sans activité cardiaque, suivi possible : proposer le choix entre méthotrexate et chirurgie (NICE NG126, 1.15.3).<br>${mtx}`,
      details: bhcgDetail,
    };
  }

  const sansDouleur = input.douleur === "aucune";
  const optionExpectative =
    sansDouleur && bhcg <= GEU_NICE.hcgExpectative
      ? `Expectative proposée comme option (βhCG ≤ ${fr(GEU_NICE.hcgExpectative)} UI/L, patiente stable et sans douleur ; 1.14.1).`
      : sansDouleur
        ? `Expectative à envisager comme option (βhCG entre ${fr(GEU_NICE.hcgExpectative)} et ${fr(GEU_NICE.hcgExpectativeEnvisagee)} UI/L, patiente stable et sans douleur ; 1.14.2).`
        : "Expectative non proposée : elle suppose une patiente sans douleur (1.14.1).";
  return {
    value: "MTX proposé",
    raw: bhcg,
    max: GEU_NICE.hcgChirurgie,
    level: "medium",
    label: "Méthotrexate proposé",
    interpretation: `βhCG < ${fr(GEU_NICE.hcgMtx)} UI/L, sans douleur significative, masse < ${GEU_NICE.masseMm} mm sans activité cardiaque, pas de grossesse intra-utérine, suivi possible : méthotrexate proposé ; chirurgie si le méthotrexate n'est pas accepté (NICE NG126, 1.15.1). ${optionExpectative}<br>${mtx}${sansDouleur ? `<br>${expectative}` : ""}`,
    details: bhcgDetail,
  };
}
