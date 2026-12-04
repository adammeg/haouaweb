/**
 * Validation des données cliniques avant évaluation des règles. Rien n'est corrigé : chaque anomalie est signalée
 * avec, au besoin, la correction proposée, et le médecin confirme.
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";
import { clinicalBoolean, clinicalInteger } from "@/lib/clinical/parse";
import { joursEntre, termeA } from "@/lib/workflow/terme";
import type { DataIssue, Fact } from "./types";

const iso = /^\d{4}-\d{2}-\d{2}/;

export function validateSnapshot(d: PatientSnapshot, facts: Record<string, Fact>, asOf: string): DataIssue[] {
  const out: DataIssue[] = [];
  const add = (i: DataIssue) => out.push(i);

  // Dates impossibles.
  if (d.o_ddr && iso.test(d.o_ddr) && d.o_ddr.slice(0, 10) > asOf) {
    add({ id: "ddr_future", kind: "inconsistent_dates", severity: "MODERATE", facts: ["ga_days"], message: `DDR (${d.o_ddr.slice(0, 10)}) postérieure à la date d'évaluation.`, requiresPhysicianConfirmation: true });
  }
  for (const e of (d.examens ?? []) as ExamEntry[]) {
    if (iso.test(e.date) && e.date > asOf) {
      add({ id: `exam_future:${e.id}`, kind: "inconsistent_dates", severity: "LOW", facts: [], message: `Examen daté du ${e.date}, postérieur à la date d'évaluation : non pris en compte.`, requiresPhysicianConfirmation: true });
    }
  }

  // Terme : bornes et cohérence entre le terme saisi et le terme tracé.
  const ga = facts.ga_days;
  if (ga && typeof ga.value === "number" && ga.value > 44 * 7) {
    add({ id: "ga_too_high", kind: "inconsistent_gestational_age", severity: "MODERATE", facts: ["ga_days"], message: `Terme calculé ${Math.floor(ga.value / 7)} SA : grossesse non clôturée ou date d'origine erronée ?`, requiresPhysicianConfirmation: true });
  }
  const origine = d.o_terme_obst?.dateOrigineSA;
  const saved = (d.updatedAt ?? d.lastSaved ?? "").slice(0, 10);
  if (origine && d.o_terme && iso.test(saved)) {
    const traced = termeA(origine, saved);
    const m = String(d.o_terme).match(/^(\d{1,2})\s*(?:SA)?\s*(?:\+\s*([0-6]))?/i);
    if (traced && m) {
      const typed = Number(m[1]) * 7 + Number(m[2] ?? 0);
      if (Math.abs(typed - traced.jours) > 6) {
        add({ id: "ga_mismatch", kind: "inconsistent_gestational_age", severity: "MODERATE", facts: ["ga_days"],
          message: `Terme saisi « ${d.o_terme} » différent du terme tracé à la même date (${traced.libelle}). Le terme tracé est utilisé.`,
          requiresPhysicianConfirmation: true });
      }
    }
  }
  if (d.o_terme_obst?.dpa && origine && joursEntre(origine, d.o_terme_obst.dpa) !== 280) {
    add({ id: "dpa_inconsistent", kind: "inconsistent_dates", severity: "LOW", facts: ["ga_days"], message: "DPA du terme tracé incohérente avec sa date d'origine (convention 40 SA).", requiresPhysicianConfirmation: true });
  }

  // Statut de grossesse contradictoire.
  const preg = facts.pregnancy;
  if (preg?.status === "confirmed" && clinicalBoolean(d.g_meno) === true) {
    add({ id: "pregnancy_vs_menopause", kind: "contradictory_status", severity: "MODERATE", facts: ["pregnancy"], message: "Grossesse en cours et statut ménopausique « oui » dans le même dossier.", requiresPhysicianConfirmation: true });
  }
  const colGrossesse = ((d.examens ?? []) as ExamEntry[]).filter((e) => e.values?.col_grossesse === "oui").at(-1);
  if (colGrossesse && preg?.status === "not_assessed") {
    add({ id: "pregnancy_reported_elsewhere", kind: "contradictory_status", severity: "MODERATE", facts: ["pregnancy"],
      message: `Grossesse déclarée dans l'examen du col du ${colGrossesse.date} alors que le dossier n'est pas obstétrical : les règles de grossesse ne sont pas appliquées.`,
      requiresPhysicianConfirmation: true });
  }
  if (preg?.status === "confirmed" && ga?.status === "not_assessed") {
    add({ id: "ga_missing", kind: "missing_mandatory", severity: "MODERATE", facts: ["ga_days"], message: "Grossesse en cours sans terme : les règles qui dépendent du terme restent indéterminées.", requiresPhysicianConfirmation: false });
  }

  // Antécédents obstétricaux.
  const gest = clinicalInteger(d.o_gest, 0, 40);
  const par = clinicalInteger(d.o_par, 0, 30);
  const ncs = clinicalInteger(d.o_ncs, 0, 20);
  if (gest != null && par != null && par > gest) {
    add({ id: "parity_gt_gravidity", kind: "impossible_value", severity: "MODERATE", facts: [], message: `Parité (${par}) supérieure à la gestité (${gest}).`, requiresPhysicianConfirmation: true });
  }
  if (ncs != null && par != null && ncs > par) {
    add({ id: "cs_gt_parity", kind: "impossible_value", severity: "MODERATE", facts: [], message: `Nombre de césariennes (${ncs}) supérieur à la parité (${par}).`, requiresPhysicianConfirmation: true });
  }

  // Mesure de col datée hors grossesse connue.
  const cl = facts.cervical_length;
  if (cl?.observedAt && origine && cl.observedAt < origine) {
    add({ id: "cl_before_pregnancy", kind: "temporal_contradiction", severity: "LOW", facts: ["cervical_length"], message: `Longueur cervicale du ${cl.observedAt}, antérieure au début de la grossesse.`, requiresPhysicianConfirmation: true });
  }
  return out;
}
