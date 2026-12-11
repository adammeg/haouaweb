/** Mapping champs échographe / DICOM SR → dossier HawaeMD. */
import type { ExamEntry } from "@/types/domain";

export type BridgeField = {
  source: string;
  target: keyof import("@/types/domain").PatientSnapshot | string;
  unit?: string;
};

export const ECHO_FIELD_MAP: BridgeField[] = [
  { source: "BPD", target: "t2_bip", unit: "mm" },
  { source: "HC", target: "t2_pc", unit: "mm" },
  { source: "AC", target: "t2_ca", unit: "mm" },
  { source: "FL", target: "t2_lf", unit: "mm" },
  { source: "EFW", target: "t2_pfe", unit: "g" },
  { source: "UA-PI", target: "t2_ip_ao" },
  { source: "MCA-PI", target: "t2_ip_acm" },
  { source: "UtA-PI-L", target: "t2_uta_g" },
  { source: "UtA-PI-R", target: "t2_uta_d" },
  { source: "FHR", target: "t2_fcf", unit: "bpm" },
  { source: "CL", target: "t2_col", unit: "mm" },
];

export function parseOcrBiometryLine(line: string): Partial<Record<string, string>> {
  const out: Partial<Record<string, string>> = {};
  const patterns: [RegExp, string][] = [
    // Sigles groupés (?:…) : sans groupe, « HC » seul était reconnu sans valeur et la lecture plantait.
    [/\b(?:BIP|BPD)\s*[:=]?\s*([\d.,]+)/i, "t2_bip"],
    [/\b(?:HC|PC)\s*[:=]?\s*([\d.,]+)/i, "t2_pc"],
    [/\b(?:AC|CA)\s*[:=]?\s*([\d.,]+)/i, "t2_ca"],
    [/\b(?:FL|LF)\s*[:=]?\s*([\d.,]+)/i, "t2_lf"],
    [/\b(?:EFW|PFE)\s*[:=]?\s*([\d.,]+)/i, "t2_pfe"],
    [/\b(?:FCF|FHR)\s*[:=]?\s*([\d.,]+)/i, "t2_fcf"],
    [/\bGA\s*[:=]?\s*([\d.,]+)/i, "t2_ag"],
  ];
  for (const [re, key] of patterns) {
    const m = line.match(re);
    if (m?.[1]) out[key] = m[1].replace(",", ".");
  }
  return out;
}

export function parseOcrBlock(text: string): Partial<Record<string, string>> {
  const merged: Partial<Record<string, string>> = {};
  text.split(/\r?\n/).forEach((line) => {
    Object.assign(merged, parseOcrBiometryLine(line));
  });
  return merged;
}

/** Champ du pont → analyse d'un examen daté (examens.ts). Les autres champs (IP utérines, FCF, AG) restent dans la fiche T2. */
const VERS_ANALYSE: Record<string, { analyse: string; panel: "echo_croissance" | "echo_doppler_bpp" }> = {
  t2_bip: { analyse: "bip", panel: "echo_croissance" },
  t2_pc: { analyse: "pc", panel: "echo_croissance" },
  t2_ca: { analyse: "ca", panel: "echo_croissance" },
  t2_lf: { analyse: "lf", panel: "echo_croissance" },
  t2_pfe: { analyse: "pfe", panel: "echo_croissance" },
  t2_col: { analyse: "col", panel: "echo_croissance" },
  t2_ip_ao: { analyse: "ip_ao", panel: "echo_doppler_bpp" },
  t2_ip_acm: { analyse: "ip_acm", panel: "echo_doppler_bpp" },
};

/**
 * Mesures lues sur l'échographe (OCR ou DICOM SR) → examens IMPORTÉS, à valider par le médecin comme un compte rendu
 * importé (11/12/2026) : avant validation, elles n'atteignent ni les courbes, ni les scores, ni le moteur clinique.
 * `restes` : champs sans analyse équivalente, recopiés dans la fiche T2 comme avant (non utilisés par le moteur).
 */
export function examensDepuisPont(champs: Partial<Record<string, string>>, date: string, nouvelId: () => string, source: string): { examens: ExamEntry[]; restes: Record<string, string> } {
  const parPanel = new Map<string, Record<string, string>>();
  const restes: Record<string, string> = {};
  for (const [champ, v] of Object.entries(champs)) {
    if (v == null || !String(v).trim()) continue;
    const cible = VERS_ANALYSE[champ];
    if (!cible) { restes[champ] = String(v); continue; }
    parPanel.set(cible.panel, { ...(parPanel.get(cible.panel) ?? {}), [cible.analyse]: String(v) });
  }
  const examens: ExamEntry[] = [...parPanel].map(([panel, values]) => ({
    id: nouvelId(), date, kind: "echo", panel, values, origin: "import", documentName: source,
  }));
  return { examens, restes };
}
