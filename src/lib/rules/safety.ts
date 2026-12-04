/**
 * Couche de sécurité clinique.
 * - Une alerte CRITICAL ou HIGH n'est jamais rétrogradée par une autre règle : la sévérité globale est le maximum.
 * - Une règle critique dont le seuil est atteint mais dont la population n'est pas confirmée (résultat indéterminé)
 *   remonte quand même, comme alerte « à confirmer ».
 * - Une règle critique en erreur remonte : on ne peut pas exclure la situation.
 * - Les anomalies de données critiques (PA en cmHg compatible avec une HTA sévère) remontent.
 * - Les alertes issues de règles non actives sont marquées « règle non validée ».
 * - Toute alerte critique exige un accusé de lecture ; sans accusé, elle est escaladée.
 */
import type { DataIssue, Finding, SafetyAlert, Severity } from "./types";
import { SEVERITY_RANK } from "./types";

const ESCALATING: Severity[] = ["CRITICAL", "HIGH"];

export function buildSafety(trace: Finding[], issues: DataIssue[]): { highest: Severity | null; alerts: SafetyAlert[] } {
  const alerts: SafetyAlert[] = [];
  for (const f of trace) {
    if (!ESCALATING.includes(f.severity)) continue;
    const relevant = f.outcome === "triggered" || (f.outcome === "indeterminate" && f.triggerMet) || (f.outcome === "error" && f.severity === "CRITICAL");
    if (!relevant) continue;
    const pending = f.outcome !== "triggered";
    alerts.push({
      key: `${f.ruleId}@${f.ruleVersion}`,
      ruleId: f.ruleId,
      severity: f.severity,
      title: f.outcome === "error" ? `Règle « ${f.title} » en erreur : situation non exclue` : pending ? `${f.title} (population à confirmer)` : f.title,
      explanation: f.outcome === "error"
        ? "La règle n'a pas pu être évaluée ; la situation qu'elle surveille ne peut pas être écartée."
        : [f.reasons.join(" ; "), pending ? `Données à confirmer : ${f.missingFacts.join(", ")}.` : "", f.recommendation].filter(Boolean).join(" — "),
      trigger: f.factsUsed,
      requiresAcknowledgment: f.severity === "CRITICAL",
      escalation: f.severity === "CRITICAL" ? "physician_now" : "physician_review",
      unvalidatedRule: f.ruleStatus !== "ACTIVE",
    });
  }
  for (const i of issues) {
    if (!ESCALATING.includes(i.severity)) continue;
    alerts.push({
      key: `data:${i.id}`,
      ruleId: null,
      severity: i.severity,
      title: "Donnée à confirmer",
      explanation: `${i.message}${i.proposedCorrection ? ` Lecture proposée : ${i.proposedCorrection}.` : ""}`,
      trigger: [],
      requiresAcknowledgment: i.severity === "CRITICAL",
      escalation: i.severity === "CRITICAL" ? "physician_now" : "physician_review",
      unvalidatedRule: false,
    });
  }
  alerts.sort((a, b) => SEVERITY_RANK[b.severity] - SEVERITY_RANK[a.severity]);
  const highest = alerts[0]?.severity ?? null;
  return { highest, alerts };
}

export type Acknowledgment = { alertKey: string; evaluationId: string; by: string; at: string; note?: string };

/** Alertes critiques encore sans accusé de lecture : à escalader. */
export function unacknowledged(alerts: SafetyAlert[], evaluationId: string, acks: Acknowledgment[]): SafetyAlert[] {
  const done = new Set(acks.filter((a) => a.evaluationId === evaluationId).map((a) => a.alertKey));
  return alerts.filter((a) => a.requiresAcknowledgment && !done.has(a.key));
}

export function acknowledge(alert: SafetyAlert, evaluationId: string, by: string, note?: string, at = new Date()): Acknowledgment {
  if (!alert.requiresAcknowledgment) throw new Error("alerte sans accusé de lecture requis");
  if (!by?.trim()) throw new Error("accusé de lecture sans auteur");
  return { alertKey: alert.key, evaluationId, by, at: at.toISOString(), ...(note?.trim() ? { note: note.trim().slice(0, 500) } : {}) };
}
