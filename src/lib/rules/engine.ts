/**
 * Moteur d'exécution déterministe des règles cliniques.
 *
 * Pour chaque règle, dans l'ordre des dépendances :
 *   applicabilité FAUX → « not_applicable » ; exclusion VRAI → « not_applicable » ;
 *   déclencheur VRAI et applicabilité VRAI → « triggered » ;
 *   déclencheur VRAI et applicabilité INCONNUE → « indeterminate » avec triggerMet (population à confirmer) ;
 *   déclencheur FAUX → « not_triggered » ; déclencheur INCONNU → « indeterminate » (données manquantes listées).
 * Une erreur de définition donne « error » (jamais « not_triggered »).
 * Seules les règles ACTIVE, déclenchées sur des données validées et non suspendues, sont actionnables.
 */
import { evaluate, newTrace, RuleDefinitionError, type EvalContext } from "./conditions";
import { detectConflicts } from "./conflicts";
import { buildSafety } from "./safety";
import type { RuleRegistry } from "./registry";
import { THRESHOLDS } from "./thresholds";
import type { EvaluationResult, Fact, FactSnapshot, FactUse, Finding, Rule, RuleOutcome, RuleStatus, Suppression, Tri } from "./types";
import { SEVERITY_RANK } from "./types";
import { stableHash } from "./facts";

export const ENGINE_VERSION = "rules-engine-1.0.0";
export const DISCLAIMER = "Aide à la décision : ne remplace pas le jugement clinique. Les règles « en revue » ne sont pas validées et ne sont pas des recommandations.";

const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());

export type EvaluateOptions = {
  mode?: "production" | "review";
  suppressions?: Suppression[];
  /** Évaluation précédente de la même patiente : réévaluation incrémentale et suivi des évolutions. */
  previous?: { snapshot: FactSnapshot; result: EvaluationResult };
  at?: Date;
};

function factUse(f: Fact | undefined, id: string): FactUse | null {
  if (!f) return null;
  return { id, value: f.value, ...(f.unit ? { unit: f.unit } : {}), status: f.status, ...(f.observedAt ? { observedAt: f.observedAt } : {}), validated: f.validated };
}

function sameFact(a: Fact | undefined, b: Fact | undefined): boolean {
  return a?.value === b?.value && a?.status === b?.status && a?.validated === b?.validated && a?.gaDaysAtObservation === b?.gaDaysAtObservation && a?.unit === b?.unit;
}

export function evaluateRule(rule: Rule, status: RuleStatus, ctx: EvalContext): { finding: Finding; contraindication?: string } {
  const t0 = now();
  const tr = newTrace();
  let outcome: RuleOutcome;
  let triggerMet = false;
  let contraindication: string | undefined;
  try {
    const app: Tri = evaluate(rule.applicability, ctx, tr);
    const excl: Tri = rule.exclusion ? evaluate(rule.exclusion, ctx, tr) : "FALSE";
    const trig: Tri = evaluate(rule.trigger, ctx, tr);
    triggerMet = trig === "TRUE";
    if (app === "FALSE" || excl === "TRUE") outcome = "not_applicable";
    else if (trig === "FALSE") outcome = "not_triggered";
    else if (trig === "TRUE" && app === "TRUE" && excl === "FALSE") outcome = "triggered";
    else outcome = "indeterminate";
    if (outcome === "triggered") {
      for (const c of rule.contraindications ?? []) {
        const r = evaluate(c.when, ctx, tr);
        if (r === "TRUE") contraindication = c.reason;
        else if (r === "UNKNOWN") tr.reasons.push(`contre-indication non évaluable : ${c.reason}`);
      }
    }
  } catch (e) {
    outcome = "error";
    tr.reasons.push(e instanceof RuleDefinitionError ? `erreur de définition : ${e.message}` : `erreur d'exécution : ${(e as Error).message}`);
  }

  const used = [...tr.used].map((id) => factUse(ctx.snapshot.facts[id], id)).filter((x): x is FactUse => Boolean(x));
  const allConfirmed = used.every((u) => u.validated && u.status !== "suspected");
  const certainty: Finding["certainty"] = outcome === "triggered" ? (allConfirmed ? "confirmed" : "suspected") : outcome === "not_triggered" || outcome === "not_applicable" ? "confirmed" : "unknown";
  const finding: Finding = {
    ruleId: rule.id,
    ruleVersion: rule.version,
    ruleStatus: status,
    topic: rule.topic,
    outcome,
    triggerMet,
    actionable: status === "ACTIVE" && outcome === "triggered" && certainty === "confirmed" && !contraindication,
    certainty,
    severity: rule.severity,
    urgency: rule.urgency,
    priority: rule.priority,
    title: rule.output.title,
    recommendation: rule.output.recommendation,
    action: rule.output.action,
    factsUsed: used,
    missingFacts: outcome === "indeterminate" ? [...tr.missing] : [],
    thresholdsUsed: [...tr.thresholds].map((id) => ({ id, value: THRESHOLDS[id]!.value, unit: THRESHOLDS[id]!.unit })),
    reasons: tr.reasons,
    requiresPhysicianConfirmation: rule.requiresPhysicianConfirmation || certainty === "suspected" || (outcome === "indeterminate" && triggerMet),
    references: rule.references,
    limitations: rule.limitations,
    durationMicros: Math.round((now() - t0) * 1000),
  };
  return { finding, contraindication };
}

export function evaluateRules(snapshot: FactSnapshot, registry: RuleRegistry, opts: EvaluateOptions = {}): EvaluationResult {
  const t0 = now();
  const at = opts.at ?? new Date();
  const order = registry.order();
  const outcomes: Record<string, RuleOutcome> = {};
  const ctx: EvalContext = { snapshot, outcomes };
  const trace: Finding[] = [];
  const contraindicated: { ruleId: string; reason: string }[] = [];
  const perRuleMicros: Record<string, number> = {};
  const suppressionLog: EvaluationResult["suppressionLog"] = [];

  // Réévaluation incrémentale : seules les règles dont un fait (ou une dépendance) a changé sont recalculées.
  const prev = opts.previous;
  const prevByRule = new Map(prev?.result.trace.map((f) => [f.ruleId, f]) ?? []);
  const changedFacts = new Set<string>();
  if (prev) {
    for (const id of new Set([...Object.keys(snapshot.facts), ...Object.keys(prev.snapshot.facts)])) {
      if (!sameFact(snapshot.facts[id], prev.snapshot.facts[id])) changedFacts.add(id);
    }
  }
  const recomputed = new Set<string>();
  let reused = 0;

  for (const id of order) {
    const rule = registry.get(id)!;
    const status = registry.status(id).status;
    const old = prevByRule.get(id);
    const depsChanged = rule.dependsOn.some((d) => recomputed.has(d));
    const factsChanged = [...registry.factsOf(id)].some((f) => changedFacts.has(f));
    const reusable = prev && old && old.ruleVersion === rule.version && old.ruleStatus === status && !depsChanged && !factsChanged && snapshot.asOf === prev.snapshot.asOf;
    let f: Finding;
    if (reusable) {
      f = { ...old!, durationMicros: 0 };
      reused++;
    } else {
      const r = evaluateRule(rule, status, ctx);
      f = r.finding;
      if (r.contraindication) contraindicated.push({ ruleId: id, reason: r.contraindication });
      recomputed.add(id);
    }
    outcomes[id] = f.outcome;
    perRuleMicros[id] = f.durationMicros;
    trace.push(f);
  }

  // Subsomption (déclarée et justifiée dans la règle) : la règle reste visible, marquée couverte.
  const byId = new Map(trace.map((f) => [f.ruleId, f]));
  for (const f of trace) {
    const rule = registry.get(f.ruleId)!;
    const s = rule.subsumedBy?.find((x) => byId.get(x.rule)?.outcome === "triggered");
    if (s) f.subsumedBy = s;
    else delete f.subsumedBy;
  }

  // Suppressions : justification obligatoire, jamais pour une règle CRITICAL, toujours journalisées.
  for (const s of opts.suppressions ?? []) {
    const f = byId.get(s.ruleId);
    const expired = s.until && s.until < at.toISOString();
    let applied = false;
    let reason: string;
    if (!f) reason = "règle inconnue";
    else if (f.severity === "CRITICAL") reason = "refusée : une alerte critique ne peut pas être supprimée";
    else if (!s.justification?.trim() || s.justification.trim().length < 10) reason = "refusée : justification absente ou insuffisante";
    else if (expired) reason = "expirée";
    else {
      f.suppressed = s;
      f.actionable = false;
      applied = true;
      reason = "appliquée";
    }
    suppressionLog.push({ ruleId: s.ruleId, applied, reason, by: s.by, at: s.at });
  }

  // Affichées : déclenchées, en erreur, ou seuil atteint avec population à confirmer. Une règle seulement indéterminée
  // faute de données reste dans la trace et alimente `missingData` (pas une carte par règle pour chaque donnée absente).
  const visible = (f: Finding) => f.outcome === "triggered" || f.outcome === "error" || (f.outcome === "indeterminate" && f.triggerMet);
  const rank = (a: Finding, b: Finding) => SEVERITY_RANK[b.severity] - SEVERITY_RANK[a.severity] || b.priority - a.priority || a.ruleId.localeCompare(b.ruleId);
  const findings = trace.filter((f) => f.ruleStatus === "ACTIVE" && visible(f)).sort(rank);
  const underReview = trace.filter((f) => f.ruleStatus !== "ACTIVE" && f.ruleStatus !== "DEPRECATED" && f.ruleStatus !== "SUSPENDED" && visible(f)).sort(rank);

  const missing = new Map<string, string[]>();
  for (const f of trace) for (const m of f.missingFacts) missing.set(m, [...(missing.get(m) ?? []), f.ruleId]);

  // Les règles suspendues ou retirées ne produisent ni recommandation ni alerte.
  const alerting = trace.filter((f) => f.ruleStatus !== "SUSPENDED" && f.ruleStatus !== "DEPRECATED");
  const safety = buildSafety(alerting, snapshot.issues);
  const conflicts = detectConflicts(alerting, prev?.result.trace ?? [], contraindicated);
  const catalogVersion = registry.catalogVersion();

  return {
    evaluationId: `eval-${stableHash([snapshot.snapshotId, catalogVersion, at.toISOString()])}`,
    snapshotId: snapshot.snapshotId,
    evaluatedAt: at.toISOString(),
    asOf: snapshot.asOf,
    engineVersion: ENGINE_VERSION,
    catalogVersion,
    mode: opts.mode ?? "production",
    findings,
    underReview,
    safety,
    conflicts,
    dataIssues: snapshot.issues,
    missingData: [...missing].map(([fact, neededBy]) => ({ fact, neededBy })).sort((a, b) => a.fact.localeCompare(b.fact)),
    trace,
    suppressionLog,
    metrics: {
      durationMs: Math.round((now() - t0) * 1000) / 1000,
      rulesConsidered: order.length,
      rulesEvaluated: recomputed.size,
      rulesReused: reused,
      perRuleMicros,
    },
    disclaimer: DISCLAIMER,
  };
}

/** Exécute les cas de test déclarés d'une règle (le catalogue entier est évalué, pour les dépendances). */
export function runRuleTests(registry: RuleRegistry, ruleId: string, build: (facts: Rule["tests"][number]["facts"]) => FactSnapshot): { name: string; expected: RuleOutcome; got: RuleOutcome; pass: boolean }[] {
  const rule = registry.get(ruleId);
  if (!rule) throw new RuleDefinitionError(`règle inconnue ${ruleId}`);
  return rule.tests.map((t) => {
    const res = evaluateRules(build(t.facts), registry, { mode: "review" });
    const got = res.trace.find((f) => f.ruleId === ruleId)!.outcome;
    return { name: t.name, expected: t.expect, got, pass: got === t.expect };
  });
}
