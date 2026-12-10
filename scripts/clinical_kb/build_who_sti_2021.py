"""WHO Guidelines for the management of symptomatic sexually transmitted infections (2021) -> clinical KB.

Usage: python -P -E build_who_sti_2021.py <batch_dir> <out_dir> [--dry]     (pdfplumber in the user site-packages)

- Chapter 1 'Summary of recommendations' (sections 1.1-1.5): each statement is printed with its grade in a side cell:
  '(Strong recommendation; moderate-certainty evidence)', '(Conditional recommendation; low-certainty evidence)' or
  'Good practice statement'. In pdftotext -raw the side cell follows the statement, so a unit = the text between two
  grade cells (setting headers such as 'Settings with quality-assured molecular testing ...' stay in the unit). Bullet
  lines printed after the page break that continue a list end up after the grade cell: they are given back to it.
- Treatment tables 3-8 (ruled): cells read with pdfplumber (cell geometry gives the pairing), lines of each cell kept in
  order; every cell line must be found in the pdftotext text of the page.
- GRADE strength and certainty in separate fields. Verification: every bullet / sentence of a unit is found in an
  independent pdfplumber text (plain or cropped columns).
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
name = "who_sti2021"
DOC_ID = "WHO-STI-SYMPTOMATIC-2021"
URL = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}[name]
TITLE = "Guidelines for the management of symptomatic sexually transmitted infections"
VERSION = "WHO, juin 2021 (ISBN 978-92-4-002416-8)"
LICENCE = "© World Health Organization 2021 ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD."
SECTION_PID = {"1.1": ("GY-22", None), "1.2": ("GY-20", ["GY-22"]), "1.3": ("GY-21", ["GY-22"]), "1.4": ("GY-22", None), "1.5": ("GY-22", None)}
PNAMES = {"GY-22": "Infections sexuellement transmissibles : dépistage et traitement", "GY-20": "Vulvovaginites, cervicites, vaginose bactérienne",
          "GY-21": "Infections génitales hautes et abcès tubo-ovarien"}
TABLE_PID = {3: "GY-22", 4: "GY-20", 5: "GY-20", 6: "GY-21", 7: "GY-22", 8: "GY-22"}


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def join(lines):
    out = ""
    for t in lines:
        t = t.strip()
        if not t:
            continue
        if out.endswith("-") and t[:1].islower() and not re.search(r"(non|anti|post|pre|self|point-of)-$", out):
            out = out[:-1] + t
        elif out.endswith("/") or t.startswith("/"):
            out += t
        else:
            out = (out + " " + t).strip()
    return out


raw = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read()
L = raw.replace("\f", "\n").splitlines()
a = next(i for i, l in enumerate(L) if l.strip() == "1.1 Recommendations for the management")
b = next(i for i, l in enumerate(L) if l.strip().startswith("2. INTRODUCTION AND OVERVIEW"))
FURN = re.compile(r"^(\d{1,3}|1\.|Summary of recommendations|\d* ?Guidelines for the management of symptomatic sexually transmitted infections ?\d*)$")
lines = [l.strip() for l in L[a:b] if l.strip() and not FURN.match(l.strip())]
GSTART = re.compile(r"^\((Strong|Conditional)$|^\((Strong|Conditional) recommendation")
units, cur, section, i = [], [], None, 0
while i < len(lines):
    t = lines[i]
    m = re.match(r"^(1\.[1-5]) Recommendations for the management", t)
    if m:
        section = t
        while i + 1 < len(lines) and not re.match(r"^(For |WHO |Settings|In |People)", lines[i + 1]) and len(section) < 140:
            i += 1
            section += " " + lines[i]
        sec_n = m.group(1)
        cur = []
        i += 1
        continue
    if GSTART.match(t):
        g = [t]
        while not g[-1].endswith(")") and i + 1 < len(lines):
            i += 1
            g.append(lines[i])
        units.append({"section": section, "sec": sec_n, "lines": cur, "grade": join(g)})
        cur = []
        i += 1
        continue
    if t == "Good practice" and i + 1 < len(lines) and lines[i + 1] == "statement":
        units.append({"section": section, "sec": sec_n, "lines": cur, "grade": "Good practice statement"})
        cur = []
        i += 2
        # bullets continued after the page break belong to the previous unit
        while i < len(lines) and (lines[i].startswith("•") or lines[i][:1].islower()) and units[-1]["lines"] and units[-1]["lines"][-1] != "":
            units[-1]["lines"].append(lines[i])
            i += 1
        continue
    cur.append(t)
    i += 1

pdf = pdfplumber.open(os.path.join(batch, f"{name}.pdf"))
# control text limited to the pages of chapter 1 (PDF pages holding lines a..b of the raw text)
pg_a = raw[:raw.find(L[a])].count("")
pg_b = raw[:raw.find(L[b])].count("")
POOL = []
for p in pdf.pages[max(0, pg_a - 1):pg_b + 2]:
    w = p.width
    POOL.append(norm(p.extract_text() or ""))
    for x0, x1 in ((0, 0.7), (0, 0.5), (0.5, 1.0)):
        POOL.append(norm(p.crop((x0 * w, 0, x1 * w, p.height)).extract_text() or ""))
POOL = "|".join(POOL)


def pieces(text):
    return [re.sub(r"^\d+\.\s+", "", x.strip()) for x in re.split(r"\s*•\s*|(?<=[.;:])\s+(?=\d\.\s)|(?<=\.)\s+(?=[A-Z])", text) if len(norm(x)) > 12]


recs, report = [], []
for k, u in enumerate(units, 1):
    text = join(u["lines"])
    ps = pieces(text)
    miss = [x for x in ps if norm(x) not in POOL]
    ok = not miss
    g = u["grade"]
    m = re.search(r"(Strong|Conditional) recommendation;?\s*(very low|low|moderate|high)[- ]+certainty evidence", g.replace("- ", "-").replace("-\n", "-"), re.I)
    if g == "Good practice statement":
        strength, quality, st = "Good practice statement (OMS) - pas de gradation GRADE", None, "énoncé de bonne pratique"
    else:
        gg = re.sub(r"\s+", " ", g).replace("moderate- certainty", "moderate-certainty").replace("low- certainty", "low-certainty")
        m = re.search(r"(Strong|Conditional) recommendations?[;,]? (very low|low|moderate|high)[- ]?certainty evidence", gg, re.I)
        if m is None:
            raise SystemExit(f"grade non reconnu : {gg!r} (unité {k})")
        strength = {"strong": "Forte (strong) - GRADE", "conditional": "Conditionnelle (conditional) - GRADE"}[m.group(1).lower()]
        quality = f"Certitude des preuves : {m.group(2).lower()} (GRADE) - telle qu'imprimée : « {gg.strip('()')} »"
        st = "recommandation"
    pid, rel = SECTION_PID[u["sec"]]
    probe_txt = ps[0] if ps else text  # first bullet / sentence (a unit may start with a list number or a setting header)
    page = next((p + 1 for p, pg in enumerate(raw.split("\f")) if norm(probe_txt[:50]) in norm(pg)), None)
    if page is None:
        raise SystemExit(f"page introuvable pour l'unité {k}")
    recs.append({"recommendation_id": f"{DOC_ID}-S{u['sec'][-1]}-{k:02d}", "pathology_id": pid, "pathology_name": PNAMES[pid], "related_pathology_ids": rel,
                 "specialty": "Gynécologie / infectiologie", "source_society": "OMS (WHO)", "source_document_id": DOC_ID, "document_title": TITLE,
                 "document_version": VERSION, "publication_date": "2021-06",
                 "recommendation_number": f"Section {u['sec']}, énoncé {k} (numéro d'ordre attribué à l'extraction)",
                 "guideline_part": "1. Summary of recommendations", "clinical_question": u["section"], "recommendation_text": text,
                 "recommendation_text_language": "en", "statement_type": st, "document_remark": None,
                 **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                      "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                      "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                      "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences")},
                 "evidence_level": quality, "recommendation_grade": strength, "version_tag": "2021",
                 "source_url": URL, "source_page": f"p. {page} (page du PDF)" if page else None,
                 "source_excerpt": " ".join(text.split()[:25]) + " ...", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                 "verification_method": (f"Chapitre 1 (pdftotext -raw), grade lu dans la cellule latérale ; chacun des {len(ps)} segments (puces, phrases) retrouvé "
                                         "dans l'extraction indépendante pdfplumber (page entière ou colonne découpée).") if ok else
                                        "Segments non retrouvés dans pdfplumber : " + " | ".join(x[:60] for x in miss),
                 "licence_note": LICENCE})
    report.append((k, u["sec"], g[:30], len(ps), len(miss)))

# ---------------------------------------------------------------- treatment tables 3-8
raw_pages = raw.split("\f")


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
            if small and not sup:
                s += "^"
            sup = small
            s += c["text"]
            prev = c
        out.append(" ".join(s.split()))
    return [l for l in out if l]


chunks, tab_report = [], []
for n in (3, 4, 5, 6, 7, 8):
    pno = next(i + 1 for i, p in enumerate(raw_pages) if re.search(rf"^Table {n}\. ", p, re.M))
    cap = re.search(rf"^Table {n}\. [^\n]+", raw_pages[pno - 1], re.M).group(0)
    rn = norm(raw_pages[pno - 1])
    pages_used = [pno]
    rows, bad = [], []
    for pp in (pno,):  # no table of this guideline continues on the next page (checked 19/11/2026)
        page = pdf.pages[pp - 1]
        tbs = [t for t in page.find_tables() if (t.bbox[2] - t.bbox[0]) * (t.bbox[3] - t.bbox[1]) > 20000 and len(t.rows) > 2
               and not (t.bbox[0] < 5 and t.bbox[1] < 5)]  # the page frame is detected as a table: left out
        if not tbs:
            continue
        if pp != pno and not re.search(r"^Table \d+\.", raw_pages[pp - 1], re.M) is None and re.search(rf"^Table {n + 1}\.", raw_pages[pp - 1], re.M):
            continue
        if pp != pno:
            # continuation page: only if it starts with the same table (no other caption before the table)
            if re.search(r"^Table \d+\.", raw_pages[pp - 1], re.M):
                continue
            pages_used.append(pp)
        tb = max(tbs, key=lambda t: len(t.rows))
        rnp = norm(raw_pages[pp - 1])
        for row in tb.rows:
            cells = []
            for cb in row.cells:
                ls = cell_lines(page, cb) if cb else []
                for l in ls:
                    if norm(l.replace("^", "")) not in rnp:
                        bad.append(l)
                cells.append(" / ".join(ls))
            if any(cells) and not (len([c for c in cells if c]) == 1 and re.fullmatch(r"\d{1,3}", next(c for c in cells if c))):
                rows.append(cells)
    foot = [l for l in raw_pages[pno - 1].splitlines() if re.match(r"^[a-e] [A-Z]", l.strip())]
    text = [f"OMS 2021 - {TITLE} - {cap} (page {', '.join(map(str, pages_used))} du PDF)."]
    for r in rows:
        text.append("- " + " | ".join(c if c else "-" for c in r))
    if foot:
        text.append("Notes du tableau : " + " ".join(foot))
    text.append("Dans une cellule, les éléments séparés par « / » se lisent dans l'ordre, ligne par ligne.")
    if any("500 gram" in c for r in rows for c in r):
        text.append("Note d'extraction : « Azithromycin 500 gram » est imprimé tel quel dans la source (probable coquille pour 500 mg, à lire avec la "
                    "posologie du tableau 3 : « Azithromycin 500 mg, orally on day 1, 250 mg daily on days 2–5 ») ; texte conservé sans correction.")
    pid = TABLE_PID[n]
    chunks.append({"chunk_id": f"{DOC_ID}-T{n}", "chunk_type": "table", "text": "\n".join(text), "source_society": "OMS (WHO)",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2021-06",
                   "source_url": URL, "source_page": ", ".join(f"p. {p}" for p in pages_used), "domain": "Gynécologie",
                   "specialty": "Gynécologie / infectiologie", "pathology_id": pid, "pathology_name": PNAMES[pid], "recommendation_ids": None,
                   "clinical_question": cap, "language": "en", "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED",
                   "verification": {"cell_lines_not_found_in_pdftotext": bad}})
    tab_report.append((n, pages_used, len(rows), len(bad)))

# grouping chunks of the recommendations
groups = []
for r in recs:
    if groups and groups[-1][0] == r["clinical_question"] and sum(len(x["recommendation_text"]) for x in groups[-1][1]) < 2200:
        groups[-1][1].append(r)
    else:
        groups.append((r["clinical_question"], [r]))
for ci, (q, items) in enumerate(groups, 1):
    lines_ = [f"OMS 2021 - {TITLE} - {q}."]
    for r in items:
        lab = r["recommendation_grade"].split(" - ")[0] + (" ; " + r["evidence_level"].split(" (GRADE)")[0] if r["evidence_level"] else "")
        lines_.append(f"- [{lab}] {r['recommendation_text']}")
    chunks.append({"chunk_id": f"{DOC_ID}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines_), "source_society": "OMS (WHO)",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2021-06",
                   "source_url": URL, "source_page": ", ".join(sorted({r["source_page"] for r in items if r["source_page"]})), "domain": "Gynécologie",
                   "specialty": "Gynécologie / infectiologie", "pathology_id": items[0]["pathology_id"], "pathology_name": items[0]["pathology_name"],
                   "recommendation_ids": [r["recommendation_id"] for r in items], "clinical_question": q, "language": "en",
                   "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in items) else "PARTIALLY_VERIFIED"})
src = {"source_document_id": DOC_ID, "source_society": "OMS (WHO)", "document_title": TITLE, "document_version": VERSION,
       "publication_date": "2021-06", "source_url": URL, "access_date": "2026-11-19",
       "sha256": hashlib.sha256(open(os.path.join(batch, f"{name}.pdf"), "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
       "language": "en", "status": "en vigueur (IRIS OMS)",
       "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : GY-22 « OMS – Guidelines for the management of symptomatic sexually transmitted infections (2021) »",
       "strength_convention": {"note": "GRADE : recommandation forte ou conditionnelle et certitude des preuves (cellule latérale) ; « Good practice statement » sans gradation. Stockées séparément."},
       "pathology_ids": ["GY-20", "GY-21", "GY-22"], "licence_note": LICENCE,
       "counts": {"statements": len(recs), "tables": len(tab_report), "chunks": len(chunks), "not_verified": sum(r["extraction_status"] != "VERIFIED" for r in recs)},
       "extraction_status": "VERIFIED"}
# negative control
probe = next(r["recommendation_text"] for r in recs if "21" in r["recommendation_text"] or "three days" in r["recommendation_text"])
negs = [probe.replace("21 days", "14 days", 1), probe.replace("three days", "seven days", 1), probe.replace("recommends", "does not recommend", 1)]
neg_ok = all(any(norm(x) not in POOL for x in pieces(n)) for n in negs if n != probe)
print("unités", len(recs), "| non vérifiées", src["counts"]["not_verified"], "| témoin négatif rejeté :", neg_ok)
for r in report:
    print("  ", r)
print("tableaux", tab_report)
for r in recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["verification_method"][:300])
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


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
