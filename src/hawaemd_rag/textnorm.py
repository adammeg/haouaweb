# -*- coding: utf-8 -*-
"""Normalisation de texte (FR/EN) : repli des accents, tokenisation, radicalisation légère."""
import re
import unicodedata

_SPACES = re.compile(r"\s+")
_TOKEN = re.compile(r"[a-z0-9]+")


def clean_spaces(s: str) -> str:
    """Normalise les espaces (dont insécables) sans toucher au contenu."""
    return _SPACES.sub(" ", s.replace("\u00a0", " ").replace("\u202f", " ")).strip()


def fold(s: str) -> str:
    """Minuscules, sans accents, apostrophes typographiques ramenées à « ' », ligatures développées."""
    s = (s.replace("\u2019", "'").replace("\u2018", "'")
          .replace("\u0153", "oe").replace("\u0152", "oe")
          .replace("\u00e6", "ae").replace("\u00c6", "ae"))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower()


def tokens(s: str):
    return _TOKEN.findall(fold(s))


_FEMININE = (("ienne", "ien"), ("elle", "el"), ("ale", "al"), ("ive", "if"), ("euse", "eux"), ("trice", "teur"))


def stem(t: str) -> str:
    """Radicalisation volontairement minimale (pluriels, féminins usuels) : aucune fusion de mots de sens différent."""
    if len(t) > 4 and t.endswith("s") and not t.endswith(("ss", "us", "is")):
        t = t[:-1]
    elif len(t) > 5 and t.endswith("x"):
        t = t[:-1]
    if len(t) > 5:
        for suf, rep in _FEMININE:
            if t.endswith(suf):
                return t[: -len(suf)] + rep
    return t


STOPWORDS = set("""
a au aux avec ce ces cet cette dans de des du elle elles en est et il ils je la le les leur leurs lui ma mais me
mes moi mon ne ni nos notre nous on ou par pas pour qu que quel quelle quelles quels qui sa se ses si son sur ta te
tes toi ton tu un une vos votre vous y ont sont etre avoir fait faire comment quoi dont ainsi aussi alors donc car
entre vers chez sous sans plus moins tres bien ete cela ceci celui celle ceux the of and or to in for on with by an
is are was be it its this that these those as at from what which who how
""".split())

# Mots de requête qui expriment l'intention (et non le sujet médical) : exclus du contrôle de couverture.
GENERIC_QUERY_WORDS = set("""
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
""".split())
