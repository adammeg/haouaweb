"""Structure the two NICE NG23 information tables cited by recommendations 1.6.2 and 1.6.3:
  - Table 1 'Combined HRT versus no HRT: effect on specific health outcomes'
  - Table 2 'Oestrogen-only HRT versus no HRT: effect on specific health outcomes'

Usage: python -I build_nice_ng23_hrt_tables.py <recommendations_html> <pdf_raw_txt> <pdf_layout_txt> <out_dir>

Run AFTER build_nice_guideline.py for NG23 (which writes page-by-page 'table_layout' chunks and the matching
failed_extractions entries): this script replaces them with one self-contained chunk per health outcome (row), the
column headers repeated in every chunk, so no row is ever cut.

Cell text comes from the HTML tables of the NICE guideline page (nice.org.uk/guidance/ng23/chapter/Recommendations).
Every cell is checked against the PDF of the same version (15 April 2026), by two independent methods:
  1. contiguous: the normalised cell text is found in one piece in the PDF content-stream text (pages 24-41);
  2. fragments: otherwise, the cell is rebuilt in order from pieces of PDF layout lines (column fragments split on
     2+ spaces, or word-aligned prefixes/suffixes of them, because adjacent columns are sometimes 1 space apart).
A row chunk is VERIFIED only if all its cells pass one of the methods.
"""
import html, json, os, re, sys
from collections import Counter

rec_html, pdf_raw, pdf_lay, out_dir = sys.argv[1:5]
DOC_ID = "NICE-NG23-2026"
PDF_URL = "https://www.nice.org.uk/guidance/ng23/resources/menopause-identification-and-management-pdf-1837330217413"
HTML_URL = "https://www.nice.org.uk/guidance/ng23/chapter/Recommendations"
TABLES = [  # (html table id, pdf pages, linked recommendation, short title)
    ("ID0EXRAE", range(24, 35), f"{DOC_ID}-1.6.2", "Table 1 - THM combiné versus pas de THM"),
    ("ID0ELCAG", range(35, 42), f"{DOC_ID}-1.6.3", "Table 2 - THM par estrogène seul versus pas de THM"),
]
OUTCOME_PATHO = {"Cancer: breast": ["ON-11"], "Cancer: endometrial": ["ON-04"], "Cancer: ovarian": ["ON-06"],
                 "Osteoporosis": [], "Venous thromboembolism": [], "Stroke": [], "Dementia": []}
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.replace("’", "'").lower())

src = open(rec_html, encoding="utf-8").read()
raw_pages = open(pdf_raw, encoding="utf-8").read().replace("’", "'").split("\f")
lay_pages = open(pdf_lay, encoding="utf-8").read().replace("’", "'").split("\f")
FOOT = re.compile(r"nice2026allrightsreservedsubjecttonoticeofrightshttpswwwniceorgukterms(and)?(conditionsnoticeofrights)?page\d+of105|menopauseidentificationandmanagementng23")


def raw_stream(pr):
    pieces, starts = [], []
    acc = ""
    for p in pr:
        starts.append((len(acc), p))
        acc += FOOT.sub("", norm(raw_pages[p - 1]))
    return acc, starts


def fragments(pr):
    F = set()
    for p in pr:
        for line in lay_pages[p - 1].split("\n"):
            for f in re.split(r"\s{2,}", line.strip()):
                w = f.split(" ")
                for k in range(1, len(w) + 1):
                    F.add(norm(" ".join(w[:k]))); F.add(norm(" ".join(w[-k:])))
    F.discard("")
    return F


def covered(t, F, maxlen):
    ok = [False] * (len(t) + 1); ok[0] = True
    for i in range(len(t)):
        if ok[i]:
            for L in range(min(maxlen, len(t) - i), 0, -1):
                if t[i:i + L] in F:
                    ok[i + L] = True
    return ok[len(t)]


def cells_of(row_html):
    out = []
    for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row_html, re.S):
        t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</li>", "; ", c))).split()).replace(" ;", ";")
        t = re.sub(r"([.:])\s*;", lambda m: m.group(1), t)  # list item separators after a full stop / colon
        out.append(re.sub(r"\s*;\s*$", "", t))
    return out


pnames = {}
for l in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(out_dir))), "kb", "pathologies.jsonl"), encoding="utf-8"):
    o = json.loads(l); pnames[o["id"]] = o["title"]
rows_out, stats = [], Counter()
recs = {json.loads(l)["recommendation_id"]: json.loads(l) for l in open(os.path.join(out_dir, "recommendations.jsonl"), encoding="utf-8") if l.strip()}
base = next(json.loads(l) for l in open(os.path.join(out_dir, "clinical_chunks.jsonl"), encoding="utf-8") if json.loads(l)["source_document_id"] == DOC_ID)
for tid, pr, rec_id, short in TABLES:
    assert rec_id in recs, rec_id
    m = re.search(rf'<table[^>]*id="{tid}"[^>]*>(.*?)</table>', src, re.S)
    body = m.group(1)
    caption = " ".join(re.sub(r"<[^>]+>", " ", re.search(r"<caption[^>]*>(.*?)</caption>", body, re.S).group(1)).split())
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)
    header = cells_of(trs[0])
    stream, starts = raw_stream(pr)
    F = fragments(pr); maxlen = max(map(len, F))
    data = [cells_of(t) for t in trs[1:]]
    for ri, cells in enumerate(data, 1):
        assert len(cells) == len(header) == 5, (tid, ri)
        checks, pages = [], set()
        for ci, c in enumerate(cells):
            if c in ("–", ""):
                checks.append("vide"); continue
            t = norm(c)
            pos = stream.find(t)
            if pos >= 0:
                checks.append("contigu"); stats["contigu"] += 1
                pages.add(max(p for o, p in starts if o <= pos))
            elif covered(t, F, maxlen):
                checks.append("fragments"); stats["fragments"] += 1
            else:
                checks.append("ÉCHEC"); stats["échec"] += 1
        ok = "ÉCHEC" not in checks
        outcome = cells[0]
        key = next((k for k in OUTCOME_PATHO if outcome.startswith(k)), None)
        lines = [f"- {header[ci] if ci else 'Critère de santé (outcome)'} : {c}" for ci, c in enumerate(cells) if ci == 0 or c not in ("–", "")]
        absent = [header[ci] for ci, c in enumerate(cells) if ci and c in ("–", "")]
        text = (f"NICE NG23 (mise à jour 2026) - {caption.replace('Table ', 'Tableau « ', 1)} » (section 1.6, cité par la recommandation "
                f"{rec_id.rsplit('-', 1)[1]}) - ligne {ri}/{len(data)} : {outcome}.\n" + "\n".join(lines) +
                (f"\n(Cellules vides « – » dans le tableau : {'; '.join(absent)}.)" if absent else "") +
                "\nLes balises [2015] / [2024] indiquent l'année de la revue des preuves NICE ; utiliser l'aide à la décision NICE sur le THM pour les chiffres absolus.")
        pg = sorted(pages)
        rows_out.append({**{k: base[k] for k in ("source_society", "source_document_id", "document_title", "document_version", "publication_date", "domain", "specialty")},
                         "chunk_id": f"{DOC_ID}-T{1 if tid == TABLES[0][0] else 2}-R{ri:02d}", "chunk_type": "information_table_row",
                         "text": text, "source_url": [HTML_URL, PDF_URL],
                         "source_page": (f"p. {pg[0]}" + (f"-{pg[-1]}" if pg[-1] != pg[0] else "") if pg else f"p. {pr[0]}-{pr[-1]}") + " (PDF NICE)",
                         "pathology_id": "GY-32", "pathology_name": pnames.get("GY-32"),
                         "related_pathology_ids": OUTCOME_PATHO.get(key) or None, "recommendation_ids": [rec_id],
                         "clinical_question": f"{short} : {outcome}", "language": "en+fr",
                         "table_title": caption, "table_row": ri, "table_rows_total": len(data),
                         "cell_verification": dict(zip(["outcome", "baseline", "impact", "route", "hormone_type"], checks)),
                         "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})

# --- write: drop the old page-by-page layout chunks and their failed entries, add the row chunks
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
keep = [l.rstrip("\n") for l in open(cp, encoding="utf-8") if l.strip()
        and not (json.loads(l)["source_document_id"] == DOC_ID and (json.loads(l)["chunk_type"] == "table_layout" or json.loads(l)["chunk_id"].startswith(f"{DOC_ID}-T")))]
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for c in rows_out:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
fp = os.path.join(out_dir, "failed_extractions.jsonl")
fk = [l.rstrip("\n") for l in open(fp, encoding="utf-8") if l.strip()
      and not (json.loads(l)["source_document_id"] == DOC_ID and json.loads(l)["element"].startswith(("Table Combined HRT", "Table Oestrogen-only HRT")))]
if not all(c["extraction_status"] == "VERIFIED" for c in rows_out):
    for c in rows_out:
        if c["extraction_status"] != "VERIFIED":
            fk.append(json.dumps({"source_document_id": DOC_ID, "element": c["chunk_id"], "status": "PARTIALLY_VERIFIED",
                                  "reason": f"Cellule(s) non retrouvée(s) dans le PDF : {c['cell_verification']}", "source_url": PDF_URL}, ensure_ascii=False))
with open(fp, "w", encoding="utf-8", newline="\n") as f:
    for l in fk:
        f.write(l + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["counts"]["information_table_rows"] = len(rows_out)
        s["counts"]["chunks"] = sum(1 for l in keep if json.loads(l)["source_document_id"] == DOC_ID) + len(rows_out)
        s["qc_notes"] = [q for q in s.get("qc_notes", []) if "Tableaux THM" not in q] + [
            f"Tableaux THM (1.6.2 / 1.6.3) structurés depuis le HTML NICE ({len(rows_out)} lignes) et contrôlés sur le PDF : {dict(stats)}."]
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print(len(rows_out), "row chunks |", dict(stats), "| status:", Counter(c["extraction_status"] for c in rows_out))
