/**
 * Cycle de stimulation structuré (phase 3, incrément 4), sur le cycle PMA ouvert : consentements signés avant la
 * stimulation, jours de stimulation (produit, dose), monitorage échographique par ovaire, déclenchement (produit, dose,
 * heure exacte) avec une seule mesure de l'endomètre (ESHRE 2025, R082), plan d'injections. Aucune dose ni taille n'est
 * proposée : les valeurs sont celles saisies par le médecin ; les repères ESHRE restent affichés par le moteur PMA.
 */
import type { CyclePma, DeclenchementPma, JourStimulation, MonitoragePma, PatientSnapshot } from "@/types/domain";
import { cycleOuvert } from "./pma-cycle";

const dateValide = (d?: string) => !!d && /^\d{4}-\d{2}-\d{2}$/.test(d);
const nid = (p: string) => `${p}-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;

export const PRODUITS_DECLENCHEMENT: { value: DeclenchementPma["produit"]; label: string }[] = [
  { value: "hcg_recombinante", label: "hCG recombinante" },
  { value: "hcg_urinaire", label: "hCG urinaire" },
  { value: "agoniste", label: "Agoniste de la GnRH" },
  { value: "agoniste_hcg", label: "Agoniste de la GnRH et hCG" },
];

/** Applique une modification au cycle ouvert (null s'il n'y en a pas). */
function surCycleOuvert(d: PatientSnapshot, f: (c: CyclePma) => CyclePma | string): Partial<PatientSnapshot> | string {
  const c = cycleOuvert(d);
  if (!c) return "Aucun cycle ouvert.";
  const r = f(c);
  if (typeof r === "string") return r;
  return { pma_cycles: (d.pma_cycles ?? []).map((x) => (x.id === c.id ? r : x)) };
}

export function signerConsentements(d: PatientSnapshot, signeLe: string): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => {
    if (!dateValide(signeLe)) return "Date de signature invalide.";
    if ((c.jours ?? []).some((j) => j.date < signeLe)) return "Des jours de stimulation précèdent cette date.";
    return { ...c, consentementsSignesLe: signeLe };
  });
}

/** Ajoute un jour de stimulation ; refusé sans consentements signés à cette date. */
export function ajouterJourStimulation(d: PatientSnapshot, j: Omit<JourStimulation, "id">, id = nid("js")): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => {
    if (!c.consentementsSignesLe) return "Consentements non signés : la stimulation ne peut pas être enregistrée.";
    if (!dateValide(j.date)) return "Date invalide.";
    if (j.date < c.consentementsSignesLe) return "Ce jour précède la signature des consentements.";
    if (j.date < c.ouvertLe) return "Ce jour précède l'ouverture du cycle.";
    if (j.doseUI != null && (!Number.isFinite(j.doseUI) || j.doseUI < 0)) return "Dose invalide.";
    const jours = [...(c.jours ?? []).filter((x) => x.date !== j.date), { id, ...j }].sort((a, b) => (a.date < b.date ? -1 : 1));
    return { ...c, jours };
  });
}

export function retirerJourStimulation(d: PatientSnapshot, id: string): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => ({ ...c, jours: (c.jours ?? []).filter((x) => x.id !== id) }));
}

/**
 * Diamètres saisis « 18, 16, 12 » → nombres (mm). Une virgule entre deux chiffres est décimale (« 14,5 ») ; séparateurs :
 * virgule suivie d'un espace, point-virgule ou espace.
 */
export function lireDiametres(s: string): number[] | null {
  const parts = s.replace(/(\d),(\d)/g, "$1.$2").split(/[;,\s]+/).map((x) => x.trim()).filter(Boolean);
  const n = parts.map(Number);
  return n.every((x) => Number.isFinite(x) && x > 0 && x < 60) ? n.sort((a, b) => b - a) : null;
}

export function ajouterMonitorage(d: PatientSnapshot, m: Omit<MonitoragePma, "id">, id = nid("mo")): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => {
    if (!dateValide(m.date) || m.date < c.ouvertLe) return "Date invalide ou antérieure à l'ouverture du cycle.";
    const monitorages = [...(c.monitorages ?? []), { id, ...m }].sort((a, b) => (a.date < b.date ? -1 : 1));
    return { ...c, monitorages };
  });
}

export function retirerMonitorage(d: PatientSnapshot, id: string): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => ({ ...c, monitorages: (c.monitorages ?? []).filter((x) => x.id !== id) }));
}

export type Comptes = { ge10: number; ge14: number; ge18: number };
const compter = (f: number[]): Comptes => ({ ge10: f.filter((x) => x >= 10).length, ge14: f.filter((x) => x >= 14).length, ge18: f.filter((x) => x >= 18).length });

/** Nombre de follicules ≥ 10, ≥ 14 et ≥ 18 mm par ovaire et au total (paliers du cahier des charges, simple comptage). */
export function comptesFollicules(m: MonitoragePma): { D: Comptes; G: Comptes; total: Comptes } {
  return { D: compter(m.folliculesD), G: compter(m.folliculesG), total: compter([...m.folliculesD, ...m.folliculesG]) };
}

export function definirDeclenchement(d: PatientSnapshot, t: DeclenchementPma): Partial<PatientSnapshot> | string {
  return surCycleOuvert(d, (c) => {
    if (!PRODUITS_DECLENCHEMENT.some((p) => p.value === t.produit)) return "Choisissez le produit.";
    if (!t.dose.trim()) return "Indiquez la dose administrée.";
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(t.heure)) return "Indiquez la date et l'heure exactes.";
    if (t.heure.slice(0, 10) < c.ouvertLe) return "Le déclenchement précède l'ouverture du cycle.";
    if (t.endometreMm != null && !(t.endometreMm > 0 && t.endometreMm < 40)) return "Épaisseur de l'endomètre invalide.";
    return { ...c, declenchement: { ...t, dose: t.dose.trim() } };
  });
}

export type LignePlan = { date: string; produit: string; dose: string };

/** Plan d'injections du cycle : jours saisis, puis déclenchement à l'heure exacte. */
export function planInjections(c: CyclePma): LignePlan[] {
  const lignes: LignePlan[] = (c.jours ?? []).flatMap((j) => {
    const out: LignePlan[] = [];
    if (j.gonadotrophine || j.doseUI != null) out.push({ date: j.date, produit: j.gonadotrophine || "Gonadotrophine", dose: j.doseUI != null ? `${j.doseUI} UI` : "" });
    if (j.autres) out.push({ date: j.date, produit: j.autres, dose: "" });
    return out;
  });
  if (c.declenchement) {
    const p = PRODUITS_DECLENCHEMENT.find((x) => x.value === c.declenchement!.produit)?.label ?? c.declenchement.produit;
    lignes.push({ date: c.declenchement.heure.replace("T", " à "), produit: `Déclenchement : ${p}`, dose: c.declenchement.dose });
  }
  return lignes;
}
