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
    note: "Grille de cotation et paliers d'interprétation absents du RAG. Seul l'enregistrement du score à 1 et 5 minutes est recommandé (NICE NG235, 1.11.1).",
    ragIds: ["NICE-NG235-2026-1.11.1"],
  },
  bishop: {
    statut: "ecart",
    note: "Seuil de 6 présent dans le RAG (NICE NG207, 1.3.7 à 1.3.9 : score ≤ 6, prostaglandines ou misoprostol ; > 6, amniotomie et ocytocine). Grille de cotation, paliers 9, 7 et 5 et textes d'interprétation sans source.",
    ragIds: ["NICE-NG207-2021-1.3.7", "NICE-NG207-2021-1.3.9"],
  },
  manning: {
    statut: "aucune",
    note: "Score de Manning absent du RAG (FIGO 2021 cite le profil biophysique sans le définir).",
  },
  ctg: {
    statut: "ecart",
    note: "Classification FIGO 2015 absente du RAG. Le RAG contient NICE NG229 (2026), dont la classification diffère (caractéristiques blanches, orange et rouges).",
    ragIds: ["NICE-NG229-2026-1.4.15", "NICE-NG229-2026-1.4.18"],
  },
  hpp: {
    statut: "aucune",
    note: "Niveaux CMQCC absents du RAG. Les facteurs de risque de NICE NG235 (1.10.29 et 1.10.30) sont dans le RAG ; la liste du calculateur n'a pas encore été confrontée.",
    ragIds: ["NICE-NG235-2026-1.10.29", "NICE-NG235-2026-1.10.30"],
  },
  geu: {
    statut: "ecart",
    note: "NICE NG126 : chirurgie si βhCG ≥ 5 000 UI/L ou masse ≥ 35 mm (concordant). Écarts : expectative (NICE : βhCG ≤ 1 000 UI/L, masse < 35 mm sans activité cardiaque, patiente stable ; le calculateur exige une décroissance) ; méthotrexate (NICE distingue < 1 500 et 1 500 à 5 000 UI/L) ; posologie absente du RAG. ACOG PB 193 et CNGOF absents du RAG.",
    ragIds: ["NICE-NG126-2026-1.14.1", "NICE-NG126-2026-1.15.1", "NICE-NG126-2026-1.15.2", "NICE-NG126-2026-1.15.3"],
  },
  rpm: {
    statut: "ecart",
    note: "CNGOF 2018 absent du RAG. NICE NG25 diffère : érythromycine pendant 10 jours au plus (1.4.1) au lieu de 7 jours ; pas d'amoxicilline-acide clavulanique (concordant, 1.4.3) ; corticoïdes de 24+0 à 33+6 SA (1.9.2). Sulfate de magnésium et expectative jusqu'à 37 SA non confrontés.",
    ragIds: ["NICE-NG25-2022-1.4.1", "NICE-NG25-2022-1.4.3", "NICE-NG25-2022-1.9.2"],
  },
  hrp: { statut: "aucune", note: "Grades de Sher (1985) absents du RAG." },
  lus: { statut: "aucune", note: "Aucun seuil dans le RAG (CNGOF 2012 et Rozenberg 1996 absents) : repère informatif." },
  flamm: { statut: "aucune", note: "Score de Flamm et Geiger (1997) absent du RAG." },
  mfmu: { statut: "aucune", note: "Modèle MFMU (Grobman 2007) absent du RAG." },
  rasrm: { statut: "aucune", note: "Barème rASRM (1997) absent du RAG ; l'ESHRE 2022 utilise les stades sans en donner le barème." },
  rciu: {
    statut: "aucune",
    note: "Le CNGOF 2013 recommande la formule de Hadlock à 3 paramètres pour l'EPF (grade B) ; la table de poids par SA et l'écart-type de 12,7 % n'ont pas de source dans le RAG.",
    ragIds: ["CNGOF-RCIU-2013-S039"],
  },
  roma: { statut: "aucune", note: "Équation de Moore 2009 et seuils par technique absents du RAG." },
  adnex: { statut: "hors_rag", note: "Aucun calcul local : renvoie au calculateur officiel IOTA ADNEX." },
  annexe: {
    statut: "aucune",
    note: "Règles simples IOTA et ROMA (Moore 2009) absents du RAG ; ADNEX renvoie au calculateur officiel. O-RADS US 2020 est dans le RAG (score O-RADS d'Assist vérifié), mais la carte cite « ACR 2022 » et sa partie O-RADS n'a pas encore été confrontée.",
  },
  figo: {
    statut: "aucune",
    note: "Stades FIGO 2018 (col) et 2014 (ovaire) absents du RAG ; FIGO 2023 (endomètre) cité par l'ESGO 2025 sans la table des stades ; survies à 5 ans sans source.",
  },
  sein: { statut: "aucune", note: "Classification TNM du sein (AJCC / UICC) absente du RAG." },
  menopause: { statut: "aucune", note: "Échelles de symptômes de la ménopause (Greene 1998 et autres) absentes du RAG." },
} satisfies Record<string, EtatSourceCalculateur>;

export type IdCalculateur = keyof typeof SOURCES_CALCULATEURS;
