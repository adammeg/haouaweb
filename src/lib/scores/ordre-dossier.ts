/**
 * Ordre des scores dans le dossier (audit UX du 02/12/2026, lot 2) : rangés par domaine comme la page Scores, le
 * domaine du parcours en tête ; les scores liés à une césarienne antérieure passent en fin de domaine quand la patiente
 * n'en a pas. Aucun score n'est retiré.
 */
export type GroupeScore = "obst" | "gyn" | "menop" | "figo";

export type ContexteOrdre = {
  specialite?: string;
  enceinte?: boolean;
  postMenopause?: boolean;
  /** Nombre de césariennes antérieures ; null si non renseigné. */
  cesariennes?: number | null;
  /** Parité ; 0 = nullipare (pas de césarienne antérieure possible). */
  parite?: number | null;
};

const ORDRE_PAR_DEFAUT: GroupeScore[] = ["obst", "gyn", "menop", "figo"];
/** Scores qui n'ont de sens qu'après une césarienne (AVAC, Flamm, segment inférieur cicatriciel). */
export const SCORES_CESARIENNE = new Set(["mfmu", "flamm", "lus"]);

export function ordreGroupes(c: ContexteOrdre): GroupeScore[] {
  const tete: GroupeScore | null =
    c.enceinte || c.specialite === "obst"
      ? "obst"
      : c.postMenopause
        ? "menop"
        : c.specialite === "gyn" || c.specialite === "inf"
          ? "gyn"
          : null;
  return tete ? [tete, ...ORDRE_PAR_DEFAUT.filter((g) => g !== tete)] : ORDRE_PAR_DEFAUT;
}

export function sansCesarienne(c: ContexteOrdre): boolean {
  return c.cesariennes === 0 || c.parite === 0;
}

/** Groupes ordonnés avec leurs scores ; l'ordre d'origine est conservé à l'intérieur de chaque groupe. */
export function scoresOrdonnes<T extends { id: string; group: GroupeScore }>(
  tabs: readonly T[],
  c: ContexteOrdre,
): { groupe: GroupeScore; items: T[] }[] {
  const reculer = sansCesarienne(c);
  return ordreGroupes(c)
    .map((groupe) => {
      const items = tabs.filter((t) => t.group === groupe);
      return {
        groupe,
        items: reculer
          ? [...items.filter((t) => !SCORES_CESARIENNE.has(t.id)), ...items.filter((t) => SCORES_CESARIENNE.has(t.id))]
          : items,
      };
    })
    .filter((g) => g.items.length > 0);
}
