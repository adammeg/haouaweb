/**
 * Évaluation des conditions en logique à trois valeurs (Kleene) : VRAI, FAUX, INCONNU.
 * Une donnée absente, illisible ou d'unité ambiguë rend l'atome INCONNU, jamais FAUX.
 * Toute comparaison à un seuil clinique passe par le registre des seuils, avec contrôle de l'unité et de l'opérateur.
 */
import type { CompareOp, Condition, Fact, FactSnapshot, RuleOutcome, Tri } from "./types";
import { THRESHOLDS } from "./thresholds";
import { FACT_CATALOG } from "./facts";

export class RuleDefinitionError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "RuleDefinitionError";
  }
}

export type EvalTrace = {
  used: Set<string>;
  missing: Set<string>;
  thresholds: Set<string>;
  reasons: string[];
};

export type EvalContext = { snapshot: FactSnapshot; outcomes: Record<string, RuleOutcome> };

export const newTrace = (): EvalTrace => ({ used: new Set(), missing: new Set(), thresholds: new Set(), reasons: [] });

const UNUSABLE = new Set(["not_assessed", "unknown"]);

function compare(a: number | string | boolean, op: CompareOp, b: number | string | boolean): boolean {
  switch (op) {
    case ">=": return (a as number) >= (b as number);
    case ">": return (a as number) > (b as number);
    case "<=": return (a as number) <= (b as number);
    case "<": return (a as number) < (b as number);
    case "==": return a === b;
    default: return a !== b;
  }
}

const label = (id: string) => FACT_CATALOG[id]?.label ?? id;
const fmt = (f: Fact) => `${f.value}${f.unit ? ` ${f.unit}` : ""}`;

/** Fait utilisable ? Sinon note la donnée manquante et renvoie null (→ INCONNU). */
function usable(id: string, ctx: EvalContext, tr: EvalTrace): Fact | null | "NA" {
  const f = ctx.snapshot.facts[id];
  if (!f || UNUSABLE.has(f.status) || f.value === null || f.value === undefined) {
    tr.missing.add(id);
    return null;
  }
  if (f.status === "not_applicable") return "NA";
  tr.used.add(id);
  return f;
}

export function evaluate(c: Condition, ctx: EvalContext, tr: EvalTrace): Tri {
  if ("all" in c) {
    const r = c.all.map((x) => evaluate(x, ctx, tr));
    return r.includes("FALSE") ? "FALSE" : r.includes("UNKNOWN") ? "UNKNOWN" : "TRUE";
  }
  if ("any" in c) {
    const r = c.any.map((x) => evaluate(x, ctx, tr));
    return r.includes("TRUE") ? "TRUE" : r.includes("UNKNOWN") ? "UNKNOWN" : "FALSE";
  }
  if ("not" in c) {
    const r = evaluate(c.not, ctx, tr);
    return r === "TRUE" ? "FALSE" : r === "FALSE" ? "TRUE" : "UNKNOWN";
  }
  if ("status" in c) {
    const f = ctx.snapshot.facts[c.fact];
    const st = f?.status ?? "not_assessed";
    if (f) tr.used.add(c.fact);
    if (c.status.includes(st)) return "TRUE";
    // Donnée non évaluée ou illisible : on ne sait pas (jamais « faux » par défaut).
    if (st === "not_assessed" || st === "unknown") {
      tr.missing.add(c.fact);
      return "UNKNOWN";
    }
    return "FALSE";
  }
  if ("in" in c) {
    const f = usable(c.fact, ctx, tr);
    if (f === null) return "UNKNOWN";
    if (f === "NA") return "FALSE";
    return c.in.includes(f.value as string | number) ? "TRUE" : "FALSE";
  }
  if ("threshold" in c) {
    const t = THRESHOLDS[c.threshold];
    if (!t) throw new RuleDefinitionError(`seuil inconnu ${c.threshold}`);
    if (t.comparison !== c.op) throw new RuleDefinitionError(`opérateur ${c.op} différent de celui du seuil ${t.id} (${t.comparison})`);
    tr.thresholds.add(t.id);
    const f = usable(c.fact, ctx, tr);
    if (f === null) return "UNKNOWN";
    if (f === "NA") return "FALSE";
    if (f.unit !== t.unit) throw new RuleDefinitionError(`unité du fait ${c.fact} (${f.unit}) différente de celle du seuil ${t.id} (${t.unit})`);
    const ok = compare(f.value as number, c.op, t.value);
    tr.reasons.push(`${label(c.fact)} ${fmt(f)} ${ok ? "" : "non "}${c.op} ${t.value} ${t.unit}`);
    return ok ? "TRUE" : "FALSE";
  }
  if ("fact" in c && "op" in c) {
    const f = usable(c.fact, ctx, tr);
    if (f === null) return "UNKNOWN";
    if (f === "NA") return "FALSE";
    const ok = compare(f.value as number | string | boolean, c.op, c.value);
    tr.reasons.push(`${label(c.fact)} = ${fmt(f)}`);
    return ok ? "TRUE" : "FALSE";
  }
  if ("gestationalAge" in c) {
    const g = c.gestationalAge;
    let days: number | undefined;
    if (g.atObservationOf) {
      const f = ctx.snapshot.facts[g.atObservationOf];
      days = f?.gaDaysAtObservation;
      if (days == null) {
        tr.missing.add(`${g.atObservationOf}.terme_a_la_mesure`);
        return "UNKNOWN";
      }
      tr.used.add(g.atObservationOf);
    } else {
      const f = usable("ga_days", ctx, tr);
      if (f === null) return "UNKNOWN";
      if (f === "NA") return "FALSE";
      days = f.value as number;
    }
    let ok = true;
    for (const id of [g.minThreshold, g.maxThreshold]) {
      if (!id) continue;
      const t = THRESHOLDS[id];
      if (!t || t.unit !== "jours") throw new RuleDefinitionError(`seuil de terme invalide ${id}`);
      tr.thresholds.add(id);
      ok = ok && compare(days, t.comparison, t.value);
    }
    tr.reasons.push(`terme ${Math.floor(days / 7)} SA + ${days % 7} j ${ok ? "dans" : "hors de"} la fenêtre`);
    return ok ? "TRUE" : "FALSE";
  }
  if ("rule" in c) {
    const o = ctx.outcomes[c.rule];
    if (!o || o === "error") return "UNKNOWN";
    if (o === "indeterminate" && !c.outcome.includes("indeterminate")) return "UNKNOWN";
    return c.outcome.includes(o) ? "TRUE" : "FALSE";
  }
  if ("trend" in c) {
    const s = ctx.snapshot.series[c.trend.series] ?? [];
    const by = THRESHOLDS[c.trend.byThreshold];
    const win = THRESHOLDS[c.trend.withinDaysThreshold];
    if (!by || !win) throw new RuleDefinitionError("seuils de tendance inconnus");
    tr.thresholds.add(by.id).add(win.id);
    const last = s.at(-1);
    if (!last) { tr.missing.add(`serie.${c.trend.series}`); return "UNKNOWN"; }
    const since = new Date(new Date(`${last.at}T00:00:00Z`).getTime() - win.value * 86400000).toISOString().slice(0, 10);
    const first = s.find((p) => p.at >= since && p !== last);
    if (!first) { tr.missing.add(`serie.${c.trend.series}`); return "UNKNOWN"; }
    if (first.unit !== by.unit) throw new RuleDefinitionError("unité de tendance incohérente");
    const delta = c.trend.direction === "decrease" ? first.value - last.value : last.value - first.value;
    tr.used.add(`serie.${c.trend.series}`);
    tr.reasons.push(`${label(c.trend.series)} : ${first.value} → ${last.value} ${last.unit} (${first.at} → ${last.at})`);
    return delta >= by.value ? "TRUE" : "FALSE";
  }
  throw new RuleDefinitionError(`condition inconnue : ${JSON.stringify(c)}`);
}

/** Identifiants de faits, seuils et règles cités par une condition (contrôle statique des règles). */
export function references(c: Condition | undefined, acc = { facts: new Set<string>(), thresholds: new Set<string>(), rules: new Set<string>() }) {
  if (!c) return acc;
  if ("all" in c) c.all.forEach((x) => references(x, acc));
  else if ("any" in c) c.any.forEach((x) => references(x, acc));
  else if ("not" in c) references(c.not, acc);
  else if ("rule" in c) acc.rules.add(c.rule);
  else if ("gestationalAge" in c) {
    if (c.gestationalAge.atObservationOf) acc.facts.add(c.gestationalAge.atObservationOf);
    else acc.facts.add("ga_days");
    for (const t of [c.gestationalAge.minThreshold, c.gestationalAge.maxThreshold]) if (t) acc.thresholds.add(t);
  } else if ("trend" in c) {
    acc.facts.add(c.trend.series);
    acc.thresholds.add(c.trend.byThreshold).add(c.trend.withinDaysThreshold);
  } else {
    acc.facts.add(c.fact);
    if ("threshold" in c) acc.thresholds.add(c.threshold);
  }
  return acc;
}
