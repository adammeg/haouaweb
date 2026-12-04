/**
 * Normalisation des unités. La valeur et l'unité d'origine sont toujours conservées ; une valeur dont l'unité est
 * ambiguë n'est JAMAIS convertie en silence : elle est écartée du calcul (statut « unknown ») et signalée, avec la
 * correction proposée, pour confirmation par le médecin.
 */

export type Normalized =
  | { ok: true; value: number; unit: string; original: { raw: string; unit?: string } }
  | { ok: false; reason: "absent" | "unreadable" | "impossible" | "ambiguous_unit"; original?: { raw: string; unit?: string }; proposal?: string };

export function parseNumber(raw: unknown): number | null {
  if (raw == null) return null;
  if (typeof raw === "number") return Number.isFinite(raw) ? raw : null;
  const s = String(raw).trim().replace(",", ".");
  if (!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)$/.test(s)) return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

/** Hémoglobine saisie en g/dL (unité du dossier) → g/L (unité des seuils OMS 2024) : × 10, conversion exacte. */
export function hbToGL(raw: unknown): Normalized {
  if (raw == null || String(raw).trim() === "") return { ok: false, reason: "absent" };
  const original = { raw: String(raw), unit: "g/dL" };
  const n = parseNumber(raw);
  if (n == null) return { ok: false, reason: "unreadable", original };
  if (n >= 30 && n <= 250) return { ok: false, reason: "ambiguous_unit", original, proposal: `${n} g/L (soit ${n / 10} g/dL) ?` };
  if (n < 2 || n >= 30) return { ok: false, reason: "impossible", original };
  return { ok: true, value: Math.round(n * 100) / 10, unit: "g/L", original };
}

/**
 * Glycémie saisie en g/L (unité du dossier) → mmol/L (unité des seuils OMS 2013). Facteur et arrondi identiques à
 * Hawae Assist (`assist/profile.ts`) : 5,555 et deux décimales (1,80 g/L → 10,00 mmol/L, comme 180 mg/dL = 10,0 mmol/L
 * dans la recommandation 3 de l'OMS).
 */
export function glucoseToMmol(raw: unknown): Normalized {
  if (raw == null || String(raw).trim() === "") return { ok: false, reason: "absent" };
  const original = { raw: String(raw), unit: "g/L" };
  const n = parseNumber(raw);
  if (n == null) return { ok: false, reason: "unreadable", original };
  if (n > 4 && n <= 40) return { ok: false, reason: "ambiguous_unit", original, proposal: `${n} mmol/L ?` };
  if (n <= 0.1 || n > 40) return { ok: false, reason: "impossible", original };
  return { ok: true, value: +(n * 5.555).toFixed(2), unit: "mmol/L", original };
}

export type BpRead =
  | { ok: true; sbp: number; dbp: number; original: { raw: string; unit: string } }
  | { ok: false; reason: "absent" | "unreadable" | "impossible" | "ambiguous_unit"; original?: { raw: string; unit: string }; cmHgProposal?: { sbp: number; dbp: number } };

/**
 * Pression artérielle « 140/90 » en mmHg. « 16/11 » ressemble à une notation en cmHg : la valeur n'est PAS convertie
 * (contrairement à `ml-alerts.ts`, qui convertit) ; la lecture en mmHg proposée est renvoyée pour confirmation.
 */
export function readBloodPressure(raw: unknown): BpRead {
  if (raw == null || String(raw).trim() === "") return { ok: false, reason: "absent" };
  const original = { raw: String(raw), unit: "mmHg" };
  const m = String(raw).replace(",", ".").match(/^\s*(\d+(?:\.\d+)?)\s*[/-]\s*(\d+(?:\.\d+)?)\s*(?:mmhg|mm hg)?\s*$/i);
  if (!m) return { ok: false, reason: "unreadable", original };
  const s = Number(m[1]);
  const d = Number(m[2]);
  if (s < 30 && d < 20 && s > d) return { ok: false, reason: "ambiguous_unit", original, cmHgProposal: { sbp: Math.round(s * 10), dbp: Math.round(d * 10) } };
  if (s < 40 || s > 300 || d < 20 || d > 200 || d >= s) return { ok: false, reason: "impossible", original };
  return { ok: true, sbp: s, dbp: d, original };
}
