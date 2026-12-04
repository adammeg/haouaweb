/**
 * Historique d'exécution du moteur de règles et accusés de lecture des alertes critiques.
 * Collections en ajout seul : `rules_evaluations`, `rules_acknowledgments`. Aucune donnée d'identité : la patiente est
 * désignée par son identifiant interne de dossier, sous l'identifiant du médecin (même cloisonnement que le dossier).
 * Seules les valeurs des faits qui ont servi à une constatation déclenchée ou indéterminée sont gardées (traçabilité).
 * Retour arrière : supprimer les deux collections (le moteur ne relit pas l'historique pour décider).
 */
import { getDb } from "./mongo";
import type { Acknowledgment } from "@/lib/rules/safety";
import type { EvaluationResult } from "@/lib/rules/types";

export type EvaluationRecord = {
  _id: string;
  doctorId: string;
  patientId: string;
  snapshotId: string;
  evaluatedAt: string;
  asOf: string;
  engineVersion: string;
  catalogVersion: string;
  highest: string | null;
  alerts: { key: string; severity: string; requiresAcknowledgment: boolean }[];
  findings: { ruleId: string; ruleVersion: string; ruleStatus: string; outcome: string; severity: string; factsUsed: unknown[] }[];
  conflicts: { id: string; kind: string; status: string }[];
  dataIssues: string[];
  metrics: EvaluationResult["metrics"];
};

export function toRecord(doctorId: string, patientId: string, r: EvaluationResult): EvaluationRecord {
  return {
    _id: r.evaluationId,
    doctorId,
    patientId,
    snapshotId: r.snapshotId,
    evaluatedAt: r.evaluatedAt,
    asOf: r.asOf,
    engineVersion: r.engineVersion,
    catalogVersion: r.catalogVersion,
    highest: r.safety.highest,
    alerts: r.safety.alerts.map((a) => ({ key: a.key, severity: a.severity, requiresAcknowledgment: a.requiresAcknowledgment })),
    findings: r.trace
      .filter((f) => f.outcome === "triggered" || f.outcome === "indeterminate" || f.outcome === "error")
      .map((f) => ({ ruleId: f.ruleId, ruleVersion: f.ruleVersion, ruleStatus: f.ruleStatus, outcome: f.outcome, severity: f.severity, factsUsed: f.factsUsed })),
    conflicts: r.conflicts.map((c) => ({ id: c.id, kind: c.kind, status: c.resolution.status })),
    dataIssues: r.dataIssues.map((i) => i.id),
    metrics: r.metrics,
  };
}

export async function saveEvaluation(rec: EvaluationRecord): Promise<void> {
  const db = await getDb();
  await db.collection<EvaluationRecord>("rules_evaluations").updateOne({ _id: rec._id }, { $setOnInsert: rec }, { upsert: true });
}

export async function getEvaluation(doctorId: string, evaluationId: string): Promise<EvaluationRecord | null> {
  const db = await getDb();
  return db.collection<EvaluationRecord>("rules_evaluations").findOne({ _id: evaluationId, doctorId });
}

export async function saveAcknowledgment(doctorId: string, ack: Acknowledgment): Promise<void> {
  const db = await getDb();
  const _id = `${ack.evaluationId}:${ack.alertKey}`;
  await db.collection("rules_acknowledgments").updateOne({ _id: _id as never }, { $setOnInsert: { _id, doctorId, ...ack } }, { upsert: true });
}

export async function listAcknowledgments(doctorId: string, evaluationId: string): Promise<Acknowledgment[]> {
  const db = await getDb();
  return (await db.collection("rules_acknowledgments").find({ doctorId, evaluationId }).toArray()) as unknown as Acknowledgment[];
}

/** Statistiques agrégées pour l'administration (aucune donnée de patiente). */
export async function evaluationStats(sinceIso: string): Promise<{ evaluations: number; byRule: Record<string, Record<string, number>>; meanDurationMs: number }> {
  const db = await getDb();
  const docs = await db.collection<EvaluationRecord>("rules_evaluations")
    .find({ evaluatedAt: { $gte: sinceIso } }, { projection: { findings: { ruleId: 1, outcome: 1 }, metrics: { durationMs: 1 } } })
    .limit(20_000)
    .toArray();
  const byRule: Record<string, Record<string, number>> = {};
  let total = 0;
  for (const d of docs) {
    total += d.metrics?.durationMs ?? 0;
    for (const f of d.findings ?? []) {
      byRule[f.ruleId] ??= {};
      byRule[f.ruleId]![f.outcome] = (byRule[f.ruleId]![f.outcome] ?? 0) + 1;
    }
  }
  return { evaluations: docs.length, byRule, meanDurationMs: docs.length ? Math.round((total / docs.length) * 1000) / 1000 : 0 };
}
