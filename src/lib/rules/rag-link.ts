/**
 * Lien avec le RAG clinique vérifié. Le RAG fournit les SOURCES ; les règles fournissent la LOGIQUE. Un texte
 * retrouvé par le RAG n'est jamais exécuté comme une règle.
 *
 * - `verifyRuleReferences` : chaque référence d'une règle existe dans la base, a le statut VERIFIED, l'extrait cité
 *   y figure mot pour mot, la force et le niveau de preuve sont ceux du RAG (jamais convertis), le seuil cité est dans
 *   l'extrait ; la date du document sert à repérer les références à revoir.
 * - `evidenceFor` : la preuve affichée avec une constatation (organisation, document, version, page, numéro, force,
 *   niveau, extrait, date de vérification, divergences déclarées par le RAG).
 * - `sourceDivergences` : divergences entre sociétés savantes enregistrées dans le RAG pour une unité citée →
 *   conflit « source_divergence », jamais tranché automatiquement.
 */
import type { ClinicalBundle, ClinicalUnit } from "@/lib/rag/clinical/responder";
import { THRESHOLDS } from "./thresholds";
import type { Conflict, Finding, Rule, RuleReference } from "./types";

/** Intervalle de relecture des références (paramètre de gouvernance, pas un seuil clinique). */
export const REFERENCE_REVIEW_INTERVAL_YEARS = 5;

const norm = (s: string) => s.replace(/\s+/g, " ").trim();

export type ReferenceCheck = {
  ruleId: string;
  ragId: string;
  exists: boolean;
  verified: boolean;
  quoteFound: boolean;
  strengthMatches: boolean;
  levelMatches: boolean;
  documentDate: string | null;
  reviewDue: boolean;
  divergences: unknown;
  problems: string[];
};

export function unitIndex(bundle: ClinicalBundle): Map<string, ClinicalUnit> {
  return new Map(bundle.units.map((u) => [u.id, u]));
}

export function verifyRuleReferences(rules: Rule[], bundle: ClinicalBundle, today = new Date()): ReferenceCheck[] {
  const units = unitIndex(bundle);
  const out: ReferenceCheck[] = [];
  for (const r of rules) {
    for (const ref of r.references) {
      const u = units.get(ref.ragId);
      const doc = u ? bundle.documents[u.docId] : undefined;
      const problems: string[] = [];
      const quoteFound = Boolean(u && norm(u.text).includes(norm(ref.quote)));
      const strengthMatches = Boolean(u) && (u!.grade ?? null) === ref.strength;
      const levelMatches = Boolean(u) && (u!.level ?? null) === ref.evidenceLevel;
      if (!u) problems.push("unité absente du RAG");
      else {
        if (u.status !== "VERIFIED") problems.push(`statut d'extraction ${u.status}`);
        if (!quoteFound) problems.push("extrait cité introuvable dans le texte de l'unité");
        if (!strengthMatches) problems.push(`force différente du RAG (${u.grade ?? "null"})`);
        if (!levelMatches) problems.push(`niveau de preuve différent du RAG (${u.level ?? "null"})`);
      }
      const year = Number((doc?.date ?? ref.publicationDate ?? "").slice(0, 4));
      const reviewDue = Number.isFinite(year) && year > 0 && today.getUTCFullYear() - year >= REFERENCE_REVIEW_INTERVAL_YEARS;
      out.push({ ruleId: r.id, ragId: ref.ragId, exists: Boolean(u), verified: u?.status === "VERIFIED", quoteFound, strengthMatches, levelMatches, documentDate: doc?.date ?? null, reviewDue, divergences: u?.divergences ?? null, problems });
    }
    // Chaque seuil de la règle : son extrait figure dans l'unité citée et contient la valeur.
    for (const id of r.thresholds) {
      const t = THRESHOLDS[id]!;
      const u = units.get(t.ragId);
      const problems: string[] = [];
      if (!u) problems.push(`seuil ${id} : unité ${t.ragId} absente`);
      else if (!norm(u.text).includes(norm(t.quote))) problems.push(`seuil ${id} : extrait introuvable dans ${t.ragId}`);
      if (!t.conversion && !norm(t.quote).includes(String(t.value))) problems.push(`seuil ${id} : la valeur ${t.value} n'est pas dans l'extrait`);
      if (problems.length) out.push({ ruleId: r.id, ragId: t.ragId, exists: Boolean(u), verified: u?.status === "VERIFIED", quoteFound: false, strengthMatches: true, levelMatches: true, documentDate: null, reviewDue: false, divergences: null, problems });
    }
  }
  return out;
}

export type Evidence = RuleReference & {
  page: string | number | null;
  language: string | null;
  documentUrl: string | null;
  ragStatus: string | null;
  divergences: unknown;
};

export function evidenceFor(f: Finding, bundle: ClinicalBundle): Evidence[] {
  const units = unitIndex(bundle);
  return f.references.map((ref) => {
    const u = units.get(ref.ragId);
    const doc = u ? bundle.documents[u.docId] : undefined;
    return { ...ref, page: u?.page ?? null, language: u?.language ?? null, documentUrl: doc?.url ?? null, ragStatus: u?.status ?? null, divergences: u?.divergences ?? null };
  });
}

export function sourceDivergences(findings: Finding[], bundle: ClinicalBundle): Conflict[] {
  const units = unitIndex(bundle);
  const out: Conflict[] = [];
  for (const f of findings) {
    if (!(f.outcome === "triggered" || (f.outcome === "indeterminate" && f.triggerMet))) continue;
    for (const ref of f.references) {
      const d = units.get(ref.ragId)?.divergences;
      if (d == null || (Array.isArray(d) && !d.length) || (typeof d === "string" && !d.trim())) continue;
      out.push({
        id: `source-divergence:${f.ruleId}:${ref.ragId}`,
        kind: "source_divergence",
        severity: f.severity,
        rules: [f.ruleId],
        description: `Le RAG enregistre une divergence entre sociétés savantes pour ${ref.ragId} : ${typeof d === "string" ? d : JSON.stringify(d)}`.slice(0, 1200),
        resolution: { status: "unresolved", method: "relecture médicale", justification: "Divergence documentée par la source : date, organisation et population à comparer par le médecin." },
        escalateToPhysician: true,
      });
    }
  }
  return out;
}
