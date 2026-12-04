/**
 * Registre des règles : enregistrement avec contrôle du schéma, versions, retour arrière tracé, ordre des
 * dépendances (détection des cycles), index des faits pour la réévaluation incrémentale, statut de gouvernance.
 */
import { references, RuleDefinitionError } from "./conditions";
import { FACT_CATALOG, stableHash } from "./facts";
import { effectiveStatus, type DecisionRequest } from "./governance";
import { THRESHOLDS } from "./thresholds";
import type { GovernanceEvent, Rule, RuleStatus } from "./types";

const SEMVER = /^\d+\.\d+\.\d+$/;
const cmpSemver = (a: string, b: string) => {
  const pa = a.split(".").map(Number);
  const pb = b.split(".").map(Number);
  for (let i = 0; i < 3; i++) if (pa[i] !== pb[i]) return pa[i]! - pb[i]!;
  return 0;
};

export type RegistryChange = { at: string; by: string; action: "register" | "rollback"; ruleId: string; version: string; justification: string };

/** Contrôle statique d'une règle : renvoie la liste des erreurs (vide si la règle est valide). */
export function validateRule(r: Rule, known: Set<string> = new Set()): string[] {
  const e: string[] = [];
  const need = (ok: unknown, msg: string) => { if (!ok) e.push(`${r.id ?? "?"} : ${msg}`); };
  need(/^[A-Z]{2,5}-[A-Z0-9]{2,6}-\d{3}$/.test(r.id ?? ""), "identifiant invalide (format DOM-SUJET-000)");
  need(SEMVER.test(r.version ?? ""), "version sémantique attendue");
  for (const k of ["name", "domain", "subdomain", "topic", "objective", "description", "effectiveDate"] as const) need(typeof r[k] === "string" && r[k].trim(), `champ ${k} vide`);
  need(r.output?.title && r.output?.recommendation && r.output?.action, "sortie incomplète");
  need(["CRITICAL", "HIGH", "MODERATE", "LOW", "INFORMATIONAL"].includes(r.severity), "sévérité inconnue");
  need(Number.isInteger(r.priority) && r.priority >= 0 && r.priority <= 100, "priorité entière de 0 à 100");
  need(["DRAFT", "UNDER_REVIEW"].includes(r.authoredStatus), "statut d'écriture DRAFT ou UNDER_REVIEW seulement");
  need(r.references?.length > 0, "aucune référence : pas de source, pas de règle");
  for (const ref of r.references ?? []) {
    need(ref.ragId && ref.quote?.trim().length >= 15, `référence ${ref.ragId} sans unité du RAG ou sans extrait`);
    need("strength" in ref && "evidenceLevel" in ref, `référence ${ref.ragId} : force et niveau de preuve à déclarer (null si absents)`);
  }
  const refs = references(r.applicability);
  references(r.exclusion, refs);
  references(r.trigger, refs);
  for (const c of r.contraindications ?? []) references(c.when, refs);
  for (const f of refs.facts) need(f in FACT_CATALOG || f.startsWith("serie."), `fait inconnu ${f}`);
  for (const t of refs.thresholds) {
    need(t in THRESHOLDS, `seuil inconnu ${t}`);
    need(r.thresholds.includes(t), `seuil ${t} utilisé mais non déclaré`);
  }
  for (const t of r.thresholds) need(refs.thresholds.has(t), `seuil ${t} déclaré mais non utilisé`);
  for (const f of r.requiredFacts) need(f in FACT_CATALOG, `fait requis inconnu ${f}`);
  for (const dep of refs.rules) need(r.dependsOn.includes(dep), `règle ${dep} citée sans être déclarée dans dependsOn`);
  for (const s of r.subsumedBy ?? []) {
    need(r.dependsOn.includes(s.rule), `subsumedBy ${s.rule} doit être une dépendance déclarée`);
    need(s.justification?.trim().length >= 20, `subsumedBy ${s.rule} sans justification clinique`);
  }
  if (known.size) for (const dep of r.dependsOn) need(known.has(dep), `dépendance inconnue ${dep}`);
  const outs = new Set((r.tests ?? []).map((t) => t.expect));
  need(outs.has("triggered"), "aucun cas de test déclenchant");
  need(outs.has("not_triggered") || outs.has("not_applicable"), "aucun cas de test non déclenchant");
  need(outs.has("indeterminate"), "aucun cas de test de donnée manquante (indéterminé)");
  need(r.limitations?.length > 0, "limites cliniques à documenter");
  return e;
}

export class RuleRegistry {
  private versions = new Map<string, Map<string, Rule>>();
  private pinned = new Map<string, string>();
  private journal: DecisionRequest[];
  readonly changes: RegistryChange[] = [];
  private orderCache: string[] | null = null;

  constructor(rules: Rule[] = [], journal: DecisionRequest[] = [], by = "catalogue") {
    this.journal = [...journal];
    const ids = new Set(rules.map((r) => r.id));
    const errors = rules.flatMap((r) => validateRule(r, ids));
    if (errors.length) throw new RuleDefinitionError(`Catalogue invalide :\n${errors.join("\n")}`);
    for (const r of rules) this.add(r, by, "chargement du catalogue versionné");
    this.order(); // détecte les cycles dès le chargement
    for (const r of this.current()) this.status(r.id); // décisions du journal contrôlées dès le chargement
  }

  private add(r: Rule, by: string, justification: string) {
    const m = this.versions.get(r.id) ?? new Map<string, Rule>();
    if (m.has(r.version)) throw new RuleDefinitionError(`${r.id} ${r.version} déjà enregistrée : une version publiée ne se modifie pas`);
    m.set(r.version, Object.freeze(structuredClone(r)) as Rule);
    this.versions.set(r.id, m);
    this.changes.push({ at: new Date().toISOString(), by, action: "register", ruleId: r.id, version: r.version, justification });
    this.orderCache = null;
  }

  /** Nouvelle version d'une règle (jamais de modification en place). */
  register(r: Rule, by: string, justification: string) {
    const known = new Set([...this.versions.keys(), r.id]);
    const errors = validateRule(r, known);
    if (errors.length) throw new RuleDefinitionError(errors.join("\n"));
    if (!justification?.trim()) throw new RuleDefinitionError("justification obligatoire");
    this.add(r, by, justification);
    this.order();
  }

  /** Retour à une version antérieure : tracé, justifié ; la version suivante reste enregistrée. */
  rollback(ruleId: string, version: string, by: string, justification: string) {
    if (!this.versions.get(ruleId)?.has(version)) throw new RuleDefinitionError(`${ruleId} ${version} inconnue`);
    if (!justification?.trim()) throw new RuleDefinitionError("justification obligatoire");
    this.pinned.set(ruleId, version);
    this.changes.push({ at: new Date().toISOString(), by, action: "rollback", ruleId, version, justification });
    this.orderCache = null;
  }

  get(ruleId: string): Rule | undefined {
    const m = this.versions.get(ruleId);
    if (!m) return undefined;
    const pin = this.pinned.get(ruleId);
    if (pin) return m.get(pin);
    return [...m.values()].sort((a, b) => cmpSemver(b.version, a.version))[0];
  }

  allVersions(ruleId: string): Rule[] {
    return [...(this.versions.get(ruleId)?.values() ?? [])].sort((a, b) => cmpSemver(a.version, b.version));
  }

  current(): Rule[] {
    return [...this.versions.keys()].map((id) => this.get(id)!).filter(Boolean);
  }

  status(ruleId: string): { status: RuleStatus; history: GovernanceEvent[] } {
    const r = this.get(ruleId);
    if (!r) throw new RuleDefinitionError(`règle inconnue ${ruleId}`);
    return effectiveStatus(r, this.journal);
  }

  /** Ordre d'évaluation : dépendances d'abord (tri topologique) ; un cycle est une erreur de catalogue. */
  order(): string[] {
    if (this.orderCache) return this.orderCache;
    const rules = new Map(this.current().map((r) => [r.id, r]));
    const out: string[] = [];
    const state = new Map<string, 1 | 2>();
    const visit = (id: string, path: string[]) => {
      if (state.get(id) === 2) return;
      if (state.get(id) === 1) throw new RuleDefinitionError(`cycle de dépendances : ${[...path, id].join(" → ")}`);
      state.set(id, 1);
      for (const d of rules.get(id)?.dependsOn ?? []) {
        if (!rules.has(d)) throw new RuleDefinitionError(`${id} dépend de ${d}, absente du catalogue`);
        visit(d, [...path, id]);
      }
      state.set(id, 2);
      out.push(id);
    };
    for (const id of [...rules.keys()].sort()) visit(id, []);
    this.orderCache = out;
    return out;
  }

  /** Faits lus par chaque règle (index de la réévaluation incrémentale). */
  factsOf(ruleId: string): Set<string> {
    const r = this.get(ruleId)!;
    const refs = references(r.applicability);
    references(r.exclusion, refs);
    references(r.trigger, refs);
    for (const c of r.contraindications ?? []) references(c.when, refs);
    return new Set([...refs.facts, ...r.requiredFacts, ...r.optionalFacts]);
  }

  /** Empreinte du catalogue courant (règles, versions, statuts) : entre dans chaque résultat. */
  catalogVersion(): string {
    return `rules-${stableHash(this.current().map((r) => [r.id, r.version, this.status(r.id).status]))}`;
  }
}
