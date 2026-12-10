# -*- coding: utf-8 -*-
"""Composition des réponses.

Garanties de conception (« zéro hallucination ») :
  * Toute valeur affichée provient d'un enregistrement de la base ou d'un calcul sur ces enregistrements
    (comptages, filtres). Le texte généré n'est que du gabarit fixe + valeurs citées.
  * Quand la question n'est pas retrouvée dans le document avec une confiance suffisante, le système s'abstient.
  * Le document ne contenant aucune recommandation clinique, aucune réponse clinique n'est produite : seules les
    sources à consulter sont indiquées, avec la mention explicite du périmètre.
"""
import re
from dataclasses import dataclass, field, asdict
from typing import List, Optional

from .index import Hit, HybridIndex, analyze_query, fuzzy_match, passes_gate
from .intents import Query, analyze
from .kb import KnowledgeBase, org_in_prefix
from .textnorm import fold, stem, tokens

MAX_LIST = 30

# mots qui désignent le type d'unité cherché (et non son sujet) : ignorés dans les recherches limitées à ce type
KIND_WORDS = {
    "version_rule": {"version", "versions", "privilegier", "remplace", "remplacee", "remplaces", "ancienne", "ancien",
                     "derniere", "obsolete", "perime", "utiliser", "superseded"},
    "metadata_field": {"champ", "champs", "metadonnee", "metadonnees", "schema", "metadata"},
}

# Gabarits fixes : leur vocabulaire est la seule part du texte qui ne vient pas de la base.
T = {
    "head_entry": "**{title}** — {id} · {part} · section {sec} · p. {page}",
    "sources_main": "- Sources principales : {v}",
    "sources_comp": "- Sources complémentaires : {v}",
    "sources_none": "aucune indiquée",
    "names": "- Dénominations : {v}",
    "docs": "- Documents de référence indiqués :",
    "priority": "- Priorité : P{n}",
    "scope": "- Périmètre indiqué : {v}",
    "page": "- Page : {v}",
    "source_line": "Source : {doc}, p. {page}",
    "several": "Plusieurs entrées correspondent à la question :",
    "role_primary": "{acr} est source principale pour cette entrée.",
    "role_comp": "{acr} est source complémentaire pour cette entrée.",
    "role_none": "{acr} n'est pas citée comme source pour cette entrée.",
    "doc_none": "Aucun document de cette société n'est indiqué pour cette entrée.",
    "clinical_notice": ("Remarque : le document ne contient pas de contenu clinique (traitements, doses, critères, "
                        "conduite à tenir) ; il indique les sociétés et documents à consulter. Extrait du document : "
                        "« {quote} » (p. {page})."),
    "clinical_notice_short": ("Remarque : le document ne contient pas de contenu clinique (traitements, doses, critères, "
                              "conduite à tenir) ; il indique les sociétés et documents à consulter."),
    "soc_head": "**{acr}** : {name} — portée : {scope}",
    "soc_usage": "- Types de documents / usage indiqués : {v}",
    "soc_cited": "- Citée dans {n} entrées : source principale pour {np}, complémentaire pour {nc}",
    "soc_cov": "**{acr}** est citée dans {n} entrées : source principale pour {np}, complémentaire pour {nc}.",
    "soc_main_list": "Source principale :",
    "soc_comp_list": "Source complémentaire :",
    "soc_docs": "Documents indiqués dont l'organisme est {acr} ({n}) :",
    "scope_head": "{n} sociétés et organismes ont pour portée « {scope} » dans le glossaire (annexe F) :",
    "scope_head_one": "1 société ou organisme a pour portée « {scope} » dans le glossaire (annexe F) :",
    "scope_filter": "- Parmi ces sociétés, portée « {scope} » dans le glossaire : {v}",
    "scope_filter_none": "- Aucune de ces sociétés n'a pour portée « {scope} » dans le glossaire",
    "scope_line": "• {acr} : {name}",
    "scope_line_usage": "• {acr} : {name} — {usage}",
    "soc_docs_none": "Aucun document dont l'organisme est {acr} n'est indiqué.",
    "abbr_head": "« {tok} » n'est défini ni dans le glossaire ni dans un titre de fiche ; le document l'emploie dans {n} passages :",
    "abbr_head_one": "« {tok} » n'est défini ni dans le glossaire ni dans un titre de fiche ; le document l'emploie dans 1 passage :",
    "abbr_scope": "• {id} · {title} — périmètre : « {text} »",
    "abbr_doc": "• {id} · {title} — document {n} : « {text} »",
    "abbr_ver": "• Annexe A · {theme} — {field} : « {text} »",
    "abbr_f_theme": "thème",
    "abbr_f_old": "ancienne référence",
    "abbr_f_new": "référence à privilégier",
    "org_unknown": "« {org} » n'est pas défini dans le glossaire du document ; il apparaît en tête de {n} documents :",
    "list_more": "… et {n} autres entrées (liste complète dans les données JSON).",
    "section_head": "**Section {code}** — {title} : {n} entrées (p. {page})",
    "section_pivots": "- Sociétés pivots : {v}",
    "part_head": "**Partie {num}** — {title} : {n} entrées (sommaire, p. {page})",
    "part_section": "• {code} — {title} : {n} entrées (p. {page})",
    "filter_head": "{n} entrées correspondent au filtre ({f}) :",
    "count_all": ("Le document recense {n} entrées réparties en {s} sections et {p} parties "
                  "(sommaire, p. {page}) ; le glossaire définit {g} sociétés et organismes."),
    "count_soc": "Le glossaire définit {g} sociétés et organismes (annexe F, p. {page}).",
    "version_head": "**{theme}** (annexe A, p. {page})",
    "version_old": "- Ancienne référence : {v}",
    "version_new": "- Référence à privilégier : {v}",
    "version_status": "- Statut indiqué : {v}",
    "meta_head": "**{field}** (annexe C, p. {page})",
    "meta_content": "- Contenu : {v}",
    "meta_example": "- Exemple : {v}",
    "trv_head": "**{source}** — {category} (annexe E, p. {page})",
    "trv_usage": "- Usage dans le RAG : {v}",
    "note_head": "**{heading}** (p. {page})",
    "legend_title": "Légende du document :",
    "abstain": ("Je ne trouve pas cette information dans le document « {title} » (version {version}, {date}). "
                "Je réponds uniquement à partir de ce document."),
    "abstain_terms": " Termes absents du document : {v}.",
    "abstain_none": " Aucune entrée ne correspond à l'ensemble de ces termes.",
    "subtopic": "Sujet : {v}",
    "filter_part": "partie {n}",
    "filter_prio": "priorité P{n}",
}


@dataclass
class Answer:
    status: str                    # ok | abstain | out_of_scope
    intent: str
    text: str
    citations: List[dict] = field(default_factory=list)
    evidence: List[dict] = field(default_factory=list)
    confidence: float = 0.0
    derived: List[str] = field(default_factory=list)      # valeurs calculées (comptages) autorisées dans le texte
    clinical_notice: bool = False
    debug: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def template_text() -> str:
    return " ".join(T.values()) + " ▲ ● · — « » Source p. P1 P2 P3"


def _join(items) -> str:
    return " · ".join(items)


def _pages(items) -> str:
    pages = sorted({i["page"] for i in items if isinstance(i, dict) and "page" in i})
    return (", ".join(str(p) for p in pages[:6]) + (", …" if len(pages) > 6 else "")) if pages else "—"


def _dedupe(items: List[dict]) -> List[dict]:
    seen, out = set(), []
    for i in items:
        k = i.get("id")
        if k in seen:
            continue
        seen.add(k)
        out.append(i)
    return out


_ABBR_RE = re.compile(r"(?<![\w-])[A-ZÉ][A-ZÉ]{1,5}(?![\w-])")


def _strip_scope(question: str) -> str:
    """Retire de la question les mots de portée (« françaises », « tunisiennes »…) : ils servent de filtre, pas de sujet."""
    from .intents import SCOPE_EXTRA, SCOPE_WORDS
    drop = set(SCOPE_WORDS) | SCOPE_EXTRA
    return " ".join(w for w in re.split(r"[\s\-]+", question) if not tokens(w) or not set(tokens(w)) <= drop)


def _strip_societies(question: str, societies: List[str], kb) -> str:
    s = question
    for a in societies:
        flags = 0 if a in ("HAS", "EAU", "NICE") else re.I
        s = re.sub(r"(?<![\w-])%s(?![\w-])" % re.escape(a), " ", s, flags=flags)
        nm = re.sub(r"\(.*?\)", "", kb.society_name(a) or "")
        if nm:
            s = re.sub(re.escape(nm), " ", s, flags=re.I)
    return s


_STRUCT_IGNORE = {"pathologie", "obstetrique", "obstetricale", "gynecologie", "gynecologique", "oncologie", "senologie",
                  "pma", "echographie", "imagerie", "reproduction", "entree", "priorite", "p1", "p2", "p3", "partie",
                  "section", "societe", "organisme", "glossaire"}


def _has_other_topic(tq) -> bool:
    return any(t not in _STRUCT_IGNORE and not t.isdigit() for t in tq.topic)


class Responder:
    def __init__(self, kb: KnowledgeBase, index: HybridIndex):
        self.kb = kb
        self.index = index
        self.global_vocab = set()
        for v in index.vocab:
            self.global_vocab |= v
        # sigles définis par le document : acronymes du glossaire et sigles présents dans un titre
        self.defined_abbrevs = set(kb.soc_by_acr)
        for rec, key in [(r, "title") for r in kb.pathologies + kb.sections] + \
                        [(r, "field") for r in kb.metafields] + [(r, "source") for r in kb.transversal]:
            self.defined_abbrevs |= set(_ABBR_RE.findall(rec[key]))

    # ------------------------------------------------------------------ utilitaires
    def _note(self, startswith: str = None, contains: str = None) -> Optional[dict]:
        for n in self.kb.notes:
            if startswith and n["text"].startswith(startswith):
                return n
            if contains and contains in n["text"]:
                return n
        return None

    def _doc_label(self) -> str:
        return self.kb.doc_label

    def _src(self, items) -> str:
        return T["source_line"].format(doc=self._doc_label(), page=_pages(items))

    def _clinical_text(self):
        n = self._note(contains="aucune recommandation clinique")
        if n:
            m = re.search(r"(Ce document ne contient aucune recommandation clinique[^.]*\.)", n["text"])
            if m:
                return T["clinical_notice"].format(quote=m.group(1), page=n["page"]), n
        return T["clinical_notice_short"], None

    def _cite(self, e: dict, field_name: str, quote: str) -> dict:
        return {"ref_id": e["id"], "kind": "pathology", "page": e["page"], "field": field_name, "quote": quote}

    def _names_line(self, acrs: List[str]) -> str:
        seen, parts = set(), []
        for a in acrs:
            if a in seen:
                continue
            seen.add(a)
            nm = self.kb.society_name(a)
            parts.append("%s = %s" % (a, nm) if nm else a)
        return " ; ".join(parts)

    def _bullets(self, entries: List[dict], derived: List[str]) -> str:
        lines = ["• %s · %s (P%d, p. %d)" % (e["id"], e["title"], e["priority"], e["page"]) for e in entries[:MAX_LIST]]
        if len(entries) > MAX_LIST:
            lines.append(T["list_more"].format(n=len(entries) - MAX_LIST))
            derived.append(str(len(entries) - MAX_LIST))
        return "\n".join(lines)

    # ------------------------------------------------------------------ fiche pathologie
    def entry_card(self, e: dict, focus: set, society: str = None, compact: bool = False, scope: str = None):
        lines, cites, ev = [], [], []
        lines.append(T["head_entry"].format(title=e["title"], id=e["id"], part=e["part_title"] or "",
                                            sec=e["section_code"], page=e["page"]))
        show_all = not (focus & {"sources", "documents", "priority", "scope", "page"})
        want_sources = show_all or "sources" in focus
        want_docs = (show_all and not compact) or "documents" in focus
        want_prio = show_all or "priority" in focus
        want_scope = (show_all and not compact) or "scope" in focus
        if society:
            key = "role_primary" if society in e["primary_sources"] else (
                "role_comp" if society in e["complementary_sources"] else "role_none")
            lines.append("- " + T[key].format(acr=society))
        if want_sources:
            lines.append(T["sources_main"].format(v=_join(e["primary_sources"])))
            cites.append(self._cite(e, "primary_sources", _join(e["primary_sources"])))
            comp = _join(e["complementary_sources"]) if e["complementary_sources"] else T["sources_none"]
            lines.append(T["sources_comp"].format(v=comp))
            if e["complementary_sources"]:
                cites.append(self._cite(e, "complementary_sources", comp))
            if not compact:
                lines.append(T["names"].format(v=self._names_line(e["primary_sources"] + e["complementary_sources"])))
                for a in dict.fromkeys(e["primary_sources"] + e["complementary_sources"]):
                    if a in self.kb.soc_by_acr:
                        ev.append(self.kb.soc_by_acr[a])
        if scope and want_sources:
            soc_scope = [x for x in self.kb.societies if x["scope"] == scope]
            same = [x for x in (self.kb.soc_by_acr.get(c) for c in dict.fromkeys(e["primary_sources"] + e["complementary_sources"]))
                    if x and x["scope"] == scope]
            label = soc_scope[0]["scope_label"]
            lines.append(T["scope_filter"].format(scope=label, v=_join([x["acronym"] for x in same])) if same
                         else T["scope_filter_none"].format(scope=label))
            ev += same or soc_scope[:1]
        if want_docs:
            docs = [d for d in e["documents"] if not society or org_in_prefix(d["text"], society)]
            if docs:
                lines.append(T["docs"])
                for d in docs:
                    lines.append("  %d. %s %s" % (d["n"], "▲" if d["verified_2024_2026"] else "●", d["text"]))
                    cites.append(self._cite(e, "documents[%d]" % d["n"], d["text"]))
            elif society:
                lines.append("- " + T["doc_none"])
        if want_scope:
            lines.append(T["scope"].format(v=e["scope"]))
            cites.append(self._cite(e, "scope", e["scope"]))
        if want_prio:
            lines.append(T["priority"].format(n=e["priority"]))
        if "page" in focus:
            lines.append(T["page"].format(v=e["page"]))
        ev.append(e)
        return "\n".join(lines), cites, ev, want_docs, want_prio

    def _finish_entries(self, q: Query, entries: List[dict], hits: List[Hit], intent: str,
                        society: str = None, confidence: float = 1.0) -> Answer:
        focus = set(q.focus)
        compact = len(entries) > 1
        blocks, cites, ev = [], [], []
        if len(entries) > 1:
            blocks.append(T["several"])
        docs_shown = prio_shown = False
        for e in entries:
            text, c, v, dshown, pshown = self.entry_card(e, focus, society=society, compact=compact, scope=q.scope)
            blocks.append(text)
            cites += c
            ev += v
            docs_shown = docs_shown or (T["docs"] in text)
            prio_shown = prio_shown or pshown
        legend = []
        if docs_shown:
            for key in ("Document publié", "Référence classique"):
                n = self._note(contains=key)
                if n:
                    legend.append(n["text"])
                    ev.append(n)
        if prio_shown:
            for p in sorted({e["priority"] for e in entries}):
                n = self._note(startswith="P%d " % p)
                if n:
                    legend.append(n["text"])
                    ev.append(n)
        if legend:
            blocks.append(T["legend_title"] + "\n" + "\n".join(legend))
        if society and society in self.kb.soc_by_acr:
            ev.append(self.kb.soc_by_acr[society])
        blocks.append(self._src(entries))
        return Answer("ok", intent, "\n\n".join(blocks), cites, _dedupe(ev), confidence, [], False,
                      {"hits": [(h.ref_id, round(h.score, 3), round(h.coverage, 2)) for h in hits]})

    # ------------------------------------------------------------------ sociétés
    def society_answer(self, q: Query) -> Answer:
        blocks, cites, ev, derived = [], [], [], []
        for acr in q.societies[:2]:
            s = self.kb.soc_by_acr[acr]
            ent_p = self.kb.entries_where(society=acr, role="primary")
            ent_c = self.kb.entries_where(society=acr, role="complementary")
            n_all = len(ent_p) + len(ent_c)
            derived += [str(n_all), str(len(ent_p)), str(len(ent_c))]
            cites.append({"ref_id": s["id"], "kind": "society", "page": s["page"], "field": "name", "quote": s["name"]})
            ev.append(s)
            head = "\n".join([T["soc_head"].format(acr=acr, name=s["name"], scope=s["scope_label"]),
                              T["soc_usage"].format(v=s["usage"]),
                              T["soc_cited"].format(n=n_all, np=len(ent_p), nc=len(ent_c))])
            if q.focus & {"documents"} and not q.is_definition:
                hits = self.kb.documents_of(acr)
                if hits:
                    lines = [T["soc_docs"].format(acr=acr, n=len(hits))]
                    derived.append(str(len(hits)))
                    for h in hits[:MAX_LIST]:
                        e, dd = h["entry"], h["doc"]
                        lines.append("• %s · %s — %s %s" % (e["id"], e["title"], "▲" if dd["verified_2024_2026"] else "●", dd["text"]))
                        cites.append(self._cite(e, "documents[%d]" % dd["n"], dd["text"]))
                        ev.append(e)
                    if len(hits) > MAX_LIST:
                        lines.append(T["list_more"].format(n=len(hits) - MAX_LIST))
                        derived.append(str(len(hits) - MAX_LIST))
                    blocks.append("\n".join(lines))
                else:
                    blocks.append(T["soc_docs_none"].format(acr=acr))
                continue
            if q.is_definition and not q.is_coverage:
                blocks.append(head)
                continue
            if q.is_coverage:
                blocks.append(T["soc_cov"].format(acr=acr, n=n_all, np=len(ent_p), nc=len(ent_c)))
            else:
                blocks.append(head)
            if ent_p:
                blocks.append(T["soc_main_list"] + "\n" + self._bullets(ent_p, derived))
            if ent_c:
                blocks.append(T["soc_comp_list"] + "\n" + self._bullets(ent_c, derived))
            ev += ent_p[:MAX_LIST] + ent_c[:MAX_LIST]
        blocks.append(self._src(ev))
        return Answer("ok", "society", "\n\n".join(blocks), cites, _dedupe(ev), 1.0, derived, False, {})

    def abbrev_answer(self, tok: str) -> Optional[Answer]:
        """Sigle que le document emploie sans jamais le définir : on indique où il apparaît, sans en deviner le sens."""
        kb = self.kb
        pat = re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(tok))
        lines, cites, ev = [], [], []
        for e in kb.pathologies:
            if pat.search(e["scope"]):
                lines.append(T["abbr_scope"].format(id=e["id"], title=e["title"], text=e["scope"]))
                cites.append(self._cite(e, "scope", e["scope"]))
                ev.append(e)
            for d in e["documents"]:
                if pat.search(d["text"]):
                    lines.append(T["abbr_doc"].format(id=e["id"], title=e["title"], n=d["n"], text=d["text"]))
                    cites.append(self._cite(e, "documents[%d]" % d["n"], d["text"]))
                    ev.append(e)
        for v in kb.versions:
            for key, lab in (("theme", "abbr_f_theme"), ("old_reference", "abbr_f_old"), ("preferred_reference", "abbr_f_new")):
                if pat.search(v[key]):
                    lines.append(T["abbr_ver"].format(theme=v["theme"], field=T[lab], text=v[key]))
                    cites.append({"ref_id": v["id"], "kind": "version_rule", "page": v["page"], "field": key, "quote": v[key]})
                    ev.append(v)
        if not lines:
            return None
        shown = lines[:MAX_LIST]
        head = (T["abbr_head_one"] if len(lines) == 1 else T["abbr_head"]).format(tok=tok, n=len(lines))
        derived = [str(len(lines))]
        if len(lines) > MAX_LIST:
            shown.append(T["list_more"].format(n=len(lines) - MAX_LIST))
            derived.append(str(len(lines) - MAX_LIST))
        return Answer("ok", "abbreviation", head + "\n" + "\n".join(shown) + "\n\n" + self._src(_dedupe(ev)),
                      cites, _dedupe(ev), 1.0, derived, False, {})

    def _undefined_abbrev(self, q: Query, question: str) -> Optional[Answer]:
        """Question réduite à un sigle en majuscules que le document n'explicite nulle part."""
        from .intents import FOCUS_WORDS
        from .textnorm import GENERIC_QUERY_WORDS, STOPWORDS
        cand = []
        for t in dict.fromkeys(_ABBR_RE.findall(question)):
            f = fold(t)
            if (t in self.defined_abbrevs or f in GENERIC_QUERY_WORDS or f in STOPWORDS or re.fullmatch(r"P[123]", t)
                    or any(f in w for w in FOCUS_WORDS.values())):
                continue
            cand.append(t)
        if not cand:
            return None
        cand_stems = {stem(fold(t)) for t in cand}
        if [s for s in analyze_query(question).topic if s not in cand_stems and not s.isdigit()]:
            return None                       # un autre sujet est posé : recherche thématique habituelle
        for t in cand[:1]:
            ans = self.abbrev_answer(t)
            if ans:
                return ans
        return None

    def unknown_org_answer(self, q: Query) -> Answer:
        blocks, cites, ev, derived = [], [], [], []
        for org in q.unknown_orgs[:2]:
            hits = [{"entry": e, "doc": d} for e in self.kb.pathologies for d in e["documents"] if org_in_prefix(d["text"], org)]
            lines = [T["org_unknown"].format(org=org, n=len(hits))]
            derived.append(str(len(hits)))
            for h in hits[:MAX_LIST]:
                e, dd = h["entry"], h["doc"]
                lines.append("• %s · %s — %s %s" % (e["id"], e["title"], "▲" if dd["verified_2024_2026"] else "●", dd["text"]))
                cites.append(self._cite(e, "documents[%d]" % dd["n"], dd["text"]))
                ev.append(e)
            blocks.append("\n".join(lines))
        blocks.append(self._src(ev))
        return Answer("ok", "unknown_org", "\n\n".join(blocks), cites, _dedupe(ev), 1.0, derived, False, {})

    # ------------------------------------------------------------------ sections, parties, listes
    def section_answer(self, q: Query) -> Answer:
        blocks, cites, ev, derived = [], [], [], []
        for code in q.section_codes[:2]:
            s = self.kb.sec_by_code[code]
            ents = self.kb.entries_where(section=code)
            if q.priority:
                ents = [e for e in ents if e["priority"] == q.priority]
            derived.append(str(s["count"]))
            lines = [T["section_head"].format(code=code, title=s["title"], n=s["count"], page=s["page"]),
                     T["section_pivots"].format(v=_join(s["pivots"])), self._bullets(ents, derived)]
            blocks.append("\n".join(lines))
            cites.append({"ref_id": s["id"], "kind": "section", "page": s["page"], "field": "title", "quote": s["title"]})
            ev += [s] + ents[:MAX_LIST]
        blocks.append(self._src(ev))
        return Answer("ok", "section", "\n\n".join(blocks), cites, _dedupe(ev), 1.0, derived, False, {})

    def list_answer(self, q: Query) -> Answer:
        kb = self.kb
        ents = kb.entries_where(part=q.part, priority=q.priority)
        derived, blocks, ev = [], [], []
        part = next((p for p in kb.meta["parts"] if p["num"] == q.part), None) if q.part else None
        if q.priority:
            f = []
            if part:
                f.append(T["filter_part"].format(n=part["num"]) + " — " + part["title"])
            f.append(T["filter_prio"].format(n=q.priority))
            blocks.append(T["filter_head"].format(n=len(ents), f=", ".join(f)))
            derived.append(str(len(ents)))
        elif part:
            blocks.append(T["part_head"].format(num=part["num"], title=part["title"], n=part["count"], page=part["page"]))
            derived.append(str(part["count"]))
        blocks.append(self._bullets(ents, derived))
        ev += ents[:MAX_LIST]
        blocks.append(self._src(ev))
        return Answer("ok", "list", "\n\n".join(blocks), [], _dedupe(ev), 1.0, derived, False, {})

    def count_answer(self, q: Query) -> Answer:
        kb = self.kb
        d = kb.meta["declared"]
        toc_page = d.get("toc_page", 2)
        if q.priority:
            return self.list_answer(q)
        if q.part:
            part = next(p for p in kb.meta["parts"] if p["num"] == q.part)
            secs = [s for s in kb.sections if s["part_num"] == q.part]
            lines = [T["part_head"].format(num=part["num"], title=part["title"], n=part["count"], page=part["page"])]
            lines += [T["part_section"].format(code=s["code"], title=s["title"], n=s["count"], page=s["page"]) for s in secs]
            derived = [str(part["count"])] + [str(s["count"]) for s in secs]
            return Answer("ok", "count", "\n".join(lines) + "\n\n" + self._src(secs), [], list(secs), 1.0, derived, False, {})
        asks_entries = any(t in q.toks for t in ("pathologie", "pathologies", "fiche", "fiches", "entree", "entrees",
                                                 "theme", "themes", "section", "sections", "partie", "parties"))
        if ("societes" in q.toks or "organismes" in q.toks) and not asks_entries:
            page = kb.societies[0]["page"]
            return Answer("ok", "count", T["count_soc"].format(g=len(kb.societies), page=page) + "\n\n" +
                          T["source_line"].format(doc=self._doc_label(), page=page), [], [], 1.0,
                          [str(len(kb.societies)), str(page)], False, {})
        text = T["count_all"].format(n=len(kb.pathologies), s=len(kb.sections), p=len(kb.meta["parts"]), page=toc_page,
                                     g=len(kb.societies))
        return Answer("ok", "count", text + "\n\n" + T["source_line"].format(doc=self._doc_label(), page=toc_page), [], [],
                      1.0, [str(len(kb.pathologies)), str(len(kb.sections)), str(len(kb.meta["parts"])),
                            str(len(kb.societies)), str(toc_page)], False, {})

    # ------------------------------------------------------------------ autres types d'unités
    def render_chunk(self, h: Hit) -> Answer:
        kb, ref, kind = self.kb, h.chunk["ref_id"], h.kind
        if kind == "society":
            acr = ref.split(":", 1)[1]
            q = Query(acr, fold(acr), tokens(acr))
            q.societies = [acr]
            return self.society_answer(q)
        if kind == "section":
            q = Query(ref, fold(ref), tokens(ref))
            q.section_codes = [ref.split(":", 1)[1]]
            return self.section_answer(q)
        if kind == "version_rule":
            v = next(x for x in kb.versions if x["id"] == ref)
            body = "\n".join([T["version_head"].format(theme=v["theme"], page=v["page"]),
                              T["version_old"].format(v=v["old_reference"]),
                              T["version_new"].format(v=v["preferred_reference"]),
                              T["version_status"].format(v=v["status"])])
            cites = [{"ref_id": v["id"], "kind": kind, "page": v["page"], "field": "preferred_reference",
                      "quote": v["preferred_reference"]}]
            return Answer("ok", "version", body + "\n\n" + self._src([v]), cites, [v], h.score, [], False, {})
        if kind == "metadata_field":
            m = next(x for x in kb.metafields if x["id"] == ref)
            body = "\n".join([T["meta_head"].format(field=m["field"], page=m["page"]),
                              T["meta_content"].format(v=m["content"]), T["meta_example"].format(v=m["example"])])
            cites = [{"ref_id": m["id"], "kind": kind, "page": m["page"], "field": "content", "quote": m["content"]}]
            return Answer("ok", "metadata", body + "\n\n" + self._src([m]), cites, [m], h.score, [], False, {})
        if kind == "transversal_source":
            t = next(x for x in kb.transversal if x["id"] == ref)
            body = "\n".join([T["trv_head"].format(source=t["source"], category=t["category"], page=t["page"]),
                              T["trv_usage"].format(v=t["usage"])])
            cites = [{"ref_id": t["id"], "kind": kind, "page": t["page"], "field": "usage", "quote": t["usage"]}]
            return Answer("ok", "transversal", body + "\n\n" + self._src([t]), cites, [t], h.score, [], False, {})
        n = next(x for x in kb.notes if x["id"] == ref)
        group = [n]
        if h.title_coverage >= 0.6 and n["heading"]:
            group = [x for x in kb.notes if x["page"] == n["page"] and x["heading"] == n["heading"]]
        return self._note_answer(group, h.score)

    def _note_answer(self, group: List[dict], score: float) -> Answer:
        n = group[0]
        body = "\n".join([T["note_head"].format(heading=n["heading"] or "", page=n["page"])] + [x["text"] for x in group])
        cites = [{"ref_id": x["id"], "kind": "note", "page": x["page"], "field": "text", "quote": x["text"]} for x in group]
        return Answer("ok", "note", body + "\n\n" + self._src(group), cites, list(group), score, [], False, {})

    def scope_answer(self, q: Query) -> Answer:
        """Sociétés et organismes du glossaire dont la colonne « Portée » correspond au pays ou à la zone demandé(e)."""
        socs = [s for s in self.kb.societies if s["scope"] == q.scope]
        label = socs[0]["scope_label"]
        with_usage = len(socs) <= 12
        lines = [(T["scope_head_one"] if len(socs) == 1 else T["scope_head"]).format(n=len(socs), scope=label)]
        for s in socs:
            lines.append((T["scope_line_usage"] if with_usage else T["scope_line"]).format(acr=s["acronym"], name=s["name"],
                                                                                         usage=s["usage"]))
        cites = [{"ref_id": s["id"], "kind": "society", "page": s["page"], "field": "name", "quote": s["name"]} for s in socs]
        return Answer("ok", "society_scope", "\n".join(lines) + "\n\n" + self._src(socs), cites, list(socs), 1.0,
                      [str(len(socs))], False, {})

    # ------------------------------------------------------------------ abstention
    def abstain(self, q: Query, reason: str, hits: List[Hit] = None) -> Answer:
        c = self.kb.meta["cover"]
        text = T["abstain"].format(title=c["title"], version=c["version"], date=c["date"])
        qt = analyze_query(q.raw)
        absent = [t for t in qt.topic if t not in self.global_vocab and not fuzzy_match(t, self.global_vocab)]
        if absent:
            text += T["abstain_terms"].format(v=", ".join(absent))
        elif qt.topic:
            text += T["abstain_none"]
        notice, ev = False, []
        if q.clinical_only:
            ctext, note = self._clinical_text()
            text += " " + ctext
            notice = True
            if note:
                ev.append(note)
        return Answer("out_of_scope" if q.clinical_only else "abstain", "abstain", text, [], ev, 0.0, [], notice,
                      {"reason": reason, "top": [(h.ref_id, round(h.score, 3), round(h.coverage, 2)) for h in (hits or [])[:3]]})

    def _with_clinical_notice(self, ans: Answer) -> Answer:
        ctext, note = self._clinical_text()
        ans.text = ans.text + "\n\n" + ctext
        if note:
            ans.evidence = _dedupe(ans.evidence + [note])
        ans.clinical_notice = True
        return ans

    # ------------------------------------------------------------------ point d'entrée
    def answer(self, question: str) -> Answer:
        q = analyze(question, self.kb)
        ans = self._answer(q, question)
        if ans.status == "ok" and q.clinical and not ans.clinical_notice:
            ans = self._with_clinical_notice(ans)
        return ans

    def _answer(self, q: Query, question: str) -> Answer:
        kb = self.kb
        if not q.toks:
            return self.abstain(q, "question vide")
        # 0. questions sur le document lui-même
        if re.search(r"\b(objet|a quoi sert|de quoi parle|que contient)\b.*\bdocument\b|\bdocument\b.*\b(objet|a quoi sert)\b", q.folded):
            n = next((x for x in kb.notes if x["heading"] == "Objet"), None)
            if n:
                body = "\n".join([T["note_head"].format(heading=n["heading"], page=n["page"]), n["text"]])
                return Answer("ok", "about", body + "\n\n" + self._src([n]),
                              [{"ref_id": n["id"], "kind": "note", "page": n["page"], "field": "text", "quote": n["text"]}],
                              [n], 1.0, [], False, {})
        # 1. identifiants explicites
        if q.entry_ids:
            return self._finish_entries(q, [kb.path_by_id[i] for i in q.entry_ids[:3]], [], "entry_id")
        if q.section_codes:
            return self.section_answer(q)
        # 1 bis. symbole de légende (▲ ou ●) sans autre sujet : la note de légende correspondante est restituée telle quelle
        sym = next((m for m in ("\u25b2", "\u25cf") if m in question), None)
        if sym and not q.societies and not analyze_query(question).topic:
            n = next((x for x in kb.notes if x["heading"] == "Légende" and x["text"].startswith(sym)), None)
            if n:
                return self._note_answer([n], 1.0)
        # 2. unités d'annexe demandées explicitement (version, métadonnées, licences, légende)
        kinds, drop = None, set()
        if q.is_version:
            kinds, drop = {"version_rule"}, KIND_WORDS["version_rule"]
        elif q.is_meta:
            kinds, drop = {"metadata_field"}, KIND_WORDS["metadata_field"]
        elif q.is_license:
            kinds = {"note", "transversal_source"}
        elif q.is_legend or q.is_verified:
            kinds = {"note"}
        if kinds:
            good = [h for h in self.index.search(question, kinds=kinds, k=3, keep_generic=True, drop=drop)
                    if passes_gate(h, min_cov=0.5)]
            if good:
                return self.render_chunk(good[0])
        # 3. sociétés citées
        if q.societies:
            topic_q = _strip_societies(question, q.societies, kb)
            if analyze_query(topic_q).topic and not q.is_definition and not q.is_coverage:
                hits = [h for h in self.index.search(topic_q, kinds={"pathology"}, k=5) if passes_gate(h)]
                if hits:
                    return self._finish_entries(q, [kb.path_by_id[hits[0].ref_id]], hits, "entry_society",
                                                society=q.societies[0], confidence=hits[0].score)
            return self.society_answer(q)
        if q.unknown_orgs:
            return self.unknown_org_answer(q)
        if q.scope_list:
            return self.scope_answer(q)
        ab = self._undefined_abbrev(q, question)
        if ab:
            return ab
        # 4. intentions structurées (comptages, listes filtrées), seulement si aucun autre sujet n'est posé
        tq = analyze_query(question)
        structural = not _has_other_topic(tq) and not (q.is_legend or q.is_verified or q.is_version or q.is_meta or q.is_license)
        if structural:
            if q.is_count:
                return self.count_answer(q)
            if (q.part or q.priority) and (q.is_list or "pathologies" in q.toks or "entrees" in q.toks):
                return self.list_answer(q)
        # 5. recherche thématique
        ans = self._topic_search(q, _strip_scope(question) if q.scope else question)
        if ans:
            return ans
        return self.abstain(q, "aucune unité ne franchit la porte de confiance", self.index.search(question, k=3))

    def _topic_search(self, q: Query, text: str, allow_split: bool = True) -> Optional[Answer]:
        hits = self.index.search(text, kinds={"pathology"}, k=6)
        good = [h for h in hits if passes_gate(h) and h.core_coverage >= 0.5]
        # à score quasi égal (écart < 0.03), la fiche dont le titre correspond le mieux passe d'abord, puis la plus
        # prioritaire d'après la légende du document (P1 avant P3)
        good.sort(key=lambda h: (-h.score, h.ref_id))
        if good:
            head = [h for h in good if h.score >= good[0].score - 0.03]
            tail = [h for h in good if h.score < good[0].score - 0.03]
            head.sort(key=lambda h: (-round(h.title_coverage, 2), self.kb.path_by_id[h.ref_id]["priority"], h.ref_id))
            good = head + tail
        # sujets multiples (« A et B ») : séparer si la requête entière n'est pas couverte par une seule fiche
        if allow_split and (not good or good[0].title_coverage < 0.999):
            split = self._split_topics(q, text)
            if split:
                return split
        if good:
            top = good[0]
            sel = [top] + [h for h in good[1:] if h.title_coverage >= top.title_coverage - 0.15
                           and h.score >= 0.85 * top.score][:2]
            return self._finish_entries(q, [self.kb.path_by_id[h.ref_id] for h in sel], sel, "entry_search",
                                        confidence=top.score)
        hits = self.index.search(text, k=6)
        good = [h for h in hits if passes_gate(h)]
        if good:
            top = good[0]
            if top.kind == "pathology":
                return self._finish_entries(q, [self.kb.path_by_id[top.ref_id]], [top], "entry_search", confidence=top.score)
            ans = self.render_chunk(top)
            ans.confidence = top.score
            return ans
        return None

    def _split_topics(self, q: Query, text: str) -> Optional[Answer]:
        segs = [s.strip() for s in re.split(r"\s+(?:et|ainsi que|puis)\s+|[;,]", text) if analyze_query(s).topic]
        if len(segs) < 2:
            return None
        subs = []
        for s in segs[:3]:
            hs = [h for h in self.index.search(s, kinds={"pathology"}, k=4) if passes_gate(h) and h.core_coverage >= 0.999]
            if not hs:
                return None  # chaque segment doit être retrouvé intégralement, sinon on ne scinde pas
            sq = analyze(s, self.kb)
            subs.append((s, self._finish_entries(sq, [self.kb.path_by_id[hs[0].ref_id]], hs[:1], "entry_search",
                                                 confidence=hs[0].score)))
        text_out = "\n\n".join("%s\n%s" % (T["subtopic"].format(v=s), a.text) for s, a in subs)
        return Answer("ok", "multi", text_out, [c for _, a in subs for c in a.citations],
                      _dedupe([x for _, a in subs for x in a.evidence]), min(a.confidence for _, a in subs), [], False, {})
