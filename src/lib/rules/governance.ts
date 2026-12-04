/**
 * Gouvernance clinique des règles : cycle de vie, rôles, journal immuable des décisions.
 *
 * DRAFT → UNDER_REVIEW → APPROVED → ACTIVE ; ACTIVE ↔ SUSPENDED ; UNDER_REVIEW → DRAFT (révision demandée ou rejet) ;
 * tout statut → DEPRECATED (retrait, définitif).
 * - approuver (→ APPROVED) : relecteur clinique uniquement, avec références vérifiées et tests passés ;
 * - activer (→ ACTIVE) : administrateur des règles, seulement une version APPROUVÉE ;
 * - l'auteur d'une version ne peut pas l'approuver lui-même (double regard) ;
 * - toute décision porte une justification ; le journal n'est jamais réécrit.
 *
 * Les décisions sont versionnées avec le code (`governance-decisions.ts`) : aucune règle clinique ne se modifie par
 * l'interface ou l'API.
 */
import type { GovernanceEvent, GovernanceRole, Rule, RuleStatus } from "./types";

const TRANSITIONS: Record<RuleStatus, RuleStatus[]> = {
  DRAFT: ["UNDER_REVIEW", "DEPRECATED"],
  UNDER_REVIEW: ["APPROVED", "DRAFT", "DEPRECATED"],
  APPROVED: ["ACTIVE", "UNDER_REVIEW", "DEPRECATED"],
  ACTIVE: ["SUSPENDED", "DEPRECATED"],
  SUSPENDED: ["ACTIVE", "UNDER_REVIEW", "DEPRECATED"],
  DEPRECATED: [],
};

const ROLE_FOR: Partial<Record<RuleStatus, GovernanceRole[]>> = {
  UNDER_REVIEW: ["author", "clinical_reviewer", "rule_admin"],
  DRAFT: ["clinical_reviewer"],
  APPROVED: ["clinical_reviewer"],
  ACTIVE: ["rule_admin"],
  SUSPENDED: ["clinical_reviewer", "rule_admin"],
  DEPRECATED: ["clinical_reviewer", "rule_admin"],
};

export type DecisionRequest = Omit<GovernanceEvent, "from"> & {
  ruleId: string;
  /** Pour une approbation : vérification des références et tests passés (exigés). */
  referencesVerified?: boolean;
  testsPassed?: boolean;
  /** Auteur de la version (refus de l'auto-approbation). */
  authoredBy?: string;
};

export class GovernanceError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "GovernanceError";
  }
}

/** Contrôle une décision ; renvoie l'événement à consigner ou lève une erreur explicite. */
export function checkDecision(current: RuleStatus, req: DecisionRequest): GovernanceEvent {
  if (!TRANSITIONS[current].includes(req.to)) throw new GovernanceError(`${req.ruleId} : transition ${current} → ${req.to} interdite`);
  if (!ROLE_FOR[req.to]?.includes(req.role)) throw new GovernanceError(`${req.ruleId} : le rôle ${req.role} ne peut pas passer une règle en ${req.to}`);
  if (!req.justification?.trim() || req.justification.trim().length < 10) throw new GovernanceError(`${req.ruleId} : justification obligatoire`);
  if (!req.by?.trim()) throw new GovernanceError(`${req.ruleId} : décideur non identifié`);
  if (req.to === "APPROVED") {
    if (!req.referencesVerified) throw new GovernanceError(`${req.ruleId} : références non vérifiées`);
    if (!req.testsPassed) throw new GovernanceError(`${req.ruleId} : tests non passés`);
    if (req.authoredBy && req.authoredBy === req.by) throw new GovernanceError(`${req.ruleId} : l'auteur ne peut pas approuver sa propre règle`);
  }
  return { at: req.at, by: req.by, role: req.role, from: current, to: req.to, version: req.version, justification: req.justification.trim() };
}

/** Statut effectif d'une version : statut d'écriture, puis décisions du journal pour cette version, dans l'ordre. */
export function effectiveStatus(rule: Rule, journal: DecisionRequest[]): { status: RuleStatus; history: GovernanceEvent[] } {
  let status: RuleStatus = rule.authoredStatus;
  const history: GovernanceEvent[] = [];
  for (const e of journal.filter((x) => x.ruleId === rule.id && x.version === rule.version).sort((a, b) => a.at.localeCompare(b.at))) {
    const ev = checkDecision(status, e);
    history.push(ev);
    status = ev.to;
  }
  return { status, history };
}

export const ACTIONABLE_STATUS: RuleStatus = "ACTIVE";
