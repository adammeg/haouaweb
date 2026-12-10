# -*- coding: utf-8 -*-
"""Analyse déterministe d'une question : aucune inférence statistique, aucune connaissance extérieure."""
import re
from dataclasses import dataclass, field
from typing import Dict, List, Set

from .textnorm import fold, tokens

ID_RE = re.compile(r"\b(OB|GY|ON|PM|EC)\s?-?\s?(\d{1,2})\b", re.I)
SECTION_RE = re.compile(r"\b(OB|GY|ON)\s?-\s?([A-J])\b", re.I)
PRIO_RE = re.compile(r"\bpriorit\w*\s*(?:de\s*|n[o°]?\s*)?([123])\b|\bp([123])\b", re.I)

# acronymes qui sont aussi des mots courants : reconnus seulement s'ils sont écrits en majuscules
CASE_SENSITIVE_ACR = {"HAS", "EAU", "NICE", "ESP", "ESC", "ADA", "ASH", "BAD", "IOTA", "IDEA", "SAGES", "SOAP", "IMS",
                      "ETA", "EDF", "ALPHA", "GINA", "MUSA", "ACS", "ASA", "ACC", "ERC", "EMA", "AAP", "AAN", "ATA",
                      "AUA", "TIF", "SRU", "SMF", "CTE", "CNR", "ESE", "SFA", "SFC", "SFD", "SFE", "SFH", "SFN", "SFR",
                      "SFT", "FFC", "CCNE", "OAA", "DHHS", "GRIO"}

FOCUS_WORDS: Dict[str, Set[str]] = {
    "sources": {"societe", "societes", "savante", "savantes", "source", "sources", "organisme", "organismes",
                "protocole", "protocoles", "qui", "origine"},
    "documents": {"documents", "reference", "references", "guideline", "guidelines", "recommandation",
                  "recommandations", "rpc", "rbp", "publication", "publications", "texte", "textes", "consulter",
                  "bibliographie", "titre", "titres"},
    "priority": {"priorite", "prioritaire", "prioritaires", "priorites", "p1", "p2", "p3"},
    "scope": {"couvre", "couvrir", "inclut", "comprend", "contient", "sous-entites", "perimetre", "sujets", "themes",
              "recouvre", "concerne"},
    "page": {"page", "pages"},
}
DEFINITION_PATTERNS = [r"\bque signifie", r"\bsignifie\b", r"\bc'?est quoi\b", r"\bqu'?est[- ]ce que\b", r"\bqu'?est[- ]ce qu",
                       r"\bdefinition\b", r"\bdefinir\b", r"\bnom complet\b", r"\bsigle\b", r"\bacronyme\b",
                       r"\bveut dire\b", r"\bdenomination\b", r"\bwhat is\b", r"\bstands? for\b", r"\bque veut dire\b"]
COVERAGE_PATTERNS = [r"\bquelles? pathologies?\b", r"\bpour quelles?\b", r"\bdans quelles?\b", r"\bquelles? fiches?\b",
                     r"\bquelles? entrees?\b", r"\bconcerne\b", r"\bcouvre\b", r"\bsource (?:principale|complementaire) de\b",
                     r"\bpathologies? (?:suivies?|couvertes?|concernees?)\b", r"\bquels? themes?\b"]
VERSION_WORDS = {"version", "versions", "remplace", "remplacee", "remplaces", "remplacees", "ancienne", "ancien",
                 "anciennes", "perime", "perimes", "privilegier", "obsolete", "obsoletes", "superseded", "retire",
                 "retires", "derniere", "dernieres"}
META_WORDS = {"metadonnee", "metadonnees", "champ", "champs", "schema", "metadata"}
LICENSE_WORDS = {"licence", "licences", "droit", "droits", "copyright", "reutilisation", "autorisation", "abonnement",
                 "licensing"}
LIST_WORDS = {"liste", "lister", "listez", "enumere", "enumerer", "toutes", "tous", "quelles", "quels"}
COUNT_WORDS = {"combien", "nombre", "total", "effectif"}
LEGEND_WORDS = {"legende", "triangle", "puce", "marqueur", "marqueurs", "signification"}
# Portées du glossaire (annexe F, colonne « Portée ») : le mot employé par l'utilisateur est seulement rattaché au
# libellé du document ; aucune information extérieure n'est ajoutée.
SCOPE_WORDS = {"tunisie": "TN", "tunisien": "TN", "tunisienne": "TN", "tunisiens": "TN", "tunisiennes": "TN",
               "france": "FR", "francais": "FR", "francaise": "FR", "francaises": "FR",
               "europe": "EU", "europeen": "EU", "europeens": "EU", "europeenne": "EU", "europeennes": "EU",
               "international": "INT", "internationale": "INT", "internationales": "INT", "internationaux": "INT",
               "americain": "US", "americains": "US", "americaine": "US", "americaines": "US", "unis": "US",
               "britannique": "UK", "britanniques": "UK", "royaume": "UK",
               "canada": "CA", "canadien": "CA", "canadienne": "CA", "canadiens": "CA", "canadiennes": "CA"}
SOCIETY_WORDS = {"societe", "societes", "organisme", "organismes", "association", "associations", "glossaire",
                 "source", "sources"}
SCOPE_EXTRA = {"etats", "uni"}      # seconds termes de « États-Unis » et « Royaume-Uni » (retirés de la recherche thématique)
NEUTRAL_WORDS = {"uni", "etats", "de", "du", "des", "la", "le", "les", "d", "l", "en", "au", "aux", "citee", "citees"}
VERIFIED_WORDS = {"verifie", "verifies", "verifiee", "verifiees", "verification"}
TRANSVERSAL_WORDS = {"transversale", "transversales", "complementaire", "complementaires", "base", "bases"}

PART_WORDS = {"obstetrique": "1", "obstetricale": "1", "obstetricales": "1", "gynecologie": "2", "gynecologique": "2",
              "gynecologiques": "2", "oncologie": "3", "senologie": "3", "pma": "4", "echographie": "5", "imagerie": "5",
              "reproduction": "4"}

CLINICAL_PATTERNS = [r"\btraitement\b", r"\btraiter\b", r"\bposologie\b", r"\bdoses?\b", r"\bdosage\b", r"\bmg\b",
                     r"\bprescri", r"\bmedicament", r"\bantibio", r"\bconduite a tenir\b", r"\bque faire\b",
                     r"\bcomment (?:traiter|prendre|gerer|soigner)", r"\bdiagnostic", r"\bcritere", r"\bseuils?\b",
                     r"\bpronostic", r"\bsymptome", r"\beffets? secondaires?\b", r"\bcontre-?indication",
                     r"\bduree\b", r"\bsurveillance\b", r"\bcomplications?\b", r"\bmanagement\b", r"\bdosing\b",
                     r"\bprise en charge\b", r"\bprotocole therapeutique\b", r"\bschema\b", r"\bindications?\b",
                     r"\bcause", r"\bfacteurs? de risque\b", r"\bdepistage\b"]
SOURCE_ORIENTED = FOCUS_WORDS["sources"] | FOCUS_WORDS["documents"] | {"version", "priorite", "page", "referentiel"}


@dataclass
class Query:
    raw: str
    folded: str
    toks: List[str]
    entry_ids: List[str] = field(default_factory=list)
    section_codes: List[str] = field(default_factory=list)
    societies: List[str] = field(default_factory=list)
    unknown_orgs: List[str] = field(default_factory=list)
    focus: Set[str] = field(default_factory=set)
    part: str = None
    priority: int = None
    is_definition: bool = False
    is_coverage: bool = False
    is_list: bool = False
    is_count: bool = False
    is_version: bool = False
    is_meta: bool = False
    is_license: bool = False
    is_legend: bool = False
    is_verified: bool = False
    scope: str = None          # code de portée du glossaire (TN, FR, EU, INT, US, UK, CA) cité avec « sociétés »
    scope_list: bool = False   # « sociétés tunisiennes », « sociétés françaises »… sans autre sujet
    clinical: bool = False
    clinical_only: bool = False


def analyze(raw: str, kb) -> Query:
    folded = fold(raw)
    toks = tokens(raw)
    q = Query(raw, folded, toks)

    # identifiants de fiche et de section
    for m in ID_RE.finditer(raw):
        eid = "%s-%02d" % (m.group(1).upper(), int(m.group(2)))
        if eid in kb.path_by_id and eid not in q.entry_ids:
            q.entry_ids.append(eid)
    for m in SECTION_RE.finditer(raw):
        code = "%s-%s" % (m.group(1).upper(), m.group(2).upper())
        if code in kb.sec_by_code and code not in q.section_codes:
            q.section_codes.append(code)
    if re.search(r"\bsection\s+(PM|EC)\b", raw, re.I):
        code = re.search(r"\bsection\s+(PM|EC)\b", raw, re.I).group(1).upper()
        if code in kb.sec_by_code and code not in q.section_codes:
            q.section_codes.append(code)

    # sociétés citées (acronyme ou dénomination complète)
    raw_tokens = re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9\-]*", raw)
    for acr, rec in kb.soc_by_acr.items():
        hit = False
        if " " in acr or "." in acr:
            hit = fold(acr) in folded
        elif acr in raw_tokens:
            hit = True
        elif acr not in CASE_SENSITIVE_ACR and acr.lower() in [t.lower() for t in raw_tokens]:
            hit = True
        if not hit:
            nm = fold(re.sub(r"\(.*?\)", "", rec["name"])).strip()
            if len(nm) > 12 and nm in folded:
                hit = True
        if hit and acr not in q.societies:
            q.societies.append(acr)
    # organismes cités dans les documents mais absents du glossaire (ex. « ACR »)
    for tok in raw_tokens:
        if tok.isupper() and 2 <= len(tok) <= 6 and tok not in kb.soc_by_acr and tok in kb_doc_orgs(kb):
            if tok not in q.unknown_orgs:
                q.unknown_orgs.append(tok)

    # filtres
    for t in toks:
        if t in PART_WORDS and q.part is None:
            q.part = PART_WORDS[t]
    m = PRIO_RE.search(raw)
    if m:
        q.priority = int(m.group(1) or m.group(2))

    # intentions
    tokset = set(toks)
    for name, words in FOCUS_WORDS.items():
        if tokset & words:
            q.focus.add(name)
    q.is_definition = any(re.search(p, folded) for p in DEFINITION_PATTERNS)
    q.is_coverage = any(re.search(p, folded) for p in COVERAGE_PATTERNS)
    q.is_version = bool(tokset & VERSION_WORDS)
    q.is_meta = bool(tokset & META_WORDS)
    q.is_license = bool(tokset & LICENSE_WORDS)
    q.is_legend = bool(tokset & LEGEND_WORDS) or bool(re.search(r"\bque (?:signifie|veut dire)\s+(?:p[123]|le triangle)", folded))
    q.is_verified = bool(tokset & VERIFIED_WORDS)
    q.is_count = bool(tokset & COUNT_WORDS)
    q.is_list = bool(tokset & LIST_WORDS) or q.is_count
    if q.is_definition and q.priority and not q.entry_ids and not q.societies:
        q.is_legend = True                                   # « Que signifie P1 ? » -> légende du document
    scopes = [SCOPE_WORDS[t] for t in toks if t in SCOPE_WORDS]
    if scopes and tokset & SOCIETY_WORDS and not q.societies and not q.entry_ids and not q.section_codes:
        from .textnorm import GENERIC_QUERY_WORDS, STOPWORDS
        rest = [t for t in toks if len(t) > 1 and not t.isdigit() and t not in STOPWORDS and t not in GENERIC_QUERY_WORDS
                and t not in SCOPE_WORDS and t not in SOCIETY_WORDS and t not in NEUTRAL_WORDS]
        if len(set(scopes)) == 1:
            q.scope, q.scope_list = scopes[0], not rest
    q.clinical = any(re.search(p, folded) for p in CLINICAL_PATTERNS)
    q.clinical_only = q.clinical and not (tokset & SOURCE_ORIENTED)
    return q


def kb_doc_orgs(kb) -> set:
    """Acronymes en majuscules rencontrés en préfixe des lignes de documents (calcul unique par base)."""
    if not hasattr(kb, "_doc_orgs"):
        from .kb import doc_prefix
        orgs = set()
        for e in kb.pathologies:
            for d in e["documents"]:
                for t in re.split(r"[/\s\u00b7\u2013\-,()]+", doc_prefix(d["text"])):
                    if t.isupper() and 2 <= len(t) <= 6:
                        orgs.add(t)
        kb._doc_orgs = orgs - {"RFE", "PB", "CO", "GTG", "NG", "CG", "RPC", "RBP", "CPG", "FIV", "PGT", "HAS"}
    return kb._doc_orgs
