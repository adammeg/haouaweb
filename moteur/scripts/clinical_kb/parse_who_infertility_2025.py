"""Parse 'Table 1. Summary of recommendations and key guidance' of the WHO Guideline for the
prevention, diagnosis and treatment of infertility (2025).

Usage:
  python -I parse_who_infertility_2025.py <layout_txt> <raw_txt> <first_pdf_page> <last_pdf_page> <out_json>

  layout_txt : pdftotext -enc UTF-8 -layout full.pdf   (two-column table: topic label | statement)
  raw_txt    : pdftotext -enc UTF-8 -raw full.pdf      (used to locate each statement in the chapters)

WHO statements are not numbered. Each one ends with its grading in brackets:
  (Strong|Conditional recommendation, <certainty> ...)  or  (Good practice statement).
A statement where the GDG 'did not make a recommendation' is kept as such.
'Remarks' bullets following a statement are attached to it; bullet continuation lines are
recognised by their indentation in the layout text. All text is copied from the PDF.
"""
import json, re, sys
from collections import Counter

lay_path, raw_path, first, last, out_path = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
pages = open(lay_path, encoding="utf-8").read().split("\f")
MARK = re.compile(r"\((Good practice statement|(?:Strong|Conditional) recommendation,[^()]*)\)\s*$")
NOREC = re.compile(r"did not make a recommendation", re.I)
NAV = re.compile(r"^Executive summary Intro Rationale")
HEADER = re.compile(r"^(Guideline for the prevention, diagnosis and treatment of infertility|Executive summary)\s*([ivxlc]+|\d+)?\s*$")


def printed_page(txt):
    ls = [x.strip() for x in txt.splitlines() if x.strip()]
    for l in ls[:2] + ls[-2:]:
        m = HEADER.match(l)
        if m and m.group(2):
            return m.group(2)
    return None


# 1) Lines -> (label, content, content_col); paragraphs = runs of content lines between blank lines.
paras, labels = [], []
for pno in range(first, last + 1):
    txt = pages[pno - 1]
    pp = printed_page(txt)
    cur = None
    for raw in txt.splitlines():
        s = raw.rstrip()
        if not s.strip():
            if cur:
                paras.append(cur)
            cur = None
            continue
        st = s.strip()
        if NAV.match(st) or HEADER.match(st) or st.startswith("Table 1. Summary of recommendations"):
            continue
        label, content, col = "", "", None
        if not s.startswith(" "):
            m = re.match(r"^(\S.{0,24}?)\s{2,}(\S.*)$", s)
            if m:
                label, content, col = m.group(1).strip(), m.group(2).strip(), m.start(2)
            else:
                label = st
        else:
            content, col = st, len(s) - len(s.lstrip())
        if label:
            labels.append((len(paras) + (1 if cur else 0), label))
            if re.match(r"^(Recommendations?|Good practice)\b", label):
                labels.append(("RESET", label))
        if not content:
            if label and cur is not None:
                cur["label_lines"].append(label)
            continue
        # explicit paragraph breaks: 'Remarks:' / bullets, or back to the statement margin after a bullet
        if cur is not None:
            bullet_cols = [c for l, c in zip(cur["lines"], cur["cols"]) if l.startswith("•")]
            if re.match(r"^(Remarks?:|•)", content) or (bullet_cols and col <= bullet_cols[-1]):
                paras.append(cur)
                cur = None
        if cur is None:
            cur = {"lines": [], "cols": [], "pdf_page": pno, "printed_page": pp, "label_lines": []}
        cur["lines"].append(content)
        cur["cols"].append(col)
        if label:
            cur["label_lines"].append(label)
        if MARK.search(" ".join(cur["lines"])) or NOREC.search(" ".join(cur["lines"])) and content.endswith("."):
            paras.append(cur)
            cur = None
    if cur:
        paras.append(cur)

# topic label = label lines accumulated since the last line starting with 'Recommendation(s)' / 'Good practice'
topic = None
label_acc = []
for p in paras:
    for l in p["label_lines"]:
        if re.match(r"^(Recommendations?|Good practice)\b", l):
            label_acc = [l]
        else:
            label_acc.append(l)
    if label_acc:
        topic = re.sub(r"\s*\(cont\.\)", "", " ".join(label_acc)).strip()
    p["topic"] = topic

# 2) Walk paragraphs.
items, heading, lead_in, pending = [], None, None, []
mode, bullet_col = None, None
HEADING_START = re.compile(r"^(Recommendations? for|General approach|management of|prevention of|diagnosis of|treatment of|infertility$|"
                           r"factor infertility|female-factor|male-factor|unexplained)", re.I)


def new_item(body, p0, p, kind, grading):
    st = body.strip()
    if lead_in and st and st[0].islower():
        st = lead_in + " " + st
    return {"statement": st, "grading": grading, "type": kind, "heading": heading, "topic": p["topic"],
            "pdf_pages": sorted({p0["pdf_page"], p["pdf_page"]}),
            "printed_pages": [x for x in dict.fromkeys([p0["printed_page"], p["printed_page"]]) if x], "remarks": []}


for p in paras:
    text = re.sub(r"\s+", " ", " ".join(p["lines"])).strip()
    col0 = p["cols"][0]
    # remark continuation (indented under the bullet text)
    STARTER = re.compile(r"^(WHO (suggests|recommends)|For (males|females|couples|individuals|the)|Where |As part|Couples and)")
    if mode == "remarks" and not text.startswith("•") and bullet_col is not None and col0 > bullet_col \
            and not MARK.search(text) and not STARTER.match(text):
        items[-1]["remarks"][-1] += " " + text
        continue
    if re.match(r"^Remarks?:", text):
        mode = "remarks"
        rest = re.sub(r"^Remarks?:\s*", "", text)
        for b in [x.strip() for x in rest.split("•") if x.strip()]:
            items[-1]["remarks"].append(b)
        if "•" in p["lines"][-1] or any(l.startswith("•") for l in p["lines"]):
            idx = max(i for i, l in enumerate(p["lines"]) if l.startswith("•"))
            bullet_col = p["cols"][idx]
        continue
    if mode == "remarks" and text.startswith("•"):
        for b in [x.strip() for x in text.split("•") if x.strip()]:
            items[-1]["remarks"].append(b)
        idx = max(i for i, l in enumerate(p["lines"]) if l.startswith("•"))
        bullet_col = p["cols"][idx]
        continue
    mode, bullet_col = None, None
    m = MARK.search(text)
    if m:
        body = " ".join([x["text"] for x in pending] + [text])
        p0 = pending[0]["p"] if pending else p
        pending = []
        mm = MARK.search(body)
        items.append(new_item(body[: mm.start()], p0, p, "good_practice_statement" if mm.group(1).startswith("Good") else "recommendation", mm.group(1)))
        if not (lead_in and body.strip()[0].islower()):
            lead_in = None
        continue
    if NOREC.search(text):
        body = " ".join([x["text"] for x in pending] + [text])
        p0 = pending[0]["p"] if pending else p
        pending = []
        items.append(new_item(body, p0, p, "no_recommendation", "No recommendation (GDG did not make a recommendation)"))
        continue
    if pending:  # statement still open (bullets inside a statement, page break)
        pending.append({"text": text, "p": p})
        continue
    if re.search(r"it is good practice to:$", text):
        lead_in = text
        continue
    if len(text) < 90 and not text.endswith((".", ":")) and HEADING_START.match(text):
        if text.startswith(("Recommendations for", "General approach")):
            heading = text
        else:
            heading = (heading + " " + text) if heading else text
        continue
    pending.append({"text": text, "p": p})

# 3) Locate each statement in the chapters (pages after the executive summary).
raw_pages = open(raw_path, encoding="utf-8").read().split("\f")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
nraw = [norm(x) for x in raw_pages]
for it in items:
    key = norm(it["statement"].split(" it is good practice to: ")[-1])
    found = []
    for probe in (key[:80], key[:50], key[-50:]):
        found = [i + 1 for i, t in enumerate(nraw) if i + 1 > last and probe in t]
        if found:
            break
    it["chapter_pdf_pages"] = found
    g = it["grading"]
    it["strength"] = g.split(" recommendation")[0] if it["type"] == "recommendation" else None
    it["certainty"] = g.split(",", 1)[1].strip() if it["type"] == "recommendation" else None

json.dump(items, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items:", dict(Counter(i["type"] for i in items)), dict(Counter(i["strength"] for i in items if i["strength"])))
print("not found in chapters:", [i["statement"][:60] for i in items if not i["chapter_pdf_pages"]])
print("unconsumed pending fragments:", [x["text"][:80] for x in pending])
