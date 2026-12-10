/**
 * Bloc texte des règles cliniques pour le contexte de Hawae (IA). Sans ce bloc, le modèle voyait les scores d'Assist et
 * le RAG mais pas les alertes du moteur de règles affichées au dossier : il pouvait les contredire.
 *
 * Évaluation identique à la bande d'alertes du dossier (`alertesDesRegles`) : même dossier, même registre. Le bloc
 * ne contient que des constatations déterministes (titre, recommandation, données utilisées, sources) ; aucun texte
 * généré. Une erreur du moteur est écrite explicitement, jamais passée sous silence.
 */
import type { PatientSnapshot } from "@/types/domain";
import { buildFactSnapshot, evaluateRules, getRuleRegistry, type Finding } from "./index";

const MAX_CHARS = 4000;

const faits = (f: Finding) =>
  f.factsUsed.length ? ` Données : ${f.factsUsed.map((u) => `${u.id}=${u.value ?? "inconnu"}${u.unit ? ` ${u.unit}` : ""}${u.validated ? "" : " (non validée)"}`).join(", ")}.` : "";
const sources = (f: Finding) => (f.references.length ? ` Sources : ${f.references.map((r) => `${r.organisation} ${r.ragId}`).join(" ; ")}.` : "");

function ligne(f: Finding): string {
  const etat = f.outcome === "triggered" ? "déclenchée" : "seuil atteint, population à confirmer";
  const statut = f.ruleStatus === "ACTIVE" ? "" : " [RÈGLE NON VALIDÉE]";
  const manque = f.outcome !== "triggered" && f.missingFacts.length ? ` À préciser : ${f.missingFacts.join(", ")}.` : "";
  return `• [${f.severity}] ${f.ruleId} ${f.title} (${etat})${statut} : ${f.recommendation}${faits(f)}${manque}${sources(f)}`;
}

export function buildRulesContextBlock(d: PatientSnapshot, at?: Date): string {
  const titre = "--- Règles cliniques HawaeMD (moteur déterministe, alertes affichées au dossier) ---";
  let res;
  try {
    res = evaluateRules(buildFactSnapshot(d, at ? { now: at } : undefined), getRuleRegistry(), at ? { at } : undefined);
  } catch {
    return `${titre}\nMoteur de règles indisponible : alertes de tension, d'hémoglobine, de glycémie, de col et de BCF non calculées.`;
  }
  const lignes: string[] = [titre];
  const constatees = [...res.findings, ...res.underReview].filter((f) => !f.suppressed);
  if (!constatees.length && !res.safety.alerts.length) lignes.push("Aucune règle déclenchée sur les données disponibles (ne signifie pas que les données absentes sont normales).");
  const parRegle = new Set(constatees.map((f) => f.ruleId));
  for (const a of res.safety.alerts) {
    if (a.ruleId && parRegle.has(a.ruleId)) continue;
    lignes.push(`• [${a.severity}] ${a.title}${a.unvalidatedRule ? " [RÈGLE NON VALIDÉE]" : ""} : ${a.explanation}`);
  }
  for (const f of constatees.sort((x, y) => y.priority - x.priority)) lignes.push(ligne(f));
  // Les anomalies HIGH / CRITICAL figurent déjà dans les alertes de sécurité ci-dessus.
  const anomalies = res.dataIssues.filter((i) => i.severity !== "CRITICAL" && i.severity !== "HIGH");
  if (anomalies.length) lignes.push("Données à vérifier :", ...anomalies.map((i) => `• ${i.message}`));
  const ouverts = res.conflicts.filter((c) => c.resolution.status === "unresolved");
  if (ouverts.length) lignes.push("Conflits non résolus (à arbitrer par le médecin) :", ...ouverts.map((c) => `• ${c.description}`));
  if (res.missingData.length) lignes.push(`Données manquantes pour conclure : ${res.missingData.map((m) => m.fact).join(", ")}.`);
  const texte = lignes.join("\n");
  return texte.length > MAX_CHARS ? `${texte.slice(0, MAX_CHARS)} [règles tronquées]` : texte;
}
