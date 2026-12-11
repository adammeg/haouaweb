import type { PatientSnapshot } from "@/types/domain";
import { sansResultatsNonValides } from "@/lib/dossier/examens";
import { patientAgeYears } from "@/lib/patient-utils";
import { buildFactSnapshot, evaluateRules, getRuleRegistry, type Finding, type Severity } from "@/lib/rules";

export type MlAlert = {
  level: "danger" | "warn" | "info";
  icon: string;
  title: string;
  sub: string;
};

/**
 * `alertesMoteur` (phase 4) : alertes du moteur clinique Python, qui remplacent alors celles du moteur TypeScript
 * (`alertesDesRegles`). Sans elles (affichage désactivé ou moteur indisponible), le moteur TypeScript reste la source.
 */
export function computeMLAlerts(d: PatientSnapshot, alertesMoteur?: MlAlert[]): MlAlert[] {
  d = sansResultatsNonValides(d);
  const alerts: MlAlert[] = [...(alertesMoteur ?? alertesDesRegles(d))];
  const spec = d.specialite || "";

  if (!d.motif) {
    alerts.push({
      level: "warn",
      icon: "📝",
      title: "Motif non renseigné",
      sub: "Obligatoire pour tout dossier médical",
    });
  }
  if (!d.ec_ta && (d.ec_poids || d.motif)) {
    alerts.push({
      level: "warn",
      icon: "💉",
      title: "Tension artérielle manquante",
      sub: "À mesurer à chaque consultation",
    });
  }

  if (spec === "obst") {
    if ((d.o_grp ?? "").includes("-") && !d.o_rai) {
      alerts.push({
        level: "danger",
        icon: "🩸",
        title: "Rhésus négatif — RAI non documentée",
        sub: "Immunisation Rh : risque fœtal grave — RAI obligatoire",
      });
    }
    if (d.o_maf === "dim") {
      alerts.push({
        level: "warn",
        icon: "👶",
        title: "MAF diminués",
        sub: "Monitoring RCF + échographie de vitalité fœtale",
      });
    }
  }

  if (spec === "gyn") {
    if (!d.g_fcv || !d.g_fcv_res || d.g_fcv_res === "Jamais réalisé") {
      const age = patientAgeYears(d.ddn) ?? 0;
      if (age >= 25) {
        alerts.push({
          level: "warn",
          icon: "🔬",
          title: "FCV non documenté",
          sub: "Dépistage cancer col obligatoire dès 25 ans",
        });
      }
    }
    const fcv = (d.g_fcv_res ?? "").toLowerCase();
    if (fcv.match(/asc|lsil|hsil|agc|frottis anormal/)) {
      alerts.push({
        level: "danger",
        icon: "⚠️",
        title: `FCV anormal : ${d.g_fcv_res}`,
        sub: "Colposcopie à programmer — ne pas différer",
      });
    }
    if (d.g_dysmen === "Sévère (invalidante)") {
      alerts.push({
        level: "warn",
        icon: "🩸",
        title: "Dysménorrhée sévère",
        sub: "Endométriose à éliminer — écho pelvienne + IRM",
      });
    }
  }

  if (spec === "inf") {
    if (!d.i_hsg || d.i_hsg === "Non réalisée") {
      alerts.push({
        level: "warn",
        icon: "🔬",
        title: "HSG non réalisée",
        sub: "Perméabilité tubaire indispensable avant tout traitement",
      });
    }
    if (!d.i_spermo_res || d.i_spermo_res === "Non réalisé") {
      alerts.push({
        level: "warn",
        icon: "👨",
        title: "Spermogramme non documenté",
        sub: "Facteur masculin à éliminer en 1ère intention",
      });
    }
    if (!d.i_hormones) {
      alerts.push({
        level: "warn",
        icon: "🧪",
        title: "Bilan hormonal J3 manquant",
        sub: "FSH, LH, E2, AMH — indispensable",
      });
    }
  }

  if (
    (d.atcdMed ?? "").toLowerCase().includes("allergi") ||
    (d.allergies ?? "").length > 2
  ) {
    alerts.push({
      level: "info",
      icon: "💊",
      title: "Allergie documentée",
      sub: "Vérifier avant toute prescription",
    });
  }

  return alerts;
}

const NIVEAU: Record<Severity, MlAlert["level"]> = { CRITICAL: "danger", HIGH: "danger", MODERATE: "warn", LOW: "info", INFORMATIONAL: "info" };
const source = (f: Finding | undefined) => (f?.references.length ? ` (source : ${f.references.map((r) => r.ragId).join(", ")})` : "");

/**
 * Alertes issues du moteur de règles cliniques (`lib/rules`), qui remplacent depuis le 04/12/2026 les alertes codées en
 * dur pour la tension artérielle, l'hémoglobine et les BCF : seuils sourcés, population vérifiée, données manquantes
 * jamais lues comme normales, PA en cmHg signalée au lieu d'être convertie. Seules les règles ACTIVE produisent des
 * recommandations ; les alertes critiques des règles non validées restent affichées comme telles.
 */
export function alertesDesRegles(d: PatientSnapshot): MlAlert[] {
  let res;
  try {
    res = evaluateRules(buildFactSnapshot(d), getRuleRegistry());
  } catch (e) {
    console.error("[alertes] moteur de règles indisponible", e);
    return [{ level: "danger", icon: "", title: "Moteur de règles indisponible", sub: "Alertes de tension, d'hémoglobine, de glycémie et de BCF non calculées : vérifier ces données manuellement." }];
  }
  const parRegle = new Map([...res.findings, ...res.underReview].map((f) => [f.ruleId, f]));
  const out: MlAlert[] = [];
  const vues = new Set<string>();
  for (const a of res.safety.alerts) {
    const f = a.ruleId ? parRegle.get(a.ruleId) : undefined;
    if (a.ruleId) vues.add(a.ruleId);
    out.push({ level: NIVEAU[a.severity], icon: "", title: `${a.title}${a.unvalidatedRule ? " (règle non validée)" : ""}`, sub: `${a.explanation}${source(f)}` });
  }
  for (const f of [...res.findings, ...res.underReview]) {
    if (vues.has(f.ruleId)) continue;
    const aConfirmer = f.outcome !== "triggered";
    out.push({
      level: NIVEAU[f.severity],
      icon: "",
      title: `${f.title}${aConfirmer ? " (à confirmer)" : ""}${f.ruleStatus !== "ACTIVE" ? " (règle non validée)" : ""}`,
      sub: `${f.recommendation}${aConfirmer && f.missingFacts.length ? ` Données à préciser : ${f.missingFacts.join(", ")}.` : ""}${source(f)}`,
    });
  }
  for (const i of res.dataIssues) {
    if (i.severity === "CRITICAL" || i.severity === "HIGH") continue; // déjà dans les alertes de sécurité
    out.push({ level: NIVEAU[i.severity], icon: "", title: "Donnée à vérifier", sub: `${i.message}${i.proposedCorrection ? ` Lecture proposée : ${i.proposedCorrection}.` : ""}` });
  }
  return out;
}
