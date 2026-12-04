/**
 * État des sources des calculateurs de la page « Scores » (phase 4, incrément 1), établi par recherche dans le RAG le
 * 30/11/2026. Décision du médecin du 30/11/2026 : un calculateur sans source reste disponible avec la mention « non
 * sourcé » ; rien n'est retiré. Les écarts avec une source présente dans le RAG sont décrits, sans être corrigés tant
 * que le médecin n'a pas tranché.
 */
import type { StatutSource } from "@/lib/workflow/sources";

export type EtatSourceCalculateur = { statut: StatutSource; note: string; ragIds?: string[] };

export const SOURCES_CALCULATEURS = {
  apgar: {
    statut: "aucune",
    note: "Grille de cotation et paliers d'interprétation absents du RAG. Seul l'enregistrement du score à 1 et 5 minutes est recommandé (NICE NG235, 1.11.1). Depuis le 03/12/2026, aucune conduite de réanimation n'est déduite du score (fiche « Réanimation du nouveau-né »).",
    ragIds: ["NICE-NG235-2026-1.11.1"],
  },
  bishop: {
    statut: "ecart",
    note: "Conduite alignée sur NICE NG207 (décision du médecin du 30/11/2026) : score ≤ 6, prostaglandines ou misoprostol (1.3.7), méthode mécanique à envisager (1.3.8) ; > 6, amniotomie et ocytocine (1.3.9). La grille de cotation n'est pas dans le RAG.",
    ragIds: ["NICE-NG207-2021-1.3.7", "NICE-NG207-2021-1.3.8", "NICE-NG207-2021-1.3.9"],
  },
  manning: {
    statut: "aucune",
    note: "Score de Manning absent du RAG (FIGO 2021 cite le profil biophysique sans le définir ; le CNGOF 2024 ne l'exige pas devant une diminution des mouvements fœtaux, P3.2.2). Décision du médecin du 04/12/2026 : score sans conduite, les conduites chiffrées sans source sont retirées.",
    ragIds: ["CNGOF-MORT-FOETALE-2024-P3.2.2"],
  },
  ctg_figo: {
    statut: "aucune",
    note: "Classification FIGO 2015 absente des extraits sourcés du RAG. Critères de durée alignés le 03/12/2026 sur la fiche de synthèse « CTG pendant le travail — FIGO 2015 ». La classification NICE NG229, présente dans le RAG, est disponible au choix (décision du médecin du 30/11/2026).",
  },
  ctg_nice: {
    statut: "source_verifiee",
    note: "NICE NG229 (2026) : contractions (1.4.12), rythme de base (1.4.15), variabilité (1.4.18), décélérations (1.4.24), synthèse (1.4.32), conduite (1.5.4 à 1.5.7).",
    ragIds: [
      "NICE-NG229-2026-1.4.12",
      "NICE-NG229-2026-1.4.15",
      "NICE-NG229-2026-1.4.18",
      "NICE-NG229-2026-1.4.24",
      "NICE-NG229-2026-1.4.32",
      "NICE-NG229-2026-1.5.4",
      "NICE-NG229-2026-1.5.5",
      "NICE-NG229-2026-1.5.6",
      "NICE-NG229-2026-1.5.7",
    ],
  },
  hpp: {
    statut: "source_verifiee",
    note: "Facteurs de risque de NICE NG235 (aligné le 30/11/2026 sur décision du médecin ; la grille CMQCC, absente du RAG, est remplacée) : avant le travail (1.10.29), pendant le travail (1.10.30), ISRS ou IRSNa (1.10.31) ; conduite 1.10.29 et 1.10.32. NICE ne définit pas de niveaux de risque : aucun n'est affiché.",
    ragIds: ["NICE-NG235-2026-1.10.29", "NICE-NG235-2026-1.10.30", "NICE-NG235-2026-1.10.31", "NICE-NG235-2026-1.10.32"],
  },
  geu: {
    statut: "ecart",
    note: "Conduite alignée sur NICE NG126 (décision du médecin du 30/11/2026) : instabilité (1.4.1), localisation indéterminée (1.8.5 à 1.8.9), expectative (1.14.1 à 1.14.3), méthotrexate et chirurgie (1.15.1 à 1.15.4). La posologie du méthotrexate n'est pas dans le RAG (affichée comme non sourcée).",
    ragIds: ["NICE-NG126-2026-1.4.1", "NICE-NG126-2026-1.8.7", "NICE-NG126-2026-1.8.8", "NICE-NG126-2026-1.8.9", "NICE-NG126-2026-1.14.1", "NICE-NG126-2026-1.14.2", "NICE-NG126-2026-1.14.3", "NICE-NG126-2026-1.15.1", "NICE-NG126-2026-1.15.2", "NICE-NG126-2026-1.15.3", "NICE-NG126-2026-1.15.4"],
  },
  rpm: {
    statut: "ecart",
    note: "CNGOF 2018 absent du RAG. NICE NG25 diffère : érythromycine pendant 10 jours au plus (1.4.1) au lieu de 7 jours ; pas d'amoxicilline-acide clavulanique (concordant, 1.4.3) ; corticoïdes de 24+0 à 33+6 SA (1.9.2). Sulfate de magnésium : le calculateur dit « avant 32 SA », NICE l'offre de 24+0 à 29+6 SA et l'envisage de 30+0 à 33+6 SA (1.10.2, 1.10.3). Expectative jusqu'à 37 SA : rien dans NICE NG25. Décision du médecin du 30/11/2026 : CNGOF 2018 conservé comme référence (à ajouter au RAG quand le PDF sera fourni). Diagnostic aligné le 03/12/2026 sur NICE NG25 : spéculum, puis IGFBP-1 ou PAMG-1, jamais la nitrazine (1.3.1 à 1.3.4) ; infection : clinique et examens associés (1.5.1 à 1.5.3). Critères de suspicion de l'ACOG CO 712 tirés de la fiche de synthèse, absents des extraits.",
    ragIds: ["NICE-NG25-2022-1.3.1", "NICE-NG25-2022-1.3.2", "NICE-NG25-2022-1.3.3", "NICE-NG25-2022-1.3.4", "NICE-NG25-2022-1.5.1", "NICE-NG25-2022-1.5.2", "NICE-NG25-2022-1.5.3", "NICE-NG25-2022-1.4.1", "NICE-NG25-2022-1.4.3", "NICE-NG25-2022-1.9.2", "NICE-NG25-2022-1.10.2", "NICE-NG25-2022-1.10.3"],
  },
  hrp: {
    statut: "aucune",
    note: "Grades de Sher absents des extraits sourcés du RAG. Grades et conduite alignés le 03/12/2026 sur la fiche de synthèse « Hématome rétroplacentaire » de la base de connaissances (grade 2 = fœtus vivant, quel que soit le RCF). Seuils de plaquettes et de TP non sourcés.",
  },
  lus: { statut: "aucune", note: "Aucun seuil dans le RAG (CNGOF 2012 et Rozenberg 1996 absents) : repère informatif." },
  flamm: { statut: "aucune", note: "Score de Flamm et Geiger (1997) absent du RAG." },
  mfmu: { statut: "aucune", note: "Modèle MFMU (Grobman 2007) absent du RAG." },
  rasrm: { statut: "aucune", note: "Barème rASRM (1997) absent du RAG ; l'ESHRE 2022 utilise les stades sans en donner le barème." },
  rciu: {
    statut: "aucune",
    note: "Le CNGOF 2013 recommande la formule de Hadlock à 3 paramètres pour l'EPF (grade B). Référence du poids par SA : table officielle INTERGROWTH-21st (Stirnemann et al., UOG 2016), fournie par le médecin le 04/12/2026, hors RAG ; décision du médecin : référence unique de croissance.",
    ragIds: ["CNGOF-RCIU-2013-S039"],
  },
  roma: { statut: "aucune", note: "Équation de Moore 2009 et seuils par technique absents du RAG." },
  adnex: { statut: "hors_rag", note: "Aucun calcul local : renvoie au calculateur officiel IOTA ADNEX." },
  annexe: {
    statut: "ecart",
    note: "O-RADS : catégorie attribuée par l'échographiste, intitulé et risque de l'ACR O-RADS US 2020 (décision du médecin du 30/11/2026 ; la dérivation sans source est retirée). Règles simples IOTA et ROMA (Moore 2009) absents du RAG ; ADNEX renvoie au calculateur officiel. Le verdict unifié (RCP, surveillance à 3 mois) n'a pas de source.",
    ragIds: ["ACR-ORADS-US-2020-CAT"],
  },
  figo: {
    statut: "aucune",
    note: "Stades FIGO 2018 (col) et 2014 (ovaire) absents du RAG ; FIGO 2023 (endomètre) cité par l'ESGO 2025 sans la table des stades. Audit du 04/12/2026 : bornes du col alignées sur FIGO 2018, stades moléculaires de l'endomètre (IAm POLEmut, IICm p53abn) ajoutés, survies à 5 ans retirées faute de source.",
  },
  sein: { statut: "aucune", note: "Classification TNM du sein (AJCC / UICC) absente du RAG. Audit du 04/12/2026 : sous-type selon la classification de substitution de Saint-Gall (RP pris en compte), séquence néoadjuvante cohérente, hormonothérapie optionnelle pour le CCIS ; non sourcés dans le RAG." },
  menopause: { statut: "aucune", note: "Échelles de symptômes de la ménopause (Greene 1998, Kupperman 1953) absentes du RAG ; classes de Kupperman d'usage courant, sans validation." },
} satisfies Record<string, EtatSourceCalculateur>;

export type IdCalculateur = keyof typeof SOURCES_CALCULATEURS;
