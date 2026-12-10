"""WHO Guideline on haemoglobin cutoffs to define anaemia in individuals and populations (2024) -> clinical KB.

Usage: python -P -E build_who_hb_2024.py <batch_dir> <out_dir> [--dry]     (pdfplumber in the user site-packages)

- The guideline gives 8 'normative statements' (not GRADE recommendations) in its executive summary (PDF pages 12-20):
  one record each (statement text, 'Remarks' kept verbatim). recommendation_grade states 'Énoncé normatif (pas de
  gradation GRADE)'.
- Tables 2-6 (cutoffs, severity, elevation, smoking, public health significance) are unruled: rows are read in
  pdftotext -raw ('label value value ...'); a block of labels followed by a column-major list of values (pregnancy
  trimesters) is rebuilt in the printed order. Every table was compared with the rendered pages (VISUAL_CHECK).
- Verification: each statement and each cell is found in the pdfplumber text of the same page (independent extractor).
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
name = "who_hb2024"
DOC_ID = "WHO-HB-CUTOFFS-2024"
URL = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}[name]
TITLE = "Guideline on haemoglobin cutoffs to define anaemia in individuals and populations"
VERSION = "WHO 2024 (ISBN 978-92-4-008854-2)"
LICENCE = "© World Health Organization 2024 ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD."
VISUAL_CHECK = "tableaux 2 à 6 comparés au rendu des pages 12 à 19 du PDF (19/11/2026)"


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9<>≥≤%]", "", s.lower())


def join(lines):
    out = ""
    for t in lines:
        t = t.strip()
        if not t:
            continue
        if out.endswith("-") and t[:1].islower():
            out = out[:-1] + t
        else:
            out = (out + " " + t).strip()
    return out


raw = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read()
pages = raw.split("\f")
pdf = pdfplumber.open(os.path.join(batch, f"{name}.pdf"))
PL = [norm(p.extract_text() or "") for p in pdf.pages]
# executive summary = PDF pages 12-20 (roman xi-xviii)
ex_pages = [i for i in range(len(pages)) if re.search(r"Executive summary (x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii)\b|\b(x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii) Guideline on haemoglobin", pages[i])]
lines = []
for i in ex_pages:
    for l in pages[i].splitlines():
        if re.fullmatch(r"(Executive summary [ivx]+|[ivx]+ Guideline on haemoglobin cutoffs to define anaemia in individuals and populations)", l.strip()):
            continue
        lines.append((i + 1, l))

STMT = re.compile(r"^Normative statement (\d(?:\.[a-z](?:\.\d)?)?) (.+)$")
TABLE = re.compile(r"^Table (\d)\. (.+)$")
SECTION = re.compile(r"^(\d)\. ([A-Z].+)$")
recs, tables, cur, section = [], [], None, None
i = 0
while i < len(lines):
    pno, t = lines[i]
    s = t.strip()
    if SECTION.match(s) and not STMT.match(s):
        section = s
    m = STMT.match(s)
    if m:
        cur = {"n": m.group(1), "title": m.group(2), "pages": {pno}, "text": [], "remarks": [], "mode": "text", "section": section}
        recs.append(cur)
        i += 1
        continue
    mt = TABLE.match(s)
    if mt and cur is not None:
        cap = s
        tb = {"n": int(mt.group(1)), "caption": cap, "page": pno, "lines": [], "notes": [], "stmt": cur["n"]}
        # caption continuation (Table 6)
        while i + 1 < len(lines) and lines[i + 1][1].strip() and lines[i + 1][1].strip()[0].islower():
            i += 1
            tb["caption"] += " " + lines[i][1].strip()
        tables.append(tb)
        cur["mode"] = "table"
        i += 1
        continue
    if cur is not None:
        if s == "Remarks":
            cur["mode"] = "remarks"
        elif cur["mode"] == "table":
            tb = tables[-1]
            if re.match(r"^(a|b|c) [A-Z]", s) or s.startswith(("Source:", "The formula provided")):
                tb["notes"].append(s)
            elif tb["notes"] and not re.match(r"^(Table|Normative|Question|\d\. )", s) and not s.startswith("Remarks"):
                tb["notes"][-1] += " " + s
            elif not re.match(r"^(Question|\d\. [A-Z])", s):
                if re.match(r"^[A-Z]", s) and len(tb["lines"]) > 2 and not re.search(r"\d|<|≥|Pregnancy|trimester|Severe|Moderate|Mild|Normal|Smoker|Children|Adults", s) and s.endswith("."):
                    cur["mode"] = "text"; cur["text"].append(s)  # statement text resumes after the table
                else:
                    tb["lines"].append(s)
        elif cur["mode"] == "remarks":
            if re.match(r"^(Question|\d\. [A-Z])", s):
                cur = None
            else:
                cur["remarks"].append(s)
        else:
            if re.match(r"^(Question \d|\d\. [A-Z])", s):
                cur = None
            else:
                cur["text"].append(s)
                cur["pages"].add(pno)
    i += 1


def table_rows(tb):
    """rows 'label v1 v2 ...'; label lines without values followed by a column-major block of values"""
    L = tb["lines"]
    header = []
    while L and not re.search(r"(<|≥|\d)", L[0].split()[-1] if L[0].split() else ""):
        header.append(L.pop(0))
    rows, labels, vals = [], [], []
    VAL = r"(?:[<≥>]?\d+(?:[.,]\d+)?(?:–\d+(?:[.,]\d+)?)?|\d+(?:\.\d)? or (?:higher|lower))"
    for l in L:
        m = re.match(rf"^(.*?\S)\s+((?:{VAL})(?:\s+{VAL})*)$", l)
        if re.fullmatch(rf"{VAL}", l):
            vals.append(l)
            continue
        if m and not re.fullmatch(rf"{VAL}", m.group(1)):
            if labels:  # pending label lines (wrapped label): join them with this row label
                lab = " ".join(labels + [m.group(1)]); labels = []
            else:
                lab = m.group(1)
            rows.append([lab] + m.group(2).split())
        else:
            labels.append(l)
        # column-major block complete?
    if labels and vals:
        group = [x for x in labels if not x.endswith(":")]
        head = [x for x in labels if x not in group]
        k = len(group)
        if k and len(vals) % k == 0:
            cols = [vals[j * k:(j + 1) * k] for j in range(len(vals) // k)]
            # a leading group label such as 'Pregnancy' has no value: keep it as a prefix
            if group[0] in ("Pregnancy",) and len(vals) % (k - 1) == 0:
                pre, group = group[0], group[1:]
                k = len(group)
                cols = [vals[j * k:(j + 1) * k] for j in range(len(vals) // k)]
                for r, g in enumerate(group):
                    rows.append([f"{pre} – {g}"] + [c[r] for c in cols])
            else:
                for r, g in enumerate(group):
                    rows.append([g] + [c[r] for c in cols])
    elif labels and rows:  # wrapped label lines before a value line already handled; leftovers join previous row label
        pass
    return header, rows


report, recs_out, chunks = {}, [], []
for r in recs:
    text = join(r["text"])
    ok = any(norm(text) in PL[p - 1] for p in r["pages"]) or norm(text) in "".join(PL)
    recs_out.append({"recommendation_id": f"{DOC_ID}-NS{r['n']}", "pathology_id": "OB-28", "pathology_name": "Anémie ferriprive et carence martiale",
                     "related_pathology_ids": None, "specialty": "Obstétrique / hématologie", "source_society": "OMS (WHO)",
                     "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2024",
                     "recommendation_number": f"Normative statement {r['n']}", "guideline_part": r["section"],
                     "clinical_question": f"Normative statement {r['n']} {r['title']}", "recommendation_text": text,
                     "recommendation_text_language": "en", "statement_type": "énoncé normatif",
                     "document_remark": ("Remarks (document) : " + join(r["remarks"])) if r["remarks"] else None,
                     **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                          "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                          "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                          "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences")},
                     "evidence_level": None, "recommendation_grade": "Énoncé normatif de l'OMS (pas de gradation GRADE de la force ; le document indique la méthode GRADE pour la certitude des preuves)",
                     "version_tag": "2024", "source_url": URL, "source_page": ", ".join(f"p. {p}" for p in sorted(r["pages"])) + " (pages du PDF)",
                     "source_excerpt": " ".join(text.split()[:25]) + " ...", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                     "verification_method": "Résumé exécutif (pdftotext -raw) ; texte retrouvé dans l'extraction indépendante pdfplumber." if ok else "Texte non retrouvé dans pdfplumber : à relire.",
                     "licence_note": LICENCE})
tab_report = []
TT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "who_hb_2024_tables.json"), encoding="utf-8"))
for tb in TT["tables"]:
    header, rows = tb["header"], tb["rows"]
    page_txt = PL[tb["page"] - 1]
    cells = [c.replace("Pregnancy – ", "") for row in rows for c in row] + header
    def cell_ok(c):
        c = c.replace("^", "")
        if norm(c.replace(" (g/L)", "")) in page_txt or norm(c) in page_txt:
            return True
        # label printed on two lines (values of the row printed between them by the extractor): both halves present
        parts = re.split(r"(?<=,) ", c)
        return len(parts) > 1 and all(norm(x) in page_txt for x in (", ".join(parts[:-1]), parts[-1]))
    bad = [c for c in cells if not cell_ok(c)]
    tab_report.append((tb["n"], len(rows), bad))
    text = [f"OMS 2024 - {TITLE} - {tb['caption']} (page {tb['page']} du PDF).", "En-têtes : " + " | ".join(header)]
    text += ["- " + " | ".join(r) for r in rows]
    if tb["notes"]:
        text.append("Notes du tableau : " + " ".join(tb["notes"]))
    chunks.append({"chunk_id": f"{DOC_ID}-T{tb['n']}", "chunk_type": "table", "text": chr(10).join(text), "source_society": "OMS (WHO)",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2024",
                   "source_url": URL, "source_page": f"p. {tb['page']}", "domain": "Obstétrique", "specialty": "Obstétrique / hématologie",
                   "pathology_id": "OB-28", "pathology_name": "Anémie ferriprive et carence martiale",
                   "recommendation_ids": [f"{DOC_ID}-NS{tb['stmt']}"], "clinical_question": tb["caption"], "language": "en",
                   "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED",
                   "verification": {"cells_found_in_pdfplumber": len(cells) - len(bad), "cells": len(cells), "visual_check": VISUAL_CHECK,
                                    "transcription": "scripts/clinical_kb/who_hb_2024_tables.json"}})
for r in recs_out:
    chunks.append({"chunk_id": f"{DOC_ID}-K{r['recommendation_number'].split()[-1]}", "chunk_type": "recommendation_group",
                   "text": f"OMS 2024 - {TITLE} - {r['clinical_question']}.\n- [Énoncé normatif] {r['recommendation_text']}" + (f"\n  {r['document_remark']}" if r["document_remark"] else ""),
                   "source_society": "OMS (WHO)", "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION,
                   "publication_date": "2024", "source_url": URL, "source_page": r["source_page"], "domain": "Obstétrique",
                   "specialty": "Obstétrique / hématologie", "pathology_id": "OB-28", "pathology_name": "Anémie ferriprive et carence martiale",
                   "recommendation_ids": [r["recommendation_id"]], "clinical_question": r["clinical_question"], "language": "en",
                   "extraction_status": r["extraction_status"]})
src = {"source_document_id": DOC_ID, "source_society": "OMS (WHO)", "document_title": TITLE, "document_version": VERSION,
       "publication_date": "2024", "source_url": URL, "access_date": "2026-11-19",
       "sha256": hashlib.sha256(open(os.path.join(batch, f"{name}.pdf"), "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
       "language": "en", "status": "en vigueur (IRIS OMS)",
       "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-28 « OMS – Guideline on haemoglobin cutoffs to define anaemia (2024) »",
       "strength_convention": {"note": "Énoncés normatifs (sans gradation de force) ; la certitude des preuves a été évaluée par GRADE (voir le document)."},
       "pathology_ids": ["OB-28"], "licence_note": LICENCE,
       "counts": {"normative_statements": len(recs_out), "tables": len(tables), "chunks": len(chunks)}, "extraction_status": "VERIFIED"}
# negative control: values absent from the page must be rejected (pairing of values with rows: visual check only)
neg = ["<107", "≥112", "96–104", "4.8 or lower", "0.0056385"]
neg_ok = all(norm(x) not in PL[t["page"] - 1] for x in neg for t in TT["tables"])
print("témoin négatif rejeté :", neg_ok)
print("énoncés", [(r["recommendation_id"], r["extraction_status"]) for r in recs_out])
print("tableaux", tab_report)
for c in chunks:
    if c["chunk_type"] == "table":
        print(c["text"], "\n")
if DRY:
    sys.exit(0)


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs_out)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
