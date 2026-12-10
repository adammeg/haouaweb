"""Text of a two-column Elsevier article (Gynécologie Obstétrique Fertilité & Sénologie) with the accents re-attached.

Usage: python -P -E pdf_text_gofs.py <pdf> <out_txt>      (pdfplumber in the user site-packages)

In these PDFs the accents are separate spacing glyphs (´ ` ˆ ¨ ¸) drawn over the letter, so text extractors give
'me ´nopause'. Here each accent glyph is merged with the letter it overlaps horizontally on the same line (Unicode
composition), then the page is read column by column (left half, then right half, full-width lines first).
The output keeps one line per printed line and '\f' between pages. Nothing else is changed.
"""
import re, sys, unicodedata
import pdfplumber

pdf_path, out_path = sys.argv[1:3]
KEEP_TABLES = "--keep-tables" in sys.argv  # verification text: keep the content of ruled boxes (WHO recommendation boxes)
# glyphs of symbol fonts, read on the rendered pages (see SYMBOL_CHECK in the extraction report); unknown ones are
# written ⟦font:glyph⟧ so that they are never silently mistaken for letters
# (read 2026-11-19 on two rendered occurrences each, in mfiu2024, examenpelvien2023 and menopause2021)
SYMBOL = {"AdvP7DA6": {"m": "µ"}, "AdvPA265": {"b": "▪"}, "AdvPi1": {"8": "°"}, "AdvPi2": {"*": "○"}, "AdvPi3": {"1": "®"},
          "AdvP4C4E74": {"(cid:2)": "©", "(cid:3)": "•", "(cid:4)": "≥", "(cid:5)": "−", "(cid:6)": "≤", "(cid:7)": "±"}}
COMB = {"´": "́", "`": "̀", "ˆ": "̂", "¨": "̈", "¸": "̧", "˜": "̃", "˚": "̊"}


def page_lines(chars, width):
    letters = [c for c in chars if c["text"] not in COMB]
    accents = [c for c in chars if c["text"] in COMB]
    extra, right = {}, {}
    for a in accents:
        mid = (a["x0"] + a["x1"]) / 2
        cand = [c for c in letters if c["x0"] - 1 <= mid <= c["x1"] + 1 and -4 <= c["top"] - a["top"] <= 8 and c["text"].isalpha()]
        if cand:
            base = min(cand, key=lambda c: abs((c["x0"] + c["x1"]) / 2 - mid) + abs(c["top"] - a["top"]) * 0.1)
            extra.setdefault(id(base), "")
            extra[id(base)] += COMB[a["text"]]
            right[id(base)] = max(right.get(id(base), base["x1"]), a["x1"])  # spacing accent: the next letter starts after it
        else:
            letters.append(a)  # isolated accent (rare): keep it as printed
    rows = []
    spaces = [c for c in letters if c["text"] == " "]
    glyphs = [c for c in letters if c["text"] != " "]
    # rows are made from the glyphs of normal size first (symbol glyphs and spaces may sit slightly off the baseline)
    glyphs.sort(key=lambda c: (-(c["size"] >= 6), round(c["top"]), c["x0"]))
    for c in glyphs:
        near = [r for r in rows if abs(r[0] - c["top"]) <= 2.5 or (c["size"] < 0.8 * r[2] and abs(r[0] - c["top"]) <= 5)]
        if near:
            min(near, key=lambda r: abs(r[0] - c["top"]))[1].append(c)
        else:
            rows.append([c["top"], [c], c["size"]])
    for c in spaces:
        # tiny space glyphs (size < 4) sit on the baseline, about 6 pt below the top of their line
        expected = 0 if c["size"] >= 4 else 6.2
        near = [r for r in rows if min(x["x0"] for x in r[1]) - 2 <= c["x0"] <= max(x["x1"] for x in r[1]) + 2
                and -3 <= c["top"] - r[0] <= 9]
        if near:
            best = min(near, key=lambda r: abs(c["top"] - r[0] - expected))
            if abs(c["top"] - best[0] - expected) <= 2.5:
                best[1].append(c)
    out = []
    for top, cs, _ in sorted(rows, key=lambda r: r[0]):
        cs.sort(key=lambda c: c["x0"])
        txt, prev, pending = "", None, False
        for c in cs:
            if c["text"] == " ":  # explicit space glyph: kept only if the next glyph is visibly apart (see below)
                pending = True
                continue
            gap = c["x0"] - right.get(id(prev), prev["x1"]) if prev is not None else 0
            if prev is not None and not txt.endswith(" ") and (gap > 0.12 * min(c["size"], prev["size"]) or (pending and gap > 0.05 * c["size"])):
                txt += " "
            pending = False
            f = c["fontname"].split("+")[-1]
            t = SYMBOL.get(f, {}).get(c["text"], c["text"]) if f in SYMBOL else c["text"]
            if f in SYMBOL and c["text"] not in SYMBOL[f]:
                t = "⟦%s:%s⟧" % (f, c["text"])
            t += extra.get(id(c), "")
            txt += t
            prev = c
        out.append((top, cs[0]["x0"], cs[-1]["x1"], unicodedata.normalize("NFC", " ".join(txt.split()))))
    return [o for o in out if o[3]]


pdf = pdfplumber.open(pdf_path)
pages, tables = [], []
WATERMARK = re.compile(r"Document t[ée]l[ée]charg[ée]|Tous droits r[ée]serv[ée]s")


def crosses(row, mid):
    """a printed line runs across the gutter: a character straddles the middle, or the gap at the middle is small"""
    row = sorted((c for c in row if c["text"] != " "), key=lambda c: c["x0"])
    if any(c["x0"] < mid < c["x1"] for c in row):
        return True
    lft = [c for c in row if c["x1"] <= mid]
    rgt = [c for c in row if c["x0"] >= mid]
    return bool(lft and rgt and rgt[0]["x0"] - lft[-1]["x1"] < 6)


for pno, page in enumerate(pdf.pages, 1):
    w = page.width
    mid = w / 2
    chars = [c for c in page.chars if c["text"].strip() or c["text"] == " "]
    # tables (ruled): excluded from the running text, with their caption just above; listed apart
    boxes = []
    for t in ([] if KEEP_TABLES else page.find_tables()):
        x0, top, x1, bottom = t.bbox
        if (x1 - x0) * (bottom - top) < 4000:
            continue
        cap = [c for c in chars if x0 - 5 <= c["x0"] <= x1 and top - 34 <= c["top"] < top]
        boxes.append((x0 - 2, top - 34 if cap else top - 2, x1 + 2, bottom + 2))
        tables.append({"page": pno, "bbox": [round(v) for v in t.bbox],
                       "caption": "".join(c["text"] for c in sorted(cap, key=lambda c: (round(c["top"]), c["x0"])))[:200]})
    chars = [c for c in chars if not any(b[0] <= c["x0"] <= b[2] and b[1] <= c["top"] <= b[3] for b in boxes)]
    # rows of the page (by top), full-width rows split the page into bands read left column then right column
    rows = {}
    for c in chars:
        if c["text"] != " " or True:
            rows.setdefault(round(c["top"] / 2.5), []).append(c)
    full_keys = sorted(k for k, r in rows.items() if crosses(r, mid))
    n_rows = len(rows)
    if n_rows and len(full_keys) > 0.5 * n_rows:  # single-column page
        pages.append("\n".join(l[3] for l in page_lines(chars, w)))
        continue
    out, band = [], []
    def flush_band():
        if band:
            out.extend(l[3] for l in page_lines([c for c in band if c["x0"] < mid], w))
            out.extend(l[3] for l in page_lines([c for c in band if c["x0"] >= mid], w))
    for k in sorted(rows):
        if k in full_keys:
            flush_band(); band = []
            out.extend(l[3] for l in page_lines(rows[k], w))
        else:
            band.extend(rows[k])
    flush_band()
    pages.append("\n".join(out))
pages = ["\n".join(l for l in p.splitlines() if not WATERMARK.search(l)) for p in pages]
open(out_path, "w", encoding="utf-8").write("\f".join(pages))
import json
json.dump(tables, open(out_path + ".tables.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(pages), "pages,", len(tables), "tableaux exclus du texte courant")
