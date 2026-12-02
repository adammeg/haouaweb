import type { PatientSnapshot, Specialty } from "@/types/domain";
import type { WaitingStatus } from "@/types/modules";

export const WR_MOTIFS = [
  "Consultation",
  "Suivi de grossesse",
  "Échographie",
  "Urgence",
  "Post-opératoire",
  "Bilan",
] as const;

export const NEW_PATIENT_MOTIFS = [
  "Suivi de grossesse",
  "Douleur pelvienne",
  "Métrorragies",
  "Infertilité",
  "Contraception",
  "Bilan gynécologique",
] as const;

export function specialtyFromMotif(motif: string): Specialty {
  const m = motif.toLowerCase();
  if (
    m.includes("grossesse") ||
    m.includes("obstét") ||
    m.includes("obst")
  ) {
    return "obst";
  }
  if (m.includes("infertil") || m.includes("fiv") || m.includes("amp")) {
    return "inf";
  }
  return "gyn";
}

export function findPatientByIdentity(
  patients: Record<string, PatientSnapshot>,
  nom: string,
  prenom: string,
): PatientSnapshot | undefined {
  const n = nom.trim().toLowerCase();
  const pr = prenom.trim().toLowerCase();
  if (!n || !pr) return undefined;
  return Object.values(patients).find(
    (p) =>
      (p.nom ?? "").trim().toLowerCase() === n &&
      (p.prenom ?? "").trim().toLowerCase() === pr,
  );
}

const plier = (s: string) =>
  s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();

/**
 * Dossiers existants proposés pendant la saisie d'une arrivée (audit UX du 02/12/2026, lot 2) : nom et prénom saisis
 * sont cherchés au début des nom et prénom, sans accents ni casse. Rien n'est proposé avant 2 lettres.
 */
export function suggestionsArrivee(
  patients: Record<string, PatientSnapshot>,
  nom: string,
  prenom: string,
  max = 5,
): PatientSnapshot[] {
  const n = plier(nom);
  const pr = plier(prenom);
  if (n.length + pr.length < 2) return [];
  return Object.values(patients)
    .filter((p) => {
      const pn = plier(p.nom ?? "");
      const pp = plier(p.prenom ?? "");
      return (!n || pn.startsWith(n)) && (!pr || pp.startsWith(pr));
    })
    .sort((a, b) => (a.nom ?? "").localeCompare(b.nom ?? "", "fr") || (a.prenom ?? "").localeCompare(b.prenom ?? "", "fr"))
    .slice(0, max);
}

export function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

export function currentTimeHm(): string {
  return new Date().toTimeString().slice(0, 5);
}

export function minutesWaitingLabel(arrivalIso: string): string {
  const m = Math.floor((Date.now() - new Date(arrivalIso).getTime()) / 60000);
  if (m < 1) return "<1 min";
  if (m < 60) return `${m} min`;
  const h = Math.floor(m / 60);
  const r = m % 60;
  return `${h}h${String(r).padStart(2, "0")}`;
}

export function arrivalIso(date: string, arrivalTime: string): string {
  return new Date(`${date}T${arrivalTime}:00`).toISOString();
}

export const STATUS_SORT: Record<WaitingStatus, number> = {
  in_consult: 0,
  waiting: 1,
  done: 2,
  cancelled: 3,
};

/**
 * En-tête de la salle d'attente. Le nom de l'établissement vient du profil praticien ; sans nom renseigné, l'heure
 * s'affiche seule (audit UX du 02/12/2026 : plus de « Votre Établissement » générique).
 */
export function formatWrDateFr(d = new Date(), etablissement = ""): {
  title: string;
  sub: string;
} {
  const days = [
    "Dimanche",
    "Lundi",
    "Mardi",
    "Mercredi",
    "Jeudi",
    "Vendredi",
    "Samedi",
  ];
  const months = [
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
  ];
  return {
    title: `${days[d.getDay()]} ${d.getDate()} ${months[d.getMonth()]} ${d.getFullYear()}`,
    sub: `${d.toLocaleTimeString("fr-FR", {
      hour: "2-digit",
      minute: "2-digit",
    })}${etablissement.trim() ? ` — ${etablissement.trim()}` : ""}`,
  };
}
