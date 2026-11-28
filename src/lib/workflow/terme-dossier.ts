/**
 * Pont entre le terme tracé (TermeObstetrical) et les champs historiques du dossier lus par les scores, les alertes,
 * le bandeau, les documents et Hawae : `o_ddr` reçoit la date d'origine RETENUE (la DDR réelle reste dans le terme
 * tracé), `o_terme` le terme du jour au format « 28 SA + 3j », `o_dpa` la DPA. Ainsi, une redatation choisie par le
 * médecin s'applique partout, et le terme ne vieillit plus entre deux saisies.
 */
import type { PatientSnapshot } from "@/types/domain";
import { JOURS_DPA, ajouterJours, creerTerme, modifierTerme, termeA, type SaisieTerme } from "./terme";
import type { TermeObstetrical } from "./types";

/** « 12+3 », « 12 SA + 3 j », « 12 » → jours. */
export function lireTermeSaisi(s: string | undefined): number | null {
  const m = (s ?? "").trim().match(/^(\d{1,2})\s*(?:SA)?\s*(?:\+\s*([0-6])\s*j?)?$/i);
  return m ? Number(m[1]) * 7 + Number(m[2] ?? 0) : null;
}

/** Saisie initiale du terme à partir du dossier (conception déduite de l'ancien « mode de conception »). */
function saisieInitiale(d: PatientSnapshot, patch: Partial<SaisieTerme>): SaisieTerme {
  const pma = /fiv|icsi/i.test(d.o_concept ?? "");
  const base: SaisieTerme = {
    // Dossier existant : la DDR déjà saisie est reprise (certitude inconnue tant que le médecin ne l'a pas précisée).
    ...(d.o_ddr ? { ddr: d.o_ddr.slice(0, 10) } : {}),
    ddrCertitude: "inconnue",
    conception: pma ? "pma" : "spontanee",
    retenu: "ddr",
    ...patch,
  };
  if (!base.ddr && base.conception === "pma") base.retenu = "pma";
  return base;
}

/**
 * Applique une modification du terme et renvoie le correctif du dossier (terme tracé + champs historiques à jour).
 * Crée le terme s'il n'existe pas encore. Lève une erreur si la base retenue n'est pas renseignée.
 */
export function appliquerTerme(
  d: PatientSnapshot,
  patch: Partial<SaisieTerme>,
  par: string,
  motif?: string,
): Partial<PatientSnapshot> {
  const t: TermeObstetrical = d.o_terme_obst ? modifierTerme(d.o_terme_obst, patch, par, motif) : creerTerme(saisieInitiale(d, patch), par);
  return { o_terme_obst: t, ...synchroniserTermeDossier({ ...d, o_terme_obst: t }) };
}

const formatLegacy = (sa: number, j: number) => `${sa} SA + ${j}j`;

/** Correctif à appliquer au dossier pour que les champs historiques reflètent le terme du jour (vide si déjà à jour). */
export function synchroniserTermeDossier(d: PatientSnapshot, aujourdhui = new Date().toISOString()): Partial<PatientSnapshot> {
  const t = d.o_terme_obst;
  const origine = t?.dateOrigineSA ?? (d.o_ddr ? d.o_ddr.slice(0, 10) : null);
  if (!origine) return {};
  const terme = termeA(origine, aujourdhui);
  const cible: Partial<PatientSnapshot> = {
    o_ddr: origine,
    o_dpa: t?.dpa ?? ajouterJours(origine, JOURS_DPA),
    o_terme: terme ? formatLegacy(terme.sa, terme.j) : "",
  };
  const patch: Partial<PatientSnapshot> = {};
  for (const [k, v] of Object.entries(cible) as [keyof PatientSnapshot, string][]) {
    if ((d[k] ?? "") !== v) Object.assign(patch, { [k]: v });
  }
  return patch;
}
