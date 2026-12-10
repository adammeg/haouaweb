"""ESHRE guideline 'Routine psychosocial care in infertility and medically assisted reproduction - A guide for fertility
staff' (March 2015, eshre.eu PDF): parse the 'LIST OF ALL RECOMMENDATIONS' (from its page to the page before
'CONCLUSIONS AND CONSIDERATIONS') into JSON.

Usage: python -P -E parse_eshre_psy2015.py <pdf> <out.json>

Layout (font size and x position, read with pdfplumber): 16 pt = chapter; 12 pt upper case = clinical question;
12 pt mixed case = sub-heading; 11 pt at x≈95.6 = statement or stem; SymbolMT '•' at x≈113.6 = bullet, its text and
continuation lines at x≈131.6; Calibri-Italic 10 pt = footnote. Each statement ends with its grade in brackets:
(A) (B) (C) (D) (GPP). A statement line without grade that is followed by a bullet is the stem of the bullets
('Fertility staff should be aware that patients value'); each bullet record keeps its stem.
"""
import json, re, sys
import pdfplumber

pdf_path, out = sys.argv[1:3]
pdf = pdfplumber.open(pdf_path)
GR = re.compile(r"\((A|B|C|D|GPP)\)\.?\s*$")


def lines_of(page):
    L = {}
    for w in page.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5):
        L.setdefault(round(w["top"]), []).append(w)
    merged = []
    for y in sorted(L):  # the bullet glyph sits ~1 pt above its text
        if merged and y - merged[-1][0] <= 2:
            merged[-1][1].extend(L[y])
        else:
            merged.append([y, list(L[y])])
    for y, ws in merged:
        ws.sort(key=lambda w: w["x0"])
        yield y, ws


start = next(i for i, p in enumerate(pdf.pages) if i > 5 and "LIST OF ALL RECOMMENDATIONS" in (p.extract_text() or ""))
end = next(i for i, p in enumerate(pdf.pages) if i > start and (p.extract_text() or "").lstrip().startswith("CONCLUSIONS AND CONSIDERATIONS"))
rows, notes = [], []
chap, quest, group, sub, stem, cur, stop, last_head = None, None, None, None, None, None, False, None
for pi in range(start, end):
    if stop:
        break
    page = pdf.pages[pi]
    for y, ws in lines_of(page):
        if y > 780:
            continue  # page number
        txt = " ".join(w["text"] for w in ws)
        f, size, x = ws[0]["fontname"], round(ws[0]["size"]), ws[0]["x0"]
        if "Italic" in f:
            notes.append({"page": pi + 1, "text": txt})
            continue
        if size >= 14:
            if "LIST OF ALL" not in txt and not txt.startswith("II."):
                chap, quest, group, sub, stem = txt, None, None, None, None
            continue
        if size == 12:
            if cur is not None:
                raise SystemExit(f"p{pi + 1}: énoncé sans grade avant un titre : {cur['text'][:80]!r}")
            if txt.startswith("Reference"):
                stop = True
                break
            if txt.upper() == txt and x < 92:
                quest = (quest + " " + txt) if (quest and last_head == "q") else txt
                last_head, group, sub, stem = "q", None, None, None
            elif txt.upper() == txt:
                group, sub, stem, last_head = txt, None, None, "g"  # GENERAL RECOMMENDATION, UNSUCCESSFUL TREATMENT, PREGNANCY AFTER TREATMENT
            else:
                if group == "GENERAL RECOMMENDATION":
                    group = None  # sibling of the following sub-headings, not their parent
                sub, stem, last_head = txt, None, "s"
            continue
        if txt in ("o", "-", "–") and x > 140:
            continue  # sub-bullet marker (CourierNew 'o'), drawn a few points below its line: the sub-item text stays in the bullet
        if txt == "-" and x < 105 and cur is None:
            # source legend: '- indicates the absence of recommendations for this aspect of psychosocial care'
            notes.append({"page": pi + 1, "text": "-", "no_recommendation_for": " / ".join(x_ for x_ in (chap, quest, group, sub) if x_)})
            continue
        last_head = None
        bullet = ws[0]["text"] == "•" or txt.startswith("•")
        if bullet:
            if cur is not None and cur["kind"] == "statement":
                stem, cur = cur["text"], None  # a statement without grade followed by bullets is their stem
            elif cur is not None:
                raise SystemExit(f"p{pi + 1}: puce sans grade : {cur['text'][:80]!r}")
            t = txt.lstrip("•").strip()
            cur = {"stem": stem, "text": t, "pieces": [{"page": pi + 1, "text": t}], "kind": "bullet"}
        elif cur is not None and (cur["kind"] == "bullet" and x > 125 or cur["kind"] == "statement" and x < 105):
            cur["text"] += " " + txt
            cur["pieces"].append({"page": pi + 1, "text": txt})
        elif x < 105:
            if cur is not None:
                raise SystemExit(f"p{pi + 1}: énoncé sans grade : {cur['text'][:80]!r}")
            stem = None
            cur = {"stem": None, "text": txt, "pieces": [{"page": pi + 1, "text": txt}], "kind": "statement"}
        else:
            raise SystemExit(f"p{pi + 1}: ligne inattendue {txt!r} x={x}")
        m = GR.search(cur["text"])
        if m:
            cur["grade"] = m.group(1)
            cur["text"] = cur["text"][:m.start()].rstrip()
            cur.update(chapter=chap, question=quest, group=group, sub=sub, page=cur["pieces"][0]["page"], page_last=pi + 1)
            rows.append(cur)
            cur = None
if cur is not None:
    raise SystemExit(f"énoncé final sans grade : {cur['text'][:80]!r}")
json.dump({"pages": [start + 1, end], "rows": rows, "notes": notes}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pages", start + 1, "-", end, "rows", len(rows))
