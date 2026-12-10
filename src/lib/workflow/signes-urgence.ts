/**
 * Signes d'urgence saisis au dossier : les données dont les urgences du moteur clinique Python ont besoin et que le
 * dossier ne recueillait pas (matrice docs/moteur-regles/03-couverture-adaptateur.md). Chaque signe porte l'identifiant
 * de la variable du moteur ; le libellé reprend celui du dictionnaire du moteur (moteur/data/clinical_engine/variables.json).
 *
 * Une réponse est horodatée. Le moteur Python applique la durée de validité de la variable (1 jour : retenue jusqu'au
 * lendemain ; 2 jours pour la prééclampsie sévère). Le moteur TypeScript et la carte sont plus stricts : seulement le
 * jour de la saisie ; une réponse plus ancienne est affichée « à réévaluer ».
 * Aucune déduction : « non » n'est jamais posé par défaut, une case vide reste « non évaluée ».
 */
import type { PatientSnapshot } from "@/types/domain";

export type ContexteUrgence = "grossesse" | "post_partum" | "hors_grossesse";

export type SigneUrgence = {
  /** Variable du moteur clinique Python. */
  id: string;
  libelle: string;
  aide?: string;
  contextes: ContexteUrgence[];
  /** Règle(s) du moteur alimentées (pour l'information du médecin). */
  regles: string[];
};

export const SIGNES_URGENCE: SigneUrgence[] = [
  { id: "haemodynamically_unstable", libelle: "Instabilité hémodynamique", aide: "évaluation clinique", contextes: ["grossesse", "post_partum", "hors_grossesse"], regles: ["OB-GDG-HEMO-001"] },
  { id: "early_pregnancy_consultation", libelle: "Consultation pour un problème de début de grossesse", contextes: ["grossesse"], regles: ["OB-GDG-HEMO-001"] },
  { id: "significant_pain_or_bleeding_concern", libelle: "Douleur ou saignement inquiétants", aide: "intensité jugée préoccupante", contextes: ["grossesse"], regles: ["OB-GDG-HEMO-001"] },
  { id: "antepartum_haemorrhage", libelle: "Hémorragie anténatale", contextes: ["grossesse"], regles: ["OB-HAN-COMP-001"] },
  { id: "maternal_compromise", libelle: "Retentissement maternel", aide: "évaluation clinique", contextes: ["grossesse"], regles: ["OB-HAN-COMP-001"] },
  { id: "fetal_compromise", libelle: "Retentissement fœtal", aide: "évaluation clinique", contextes: ["grossesse"], regles: ["OB-HAN-COMP-001"] },
  { id: "cord_prolapse", libelle: "Procidence du cordon", contextes: ["grossesse"], regles: ["OB-PROCID-001"] },
  { id: "preeclampsia_severe", libelle: "Prééclampsie sévère", aide: "définition NICE NG133", contextes: ["grossesse"], regles: ["OB-PE-SEV-001"] },
  { id: "eclampsia", libelle: "Éclampsie", aide: "crise convulsive", contextes: ["grossesse", "post_partum"], regles: ["OB-ECLAMP-001"] },
  { id: "postpartum_haemorrhage", libelle: "Hémorragie du post-partum", contextes: ["post_partum"], regles: ["OB-HPP-001"] },
  { id: "infection_suspected_or_confirmed", libelle: "Infection suspectée ou confirmée", contextes: ["grossesse", "post_partum", "hors_grossesse"], regles: ["OB-SEPSIS-001"] },
  { id: "organ_dysfunction", libelle: "Dysfonction d'organe", aide: "évaluation clinique", contextes: ["grossesse", "post_partum", "hors_grossesse"], regles: ["OB-SEPSIS-001"] },
  { id: "adnexal_torsion_suspected", libelle: "Torsion d'annexe suspectée", contextes: ["grossesse", "post_partum", "hors_grossesse"], regles: ["GY-TORSION-001"] },
];

export const SIGNE_PAR_ID = new Map(SIGNES_URGENCE.map((s) => [s.id, s]));

/** Contexte du dossier : grossesse en cours, post-partum (accouchement validé), ou hors grossesse. */
export function contexteUrgence(d: PatientSnapshot): ContexteUrgence {
  if (d.specialite !== "obst") return "hors_grossesse";
  if (d.o_accouchement?.valideLe) return "post_partum";
  if (d.o_episode_cloture) return "hors_grossesse";
  return "grossesse";
}

export const jourDe = (iso: string) => iso.slice(0, 10);

/** Signes à afficher : ceux du contexte, plus tout signe déjà renseigné (jamais masqué une fois saisi). */
export function signesAffiches(d: PatientSnapshot): SigneUrgence[] {
  const ctx = contexteUrgence(d);
  const saisis = d.ec_signes_urgence ?? {};
  return SIGNES_URGENCE.filter((s) => s.contextes.includes(ctx) || saisis[s.id]);
}

/** Enregistre (ou efface, avec null) la réponse à un signe, horodatée. */
export function saisirSigne(d: PatientSnapshot, id: string, v: "oui" | "non" | null, le = new Date()): Partial<PatientSnapshot> {
  if (!SIGNE_PAR_ID.has(id)) return {};
  const next = { ...(d.ec_signes_urgence ?? {}) };
  if (v) next[id] = { v, le: le.toISOString() };
  else delete next[id];
  return { ec_signes_urgence: next };
}

/** Réponse valable à la date donnée (saisie le jour même), sinon null. */
export function signeDuJour(d: PatientSnapshot, id: string, asOf: string): "oui" | "non" | null {
  const s = d.ec_signes_urgence?.[id];
  return s && (s.v === "oui" || s.v === "non") && jourDe(s.le) === asOf ? s.v : null;
}
