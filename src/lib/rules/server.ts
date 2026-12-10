/**
 * Partie serveur du moteur de règles : chargement du dossier autorisé, évaluation, confrontation à Assist, preuves du
 * RAG, rapport d'administration. Jamais importée côté navigateur (lit la base clinique et MongoDB).
 */
import { getWorkspaceByDoctorId } from "@/lib/db/workspace-repository";
import { getClinicalResponder } from "@/lib/rag/clinical/store";
import { runAssist } from "@/lib/assist";
import { profileFromSnapshot } from "@/lib/assist/profile";
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { crossCheckAssist } from "./assist-bridge";
import { evaluateRules, runRuleTests } from "./engine";
import { explain, type Explanation } from "./explain";
import { buildFactSnapshot, snapshotFromInputs } from "./facts";
import { getRuleRegistry } from "./index";
import { evidenceFor, sourceDivergences, verifyRuleReferences, type Evidence } from "./rag-link";
import type { EvaluationResult, Fact, FactSnapshot, Finding, Suppression } from "./types";

/** Données saisissables au poste et absentes du dossier structuré (liste fermée). */
export const POSTE_FACTS = new Set(["haemodynamic_instability", "in_labour", "gestational_hypertension", "pregnancy_unknown_location"]);

export class RulesInputError extends Error {
  constructor(message: string, readonly status: 400 | 404) {
    super(message);
  }
}

export async function loadPatientForRules(doctorId: string, patientId: string): Promise<{ patient: PatientSnapshot; historique: ConsultationEntry[] }> {
  const id = patientId.trim();
  if (!id) throw new RulesInputError("Dossier manquant", 400);
  const ws = await getWorkspaceByDoctorId(doctorId);
  for (const [user, patients] of Object.entries(ws?.workspace.patientsByUser ?? {})) {
    if (patients && Object.prototype.hasOwnProperty.call(patients, id)) {
      return { patient: patients[id]!, historique: ws?.workspace.historyByUser?.[user]?.[id] ?? [] };
    }
  }
  throw new RulesInputError("Dossier introuvable ou non autorisé", 404);
}

export function parsePosteFacts(raw: unknown): Record<string, Partial<Fact> & { value: boolean }> {
  const out: Record<string, Partial<Fact> & { value: boolean }> = {};
  if (raw == null) return out;
  if (typeof raw !== "object" || Array.isArray(raw)) throw new RulesInputError("faits du poste invalides", 400);
  for (const [k, v] of Object.entries(raw as Record<string, unknown>)) {
    if (!POSTE_FACTS.has(k)) throw new RulesInputError(`fait non saisissable au poste : ${k}`, 400);
    if (typeof v !== "boolean") throw new RulesInputError(`${k} : booléen attendu`, 400);
    out[k] = { value: v, source: { kind: "input", ref: "saisie au poste" } };
  }
  return out;
}

export type RulesPayload = {
  result: EvaluationResult;
  explanations: Record<string, Explanation>;
  evidence: Record<string, Evidence[]>;
};

// Suivi des performances du processus (aucune donnée de patiente).
const perf = { evaluations: 0, totalMs: 0, maxMs: 0, errors: 0 };
export const rulesPerformance = () => ({ ...perf, meanMs: perf.evaluations ? Math.round((perf.totalMs / perf.evaluations) * 1000) / 1000 : 0 });

/** Dernière évaluation par dossier (processus courant) : réévaluation incrémentale quand le dossier change. */
const lastByPatient = new Map<string, { snapshot: FactSnapshot; result: EvaluationResult }>();

export function runClinicalRules(input: {
  doctorId: string;
  patient: PatientSnapshot;
  historique?: ConsultationEntry[];
  poste?: Record<string, Partial<Fact> & { value: boolean }>;
  mode?: "production" | "review";
  detail?: "standard" | "academic";
  suppressions?: Suppression[];
  at?: Date;
  /** Reçoit l'évaluation complète (trace entière) avant la minimisation de la réponse : mode fantôme. */
  observer?: (full: EvaluationResult) => void;
}): RulesPayload {
  const registry = getRuleRegistry();
  const key = `${input.doctorId}:${input.patient.id}`;
  try {
    const snapshot = buildFactSnapshot(input.patient, { now: input.at, historique: input.historique, extra: input.poste });
    const previous = lastByPatient.get(key);
    const result = evaluateRules(snapshot, registry, { mode: input.mode, suppressions: input.suppressions, previous, at: input.at });
    const bundle = getClinicalResponder()?.bundle;
    if (bundle) result.conflicts.push(...sourceDivergences(result.trace, bundle));
    try {
      result.conflicts.push(...crossCheckAssist(result, runAssist(profileFromSnapshot(input.patient))));
    } catch (e) {
      console.error("[rules] confrontation à Assist impossible :", (e as Error).message);
    }
    lastByPatient.set(key, { snapshot, result: { ...result, trace: [...result.trace] } });
    if (lastByPatient.size > 2_000) lastByPatient.delete(lastByPatient.keys().next().value!);
    perf.evaluations++;
    perf.totalMs += result.metrics.durationMs;
    perf.maxMs = Math.max(perf.maxMs, result.metrics.durationMs);

    const shown: Finding[] = [...result.findings, ...result.underReview];
    const explanations = Object.fromEntries(shown.map((f) => [f.ruleId, explain(f, input.detail ?? "standard")]));
    const evidence = bundle ? Object.fromEntries(shown.map((f) => [f.ruleId, evidenceFor(f, bundle)])) : {};
    if (input.observer) {
      try {
        input.observer({ ...result, trace: [...result.trace] });
      } catch (e) {
        console.error("[rules] observateur de l'évaluation en échec :", (e as Error).message);
      }
    }
    // Minimisation : la trace complète (toutes les règles) n'est renvoyée qu'en mode relecture.
    if (input.mode !== "review") result.trace = result.trace.filter((f) => f.outcome !== "not_triggered" && f.outcome !== "not_applicable");
    return { result, explanations, evidence };
  } catch (e) {
    perf.errors++;
    throw e;
  }
}

/** Rapport d'administration : catalogue, statuts, références, tests, conflits possibles, performances. */
export function rulesAdminReport() {
  const registry = getRuleRegistry();
  const bundle = getClinicalResponder()?.bundle ?? null;
  const rules = registry.current();
  const refs = bundle ? verifyRuleReferences(rules, bundle) : [];
  const rows = rules.map((r) => {
    const st = registry.status(r.id);
    const tests = runRuleTests(registry, r.id, (facts) => snapshotFromInputs(facts));
    const myRefs = refs.filter((c) => c.ruleId === r.id);
    return {
      id: r.id,
      version: r.version,
      versions: registry.allVersions(r.id).map((v) => v.version),
      name: r.name,
      domain: r.domain,
      subdomain: r.subdomain,
      topic: r.topic,
      severity: r.severity,
      urgency: r.urgency,
      priority: r.priority,
      status: st.status,
      history: st.history,
      lastReviewDate: r.lastReviewDate,
      references: r.references.map((x) => ({ ragId: x.ragId, organisation: x.organisation, document: x.document, publicationDate: x.publicationDate })),
      referenceProblems: myRefs.flatMap((c) => c.problems.map((p) => `${c.ragId} : ${p}`)),
      referencesReviewDue: myRefs.filter((c) => c.reviewDue).map((c) => c.ragId),
      tests: { total: tests.length, passed: tests.filter((t) => t.pass).length, failures: tests.filter((t) => !t.pass) },
      limitations: r.limitations,
    };
  });
  const byTopic = new Map<string, typeof rows>();
  for (const r of rows) byTopic.set(r.topic, [...(byTopic.get(r.topic) ?? []), r]);
  const potentialConflicts = [...byTopic.values()]
    .filter((g) => new Set(g.flatMap((r) => r.references.map((x) => x.organisation))).size > 1)
    .map((g) => ({ topic: g[0]!.topic, rules: g.map((r) => r.id) }));
  return {
    catalogVersion: registry.catalogVersion(),
    ragAvailable: Boolean(bundle),
    rules: rows,
    untested: rows.filter((r) => r.tests.total === 0 || r.tests.passed < r.tests.total).map((r) => r.id),
    potentialConflicts,
    registryChanges: registry.changes,
    performance: rulesPerformance(),
  };
}

