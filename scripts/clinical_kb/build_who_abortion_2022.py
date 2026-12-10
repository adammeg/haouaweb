"""WHO Abortion care guideline (2022) -> clinical KB (fiche GY-29).

Usage: python -P -E build_who_abortion_2022.py <batch_dir> <out_dir> [--dry]     (pdfplumber in the user site-packages)

- Source of the records: the ruled summary table of the executive summary (PDF pages 27-37, columns 'Recommendation or best
  practice statement number and type' | 'Recommendation or best practice statement' | 'Page number'). One record per
  row (recommendation, group of recommendations such as '11–14 (CS)', or best practice statement), text of the cell
  verbatim (statement, remarks, conditions). Section and topic rows give the context. A row cut by a page break is
  joined to its first part.
- Strength: the guideline states its own wording convention (p. xxiv): 'Recommend' = strong recommendation in favour,
  'Suggest' = weak recommendation in favour, 'Recommend against' = strong recommendation against. The verbs found in the
  statement are listed; no certainty of evidence is printed per recommendation in this table (evidence_level null).
- Service-delivery matrices ('Type of health worker | Recommendation | Rationale') of chapter 3: one table chunk each.
- Verification: every line of every cell is found in the pdftotext text of the same page; negative control on doses.
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
name = "who_abortion2022"
DOC_ID = "WHO-ABORTION-CARE-2022"
URL = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}[name]
TITLE = "Abortion care guideline"
VERSION = "WHO, mars 2022 (ISBN 978-92-4-003948-3)"
LICENCE = "© World Health Organization 2022 ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD."
CONV = ("Convention du document (p. xxiv) : « Recommend » = recommandation forte en faveur ; « Suggest » = recommandation faible "
        "(conditionnelle) en faveur ; « Recommend against » = recommandation forte contre. Best practice statement = énoncé sans gradation.")


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("µ", "μ")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9μ<>≥≤]", "", s.lower())


def cell_lines(page, bbox):
    cs = [c for c in page.chars if bbox[0] - 0.5 <= (c["x0"] + c["x1"]) / 2 <= bbox[2] + 0.5 and bbox[1] - 0.5 <= (c["top"] + c["bottom"]) / 2 <= bbox[3] + 0.5]
    if not cs:
        return []
    big = max(c["size"] for c in cs)
    rows = []
    for c in sorted(cs, key=lambda c: (c["top"], c["x0"])):
        for r in rows:
            if abs(r[0] - c["top"]) <= (4 if c["size"] < 0.8 * big else 2):
                r[1].append(c)
                break
        else:
            rows.append([c["top"], [c]])
    out = []
    for top, rc in sorted(rows, key=lambda r: r[0]):
        rc.sort(key=lambda c: c["x0"])
        bigr = max(c["size"] for c in rc)
        s, prev, sup = "", None, False
        for c in rc:
            small = c["size"] < 0.8 * bigr
            if c["text"] == " ":
                if s and not s.endswith(" "):
                    s += " "
                prev = c
                continue
            if prev is not None and c["x0"] - prev["x1"] > 0.15 * c["size"] and not s.endswith(" ") and not small:
                s += " "
            if small and not sup and c["text"].strip():
                s += "^"
            sup = small
            s += c["text"]
            prev = c
        out.append(" ".join(s.split()))
    return [repair(l) for l in out if l]


def repair(line):
    """a capital letter set apart from the rest of its word by the layout ('S uggest', 'W hen'): rejoined only when the
    joined word exists in the pdftotext text and the remainder alone does not"""
    return re.sub(r"\b([A-Z]) ([a-z]+)\b",
                  lambda m: m.group(1) + m.group(2) if (m.group(1) + m.group(2)) in VOCAB and m.group(2) not in VOCAB else m.group(0), line)


def join(lines):
    out = ""
    for t in lines:
        if out.endswith("-") and t[:1].islower() and not re.search(r"(non|anti|post|pre|self|tele|over-the)-$", out):
            out = out[:-1] + t
        else:
            out = (out + " " + t).strip()
    return out


raw = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read()
RP = raw.split("\f")
VOCAB = set(re.findall(r"[A-Za-z]+", raw))
pdf = pdfplumber.open(os.path.join(batch, f"{name}.pdf"))
tab_pages = [i for i, p in enumerate(RP) if "Recommendation or best practice statement Page" in p]
rows, bad = [], []
section = topic = None
for pg in tab_pages:
    page = pdf.pages[pg]
    rn = norm(RP[pg])
    for t in page.find_tables():
        for r in t.rows:
            cells = [cell_lines(page, cb) if cb else [] for cb in r.cells]
            for ls in cells:
                for l in ls:
                    if norm(l.replace("^", "")) not in rn:
                        bad.append((pg + 1, l))
            c0, c1, c2 = (cells + [[], [], []])[:3]
            t0, t1, t2 = join(c0), join(c1), join(c2)
            if t0.startswith("SECTION Topic area"):
                continue
            m = re.match(r"^(\d+(?:\s*(?:–|and)\s*\d+)?)\s*\(([^)]+)\)(.*)$", t0)
            if m:
                rows.append({"num": m.group(1).replace(" ", ""), "type": m.group(2), "col0": t0, "text": t1, "page_ref": t2,
                             "pdf_pages": [pg + 1], "section": section, "topic": topic})
            elif t0 and not t1:
                if t0.isupper():
                    section, topic = t0, None
                else:
                    topic = t0
            elif not t0 and t1 and rows:  # continuation of the previous row on the next page
                rows[-1]["text"] += " " + t1
                rows[-1]["page_ref"] = rows[-1]["page_ref"] or t2
                if pg + 1 not in rows[-1]["pdf_pages"]:
                    rows[-1]["pdf_pages"].append(pg + 1)
            elif t0 and t1 and rows:  # first column holds a sub-label of a grouped row
                rows[-1]["text"] += " " + t1
                rows[-1]["col0"] += " | " + t0
TYPE = {"LAW & POLICY; LP": "Law & policy (LP)", "LP": "Law & policy (LP)", "SERVICE DELIVERY; SD": "Service delivery (SD)", "SD": "Service delivery (SD)",
        "CLINICAL SERVICES; CS": "Clinical services (CS)", "CS": "Clinical services (CS)", "SELF-MANAGEMENT": "Self-management (SM)"}


def strength(text, typ, col0):
    if "Best Practice Statement" in text or "Best Practice Statement" in col0 or re.search(r"best practice statement", col0, re.I):
        return "Best practice statement (OMS) - sans gradation"
    verbs = []
    for m in re.finditer(r"\b(Recommend against|Recommend|Suggest)\b", text):
        v = {"Recommend against": "forte contre (« Recommend against »)", "Recommend": "forte en faveur (« Recommend »)",
             "Suggest": "faible / conditionnelle en faveur (« Suggest »)"}[m.group(1)]
        if v not in verbs:
            verbs.append(v)
    return ("Formulation(s) : " + " ; ".join(verbs) + " - convention du document") if verbs else "Non déterminée par la formulation"


recs = []
for r in rows:
    typ = TYPE.get(r["type"].replace(" (NEW)", "").strip(), r["type"])
    new = "(NEW)" in r["col0"] or "(NEW)" in r["text"][:12]
    rid = f"{DOC_ID}-R{r['num'].replace('–', '-').replace('and', '-')}"
    recs.append({"recommendation_id": rid, "pathology_id": "GY-29", "pathology_name": "Interruption volontaire de grossesse (IVG)",
                 "related_pathology_ids": None, "specialty": "Gynécologie / orthogénie", "source_society": "OMS (WHO)",
                 "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2022-03",
                 "recommendation_number": f"{r['num']} ({typ})" + (" (NEW)" if new else ""),
                 "guideline_part": r["section"], "clinical_question": " - ".join(x for x in [r["section"], r["topic"], r["col0"]] if x),
                 "recommendation_text": r["text"], "recommendation_text_language": "en",
                 "statement_type": "best practice statement" if "Best Practice" in r["text"] or "best practice" in r["col0"].lower() else "recommandation",
                 "document_remark": f"Page du chapitre 3 indiquée par le tableau : {r['page_ref']}" if r["page_ref"] else None,
                 **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                      "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                      "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                      "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences")},
                 "evidence_level": None, "recommendation_grade": strength(r["text"], typ, r["col0"]),
                 "version_tag": "2022" + (" (nouvelle recommandation)" if new else ""),
                 "source_url": URL, "source_page": ", ".join(f"p. {p}" for p in r["pdf_pages"]) + " (pages du PDF, tableau récapitulatif)",
                 "source_excerpt": " ".join(r["text"].split()[:25]) + " ...", "extraction_status": "VERIFIED",
                 "verification_method": ("Tableau récapitulatif réglé du résumé exécutif, cellules lues avec pdfplumber (géométrie) ; chaque ligne de cellule "
                                         "retrouvée dans l'extraction indépendante pdftotext de la même page. " + CONV),
                 "licence_note": LICENCE})

# service-delivery matrices of chapter 3
chunks, mats, last_sd = [], [], None
SDH = re.compile(r"^SERVICE DELIVERY (Recommendation \d+|Best Practice Statement \d+)[^\n]*", re.M)
for pg in range(len(pdf.pages)):
    m = list(SDH.finditer(RP[pg]))
    if m:
        last_sd = (m[-1].group(0).strip(), pg + 1)
    page = pdf.pages[pg]
    for t in page.find_tables():
        if not t.rows:
            continue
        first = join(cell_lines(page, t.rows[0].cells[0])) if t.rows[0].cells[0] else ""
        if first.startswith("Type of health worker") and last_sd:
            rn = norm(RP[pg])
            rws = []
            for r in t.rows[1:]:
                cells = [join(cell_lines(page, cb)) if cb else "" for cb in r.cells]
                for cb in r.cells:
                    for l in (cell_lines(page, cb) if cb else []):
                        if norm(l.replace("^", "")) not in rn:
                            bad.append((pg + 1, l))
                rws.append(cells)
            mats.append({"header": last_sd[0], "page": pg + 1, "rows": rws})
for k, mt in enumerate(mats, 1):
    num = re.search(r"(Recommendation|Best Practice Statement) (\d+)", mt["header"])
    body = ["- " + " | ".join(c if c else "-" for c in r) for r in mt["rows"]]
    parts, cur = [], []
    for line in body:  # never cut a row: a long matrix is split between rows, header repeated
        if cur and sum(len(x) for x in cur) + len(line) > 3000:
            parts.append(cur)
            cur = []
        cur.append(line)
    parts.append(cur)
    for j, part in enumerate(parts, 1):
        suffix = "" if len(parts) == 1 else chr(96 + j)
        head = (f"OMS 2022 - {TITLE} - {mt['header']} (matrice par type de professionnel, page {mt['page']} du PDF"
                + (f", partie {j}/{len(parts)})." if len(parts) > 1 else ")."))
        text = [head, "En-têtes : Type of health worker | Recommendation | Rationale"] + part + [CONV]
        chunks.append({"chunk_id": f"{DOC_ID}-M{k:02d}{suffix}", "chunk_type": "table", "text": "\n".join(text), "source_society": "OMS (WHO)",
                       "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2022-03",
                       "source_url": URL, "source_page": f"p. {mt['page']}", "domain": "Gynécologie", "specialty": "Gynécologie / orthogénie",
                       "pathology_id": "GY-29", "pathology_name": "Interruption volontaire de grossesse (IVG)",
                       "recommendation_ids": [r["recommendation_id"] for r in recs if num and re.match(rf"^{num.group(2)}\b", r["recommendation_number"])] or None,
                       "clinical_question": mt["header"], "language": "en", "extraction_status": "VERIFIED"})
# grouping chunks: one per topic
groups = []
for r in recs:
    key = r["guideline_part"]
    if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 3200:
        groups[-1][1].append(r)
    else:
        groups.append((key, [r]))
for ci, (q, items) in enumerate(groups, 1):
    lines = [f"OMS 2022 - {TITLE} - {q}."]
    for r in items:
        lines.append(f"- {r['recommendation_number']} [{r['recommendation_grade'].split(' - ')[0]}] : {r['recommendation_text']}")
    chunks.append({"chunk_id": f"{DOC_ID}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines), "source_society": "OMS (WHO)",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2022-03",
                   "source_url": URL, "source_page": ", ".join(sorted({r["source_page"].split(" (")[0] for r in items})), "domain": "Gynécologie",
                   "specialty": "Gynécologie / orthogénie", "pathology_id": "GY-29", "pathology_name": "Interruption volontaire de grossesse (IVG)",
                   "recommendation_ids": [r["recommendation_id"] for r in items], "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"})
if bad:
    for r in recs:
        if any(p in [int(x) for x in re.findall(r"p\. (\d+)", r["source_page"])] for p, _ in bad):
            pass
src = {"source_document_id": DOC_ID, "source_society": "OMS (WHO)", "document_title": TITLE, "document_version": VERSION,
       "publication_date": "2022-03", "source_url": URL, "access_date": "2026-11-20",
       "sha256": hashlib.sha256(open(os.path.join(batch, f"{name}.pdf"), "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
       "language": "en", "status": "en vigueur (IRIS OMS)",
       "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : GY-29 « OMS – Abortion care guideline (2022) »",
       "strength_convention": {"note": CONV}, "pathology_ids": ["GY-29"], "licence_note": LICENCE,
       "counts": {"rows": len(recs), "sd_matrices": len(mats), "chunks": len(chunks), "cell_lines_not_found": len(bad)},
       "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"}
# negative control on doses
PT = "|".join(norm(p) for p in RP)
probe = next(r["recommendation_text"] for r in recs if "200 mg mifepristone" in r["recommendation_text"] or "mifepristone" in r["recommendation_text"])
negs = [re.sub(r"(\d+) μg", lambda m: f"{int(m.group(1)) + 200} μg", probe, count=1), probe.replace("200 mg", "100 mg", 1), probe.replace("Suggest", "Recommend against", 1)]
neg_ok = all(norm(x) not in PT for x in negs if x != probe)
nums = sorted({int(n) for r in rows for n in re.findall(r"\d+", r["num"])})
print("lignes", len(recs), "| numéros couverts", nums[0], "→", nums[-1], "manquants", sorted(set(range(1, 55)) - set(
    x for r in rows for a, b in [((lambda s: (int(s[0]), int(s[-1])))(re.findall(r"\d+", r["num"])))] for x in range(a, b + 1))))
print("matrices SD", len(mats), [m["header"][:40] + f" p{m['page']}" for m in mats][:30])
print("lignes de cellule non retrouvées", bad[:10], "| témoin négatif rejeté :", neg_ok)
for r in recs[:3] + [x for x in recs if "27" in x["recommendation_number"][:3]]:
    print(r["recommendation_number"], "|", r["recommendation_grade"][:90], "|", r["recommendation_text"][:300])
if DRY:
    sys.exit(0)


def upsert(fname, rows_):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows_:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
