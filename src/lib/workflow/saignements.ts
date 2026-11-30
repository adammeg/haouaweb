/**
 * Saignements utérins anormaux (phase 2, incrément 4) : PALM-COEIN et types FIGO des léiomyomes (FIGO 2018, Munro),
 * repères du bilan (NICE NG88) et marqueurs germinaux d'une masse ovarienne complexe avant 40 ans (RCOG GTG 62).
 * Chaque libellé est vérifié contre le RAG (tests/workflow-saignements.test.mjs). L'orientation PALM-COEIN est déduite
 * des examens datés (écho, hystéroscopie, biopsie) ; elle ne pose pas de diagnostic : le médecin conclut.
 */
import type { EpisodeGynMotif, ExamEntry, PatientSnapshot } from "@/types/domain";
import { episodeOuvert } from "./gyn-episodes";
import type { SourceRef } from "./sources";

export const FIGO_AUB_2018: SourceRef = {
  societe: "FIGO",
  document: "Two FIGO systems for normal and abnormal uterine bleeding, 2018 revisions (Munro, Int J Gynaecol Obstet 2018)",
  annee: 2018,
  section: "System 2 (PALM-COEIN) et figure 4",
  ragId: "FIGO-AUB-2018-PALM-COEIN",
  force: "classification de consensus",
  niveauPreuve: "non gradé",
};

export type CategoriePalmCoein = { code: string; libelle: string; structurelle: boolean; termeSource: string };

/** Les neuf catégories, dans l'ordre de l'acronyme (FIGO-AUB-2018-PALM-COEIN, FIGO-AUB-2018-STRUCTURE). */
export const PALM_COEIN: CategoriePalmCoein[] = [
  { code: "P", libelle: "Polype", structurelle: true, termeSource: "Polyp" },
  { code: "A", libelle: "Adénomyose", structurelle: true, termeSource: "Adenomyosis" },
  { code: "L", libelle: "Léiomyome", structurelle: true, termeSource: "Leiomyoma" },
  { code: "M", libelle: "Malignité et hyperplasie", structurelle: true, termeSource: "Malignancy and hyperplasia" },
  { code: "C", libelle: "Coagulopathie", structurelle: false, termeSource: "Coagulopathy" },
  { code: "O", libelle: "Dysfonction ovulatoire", structurelle: false, termeSource: "Ovulatory dysfunction" },
  { code: "E", libelle: "Endométriale", structurelle: false, termeSource: "Endometrial disorders" },
  { code: "I", libelle: "Iatrogène", structurelle: false, termeSource: "Iatrogenic" },
  { code: "N", libelle: "Non classée ailleurs", structurelle: false, termeSource: "Not otherwise classified" },
];

export type TypeMyome = { type: string; libelle: string; sousMuqueux: boolean };

/**
 * Sous-classification FIGO des léiomyomes (légende de la figure 4, FIGO-AUB-2018-MYOME-TYPES). Les types 0 à 3 sont
 * au contact de l'endomètre (sous-muqueux, LSM ; FIGO-AUB-2018-MYOME-TYPE3) ; les types 4 et plus ne déforment pas la cavité.
 */
export const MYOME_TYPES: TypeMyome[] = [
  { type: "0", libelle: "Intracavitaire pédiculé (pédicule ≤ 10 % du diamètre moyen)", sousMuqueux: true },
  { type: "1", libelle: "Sous-muqueux, partie intramurale < 50 %", sousMuqueux: true },
  { type: "2", libelle: "Sous-muqueux, partie intramurale ≥ 50 %", sousMuqueux: true },
  { type: "3", libelle: "Intramural au contact de l'endomètre", sousMuqueux: true },
  { type: "4", libelle: "Intramural strict (ni endomètre ni séreuse)", sousMuqueux: false },
  { type: "5", libelle: "Sous-séreux, ≥ 50 % intramural", sousMuqueux: false },
  { type: "6", libelle: "Sous-séreux, < 50 % intramural", sousMuqueux: false },
  { type: "7", libelle: "Sous-séreux pédiculé (pédicule ≤ 10 % du diamètre moyen)", sousMuqueux: false },
  { type: "8", libelle: "Autre (cervical, ligament rond ou large, « parasite »)", sousMuqueux: false },
];

/**
 * Écart normal entre cycle le plus court et le plus long selon l'âge (FIGO-AUB-2018-REGULARITE) :
 * 18-25 ans ≤ 9 jours, 26-41 ans ≤ 7 jours, 42-45 ans ≤ 9 jours. `null` hors de ces âges (non défini par la source).
 */
export function ecartCycleNormalMax(age: number | null): number | null {
  if (age == null) return null;
  if (age >= 18 && age <= 25) return 9;
  if (age >= 26 && age <= 41) return 7;
  if (age >= 42 && age <= 45) return 9;
  return null;
}

/** Cycles prévisibles de 24 à 38 jours : habituellement, mais pas toujours, ovulatoires (FIGO-AUB-2018-OVULATION). */
export const CYCLE_OVULATOIRE = { min: 24, max: 38, ragId: "FIGO-AUB-2018-OVULATION" } as const;

export type Orientation = { code: string; libelle: string; examen: string; constat: string; ragId: string };

const recents = (d: PatientSnapshot, f: (e: ExamEntry) => boolean) =>
  [...(d.examens ?? [])].filter(f).sort((a, b) => (a.date < b.date ? 1 : -1));

/**
 * Catégories structurelles (PALM) suggérées par les examens datés les plus récents : type FIGO du myome à l'écho,
 * constat d'hystéroscopie, histologie de la biopsie. Les catégories non structurelles (COEI-N) restent au médecin.
 */
export function orientationPalm(d: PatientSnapshot): Orientation[] {
  const out: Orientation[] = [];
  const echo = recents(d, (e) => e.kind === "echo" && !!e.values?.myome_type)[0];
  if (echo) {
    const t = MYOME_TYPES.find((m) => m.type === echo.values.myome_type);
    if (t) {
      out.push({
        code: t.sousMuqueux ? "LSM" : "LO",
        libelle: t.sousMuqueux ? "Léiomyome, au moins un sous-muqueux (LSM)" : "Léiomyome sans retentissement sur la cavité (LO)",
        examen: echo.date,
        constat: `Myome type ${t.type} : ${t.libelle}`,
        ragId: t.sousMuqueux ? "FIGO-AUB-2018-MYOME-TYPE3" : "FIGO-AUB-2018-STRUCTURE",
      });
    }
  }
  const hys = recents(d, (e) => e.panel === "hysteroscopie" && !!e.values?.hystero_constat)[0];
  if (hys?.values.hystero_constat === "polype") {
    out.push({ code: "P", libelle: "Polype", examen: hys.date, constat: "Polype à l'hystéroscopie", ragId: "FIGO-AUB-2018-STRUCTURE" });
  }
  if (hys?.values.hystero_constat === "myome_sm" && !out.some((o) => o.code === "LSM")) {
    out.push({ code: "LSM", libelle: "Léiomyome, au moins un sous-muqueux (LSM)", examen: hys.date, constat: "Myome sous-muqueux à l'hystéroscopie", ragId: "FIGO-AUB-2018-STRUCTURE" });
  }
  const bio = recents(d, (e) => e.panel === "hysteroscopie" && !!e.values?.biopsie_histo)[0];
  if (bio && (bio.values.biopsie_histo === "hyperplasie_atypique" || bio.values.biopsie_histo === "cancer")) {
    out.push({
      code: "M",
      libelle: "Malignité et hyperplasie",
      examen: bio.date,
      constat: bio.values.biopsie_histo === "cancer" ? "Carcinome de l'endomètre à la biopsie" : "Hyperplasie atypique (EIN) à la biopsie",
      ragId: "FIGO-AUB-2018-AUB-M",
    });
  }
  return out;
}

export type RepereBilan = { ragId: string; texte: string; force: string; pertinent?: boolean };

/**
 * Repères NICE NG88 (saignements menstruels abondants) pour le bilan. Le texte résume l'énoncé du RAG ; `force` reprend
 * la force publiée telle quelle. `pertinent` signale un élément du dossier qui rejoint la condition de l'énoncé.
 */
export function reperesBilanSua(d: PatientSnapshot): RepereBilan[] {
  const metro = d.g_metro === "oui";
  const dysmen = d.g_dysmen === "Modérée" || d.g_dysmen === "Sévère (invalidante)";
  return [
    { ragId: "NICE-NG88-2026-1.2.6", texte: "NFS pour toute patiente ayant des règles abondantes, en parallèle du traitement", force: NG88_FORCE.declaratif },
    { ragId: "NICE-NG88-2026-1.2.7", texte: "Bilan de coagulation (par exemple von Willebrand) à envisager si règles abondantes depuis la ménarche et antécédent personnel ou familial évocateur", force: NG88_FORCE.declaratif },
    { ragId: "NICE-NG88-2026-1.2.9", texte: "Pas de dosages hormonaux pour des règles abondantes", force: NG88_FORCE.negatif },
    { ragId: "NICE-NG88-2026-1.3.4", texte: "Hystéroscopie en consultation si l'histoire évoque un myome sous-muqueux, un polype ou une pathologie endométriale (saignements intermenstruels persistants, facteurs de risque)", force: NG88_FORCE.offer, pertinent: metro },
    { ragId: "NICE-NG88-2026-1.3.10", texte: "Biopsie d'endomètre lors de l'hystéroscopie à envisager si risque élevé de pathologie endométriale (saignements intermenstruels ou irréguliers persistants, saignements rares et abondants avec obésité ou SOPK, tamoxifène, échec du traitement)", force: NG88_FORCE.consider, pertinent: metro },
    { ragId: "NICE-NG88-2026-1.3.11", texte: "Prélèvement endométrial seulement au cours d'une hystéroscopie diagnostique ; pas de biopsie « à l'aveugle »", force: NG88_FORCE.negatifOffer },
    { ragId: "NICE-NG88-2026-1.3.13", texte: "Échographie endovaginale si dysménorrhée importante ou utérus augmenté de volume et sensible évoquant une adénomyose", force: NG88_FORCE.offer, pertinent: dysmen },
  ];
}

/** Forces NICE telles qu'elles figurent dans le RAG (convention offer / consider / do not). */
export const NG88_FORCE = {
  offer: "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice)",
  consider: "Conditionnelle - formulation NICE « consider » (bénéfice moins certain)",
  negatif: "Négative - formulation NICE « do not »",
  negatifOffer: "Négative - formulation NICE « do not offer »",
  declaratif: "Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider)",
} as const;

/** RCOG GTG 62 (2011), R002, grade C : LDH, AFP et hCG chez toute femme de moins de 40 ans avec une masse ovarienne complexe. */
export const RCOG_GTG62_MARQUEURS = { ragId: "RCOG-GTG62-2011-R002", force: "Grade C (RCOG)" } as const;

export type RappelMarqueurs = { echo: string; dosages: { id: string; label: string; date: string | null }[] };

/**
 * Rappel des marqueurs germinaux : femme de moins de 40 ans avec une masse annexielle à l'écho datée la plus récente.
 * Le caractère « complexe » de la masse est apprécié par le médecin ; on affiche la dernière date de chaque dosage.
 */
export function rappelMarqueursGerminaux(d: PatientSnapshot, age: number | null): RappelMarqueurs | null {
  if (age == null || age >= 40) return null;
  const echo = recents(d, (e) => e.kind === "echo" && (!!e.values?.masse || !!e.values?.orads))[0];
  if (!echo) return null;
  const derniere = (id: string) => recents(d, (e) => (e.values?.[id] ?? "") !== "")[0]?.date ?? null;
  return {
    echo: echo.date,
    dosages: [
      { id: "ldh", label: "LDH", date: derniere("ldh") },
      { id: "afp", label: "AFP", date: derniere("afp") },
      { id: "bhcg", label: "hCG", date: derniere("bhcg") },
    ],
  };
}

/** Catégories que le médecin peut retenir (PALM-COEIN ; L subdivisé en LSM et LO, FIGO-AUB-2018-STRUCTURE). */
export const PALM_RETENUES: { code: string; libelle: string }[] = [
  { code: "P", libelle: "Polype" },
  { code: "A", libelle: "Adénomyose" },
  { code: "LSM", libelle: "Léiomyome sous-muqueux" },
  { code: "LO", libelle: "Léiomyome, autre" },
  { code: "M", libelle: "Malignité et hyperplasie" },
  { code: "C", libelle: "Coagulopathie" },
  { code: "O", libelle: "Dysfonction ovulatoire" },
  { code: "E", libelle: "Endométriale" },
  { code: "I", libelle: "Iatrogène" },
  { code: "N", libelle: "Non classée ailleurs" },
];

/** Catégories retenues sur l'épisode « saignements » ouvert (null : aucun épisode ouvert). */
export const palmRetenues = (d: PatientSnapshot): string[] | null => episodeOuvert(d, "saignements")?.palmCoein ?? (episodeOuvert(d, "saignements") ? [] : null);

/** Enregistre les catégories retenues sur l'épisode « saignements » ouvert ; null s'il n'y en a pas. */
export function retenirPalm(d: PatientSnapshot, codes: string[]): Partial<PatientSnapshot> | null {
  if (!episodeOuvert(d, "saignements")) return null;
  const valides = PALM_RETENUES.map((c) => c.code).filter((c) => codes.includes(c));
  return {
    g_episodes: (d.g_episodes ?? []).map((e): EpisodeGynMotif =>
      e.motif === "saignements" && !e.closLe ? { ...e, palmCoein: valides } : e),
  };
}
