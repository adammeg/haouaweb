/**
 * Détection et résolution des conflits entre recommandations.
 * Une résolution n'est jamais un simple tri par priorité numérique : chaque résolution automatique cite sa
 * justification (subsomption déclarée et justifiée cliniquement, ou principe de sécurité « pas de rétrogradation ») ;
 * tout le reste est laissé NON RÉSOLU et remonté au médecin.
 */
import type { Conflict, Finding } from "./types";
import { SEVERITY_RANK } from "./types";

const URGENT = new Set(["emergency_referral", "urgent_hospital_assessment", "urgent_ultrasound"]);
const live = (f: Finding) => f.outcome === "triggered" || (f.outcome === "indeterminate" && f.triggerMet);

export function detectConflicts(trace: Finding[], previous: Finding[] = [], contraindicated: { ruleId: string; reason: string }[] = []): Conflict[] {
  const out: Conflict[] = [];
  const active = trace.filter(live);

  for (const f of trace) {
    if (f.subsumedBy && live(f)) {
      out.push({
        id: `subsumption:${f.ruleId}:${f.subsumedBy.rule}`,
        kind: "subsumption",
        severity: "INFORMATIONAL",
        rules: [f.subsumedBy.rule, f.ruleId],
        description: `${f.ruleId} est couverte par ${f.subsumedBy.rule} (même mesure, situation plus grave).`,
        resolution: { status: "resolved", method: "subsomption déclarée dans la règle", justification: f.subsumedBy.justification },
        escalateToPhysician: false,
      });
    }
  }

  // Urgence vs suivi courant sur le même sujet : la plus urgente reste affichée, rien n'est masqué.
  for (const a of active) {
    if (!URGENT.has(a.action)) continue;
    for (const b of active) {
      if (b === a || b.action !== "routine_followup") continue;
      out.push({
        id: `urgency:${a.ruleId}:${b.ruleId}`,
        kind: "urgency_conflict",
        severity: a.severity,
        rules: [a.ruleId, b.ruleId],
        description: `${a.ruleId} demande une prise en charge urgente alors que ${b.ruleId} propose un suivi courant.`,
        resolution: { status: "resolved", method: "principe de sécurité", justification: "Une alerte urgente n'est jamais rétrogradée par une règle de suivi courant ; les deux restent affichées." },
        escalateToPhysician: true,
      });
    }
  }

  // Même sujet, organisations différentes, actions différentes : divergence entre recommandations, jamais tranchée seule.
  for (let i = 0; i < active.length; i++) {
    for (let j = i + 1; j < active.length; j++) {
      const a = active[i]!;
      const b = active[j]!;
      if (topicOf(a) !== topicOf(b) || a.action === b.action || a.subsumedBy?.rule === b.ruleId || b.subsumedBy?.rule === a.ruleId) continue;
      const orgA = new Set(a.references.map((r) => r.organisation));
      if (b.references.every((r) => orgA.has(r.organisation))) continue;
      out.push({
        id: `divergence:${a.ruleId}:${b.ruleId}`,
        kind: "guideline_divergence",
        severity: SEVERITY_RANK[a.severity] >= SEVERITY_RANK[b.severity] ? a.severity : b.severity,
        rules: [a.ruleId, b.ruleId],
        description: `Recommandations d'organisations différentes sur le même sujet : ${describe(a)} / ${describe(b)}.`,
        resolution: { status: "unresolved", method: "relecture médicale", justification: "Publication, organisation et population à comparer par le médecin ; aucune n'est retenue automatiquement." },
        escalateToPhysician: true,
      });
    }
  }

  for (const c of contraindicated) {
    out.push({
      id: `contraindication:${c.ruleId}`,
      kind: "contraindication",
      severity: "HIGH",
      rules: [c.ruleId],
      description: `Recommandation de ${c.ruleId} à confronter à une contre-indication : ${c.reason}.`,
      resolution: { status: "unresolved", method: "relecture médicale", justification: "La recommandation n'est plus actionnable ; décision du médecin." },
      escalateToPhysician: true,
    });
  }

  // Évolution depuis l'évaluation précédente : une constatation qui disparaît est signalée, jamais effacée en silence.
  const now = new Map(trace.map((f) => [f.ruleId, f]));
  for (const p of previous) {
    if (p.outcome !== "triggered") continue;
    const n = now.get(p.ruleId);
    if (!n || n.outcome === "triggered") continue;
    const lost = n.outcome === "indeterminate" || n.outcome === "error";
    out.push({
      id: `evolution:${p.ruleId}`,
      kind: "invalidated_by_new_data",
      severity: lost ? p.severity : "INFORMATIONAL",
      rules: [p.ruleId],
      description: lost
        ? `${p.ruleId} était déclenchée ; avec les nouvelles données le résultat est ${n.outcome} (donnée manquante ou illisible).`
        : `${p.ruleId} était déclenchée ; elle ne l'est plus avec les nouvelles données (${n.reasons.join(" ; ") || n.outcome}).`,
      resolution: lost
        ? { status: "unresolved", method: "relecture médicale", justification: "Une constatation antérieure ne disparaît pas faute de donnée." }
        : { status: "resolved", method: "nouvel instantané de données", justification: "Les données plus récentes ne remplissent plus le critère ; l'ancienne évaluation reste dans l'historique." },
      escalateToPhysician: lost,
    });
  }
  return out;
}

const topicOf = (f: Finding) => f.topic;
const describe = (f: Finding) => `${f.ruleId} (${f.references.map((r) => r.organisation).join(", ")} : ${f.action})`;
