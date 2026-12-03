/**
 * Repères ESHRE 2025 (ovarian stimulation for IVF/ICSI) utilisés par le moteur PMA (phase 3, incrément 1).
 * Chaque repère pointe vers son unité du RAG ; texte et force sont vérifiés par tests/pma-eshre-os.test.mjs.
 * La catégorie de réponse attendue (faible, normale, forte) est choisie par le médecin au vu de l'AMH et de la CFA
 * (décision du 30/11/2026) : le RAG ne donne aucun seuil chiffré d'AMH ou de CFA pour une forte réponse.
 */

export type ReponseAttendue = "faible" | "normale" | "forte";
export type RepereEshre = { ragId: string; texte: string; force: string };

const FORTE = "Forte (strong) - GRADE";
const COND = "Conditionnelle (conditional) - GRADE";
const GPP = "Good Practice Point (GPP) - avis d'experts, non gradé";
const r = (n: string) => `ESHRE-OS-2025-${n}`;

/** Fourchette de dose de gonadotrophines par catégorie de réponse attendue. */
export const DOSE_PAR_REPONSE: Record<ReponseAttendue, RepereEshre> = {
  forte: { ragId: r("R013"), texte: "100 à < 150 UI/j (dose réduite)", force: COND },
  normale: { ragId: r("R016"), texte: "150 à 225 UI/j (dose conventionnelle, ni réduite ni augmentée)", force: COND },
  faible: { ragId: r("R020"), texte: "jusqu'à 300 UI/j (pas plus de 300 UI)", force: FORTE },
};

export const LIBELLE_REPONSE: Record<ReponseAttendue, string> = {
  faible: "Réponse faible attendue",
  normale: "Réponse normale attendue",
  forte: "Réponse forte attendue",
};

/** Évaluation du risque de forte réponse avant la stimulation, puis conduites en cas de risque de SHO. */
export const AVANT_STIMULATION: RepereEshre = {
  ragId: r("R121"),
  texte: "Évaluer le risque de forte réponse avant la stimulation pour personnaliser blocage hypophysaire, dose de FSH, déclenchement et stratégie de transfert",
  force: GPP,
};

export const CONDUITES_FORTE_REPONSE: RepereEshre[] = [
  { ragId: r("R014"), texte: "Protocole antagoniste de la GnRH", force: FORTE },
  { ragId: r("R013"), texte: "Dose de gonadotrophines réduite, 100 à < 150 UI/j", force: COND },
  { ragId: r("R114"), texte: "Déclenchement par agoniste de la GnRH associé au freeze-all pour limiter le SHO sévère", force: FORTE },
  { ragId: r("R120"), texte: "Freeze-all pour limiter le SHO tardif", force: FORTE },
  { ragId: r("R119"), texte: "Agoniste dopaminergique pour limiter le SHO précoce, surtout après déclenchement par hCG", force: FORTE },
];

/** Repères des protocoles proposés. */
export const PROTOCOLES_ESHRE: Record<string, RepereEshre[]> = {
  antagoniste: [
    { ragId: r("R022"), texte: "Antagoniste plutôt qu'agoniste : efficacité comparable, meilleure sécurité", force: FORTE },
    { ragId: r("R023"), texte: "Protocole antagoniste fixe probablement préférable au flexible", force: COND },
  ],
  ppos: [{ ragId: r("R024"), texte: "Si freeze-all prévu : progestatif aussi recommandé que les analogues de la GnRH pour le blocage hypophysaire", force: COND }],
  long: [{ ragId: r("R021"), texte: "Si un agoniste est utilisé : protocole long plutôt que court ou ultracourt", force: FORTE }],
  duostim: [
    { ragId: r("R061"), texte: "Double stimulation possible pour accumuler ovocytes ou embryons quand un transfert frais n'est pas prévu", force: FORTE },
    { ragId: r("R060"), texte: "Double stimulation envisageable pour une préservation de fertilité urgente", force: GPP },
  ],
  naturel: [
    { ragId: r("R018"), texte: "Cycle naturel modifié probablement pas en routine chez les faibles répondeuses", force: COND },
    { ragId: r("R019"), texte: "Possible en cas de réserve ovarienne très basse, au choix du clinicien", force: GPP },
  ],
};

/** Préservation de fertilité pour raison médicale : protocole antagoniste. */
export const PRESERVATION_MEDICALE: RepereEshre = { ragId: r("R063"), texte: "Préservation de fertilité pour raison médicale : protocole antagoniste", force: FORTE };

/** Monitorage, déclenchement et soutien lutéal. */
export const MONITORAGE: RepereEshre[] = [
  { ragId: r("R079"), texte: "Pas d'œstradiol en plus de l'échographie", force: COND },
  { ragId: r("R043"), texte: "Pas d'ajustement de la dose en cours de stimulation", force: COND },
  { ragId: r("R082"), texte: "Une seule mesure de l'endomètre, le jour du déclenchement ou de la ponction", force: GPP },
];

export const DECLENCHEMENT = {
  taille: { ragId: r("R084"), texte: "Déclenchement le plus souvent quand plusieurs follicules dominants mesurent 16 à 22 mm ; taille choisie au cas par cas", force: GPP },
  triptoreline: { ragId: r("R100"), texte: "Triptoréline 0,1 à 0,4 mg", force: GPP },
  hcg: { ragId: r("R096"), texte: "hCG recombinante ou urinaire, également recommandées", force: FORTE },
} as const;

/** Début et durée du soutien lutéal (calendrier daté, 03/12/2026). */
export const SOUTIEN_LUTEAL_DEBUT: RepereEshre = {
  ragId: r("R106"),
  texte: "Progestérone à débuter entre le soir de la ponction et J3 après la ponction",
  force: GPP,
};
export const SOUTIEN_LUTEAL_DUREE: RepereEshre = {
  ragId: r("R107"),
  texte: "Progestérone au moins jusqu'au jour du test de grossesse",
  force: GPP,
};

export const SOUTIEN_LUTEAL: RepereEshre ={ ragId: r("R103"), texte: "Progestérone pour le soutien lutéal après FIV/ICSI", force: FORTE };
