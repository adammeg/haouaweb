"""Generic parser for NICE guideline PDFs.

Usage:
  python -I parse_nice_guideline.py <raw_txt> <layout_txt> <first_page> <last_page> <out_json> <guideline_code>

  raw_txt    : pdftotext -enc UTF-8 -raw guideline.pdf   (pages separated by \\f)
  layout_txt : pdftotext -enc UTF-8 -layout guideline.pdf (used only to read the table of contents)

Each NICE recommendation starts with its number (e.g. 1.4.2) and ends with a review-year
tag such as [2004], [2026] or [2013, amended 2026] (the tag may wrap over two lines).
Non-recommendation text is kept as blocks attached to its section:
  - 'section_note' : text directly under a section heading (e.g. cross-references to another guideline)
  - 'table' / 'figure' : table or figure with its caption, never split
Everything is copied from the PDF text; nothing is rewritten.
"""
import json, re, sys

raw_path, lay_path, first, last, out_path, code = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
pages = open(raw_path, encoding="utf-8").read().split("\f")

# --- table of contents (chapters and section titles) ------------------------------
toc_sections, toc_chapters = {}, []
lay = open(lay_path, encoding="utf-8").read()
c0 = lay.find("Contents")
toc_zone = lay[c0 + len("Contents"): lay.find("Overview", c0 + 200)] if c0 >= 0 else ""
buf = ""
for line in toc_zone.splitlines():
    s = line.strip()
    if not s or s.startswith(("©", "conditions#", "Contents")) or s.endswith(f"({code})"):
        continue
    m = re.match(r"^(.*?)\s*\.{3,}\s*(\d+)$", s) or re.match(r"^(.*?[a-z\)])\s*\.{2,}\s*(\d+)$", s)
    if not m:
        buf = (buf + " " + s).strip()
        continue
    title = (buf + " " + m.group(1)).strip()
    buf = ""
    ms = re.match(r"^(1\.\d+)\s+(.*)$", title)
    if ms:
        toc_sections[ms.group(1)] = ms.group(2).strip()
    else:
        toc_chapters.append(title)

FOOTER = [re.compile(p) for p in (
    r"^.*\(" + re.escape(code) + r"\)$", r"^© NICE \d{4}\. All rights reserved", r"^conditions#notice-of-rights\)\.?$", r"^(?:and-)?conditions#notice-of-rights\)\.?$",
    r"^Page \d+( of)?$", r"^of \d+$", r"^\d+$", r"^Page \d+ of \d+$")]
REC = re.compile(r"^(1\.\d+\.\d+)\s+(.*)$")
SEC = re.compile(r"^(1\.\d+)\s+(\S.*)$")
TAG = re.compile(r"\[(\d{4}(?:,\s*amended\s*\d{4})?)\]\s*$")
POINTER = ("For a short explanation", "Full details of the evidence", "For more details on")

lines = []
for pno in range(first, last + 1):
    for l in pages[pno - 1].splitlines():
        s = l.strip()
        if s and not any(f.match(s) for f in FOOTER):
            lines.append((pno, s))

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

if "Terms used in this guideline" in toc_chapters:  # chapters of the recommendations part only
    toc_chapters = toc_chapters[: toc_chapters.index("Terms used in this guideline")]
chapters_norm = [(c, norm(c)) for c in toc_chapters]
recs, blocks = [], []
state = {"chapter": None, "section": None, "title": None, "subheading": None, "pending_heading": None}
cur = None      # recommendation being accumulated
blk = None      # block being accumulated
skip_pointer = False
heading_buf = ""
title_rest = ""

def close_block():
    global blk
    if blk and blk["kind"] == "section_note" and len(blk["lines"]) <= 2 and len(" ".join(blk["lines"])) < 90             and not " ".join(blk["lines"]).rstrip().endswith("."):
        state["pending_heading"] = " ".join(blk["lines"])
        blk = None
        return
    if blk and blk["lines"]:
        blk["text"] = "\n".join(blk.pop("lines"))
        blocks.append(blk)
    blk = None

def successor(a, b):
    x, y = [list(map(int, n.split("."))) for n in (a, b)]
    return (x[1] == y[1] and y[2] == x[2] + 1) or (y[1] == x[1] + 1 and y[2] == 1)


# inline rationale box headings ("Why the committee made the/these/the 2019 recommendations", "How the recommendations
# might affect practice"): some guidelines print these boxes between the recommendations instead of in a separate chapter
RATIONALE_START = re.compile(r"^(Why the committee made (?:the |these |this )?(?:\d{4} )?recommendations?|"
                             r"How the recommendations? might affect practice)\b")
in_rationale = False
for pno, s in lines:
    if s == "Terms used in this guideline" and cur is None:
        break  # end of the recommendations part
    m_rec = REC.match(s)
    m_sec0 = SEC.match(s)
    # close the recommendation in progress at a rationale box or at the next section heading (guidelines without
    # year tags, e.g. NG201), and skip the box until the next recommendation or section; evidence pointers inside the
    # box ("Full details of the evidence ...") are still processed so that evidence reviews stay attached.
    if RATIONALE_START.match(s) or (m_sec0 and m_sec0.group(1) in toc_sections and cur is not None):
        if cur is not None:
            cur["tag"] = None
            cur["untagged"] = True
            recs.append(cur)
            cur = None
        if RATIONALE_START.match(s):
            close_block()
            in_rationale = True
            continue
    if in_rationale:
        if m_rec or (m_sec0 and m_sec0.group(1) in toc_sections):
            in_rationale = False
        elif not (s.startswith(POINTER) or (blk is not None and blk["kind"] == "pointer")):
            continue
    if cur is not None and m_rec and successor(cur["number"], m_rec.group(1)):
        # previous recommendation ended without a year tag (e.g. a pointer to a NICE TA): close it as untagged
        cur["tag"] = None
        cur["untagged"] = True
        recs.append(cur)
        cur = None
    if cur is not None:
        prev = cur["lines"][-1]
        cur["lines"].append(s)
        if pno not in cur["pages"]:
            cur["pages"].append(pno)
        t = TAG.search(s) or TAG.search(prev + " " + s)
        if t and (TAG.search(s) or re.search(r"\[\d{4},?(\s*amended)?\s*$", prev)):
            cur["tag"] = t.group(1)
            recs.append(cur)
            cur = None
        continue
    if m_rec:
        close_block()
        skip_pointer = False
        if state["pending_heading"]:
            state["subheading"], state["pending_heading"] = state["pending_heading"], None
        sec_of_num = ".".join(m_rec.group(1).split(".")[:2])  # the number itself gives the section (robust to missed headings)
        if sec_of_num != state["section"] and sec_of_num in toc_sections:
            state["section"], state["title"], state["subheading"] = sec_of_num, toc_sections[sec_of_num], None
        cur = {"number": m_rec.group(1), "chapter": state["chapter"], "section": state["section"],
               "section_title": state["title"], "subheading": state["subheading"], "pages": [pno], "lines": [m_rec.group(2)]}
        if TAG.search(m_rec.group(2)):
            cur["tag"] = TAG.search(m_rec.group(2)).group(1)
            recs.append(cur)
            cur = None
        continue
    m_sec = SEC.match(s)
    if m_sec and m_sec.group(1) in toc_sections:
        close_block()
        skip_pointer = False
        if state["pending_heading"]:
            state["chapter"] = state["pending_heading"]
        state["pending_heading"] = state["subheading"] = None
        state["section"] = m_sec.group(1)
        state["title"] = toc_sections[m_sec.group(1)]
        title_rest = norm(state["title"])[len(norm(m_sec.group(2))):]
        heading_buf = ""
        continue
    if title_rest and norm(s) and title_rest.startswith(norm(s)):
        title_rest = title_rest[len(norm(s)):]
        continue
    title_rest = ""
    # chapter heading (possibly over several lines)
    cand = norm(heading_buf + " " + s)
    if any(cn.startswith(cand) for _, cn in chapters_norm):
        heading_buf = (heading_buf + " " + s).strip()
        full = [c for c, cn in chapters_norm if cn == norm(heading_buf)]
        if full:
            close_block()
            state["chapter"], heading_buf = full[0], ""
        continue
    heading_buf = ""
    if s.startswith(POINTER):
        close_block()
        blk = {"kind": "pointer", "section": state["section"], "pages": [pno], "lines": [s], "seq": len(recs)}
        if s.endswith("."):
            close_block()
        continue
    if blk is not None and blk["kind"] == "pointer":
        # continuation of a pointer sentence ("...see the rationale and impact section on X.")
        blk["lines"].append(s)
        if s.endswith("."):
            close_block()
        continue
    if re.match(r"^(Table|Figure) \d+", s):
        close_block()
        blk = {"kind": s.split()[0].lower(), "chapter": state["chapter"], "section": state["section"],
               "section_title": state["title"], "pages": [pno], "lines": [s]}
        continue
    if blk is None:
        blk = {"kind": "section_note", "chapter": state["chapter"], "section": state["section"],
               "section_title": state["title"], "pages": [pno], "lines": []}
    blk["lines"].append(s)
    if pno not in blk["pages"]:
        blk["pages"].append(pno)

close_block()
if cur is not None:
    cur["unterminated"] = True
    recs.append(cur)

out = []
for r in recs:
    text = re.sub(r"\s+", " ", " ".join(r.pop("lines"))).strip()
    r["text"] = TAG.sub("", text).strip()
    out.append(r)

# Attach "Full details of the evidence ... evidence review X" pointers to the recommendations
# of the same section written since the previous evidence pointer.
pointers = [b for b in blocks if b["kind"] == "pointer"]
last_seq = {}
for b in pointers:
    b["text"] = re.sub(r"\s+", " ", b["text"].replace("\n", " "))
    m = re.search(r"evidence reviews? ([A-Z](?: and [A-Z])?)[:\s]+(.*?)\.$", b["text"])
    if not m:
        continue
    start = last_seq.get(b["section"], 0)
    for r in out[start: b["seq"]]:
        if r["section"] == b["section"]:
            r.setdefault("evidence_reviews", []).append(f"Evidence review {m.group(1)}: {m.group(2)}")
    last_seq[b["section"]] = b["seq"]
blocks = [b for b in blocks if b["kind"] != "pointer"]
json.dump({"toc_sections": toc_sections, "toc_chapters": toc_chapters, "recommendations": out, "blocks": blocks},
          open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

nums = [r["number"] for r in out]
gaps = []
for a, b in zip(nums, nums[1:]):
    x, y = [list(map(int, n.split("."))) for n in (a, b)]
    if not ((x[1] == y[1] and y[2] == x[2] + 1) or (y[1] > x[1] and y[2] == 1)):
        gaps.append((a, b))
print(len(out), "recommendations;", len(blocks), "blocks;", len(toc_sections), "TOC sections;", len(toc_chapters), "chapters")
print("unterminated:", [r["number"] for r in out if r.get("unterminated")], "| duplicates:", sorted({n for n in nums if nums.count(n) > 1}))
print("numbering gaps:", gaps)
print("sections without numbered recommendation:", [s for s in toc_sections if not any(r["section"] == s for r in out)])
