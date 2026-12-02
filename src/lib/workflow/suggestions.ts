/**
 * Contrat des suggestions affichées (scores, alertes, conduites) : chaque suggestion porte sa règle, sa raison, ses
 * sources, le niveau de preuve publié et la version du référentiel. Pas de source, pas d'affichage.
 */
import type { ScoreOutput } from "@/lib/assist/types";
import { CLINICAL_KB_VERSION } from "@/lib/rag/clinical/kb-version";
import { SOURCES_SCORES, type SourceRef } from "./sources";
import { VERSION_SEUILS } from "./seuils";

export type Suggestion = {
  regle_id: string;
  type: "score" | "alerte" | "conduite";
  libelle: string;
  /** Raison en une ligne. */
  raison: string;
  niveau: ScoreOutput["risk_level"];
  sources: SourceRef[];
  niveau_preuve?: string;
  version_referentiel: string;
  seuils_utilises: { id: string; valeur: number; unite: string }[];
};

export const VERSION_REFERENTIEL = `${VERSION_SEUILS}+rag-${CLINICAL_KB_VERSION.ragCommit}`;

/** Convertit une sortie d'Assist en suggestion, avec les sources enregistrées pour ce score (éventuellement aucune). */
export function versSuggestion(out: ScoreOutput, type: Suggestion["type"] = "score"): Suggestion {
  const sources = SOURCES_SCORES[out.score_name] ?? [];
  const seuils = (out.metadata?.seuils as Suggestion["seuils_utilises"] | undefined) ?? [];
  return {
    regle_id: out.score_name,
    type,
    libelle: out.score_name,
    raison: out.interpretation.split("\n")[0]!.slice(0, 200),
    niveau: out.risk_level,
    sources,
    niveau_preuve: sources.map((s) => s.niveauPreuve).filter(Boolean).join(" ; ") || undefined,
    version_referentiel: VERSION_REFERENTIEL,
    seuils_utilises: seuils,
  };
}

/** Porte d'affichage : une suggestion sans source n'est jamais montrée. */
export function estAffichable(s: Suggestion): boolean {
  return s.sources.length > 0 && s.sources.every((src) => src.societe && src.document && src.annee && src.section);
}
