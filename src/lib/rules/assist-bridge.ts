/**
 * Pont avec Hawae Assist (moteur de scores existant, `lib/assist`). Le moteur de règles ne remplace pas Assist :
 * il confronte ses conclusions à celles des scores qui portent sur la même question clinique et signale les
 * désaccords, sans trancher.
 */
import type { AssistRunResult } from "@/lib/assist/types";
import type { Conflict, EvaluationResult } from "./types";

/** Règle ↔ score d'Assist sur la même question clinique. */
export const ASSIST_PAIRS: { rule: string; score: string; note: string }[] = [
  { rule: "OBS-COL-001", score: "Preterm_CL_Risk", note: "Col court : NICE NG25 (≤ 25 mm, 16+0-24+0 SA) ; Assist utilise < 25 mm et 16-28 SA (écart relevé dans ETAT_SOURCES)." },
  { rule: "OBS-DG-001", score: "GDM_IADPSG", note: "Diabète gestationnel : mêmes seuils OMS 2013 (registre seuils.ts)." },
  { rule: "OBS-DG-002", score: "GDM_IADPSG", note: "Diabète avéré : Assist ne distingue pas le critère à 2 h ≥ 11,1 mmol/L (ETAT_SOURCES)." },
];

const POSITIVE = new Set(["high", "critical"]);
const NEGATIVE = new Set(["low"]);

export function crossCheckAssist(result: EvaluationResult, assist: AssistRunResult): Conflict[] {
  const out: Conflict[] = [];
  const byRule = new Map(result.trace.map((f) => [f.ruleId, f]));
  for (const p of ASSIST_PAIRS) {
    const f = byRule.get(p.rule);
    const s = assist.executed.find((x) => x.score_name === p.score);
    if (!f || !s) continue;
    const rulePos = f.outcome === "triggered";
    const ruleNeg = f.outcome === "not_triggered";
    const scorePos = POSITIVE.has(s.risk_level);
    const scoreNeg = NEGATIVE.has(s.risk_level);
    if ((rulePos && scoreNeg) || (ruleNeg && scorePos)) {
      out.push({
        id: `assist:${p.rule}:${p.score}`,
        kind: "engine_disagreement",
        severity: f.severity,
        rules: [p.rule],
        description: `${p.rule} : ${f.outcome} ; score Assist ${p.score} : ${s.risk_level} (${s.interpretation.split("\n")[0]}). ${p.note}`,
        resolution: { status: "unresolved", method: "relecture médicale", justification: "Deux moteurs, deux conclusions : aucune n'est retenue automatiquement." },
        escalateToPhysician: true,
      });
    }
  }
  return out;
}
