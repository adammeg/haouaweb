/**
 * Classifications FIGO (col, endomètre, ovaire).
 * Port fidèle de v50 `FIGO_DATA` + `renderFIGO` (lignes 22264–22346),
 * en pur TypeScript (le rendu est délégué au composant React).
 */

export type FigoType = "col" | "endo" | "ovaire";

export interface FigoStageInfo {
  desc: string;
  /** Survie à 5 ans : retirée le 04/12/2026 (aucune source) ; à renseigner seulement avec une source du RAG. */
  surv5?: string;
  pec: string;
}

export const FIGO_DATA: Record<FigoType, Record<string, FigoStageInfo>> = {
  col: {
    IA1: {
      desc: "Invasion stromale en profondeur < 3 mm",
      pec: "Conisation ± lymphadénectomie sentinelle",
    },
    IA2: {
      desc: "Invasion stromale en profondeur ≥ 3 mm et < 5 mm",
      pec: "Trachélectomie ou hystérectomie simple + sentinelle",
    },
    IB1: {
      desc: "Invasion ≥ 5 mm, tumeur < 2 cm, limitée au col",
      pec: "Chirurgie radicale ou radio-chimiothérapie",
    },
    IB2: {
      desc: "Tumeur ≥ 2 cm et < 4 cm, limitée au col",
      pec: "Radio-chimiothérapie concomitante ou chirurgie",
    },
    IB3: {
      desc: "Tumeur ≥ 4 cm, limitée au col",
      pec: "Radio-chimiothérapie concomitante (cisplatine)",
    },
    IIA1: {
      desc: "Extension aux deux tiers supérieurs du vagin, sans paramètre, tumeur < 4 cm",
      pec: "Chirurgie ou radio-chimiothérapie",
    },
    IIA2: {
      desc: "Extension aux deux tiers supérieurs du vagin, sans paramètre, tumeur ≥ 4 cm",
      pec: "Radio-chimiothérapie concomitante",
    },
    IIB: {
      desc: "Extension paramétriale sans atteinte paroi",
      pec: "Radio-chimiothérapie concomitante",
    },
    IIIA: {
      desc: "Extension au tiers inférieur du vagin",
      pec: "Radio-chimiothérapie + curiethérapie",
    },
    IIIB: {
      desc: "Extension à la paroi pelvienne et/ou hydronéphrose",
      pec: "Radio-chimiothérapie + curiethérapie",
    },
    IIIC1: {
      desc: "Métastases ganglionnaires pelviennes",
      pec: "Radio-chimiothérapie étendue",
    },
    IIIC2: {
      desc: "Métastases ganglionnaires para-aortiques",
      pec: "Radiothérapie étendue + chimiothérapie",
    },
    IVA: {
      desc: "Envahissement vessie ou rectum",
      pec: "Radio-chimiothérapie concomitante à visée curative ; exentération pelvienne dans des cas sélectionnés. RCP.",
    },
    IVB: {
      desc: "Métastases à distance",
      pec: "Chimiothérapie palliative (cisplatine + paclitaxel ± bévacizumab)",
    },
  },
  // FIGO 2023 (Berek et al.). Types « non agressifs » : endométrioïde de bas grade (grades 1–2).
  // Types « agressifs » : endométrioïde de grade 3, séreux, à cellules claires, carcinosarcome, indifférencié, mixte.
  endo: {
    IA1: {
      desc: "Type non agressif limité à un polype endométrial ou confiné à l'endomètre",
      pec: "Chirurgie : hystérectomie totale avec annexectomie bilatérale et évaluation ganglionnaire selon le risque. Traitement adjuvant selon le groupe de risque (ESGO/ESTRO/ESP).",
    },
    IA2: {
      desc: "Type non agressif envahissant moins de 50 % du myomètre, sans emboles lymphovasculaires ou avec emboles focaux",
      pec: "Chirurgie avec évaluation ganglionnaire (ganglion sentinelle). Traitement adjuvant selon le groupe de risque.",
    },
    IA3: {
      desc: "Carcinome endométrioïde de bas grade limité à l'utérus et à l'ovaire (atteinte ovarienne synchrone de bon pronostic, sous conditions strictes)",
      pec: "Chirurgie ; pas de traitement adjuvant si tous les critères de bon pronostic sont réunis. Décision en RCP.",
    },
    IB: {
      desc: "Type non agressif envahissant 50 % ou plus du myomètre, sans emboles lymphovasculaires ou avec emboles focaux",
      pec: "Chirurgie avec évaluation ganglionnaire. Traitement adjuvant (curiethérapie ou radiothérapie) selon le groupe de risque.",
    },
    IC: {
      desc: "Type agressif limité à un polype ou confiné à l'endomètre",
      pec: "Chirurgie avec stadification complète. Traitement adjuvant à discuter en RCP.",
    },
    IIA: {
      desc: "Type non agressif avec invasion du stroma cervical",
      pec: "Chirurgie avec évaluation ganglionnaire. Radiothérapie adjuvante selon le groupe de risque.",
    },
    IIB: {
      desc: "Type non agressif avec emboles lymphovasculaires substantiels",
      pec: "Chirurgie avec évaluation ganglionnaire. Traitement adjuvant selon le groupe de risque.",
    },
    IIC: {
      desc: "Type agressif avec atteinte myométriale, quelle qu'en soit la profondeur",
      pec: "Chirurgie avec stadification complète. Traitement adjuvant (chimiothérapie ± radiothérapie) en RCP.",
    },
    "IAm POLEmut": {
      desc: "Stades I–II avec mutation pathogène de POLE (classification moléculaire FIGO 2023) : reclassé IAm POLEmut, quel que soit le type histologique ou l'invasion",
      pec: "Pronostic très favorable ; désescalade du traitement adjuvant à discuter en RCP.",
    },
    "IICm p53abn": {
      desc: "Stades I–II avec p53 anormale (classification moléculaire FIGO 2023) et invasion myométriale : reclassé IICm p53abn",
      pec: "Pronostic défavorable ; traitement adjuvant (chimiothérapie ± radiothérapie) en RCP.",
    },
    IIIA1: {
      desc: "Extension à l'ovaire ou à la trompe (hors critères du stade IA3)",
      pec: "Chirurgie puis traitement adjuvant systémique ± radiothérapie, en RCP.",
    },
    IIIA2: {
      desc: "Atteinte de la sous-séreuse ou de la séreuse utérine",
      pec: "Chirurgie puis traitement adjuvant systémique ± radiothérapie, en RCP.",
    },
    IIIB1: {
      desc: "Métastase ou extension directe au vagin et/ou aux paramètres",
      pec: "Stratégie multimodale (chirurgie si résection complète possible, radiothérapie, traitement systémique), en RCP.",
    },
    IIIB2: {
      desc: "Métastase au péritoine pelvien",
      pec: "Stratégie multimodale, en RCP.",
    },
    IIIC1: {
      desc: "Métastases ganglionnaires pelviennes (IIIC1i micrométastase, IIIC1ii macrométastase)",
      pec: "Chirurgie puis traitement adjuvant systémique et radiothérapie, en RCP.",
    },
    IIIC2: {
      desc: "Métastases ganglionnaires para-aortiques jusqu'aux vaisseaux rénaux, avec ou sans atteinte pelvienne (IIIC2i micrométastase, IIIC2ii macrométastase)",
      pec: "Chirurgie puis traitement adjuvant systémique et radiothérapie étendue, en RCP.",
    },
    IVA: {
      desc: "Invasion de la muqueuse vésicale et/ou intestinale",
      pec: "Traitement systémique ± radiothérapie ; chirurgie dans des cas sélectionnés. RCP.",
    },
    IVB: {
      desc: "Métastases péritonéales abdominales au-delà du pelvis",
      pec: "Traitement systémique ; chirurgie de cytoréduction si résection complète envisageable. RCP.",
    },
    IVC: {
      desc: "Métastases à distance, y compris ganglions extra-abdominaux ou intra-abdominaux au-dessus des vaisseaux rénaux, poumon, foie, cerveau, os",
      pec: "Traitement systémique (chimiothérapie ± immunothérapie selon le profil moléculaire) ; soins de support. RCP.",
    },
  },
  ovaire: {
    IA: {
      desc: "Tumeur limitée à un ovaire, capsule intacte, pas d'ascite",
      pec: "Chirurgie de stadification ± chimiothérapie selon grade",
    },
    IB: {
      desc: "Tumeur limitée aux deux ovaires, capsule intacte",
      pec: "Chirurgie de stadification ± chimiothérapie",
    },
    IC1: {
      desc: "Rupture chirurgicale per-opératoire",
      pec: "Chirurgie + chimiothérapie adjuvante",
    },
    IC2: {
      desc: "Rupture pré-opératoire ou végétations",
      pec: "Chirurgie + chimiothérapie (carboplatine + paclitaxel)",
    },
    IC3: {
      desc: "Cellules malignes dans le liquide d'ascite",
      pec: "Chirurgie + chimiothérapie",
    },
    IIA: {
      desc: "Extension et/ou implants sur utérus et/ou trompes",
      pec: "Chirurgie cytoreductrice + chimiothérapie",
    },
    IIB: {
      desc: "Extension autres organes pelviens",
      pec: "Chirurgie cytoreductrice + chimiothérapie",
    },
    IIIA1: {
      desc: "Ganglions rétropéritonéaux positifs seuls",
      pec: "Chirurgie + chimiothérapie à base de platine",
    },
    IIIA2: {
      desc: "Atteinte péritonéale extra-pelvienne microscopique, avec ou sans ganglions rétropéritonéaux",
      pec: "Chirurgie de cytoréduction complète d'emblée si elle est réalisable, sinon chimiothérapie néoadjuvante et chirurgie d'intervalle ; chimiothérapie à base de platine. RCP.",
    },
    IIIB: {
      desc: "Métastases péritonéales ≤ 2 cm",
      pec: "Chirurgie cytoreductrice maximale + chimiothérapie",
    },
    IIIC: {
      desc: "Métastases péritonéales > 2 cm",
      pec: "Chirurgie ± chimiothérapie néoadjuvante",
    },
    IVA: {
      desc: "Épanchement pleural avec cytologie positive",
      pec: "Chimiothérapie néoadjuvante + chirurgie d'intervalle",
    },
    IVB: {
      desc: "Métastases parenchymateuses ou extra-abdominales",
      pec: "Chimiothérapie palliative ± chirurgie de réduction",
    },
  },
};

export const FIGO_LABELS: Record<FigoType, string> = {
  col: "Col de l'utérus (FIGO 2018)",
  endo: "Endomètre (FIGO 2023)",
  ovaire: "Ovaire (FIGO 2014)",
};

export function figoRoman(
  stade: string,
): "I" | "II" | "III" | "IV" {
  if (stade.startsWith("IV")) return "IV";
  if (stade.startsWith("III")) return "III";
  if (stade.startsWith("II")) return "II";
  return "I";
}

export const FIGO_COLORS: Record<
  "I" | "II" | "III" | "IV",
  { bg: string; border: string; text: string }
> = {
  I: { bg: "rgba(220,252,231,0.5)", border: "#166534", text: "#166534" },
  II: { bg: "rgba(254,243,199,0.5)", border: "#92400e", text: "#92400e" },
  III: { bg: "rgba(254,226,226,0.5)", border: "#dc2626", text: "#dc2626" },
  IV: { bg: "rgba(252,231,243,0.5)", border: "#9d174d", text: "#9d174d" },
};
