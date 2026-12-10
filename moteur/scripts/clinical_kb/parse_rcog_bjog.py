"""Extract the graded recommendations of an RCOG Green-top Guideline reprinted in BJOG (2016-2018 layout), using page geometry.

Usage: python -P -E parse_rcog_bjog.py <gtg_pdf> <out_json>      (pdfplumber in the user site-packages)

Adapted from parse_rcog_gtg.py (rcog.org.uk layout) for the BJOG e-pages reprints (GTG 27a 2018, GTG 48 2016):
- recommendation text in a bold Adobe-converted font (names ending in '.B' / '.BI');
- grade printed in the right margin, beside the FIRST line of the recommendation: a letter A-D in a bold font of 14-15 pt,
  or a tick (good practice point) coded as 'P' in AdvTT00303875 (GTG 27a) or as Wingdings2 (cid:2) (GTG 48); both ticks
  were checked on rendered pages (04/12/2026);
- the Wiley download watermark printed vertically at x > 560 pt is dropped before any processing (never copied);
- running footers 'RCOG Green-top Guideline No. ... eN of eM' and the 'RCOG Green-top Guidelines' header are dropped.
Text is copied from the PDF characters; nothing is rewritten.
"""
import json, re, sys
from collections import Counter
import pdfplumber

pdf_path, out_path = sys.argv[1:3]
NUMBERED = re.compile(r"^(\d{1,2}(?:\.\d{1,2})*)\.?\s+[A-Z]")
GRADES = {"A", "B", "C", "D"}


def font_of(c):
    return c["fontname"].split("+")[-1]


def fam(f):
    """font family without the italic/roman variant (an italic title inside a bold recommendation)"""
    return f.replace("Italic", "").replace("Roman", "").strip("-")


def is_bold(f):
    return "Bold" in f or f.endswith(".B") or f.endswith(".BI")


def build_lines(page):
    chars = [c for c in page.chars if c["text"] != "" and c["x0"] < 560]  # x > 560: Wiley download watermark
    # rows: normal-size characters whose tops differ by <= 2.5 pt (symbol fonts sit slightly off the baseline)
    normal = []
    for t in sorted(c["top"] for c in chars if c["size"] >= 8.5):
        if not normal or t - normal[-1][-1] > 2.5:
            normal.append([t])
        else:
            normal[-1].append(t)
    keys = [round(g[0]) for g in normal]
    rows = {}
    for c in chars:
        tol = 2.5 if c["size"] >= 8.5 else 6  # superscript / subscript: attach to the nearest normal row within 6 pt
        near = [k for k, g in zip(keys, normal) if g[0] - tol <= c["top"] <= g[-1] + tol]
        t = min(near, key=lambda k: abs(k - c["top"])) if near else round(c["top"])
        rows.setdefault(t, []).append(c)
    lines = []
    for top in sorted(rows):
        cs = sorted(rows[top], key=lambda c: c["x0"])
        # split off the right-margin segment (grade mark, 'Evidence level' note) after a horizontal gap
        cut, last = len(cs), None
        for i in range(len(cs)):
            if not cs[i]["text"].strip():
                continue
            # only mark-like glyphs (grade letter >= 12.5 pt, tick fonts) or the 9 pt 'Evidence level' notes start the margin
            # segment: the last word of a justified line may also stand after a wide gap (GTG 48 p. 15, 'methods of')
            if last is not None and cs[i]["x0"] > 488 and cs[i]["x0"] - last["x1"] > 4 and \
                    (cs[i]["size"] >= 12.5 or cs[i]["size"] < 9.5 or font_of(cs[i]) in ("Wingdings2", "AdvTT00303875")):
                cut = i
                break
            last = cs[i]
        if cs and cs[0]["x0"] > 488:
            cut = 0
        main, side = cs[:cut], cs[cut:]
        text, prev = "", None
        for c in main:
            if prev is not None and c["x0"] - prev["x1"] > 0.12 * min(c["size"], prev["size"]) and not text.endswith(" ") \
                    and not (c["size"] < 8.5 and prev["size"] >= 8.5):
                text += " "
            text += c["text"]
            prev = c
        text = " ".join(text.split())
        vis = [c for c in main if c["text"].strip() and c["size"] >= 8.5] or [c for c in main if c["text"].strip()]
        f = Counter(font_of(c) for c in vis).most_common(1)
        s = Counter(round(c["size"], 1) for c in vis).most_common(1)
        sv = [c for c in side if c["text"].strip()]
        stext = "".join(c["text"] for c in sv).strip()
        mark = None
        if sv and len(sv) == 1 and ((font_of(sv[0]) == "Wingdings2" and stext == "(cid:2)") or
                                    (font_of(sv[0]) == "AdvTT00303875" and stext == "P")):
            mark = "GPP"
        elif stext in GRADES and all(is_bold(font_of(c)) and c["size"] >= 12.5 for c in sv):
            mark = stext
        lines.append({"top": top, "bottom": max((c["bottom"] for c in cs), default=top), "font": f[0][0] if f else "",
                      "size": s[0][0] if s else 0, "text": text, "side": stext, "mark": mark,
                      "mark_span": (min(c["top"] for c in sv), max(c["bottom"] for c in sv)) if mark else None})
    return lines


def is_furniture(t):
    return (not t or re.match(r"^(RCOG|RCOG/\w+) Green-top Guideline No", t) or t.startswith("©") or t == "RCOG Green-top Guidelines" or
            t.startswith("DOI: 10.1111/") or t == "ª" or
            re.fullmatch(r"\d+\s*of\s*\d+", t) or re.fullmatch(r"\d{1,3}", t))


pdf = pdfplumber.open(pdf_path)
recs, issues = [], []
question = section = None
for pno, page in enumerate(pdf.pages, 1):
    L = build_lines(page)
    marks = [(ln["mark_span"], ln["mark"]) for ln in L if ln["mark"]]
    body = [ln for ln in L if ln["text"] and not is_furniture(ln["text"])]
    blocks = []
    for ln in body:
        b = is_bold(ln["font"])
        prev = blocks[-1]["lines"][-1] if blocks else None
        if blocks and blocks[-1]["bold"] == b and ln["top"] - prev["top"] <= 17 \
                and abs(ln["size"] - prev["size"]) < 1.5 \
                and (not b or fam(ln["font"]) == fam(prev["font"]) or re.fullmatch(r"\[(New|Updated|Amended) \d{4}\]", ln["text"])) \
                and not (b and NUMBERED.match(ln["text"]) and re.search(r"[.?\d]$", prev["text"])):
            blocks[-1]["lines"].append(ln)
        else:
            blocks.append({"bold": b, "lines": [ln]})
    # each grade mark belongs to the nearest bold block (distance 0 when the mark overlaps it; at most 14 pt away)
    for bl in blocks:
        bl["marks"] = []
    bolds = [bl for bl in blocks if bl["bold"]]
    for (mt, mb), g in marks:
        best, bd = None, 1e9
        for bl in bolds:
            t, b = bl["lines"][0]["top"], max(x["bottom"] for x in bl["lines"])
            d = max(0, t - mb, mt - b)
            if d < bd:
                best, bd = bl, d
        if best is not None and bd <= 14:
            best["marks"].append(((mt + mb) / 2, g))
        else:
            issues.append({"page": pno, "issue": "grade mark without recommendation", "text": f"{g} at {mt:.0f}"})
    # a block with two marks next to a bold block without any (marks centred between two one-line recommendations):
    # give the mark that lies nearer that neighbour to it
    for k, bl in enumerate(bolds):
        while len(bl["marks"]) > 1:
            moved = False
            for nb in (bolds[k - 1] if k else None, bolds[k + 1] if k + 1 < len(bolds) else None):
                if nb is None or nb["marks"]:
                    continue
                t, b = nb["lines"][0]["top"], max(x["bottom"] for x in nb["lines"])
                m = min(bl["marks"], key=lambda mg: max(0, t - mg[0], mg[0] - b))
                if max(0, t - m[0], m[0] - b) <= 14:
                    bl["marks"].remove(m); nb["marks"].append(m); moved = True
                    break
            if not moved:
                break
    for bi, bl in enumerate(blocks):
        ls = bl["lines"]
        top, bottom = ls[0]["top"], max(x["bottom"] for x in ls)
        text = " ".join(x["text"] for x in ls)
        if not bl["bold"]:
            f = ls[0]["font"]
            if text.endswith("?") and len(ls) <= 4:
                question = text
            elif "Italic" in f and len(ls) <= 2 and len(text) < 110 and not text.endswith("."):
                section, question = text, None
            elif len(ls) == 1 and len(text) < 70 and not text.endswith((".", ",", ";", ":")) and ls[0]["size"] >= 10.5:
                question = (question.split(" — ")[0] + " — " + text) if question else text
            continue
        inside = bl["marks"]
        if not inside and recs and recs[-1]["page"] == pno - 1 and not any(x["bold"] for x in blocks[:bi]) \
                and not NUMBERED.match(text) and not re.search(r"[.)\]][\d,–-]*$", recs[-1]["text"].rstrip()):
            recs[-1]["text"] += " " + text  # recommendation continued from the previous page
            recs[-1]["continued_on"] = pno
            continue
        if not inside:
            if ls[0]["size"] < 10.5:  # bold 9-10 pt = table header or caption (GTG 48 Table 1), not a heading
                issues.append({"page": pno, "issue": "bold block without grade", "text": text[:160]})
            elif NUMBERED.match(text) and len(ls) <= 3:
                section, question = text, None
            elif len(ls) <= 2 and len(text) < 110 and not text.endswith("."):
                section, question = text, None
            else:
                issues.append({"page": pno, "issue": "bold block without grade", "text": text[:160]})
            continue
        if len(inside) > 1:  # several recommendations printed without a visible gap: split at the line nearest each mark
            starts = []
            for m, g in inside:
                # a mark is centred on its recommendation; the recommendation starts at the first line after the
                # previous recommendation, so assign lines to the nearest mark centre
                starts.append((m, g))
            groups = {i: [] for i in range(len(starts))}
            for x in ls:
                mid = (x["top"] + x["bottom"]) / 2
                groups[min(range(len(starts)), key=lambda i: abs(starts[i][0] - mid))].append(x)
            issues.append({"page": pno, "issue": f"block split into {len(starts)} recommendations", "text": text[:160]})
            parts = [(starts[i][1], groups[i]) for i in range(len(starts)) if groups[i]]
        else:
            parts = [(inside[0][1], ls)]
        for g, gl in parts:
            recs.append({"grade": g, "page": pno, "section": section, "question": question,
                         "text": " ".join(x["text"] for x in gl)})

out, idx = [], {}
for r in recs:
    t = re.sub(r"(\w)- (\w)", r"\1-\2", r["text"])
    t = re.sub(r"\s+", " ", t).strip()
    key = (re.sub(r"[^a-z0-9]", "", t.lower()), re.sub(r"[^a-z0-9]", "", (r["question"] or r["section"] or "").lower()))  # same text in two sections = two recommendations
    if key in idx:
        o = out[idx[key]]
        if r["page"] not in o["pages"]:
            o["pages"].append(r["page"])
        if o["grade"] != r["grade"]:
            issues.append({"page": r["page"], "issue": f"same text, grade {o['grade']} vs {r['grade']}", "text": t[:160]})
        continue
    idx[key] = len(out)
    out.append({"grade": r["grade"], "pages": [r["page"]], "section": r["section"], "question": r["question"], "text": t})
json.dump({"pages": len(pdf.pages), "recommendations": out, "issues": issues}, open(out_path, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(out), "recs", dict(Counter(r["grade"] for r in out)), "| no question:", sum(1 for r in out if not r["question"]),
      "| issues:", Counter(i["issue"].split(" into")[0] for i in issues).most_common())
