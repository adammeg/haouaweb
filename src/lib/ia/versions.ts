import { CLINICAL_KB_VERSION } from "@/lib/rag/clinical/kb-version";

/** Increment when changing the corresponding inference contract or implementation. */
export const ASSIST_VERSION = "assist-v4-sans-pronostic-fiv";
export const PROMPT_VERSION = "clinical-assist-v5-verified-recommendations";
/** Base clinique vérifiée (hawaemd_rag) + fiches de synthèse de repli. */
export const KNOWLEDGE_VERSION = `clinical-kb-${CLINICAL_KB_VERSION.ragCommit}-${CLINICAL_KB_VERSION.recommendations}-${CLINICAL_KB_VERSION.chunks}+syntheses-2026-11-14`;
export const ANALYSIS_SCHEMA_VERSION = "clinical-analysis-v1";
export const AI_CACHE_VERSION = `${ASSIST_VERSION}:${PROMPT_VERSION}:${KNOWLEDGE_VERSION}:${ANALYSIS_SCHEMA_VERSION}`;
