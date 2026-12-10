"""ESHRE Recurrent Pregnancy Loss guideline, update 2022 (full web version, eshre.eu, January 2023 v2): parse the
'List of all recommendations' table (landscape, ruled rows) into JSON.

Usage: python -P -E parse_eshre_rpl_full.py <pdf> <out.json>

Columns (x ranges read on the header row, page 8): Chapter | Nr | Recommendation | Strength | Quality of evidence |
Justification | Remarks. A table row is a band between two horizontal rules spanning the Recommendation column.
Justification and Remarks cells may span several rows (their own rules): each row receives the text of the
justification/remarks band(s) it overlaps. Grey header bands (full-width part titles) give the section.
A band at the top of a page without number and grade continues the last row of the previous page.
Quality of evidence: count of ⊕ (SymbolMT 0xF0C5) and of empty boxes (Wingdings2 0xF0A1), as printed.
"""
import json, re, sys
import pdfplumber

pdf_path, out = sys.argv[1:3]
pdf = pdfplumber.open(pdf_path)
COLS = {"chap": (72, 105.8), "nr": (106, 132.6), "rec": (132.6, 406), "strength": (406, 457.4), "quality": (457.4, 500.3),
        "just": (500.3, 703), "rem": (703, 771)}
PLUS, EMPTY = "", ""


def cell_text(page, x0, x1, top, bottom):
    c = page.crop((x0, top, x1, bottom), strict=False)
    t = c.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
    # a line ending with '-' is a compound word split at the line end (colony-/stimulating, HLA-/DQB1): rejoined without space
    t = re.sub(r"(\w-)\n(?=\S)", r"\1", t)
    return " ".join(t.split())


def hrules(page, x0, x1):
    ys = sorted({round(l["top"], 1) for l in page.lines if abs(l["top"] - l["bottom"]) < 1 and l["x0"] <= x0 + 1 and l["x1"] >= x1 - 1})
    out_ = []
    for y in ys:
        if not out_ or y - out_[-1] > 2:
            out_.append(y)
    return out_


def is_list_page(page):
    return len(hrules(page, 133, 405)) >= 2 and any(abs(l["x0"] - 132.4) < 1.5 and abs(l["x0"] - l["x1"]) < 1 for l in page.lines)


rows, section, pages = [], None, []
start = next(i for i, p in enumerate(pdf.pages) if "List of all recommendations" in (p.extract_text() or ""))
for pi in range(start, len(pdf.pages)):
    page = pdf.pages[pi]
    if not is_list_page(page):
        break
    pages.append(pi + 1)
    HR = [(r["top"], r["bottom"]) for r in page.rects if r["x0"] < 120 and r["x1"] > 700 and r["bottom"] - r["top"] > 20 and r.get("fill")]
    R = sorted(set(hrules(page, 133, 405)) | {round(y, 1) for t, bt in HR for y in (t, bt)})
    # merged justification/remarks cells sometimes lack their own top or bottom rule: the table's first and last rules close them
    J = sorted(set(hrules(page, 501, 702)) | {round(y, 1) for t, bt in HR for y in (t, bt)} | {R[0], R[-1]})
    M = sorted(set(hrules(page, 704, 769)) | {round(y, 1) for t, bt in HR for y in (t, bt)} | {R[0], R[-1]})
    for k, (a, b) in enumerate(zip(R, R[1:])):
        if b - a < 4:
            continue
        cells = {n: cell_text(page, x0, x1, a, b) for n, (x0, x1) in COLS.items() if n not in ("just", "rem")}
        wide = cell_text(page, 72, 771, a, b)
        qchars = [ch["text"] for ch in page.chars if COLS["quality"][0] <= ch["x0"] < COLS["quality"][1] and a <= ch["top"] < b]
        q = (qchars.count(PLUS), qchars.count(EMPTY))
        # header band: grey filled rectangle spanning the table width (part title)
        if any(t - 1 <= a and b <= bt + 1 for t, bt in HR):
            section = wide
            continue
        if "Recommendation" in cells["rec"] and "Strength" in cells["strength"]:
            continue  # column header
        if not wide:
            continue
        just = " ".join(cell_text(page, 500.3, 703, ja, jb) for ja, jb in zip(J, J[1:]) if min(b, jb) - max(a, ja) > 3)
        rem = " ".join(cell_text(page, 703, 771, ma, mb) for ma, mb in zip(M, M[1:]) if min(b, mb) - max(a, ma) > 3)
        cont = k == 0 and not cells["nr"] and not cells["strength"] and not cells["chap"] and rows and rows[-1]["page_last"] == pi
        if cont:
            r = rows[-1]
            r["text"] = (r["text"] + " " + cells["rec"]).strip()
            r["text_lines"].append({"page": pi + 1, "text": cells["rec"]})
            r["page_last"] = pi + 1
            if just and just not in r["justification"]:
                r["justification"] = (r["justification"] + " " + just).strip()
            continue
        if k == 0 and just and just[0].islower() and rows and rows[-1]["page_last"] == pi and rows[-1]["justification"]:
            # justification cell split by the page break: its first part sits on the previous page
            rows[-1]["justification"] += " " + just
            just = rows[-1]["justification"]
        rows.append({"chapter": cells["chap"], "nr": cells["nr"], "text": cells["rec"], "strength": cells["strength"],
                     "quality_plus": q[0], "quality_empty": q[1], "quality_cell_other": cells["quality"].replace(PLUS, "").replace(EMPTY, "").strip(),
                     "justification": just, "remarks": rem, "section": section, "page": pi + 1, "page_last": pi + 1,
                     "text_lines": [{"page": pi + 1, "text": cells["rec"]}], "band": [a, b]})
json.dump({"pages": pages, "rows": rows}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pages", pages, "rows", len(rows), "numbered", sum(1 for r in rows if r["nr"]))
