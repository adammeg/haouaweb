/**
 * Phase 6 (docs/moteur-regles/02-plan-branchement-moteur-python.md) : retire d'un résultat d'Assist les scores que le
 * moteur clinique Python a évalués lui-même (IMC, MTEV RCOG, miniPIERS, O-RADS, POSEIDON), pour qu'un même score ne soit
 * jamais affiché deux fois avec deux résultats possibles. Le rapport et le risque global sont recalculés sur les scores
 * restants. Sans liste (moteur indisponible ou non configuré), le résultat d'Assist est rendu tel quel : il sert de secours.
 */
import { buildReport, computeMetaRisk } from "./run";
import type { AssistRunResult } from "./types";

export function retirerDoublonsMoteur(r: AssistRunResult | null, couverts: Iterable<string>): AssistRunResult | null {
  if (!r) return r;
  const retires = new Set(couverts);
  if (!retires.size) return r;
  const executed = r.executed.filter((s) => !retires.has(s.score_name));
  if (executed.length === r.executed.length) return r;
  const alerts = r.alerts.filter((s) => !retires.has(s.score_name));
  return {
    ...r,
    executed,
    alerts,
    assessments: r.assessments?.filter((a) => !retires.has(a.score_name)),
    meta_risk: computeMetaRisk(executed),
    report: buildReport(executed, alerts, r.contradictions),
  };
}
