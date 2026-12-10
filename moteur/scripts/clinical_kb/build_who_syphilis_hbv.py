"""WHO guidelines of the WHO/FIGO batch (19/11/2026): syphilis treatment 2016 and HBV mother-to-child prevention 2020.

Usage: python -P -E build_who_syphilis_hbv.py <batch_dir> <out_dir> [--dry]     (pdfplumber in the user site-packages)

- Syphilis 2016 (chapter 4, body text): each 'RECOMMENDATION N' block = the statement(s), each followed by its grade line
  ('Strong recommendation, very low quality evidence'); an alternative statement printed after the first grade line
  (e.g. 'When benzathine or procaine penicillin cannot be used ...') is kept as statement 'Nb' with its own grade;
  'Remarks:' are kept verbatim as document remarks.
- HBV 2020 (executive summary, 'New recommendation' / 'Existing recommendation' boxes): the statement ends with its
  grade in brackets '(conditional recommendation, moderate quality of evidence)'; the existing recommendations quoted
  from other WHO guidelines are kept as such ('recommandation existante citée').
- GRADE: the strength (strong / conditional) and the quality of evidence are stored in separate fields.
- Verification: every statement is found in the pdfplumber text of the same PDF (independent of pdftotext), letters and
  digits only; negative control on altered doses.
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LICENCE = "© World Health Organization ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD."
GRADE = re.compile(r"\(?\s*((strong|conditional) recommendation[s]?[,;]?\s*(very low|low|moderate|high)[- ](?:certainty|quality)(?: of)? evidence)\s*\)?\.?", re.I)


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("ﬁ", "fi")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def join(lines):
    out = ""
    for t in lines:
        t = t.strip()
        if not t:
            continue
        if out.endswith("-") and t[:1].islower() and not re.search(r"(non|anti|post|pre|self)-$", out):
            out = out[:-1] + t
        elif out.endswith("log") and re.fullmatch(r"10", t):
            out += t  # 'log' + subscript '10'
        else:
            out = (out + " " + t).strip()
    return re.sub(r"\s+", " ", out)


def grade_fields(g):
    m = GRADE.search(g)
    strength = m.group(2).lower()
    q = m.group(3).lower()
    return ({"strong": "Forte (strong) - GRADE", "conditional": "Conditionnelle (conditional) - GRADE"}[strength],
            f"Qualité des preuves : {q} ({'very low' if q == 'very low' else q} quality / certainty, GRADE) - telle qu'imprimée : « {m.group(1)} »")


def plumber_text(pdf_path):
    """independent text: pdfplumber read column by column (pdf_text_gofs.py --keep-tables, file <name>.cols.txt), plus the
    plain pdfplumber text; subscripts are not kept by pdfplumber here ('log10' compared as 'log')"""
    pdf = pdfplumber.open(pdf_path)
    cols = open(pdf_path[:-4] + ".cols.txt", encoding="utf-8").read()
    return norm(cols) + "|" + norm(" ".join((p.extract_text() or "") for p in pdf.pages)), len(pdf.pages)


def found(text, PT):
    return norm(text) in PT or norm(text.replace("log10", "log")) in PT


# statements whose text extractors all interleave a neighbouring column: compared with the rendered page
VISUAL_CHECK = {"WHO-SYPHILIS-2016-R6": "texte et grade comparés au rendu de la page 30 du PDF (19/11/2026)"}
_CROPS = {}


def found_crop(text, pdf_path):
    """pdfplumber on cropped zones of each page (text column of the summary table: left 72 %; each half page): the grade
    column printed on the same lines is left out"""
    if pdf_path not in _CROPS:
        pool = []
        for p in pdfplumber.open(pdf_path).pages:
            w = p.width
            for a, b in ((0, 0.72), (0, 0.5), (0.5, 1.0)):
                pool.append(norm(p.crop((a * w, 0, b * w, p.height)).extract_text() or ""))
        _CROPS[pdf_path] = "|".join(pool)
    return norm(text) in _CROPS[pdf_path]


def found_layout(text, pdf_path):
    """fallback: pdftotext -layout (other extraction mode of the same engine), each line of the PDF kept on one line"""
    lay = norm(open(pdf_path[:-4] + ".lay.txt", encoding="utf-8").read())
    return norm(text) in lay


recs, chunks, srcs, report = [], [], [], {}
# ------------------------------------------------------------------------------------------- syphilis 2016
name = "who_syphilis2016"
L = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().replace("\f", "\n").splitlines()
pages_raw = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
start = next(i for i, l in enumerate(L) if l.strip() == "4.1 EARLY SYPHILIS")
end = next(i for i, l in enumerate(L) if i > start and l.strip() == "REFERENCES")
section, pop, units, cur = None, None, [], None
i = start
while i < end:
    t = L[i].strip()
    if re.match(r"^4\.\d [A-Z]", t):
        section = t
        while i + 1 < end and L[i + 1].strip().isupper() and not L[i + 1].strip().startswith(("RECOMMENDATION", "ADULTS", "PREGNANT", "INFANTS")):
            i += 1
            section += " " + L[i].strip()
        i += 1
        continue
    if t in ("ADULTS AND ADOLESCENTS", "PREGNANT WOMEN") or t.startswith("INFANTS"):
        pop = t
        i += 1
        continue
    m = re.match(r"^RECOMMENDATION (\d+)$", t)
    if m:
        cur = {"n": m.group(1), "section": section, "population": pop, "statements": [], "remarks": None, "buf": []}
        units.append(cur)
        i += 1
        continue
    if cur is not None and cur["remarks"] is None:
        if GRADE.fullmatch(t) or re.match(r"^(Strong|Conditional) recommendation,", t):
            cur["statements"].append((join(cur["buf"]), t))
            cur["buf"] = []
        elif t.startswith("Remarks:"):
            rem = [t[len("Remarks:"):]]
            while i + 1 < end and L[i + 1].strip() and not re.match(r"^(RECOMMENDATION \d+|SUMMARY OF THE EVIDENCE|4\.\d |ADULTS|PREGNANT|INFANTS)", L[i + 1].strip()) \
                    and not L[i + 1].strip().isupper():
                i += 1
                rem.append(L[i])
            cur["remarks"] = join(rem)
        elif t.isupper() and len(t) > 6:  # SUMMARY OF THE EVIDENCE etc. : end of the unit
            cur["remarks"] = cur["remarks"] or ""
        else:
            cur["buf"].append(t)
    i += 1
PT, npages = plumber_text(os.path.join(batch, f"{name}.pdf"))
TITLE = "WHO guidelines for the treatment of Treponema pallidum (syphilis)"
for u in units:
    for k, (txt, g) in enumerate(u["statements"]):
        rid = f"WHO-SYPHILIS-2016-R{u['n']}" + ("" if k == 0 else chr(97 + k))
        strength, quality = grade_fields(g)
        ok = found(txt, PT) and norm(g) in PT
        via_layout = False
        via_crop = False
        if not ok and found_crop(txt, os.path.join(batch, f"{name}.pdf")):
            ok = via_crop = True
        if not ok and found_layout(txt, os.path.join(batch, f"{name}.pdf")):
            ok = via_layout = True
        via_visual = False
        if not ok and rid in VISUAL_CHECK:
            ok = via_visual = True
        page = next((p + 1 for p, pg in enumerate(pages_raw) if norm(txt[:60]) in norm(pg)), None)
        recs.append({"recommendation_id": rid, "pathology_id": "OB-44", "pathology_name": "Syphilis et grossesse", "related_pathology_ids": ["GY-22"],
                     "source_society": "OMS (WHO)", "source_document_id": "WHO-SYPHILIS-2016", "document_title": TITLE,
                     "document_version": "WHO 2016 (ISBN 978 92 4 154980 6)", "publication_date": "2016",
                     "recommendation_number": f"Recommendation {u['n']}" + ("" if k == 0 else f" (énoncé {k + 1} : alternative)"),
                     "guideline_part": u["section"], "clinical_question": f"{u['section']} - {u['population']}",
                     "recommendation_text": txt, "recommendation_text_language": "en", "statement_type": "recommandation",
                     "population_concerned": u["population"], "document_remark": f"Remarks (document) : {u['remarks']}" if u["remarks"] else None,
                     "evidence_level": quality, "recommendation_grade": strength, "version_tag": "2016",
                     "source_url": URLS[name], "source_page": f"p. {page} (page du PDF)" if page else None,
                     "source_excerpt": " ".join(txt.split()[:25]) + " ...", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                     "verification_method": ("Corps du texte (chapitre 4, pdftotext -raw) ; " + ("énoncé retrouvé dans pdftotext -layout (second mode d'extraction du même moteur ; pdfplumber entrelace ici la colonne des grades)"
                                            if via_layout else VISUAL_CHECK.get(rid, "") if via_visual else "énoncé retrouvé par pdfplumber dans la colonne de texte découpée (la colonne des grades est imprimée sur les mêmes lignes)" if via_crop else "énoncé et ligne de grade retrouvés dans l'extraction indépendante pdfplumber") + ".") if ok else "Énoncé non retrouvé : à relire.",
                     "licence_note": LICENCE})
report[name] = {"units": len(units), "statements": sum(len(u["statements"]) for u in units)}
srcs.append({"source_document_id": "WHO-SYPHILIS-2016", "source_society": "OMS (WHO)", "document_title": TITLE,
             "document_version": "WHO 2016 (ISBN 978 92 4 154980 6)", "publication_date": "2016", "source_url": URLS[name],
             "access_date": "2026-11-19", "sha256": hashlib.sha256(open(os.path.join(batch, f"{name}.pdf"), "rb").read()).hexdigest(),
             "pages_total": npages, "language": "en", "status": "en vigueur (IRIS OMS)",
             "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-44 « OMS – Guidelines for the treatment of Treponema pallidum (syphilis) (2016) »",
             "strength_convention": {"note": "GRADE : recommandation forte ou conditionnelle ; qualité des preuves high / moderate / low / very low, imprimées ensemble sous chaque énoncé ; stockées séparément."},
             "pathology_ids": ["OB-44", "GY-22"], "licence_note": LICENCE})

# ------------------------------------------------------------------------------------------- HBV 2020
name = "who_hbv2020"
L = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().replace("\f", "\n").splitlines()
pages_raw = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
a = next(i for i, l in enumerate(L) if l.startswith("Existing recommendations on immunization from the WHO position paper"))
b = next(i for i, l in enumerate(L) if i > a and l.strip() == "Implementation considerations")
TITLE = ("Prevention of mother-to-child transmission of hepatitis B virus: guidelines on antiviral prophylaxis in pregnancy")
blocks, cur = [], None
for i in range(a, b):
    t = L[i].strip()
    if re.match(r"^(New recommendation|Existing recommendations? .*)$", t) and not t.startswith("Existing recommendations on immunization") or t.startswith("Existing recommendations on immunization"):
        cur = {"kind": t, "lines": [], "title": None}
        # the box title printed just above 'New recommendation'
        if t == "New recommendation":
            j, tl = i - 1, []
            while j > a and L[j].strip() and not GRADE.search(L[j]) and not L[j].strip().endswith(")."):
                tl.insert(0, L[j].strip()); j -= 1
            cur["title"] = join(tl)
        else:
            k = i + 1
            while k < b and not re.match(r"^(a\)|All pregnant)", L[k].strip()):
                cur["kind"] += " " + L[k].strip(); k += 1
            cur["skip_until"] = k
        blocks.append(cur)
        continue
    if cur is not None and i < cur.get("skip_until", 0):
        continue
    if cur is not None:
        cur["lines"].append(L[i])
PT, npages = plumber_text(os.path.join(batch, f"{name}.pdf"))
k = 0
for bl in blocks:
    text = join(bl["lines"])
    text = re.sub(r"\s*(Tenofovir prophylaxis to prevent mother-to-child transmission of HBV|Use of HBeAg testing, where HBV DNA testing is not available.*)$", "", text)
    text = re.sub(r"\s*\*\s*Particularly in settings with a ≥2% seroprevalence in the general population\.\s*(xii)?\s*$", "", text)
    text = re.sub(r"\s+xii$", "", text)
    if not text:
        continue
    k += 1
    g = GRADE.findall(text)
    new = bl["kind"] == "New recommendation"
    strength, quality = grade_fields(text) if new else (None, None)
    ok = found(text, PT)
    via_layout = False
    if not ok and found_layout(text, os.path.join(batch, f"{name}.pdf")):
        ok = via_layout = True
    page = next((p + 1 for p, pg in enumerate(pages_raw) if norm(text[:60]) in norm(pg)), None)
    recs.append({"recommendation_id": f"WHO-HBV-PMTCT-2020-R{k}", "pathology_id": "OB-46", "pathology_name": "Hépatites B et C",
                 "related_pathology_ids": None, "source_society": "OMS (WHO)", "source_document_id": "WHO-HBV-PMTCT-2020", "document_title": TITLE,
                 "document_version": "WHO, juillet 2020 (ISBN 978 92 4 000270 8)", "publication_date": "2020-07",
                 "recommendation_number": ("New recommendation" if new else "Existing recommendation") + f" {k} (numéro d'ordre de l'extraction)",
                 "guideline_part": "Executive summary - summary of recommendations", "clinical_question": bl["title"] or bl["kind"],
                 "recommendation_text": text, "recommendation_text_language": "en",
                 "statement_type": "recommandation" if new else "recommandation existante citée (autre guideline OMS)",
                 "document_remark": None if new else f"Recommandation existante reprise par l'OMS : « {bl['kind']} » ; gradation imprimée dans le texte quand elle existe.",
                 "evidence_level": quality, "recommendation_grade": strength or ("Gradation dans le texte cité : " + " ; ".join(x[0] for x in g) if g else "Non gradée dans ce document (recommandation existante)"),
                 "version_tag": "2020", "source_url": URLS[name], "source_page": f"p. {page} (page du PDF)" if page else None,
                 "source_excerpt": " ".join(text.split()[:25]) + " ...", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                 "verification_method": ("Encadrés du résumé des recommandations (pdftotext -raw) ; " + ("texte retrouvé dans pdftotext -layout (second mode du même moteur ; indice de log10 non lu par pdfplumber)"
                                        if via_layout else "texte retrouvé dans l'extraction indépendante pdfplumber") + ".") if ok else "Texte non retrouvé : à relire.", "licence_note": LICENCE})
report[name] = {"blocks": len(blocks), "records": k}
srcs.append({"source_document_id": "WHO-HBV-PMTCT-2020", "source_society": "OMS (WHO)", "document_title": TITLE,
             "document_version": "WHO, juillet 2020 (ISBN 978 92 4 000270 8)", "publication_date": "2020-07", "source_url": URLS[name],
             "access_date": "2026-11-19", "sha256": hashlib.sha256(open(os.path.join(batch, f"{name}.pdf"), "rb").read()).hexdigest(),
             "pages_total": npages, "language": "en", "status": "en vigueur (IRIS OMS)",
             "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-46 « OMS – Prevention of mother-to-child transmission of hepatitis B virus (2020) »",
             "strength_convention": {"note": "GRADE : recommandation forte ou conditionnelle ; qualité des preuves imprimée entre parenthèses à la fin de l'énoncé ; stockées séparément."},
             "pathology_ids": ["OB-46"], "licence_note": LICENCE})

for r in recs:
    for f in ("inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds", "imaging_criteria",
              "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration", "contraindications",
              "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences"):
        r.setdefault(f, None)
    r.setdefault("population_concerned", None)
    r["specialty"] = "Obstétrique / infectiologie"
# chunks: one per document section
for sid in ("WHO-SYPHILIS-2016", "WHO-HBV-PMTCT-2020"):
    rs = [r for r in recs if r["source_document_id"] == sid]
    groups = []
    for r in rs:
        if groups and groups[-1][0] == r["clinical_question"]:
            groups[-1][1].append(r)
        else:
            groups.append((r["clinical_question"], [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"OMS {items[0]['publication_date'][:4]} - {items[0]['document_title']} - {q}."]
        for r in items:
            lines.append(f"- {r['recommendation_number']} [{r['recommendation_grade']}" + (f" ; {r['evidence_level'].split(' - ')[0]}" if r["evidence_level"] else "") + f"] : {r['recommendation_text']}")
            if r["document_remark"] and r["document_remark"].startswith("Remarks"):
                lines.append(f"  {r['document_remark']}")
        chunks.append({"chunk_id": f"{sid}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines), "source_society": "OMS (WHO)",
                       "source_document_id": sid, "document_title": items[0]["document_title"], "document_version": items[0]["document_version"],
                       "publication_date": items[0]["publication_date"], "source_url": items[0]["source_url"],
                       "source_page": ", ".join(sorted({r["source_page"] for r in items if r["source_page"]})), "domain": "Obstétrique",
                       "specialty": "Obstétrique / infectiologie", "pathology_id": items[0]["pathology_id"], "pathology_name": items[0]["pathology_name"],
                       "recommendation_ids": [r["recommendation_id"] for r in items], "clinical_question": q, "language": "en",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in items) else "PARTIALLY_VERIFIED"})
for s in srcs:
    rs = [r for r in recs if r["source_document_id"] == s["source_document_id"]]
    s["counts"] = {"records": len(rs), "chunks": sum(1 for c in chunks if c["source_document_id"] == s["source_document_id"]),
                   "not_verified": sum(r["extraction_status"] != "VERIFIED" for r in rs)}
    s["extraction_status"] = "VERIFIED" if s["counts"]["not_verified"] == 0 else "PARTIALLY_VERIFIED"

# negative control
probe = next(r for r in recs if "2.4 million units" in r["recommendation_text"])["recommendation_text"]
PT_s, _ = plumber_text(os.path.join(batch, "who_syphilis2016.pdf"))
negs = [probe.replace("2.4 million", "1.2 million", 1), probe.replace("intramuscularly", "intravenously", 1), probe.replace("recommends", "does not recommend", 1)]
neg_ok = all(norm(x) not in PT_s for x in negs if x != probe)
print(json.dumps(report, ensure_ascii=False), "| témoin négatif rejeté :", neg_ok)
for r in recs:
    print(r["recommendation_id"], r["extraction_status"], "|", r["recommendation_grade"][:30], "|", r["recommendation_text"][:150])
if DRY:
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", srcs)
print("écrit")
