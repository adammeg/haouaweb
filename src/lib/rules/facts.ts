/**
 * Faits cliniques du moteur de règles : construits à partir du dossier (PatientSnapshot), sans le modifier.
 *
 * - Une donnée absente donne un fait « not_assessed », jamais « excluded ».
 * - Une valeur importée (PDF, photo, OCR) non validée par le médecin donne un fait « suspected » (validated: false).
 * - Une valeur à l'unité ambiguë n'est pas convertie : fait « unknown » + anomalie de données à confirmer.
 * - L'instantané est identifié par une empreinte stable des faits utilisés et horodaté.
 * Aucune donnée d'identité (nom, CIN, téléphone, date de naissance) n'entre dans l'instantané.
 */
import type { ConsultationEntry, ExamEntry, PatientSnapshot } from "@/types/domain";
import { clinicalBoolean } from "@/lib/clinical/parse";
import { termeA } from "@/lib/workflow/terme";
import { sansResultatsNonValides } from "@/lib/dossier/examens";
import { signeDuJour } from "@/lib/workflow/signes-urgence";
import type { DataIssue, Fact, FactSnapshot, FactValue, SeriesPoint } from "./types";
import { glucoseToMmol, hbToGL, readBloodPressure, type Normalized } from "./units";
import { CONVENTIONS, THRESHOLDS } from "./thresholds";
import { validateSnapshot } from "./validation";

/** Faits connus du moteur : identifiant → unité et libellé (sert aussi au contrôle des règles). */
export const FACT_CATALOG: Record<string, { label: string; unit?: string; type: "number" | "boolean" | "code" }> = {
  pregnancy: { label: "Grossesse en cours", type: "boolean" },
  ga_days: { label: "Terme (jours d'aménorrhée)", unit: "jours", type: "number" },
  trimester: { label: "Trimestre", type: "number" },
  sbp: { label: "Pression artérielle systolique", unit: "mmHg", type: "number" },
  dbp: { label: "Pression artérielle diastolique", unit: "mmHg", type: "number" },
  hb: { label: "Hémoglobine", unit: "g/L", type: "number" },
  glucose_fasting: { label: "Glycémie à jeun (HGPO 75 g)", unit: "mmol/L", type: "number" },
  glucose_1h: { label: "HGPO 75 g à 1 h", unit: "mmol/L", type: "number" },
  glucose_2h: { label: "HGPO 75 g à 2 h", unit: "mmol/L", type: "number" },
  cervical_length: { label: "Longueur cervicale", unit: "mm", type: "number" },
  fetal_heart: { label: "Bruits du cœur fœtal", type: "code" },
  bleeding_or_pain: { label: "Saignement vaginal ou douleur abdominale", type: "boolean" },
  haemodynamic_instability: { label: "Instabilité hémodynamique", type: "boolean" },
  in_labour: { label: "Travail établi", type: "boolean" },
  gestational_hypertension: { label: "HTA gravidique (diagnostic posé par le médecin)", type: "boolean" },
  pregnancy_unknown_location: { label: "Grossesse de localisation indéterminée (diagnostic du médecin)", type: "boolean" },
  hcg: { label: "hCG sérique", unit: "UI/L", type: "number" },
  hcg_change_48h: { label: "Variation de l'hCG sur 48 h", unit: "%", type: "number" },
};

const today = () => new Date().toISOString().slice(0, 10);
const vide = (v: unknown) => v == null || (typeof v === "string" && !v.trim());

function notAssessed(id: string, ref: string): Fact {
  return { id, value: null, unit: FACT_CATALOG[id]?.unit, status: "not_assessed", source: { kind: "field", ref }, validated: true };
}

const examValidated = (e: ExamEntry) => e.origin !== "import" || Boolean(e.valideLe);

/** Dernier examen daté qui renseigne la mesure (les examens sont la source datée ; le champ plat est le repli). */
function latestExamValue(d: PatientSnapshot, key: string, asOf: string): { exam: ExamEntry; raw: string } | null {
  const list = ((d.examens ?? []) as ExamEntry[])
    .filter((e) => !vide(e.values?.[key]) && e.date <= asOf)
    .sort((a, b) => (a.date === b.date ? (a.updatedAt ?? "").localeCompare(b.updatedAt ?? "") : a.date.localeCompare(b.date)));
  const e = list.at(-1);
  return e ? { exam: e, raw: e.values[key]! } : null;
}

function origineSA(d: PatientSnapshot): string | null {
  return d.o_terme_obst?.dateOrigineSA ?? null;
}

function gaDaysAt(d: PatientSnapshot, date: string | undefined): number | undefined {
  const o = origineSA(d);
  if (!o || !date) return undefined;
  const t = termeA(o, date);
  return t ? t.jours : undefined;
}

function numericFact(
  id: string,
  norm: Normalized,
  source: Fact["source"],
  issues: DataIssue[],
  extra: Partial<Fact> = {},
): Fact {
  if (norm.ok) {
    return { id, value: norm.value, unit: norm.unit, status: extra.validated === false ? "suspected" : "confirmed", original: norm.original, source, validated: true, ...extra };
  }
  if (norm.reason === "absent") return { ...notAssessed(id, source.ref), source };
  issues.push({
    id: `${norm.reason}:${id}`,
    kind: norm.reason === "ambiguous_unit" ? "ambiguous_unit" : "impossible_value",
    severity: "MODERATE",
    facts: [id],
    message: norm.reason === "ambiguous_unit"
      ? `${FACT_CATALOG[id]?.label ?? id} : « ${norm.original?.raw} » ne correspond pas à l'unité attendue (${norm.original?.unit}). Valeur écartée du calcul.`
      : `${FACT_CATALOG[id]?.label ?? id} : valeur « ${norm.original?.raw} » illisible ou impossible. Valeur écartée du calcul.`,
    ...(norm.ok === false && norm.proposal ? { proposedCorrection: norm.proposal } : {}),
    requiresPhysicianConfirmation: true,
  });
  return { id, value: null, unit: FACT_CATALOG[id]?.unit, status: "unknown", original: norm.original, source, validated: false, ...extra };
}

function fromExamOrField(
  d: PatientSnapshot,
  id: string,
  examKey: string,
  fields: (keyof PatientSnapshot)[],
  normalize: (raw: unknown) => Normalized,
  asOf: string,
  issues: DataIssue[],
): Fact {
  const ex = latestExamValue(d, examKey, asOf);
  if (ex) {
    const validated = examValidated(ex.exam);
    if (!validated) {
      issues.push({
        id: `unvalidated_import:${id}`, kind: "unvalidated_import", severity: "LOW", facts: [id],
        message: `${FACT_CATALOG[id]?.label ?? id} du ${ex.exam.date} importée d'un document et non encore validée : le résultat reste « suspecté ».`,
        requiresPhysicianConfirmation: true,
      });
    }
    return numericFact(id, normalize(ex.raw), { kind: "exam", ref: `examen ${ex.exam.id}` }, issues, {
      observedAt: ex.exam.date,
      gaDaysAtObservation: gaDaysAt(d, ex.exam.date),
      validated,
    });
  }
  for (const f of fields) {
    const raw = d[f];
    if (!vide(raw)) {
      // Champ plat : la date de la mesure n'est pas connue (seulement celle de la dernière sauvegarde du dossier).
      return numericFact(id, normalize(raw), { kind: "field", ref: String(f) }, issues);
    }
  }
  return notAssessed(id, String(fields[0] ?? examKey));
}

/** Instantané des faits d'une patiente à une date (par défaut aujourd'hui). Fonction pure, sans écriture. */
export function buildFactSnapshot(
  d: PatientSnapshot,
  opts: { asOf?: string; now?: Date; historique?: ConsultationEntry[]; extra?: Record<string, Partial<Fact> & { value: FactValue }> } = {},
): FactSnapshot {
  d = sansResultatsNonValides(d); // l'examen importé reste lu (« suspecté ») ; sa copie dans un champ, non
  const asOf = (opts.asOf ?? (opts.now ?? new Date()).toISOString()).slice(0, 10);
  const issues: DataIssue[] = [];
  const facts: Record<string, Fact> = {};
  const put = (f: Fact) => { facts[f.id] = f; };

  // Grossesse : un dossier obstétrical ouvert vaut grossesse confirmée par le médecin ; un dossier non obstétrical
  // n'exclut PAS une grossesse (« not_assessed »).
  if (d.specialite === "obst" && !d.o_episode_cloture) {
    put({ id: "pregnancy", value: true, status: "confirmed", source: { kind: "derived", ref: "dossier obstétrical ouvert" }, validated: true,
      derivation: { method: "spécialité « obst » sans clôture de grossesse", validated: true, note: "Règle de dérivation validée par le relecteur clinique le 04/12/2026." } });
  } else if (d.specialite === "obst" && d.o_episode_cloture) {
    put({ id: "pregnancy", value: false, status: "excluded", source: { kind: "field", ref: "o_episode_cloture" }, observedAt: d.o_episode_cloture.date, validated: true });
  } else {
    put(notAssessed("pregnancy", "specialite"));
  }

  // Terme : recalculé à la date d'évaluation depuis le terme tracé ; à défaut, terme saisi (non recalculé).
  const o = origineSA(d);
  const t = o ? termeA(o, asOf) : null;
  if (t) {
    put({ id: "ga_days", value: t.jours, unit: "jours", status: "confirmed", source: { kind: "derived", ref: `terme tracé (origine ${o})` }, observedAt: asOf, validated: true,
      derivation: { method: `jours entre ${o} et ${asOf}`, validated: true } });
  } else if (!vide(d.o_terme)) {
    const m = String(d.o_terme).trim().match(/^(\d{1,2})\s*(?:SA)?\s*(?:\+\s*([0-6]))?/i);
    const jours = m ? Number(m[1]) * 7 + Number(m[2] ?? 0) : null;
    if (jours != null && jours <= 45 * 7) {
      put({ id: "ga_days", value: jours, unit: "jours", status: "suspected", original: { raw: String(d.o_terme) }, source: { kind: "field", ref: "o_terme" }, validated: true,
        derivation: { method: "terme saisi tel quel, non recalculé à la date d'évaluation", validated: false } });
      issues.push({ id: "ga_not_traced", kind: "inconsistent_gestational_age", severity: "LOW", facts: ["ga_days"],
        message: "Terme lu dans le champ saisi (pas de terme tracé) : il n'avance pas avec le temps. Renseigner la DDR ou la datation.", requiresPhysicianConfirmation: true });
    } else {
      issues.push({ id: "ga_unreadable", kind: "impossible_value", severity: "MODERATE", facts: ["ga_days"], message: `Terme « ${d.o_terme} » illisible ou impossible.`, requiresPhysicianConfirmation: true });
      put({ ...notAssessed("ga_days", "o_terme"), status: "unknown" });
    }
  } else {
    put(notAssessed("ga_days", "o_terme_obst"));
  }

  const ga = facts.ga_days!;
  if (typeof ga.value === "number") {
    const c = CONVENTIONS.trimester;
    const tri = ga.value < c.secondStartsAtDays ? 1 : ga.value < c.thirdStartsAtDays ? 2 : 3;
    put({ id: "trimester", value: tri, status: ga.status, source: { kind: "derived", ref: "ga_days" }, validated: ga.validated,
      derivation: { method: c.id, validated: c.validated, note: c.note } });
  } else {
    put(notAssessed("trimester", "ga_days"));
  }

  // Pression artérielle : champ obstétrical, sinon examen clinique.
  const bpField = !vide(d.o_ta) ? "o_ta" : !vide(d.ec_ta) ? "ec_ta" : null;
  const bp = readBloodPressure(bpField ? d[bpField] : null);
  if (bp.ok) {
    put({ id: "sbp", value: bp.sbp, unit: "mmHg", status: "confirmed", original: bp.original, source: { kind: "field", ref: bpField! }, validated: true });
    put({ id: "dbp", value: bp.dbp, unit: "mmHg", status: "confirmed", original: bp.original, source: { kind: "field", ref: bpField! }, validated: true });
  } else {
    const status = bp.reason === "absent" ? "not_assessed" : "unknown";
    put({ ...notAssessed("sbp", bpField ?? "o_ta"), status });
    put({ ...notAssessed("dbp", bpField ?? "o_ta"), status });
    if (bp.reason === "ambiguous_unit" && bp.cmHgProposal) {
      const p = bp.cmHgProposal;
      issues.push({
        id: "bp_cmhg", kind: "ambiguous_unit",
        // Une lecture en cmHg qui correspondrait à une HTA sévère ne doit pas disparaître : sévérité critique.
        severity: p.sbp >= 160 || p.dbp >= 110 ? "CRITICAL" : "HIGH",
        facts: ["sbp", "dbp"],
        message: `PA saisie « ${bp.original?.raw} » : notation en cmHg probable (${p.sbp}/${p.dbp} mmHg). Valeur non convertie automatiquement.`,
        proposedCorrection: `${p.sbp}/${p.dbp} mmHg`,
        requiresPhysicianConfirmation: true,
      });
    } else if (bp.reason !== "absent") {
      issues.push({ id: "bp_unreadable", kind: "impossible_value", severity: "MODERATE", facts: ["sbp", "dbp"], message: `PA « ${bp.original?.raw} » illisible ou impossible (systolique ≤ diastolique, hors bornes).`, requiresPhysicianConfirmation: true });
    }
  }

  put(fromExamOrField(d, "hb", "hb", ["o_hb", "bio_hb" as keyof PatientSnapshot], hbToGL, asOf, issues));
  put(fromExamOrField(d, "glucose_fasting", "hgpo0", ["o_gly", "bio_gly" as keyof PatientSnapshot], glucoseToMmol, asOf, issues));
  put(fromExamOrField(d, "glucose_1h", "hgpo1", ["o_hgpo_t1" as keyof PatientSnapshot, "bio_hgpo1" as keyof PatientSnapshot], glucoseToMmol, asOf, issues));
  put(fromExamOrField(d, "glucose_2h", "hgpo2", ["o_hgpo_t2" as keyof PatientSnapshot, "bio_hgpo2" as keyof PatientSnapshot], glucoseToMmol, asOf, issues));
  put(fromExamOrField(d, "cervical_length", "col", ["o_col", "t2_col" as keyof PatientSnapshot], (raw) => {
    const n = raw == null || String(raw).trim() === "" ? null : Number(String(raw).replace(",", "."));
    if (raw == null || String(raw).trim() === "") return { ok: false, reason: "absent" };
    const original = { raw: String(raw), unit: "mm" };
    if (n == null || !Number.isFinite(n)) return { ok: false, reason: "unreadable", original };
    if (n <= 0 || n > 80) return { ok: false, reason: "impossible", original };
    return { ok: true, value: n, unit: "mm", original };
  }, asOf, issues));

  // hCG : dernier dosage daté, et variation entre les deux derniers dosages s'ils sont espacés de 48 h (NICE NG126 1.8.5).
  put(fromExamOrField(d, "hcg", "bhcg", ["bio_bhcg" as keyof PatientSnapshot], hcgNorm, asOf, issues));
  put(hcgChange(d, asOf, issues));

  // Bruits du cœur fœtal (consultation) : « abs » = absents, « pos » = perçus.
  const bcf = d.o_bcf;
  put(vide(bcf) ? notAssessed("fetal_heart", "o_bcf")
    : { id: "fetal_heart", value: bcf === "abs" ? "absent" : bcf === "pos" ? "present" : String(bcf), status: bcf === "abs" || bcf === "pos" ? "confirmed" : "unknown", source: { kind: "field", ref: "o_bcf" }, validated: true });

  const sd = clinicalBoolean(d.o_saignement_douleur);
  put(sd == null ? notAssessed("bleeding_or_pain", "o_saignement_douleur")
    : { id: "bleeding_or_pain", value: sd, status: sd ? "confirmed" : "excluded", source: { kind: "field", ref: "o_saignement_douleur" }, validated: true });

  // Instabilité hémodynamique : signe d'urgence du dossier, seulement s'il a été saisi le jour de l'évaluation (une
  // réponse plus ancienne n'est pas actuelle). La saisie au poste (opts.extra) reste prioritaire.
  const instable = signeDuJour(d, "haemodynamically_unstable", asOf);
  put(instable == null ? notAssessed("haemodynamic_instability", "ec_signes_urgence")
    : { id: "haemodynamic_instability", value: instable === "oui", status: instable === "oui" ? "confirmed" : "excluded", source: { kind: "field", ref: "ec_signes_urgence" }, observedAt: asOf, validated: true });

  // Données non recueillies par le dossier à ce jour : toujours « non évaluées », jamais « exclues ».
  put(notAssessed("in_labour", "non recueilli"));
  put(notAssessed("gestational_hypertension", "non recueilli"));
  put(notAssessed("pregnancy_unknown_location", "non recueilli"));

  // Données complémentaires fournies par l'appelant (saisie au poste, tests).
  for (const [id, f] of Object.entries(opts.extra ?? {})) facts[id] = inputFact(id, f);

  const series = buildSeries(d, opts.historique ?? [], asOf);
  issues.push(...validateSnapshot(d, facts, asOf));

  return {
    snapshotId: `snap-${stableHash(facts)}`,
    takenAt: (opts.now ?? new Date()).toISOString(),
    asOf,
    patientRef: d.id,
    facts,
    series,
    issues: dedupeIssues(issues),
  };
}

/** Fait saisi directement (poste, cas de test) : statut « confirmed » par défaut si une valeur est donnée. */
export function inputFact(id: string, f: Partial<Fact> & { value: FactValue }): Fact {
  const hasValue = f.value !== null && f.value !== undefined;
  return {
    id,
    value: f.value,
    unit: f.unit ?? FACT_CATALOG[id]?.unit,
    status: f.status ?? (hasValue ? (f.value === false ? "excluded" : "confirmed") : "not_assessed"),
    source: f.source ?? { kind: "input", ref: "saisie" },
    validated: f.validated ?? true,
    ...(f.observedAt ? { observedAt: f.observedAt } : {}),
    ...(f.gaDaysAtObservation != null ? { gaDaysAtObservation: f.gaDaysAtObservation } : {}),
    ...(f.original ? { original: f.original } : {}),
    ...(f.derivation ? { derivation: f.derivation } : {}),
  };
}

/** Instantané construit à partir de faits saisis (cas de test, API de simulation). */
export function snapshotFromInputs(inputs: Record<string, Partial<Fact> & { value: FactValue }>, asOf = today(), patientRef = "synthetique"): FactSnapshot {
  const facts: Record<string, Fact> = {};
  for (const id of Object.keys(FACT_CATALOG)) facts[id] = notAssessed(id, "non fourni");
  for (const [id, f] of Object.entries(inputs)) facts[id] = inputFact(id, f);
  return { snapshotId: `snap-${stableHash(facts)}`, takenAt: new Date().toISOString(), asOf, patientRef, facts, series: {}, issues: [] };
}

function buildSeries(d: PatientSnapshot, historique: ConsultationEntry[], asOf: string): Record<string, SeriesPoint[]> {
  const out: Record<string, SeriesPoint[]> = { hb: [], cervical_length: [], sbp: [], dbp: [], hcg: [] };
  for (const e of (d.examens ?? []) as ExamEntry[]) {
    if (e.date > asOf) continue;
    const validated = examValidated(e);
    const hb = hbToGL(e.values?.hb);
    if (hb.ok) out.hb!.push({ at: e.date, value: hb.value, unit: hb.unit, source: `examen ${e.id}`, validated });
    const cl = Number(String(e.values?.col ?? "").replace(",", "."));
    if (!vide(e.values?.col) && Number.isFinite(cl)) out.cervical_length!.push({ at: e.date, value: cl, unit: "mm", source: `examen ${e.id}`, validated });
    const h = hcgNorm(e.values?.bhcg);
    if (h.ok) out.hcg!.push({ at: e.date, value: h.value, unit: h.unit, source: `examen ${e.id}`, validated });
  }
  for (const c of historique) {
    if (c.date.slice(0, 10) > asOf) continue;
    const bp = readBloodPressure(c.data?.o_ta || c.data?.ec_ta);
    if (bp.ok) {
      out.sbp!.push({ at: c.date.slice(0, 10), value: bp.sbp, unit: "mmHg", source: `consultation ${c.id}`, validated: true });
      out.dbp!.push({ at: c.date.slice(0, 10), value: bp.dbp, unit: "mmHg", source: `consultation ${c.id}`, validated: true });
    }
  }
  for (const k of Object.keys(out)) out[k]!.sort((a, b) => a.at.localeCompare(b.at));
  return out;
}

function hcgNorm(raw: unknown): Normalized {
  if (raw == null || String(raw).trim() === "") return { ok: false, reason: "absent" };
  const original = { raw: String(raw), unit: "UI/L" };
  const n = Number(String(raw).trim().replace(/\s/g, "").replace(",", "."));
  if (!Number.isFinite(n)) return { ok: false, reason: "unreadable", original };
  if (n < 0 || n > 1e7) return { ok: false, reason: "impossible", original };
  return { ok: true, value: n, unit: "UI/L", original };
}

/**
 * Variation de l'hCG entre les deux derniers dosages datés. NICE NG126 1.8.5 : deux dosages à 48 h d'intervalle,
 * jamais moins. Dates sans heure : seul un intervalle d'exactement 2 jours est interprété ; sinon la variation reste
 * inconnue et l'écart est signalé (aucune extrapolation à 48 h).
 */
function hcgChange(d: PatientSnapshot, asOf: string, issues: DataIssue[]): Fact {
  const pts = ((d.examens ?? []) as ExamEntry[])
    .filter((e) => e.date <= asOf && hcgNorm(e.values?.bhcg).ok)
    .sort((a, b) => a.date.localeCompare(b.date));
  if (pts.length < 2) return notAssessed("hcg_change_48h", "deux dosages d'hCG datés");
  const [a, b] = pts.slice(-2) as [ExamEntry, ExamEntry];
  const va = (hcgNorm(a.values.bhcg) as { value: number }).value;
  const vb = (hcgNorm(b.values.bhcg) as { value: number }).value;
  const jours = Math.round((Date.parse(`${b.date}T00:00:00Z`) - Date.parse(`${a.date}T00:00:00Z`)) / 86400000);
  const source = { kind: "derived" as const, ref: `examens ${a.id} (${a.date}) et ${b.id} (${b.date})` };
  const validated = examValidated(a) && examValidated(b);
  if (jours !== THRESHOLDS["hcg.interval"]!.value || va <= 0) {
    issues.push({ id: "hcg_interval", kind: "temporal_contradiction", severity: "LOW", facts: ["hcg_change_48h"],
      message: `Deux derniers dosages d'hCG espacés de ${jours} jour(s) (${a.date} → ${b.date}) : la variation à 48 h n'est pas calculée.`,
      requiresPhysicianConfirmation: false });
    return { id: "hcg_change_48h", value: null, unit: "%", status: "unknown", source, validated };
  }
  const pct = Math.round(((vb - va) / va) * 1000) / 10;
  if (pct === 63 || pct === -50) {
    issues.push({ id: "hcg_boundary", kind: "temporal_contradiction", severity: "MODERATE", facts: ["hcg_change_48h"],
      message: `Variation de l'hCG exactement à ${pct} % : valeur limite non couverte par les recommandations NICE NG126 1.8.7 à 1.8.9 ; décision clinique.`,
      requiresPhysicianConfirmation: true });
  }
  return { id: "hcg_change_48h", value: pct, unit: "%", status: validated ? "confirmed" : "suspected", original: { raw: `${va} → ${vb} UI/L` }, source,
    observedAt: b.date, validated, derivation: { method: "(hCG2 - hCG1) / hCG1, arrondi au dixième de %", validated: true } };
}

function dedupeIssues(list: DataIssue[]): DataIssue[] {
  const seen = new Set<string>();
  return list.filter((i) => (seen.has(i.id) ? false : (seen.add(i.id), true)));
}

/** Empreinte stable (FNV-1a 32 bits sur JSON à clés triées) : utilisable côté navigateur, sans module crypto. */
export function stableHash(value: unknown): string {
  const json = JSON.stringify(value, (_k, v) => (v && typeof v === "object" && !Array.isArray(v) ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => a.localeCompare(b))) : v));
  let h = 0x811c9dc5;
  for (let i = 0; i < json.length; i++) {
    h ^= json.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}
