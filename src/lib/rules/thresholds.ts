/**
 * Registre des seuils du moteur de règles. Chaque seuil porte l'unité du RAG qui le fonde et l'extrait verbatim où il
 * figure ; `tests/rules-catalog.test.mjs` vérifie que l'extrait est dans le texte de l'unité et que la valeur y figure.
 *
 * Les seuils déjà enregistrés dans `lib/workflow/seuils.ts` (diabète gestationnel) sont REPRIS de ce registre, pas
 * recopiés : une seule valeur par seuil dans l'application.
 *
 * Aucune valeur ne doit être ajoutée ici sans unité du RAG ; une convention sans source (bornes des trimestres) est
 * rangée à part dans `CONVENTIONS`, marquée non validée, et toute règle qui l'utilise le dit dans ses limites.
 */
import { SEUILS } from "@/lib/workflow/seuils";
import type { CompareOp } from "./types";

export type RuleThreshold = {
  id: string;
  label: string;
  value: number;
  unit: string;
  comparison: CompareOp;
  ragId: string;
  /** Extrait verbatim du RAG contenant la valeur. */
  quote: string;
  /** Valeur dérivée de la source par conversion d'unité (ex. semaines → jours) : expliquée ici. */
  conversion?: string;
};

const fromSeuil = (id: keyof typeof SEUILS, quote: string): RuleThreshold => {
  const s = SEUILS[id];
  return { id: `seuils.${id}`, label: s.libelle, value: s.valeur, unit: s.unite, comparison: s.comparaison, ragId: s.source.ragId!, quote };
};

export const THRESHOLDS: Record<string, RuleThreshold> = Object.fromEntries(
  [
    // Hypertension et grossesse : ESC 2025, tableau de recommandations 13.
    { id: "bp.severe.sbp", label: "PAS de l'urgence hypertensive (grossesse)", value: 160, unit: "mmHg", comparison: ">=", ragId: "ESC-CVD-PREG-2025-RT13-02", quote: "Systolic BP ≥160 mmHg or diastolic BP ≥110 mmHg in a pregnant woman is an emergency" },
    { id: "bp.severe.dbp", label: "PAD de l'urgence hypertensive (grossesse)", value: 110, unit: "mmHg", comparison: ">=", ragId: "ESC-CVD-PREG-2025-RT13-02", quote: "Systolic BP ≥160 mmHg or diastolic BP ≥110 mmHg in a pregnant woman is an emergency" },
    { id: "bp.treat.sbp", label: "PAS d'instauration du traitement (HTA gravidique)", value: 140, unit: "mmHg", comparison: ">=", ragId: "ESC-CVD-PREG-2025-RT13-04", quote: "initiation of drug treatment is recommended at systolic BP ≥140 mmHg or diastolic BP ≥90 mmHg" },
    { id: "bp.treat.dbp", label: "PAD d'instauration du traitement (HTA gravidique)", value: 90, unit: "mmHg", comparison: ">=", ragId: "ESC-CVD-PREG-2025-RT13-04", quote: "initiation of drug treatment is recommended at systolic BP ≥140 mmHg or diastolic BP ≥90 mmHg" },

    // Hémoglobine : OMS 2024, tableaux 2 et 3 (g/L).
    { id: "hb.anaemia.t1", label: "Anémie, 1er trimestre", value: 110, unit: "g/L", comparison: "<", ragId: "WHO-HB-CUTOFFS-2024-T2", quote: "Pregnancy – First trimester | <110" },
    { id: "hb.anaemia.t2", label: "Anémie, 2e trimestre", value: 105, unit: "g/L", comparison: "<", ragId: "WHO-HB-CUTOFFS-2024-T2", quote: "Pregnancy – Second trimester | <105" },
    { id: "hb.anaemia.t3", label: "Anémie, 3e trimestre", value: 110, unit: "g/L", comparison: "<", ragId: "WHO-HB-CUTOFFS-2024-T2", quote: "Pregnancy – Third trimester | <110" },
    { id: "hb.severe.pregnancy", label: "Anémie sévère (grossesse, les trois trimestres)", value: 70, unit: "g/L", comparison: "<", ragId: "WHO-HB-CUTOFFS-2024-T3", quote: "Pregnancy – Second trimester | ≥105 | 95–104 | 70–94 | <70" },

    // Diabète gestationnel et diabète avéré : OMS 2013, valeurs du registre `seuils.ts`.
    fromSeuil("dg_glycemie_jeun", "Fasting plasma glucose = 5.1-6.9 mmol/l"),
    fromSeuil("dg_hgpo_1h", "1-h post 75g oral glucose load >=10.0 mmol/l"),
    fromSeuil("dg_hgpo_2h", "2-h post 75g oral glucose load 8.5 – 11.0 mmol/l"),
    fromSeuil("diabete_glycemie_jeun", "fasting plasma glucose ≥ 7.0 mmol/l"),
    { id: "glucose.overt.2h", label: "HGPO 75 g à 2 h (diabète avéré)", value: 11.1, unit: "mmol/L", comparison: ">=", ragId: "WHO-GDM-DIAG-2013-R2", quote: "2-hplasma glucose ≥ 11.1 mmol/l (200 mg/dl) following a 75g oral glucose load" },

    // Col court : NICE NG25 (2022), recommandation 1.2.2.
    { id: "cl.short", label: "Longueur cervicale courte (échographie endovaginale)", value: 25, unit: "mm", comparison: "<=", ragId: "NICE-NG25-2022-1.2.2", quote: "cervical length of 25 mm or less" },
    { id: "cl.window.min", label: "Début de la fenêtre de mesure du col", value: 112, unit: "jours", comparison: ">=", ragId: "NICE-NG25-2022-1.2.2", quote: "between 16+0 and 24+0 weeks of pregnancy", conversion: "16+0 SA = 16 × 7 = 112 jours" },
    { id: "cl.window.max", label: "Fin de la fenêtre de mesure du col", value: 168, unit: "jours", comparison: "<=", ragId: "NICE-NG25-2022-1.2.2", quote: "between 16+0 and 24+0 weeks of pregnancy", conversion: "24+0 SA = 24 × 7 = 168 jours" },

    // Grossesse de localisation indéterminée : NICE NG126 (2026), recommandations 1.8.5 à 1.8.9.
    { id: "hcg.interval", label: "Intervalle entre les deux dosages d'hCG", value: 2, unit: "jours", comparison: "==", ragId: "NICE-NG126-2026-1.8.5", quote: "Take 2 serum hCG measurements as near as possible to 48 hours apart (but no earlier)", conversion: "48 heures = 2 jours (dates d'examen sans heure)" },
    { id: "hcg.rise.pul", label: "Hausse de l'hCG à 48 h en faveur d'une grossesse intra-utérine évolutive", value: 63, unit: "%", comparison: ">", ragId: "NICE-NG126-2026-1.8.7", quote: "an increase in serum hCG levels greater than 63% after 48 hours" },
    { id: "hcg.fall.pul", label: "Baisse de l'hCG à 48 h (grossesse peu susceptible d'évoluer)", value: -50, unit: "%", comparison: "<", ragId: "NICE-NG126-2026-1.8.8", quote: "a decrease in serum hCG levels greater than 50% after 48 hours", conversion: "baisse de plus de 50 % = variation inférieure à -50 %" },
    { id: "hcg.rise.lt63", label: "Hausse de l'hCG à 48 h inférieure à 63 %", value: 63, unit: "%", comparison: "<", ragId: "NICE-NG126-2026-1.8.9", quote: "a decrease in serum hCG levels less than 50%, or an increase less than 63%" },
    { id: "hcg.fall.lt50", label: "Baisse de l'hCG à 48 h inférieure à 50 %", value: -50, unit: "%", comparison: ">", ragId: "NICE-NG126-2026-1.8.9", quote: "a decrease in serum hCG levels less than 50%, or an increase less than 63%", conversion: "baisse de moins de 50 % = variation supérieure à -50 %" },
  ].map((t) => [t.id, t as RuleThreshold]),
);

/**
 * Conventions de calcul SANS source dans le RAG. Elles servent à dériver une donnée (trimestre) ; la dérivation est
 * marquée non validée tant que le relecteur clinique ne l'a pas acceptée (bornes des trimestres : validées le 04/12/2026) ;
 * toute règle qui l'utilise le signale dans ses limites.
 */
export const CONVENTIONS = {
  trimester: {
    id: "convention.trimester",
    label: "Bornes des trimestres (jours d'aménorrhée)",
    /** 1er trimestre jusqu'à 13+6, 2e de 14+0 à 27+6, 3e à partir de 28+0. */
    secondStartsAtDays: 98,
    thirdStartsAtDays: 196,
    validated: true,
    note: "Convention usuelle sans unité du RAG (le tableau OMS 2024 ne définit pas les trimestres en semaines) ; validée par le relecteur clinique le 04/12/2026.",
  },
} as const;

export function threshold(id: string): RuleThreshold {
  const t = THRESHOLDS[id];
  if (!t) throw new Error(`Seuil inconnu : ${id}`);
  return t;
}
