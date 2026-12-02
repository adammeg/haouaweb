/**
 * Boucles ouvertes (phase 2, incrément 7) : ce qui aurait dû être fait et ne l'est pas, toutes patientes confondues.
 * Rien n'est inventé : chaque boucle vient d'une règle déjà sourcée de l'application (biologie de grossesse HAS 2016 /
 * ANAES 2001 / CNGOF-SFD 2010 ; col CNGOF 2025 / HAS 2019) ou d'une donnée saisie (examen daté sans résultat, rappel
 * manuel). « Sans contact depuis l'échéance » : ni consultation ni examen daté après la date due, sans délai arbitraire.
 * Le niveau d'urgence est un classement d'organisation (à valider par le médecin), pas un seuil clinique.
 */
import type { ConsultationEntry, PatientSnapshot, SuiviBoucle } from "@/types/domain";
import { evaluerBiologie } from "./calendrier-bio";
import { echeanceCol } from "./col";
import { termeA } from "./terme";
import { statutPrescription } from "./prescriptions";
import { bouclesPma } from "./pma-boucles";
import { BIO_PANELS, ECHO_PANELS, resultatAValider } from "@/lib/dossier/examens";

export type Urgence = "haute" | "moyenne" | "basse";
export type TypeBoucle = "bio_grossesse" | "col" | "pma" | "prescription" | "examen_sans_resultat" | "resultat_a_valider" | "rappel";

export type Boucle = {
  id: string;
  type: TypeBoucle;
  patientId?: string;
  patient: string;
  libelle: string;
  /** Date due (AAAA-MM-JJ). */
  echeance: string;
  retardJours: number;
  urgence: Urgence;
  source: string;
  ragId?: string;
  /** Ni consultation ni examen daté depuis l'échéance (patiente possiblement perdue de vue). */
  sansContact?: boolean;
  /** Rendez-vous à venir au même nom (texte libre de l'agenda, information seulement). */
  rdvPrevu?: string;
};

export const LIBELLE_TYPE: Record<TypeBoucle, string> = {
  bio_grossesse: "Biologie de grossesse en retard",
  col: "Dépistage du col en retard",
  pma: "Parcours PMA",
  prescription: "Examen prescrit sans résultat",
  examen_sans_resultat: "Examen sans résultat",
  resultat_a_valider: "Résultat importé à valider",
  rappel: "Rappel en retard",
};

const RANG: Record<Urgence, number> = { haute: 0, moyenne: 1, basse: 2 };
const DAY = 864e5;
const jours = (de: string, a: string) => Math.floor((Date.parse(a) - Date.parse(de)) / DAY);
const ajouterJours = (date: string, n: number) => new Date(Date.parse(date) + n * DAY).toISOString().slice(0, 10);

export const nomPatiente = (d: PatientSnapshot) => [d.prenom, d.nom].filter(Boolean).join(" ").trim() || "Patiente sans nom";

function ageA(ddn: string | undefined, date: string): number | null {
  if (!ddn) return null;
  const n = new Date(ddn), t = new Date(date);
  if (Number.isNaN(n.getTime())) return null;
  let a = t.getFullYear() - n.getFullYear();
  if (t.getMonth() < n.getMonth() || (t.getMonth() === n.getMonth() && t.getDate() < n.getDate())) a--;
  return a;
}

/** Dernière date de contact connue : consultation enregistrée ou examen daté. */
export function dernierContact(d: PatientSnapshot, historique: ConsultationEntry[] = []): string | null {
  const dates = [...historique.map((h) => h.date.slice(0, 10)), ...(d.examens ?? []).map((e) => e.date)].filter(Boolean).sort();
  return dates.at(-1) ?? null;
}

/** Boucles ouvertes d'une patiente à la date du jour. */
export function bouclesPatiente(d: PatientSnapshot, historique: ConsultationEntry[] = [], aujourdhui = new Date().toISOString().slice(0, 10)): Boucle[] {
  const out: Boucle[] = [];
  const patient = nomPatiente(d);
  const contact = dernierContact(d, historique);
  const base = (b: Omit<Boucle, "patient" | "patientId" | "retardJours" | "sansContact">): Boucle => ({
    ...b,
    patient,
    patientId: d.id,
    retardJours: jours(b.echeance, aujourdhui),
    sansContact: !contact || contact < b.echeance,
  });

  // 1. Biologie de grossesse en retard (grossesse en cours, terme tracé).
  const origine = d.o_terme_obst?.dateOrigineSA;
  if (origine && !d.o_episode_cloture && !d.o_accouchement?.valideLe) {
    const t = termeA(origine, aujourdhui);
    if (t) {
      for (const e of evaluerBiologie(d, t.sa + t.j / 7)) {
        if (e.etat !== "en_retard") continue;
        out.push(base({
          id: `${d.id}-bio-${e.id}`,
          type: "bio_grossesse",
          libelle: `${e.libelle} (${e.debutSa <= 0 ? `avant ${e.finSa} SA` : `${Math.round(e.debutSa)}-${Math.round(e.finSa)} SA`})`,
          echeance: ajouterJours(origine, Math.round(e.finSa * 7)),
          urgence: e.niveau === "obligatoire" ? "haute" : "moyenne",
          source: e.source,
          ragId: e.ragId,
        }));
      }
    }
  }

  // 2. Col : échéance CNGOF 2025 (cytologie anormale) ou HAS 2019 (routine) dépassée.
  const col = echeanceCol(d, ageA(d.ddn, aujourdhui), aujourdhui);
  if (col?.echeance.enRetard) {
    out.push(base({
      id: `${d.id}-col`,
      type: "col",
      libelle: col.echeance.etape.replace(/\s*\[M\d+\]/, ""),
      echeance: col.echeance.date,
      urgence: col.source === "cngof" ? "haute" : "basse",
      source: col.source === "cngof" ? "CNGOF 2025, cytologie anormale" : "HAS 2019, dépistage du col",
      ragId: col.echeance.ragId,
    }));
  }

  // 2 bis. Parcours PMA : discordance de vérification, suivi après transfert, clôture attendue, embryons conservés.
  for (const b of bouclesPma(d)) {
    out.push(base({ id: `${d.id}-pma-${b.code}-${b.echeance}`, type: "pma", libelle: b.libelle, echeance: b.echeance, urgence: b.urgence, source: b.source, ...(b.ragId ? { ragId: b.ragId } : {}) }));
  }

  // 3. Examen prescrit dont le résultat était attendu avant aujourd'hui.
  for (const p of d.examensPrescrits ?? []) {
    const s = statutPrescription(d, p, aujourdhui);
    if (s.etat !== "en_retard" || !p.attenduLe) continue;
    out.push(base({
      id: `${d.id}-rx-${p.id}`,
      type: "prescription",
      libelle: `${[...BIO_PANELS, ...ECHO_PANELS].find((x) => x.id === p.panel)?.label ?? p.panel}, prescrit le ${p.prescritLe} : résultat attendu, non saisi`,
      echeance: p.attenduLe,
      urgence: "moyenne",
      source: "Prescription du dossier",
    }));
  }

  // 4. Examen daté passé, sans aucune valeur, conclusion ni document : résultat attendu.
  for (const e of d.examens ?? []) {
    const vide = !Object.values(e.values ?? {}).some((v) => (v ?? "").trim() !== "") && !e.conclusion?.trim() && !e.documentId && !(e.imageIds ?? []).length;
    if (!vide || e.date >= aujourdhui) continue;
    out.push(base({
      id: `${d.id}-exam-${e.id}`,
      type: "examen_sans_resultat",
      libelle: `${[...BIO_PANELS, ...ECHO_PANELS].find((p) => p.id === e.panel)?.label ?? (e.kind === "echo" ? "Échographie" : "Bilan")} du ${e.date} : aucun résultat saisi`,
      echeance: e.date,
      urgence: "moyenne",
      source: "Examen daté du dossier",
    }));
  }

  // 5. Examen importé (PDF, photo, lecture automatique) dont le médecin n'a pas encore validé les valeurs.
  for (const e of d.examens ?? []) {
    if (!resultatAValider(e)) continue;
    out.push(base({
      id: `${d.id}-valider-${e.id}`,
      type: "resultat_a_valider",
      libelle: `${[...BIO_PANELS, ...ECHO_PANELS].find((p) => p.id === e.panel)?.label ?? (e.kind === "echo" ? "Échographie" : "Bilan")} du ${e.date}${e.documentName ? ` (« ${e.documentName} »)` : ""} : valeurs importées à valider`,
      echeance: (e.createdAt ?? e.date).slice(0, 10),
      urgence: "moyenne",
      source: "Examen importé du dossier",
    }));
  }
  return out;
}

export type RappelManuel = { id: string; desc: string; date: string; urgence: "low" | "medium" | "high"; patient: string; done: boolean };
export type RdvAgenda = { patient: string; date: string; statut?: string };

const norm = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().split(/\s+/).filter(Boolean).sort().join(" ");

/** Toutes les boucles, triées : urgence, puis retard décroissant. */
export function bouclesOuvertes(
  patients: PatientSnapshot[],
  historiques: Record<string, ConsultationEntry[]>,
  rappels: RappelManuel[] = [],
  rdvs: RdvAgenda[] = [],
  aujourdhui = new Date().toISOString().slice(0, 10),
): Boucle[] {
  const out = patients.flatMap((p) => bouclesPatiente(p, historiques[p.id] ?? [], aujourdhui));
  for (const r of rappels) {
    if (r.done || !r.date || r.date.slice(0, 10) >= aujourdhui) continue;
    out.push({
      id: `rappel-${r.id}`,
      type: "rappel",
      patient: r.patient || "Sans patiente",
      libelle: r.desc,
      echeance: r.date.slice(0, 10),
      retardJours: jours(r.date.slice(0, 10), aujourdhui),
      urgence: r.urgence === "high" ? "haute" : r.urgence === "medium" ? "moyenne" : "basse",
      source: "Rappel manuel",
    });
  }
  const aVenir = rdvs.filter((r) => r.date >= aujourdhui && r.statut !== "annule");
  for (const b of out) {
    const rdv = aVenir.filter((r) => norm(r.patient) === norm(b.patient)).map((r) => r.date).sort()[0];
    if (rdv) b.rdvPrevu = rdv;
  }
  return out.sort((a, b) => RANG[a.urgence] - RANG[b.urgence] || b.retardJours - a.retardJours || a.patient.localeCompare(b.patient));
}

export type GroupePatiente = {
  /** Identifiant du dossier, ou nom pour un rappel sans dossier. */
  cle: string;
  patientId?: string;
  patient: string;
  urgence: Urgence;
  retardMax: number;
  sansContact: boolean;
  rdvPrevu?: string;
  boucles: Boucle[];
};

/**
 * Regroupe les boucles par patiente (audit UX du 02/12/2026, lot 3) : une carte par patiente, la plus urgente en tête ;
 * à l'intérieur, l'ordre de bouclesOuvertes (urgence puis retard) est conservé. Aucune boucle n'est retirée.
 */
export function grouperParPatiente(boucles: Boucle[]): GroupePatiente[] {
  const groupes = new Map<string, GroupePatiente>();
  for (const b of boucles) {
    const cle = b.patientId ?? `nom:${norm(b.patient)}`;
    const g = groupes.get(cle);
    if (!g) {
      groupes.set(cle, {
        cle,
        patientId: b.patientId,
        patient: b.patient,
        urgence: b.urgence,
        retardMax: b.retardJours,
        sansContact: !!b.sansContact,
        rdvPrevu: b.rdvPrevu,
        boucles: [b],
      });
      continue;
    }
    g.boucles.push(b);
    if (RANG[b.urgence] < RANG[g.urgence]) g.urgence = b.urgence;
    g.retardMax = Math.max(g.retardMax, b.retardJours);
    g.sansContact = g.sansContact || !!b.sansContact;
    if (b.rdvPrevu && (!g.rdvPrevu || b.rdvPrevu < g.rdvPrevu)) g.rdvPrevu = b.rdvPrevu;
  }
  return [...groupes.values()].sort(
    (a, b) => RANG[a.urgence] - RANG[b.urgence] || b.retardMax - a.retardMax || a.patient.localeCompare(b.patient),
  );
}

/** Suivi d'une carte : dernier contact noté et report, à partir du suivi enregistré de chacune de ses lignes. */
export type EtatSuivi = { contacteeLe?: string; reporteJusquau?: string; reporte: boolean };

/**
 * Une carte est reportée seulement si toutes ses lignes le sont encore à la date du jour : une nouvelle ligne,
 * ou une date de report atteinte, la fait revenir. Le contact noté le plus récent est affiché.
 */
export function etatSuivi(g: GroupePatiente, suivi: Record<string, SuiviBoucle> | undefined, aujourdhui: string): EtatSuivi {
  const s = g.boucles.map((b) => suivi?.[b.id] ?? {});
  const contacts = s.map((x) => x.contacteeLe).filter((x): x is string => !!x).sort();
  const reports = s.map((x) => x.reporteJusquau);
  const reporte = reports.length > 0 && reports.every((r) => !!r && r > aujourdhui);
  const fin = reporte ? (reports as string[]).sort()[0] : undefined;
  return { contacteeLe: contacts.at(-1), reporteJusquau: fin, reporte };
}

export { ajouterJours };
