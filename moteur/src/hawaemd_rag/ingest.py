# -*- coding: utf-8 -*-
"""Ingestion du référentiel PDF -> enregistrements JSON normalisés.

Principe : aucune donnée n'est saisie à la main. Toute valeur provient de la géométrie du PDF
(position des mots, taille de police, filets de tableau). Les anomalies rencontrées sont journalisées
et jamais corrigées silencieusement.
"""
import hashlib
import re
from typing import Dict, List

from .pdfgeom import (PageGeo, Word, cluster_lines, find_all_headers, load_geometry, row_bands,
                      split_columns, words_text)
from .textnorm import clean_spaces

PARSER_VERSION = "1.0.0"

ID_RE = re.compile(r"^(OB|GY|ON|PM|EC)-(\d{2})$")
SECTION_RE = re.compile(r"^(?:(?:OB|GY|ON)-[A-J]|PM|EC)$")
SCOPE_LABELS = {"France": "FR", "Tunisie": "TN", "Europe": "EU", "International": "INT",
                "Royaume-Uni": "UK", "États-Unis": "US", "Canada": "CA"}
MARK_VERIFIED = "\u25b2"   # ▲
MARK_CLASSIC = "\u25cf"    # ●
HEADER_Y_MAX = 35.0        # en-tête de page
FOOTER_Y_MIN = 562.0       # pied de page


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _split_dot(text: str) -> List[str]:
    return [clean_spaces(p) for p in text.split("\u00b7") if clean_spaces(p)]


def _body(words: List[Word]) -> List[Word]:
    return [w for w in words if HEADER_Y_MAX < w.top < FOOTER_Y_MIN]


# ------------------------------------------------------------------ couverture et déclarations
def parse_cover(pg: PageGeo) -> dict:
    lines = cluster_lines(pg.words, 3.0)
    texts = [(ln[0].top, words_text(ln)) for ln in lines]
    full = " ".join(t for _, t in texts)
    m_ver = re.search(r"Version\s+([0-9.]+)\s+\u00b7\s+(\d{1,2}\s+\S+\s+\d{4})", full)

    def declared(label: str):
        """Grand chiffre (corps >= 29) situé juste au-dessus de la ligne descriptive."""
        for top, t in texts:
            if label in t:
                cands = [w for w in pg.words if w.size >= 29 and w.text.isdigit() and w.top < top]
                if cands:
                    return int(max(cands, key=lambda w: w.top).text)
        return None

    title_words = [w for w in pg.words if w.size >= 33]
    sub_words = [w for w in pg.words if abs(w.size - 13.0) < 0.3]
    return {
        "title": words_text(title_words),
        "subtitle": words_text(sub_words),
        "version": m_ver.group(1) if m_ver else None,
        "date": m_ver.group(2) if m_ver else None,
        "declared_pathologies": declared("pathologies et thèmes cartographiés"),
        "declared_societies": declared("sociétés savantes et organismes sources"),
    }


# ------------------------------------------------------------------ sommaire
def parse_toc(pages: List[PageGeo]) -> dict:
    parts, sections, annexes = [], [], []
    declared = {}
    for pg in pages:
        txt = words_text(pg.words)
        m = re.search(r"(\d+) entrées réparties en (\d+) sections et (\d+) parties", txt)
        if m:
            declared.update(entries=int(m.group(1)), sections=int(m.group(2)), parts=int(m.group(3)),
                            toc_page=pg.number)
        hdr = (find_all_headers(pg, ["Code", "Section", "Entrées", "Sociétés", "Page"]) or [None])[0]
        if not hdr:
            continue
        for (y0, y1) in row_bands(pg, hdr["underline"], FOOTER_Y_MIN):
            ws = [w for w in pg.words if y0 < w.cy < y1]
            if not ws:
                continue
            c = split_columns(ws, hdr["xs"], pad=8.0)
            c0, c1, c2, c3, c4 = (words_text(x) for x in c)
            if c0.startswith("PARTIE"):
                m = re.match(r"PARTIE\s+(\d+)\s+\u00b7\s+(.+)$", words_text(c[0] + c[1]))
                parts.append({"num": m.group(1), "title": m.group(2), "count": int(c2), "page": int(c4)})
            elif SECTION_RE.match(c0):
                sections.append({"code": c0, "title": c1, "count": int(c2), "pivots": _split_dot(c3),
                                 "page": int(c4)})
            elif c0.startswith("Annexe"):
                annexes.append({"letter": c0.split()[-1], "title": c1, "page": int(c4)})
    return {"parts": parts, "sections": sections, "annexes": annexes, "declared": declared}


# ------------------------------------------------------------------ tables de pathologies
def _part_header(pg: PageGeo):
    """Bandeau « PARTIE n » en haut de page (première page de chaque partie)."""
    pw = [w for w in pg.words if w.text == "PARTIE" and w.x0 < 50 and w.top < 90]
    if not pw:
        return None, 35.0
    gold = [l.y for l in pg.hlines if 2.0 <= l.width <= 2.4]
    gold_y = min(gold) if gold else 85.0
    ws = [w for w in pg.words if HEADER_Y_MAX < w.top < gold_y]
    num = next((w.text for w in sorted(ws, key=lambda w: w.x0) if w.text.isdigit()), None)
    title = words_text([w for w in ws if w.size >= 16])
    sub = words_text([w for w in ws if abs(w.size - 9.0) < 0.2])
    m = re.match(r"(.+?)\s+\u00b7\s+(\d+)\s+entrées$", sub)
    return {"num": num, "title": title, "subtitle": m.group(1) if m else sub,
            "count": int(m.group(2)) if m else None, "page": pg.number}, gold_y + 1.0


def parse_pathology_pages(pages: List[PageGeo], anomalies: list) -> dict:
    entries, banners, parts = [], [], []
    current_part = None
    for pg in pages:
        heads = find_all_headers(pg, ["ID", "Pathologie", "Sociétés", "Documents", "Prio."])
        if not heads:
            continue
        part, limit_top = _part_header(pg)
        if part:
            parts.append(part)
            current_part = part
        prev_limit = limit_top
        for k, hd in enumerate(heads):
            # --- bandeau de section (au-dessus de l'en-tête de colonnes)
            region = [w for w in pg.words if prev_limit <= w.top < hd["top"] - 2.0]
            pv = next((w for w in region if w.text == "Pivots"), None)
            left = [w for w in region if pv is None or w.x0 < pv.x0 - 1]
            right = [w for w in region if pv is not None and w.x0 > pv.x0 + 5 and w.text != ":"]
            btxt = words_text(left)
            m = re.match(r"^(\S+)\s+\u00b7\s+(.+)$", btxt)
            if not m or not SECTION_RE.match(m.group(1)):
                anomalies.append({"kind": "banner_unreadable", "page": pg.number, "text": btxt})
                continue
            section = {"code": m.group(1), "title": m.group(2), "pivots": _split_dot(words_text(right)),
                       "page": pg.number, "part_num": current_part["num"] if current_part else None}
            banners.append(section)
            # --- lignes du tableau
            limit = (heads[k + 1]["top"] - 20.0) if k + 1 < len(heads) else FOOTER_Y_MIN
            xs = hd["xs"]
            last_bottom = hd["underline"]
            for (y0, y1) in row_bands(pg, hd["underline"], limit):
                last_bottom = y1
                ws = [w for w in pg.words if y0 < w.cy < y1]
                if not ws:
                    continue
                c = split_columns(ws, xs, pad=2.0)
                ids = [w.text for w in c[0] if ID_RE.match(w.text)]
                if len(ids) != 1:
                    anomalies.append({"kind": "row_without_single_id", "page": pg.number, "y": round(y0, 1),
                                      "text": words_text(ws)[:120]})
                    continue
                entries.append(_build_entry(ids[0], c, section, current_part, pg.number, anomalies))
            prev_limit = last_bottom + 1.0
    return {"entries": entries, "banners": banners, "parts": parts}


def _build_entry(eid: str, cols: List[List[Word]], section: dict, part: dict, page: int, anomalies: list) -> dict:
    title_words = [w for w in cols[1] if w.size >= 7.8]
    scope_words = [w for w in cols[1] if w.size < 7.8]
    prim_words = [w for w in cols[2] if w.size >= 7.45]
    comp_words = [w for w in cols[2] if w.size < 7.45]
    comp_txt = re.sub(r"^Compl\.\s*:\s*", "", words_text(comp_words))
    # documents : un marqueur ▲ / ● ouvre chaque document
    docs = []
    for ln in cluster_lines(cols[3], 3.0):
        for w in ln:
            if w.text in (MARK_VERIFIED, MARK_CLASSIC):
                docs.append({"marker": w.text, "words": []})
            elif docs:
                docs[-1]["words"].append(w)
            else:
                anomalies.append({"kind": "doc_text_before_marker", "id": eid, "page": page, "text": w.text})
    documents = []
    for i, d in enumerate(docs, start=1):
        raw = clean_spaces(" ".join(w.text for w in d["words"]))
        clean = raw
        flag = None
        if "^" in raw:
            clean = clean_spaces(raw.replace("^", ""))
            flag = "residual_caret"
            anomalies.append({"kind": "residual_caret", "id": eid, "page": page, "excerpt": raw})
        documents.append({"n": i, "text": clean, "text_raw": raw,
                          "verified_2024_2026": d["marker"] == MARK_VERIFIED,
                          "anomaly": flag})
    prio_txt = words_text(cols[4])
    m = re.match(r"^P([123])$", prio_txt)
    if not m:
        anomalies.append({"kind": "priority_unreadable", "id": eid, "page": page, "text": prio_txt})
    return {
        "id": eid,
        "kind": "pathology",
        "part_num": part["num"] if part else None,
        "part_title": part["title"] if part else None,
        "section_code": section["code"],
        "section_title": section["title"],
        "title": words_text(title_words),
        "scope": words_text(scope_words),
        "primary_sources": _split_dot(words_text(prim_words)),
        "complementary_sources": _split_dot(comp_txt),
        "documents": documents,
        "priority": int(m.group(1)) if m else None,
        "page": page,
    }


# ------------------------------------------------------------------ tableaux simples (glossaire, annexes)
def _parse_simple_table(pages: List[PageGeo], tokens: List[str], first_page: int, last_page: int):
    """Rend, pour chaque ligne de tableau, la liste des textes de colonnes et la page."""
    rows = []
    for pg in pages:
        if not (first_page <= pg.number <= last_page):
            continue
        hdr = (find_all_headers(pg, tokens) or [None])[0]
        if not hdr:
            continue
        for (y0, y1) in row_bands(pg, hdr["underline"], FOOTER_Y_MIN):
            ws = [w for w in pg.words if y0 < w.cy < y1]
            if not ws:
                continue
            c = split_columns(ws, hdr["xs"], pad=3.0)
            rows.append({"page": pg.number, "cols": [words_text(x) for x in c], "words": c})
    return rows


def parse_glossary(pages: List[PageGeo], first: int, last: int, anomalies: list) -> List[dict]:
    out, scope_code, scope_label = [], None, None
    for r in _parse_simple_table(pages, ["Acronyme", "Dénomination", "Portée", "Types"], first, last):
        c = r["cols"]
        if c[0] in SCOPE_LABELS and not any(c[1:]):
            scope_label, scope_code = c[0], SCOPE_LABELS[c[0]]
            continue
        if scope_code is None or not c[0]:
            anomalies.append({"kind": "glossary_row_unreadable", "page": r["page"], "text": " | ".join(c)[:120]})
            continue
        if c[2] != scope_label:
            anomalies.append({"kind": "glossary_scope_mismatch", "acronym": c[0], "page": r["page"],
                              "banner": scope_label, "cell": c[2]})
        out.append({"id": "SOC:" + c[0], "kind": "society", "acronym": c[0], "name": c[1],
                    "scope": scope_code, "scope_label": scope_label, "usage": c[3], "page": r["page"]})
    return out


def parse_versions(pages, first, last) -> List[dict]:
    out = []
    for i, r in enumerate(_parse_simple_table(pages, ["Thème", "Ancienne", "Référence", "Statut"], first, last), 1):
        c = r["cols"]
        out.append({"id": "VER-%02d" % i, "kind": "version_rule", "theme": c[0], "old_reference": c[1],
                    "preferred_reference": c[2], "status": c[3],
                    "status_verified": c[3].strip().lower().startswith("vérifié"), "page": r["page"]})
    return out


def parse_metafields(pages, first, last) -> List[dict]:
    out = []
    for i, r in enumerate(_parse_simple_table(pages, ["Champ", "Contenu", "Exemple"], first, last), 1):
        c = r["cols"]
        out.append({"id": "META-%02d" % i, "kind": "metadata_field", "field": c[0], "content": c[1],
                    "example": c[2], "page": r["page"]})
    return out


def parse_transversal(pages, first, last) -> List[dict]:
    out = []
    for i, r in enumerate(_parse_simple_table(pages, ["Catégorie", "Source", "Usage"], first, last), 1):
        c = r["cols"]
        out.append({"id": "TRV-%02d" % i, "kind": "transversal_source", "category": c[0], "source": c[1],
                    "usage": c[2], "page": r["page"]})
    return out


# ------------------------------------------------------------------ notes (texte libre)
def _is_bullet(ln: List[Word]) -> bool:
    """Puce de liste (corps 6) ; le symbole ● de la légende (corps 5,5) fait partie du texte et reste conservé."""
    return ln[0].text == MARK_CLASSIC and 5.9 <= ln[0].size < 6.5


def text_items(words: List[Word], page: int, y0: float, y1: float, split_x: float = None) -> List[dict]:
    """Découpe une zone de texte en éléments (puces, paragraphes) sous leur intertitre."""
    items: List[dict] = []
    columns = [[w for w in words if y0 < w.top < y1]]
    if split_x is not None:
        columns = [[w for w in columns[0] if w.x0 < split_x], [w for w in columns[0] if w.x0 >= split_x]]
    for col in columns:
        heading, cur, prev_top = None, None, None
        for ln in cluster_lines(col, 3.2):
            top = ln[0].top
            body_words = [w for w in ln if not (w.text == MARK_CLASSIC and 5.9 <= w.size < 6.5)] if _is_bullet(ln) else ln
            if not body_words:
                continue
            size = max(w.size for w in body_words)
            if size >= 9.35 and not _is_bullet(ln):               # intertitre
                heading = words_text(body_words)
                cur = None
                prev_top = top
                continue
            new_item = _is_bullet(ln) or cur is None or (prev_top is not None and top - prev_top > 13.0)
            if new_item:
                cur = {"heading": heading, "kind": "bullet" if _is_bullet(ln) else "paragraph", "page": page,
                       "words": []}
                items.append(cur)
            cur["words"].extend(body_words)
            prev_top = top
    out = []
    for it in items:
        txt = clean_spaces(" ".join(w.text for w in it.pop("words")))
        if txt:
            it["text"] = txt
            out.append(it)
    return out


def parse_notes(pages: List[PageGeo], toc: dict) -> List[dict]:
    notes: List[dict] = []
    by_page = {p.number: p for p in pages}

    def add(items, page):
        h1 = words_text([w for w in by_page[page].words if w.size >= 18])
        for it in items:
            it["heading"] = it["heading"] or h1
            notes.append({"id": "NOTE-p%02d-%02d" % (page, len([n for n in notes if n["page"] == page]) + 1),
                          "kind": "note", **it})

    ann = {a["letter"]: a["page"] for a in toc["annexes"]}
    # page « Objet et mode d'emploi » : deux colonnes puis encadrés pleine largeur
    mode_page = next((p.number for p in pages if any(w.size >= 18 and w.text == "Objet" for w in p.words)), None)
    if mode_page:
        pg = by_page[mode_page]
        box = next((w for w in sorted(pg.words, key=lambda w: w.top) if abs(w.size - 9.4) < 0.05 and 44 < w.x0 < 48), None)
        cut = (box.top - 3.0) if box else FOOTER_Y_MIN
        add(text_items(pg.words, mode_page, HEADER_Y_MAX, cut, split_x=470.0), mode_page)
        add(text_items(pg.words, mode_page, cut, FOOTER_Y_MIN), mode_page)
    # annexes B et D : encadrés de texte
    for letter in ("B", "D"):
        if letter in ann:
            pg = by_page[ann[letter]]
            title_bottom = max((w.bottom for w in pg.words if w.size >= 18), default=HEADER_Y_MAX)
            add(text_items(pg.words, pg.number, title_bottom, FOOTER_Y_MIN), pg.number)
    # paragraphes d'introduction des annexes à tableau (A, C, E, F)
    for letter, tokens in (("A", ["Thème", "Ancienne", "Référence", "Statut"]), ("C", ["Champ", "Contenu", "Exemple"]),
                           ("E", ["Catégorie", "Source", "Usage"]), ("F", ["Acronyme", "Dénomination", "Portée", "Types"])):
        if letter in ann:
            pg = by_page[ann[letter]]
            hdr = (find_all_headers(pg, tokens) or [None])[0]
            if hdr:
                h1 = max((w.bottom for w in pg.words if w.size >= 18), default=HEADER_Y_MAX)
                its = text_items(pg.words, pg.number, h1, hdr["top"] - 4.0)
                for it in its:
                    it["heading"] = it["heading"] or "Annexe %s" % letter
                add(its, pg.number)
    return notes


# ------------------------------------------------------------------ orchestration
def parse_pdf(pdf_path: str) -> dict:
    pages = load_geometry(pdf_path)
    anomalies: List[dict] = []
    cover = parse_cover(pages[0])
    toc = parse_toc(pages[1:3])
    ann = {a["letter"]: a["page"] for a in toc["annexes"]}
    letters = sorted(ann)
    n_pages = len(pages)

    def span(letter):
        i = letters.index(letter)
        nxt = ann[letters[i + 1]] - 1 if i + 1 < len(letters) else n_pages
        return ann[letter], nxt

    first_path_page = min(p["page"] for p in toc["parts"])
    path = parse_pathology_pages([p for p in pages if first_path_page <= p.number < ann["A"]], anomalies)
    societies = parse_glossary(pages, *span("F"), anomalies)
    versions = parse_versions(pages, *span("A"))
    metafields = parse_metafields(pages, *span("C"))
    transversal = parse_transversal(pages, *span("E"))
    notes = parse_notes(pages, toc)

    # déclarations chiffrées du document (légende page « Objet », glossaire)
    declared = dict(toc["declared"])
    mode_text = " ".join(n["text"] for n in notes)
    for k in (1, 2, 3):
        m = re.search(r"P%d\s+.*?\((\d+) entrées\)" % k, mode_text)
        if m:
            declared["priority_P%d" % k] = int(m.group(1))
    m = re.search(r"vérifiée lors de la rédaction \(octobre 2026\) : (\d+) documents", mode_text)
    if m:
        declared["verified_documents"] = int(m.group(1))
    gl_first, gl_last = span("F")
    gl_txt = " ".join(n["text"] for n in notes if n["page"] == gl_first)
    m = re.search(r"(\d+) sociétés et organismes cités", gl_txt)
    if m:
        declared["societies"] = int(m.group(1))
    declared["cover_pathologies"] = cover["declared_pathologies"]
    declared["cover_societies"] = cover["declared_societies"]

    return {
        "parser_version": PARSER_VERSION,
        "source": {"file": pdf_path.split("/")[-1], "sha256": sha256_file(pdf_path), "pages": n_pages},
        "cover": cover,
        "toc": toc,
        "parts": path["parts"],
        "section_banners": path["banners"],
        "pathologies": path["entries"],
        "societies": societies,
        "versions": versions,
        "metafields": metafields,
        "transversal": transversal,
        "notes": notes,
        "declared": declared,
        "anomalies": anomalies,
        "blank_pages": [p.number for p in pages if not _body(p.words)],
    }
