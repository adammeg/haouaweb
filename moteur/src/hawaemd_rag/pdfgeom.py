# -*- coding: utf-8 -*-
"""Extraction géométrique d'un PDF (mots, tailles, filets horizontaux) via pdfplumber."""
from dataclasses import dataclass, field
from typing import List, Optional

from .textnorm import clean_spaces


@dataclass
class Word:
    text: str
    x0: float
    x1: float
    top: float
    bottom: float
    size: float

    @property
    def cy(self) -> float:
        return (self.top + self.bottom) / 2.0


@dataclass
class HLine:
    y: float
    width: float
    x0: float
    x1: float


@dataclass
class PageGeo:
    number: int
    width: float
    height: float
    words: List[Word] = field(default_factory=list)
    hlines: List[HLine] = field(default_factory=list)


def load_geometry(pdf_path: str) -> List[PageGeo]:
    import pdfplumber  # dépendance d'ingestion uniquement
    pages: List[PageGeo] = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, pg in enumerate(pdf.pages, start=1):
            words = []
            for w in pg.extract_words(extra_attrs=["size"], keep_blank_chars=False, use_text_flow=False):
                t = clean_spaces(w["text"])
                if t:
                    words.append(Word(t, w["x0"], w["x1"], w["top"], w["bottom"], round(w["size"], 1)))
            hl = []
            for l in pg.lines:
                if abs(l["x1"] - l["x0"]) > 50 and abs(l["bottom"] - l["top"]) < 1.0:
                    hl.append(HLine((l["top"] + l["bottom"]) / 2.0, round(l["linewidth"], 2), l["x0"], l["x1"]))
            pages.append(PageGeo(i, float(pg.width), float(pg.height), words, hl))
    return pages


def cluster_lines(words: List[Word], tol: float = 3.0) -> List[List[Word]]:
    """Regroupe les mots en lignes visuelles (ancrage sur le haut du premier mot du groupe)."""
    ws = sorted(words, key=lambda w: (w.top, w.x0))
    lines: List[List[Word]] = []
    anchors: List[float] = []
    for w in ws:
        if lines and abs(w.top - anchors[-1]) <= tol:
            lines[-1].append(w)
        else:
            lines.append([w])
            anchors.append(w.top)
    for ln in lines:
        ln.sort(key=lambda w: w.x0)
    return lines


def words_text(words: List[Word], tol: float = 3.0) -> str:
    return clean_spaces(" ".join(w.text for ln in cluster_lines(words, tol) for w in ln))


def find_header(page: PageGeo, tokens: List[str]) -> Optional[dict]:
    """Repère la ligne d'en-tête d'un tableau à partir de ses premiers mots (ordre croissant en x)."""
    return (find_all_headers(page, tokens) or [None])[0]


def find_all_headers(page: PageGeo, tokens: List[str]) -> List[dict]:
    out = []
    for ln in cluster_lines(page.words, 3.0):
        xs = []
        for tok in tokens:
            hit = next((w for w in ln if w.text == tok and (not xs or w.x0 > xs[-1] + 5)), None)
            if hit is None:
                break
            xs.append(hit.x0)
        if len(xs) == len(tokens):
            top = min(w.top for w in ln)
            under = [l.y for l in page.hlines if 0.7 <= l.width <= 0.9 and top < l.y < top + 25]
            out.append({"top": top, "xs": xs, "underline": min(under) if under else top + 12})
    return out


def row_bands(page: PageGeo, underline: float, limit: float) -> List[tuple]:
    """Bandes verticales (y_haut, y_bas) des lignes d'un tableau, délimitées par les filets fins."""
    ys = sorted({round(l.y, 1) for l in page.hlines if 0.2 <= l.width <= 0.3 and underline - 0.5 <= l.y <= limit})
    bounds = [underline]
    for y in ys:
        if y > bounds[-1] + 1.0:
            bounds.append(y)
    return list(zip(bounds[:-1], bounds[1:]))


def split_columns(words: List[Word], xs: List[float], pad: float = 3.0) -> List[List[Word]]:
    """Affecte chaque mot à une colonne selon les positions x0 des titres de colonnes."""
    cols: List[List[Word]] = [[] for _ in xs]
    for w in words:
        idx = 0
        for i, x in enumerate(xs):
            if w.x0 >= x - pad:
                idx = i
        cols[idx].append(w)
    return cols
