import type { ScoreResult } from "./types";

/**
 * Facteurs de risque d'hémorragie du post-partum : NICE NG235 (2026), aligné le 30/11/2026 sur décision du médecin
 * (remplace la grille CMQCC, absente du RAG). NICE donne une liste sans niveaux : avant le travail (1.10.29), pendant le
 * travail (1.10.30), antidépresseurs ISRS / IRSNa le mois précédant (1.10.31) ; conduite 1.10.29 et 1.10.32.
 */

export const FACTEURS_HPP_ANTENATAUX = [
  { id: "atcd_hpp", libelle: "Antécédent d'HPP > 1 000 mL ou transfusée" },
  { id: "accreta", libelle: "Spectre du placenta accreta" },
  { id: "preeclampsie", libelle: "Prééclampsie" },
  { id: "hb_bas", libelle: "Hémoglobine < 85 g/L au début du travail" },
  { id: "imc_35", libelle: "IMC > 35 kg/m²" },
  { id: "multiparite", libelle: "Grande multiparité (parité ≥ 4)" },
  { id: "hemorragie_antepartum", libelle: "Hémorragie antépartum ou hématome rétroplacentaire" },
  { id: "surdistension", libelle: "Surdistension utérine (grossesse multiple, hydramnios)" },
  { id: "anomalie_uterine", libelle: "Anomalie utérine (par exemple fibromes)" },
  { id: "placenta_bas", libelle: "Placenta bas inséré" },
] as const;

export const FACTEURS_HPP_TRAVAIL = [
  { id: "declenchement", libelle: "Déclenchement ou direction du travail (ocytocine ou prostaglandines)" },
  { id: "travail_prolonge", libelle: "Première ou deuxième phase du travail prolongée" },
  { id: "sepsis", libelle: "Sepsis" },
  { id: "ocytocine", libelle: "Ocytocine pendant le travail" },
  { id: "travail_precipite", libelle: "Travail précipité" },
  { id: "instrumental", libelle: "Extraction par forceps ou ventouse" },
  { id: "cesarienne", libelle: "Césarienne" },
  { id: "dystocie_epaules", libelle: "Dystocie des épaules" },
  { id: "retention_placentaire", libelle: "Délivrance retardée" },
] as const;

export type HPPInput = { facteurs: string[]; isrs: boolean };

export const HPP_DEFAULT: HPPInput = { facteurs: [], isrs: false };

export function calcHPP(input: HPPInput): ScoreResult {
  const ante = FACTEURS_HPP_ANTENATAUX.filter((f) => input.facteurs.includes(f.id));
  const travail = FACTEURS_HPP_TRAVAIL.filter((f) => input.facteurs.includes(f.id));
  const total = ante.length + travail.length;
  const details: { label: string; value: string }[] = [...ante.map((f) => ({ label: "Avant le travail", value: f.libelle })), ...travail.map((f) => ({ label: "Pendant le travail", value: f.libelle }))];
  if (input.isrs) details.push({ label: "Traitement", value: "ISRS ou IRSNa le mois précédant la naissance" });

  const lignes: string[] = [];
  if (ante.length) lignes.push("Conseiller l'accouchement dans une maternité de type obstétrical, où plus de traitements d'urgence sont disponibles (NICE NG235, 1.10.29).");
  if (total) lignes.push("Signaler ces facteurs dans le dossier et convenir avec la patiente d'un plan pour la délivrance (NICE NG235, 1.10.32).");
  if (travail.length) lignes.push("Poursuivre l'évaluation des facteurs pendant le travail, en tenant compte des facteurs antérieurs (NICE NG235, 1.10.30).");
  if (input.isrs) lignes.push("ISRS ou IRSNa le mois précédant la naissance : petite augmentation possible du risque, à intégrer à l'évaluation du risque hémorragique et thrombotique (NICE NG235, 1.10.31).");
  if (!lignes.length) lignes.push("Aucun facteur de la liste NICE NG235 coché. Continuer à évaluer les facteurs de risque pendant le travail (1.10.30).");

  return {
    value: total ? `${total} facteur${total > 1 ? "s" : ""}` : "Aucun facteur",
    raw: total,
    max: FACTEURS_HPP_ANTENATAUX.length + FACTEURS_HPP_TRAVAIL.length,
    level: total || input.isrs ? "medium" : "low",
    label: total ? `${total} facteur${total > 1 ? "s" : ""} de risque (NICE)` : "Aucun facteur de la liste NICE",
    interpretation: lignes.join("<br>"),
    details: details.length ? details : undefined,
  };
}
