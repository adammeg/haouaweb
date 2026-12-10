# -*- coding: utf-8 -*-
"""Contrats d'interface du moteur clinique (phase 2, docs/clinical_engine/ARCHITECTURE_CIBLE.md).

* Schémas JSON (sous-ensemble validé par hawaemd_rag.schema.check) : cas d'entrée, observation, règle, évaluation.
  Exportés dans docs/clinical_engine/schemas/ par `python -m hawaemd_rag.engine schemas`.
* Protocoles Python des composants à brancher (extraction LLM, rédaction LLM, source FHIR, historique,
  authentification) : le noyau ne dépend que de ces signatures.
"""
from typing import List, Optional, Protocol

from ..schema import check

DATE = r"^\d{4}-\d{2}-\d{2}$"
SHA256 = r"^[0-9a-f]{64}$"
INPUT_STATUSES = ["recorded", "unknown", "not_documented", "not_performed", "not_applicable"]
PROVENANCES = ["manual", "ehr", "fhir", "device", "llm_extraction"]
OUTCOMES = ["not_triggered", "not_applicable", "excluded", "not_met", "met", "possible", "indeterminate"]
SEVERITIES = ["critical", "high", "moderate", "low", "info"]
STR_OR_NULL = {"type": ["string", "null"]}

OBSERVATION_SCHEMA = {
    "title": "Observation datée d'une patiente",
    "type": "object",
    "required": ["var"],
    "additionalProperties": False,
    "properties": {
        "var": {"type": "string", "pattern": r"^[a-z0-9_]+$", "maxLength": 64},
        "value": {"description": "type selon variables.json (booléen, nombre, liste, date, « 24+3 » pour ga_days)"},
        "unit": {"type": "string", "maxLength": 20},
        "status": {"type": "string", "enum": INPUT_STATUSES},
        "observed_at": {"type": "string", "pattern": DATE},
        "source": {"type": "string", "maxLength": 200},
        "dating_reference": {"type": "boolean"},
        "date_approximate": {"type": "boolean", "description": "date de mesure non recueillie (ex. date de sauvegarde du dossier)"},
        "provenance": {"type": "string", "enum": PROVENANCES},
        "confirmed_by_clinician": {"type": "boolean"},
    },
}

CASE_SCHEMA = {
    "title": "Cas soumis au moteur clinique",
    "type": "object",
    "required": ["observations"],
    "additionalProperties": False,
    "allowUnderscoreKeys": True,
    "properties": {
        "patient_ref": {"type": "string", "minLength": 1, "maxLength": 128},
        "reference_date": {"type": "string", "pattern": DATE},
        "observations": {"type": "array", "items": OBSERVATION_SCHEMA},
    },
}

_CONDITION = {"type": "object", "description": "{all|any|not|always} ou feuille {var, op, value|min|max|values|days, unit, anchor|by_unit} ; "
                                              "op : >= > <= < == != between is_true is_false in known observed_within rising falling"}
RULE_SCHEMA = {
    "title": "Règle clinique du moteur HawaeMD",
    "type": "object",
    "additionalProperties": False,
    "required": ["rule_id", "version", "title", "domain", "subdomain", "pathology_ids", "kind", "severity", "priority",
                 "applicability", "criteria", "required_variables", "action", "evidence", "status", "limitations",
                 "effective_date", "tests"],
    "properties": {
        "rule_id": {"type": "string", "pattern": r"^[A-Z]{2}-[A-Z0-9-]+-\d{3}$"},
        "version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
        "title": {"type": "string", "minLength": 5},
        "domain": {"type": "string", "enum": ["obstetrique", "gynecologie", "oncologie", "pma", "senologie", "echographie",
                                              "transversal"]},
        "subdomain": {"type": "string", "minLength": 1},
        "pathology_ids": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": r"^(OB|GY|ON|PM|EC)-\d{2}$"}},
        "trigger": {"type": "string"},
        "trigger_variables": {"type": "array", "items": {"type": "string"}},
        "kind": {"type": "string", "enum": ["emergency", "alert", "diagnostic_criterion", "risk", "recommendation", "information"]},
        "severity": {"type": "string", "enum": SEVERITIES},
        "priority": {"type": "integer", "minimum": 0, "maximum": 100},
        "applicability": _CONDITION, "criteria": _CONDITION,
        "exclusions": {"type": "array", "items": _CONDITION},
        "required_variables": {"type": "array", "items": {"type": "string"}},
        "optional_variables": {"type": "array", "items": {"type": "string"}},
        "contraindication_checks": {"type": "array", "items": {"type": "string"}},
        "action": {"type": "object", "required": ["type", "message", "quote_refs"], "additionalProperties": False,
                   "properties": {"type": {"type": "string"}, "message": {"type": "string", "minLength": 10},
                                  "quote_refs": {"type": "array", "minItems": 1, "items": {"type": "string"}}}},
        "evidence": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["ref"],
                                                                "properties": {"ref": {"type": "string"}, "role": {"type": "string"}}}},
        "divergences": STR_OR_NULL, "interpretation_notes": STR_OR_NULL,
        "limitations": {"type": "string", "minLength": 5},
        "conflicts_with": {"type": "array", "items": {"type": "string"}},
        "depends_on": {"type": "array", "items": {"type": "string"}},
        "action_branches": {"type": "array", "items": {
            "type": "object", "required": ["when", "message", "quote_refs"], "additionalProperties": False,
            "properties": {"when": _CONDITION, "message": {"type": "string", "minLength": 10},
                           "quote_refs": {"type": "array", "minItems": 1, "items": {"type": "string"}}}}},
        "supersedes": STR_OR_NULL,
        "effective_date": {"type": "string", "pattern": DATE},
        "status": {"type": "string", "enum": ["draft", "pending_validation", "validated", "deprecated", "superseded"]},
        "reviewer": STR_OR_NULL, "reviewed_at": STR_OR_NULL, "validated_sha256": STR_OR_NULL, "review_note": STR_OR_NULL,
        "tests": {"type": "array", "minItems": 1, "items": {
            "type": "object", "required": ["name", "observations", "expect"],
            "properties": {"name": {"type": "string"}, "observations": {"type": "array", "items": OBSERVATION_SCHEMA},
                           "expect": {"type": "string", "enum": OUTCOMES}}}},
    },
}

_FINDING = {"type": "object", "required": ["evidence_ref"],
            "description": "feuille {var, op, value?, unit?, anchor, evidence_ref} ou groupe {any: [...], label, evidence_ref}"}
_HYPOTHESIS = {
    "type": "object", "additionalProperties": False,
    "required": ["id", "label", "must_not_miss", "evidence", "supporting", "against"],
    "properties": {
        "id": {"type": "string", "pattern": r"^[a-z0-9_]+$"}, "label": {"type": "string", "minLength": 3},
        "must_not_miss": {"type": "boolean"},
        "evidence": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["ref"]}},
        "reassurance_guard_ref": {"type": "string"},
        "supporting": {"type": "array", "minItems": 1, "items": _FINDING},
        "against": {"type": "array", "items": _FINDING},
        "investigations": {"type": "array", "items": {"type": "string"}},
        "related_rules": {"type": "array", "items": {"type": "string"}},
        "limitations": {"type": "string"}}}
PRESENTATION_SCHEMA = {
    "title": "Présentation clinique (diagnostic différentiel)",
    "type": "object", "additionalProperties": False,
    "required": ["presentation_id", "version", "title", "pathology_ids", "trigger", "scope_note", "hypotheses", "status", "tests"],
    "properties": {
        "presentation_id": {"type": "string", "pattern": r"^DDX-[A-Z0-9-]+-\d{3}$"},
        "version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
        "title": {"type": "string", "minLength": 5},
        "pathology_ids": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": r"^(OB|GY|ON|PM|EC)-\d{2}$"}},
        "trigger": {"type": "object"},
        "scope_note": {"type": "string", "minLength": 20},
        "hypotheses": {"type": "array", "minItems": 1, "items": _HYPOTHESIS},
        "status": {"type": "string", "enum": ["draft", "pending_validation", "validated", "deprecated", "superseded"]},
        "reviewer": STR_OR_NULL, "reviewed_at": STR_OR_NULL, "validated_sha256": STR_OR_NULL, "review_note": STR_OR_NULL,
        "tests": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "observations", "expect"]}}}}

_QUOTE = {"type": ["object", "null"], "required": ["ref", "quote", "source_document_id"]}
ASSESSMENT_SCHEMA = {
    "title": "Évaluation structurée produite par le moteur",
    "type": "object",
    "required": ["engine", "reference_date", "clinical_situation", "patient_context", "input_errors", "alerts", "rules",
                 "scores", "diagnostic_criteria_met", "recommendations", "risk_assessment", "contradictions",
                 "missing_information", "recommended_investigations", "abstentions", "validation", "evidence", "differential",
                 "limitations", "disclaimer", "assessment_sha256"],
    "properties": {
        "engine": {"type": "object", "required": ["version", "ruleset_sha256", "mode", "pending_rules_used"],
                   "properties": {"ruleset_sha256": {"type": "string", "pattern": SHA256},
                                  "mode": {"type": "string", "enum": ["development", "strict"]}}},
        "reference_date": {"type": "string", "pattern": DATE},
        "alerts": {"type": "array", "items": {
            "type": "object", "required": ["alert_id", "rule_id", "kind", "severity", "outcome", "message", "quotes",
                                           "validator", "validation_status", "acknowledged", "possible_only"],
            "properties": {"kind": {"type": "string", "enum": ["emergency", "alert"]},
                           "severity": {"type": "string", "enum": SEVERITIES},
                           "outcome": {"type": "string", "enum": ["met", "possible"]},
                           "quotes": {"type": "array", "minItems": 1, "items": _QUOTE}}}},
        "rules": {"type": "array", "items": {"type": "object", "required": ["rule_id", "version", "outcome", "missing", "used"],
                                             "properties": {"outcome": {"type": "string", "enum": OUTCOMES}}}},
        "scores": {"type": "array", "items": {"type": "object", "required": ["score_id", "source_refs"]}},
        "recommendations": {"type": "array", "items": {"type": "object", "required": ["rule_id", "message", "quotes"],
                                                       "properties": {"quotes": {"type": "array", "minItems": 1, "items": _QUOTE}}}},
        "missing_information": {"type": "array", "items": {"type": "object", "required": ["var", "status", "level", "needed_for"],
                                                           "properties": {"level": {"type": "string", "enum": ["mandatory", "recommended"]}}}},
        "contradictions": {"type": "array", "items": {"type": "object", "required": ["type", "severity", "resolution_status"]}},
        "differential": {"type": "array", "items": {"type": "object", "required": ["presentation_id", "triggered"],
                                                    "properties": {"hypotheses": {"type": "array", "items": {
                                                        "type": "object", "required": ["id", "rank", "must_not_miss", "status",
                                                                                       "supporting_present", "supporting_unknown", "sources"]}}}}},
        "disclaimer": {"type": "string", "minLength": 20},
        "assessment_sha256": {"type": "string", "pattern": SHA256},
    },
}


def validate(schema: dict, obj) -> List[str]:
    return check(schema, obj)


# ---------------------------------------------------------------------- protocoles des composants à brancher
class KnowledgeSource(Protocol):
    def get(self, ref: str) -> Optional[dict]: ...
    def citation(self, ref: str) -> Optional[dict]: ...


class ClinicalExtractor(Protocol):
    """Texte libre -> observations PROPOSÉES. Chaque observation rendue doit porter provenance="llm_extraction" et
    confirmed_by_clinician=False ; le moteur refuse ces observations tant que le médecin ne les a pas confirmées."""
    def extract(self, text: str, reference_date: str) -> List[dict]: ...


class NarrativeWriter(Protocol):
    """Évaluation -> texte lisible. Publié seulement si IndependentValidator.validate_narrative ne le rejette pas."""
    def write(self, assessment: dict) -> str: ...


class ObservationSource(Protocol):
    """Adaptateur externe (FHIR R4, DPI, laboratoire) -> cas conforme à CASE_SCHEMA."""
    def case_for(self, patient_ref: str, reference_date: str) -> dict: ...


class AssessmentStore(Protocol):
    """Historique pseudonymisé des évaluations (réévaluation)."""
    def save(self, patient_pseudonym: str, assessment: dict) -> None: ...
    def latest(self, patient_pseudonym: str) -> Optional[dict]: ...


class Authenticator(Protocol):
    """Jeton ou session -> rôle (physician, reviewer, admin) ; None si non authentifié."""
    def role_for(self, credentials: str) -> Optional[str]: ...
