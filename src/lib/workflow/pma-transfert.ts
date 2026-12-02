/**
 * Transfert, soutien lutéal, issue et complications du cycle PMA (phase 3, incrément 6). Repères vérifiés contre le RAG
 * (tests/pma-transfert.test.mjs) : transfert échoguidé (NICE NG257 1.49.2), endomètre < 5 mm (1.49.3), progestérone pour
 * le soutien lutéal (ESHRE 2025 R103, posologies usuelles R105), gradation du SHO (RCOG Green-top 5, 2016, table 3 : un
 * seul signe d'une catégorie plus grave classe dans cette catégorie) et conduites associées. La β-hCG et l'échographie
 * sont lues dans les examens datés ; aucun délai de dosage n'est proposé (source en attente).
 */
import type { ComplicationPma, ExamEntry, PatientSnapshot, SoutienLutealPma, TransfertPma } from "@/types/domain";
import { cycleOuvert } from "./pma-cycle";

type R = Partial<PatientSnapshot> | string;
const dateValide = (d?: string) => !!d && /^\d{4}-\d{2}-\d{2}$/.test(d);

export type Repere = { ragId: string; texte: string; force: string };

export const REPERES_TRANSFERT: Repere[] = [
  { ragId: "NICE-NG257-2026-1.49.2", texte: "Transfert sous échoguidage : améliore les taux de grossesse", force: "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice)" },
  { ragId: "NICE-NG257-2026-1.49.3", texte: "Endomètre de moins de 5 mm : grossesse peu probable, transfert non recommandé", force: "Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider)" },
];

export const REPERES_SOUTIEN: Repere[] = [
  { ragId: "ESHRE-OS-2025-R103", texte: "Progestérone pour le soutien lutéal après FIV/ICSI", force: "Forte (strong) - GRADE" },
  {
    ragId: "ESHRE-OS-2025-R105",
    texte: "Posologies usuelles (empiriques) : IM 50 mg/j ; SC 25 mg/j ; gel vaginal 90 mg/j ; capsules vaginales micronisées 200 mg trois fois par jour ; suppositoires vaginaux 100 mg deux ou trois fois par jour",
    force: "Good Practice Point (GPP) - avis d'experts, non gradé",
  },
];

/** Catégories du SHO et signes (RCOG Green-top 5, table 3), de la moins à la plus grave. */
export const CATEGORIES_SHO: { code: "leger" | "modere" | "severe" | "critique"; libelle: string; ragId: string; signes: { id: string; libelle: string }[] }[] = [
  {
    code: "leger",
    libelle: "Léger",
    ragId: "RCOG-GTG5-2016-T3-LEGER",
    signes: [
      { id: "ballonnement", libelle: "Ballonnement abdominal" },
      { id: "douleur_legere", libelle: "Douleur abdominale légère" },
      { id: "ovaires_lt8", libelle: "Ovaires habituellement < 8 cm" },
    ],
  },
  {
    code: "modere",
    libelle: "Modéré",
    ragId: "RCOG-GTG5-2016-T3-MODERE",
    signes: [
      { id: "douleur_moderee", libelle: "Douleur abdominale modérée" },
      { id: "nausees", libelle: "Nausées ± vomissements" },
      { id: "ascite_echo", libelle: "Ascite à l'échographie" },
      { id: "ovaires_8_12", libelle: "Ovaires habituellement 8 à 12 cm" },
    ],
  },
  {
    code: "severe",
    libelle: "Sévère",
    ragId: "RCOG-GTG5-2016-T3-SEVERE",
    signes: [
      { id: "ascite_clinique", libelle: "Ascite clinique (± épanchement pleural)" },
      { id: "oligurie", libelle: "Oligurie (< 300 ml/j ou < 30 ml/h)" },
      { id: "ht_045", libelle: "Hématocrite > 0,45" },
      { id: "hyponatremie", libelle: "Natrémie < 135 mmol/l" },
      { id: "hypoosmolalite", libelle: "Osmolalité < 282 mOsm/kg" },
      { id: "hyperkaliemie", libelle: "Kaliémie > 5 mmol/l" },
      { id: "hypoalbuminemie", libelle: "Albumine < 35 g/l" },
      { id: "ovaires_gt12", libelle: "Ovaires habituellement > 12 cm" },
    ],
  },
  {
    code: "critique",
    libelle: "Critique",
    ragId: "RCOG-GTG5-2016-T3-CRITIQUE",
    signes: [
      { id: "ascite_tension", libelle: "Ascite sous tension ou épanchement pleural abondant" },
      { id: "ht_055", libelle: "Hématocrite > 0,55" },
      { id: "leucocytes", libelle: "Leucocytes > 25 000/ml" },
      { id: "anurie", libelle: "Oligo-anurie" },
      { id: "thrombose", libelle: "Thrombose" },
      { id: "sdra", libelle: "Syndrome de détresse respiratoire aiguë" },
    ],
  },
];

/** Conduites RCOG par catégorie (identifiants du RAG, grades vérifiés par les tests). */
export const CONDUITES_SHO: Record<"leger" | "modere" | "severe" | "critique", Repere[]> = {
  leger: [
    { ragId: "RCOG-GTG5-2016-R8.1", texte: "Prise en charge ambulatoire adaptée (SHO léger ou modéré, et certains SHO sévères)", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R8.2-AINS", texte: "Éviter les anti-inflammatoires non stéroïdiens (fonction rénale)", force: "Grade D (RCOG)" },
  ],
  modere: [
    { ragId: "RCOG-GTG5-2016-R8.1", texte: "Prise en charge ambulatoire adaptée (SHO léger ou modéré, et certains SHO sévères)", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R9.7-MODERE", texte: "Rechercher les facteurs de risque de thrombose ; bas de contention ou HBPM si indiqué", force: "Point de bonne pratique (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R8.2-AINS", texte: "Éviter les anti-inflammatoires non stéroïdiens (fonction rénale)", force: "Grade D (RCOG)" },
  ],
  severe: [
    { ragId: "RCOG-GTG5-2016-R9.7-HBPM", texte: "Prophylaxie par HBPM (SHO sévère ou critique, ou hospitalisation)", force: "Grade C (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R8.2-HBPM", texte: "En ambulatoire : HBPM, durée individualisée selon les facteurs de risque et la survenue d'une grossesse", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R9.2-MULTI", texte: "Avis pluridisciplinaire si hémoconcentration et déshydratation persistantes", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R8.2-AINS", texte: "Éviter les anti-inflammatoires non stéroïdiens (fonction rénale)", force: "Grade D (RCOG)" },
  ],
  critique: [
    { ragId: "RCOG-GTG5-2016-R9.2-REA", texte: "Envisager les soins intensifs", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R9.2-MULTI", texte: "Prise en charge pluridisciplinaire", force: "Grade D (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R9.7-HBPM", texte: "Prophylaxie par HBPM", force: "Grade C (RCOG)" },
    { ragId: "RCOG-GTG5-2016-R8.2-AINS", texte: "Éviter les anti-inflammatoires non stéroïdiens (fonction rénale)", force: "Grade D (RCOG)" },
  ],
};

/** Catégorie du SHO : la plus grave dont au moins un signe est présent (règle de la note de la table 3). */
export function gradeSho(signes: string[]): (typeof CATEGORIES_SHO)[number] | null {
  for (const c of [...CATEGORIES_SHO].reverse()) if (c.signes.some((s) => signes.includes(s.id))) return c;
  return null;
}

function surCycle(d: PatientSnapshot, f: (c: NonNullable<ReturnType<typeof cycleOuvert>>) => NonNullable<ReturnType<typeof cycleOuvert>> | string): R {
  const c = cycleOuvert(d);
  if (!c) return "Aucun cycle ouvert.";
  const r = f(c);
  return typeof r === "string" ? r : { pma_cycles: (d.pma_cycles ?? []).map((x) => (x.id === c.id ? r : x)) };
}

/** Embryons vitrifiés des cycles antérieurs, disponibles pour un transfert d'embryon congelé. */
export function embryonsVitrifies(d: PatientSnapshot): string[] {
  return (d.pma_cycles ?? []).flatMap((c) => (c.embryons ?? []).filter((e) => e.devenir?.statut === "vitrifie").map((e) => e.id));
}

/** Enregistre le transfert ; transfert frais : les embryons du cycle passent à « transféré ». */
export function enregistrerTransfert(d: PatientSnapshot, t: TransfertPma): R {
  return surCycle(d, (c) => {
    if (!dateValide(t.date) || t.date < c.ouvertLe) return "Date de transfert invalide ou antérieure à l'ouverture du cycle.";
    if (!t.embryons.length) return "Choisissez le ou les embryons transférés.";
    if (t.endometreMm != null && !(t.endometreMm > 0 && t.endometreMm < 40)) return "Épaisseur de l'endomètre invalide.";
    if (t.type === "frais") {
      const ids = new Set((c.embryons ?? []).map((e) => e.id));
      if (t.embryons.some((e) => !ids.has(e))) return "Transfert frais : embryons du cycle en cours uniquement.";
      if (c.ponction && t.date < c.ponction.date) return "Le transfert précède la ponction.";
      return {
        ...c,
        transfert: t,
        embryons: (c.embryons ?? []).map((e) => (t.embryons.includes(e.id) ? { ...e, devenir: { statut: "transfere" as const, date: t.date } } : e)),
      };
    }
    const vitrifies = new Set(embryonsVitrifies(d));
    if (t.embryons.some((e) => !vitrifies.has(e))) return "Transfert congelé : embryons vitrifiés d'un cycle antérieur uniquement.";
    return { ...c, transfert: t };
  });
}

/** Alerte NICE si l'endomètre mesuré au transfert est inférieur à 5 mm. */
export const alerteEndometre = (t?: TransfertPma) => (t?.endometreMm != null && t.endometreMm < 5 ? REPERES_TRANSFERT[1] : null);

export function enregistrerSoutienLuteal(d: PatientSnapshot, s: SoutienLutealPma): R {
  return surCycle(d, (c) => {
    if (!s.produit.trim() || !s.dose.trim()) return "Indiquez le produit et la dose.";
    if (!dateValide(s.debutLe) || s.debutLe < c.ouvertLe) return "Date de début invalide.";
    return { ...c, soutienLuteal: { ...s, produit: s.produit.trim(), dose: s.dose.trim() } };
  });
}

export function ajouterComplication(d: PatientSnapshot, x: Omit<ComplicationPma, "id">, id = `cx-${Date.now().toString(36)}`): R {
  return surCycle(d, (c) => {
    if (!dateValide(x.date) || x.date < c.ouvertLe) return "Date invalide.";
    if (x.type === "sho") {
      const connus = new Set(CATEGORIES_SHO.flatMap((k) => k.signes.map((s) => s.id)));
      if (!x.signesSho?.length) return "SHO : cochez au moins un signe pour la gradation.";
      if (x.signesSho.some((s) => !connus.has(s))) return "Signe de SHO inconnu.";
    }
    return { ...c, complications: [...(c.complications ?? []), { id, ...x }] };
  });
}

/** β-hCG datées après le transfert (examens datés, analyse « bhcg »). */
export function bhcgApresTransfert(d: PatientSnapshot, t?: TransfertPma): { date: string; valeur: string }[] {
  if (!t) return [];
  return (d.examens ?? [])
    .filter((e: ExamEntry) => e.kind === "bio" && (e.values?.bhcg ?? "") !== "" && e.date >= t.date)
    .sort((a, b) => (a.date < b.date ? -1 : 1))
    .map((e) => ({ date: e.date, valeur: e.values.bhcg }));
}
