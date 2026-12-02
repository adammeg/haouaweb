/**
 * Liste des dossiers (audit UX du 02/12/2026, finitions P2) : motif non répété et tri de la vue tableau.
 */

const normaliser = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();

/** Vrai si le motif est déjà dit par le titre de l'épisode (« Saignements » / « Saignements anormaux »). */
export function motifRedondant(motif: string | undefined, titreEpisode: string | undefined): boolean {
  if (!motif || !titreEpisode) return false;
  const m = normaliser(motif);
  const t = normaliser(titreEpisode);
  if (!m || !t) return false;
  return t.includes(m) || m.includes(t);
}

export type CleTri = "nom" | "age" | "parcours" | "urgence" | "maj";
export type SensTri = "asc" | "desc";

export type LigneDossier = {
  id: string;
  nom: string;
  age: number | null;
  parcours: string;
  /** haute, moyenne, basse ; null si aucune action en attente. */
  urgence: "haute" | "moyenne" | "basse" | null;
  /** Date ISO de dernière mise à jour, ou null. */
  maj: string | null;
};

const RANG_URGENCE = { haute: 0, moyenne: 1, basse: 2 } as const;

/**
 * Trie sans modifier le tableau reçu. Les valeurs manquantes vont toujours en fin de liste, quel que soit le sens ;
 * à égalité, ordre alphabétique du nom.
 */
export function trierDossiers(lignes: LigneDossier[], cle: CleTri, sens: SensTri): LigneDossier[] {
  const facteur = sens === "asc" ? 1 : -1;
  const valeur = (l: LigneDossier): string | number | null => {
    switch (cle) {
      case "nom":
        return normaliser(l.nom);
      case "age":
        return l.age;
      case "parcours":
        return l.parcours ? normaliser(l.parcours) : null;
      case "urgence":
        return l.urgence ? RANG_URGENCE[l.urgence] : null;
      case "maj":
        return l.maj;
    }
  };
  return [...lignes].sort((a, b) => {
    const va = valeur(a);
    const vb = valeur(b);
    if (va === null && vb !== null) return 1;
    if (vb === null && va !== null) return -1;
    if (va !== null && vb !== null && va !== vb) {
      const c = typeof va === "number" && typeof vb === "number" ? va - vb : String(va).localeCompare(String(vb), "fr");
      if (c !== 0) return c * facteur;
    }
    return normaliser(a.nom).localeCompare(normaliser(b.nom), "fr");
  });
}
