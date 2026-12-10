"""Build verified records from two ESGO 'Pocket Guidelines' supplied as PDF by the project lead (04/12/2026).

Usage: python -P -E build_esgo_pockets.py <batch_dir> <out_dir> [--dry] [--show]

batch_dir = data/clinical_kb/sources/_lot4_batch: <key>.pdf + <key>.raw.txt (pdftotext -enc UTF-8 -raw, second reader).
- esgo_pregnancy: 'Management of Patients with Gynecological Cancers During Pregnancy' (pocket version of the ESGO/INCIP
  guidelines, IJGC 2025;35(9):101975). Each statement starts beside its grade, a single bold letter A-E printed at the
  left margin (Owners-Bold 9 pt, x < 60). Grades of an adapted IDSA-USPHS system (definitions copied from p. 5); the
  pocket version prints the grade only, not the level of evidence (evidence_level null).
- esgo_adolescent: 'Non-Epithelial Ovarian Cancers in Adolescents and Young Adults' (pocket version of the ESGO/SIOPE
  guidelines). Each statement sits beside a coloured box in the left margin: red box with a letter A-D (grade) or
  orange box with a tick = good practice point (the tick is drawn, not a character: colour read in the PDF, tick seen on
  the rendered page 9, 04/12/2026). SIGN grades, definitions copied from p. 5.
Text = characters of the statement column, rebuilt line by line; tables (7 pt), running heads and page numbers are left
out. Every statement must be found in pdftotext -raw (alphanumeric normalisation), as a whole or line by line.
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-12-04"
LIC = "© European Society of Gynaecological Oncology (ESGO) ; PDF fourni par le responsable du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json)."
URL = "https://www.esgo.org/explore/guidelines/"
D = {
    "esgo_pregnancy": dict(doc_id="ESGO-INCIP-PREG-POCKET-2025", pid="ON-13", rel=[],
                           title="ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy",
                           version="Pocket guidelines fondées sur ESGO/INCIP Guidelines (Amant F, Planchamp F, … Halaska MJ), Int J Gynecol Cancer 2025;35(9):101975, doi 10.1016/j.ijgc.2025.101975",
                           date="2025-09", ref="ON-13 « ESGO/INCIP – Guidelines for the management of gynaecological cancers during pregnancy »"),
    "esgo_adolescent": dict(doc_id="ESGO-SIOPE-AYA-POCKET", pid="ON-07", rel=[],
                            title="ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults",
                            version="Pocket guidelines fondées sur les guidelines ESGO-SIOPE (revue de la littérature 1998 – mai 2018) ; date d'édition non imprimée",
                            date=None, ref="ON-07 « ESGO – Pocket guidelines : rare ovarian tumours (borderline, germ cell, sex cord-stromal) » : version adolescentes et jeunes adultes"),
}
NAMES = {"ON-13": "Cancer et grossesse", "ON-07": "Tumeurs ovariennes borderline, germinales et des cordons sexuels (tumeurs rares)"}


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


def rows_of(chars):
    rows = []
    for c in sorted(chars, key=lambda c: (round(c["top"]), c["x0"])):
        if rows and abs(c["top"] - rows[-1][0]["top"]) <= 2.5:
            rows[-1].append(c)
        else:
            rows.append([c])
    out = []
    for r in rows:
        r.sort(key=lambda c: c["x0"])
        t, prev = "", None
        for c in r:
            if c["text"].isspace():
                if t and not t.endswith(" "):
                    t += " "
                continue
            if prev is not None and c["x0"] - prev["x1"] > 0.15 * c["size"] and not t.endswith(" "):
                t += " "
            t += c["text"]
            prev = c
        vis = [c for c in r if c["text"].strip()]
        if vis:
            out.append({"top": r[0]["top"], "x0": vis[0]["x0"], "text": " ".join(t.split()),
                        "font": Counter(c["fontname"].split("+")[-1] for c in vis).most_common(1)[0][0],
                        "size": Counter(round(c["size"]) for c in vis).most_common(1)[0][0]})
    return out


def join(lines):
    t = ""
    for l in lines:
        if re.search(r"[a-z]-$", t) and re.match(r"[a-z]", l):
            t = t[:-1] + l  # typographic hyphenation ('cyto-' + 'logical')
        elif t.endswith("/"):
            t += l
        else:
            t += (" " if t else "") + l
    return " ".join(clean(t).split())


def parse_pregnancy(pdf):
    out, sec, sub, cur = [], None, None, None
    start = next(i for i, p in enumerate(pdf.pages) if "General recommendations" in (p.extract_text() or ""))
    for pno, page in enumerate(pdf.pages[start:], start + 1):
        # the grade letter sits 1 pt below the first text line: read it apart, then merge both streams by height
        # an isolated letter: the initial of a bold sub-heading ('Anesthesia', 'Delivery') is followed by other letters
        is_mark = lambda c: (c["x0"] < 60 and c["fontname"].endswith("Owners-Bold") and round(c["size"]) == 9 and c["text"] in "ABCDE"
                             and not any(d is not c and d["text"].strip() and abs(d["top"] - c["top"]) < 2 and 0 <= d["x0"] - c["x1"] < 3
                                         for d in page.chars))
        marks = [{"mark": c["text"], "top": c["top"] - 2} for c in page.chars if is_mark(c)]
        rows = rows_of([c for c in page.chars if c["size"] >= 8.5 and not is_mark(c)])
        for r in sorted(rows + marks, key=lambda r: r["top"]):
            if "mark" in r:
                cur = {"grade": r["mark"], "page": pno, "lines": [], "section": sec, "sub": sub, "top": r["top"]}
                out.append(cur)
                continue
            if r["font"].startswith("OwnersNarrow") or re.match(r"^POCKET GUIDELINES / \d+$", r["text"]):
                continue
            if r["font"] == "Owners-Bold" and r["size"] >= 14:
                sec, sub, cur = r["text"], None, None
                continue
            if r["font"] == "Owners-Bold" and r["size"] == 9 and len(r["text"]) > 1 and r["x0"] < 75:
                sub, cur = r["text"], None
                continue
            if cur is not None and r["x0"] >= 60:
                cur["lines"].append(r["text"])
    return out


def parse_adolescent(pdf):
    out, sec, sub = [], None, None
    start = next(i for i, p in enumerate(pdf.pages) if i > 5 and any(r["x1"] < 80 and r["x0"] > 30 for r in p.rects))
    for pno, page in enumerate(pdf.pages[start:], start + 1):
        boxes = sorted([r for r in page.rects if r["x1"] < 80 and r["x0"] > 30 and r["bottom"] - r["top"] > 12], key=lambda r: r["top"])
        rows = rows_of([c for c in page.chars if c["size"] >= 8.5 and c["x0"] >= 75 and c["x0"] < 385])
        heads = [r for r in rows_of([c for c in page.chars if c["size"] >= 10 and c["x0"] < 385 and "Bold" in c["fontname"]])
                 if len(r["text"]) > 2 and r["top"] > 45]  # headings start left of the text column; page top band excluded
        for b in boxes:
            col = tuple(round(x, 2) for x in (b.get("non_stroking_color") or ()))
            letters = "".join(c["text"] for c in page.chars if b["x0"] - 1 <= c["x0"] <= b["x1"] and b["top"] - 1 <= c["top"] <= b["bottom"] and c["text"].strip())
            if col == (0.89, 0.56, 0.0) and not letters:
                grade = "GPP"
            elif col == (0.76, 0.0, 0.17) and letters in ("A", "B", "C", "D"):
                grade = letters
            else:
                raise SystemExit(f"case de grade inattendue p. {pno}: {col} {letters!r}")
            for h in heads:
                if h["top"] < b["top"]:
                    if re.fullmatch(r"[A-Z][A-Z ,\-]+", h["text"]):
                        sec, sub = h["text"], None
                    else:
                        sub = h["text"]
            heads = [h for h in heads if h["top"] >= b["top"]]
            lines = [r["text"] for r in rows if b["top"] - 3 <= r["top"] <= b["bottom"] + 1 and "Bold" not in r["font"]]
            out.append({"grade": grade, "page": pno, "lines": lines, "section": sec, "sub": sub, "top": b["top"]})
        # headings below the last box, or on a page without boxes (tumour-type divider pages)
        for h in heads:
            if re.fullmatch(r"[A-Z][A-Z ,\-]+", h["text"]):
                sec, sub = h["text"], None  # capitals: tumour type or general part
            else:
                sub = h["text"]
    return out


def conventions(key, raw):
    b = " ".join(clean(raw).split())
    b = re.sub(r"([a-z])- ([a-z])", lambda m: m.group(1) + m.group(2), b)
    if key == "esgo_pregnancy":
        i = b.index("GRADES OF RECOMMENDATIONS A ")
        seg = b[i + len("GRADES OF RECOMMENDATIONS "):]
        conv = {}
        for g, nxt in zip("ABCDE", "BCDE#"):
            m = re.match(rf"{g} (.*?)(?= {nxt} [A-Z]| LEVELS OF EVIDENCE)", seg)
            conv[g] = m.group(1)
            seg = seg[m.end() + 1:]
        conv["note"] = ("Système IDSA-USPHS adapté (niveaux I-V et grades A-E définis dans le document) ; la version de poche "
                        "n'imprime que le grade de chaque énoncé, pas son niveau de preuve (evidence_level = null).")
        return conv
    i = b.index("At least one meta-analysis, systematic review, or RCT rated as 1++")
    seg = b[i:]
    parts = re.split(r" (?=A body of evidence including studies rated as 2\+\+|A body of evidence including studies rated as 2\+,|Evidence level 3 or 4|Recommended best practice)", seg)
    conv = {"A": parts[0], "B": parts[1], "C": parts[2], "D": parts[3], "GPP": parts[4].split(" A 1++")[0]}
    conv["note"] = "Grades SIGN (A-D, ✓ = point de bonne pratique) ; la version de poche n'imprime que le grade (evidence_level = null)."
    return conv


all_recs, all_chunks, all_src, all_failed, report, NEG = [], [], [], [], {}, {}
for key, M in D.items():
    pdf_path = os.path.join(batch, f"{key}.pdf")
    pdf = pdfplumber.open(pdf_path)
    raw = open(os.path.join(batch, f"{key}.raw.txt"), encoding="utf-8").read()
    NR = norm(raw)
    items = parse_pregnancy(pdf) if key == "esgo_pregnancy" else parse_adolescent(pdf)
    conv = conventions(key, raw)
    recs, nfail = [], 0
    for k, it in enumerate(items, 1):
        text = join(it["lines"])
        n = norm(text)
        ok = bool(n) and n in NR
        by_line = False
        if not ok and n and all(norm(l) in NR for l in it["lines"]):
            ok = by_line = True
        st = "VERIFIED" if ok else "PARTIALLY_VERIFIED"
        nfail += not ok
        g = it["grade"]
        grade = ("Point de bonne pratique ✓ (ESGO/SIOPE, SIGN)" if g == "GPP" else
                 f"Grade {g} ({'ESGO/INCIP, IDSA-USPHS adapté' if key == 'esgo_pregnancy' else 'ESGO/SIOPE, SIGN'})")
        q = " > ".join(x for x in (it["section"], it["sub"]) if x) or None
        recs.append({
            "recommendation_id": f"{M['doc_id']}-R{k:03d}", "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
            "related_pathology_ids": M["rel"] or None, "specialty": "Oncologie gynécologique", "source_society": "ESGO",
            "source_document_id": M["doc_id"], "document_title": M["title"], "document_version": M["version"],
            "publication_date": M["date"],
            "recommendation_number": f"R{k:03d} (numéro d'ordre attribué à l'extraction ; énoncés non numérotés)",
            "guideline_part": it["section"], "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en",
            "document_remark": "Version de poche (« Pocket Guidelines ») du guideline complet.", "population_concerned": None,
            "inclusion_criteria": None, "exclusion_criteria": None, "diagnostic_criteria": None, "biological_thresholds": None,
            "imaging_criteria": None, "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None,
            "treatment_duration": None, "contraindications": None, "monitoring": None, "follow_up": None,
            "emergency_management": None, "pregnancy_postpartum_specifics": None, "evidence_level": None,
            "recommendation_grade": grade, "grade_definition": conv.get(g), "version_tag": (M["date"] or "")[:4] or None,
            "supersedes": None, "summary_of_findings_ref": None, "divergences": None, "source_url": URL,
            "source_page": f"p. {it['page']} (PDF)",
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": st,
            "verification_method": (("Énoncé lu dans la géométrie du PDF à côté de son grade (" +
                                     ("lettre en marge gauche" if key == "esgo_pregnancy" else "case colorée en marge : rouge + lettre, orange = ✓") +
                                     ") ; texte retrouvé à l'identique dans pdftotext" + (" ligne par ligne" if by_line else "") + ".")
                                    if ok else "Texte non retrouvé à l'identique dans pdftotext : à relire sur le PDF."),
            "licence_note": LIC})
    chunks, groups = [], []
    for r in recs:
        if groups and groups[-1][0] == r["clinical_question"]:
            groups[-1][1].append(r)
        else:
            groups.append((r["clinical_question"], [r]))
    ci = 0
    for q, items_ in groups:
        parts, cur, size = [], [], 0
        for r in items_:
            n_ = len(r["recommendation_text"]) + 40
            if cur and size + n_ > 3200:
                parts.append(cur); cur, size = [], 0
            cur.append(r); size += n_
        parts.append(cur)
        for part in parts:
            ci += 1
            lines = [f"{M['title']} - {q or 'Recommandations'}."]
            for r in part:
                g = r["recommendation_grade"].split(" (")[0]
                lines.append(f"- [{g}] {r['recommendation_text']}")
            pages = sorted({int(re.search(r"\d+", r["source_page"]).group(0)) for r in part})
            chunks.append({"chunk_id": f"{M['doc_id']}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                           "source_society": "ESGO", "source_document_id": M["doc_id"], "document_title": M["title"],
                           "document_version": M["version"], "publication_date": M["date"], "source_url": URL,
                           "source_page": ", ".join(f"p. {p}" for p in pages) + " (PDF)", "domain": "Oncologie gynécologique",
                           "specialty": "Oncologie gynécologique", "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
                           "recommendation_ids": [r["recommendation_id"] for r in part], "clinical_question": q, "language": "en+fr",
                           "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
    pr = next(r for r in recs if re.search(r"\d", r["recommendation_text"]))
    t = pr["recommendation_text"]
    alts = [x for x in (t.replace("should", "should not", 1), re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), t, count=1),
                        t.replace("pregnan", "postpartum", 1)) if norm(x) != norm(t)]
    lines_alt = list(next(it for it in items if join(it["lines"]) == t)["lines"])
    j = next(i for i, l in enumerate(lines_alt) if re.search(r"\d", l))
    lines_alt[j] = re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), lines_alt[j], count=1)
    NEG[M["doc_id"]] = (len(alts), norm(t) in NR and not any(norm(x) in NR for x in alts),
                        not all(norm(l) in NR for l in lines_alt))
    src = {"source_document_id": M["doc_id"], "source_society": "ESGO", "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": URL, "access_date": ACCESS,
           "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
           "status": "version de poche fournie par le responsable du projet le 04/12/2026 ; le guideline complet n'a pas été fourni",
           "supersedes": None, "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
           "strength_convention": conv, "pathology_ids": [M["pid"]],
           "counts": {"recommendations": len(recs), "by_grade": dict(Counter(r["recommendation_grade"].split(" (")[0] for r in recs)),
                      "not_verified": nfail, "chunks": len(chunks)},
           "licence_note": LIC, "extraction_status": "VERIFIED" if nfail == 0 else "PARTIALLY_VERIFIED"}
    report[M["doc_id"]] = src["counts"]
    all_recs += recs; all_chunks += chunks; all_src.append(src)
    all_failed.append({"source_document_id": M["doc_id"], "element": "Tableaux, algorithmes et texte du guideline complet",
                       "source_page": None, "status": "PARTIALLY_VERIFIED",
                       "reason": "Version de poche seulement : énoncés gradés extraits ; tableaux (7 pt) et figures non transcrits.",
                       "source_url": URL})

assert all(v == 1 for v in Counter(r["recommendation_id"] for r in all_recs).values())
assert max(len(c["text"]) for c in all_chunks) < 3700
print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif (n, texte, ligne) :", NEG, "| total", len(all_recs), "recs", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:200])
if DRY:
    if "--show" in sys.argv:
        for s in all_src:
            print(s["source_document_id"], json.dumps(s["strength_convention"], ensure_ascii=False)[:1500])
        for r in all_recs:
            print(r["recommendation_id"], r["recommendation_grade"][:9], r["source_page"], "|", (r["clinical_question"] or "")[:45], "|", r["recommendation_text"])
    sys.exit(0)
assert all(all(v[1:]) for v in NEG.values()), NEG
ids = {s["source_document_id"] for s in all_src}


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids] \
        if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", all_recs)
upsert("clinical_chunks.jsonl", all_chunks)
upsert("source_documents.jsonl", all_src)
upsert("failed_extractions.jsonl", all_failed)
print("écrit")
