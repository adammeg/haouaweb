/**
 * Examens prescrits (évolution de données approuvée le 30/11/2026) : une prescription reste ouverte tant qu'aucun examen
 * daté du même type (biologie ou imagerie, même bilan) n'a été saisi depuis la date de prescription. La date à laquelle
 * le résultat est attendu est choisie par le médecin ; aucun délai n'est imposé par l'application.
 */
import type { ExamEntry, ExamenPrescrit, PatientSnapshot } from "@/types/domain";

export type StatutPrescription =
  | { etat: "annulee" }
  | { etat: "recue"; examen: ExamEntry }
  | { etat: "en_retard"; retardJours: number }
  | { etat: "en_attente" };

const aUnResultat = (e: ExamEntry) =>
  Object.values(e.values ?? {}).some((v) => (v ?? "").trim() !== "") || !!e.conclusion?.trim() || !!e.documentId || !!(e.imageIds ?? []).length;

export function statutPrescription(d: PatientSnapshot, p: ExamenPrescrit, aujourdhui = new Date().toISOString().slice(0, 10)): StatutPrescription {
  if (p.annuleLe) return { etat: "annulee" };
  const examen = [...(d.examens ?? [])]
    .filter((e) => e.kind === p.kind && e.panel === p.panel && e.date >= p.prescritLe && aUnResultat(e))
    .sort((a, b) => (a.date < b.date ? -1 : 1))[0];
  if (examen) return { etat: "recue", examen };
  if (p.attenduLe && p.attenduLe < aujourdhui) {
    return { etat: "en_retard", retardJours: Math.floor((Date.parse(aujourdhui) - Date.parse(p.attenduLe)) / 864e5) };
  }
  return { etat: "en_attente" };
}

export function prescrire(
  d: PatientSnapshot,
  p: { kind: "bio" | "echo"; panel: string; prescritLe: string; attenduLe?: string },
  id = `rx-${Date.now().toString(36)}`,
): Partial<PatientSnapshot> | null {
  if (!p.panel || !/^\d{4}-\d{2}-\d{2}$/.test(p.prescritLe)) return null;
  if (p.attenduLe && (!/^\d{4}-\d{2}-\d{2}$/.test(p.attenduLe) || p.attenduLe < p.prescritLe)) return null;
  const rx: ExamenPrescrit = { id, kind: p.kind, panel: p.panel, prescritLe: p.prescritLe, ...(p.attenduLe ? { attenduLe: p.attenduLe } : {}) };
  return { examensPrescrits: [...(d.examensPrescrits ?? []), rx] };
}

/** Annule une prescription (rien n'est effacé : la date d'annulation est consignée). */
export function annulerPrescription(d: PatientSnapshot, id: string, at = new Date()): Partial<PatientSnapshot> | null {
  if (!(d.examensPrescrits ?? []).some((p) => p.id === id && !p.annuleLe)) return null;
  return { examensPrescrits: (d.examensPrescrits ?? []).map((p) => (p.id === id && !p.annuleLe ? { ...p, annuleLe: at.toISOString().slice(0, 10) } : p)) };
}

/** Prescriptions encore ouvertes (en attente ou en retard). */
export const prescriptionsOuvertes = (d: PatientSnapshot, aujourdhui?: string) =>
  (d.examensPrescrits ?? []).filter((p) => {
    const s = statutPrescription(d, p, aujourdhui);
    return s.etat === "en_attente" || s.etat === "en_retard";
  });
