import type { ScoreResult } from "./types";

/**
 * Hématome rétroplacentaire : classification de Sher et conduite, reprises de la fiche « Hématome rétroplacentaire et
 * rupture utérine » de la base de connaissances (`hrp-rupture-uterine`), corrigées le 03/12/2026 après audit :
 * grade 1 = forme légère, souvent de diagnostic rétrospectif ; grade 2 = forme symptomatique avec fœtus vivant, quel que
 * soit le RCF ; grade 3 = mort fœtale, sans (3a) ou avec (3b) coagulopathie. Les grades ne sont pas dans les extraits
 * sourcés du RAG (voir `sources-calculateurs.ts`).
 */

/** Tableau clinique ; vide tant que le médecin n'a rien choisi. */
export type HrpTableau = "" | "retrospectif" | "vivant" | "mfiu";

export interface HRPInput {
  tableau: HrpTableau;
  /** Anomalies du rythme cardiaque fœtal (fœtus vivant). */
  rcfAnormal: boolean;
  /** Valeurs d'hémostase ; 0 = non saisie. */
  fibrinogen: number;
  platelets: number;
  tp: number;
}

export const HRP_DEFAULT: HRPInput = {
  tableau: "",
  rcfAnormal: false,
  fibrinogen: 0,
  platelets: 0,
  tp: 0,
};

/** Fibrinogène < 2 g/L = signe de gravité (fiche HRP) ; plaquettes et TP : repères de coagulopathie non sourcés. */
function coagulopathie(i: HRPInput): string[] {
  const signes: string[] = [];
  if (i.fibrinogen > 0 && i.fibrinogen < 2) signes.push(`fibrinogène ${i.fibrinogen} g/L (< 2)`);
  if (i.platelets > 0 && i.platelets < 100) signes.push(`plaquettes ${i.platelets} G/L (< 100)`);
  if (i.tp > 0 && i.tp < 50) signes.push(`TP ${i.tp} % (< 50)`);
  return signes;
}

const COMMUN =
  "Dans tous les cas : voies veineuses, bilan d'hémostase répété, correction de la coagulopathie (fibrinogène, plasma, plaquettes), prévention de l'hémorragie du post-partum et de l'allo-immunisation Rh.";

export function calcHRP(input: HRPInput): ScoreResult | null {
  if (!input.tableau) return null;
  const civd = coagulopathie(input);
  const bilanSaisi = input.fibrinogen > 0 || input.platelets > 0 || input.tp > 0;

  let grade: string;
  let level: ScoreResult["level"];
  let interpretation: string;

  if (input.tableau === "mfiu") {
    grade = civd.length ? "3b" : "3a";
    level = "critical";
    const coag = civd.length
      ? `avec coagulopathie (${civd.join(", ")})`
      : bilanSaisi
        ? "sans coagulopathie au bilan saisi"
        : "(bilan d'hémostase à saisir pour distinguer 3a et 3b)";
    interpretation = `Grade ${grade} — mort fœtale ${coag}. Voie basse privilégiée si l'état maternel le permet ; césarienne en cas d'instabilité maternelle ou d'hémorragie non contrôlée. ${COMMUN}`;
  } else if (input.tableau === "vivant") {
    grade = "2";
    level = "critical";
    interpretation = `Grade 2 — HRP symptomatique, fœtus vivant${input.rcfAnormal ? ", avec anomalies du RCF" : ""}. Urgence : fœtus vivant et viable, naissance rapide, le plus souvent par césarienne. ${COMMUN}`;
  } else {
    grade = "1";
    level = "medium";
    interpretation =
      "Grade 1 — forme légère, souvent de diagnostic rétrospectif (caillot découvert à l'examen du placenta). Une échographie normale n'élimine pas un HRP : devant un tableau évocateur (douleur brutale, hypertonie, métrorragies noirâtres), coter selon l'état fœtal.";
  }

  return {
    value: `Grade ${grade}`,
    raw: Number(grade[0]),
    max: 3,
    level,
    label: `HRP grade ${grade}`,
    interpretation: `${interpretation} [Classification de Sher]`,
    details: civd.length ? [{ label: "Coagulopathie", value: civd.join(" ; ") }] : undefined,
  };
}
