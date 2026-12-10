"""Parse the 'List of all recommendations' of ESHRE OS guideline update 2025.

Usage: python -I parse_eshre_os_2025.py <raw_list_txt> <raw_full_txt> <out_json>
  raw_list_txt : pdftotext -raw -f 15 -l 23 full.pdf
  raw_full_txt : pdftotext -raw full.pdf   (pages separated by \f)
Output: intermediate JSON (number, part, section, text, strength, sof, tag, body_pages).
Quality-of-evidence glyphs are not extractable as text; they are added by the
builder from a manual transcription of the rendered pages 15-23.
"""
import json, re, sys

list_txt, full_txt, out = sys.argv[1:4]
lines = []
for _page in open(list_txt, encoding="utf-8", errors="replace").read().split("\f"):
    _ls = [x for x in _page.splitlines() if x.strip()]
    if _ls and re.fullmatch(r"\s*\d{1,3}\s*", _ls[0]):
        _ls = _ls[1:]  # drop the printed page number at the top of each page
    lines.extend(_ls)
SKIP = {"ESHRE Ovarian Stimulation guideline - update 2025", "List of all recommendations",
        "Recommendation Strength", "Quality of", "evidence", "Remarks"}
GRADE_RE = re.compile(r"^(Strong|Conditional|GPP|Research)\b\s*(.*)$")
recs, cur, part, section = [], None, None, None
pending_heading = []
for raw in lines:
    l = raw.strip()
    if not l or l.replace("–", "-").replace("—", "-") in SKIP:
        continue
    if l.startswith("Part "):
        part, cur = l, None
        section = l.split(":", 1)[1].strip()  # default section = part title
        continue
    if re.fullmatch(r"\d{1,3}", l):
        cur = {"number": int(l), "part": part, "section": section, "lines": [], "strength": None, "sof": None}
        recs.append(cur); continue
    if l == "/" :
        if cur is None or cur.get("strength"):
            cur = {"number": None, "part": part, "section": section, "lines": [], "strength": "Conclusion", "sof": None, "conclusion": True}
            recs.append(cur); cur["_collect"] = True
        continue
    if cur is not None and cur.get("_collect"):
        if l.startswith("/ / Conclusion") or l.startswith("Conclusion"):
            sof = re.search(r"SoF table.*", l); cur["sof"] = sof.group(0) if sof else None
            cur["_collect"] = False; cur = None; continue
        cur["lines"].append(l); continue
    m = GRADE_RE.match(l)
    if cur is not None and cur["strength"] is None and m:
        g = m.group(1)
        if g == "Research":
            g = "Research only"
        cur["strength"] = g
        rest = m.group(2).replace("only", "").strip()
        cur["sof"] = rest or None
        continue
    if cur is not None and cur["strength"] is None:
        cur["lines"].append(l); continue
    if cur is not None and cur["strength"] and (l == "only" or l.startswith("a,b") or re.fullmatch(r"[a-d](,[a-d])*", l)):
        if l != "only":
            cur["sof"] = (cur["sof"] or "") + " " + l
        continue
    if cur is not None and cur["strength"] and l.startswith("SoF table"):
        cur["sof"] = l; continue
    # otherwise a section heading or italic remark
    if cur is not None and cur["strength"] and cur["number"] == 108 and l[0].isupper() is False:
        cur.setdefault("remark", []).append(l); continue
    section = l; cur = None

pages = open(full_txt, encoding="utf-8", errors="replace").read().split("\f")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
npages = [norm(p) for p in pages]
result = []
for r in recs:
    text = " ".join(r["lines"]).strip()
    text = re.sub(r"\s+", " ", text)
    tag = re.search(r"\[(updated|reworded|2019|2025)\]\s*$", text, re.I)
    key = norm(re.sub(r"\[[^\]]*\]\s*$", "", text))
    body = []
    for probe in (key[:70], key[:45], key[-45:]):
        body = [i + 1 for i, p in enumerate(npages) if i + 1 > 23 and probe in p]
        if body:
            break
    listp = [i + 1 for i, p in enumerate(npages) if 15 <= i + 1 <= 23 and key[:70] in p]
    result.append({"number": r["number"], "part": r["part"], "section": r["section"], "text": text,
                   "strength": r["strength"], "sof": (r["sof"] or "").strip() or None,
                   "tag": tag.group(1).lower() if tag else None, "list_pages": listp, "body_pages": body,
                   "remark": " ".join(r.get("remark", [])) or None})
json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(result), "items;", sum(1 for x in result if x["number"]), "numbered;",
      "no body page:", [x["number"] for x in result if not x["body_pages"]])
