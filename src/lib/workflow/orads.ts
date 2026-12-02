/**
 * O-RADS US (ACR, Andreotti 2020) : catégories et risque de malignité, vérifiés contre le RAG
 * (ACR-ORADS-US-2020-CAT). La catégorie est attribuée par l'échographiste ; la conduite par catégorie (figure 2 de
 * l'article) n'est pas encore dans le RAG : aucune conduite n'est proposée ici.
 */
import type { SourceRef } from "./sources";
import type { PatientSnapshot } from "@/types/domain";

export const ORADS_SOURCE: SourceRef = {
  societe: "ACR",
  document: "O-RADS US Risk Stratification and Management System (Andreotti, Radiology 2020)",
  annee: 2020,
  section: "Risk Stratification Methodology (p. 2)",
  ragId: "ACR-ORADS-US-2020-CAT",
  force: "consensus d'experts",
  niveauPreuve: "non gradé",
};

export type CategorieOrads = { code: string; libelle: string; risque: string | null; intituleSource: string };

export const ORADS_CATEGORIES: CategorieOrads[] = [
  { code: "0", libelle: "Évaluation incomplète", risque: null, intituleSource: "O-RADS 0, an incomplete evaluation" },
  { code: "1", libelle: "Physiologique (ovaire préménopausique normal)", risque: null, intituleSource: "O-RADS 1, the physiologic category (normal premenopausal ovary)" },
  { code: "2", libelle: "Presque certainement bénin", risque: "< 1 %", intituleSource: "O-RADS 2, the almost certainly benign category (<1% risk of malignancy)" },
  { code: "3", libelle: "Risque faible", risque: "1 % à < 10 %", intituleSource: "O-RADS 3, lesions with low risk of malignancy (1% to <10%)" },
  { code: "4", libelle: "Risque intermédiaire", risque: "10 % à < 50 %", intituleSource: "O-RADS 4, lesions with intermediate risk of malignancy (10% to <50%)" },
  { code: "5", libelle: "Risque élevé", risque: "≥ 50 %", intituleSource: "O-RADS 5, lesions with high risk of malignancy (≥50%)" },
];

export const categorieOrads = (code?: string | null) => ORADS_CATEGORIES.find((c) => c.code === code);

/** Dernière catégorie O-RADS saisie dans une écho datée (la plus récente). */
export function derniereOrads(d: PatientSnapshot): { code: string; date: string } | null {
  const e = [...(d.examens ?? [])].filter((x) => x.kind === "echo" && (x.values?.orads ?? "") !== "").sort((a, b) => (a.date < b.date ? 1 : -1))[0];
  return e ? { code: e.values.orads, date: e.date } : null;
}
