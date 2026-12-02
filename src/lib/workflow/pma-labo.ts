/**
 * Laboratoire PMA (phase 3, incrément 5), sur le cycle ouvert : ponction, fécondation, embryons à identifiant unique,
 * observations (clivage ; score de Gardner du blastocyste selon le consensus d'Istanbul 2025, table 9), devenir
 * (transfert, vitrification avec support et localisation, écarté) et double vérification des étapes critiques
 * (ESHRE LAB 2026, T11 et T12 : deux personnes distinctes ; une discordance appelle l'escalade). Aucun classement n'est
 * calculé à la place de l'embryologiste : l'application enregistre et contrôle la cohérence.
 */
import type {
  CyclePma,
  DevenirEmbryon,
  EmbryonPma,
  FecondationPma,
  ObservationEmbryon,
  PatientSnapshot,
  PonctionPma,
  VerificationLabo,
} from "@/types/domain";
import { cycleOuvert } from "./pma-cycle";

/** Étapes critiques soumises à double vérification, avec leur libellé. */
export const ETAPES_VERIFICATION: { value: VerificationLabo["etape"]; label: string }[] = [
  { value: "ponction", label: "Ponction" },
  { value: "preparation_sperme", label: "Préparation du sperme" },
  { value: "fecondation", label: "Fécondation" },
  { value: "transfert", label: "Transfert" },
  { value: "vitrification", label: "Vitrification" },
  { value: "rechauffement", label: "Réchauffement" },
];

type R = Partial<PatientSnapshot> | string;
const dateValide = (d?: string) => !!d && /^\d{4}-\d{2}-\d{2}$/.test(d);
const entier = (n?: number) => n == null || (Number.isInteger(n) && n >= 0);

function surCycle(d: PatientSnapshot, f: (c: CyclePma) => CyclePma | string): R {
  const c = cycleOuvert(d);
  if (!c) return "Aucun cycle ouvert.";
  const r = f(c);
  return typeof r === "string" ? r : { pma_cycles: (d.pma_cycles ?? []).map((x) => (x.id === c.id ? r : x)) };
}

const surEmbryon = (d: PatientSnapshot, id: string, f: (e: EmbryonPma, c: CyclePma) => EmbryonPma | string): R =>
  surCycle(d, (c) => {
    const e = (c.embryons ?? []).find((x) => x.id === id);
    if (!e) return "Embryon introuvable.";
    const r = f(e, c);
    return typeof r === "string" ? r : { ...c, embryons: (c.embryons ?? []).map((x) => (x.id === id ? r : x)) };
  });

export function enregistrerPonction(d: PatientSnapshot, p: PonctionPma): R {
  return surCycle(d, (c) => {
    if (!dateValide(p.date) || p.date < c.ouvertLe) return "Date de ponction invalide ou antérieure à l'ouverture du cycle.";
    if (c.declenchement && p.date < c.declenchement.heure.slice(0, 10)) return "La ponction précède le déclenchement.";
    if (![p.ovocytes, p.mii, p.mi, p.gv, p.degeneres].every(entier)) return "Les nombres d'ovocytes doivent être des entiers positifs.";
    if ((p.mii ?? 0) + (p.mi ?? 0) + (p.gv ?? 0) + (p.degeneres ?? 0) > p.ovocytes) return "MII + MI + GV + dégénérés dépasse le nombre d'ovocytes recueillis.";
    if ((c.embryons ?? []).length > p.ovocytes) return "Plus d'embryons enregistrés que d'ovocytes recueillis.";
    return { ...c, ponction: p };
  });
}

export function enregistrerFecondation(d: PatientSnapshot, f: FecondationPma): R {
  return surCycle(d, (c) => {
    if (!c.ponction) return "Enregistrez d'abord la ponction.";
    if (!dateValide(f.date) || f.date < c.ponction.date) return "La fécondation ne peut pas précéder la ponction.";
    return { ...c, fecondation: f };
  });
}

/** Identifiant unique d'un embryon : dossier, cycle, rang sur deux chiffres. */
export const idEmbryon = (patientId: string, cycleId: string, rang: number) => `${patientId}-${cycleId}-E${String(rang).padStart(2, "0")}`;

/** Crée n embryons (rangs consécutifs) ; jamais plus que d'ovocytes recueillis. */
export function creerEmbryons(d: PatientSnapshot, n: number): R {
  return surCycle(d, (c) => {
    if (!c.fecondation || !c.ponction) return "Enregistrez d'abord la ponction et la fécondation.";
    if (!Number.isInteger(n) || n < 1) return "Nombre d'embryons invalide.";
    const existants = c.embryons ?? [];
    if (existants.length + n > c.ponction.ovocytes) return "Plus d'embryons que d'ovocytes recueillis.";
    const debut = existants.reduce((m, e) => Math.max(m, e.rang), 0);
    const nouveaux: EmbryonPma[] = Array.from({ length: n }, (_, i) => ({ id: idEmbryon(d.id, c.id, debut + i + 1), rang: debut + i + 1, observations: [] }));
    return { ...c, embryons: [...existants, ...nouveaux] };
  });
}

export function definirPn(d: PatientSnapshot, id: string, pn: NonNullable<EmbryonPma["pn"]>): R {
  return surEmbryon(d, id, (e) => ({ ...e, pn }));
}

const GRADES = ["A", "B", "C", "D"];

export function ajouterObservation(d: PatientSnapshot, id: string, o: ObservationEmbryon): R {
  return surEmbryon(d, id, (e, c) => {
    if (!Number.isInteger(o.jour) || o.jour < 1 || o.jour > 7) return "Jour d'observation de J1 à J7.";
    if (!dateValide(o.date) || (c.fecondation && o.date < c.fecondation.date)) return "Date d'observation invalide ou antérieure à la fécondation.";
    if (!entier(o.cellules)) return "Nombre de cellules invalide.";
    if (o.fragmentationPct != null && !(o.fragmentationPct >= 0 && o.fragmentationPct <= 100)) return "Fragmentation de 0 à 100 %.";
    if (o.expansion != null && ![1, 2, 3, 4, 5, 6].includes(o.expansion)) return "Expansion de 1 à 6 (consensus d'Istanbul 2025, table 9).";
    if ((o.icm && !GRADES.includes(o.icm)) || (o.te && !GRADES.includes(o.te))) return "Grades ICM et TE de A à D.";
    if ((o.icm || o.te) && o.expansion == null) return "Indiquez le stade d'expansion avec les grades ICM et TE.";
    const observations = [...e.observations.filter((x) => x.jour !== o.jour), o].sort((a, b) => a.jour - b.jour);
    return { ...e, observations };
  });
}

export function definirDevenir(d: PatientSnapshot, id: string, v: DevenirEmbryon): R {
  return surEmbryon(d, id, (e, c) => {
    if (!dateValide(v.date) || (c.fecondation && v.date < c.fecondation.date)) return "Date invalide.";
    if (v.statut === "vitrifie" && (!v.support?.trim() || !v.localisation?.trim())) return "Vitrification : indiquez le support et la localisation.";
    return { ...e, devenir: { ...v, ...(v.support ? { support: v.support.trim() } : {}), ...(v.localisation ? { localisation: v.localisation.trim() } : {}) } };
  });
}

/** Double vérification : deux personnes distinctes, embryons existants ; consignée même si discordante. */
export function ajouterVerification(d: PatientSnapshot, v: Omit<VerificationLabo, "id">, id = `ver-${Date.now().toString(36)}`): R {
  return surCycle(d, (c) => {
    const o1 = v.operateur1.trim(), o2 = v.operateur2.trim();
    if (!o1 || !o2) return "Indiquez les deux personnes qui vérifient.";
    if (o1.toLowerCase() === o2.toLowerCase()) return "La double vérification exige deux personnes distinctes.";
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(v.le)) return "Indiquez la date et l'heure.";
    const ids = new Set((c.embryons ?? []).map((e) => e.id));
    if ((v.embryons ?? []).some((e) => !ids.has(e))) return "Embryon inconnu dans la vérification.";
    return { ...c, verifications: [...(c.verifications ?? []), { id, ...v, operateur1: o1, operateur2: o2 }] };
  });
}

/** Score de Gardner « 4AB » (expansion, ICM, TE) ; null sans stade d'expansion. */
export function scoreGardner(o?: ObservationEmbryon): string | null {
  if (!o?.expansion) return null;
  return `${o.expansion}${o.icm ?? ""}${o.te ?? ""}`;
}

/** Récapitulatif du laboratoire pour le cycle. */
export function recapLabo(c: CyclePma) {
  const em = c.embryons ?? [];
  const derniere = (e: EmbryonPma) => e.observations.at(-1);
  return {
    ovocytes: c.ponction?.ovocytes ?? null,
    mii: c.ponction?.mii ?? null,
    embryons: em.length,
    deuxPn: em.filter((e) => e.pn === "2PN").length,
    blastocystes: em.filter((e) => (derniere(e)?.expansion ?? 0) >= 1).length,
    transferes: em.filter((e) => e.devenir?.statut === "transfere").length,
    vitrifies: em.filter((e) => e.devenir?.statut === "vitrifie").length,
    ecartes: em.filter((e) => e.devenir?.statut === "ecarte").length,
    discordances: (c.verifications ?? []).filter((v) => !v.concordant).length,
  };
}
