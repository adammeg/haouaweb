/**
 * Biologie attendue pendant la grossesse, pilotée par le terme (§ 6.4). Référentiel retenu par le médecin le 29/11/2026 :
 * sources françaises (HAS 2016, ANAES 2001, CNGOF-SFD 2010), ajoutées au RAG. Chaque examen pointe vers son unité du RAG,
 * vérifiée par `tests/workflow-calendrier-bio.test.mjs`. Un examen dont la seule source n'est pas française le dit.
 *
 * Mois de grossesse (HAS) → SA : mois n = de 2 + 4,33 × (n - 1) à 2 + 4,33 × n SA (conversion arithmétique depuis la
 * conception, 6e mois = 23,6 à 28 SA). Convention de calcul, pas un seuil clinique.
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";

export type Condition = "toujours" | "rh_negatif" | "toxo_non_immune" | "rubeole_non_immune" | "groupe_incomplet" | "facteurs_dg" | "facteurs_anemie";

export type ExamenAttendu = {
  id: string;
  libelle: string;
  /** Analyses des examens datés qui valent réalisation (une suffit). */
  analyses: string[];
  /** Fenêtre en SA (bornes incluses). */
  debutSa: number;
  finSa: number;
  condition: Condition;
  niveau: "obligatoire" | "systematique" | "eventuel";
  ragId: string;
  source: string;
  remarque?: string;
  /** Examen daté de ce type (biologie par défaut). */
  kind?: "bio" | "echo";
  /** Champ date d'un module à part (Morpho T2) qui vaut réalisation. */
  dateChamp?: "t2_date";
};

export const mois = (n: number) => ({ debut: +(2 + 4.33 * (n - 1)).toFixed(1), fin: +(2 + 4.33 * n).toFixed(1) });

const HAS = "HAS 2016";
export const EXAMENS_ATTENDUS: ExamenAttendu[] = [
  // 1re consultation (avant 10 SA recommandé ; bilan à faire avant la 2e, < 15 SA) — encadré 4
  { id: "groupe", libelle: "Groupe sanguin ABO, Rh complet, Kell", analyses: ["groupe"], debutSa: 0, finSa: 15, condition: "groupe_incomplet", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4`, remarque: "Si pas de carte de groupe complète (2 déterminations)." },
  { id: "rai_t1", libelle: "RAI", analyses: ["rai"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4` },
  { id: "toxo_t1", libelle: "Toxoplasmose", analyses: ["toxo"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4`, remarque: "En l'absence de document écrit d'immunité." },
  { id: "rubeole_t1", libelle: "Rubéole", analyses: ["rubeole"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4`, remarque: "En l'absence de document écrit d'immunité." },
  { id: "syphilis", libelle: "Syphilis", analyses: ["syphilis"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4` },
  { id: "hbs", libelle: "Antigène HBs", analyses: ["hbs"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-1", source: `${HAS}, encadré 4` },
  { id: "vih", libelle: "Sérologie VIH 1 et 2", analyses: ["vih"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "systematique", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-2", source: `${HAS}, encadré 4` },
  { id: "ecbu_t1", libelle: "ECBU", analyses: ["ecbu"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "eventuel", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-3", source: `${HAS}, encadré 4` },
  { id: "hemogramme_t1", libelle: "Hémogramme", analyses: ["hb"], debutSa: 0, finSa: 15, condition: "facteurs_anemie", niveau: "eventuel", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-3", source: `${HAS}, encadré 4`, remarque: "En cas de facteurs de risque d'anémie (ration insuffisante, peu variée, sans aliments d'origine animale) : non recueillis, à juger." },
  { id: "gaj_t1", libelle: "Glycémie à jeun", analyses: ["gly"], debutSa: 0, finSa: 15, condition: "facteurs_dg", niveau: "systematique", ragId: "CNGOF-SFD-DG-2010-R05", source: "CNGOF-SFD 2010" },
  { id: "vhc", libelle: "Sérologie VHC", analyses: ["vhc"], debutSa: 0, finSa: 15, condition: "toujours", niveau: "eventuel", ragId: "CDC-STI-2021-K007", source: "CDC 2021 (États-Unis)", remarque: "Absente du calendrier HAS 2016." },
  // 2e consultation (< 15 SA) puis chaque mois — encadrés 6, 8 et 10
  { id: "rubeole_suivi", libelle: "Rubéole (si non immune)", analyses: ["rubeole"], debutSa: 10, finSa: 18, condition: "rubeole_non_immune", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E6-1", source: `${HAS}, encadré 6`, remarque: "Jusqu'à 18 SA." },
  ...[4, 5, 6, 7, 8, 9].map((n): ExamenAttendu => ({
    id: `toxo_m${n}`, libelle: `Toxoplasmose (si non immune), ${n}e mois`, analyses: ["toxo"], debutSa: mois(n).debut, finSa: mois(n).fin,
    condition: "toxo_non_immune", niveau: "obligatoire", ragId: n === 9 ? "HAS-SUIVI-GROSSESSE-2016-E10-1" : "HAS-SUIVI-GROSSESSE-2016-E8-04",
    source: `${HAS}, encadré ${n === 9 ? 10 : 8}`,
  })),
  { id: "hemogramme_m6", libelle: "Hémogramme, 6e mois", analyses: ["hb"], debutSa: mois(6).debut, finSa: mois(6).fin, condition: "toujours", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-05", source: `${HAS}, encadré 8` },
  { id: "rai_m6", libelle: "RAI, 6e mois", analyses: ["rai"], debutSa: mois(6).debut, finSa: mois(6).fin, condition: "rh_negatif", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-03", source: `${HAS}, encadré 8`, remarque: "Rh D négatif (et Rh positif avec passé transfusionnel)." },
  { id: "hgpo", libelle: "HGPO 75 g", analyses: ["hgpo0", "hgpo1", "hgpo2"], debutSa: 24, finSa: 28, condition: "facteurs_dg", niveau: "systematique", ragId: "CNGOF-SFD-DG-2010-R03", source: "CNGOF-SFD 2010" },
  { id: "anti_d_28", libelle: "Prophylaxie anti-D à 28 SA", analyses: [], debutSa: 28, finSa: 29, condition: "rh_negatif", niveau: "systematique", ragId: "NICE-NG201-2021-1.2.16", source: "NICE NG201 2021", remarque: "Les RPC CNGOF 2005 et 2017 (28 SA) ne sont pas dans le RAG ; non suivie dans les examens datés." },
  { id: "groupe_m8", libelle: "2e détermination du groupe sanguin (si non faite)", analyses: ["groupe"], debutSa: mois(8).debut, finSa: mois(8).fin, condition: "groupe_incomplet", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-02", source: `${HAS}, encadré 8` },
  { id: "rai_m8", libelle: "RAI, 8e mois", analyses: ["rai"], debutSa: mois(8).debut, finSa: mois(8).fin, condition: "rh_negatif", niveau: "obligatoire", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-03", source: `${HAS}, encadré 8`, remarque: "Sauf si une injection anti-D a été pratiquée à 28 SA." },
  { id: "echo_t1", libelle: "Échographie du 1er trimestre", analyses: ["lcc", "cn"], kind: "echo", debutSa: 11, finSa: 14, condition: "toujours", niveau: "systematique", ragId: "HAS-SUIVI-GROSSESSE-2016-E4-2", source: `${HAS}, encadré 4`, remarque: "Entre 11 et 13 SA + 6 jours." },
  { id: "echo_t2", libelle: "2e échographie", analyses: ["bip", "pc", "ca", "lf"], kind: "echo", dateChamp: "t2_date", debutSa: 20, finSa: 25, condition: "toujours", niveau: "systematique", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-06", source: `${HAS}, encadré 8` },
  { id: "echo_t3", libelle: "3e échographie", analyses: ["bip", "pc", "ca", "lf", "pfe"], kind: "echo", debutSa: 30, finSa: 35, condition: "toujours", niveau: "systematique", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-07", source: `${HAS}, encadré 8` },
  { id: "sgb", libelle: "Prélèvement vaginal, streptocoque B", analyses: ["sgb"], debutSa: 35, finSa: 38, condition: "toujours", niveau: "systematique", ragId: "HAS-SUIVI-GROSSESSE-2016-E8-08", source: `${HAS}, encadré 8`, remarque: "ANAES 2001 : 34 à 38 SA." },
];

export type EtatExamen = "fait" | "a_faire" | "en_retard" | "a_venir" | "non_concerne" | "a_verifier" | "optionnel";
export type ExamenEvalue = ExamenAttendu & { etat: EtatExamen; faitLe?: string; raison?: string };

const oui = (v?: string) => v === "oui";

/** Contexte tiré du dossier : `null` = inconnu (l'examen est alors « à vérifier » plutôt qu'omis). */
export function contexteBio(d: PatientSnapshot, examens: ExamEntry[] = d.examens ?? []) {
  const grp = (d.o_grp ?? "").trim();
  const rhNeg = !grp || grp === "Inconnu" ? null : grp.endsWith("-");
  const toxo = d.o_toxo ? d.o_toxo === "Non immune" ? true : d.o_toxo === "Immune" ? false : null : null;
  const rub = d.o_rubeo ? d.o_rubeo === "Non immune" ? true : d.o_rubeo === "Immune" ? false : null : null;
  const age = d.ddn ? (Date.now() - Date.parse(d.ddn)) / (365.25 * 864e5) : null;
  const imc = d.imc ? Number(d.imc.replace(",", ".")) : null;
  // CNGOF-SFD 2010 : âge ≥ 35 ans, IMC ≥ 25, diabète d'un apparenté au 1er degré, ATCD de DG ou d'enfant macrosome
  const fdg = [age == null ? null : age >= 35, imc == null || Number.isNaN(imc) ? null : imc >= 25, d.fam_diabete ? oui(d.fam_diabete) : null, d.o_atcd_dg ? oui(d.o_atcd_dg) : null];
  const facteursDg = fdg.some((x) => x === true) ? true : fdg.every((x) => x === false) ? false : null;
  // Carte de groupe complète = 2 déterminations (HAS 2016) : comptées dans les examens datés.
  const determinations = examens.filter((x) => x.kind === "bio" && (x.values?.groupe ?? "") !== "").length;
  return { rhNeg, toxoNonImmune: toxo, rubeoleNonImmune: rub, facteursDg, groupeIncomplet: determinations < 2 };
}

function concerne(c: Condition, ctx: ReturnType<typeof contexteBio>): boolean | null {
  switch (c) {
    case "toujours": return true;
    case "rh_negatif": return ctx.rhNeg;
    case "toxo_non_immune": return ctx.toxoNonImmune;
    case "rubeole_non_immune": return ctx.rubeoleNonImmune;
    case "facteurs_dg": return ctx.facteursDg;
    case "groupe_incomplet": return ctx.groupeIncomplet;
    case "facteurs_anemie": return null;
  }
}

/** Semaines d'aménorrhée à une date, depuis la date d'origine retenue (o_ddr). */
function saA(ddr: string, date: string): number | null {
  const a = Date.parse(ddr), b = Date.parse(date);
  return Number.isFinite(a) && Number.isFinite(b) ? (b - a) / (7 * 864e5) : null;
}

export function evaluerBiologie(d: PatientSnapshot, saActuel: number | null, examens: ExamEntry[] = d.examens ?? []): ExamenEvalue[] {
  const ctx = contexteBio(d, examens);
  return EXAMENS_ATTENDUS.map((e) => {
    const c = concerne(e.condition, ctx);
    if (c === false) return { ...e, etat: "non_concerne" as const };
    if (!e.analyses.length) return { ...e, etat: "a_verifier" as const, raison: "Non suivi dans les examens datés" };
    const dansFenetre = (date: string) => !d.o_ddr || (() => { const s = saA(d.o_ddr!, date); return s == null || (s >= e.debutSa - 1 && s <= e.finSa + 1); })();
    const faits = examens.filter((x) => x.kind === (e.kind ?? "bio") && e.analyses.some((a) => (x.values?.[a] ?? "") !== "") && dansFenetre(x.date))
      .map((x) => x.date);
    const dateModule = e.dateChamp ? d[e.dateChamp] : undefined;
    if (dateModule && /^\d{4}-\d{2}-\d{2}/.test(dateModule) && dansFenetre(dateModule)) faits.push(dateModule);
    if (faits.length) return { ...e, etat: "fait" as const, faitLe: faits.sort().at(-1) };
    if (c === null) return { ...e, etat: "a_verifier" as const, raison: "Condition non renseignée dans le dossier" };
    if (saActuel == null) return { ...e, etat: "a_venir" as const };
    if (saActuel > e.finSa) return { ...e, etat: e.niveau === "eventuel" ? ("optionnel" as const) : ("en_retard" as const) };
    if (saActuel >= e.debutSa) return { ...e, etat: "a_faire" as const };
    return { ...e, etat: "a_venir" as const };
  });
}
