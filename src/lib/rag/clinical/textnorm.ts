/**
 * Normalisation de texte FR/EN : portage fidèle de hawaemd_rag/textnorm.py.
 * Toute modification doit rester alignée sur le moteur Python (test de parité tests/clinical-rag.test.mjs).
 */

/** Minuscules, sans accents, apostrophes typographiques ramenées à « ' », ligatures développées. */
export function fold(s: string): string {
  return s
    .replace(/[’‘]/g, "'")
    .replace(/[œŒ]/g, "oe")
    .replace(/[æÆ]/g, "ae")
    .normalize("NFKD")
    .replace(/\p{M}/gu, "")
    .toLowerCase();
}

export function tokens(s: string): string[] {
  return fold(s).match(/[a-z0-9]+/g) ?? [];
}

const FEMININE: [string, string][] = [
  ["ienne", "ien"],
  ["elle", "el"],
  ["ale", "al"],
  ["ive", "if"],
  ["euse", "eux"],
  ["trice", "teur"],
];

/** Radicalisation volontairement minimale (pluriels, féminins usuels) : aucune fusion de mots de sens différent. */
export function stem(t: string): string {
  if (t.length > 4 && t.endsWith("s") && !t.endsWith("ss") && !t.endsWith("us") && !t.endsWith("is")) t = t.slice(0, -1);
  else if (t.length > 5 && t.endsWith("x")) t = t.slice(0, -1);
  if (t.length > 5) {
    for (const [suf, rep] of FEMININE) if (t.endsWith(suf)) return t.slice(0, -suf.length) + rep;
  }
  return t;
}

const words = (s: string) => new Set(s.split(/\s+/).filter(Boolean));

export const STOPWORDS = words(`
a au aux avec ce ces cet cette dans de des du elle elles en est et il ils je la le les leur leurs lui ma mais me
mes moi mon ne ni nos notre nous on ou par pas pour qu que quel quelle quelles quels qui sa se ses si son sur ta te
tes toi ton tu un une vos votre vous y ont sont etre avoir fait faire comment quoi dont ainsi aussi alors donc car
entre vers chez sous sans plus moins tres bien ete cela ceci celui celle ceux the of and or to in for on with by an
is are was be it its this that these those as at from what which who how
`);

/** Mots de requête qui expriment l'intention (et non le sujet médical) : exclus du contrôle de couverture. */
export const GENERIC_QUERY_WORDS = words(`
quel quelle quelles quels societe societes savante savantes source sources organisme organismes protocole protocoles
document documents referentiel reference references recommandation recommandations guideline guidelines pathologie
pathologies theme themes entree entrees fiche fiches priorite prioritaire donne donner donnez indique indiquer
liste lister toutes tous toute tout dis dire explique expliquer faut dois doit devoir avoir rag hawaemd concernant
propos sujet cas version versions titre titres page pages niveau combien nombre existe existent trouve trouver
aussi svp stp merci veuillez peux peut pouvez voir voici selon sert servent servir utile utilite quoi
society societies protocol scientific which principale principales principal principaux complementaire
complementaires role roles total totale effectif recense recensees contient contiennent contenu apparait apparaissent
cite citee citees regle regles licence licences droit droits copyright reutilisation
dit dis dire parle parlent privilegier privilegiee obsolete perime remplace remplacee ancienne ancien derniere
metadonnees metadonnee champ champs schema verifie verifies verification legende signifie signification
marqueur marqueurs triangle
`);
