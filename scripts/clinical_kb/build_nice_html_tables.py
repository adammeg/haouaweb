"""Replace the page-order 'table' chunks of a NICE guideline by tables structured from the NICE web page (HTML).

Usage: python -I build_nice_html_tables.py <doc_id> <recommendations_html> <pdf_raw_txt> <pdf_layout_txt> <out_dir>

Run AFTER build_nice_guideline.py for the same document. For every HTML table 'Table N ...' whose number matches a
builder chunk <doc_id>-T<N>:
  - cells are taken from the HTML table (unambiguous cell boundaries, header row repeated in the chunk);
  - each cell is checked against the PDF of the same guideline: found in one piece in the normalised raw text
    ('contigu'), or rebuilt in order from pieces of layout lines ('fragments'; adjacent columns may be 1 space apart);
  - the chunk keeps its id, section, pathology and recommendation links; status VERIFIED only if every cell passes.
Multi-column tables printed in page order are otherwise ambiguous (cells of neighbouring columns interleave).
"""
import html, json, os, re, sys
from collections import Counter

doc_id, rec_html, pdf_raw, pdf_lay, out_dir = sys.argv[1:6]
MAX = 3500
norm = lambda x: re.sub(r"[^a-z0-9]", "", (x or "").replace("’", "'").replace("ﬁ", "fi").replace("ﬂ", "fl").lower())
FOOT = re.compile(r"nice\d{4}allrightsreservedsubjecttonoticeofrightshttpswwwniceorgukterms(and)?(conditionsnoticeofrights)?page\d+of\d+")
raw = FOOT.sub("", norm(open(pdf_raw, encoding="utf-8").read()))
F = set()
for line in open(pdf_lay, encoding="utf-8").read().replace("’", "'").split("\n"):
    for f in re.split(r"\s{2,}", line.strip()):
        w = f.split(" ")
        for k in range(1, len(w) + 1):
            F.add(norm(" ".join(w[:k]))); F.add(norm(" ".join(w[-k:])))
F.discard("")
MAXF = max(map(len, F))


def covered(t):
    ok = [False] * (len(t) + 1); ok[0] = True
    for i in range(len(t)):
        if ok[i]:
            for L in range(min(MAXF, len(t) - i), 0, -1):
                if t[i:i + L] in F:
                    ok[i + L] = True
    return ok[len(t)]


def cells_of(row):
    out = []
    for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S):
        t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</li>", "; ", c))).split()).replace(" ;", ";")
        t = re.sub(r"([.:])\s*;", lambda m: m.group(1), t)
        out.append(re.sub(r"\s*;\s*$", "", t))
    return out


src = open(rec_html, encoding="utf-8").read()
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
chunks = [json.loads(l) for l in open(cp, encoding="utf-8") if l.strip()]
by_id = {c["chunk_id"]: c for c in chunks}
new, stats, report = {}, Counter(), []
for m in re.finditer(r"<table[^>]*>(.*?)</table>", src, re.S):
    body = m.group(1)
    capm = re.search(r"<caption[^>]*>(.*?)</caption>", body, re.S)
    cap = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", capm.group(1))).split()) if capm else ""
    nm = re.match(r"Table (\d+)\.?\s", cap)
    if not nm or f"{doc_id}-T{nm.group(1)}" not in by_id:
        continue
    n, base = nm.group(1), by_id[f"{doc_id}-T{nm.group(1)}"]
    rows = [cells_of(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)]
    head = rows[0] if re.search(r"<th", re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)[0]) else None
    data = rows[1:] if head else rows
    checks = Counter()
    for r in rows:
        for c in r:
            if not c or c in ("–", "-", "—"):
                continue
            t = norm(c)
            res = "contigu" if t in raw else "fragments" if covered(t) else "ÉCHEC"
            checks[res] += 1
    ok = checks["ÉCHEC"] == 0
    stats.update(checks)

    def line(r):
        if head and len(head) == len(r) and len(r) > 1:
            return "- " + r[0] + " : " + " | ".join(f"{h} : {c}" for h, c in zip(head[1:], r[1:]) if c not in ("", "–", "-"))
        return "- " + " : ".join(c for c in r if c)
    lines = [line(r) for r in data]
    prefix = base["text"].split("\n")[0].replace("tableau complet.", "tableau structuré depuis la page NICE.")
    hdr = f"{cap}" + (f"\nColonnes : {' | '.join(head)}" if head else "")
    parts, cur = [], []
    for l in lines:
        if cur and len(prefix) + len(hdr) + sum(len(x) for x in cur) + len(l) > MAX:
            parts.append(cur); cur = []
        cur.append(l)
    parts.append(cur)
    for j, p in enumerate(parts):
        cid = base["chunk_id"] if len(parts) == 1 else f"{base['chunk_id']}{chr(97 + j)}"
        text = prefix + (f" (partie {j + 1}/{len(parts)})" if len(parts) > 1 else "") + "\n" + hdr + "\n" + "\n".join(p)
        new[cid] = {**base, "chunk_id": cid, "text": text, "table_structure": "HTML NICE (page Recommendations)",
                    "cell_verification": dict(checks), "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                    "replaces": base["chunk_id"]}
    report.append((f"T{n}", len(rows), dict(checks), len(parts)))
old_ids = {v["replaces"] for v in new.values()}
out = [c for c in chunks if c["chunk_id"] not in old_ids] + list(new.values())
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for c in out:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
for r in report:
    print(doc_id, *r)
print("cells:", dict(stats), "| builder table chunks not found in HTML:", sorted(i for i in by_id if re.fullmatch(re.escape(doc_id) + r"-T\d+", i) and i not in old_ids))
