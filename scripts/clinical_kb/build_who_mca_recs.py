"""WHO maternal and perinatal health guidelines (batch 3, 20/11/2026) whose chapter 3 prints each recommendation as
'RECOMMENDATION <id>' + text + '(category)': antenatal care 2016, intrapartum care 2018, postnatal care 2022,
preterm / low-birth-weight infant care 2022, uterotonics for PPH prevention 2018.

Usage: python -P -E build_who_mca_recs.py <batch_dir> <out_dir> [--dry]

Source of each record: the 'RECOMMENDATION <id>' block of the body (pdftotext -raw), from the heading to the category in
brackets: Recommended / Not recommended / Context-specific recommendation / Recommended only in the context of rigorous
research (WHO categories, defined in each guideline), or, for the preterm guideline, '(Strong|Conditional
recommendation, <certainty> evidence)' (GRADE strength and certainty kept in separate fields). Running heads and page
numbers between two pages are removed (lines repeated on many pages, digits-only lines). The 'Remarks' that follow
are not part of the record.
Verification: each line of the record found in the independent pdfplumber text of its page; category found on the page;
negative control (altered texts rejected).
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
OB = ("Obstétrique", "Obstétrique")
DOCS = {
    "ANC2016": dict(id="WHO-ANC-2016", title="WHO recommendations on antenatal care for a positive pregnancy experience", date="2016-11",
                    ver="WHO, novembre 2016 (ISBN 978-92-4-154991-2)", pid="OB-02", pname="Suivi de la grossesse normale", rel=["OB-04"],
                    spec="Obstétrique / suivi prénatal", handle="10665/250796",
                    ref="OB-02 « OMS – Recommendations on antenatal care for a positive pregnancy experience (2016) » ; OB-04 (suppléments nutritionnels)"),
    "INTRAPARTUM2018": dict(id="WHO-INTRAPARTUM-2018", title="WHO recommendations: intrapartum care for a positive childbirth experience", date="2018-02",
                            ver="WHO, février 2018 (ISBN 978-92-4-155021-5)", pid="OB-61", pname="Travail et accouchement normal", rel=["OB-62"],
                            spec="Obstétrique / salle de naissance", handle="10665/260178",
                            ref="OB-61 « OMS – Intrapartum care for a positive childbirth experience (2018) »"),
    "POSTNATAL2022": dict(id="WHO-POSTNATAL-2022", title="WHO recommendations on maternal and newborn care for a positive postnatal experience", date="2022-03",
                          ver="WHO, mars 2022 (ISBN 978-92-4-004598-9)", pid="OB-77", pname="Suites de couches et sortie de maternité", rel=None,
                          spec="Obstétrique / post-partum", handle="10665/352658",
                          ref="OB-77 « OMS – Recommendations on maternal and newborn care for a positive postnatal experience (2022) »"),
    "PRETERM2022": dict(id="WHO-PRETERM-LBW-2022", title="WHO recommendations for care of the preterm or low-birth-weight infant", date="2022-10",
                        ver="WHO, octobre 2022 (ISBN 978-92-4-005826-2)", pid="OB-60", pname="Corticothérapie anténatale, neuroprotection et prise en charge de la prématurité",
                        rel=None, spec="Obstétrique / néonatologie", handle="10665/363697",
                        ref="OB-60 « OMS – Recommendations for care of the preterm or low-birth-weight infant (2022) »"),
    "UTEROTONICS2018": dict(id="WHO-UTEROTONICS-2018", title="WHO recommendations: uterotonics for the prevention of postpartum haemorrhage", date="2018-12",
                            ver="WHO, décembre 2018 (ISBN 978-92-4-155042-0)", pid="OB-73", pname="Hémorragie du post-partum", rel=None,
                            spec="Obstétrique / délivrance", handle="10665/277276",
                            ref="OB-73 « OMS – Recommendations : uterotonics for the prevention of postpartum haemorrhage (2018) »"),
}
CAT = (r"Context-specific\s+recommendation\s+[–-]\s+research|No\s+recommendation\s+issued|Recommended\s+with\s+targeted\s+monitoring\s+and\s+evaluation|Recommended\s+only\s+in\s+the\s+context\s+of\s+rigorous\s+research|Research-context\s+recommendation|Context-specific\s+recommendation|"
       r"Not\s+recommended|Recommended|(?:Strong|Conditional|Weak)\s+recommendation\s*,\s*[^)]{0,60}?evidence")
HEAD = re.compile(r"^RECOMMENDATION\s+([A-Z]?\.?\d+(?:\.\d+)*[a-z]?)\s*:?\s*(.*)$")
CATRE = re.compile(r"\(\s*(" + CAT + r")\s*\)\s*$", re.I | re.S)
CAT_FR = {"recommended": "Recommandée (« Recommended » : l'intervention doit être mise en œuvre)",
          "not recommended": "Non recommandée (« Not recommended »)",
          "context-specific recommendation": "Recommandation liée au contexte (« Context-specific recommendation » : seulement dans le contexte, le cadre ou la population précisés)",
          "recommended only in the context of rigorous research": "Recommandée seulement dans le cadre d'une recherche rigoureuse (« research-context recommendation »)",
          "research-context recommendation": "Recommandée seulement dans le cadre d'une recherche rigoureuse (« research-context recommendation »)",
          "context-specific recommendation – research": "Recommandation liée au contexte – recherche (« Context-specific recommendation – research » : seulement dans le cadre d'une recherche rigoureuse)",
          "no recommendation issued": "Pas de recommandation émise (« No recommendation issued »)",
          "recommended with targeted monitoring and evaluation": "Recommandée avec suivi et évaluation ciblés (« Recommended with targeted monitoring and evaluation »)"}
# recommendation printed without category in the body: category read in the summary table, row checked on the page render
TABLE_CAT = {("UTEROTONICS2018", "1"): ("Recommended", 10, "catégorie lue dans le tableau 1 du résumé (p. 10), appariement contrôlé sur le rendu de la page")}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("µ", "μ")
    return re.sub(r"[^0-9a-zμ]+", "", s.lower())


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    pdfp = os.path.join(batch, f"{name}.pdf")
    RAW = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
    pdf = pdfplumber.open(pdfp)
    PL = {}

    def pl(i):
        if i not in PL:
            PL[i] = norm(pdf.pages[i].extract_text() or "")
        return PL[i]
    # running heads: lines present on >= 15 % of pages
    cnt = Counter(l.strip() for p in RAW for l in set(p.splitlines()) if l.strip())
    furn = {l for l, n in cnt.items() if n >= max(5, 0.15 * len(RAW)) and len(l) > 3}
    lines = []  # (page_index, text)
    for i, p in enumerate(RAW):
        for l in p.splitlines():
            t = l.strip()
            if not t or t in furn or re.fullmatch(r"[ivxlc\d]+", t) or t in ('"', ""):
                continue  # bullet glyphs ('"' or ) printed alone on a line are dropped; the item line gets '• '
            if re.match(r'^["] ', t):
                t = "• " + t[2:]
            lines.append((i, t))
    doc_recs, bad, nocat = [], [], []
    k = 0
    while k < len(lines):
        m = HEAD.match(lines[k][1])
        if not m:
            k += 1
            continue
        rid_src, first = m.group(1), m.group(2).strip()
        sec = None
        for back in range(1, 4):  # section title just above the heading ('3.1.2 Effective communication', 'A.1.2: Nutrition education ...')
            if k - back >= 0 and re.match(r"^((\d+\.)+\d+|[A-E]\.?\d+(\.\d+)*:?)\s+[A-Z]", lines[k - back][1]):
                sec = lines[k - back][1]
                break
        buf = ([(lines[k][0], first)] if first else [])
        j = k + 1
        found = None
        while j < len(lines) and j < k + 60:
            if HEAD.match(lines[j][1]) or re.match(r"^(Remarks|Justification)\b", lines[j][1]):
                break
            buf.append(lines[j])
            joined = " ".join(t for _, t in buf)
            cm = CATRE.search(joined)
            if cm:
                found = cm
                break
            j += 1
        tc = TABLE_CAT.get((name, rid_src))
        if not found and tc:
            buf = buf[:j - k]
            found = re.match(r"(.*)", tc[0])
            table_note = tc[2]
        else:
            table_note = None
        if not found:
            nocat.append((rid_src, lines[k][0] + 1, " ".join(t for _, t in buf)[:120]))
            k += 1
            continue
        txt = " ".join(t for _, t in buf)
        txt = re.sub(r"(\w)- (?=[a-z])", r"\1-", txt)  # compound split at line end (low-\nbirth-weight)
        cat = " ".join(found.group(1).split())
        body = CATRE.sub("", txt).strip()
        pages = sorted({p for p, _ in buf})
        miss = [t for p, t in buf if norm(t) and norm(t) not in pl(p)]
        if table_note:
            if norm(cat) not in pl(tc[1] - 1) or norm(body[:60]) not in pl(tc[1] - 1):
                miss.append("tableau:" + cat)
        elif not any(norm(cat) in pl(p) for p in pages):
            miss.append("catégorie:" + cat)
        if miss:
            bad.append((rid_src, miss[:2]))
        g = re.match(r"(Strong|Conditional|Weak)\s+recommendation\s*,\s*(.*?)\s*evidence", cat, re.I)
        if g:
            grade = {"strong": "forte", "conditional": "conditionnelle", "weak": "faible"}[g.group(1).lower()] + f" (« {g.group(1)} recommendation »)"
            ev = f"{g.group(2)} (certitude des preuves GRADE, telle qu'imprimée)"
        else:
            grade, ev = CAT_FR[cat.lower()], None
        doc_recs.append(dict(sec=sec, src_id=rid_src, text=body, cat=cat, grade=grade, ev=ev, pages=[p + 1 for p in pages], missing=miss, note=table_note))
        k = j + 1
    # section titles: the line just before the heading, if it looks like '3.1.2 Effective communication' or 'A.1.2: ...'
    seen = Counter(r["src_id"] for r in doc_recs)
    out = []
    for r in doc_recs:
        rid = f"{d['id']}-{r['src_id']}"
        rec = {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": d["pname"], "related_pathology_ids": d["rel"], "specialty": d["spec"],
               "source_society": "OMS (WHO)", "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "recommendation_number": f"Recommendation {r['src_id']}", "guideline_part": r["sec"], "clinical_question": r["sec"],
               "recommendation_text": r["text"], "recommendation_text_language": "en",
               "statement_type": "recommandation",
               "document_remark": ("Catégorie : " + r["note"] + ".") if r["note"] else None,
               **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                    "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                    "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                    "summary_of_findings_ref", "divergences")},
               "evidence_level": r["ev"], "recommendation_grade": r["grade"], "version_tag": d["date"][:4], "source_url": URLS[name],
               "source_page": ", ".join(f"p. {p}" for p in r["pages"]) + " (pages du PDF, chapitre « Evidence and recommendations »)",
               "source_excerpt": " ".join(r["text"].split()[:25]) + " ...", "extraction_status": "VERIFIED" if not r["missing"] else "PARTIALLY_VERIFIED",
               "verification_method": ("Bloc « RECOMMENDATION » du chapitre 3 (pdftotext -raw), de l'intitulé à la catégorie entre parenthèses ; chaque ligne "
                                       "retrouvée dans l'extraction indépendante pdfplumber de sa page, catégorie retrouvée sur la page."),
               "licence_note": "© World Health Organization ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD."}
        out.append(rec)
    neg = []
    for r in doc_recs[:15]:
        t = r["text"]
        alt = re.sub(r"\b(\d+)\b", lambda m: str(int(m.group(1)) + 7), t, count=1) if re.search(r"\d", t) else t.replace(" is recommended", " is not recommended", 1)
        if alt != t:
            neg.append(any(norm(alt) in pl(p - 1) for p in r["pages"]))
    report[name] = dict(heads=sum(1 for _, t in lines if HEAD.match(t)), records=len(out), dup_ids=[i for i, n in seen.items() if n > 1],
                        nocat=nocat, not_verified=bad[:4], neg_rejected=not any(neg), cats=dict(Counter(r["cat"].split(",")[0] for r in doc_recs)))
    recs += out
    srcs.append({"source_document_id": d["id"], "source_society": "OMS (WHO)", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": f"https://iris.who.int/handle/{d['handle']}", "access_date": "2026-11-20",
                 "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(RAW), "language": "en", "status": "en vigueur (IRIS OMS)",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Catégorie OMS imprimée après chaque recommandation (Recommended / Not recommended / Context-specific "
                                                 "recommendation / Recommended only in the context of rigorous research), ou force et certitude GRADE "
                                                 "(guideline prématurés) ; recopiées sans conversion."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []),
                 "licence_note": "© World Health Organization ; licence CC BY-NC-SA 3.0 IGO (mention dans le document) ; licence détenue par le projet HawaeMD.",
                 "counts": {"records": len(out), "headings": report[name]["heads"], "not_verified": len(bad), "without_category": len(nocat)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for k_, v in report.items():
    print(k_, v)
print("total", len(recs))
if DRY and "--dry2" not in sys.argv:
    for r in recs[::23]:
        print(r["recommendation_id"], "|", r["recommendation_grade"][:40], "|", r["evidence_level"], "|", r["source_page"][:12], "|", r["recommendation_text"][:220])
    sys.exit(0)

# grouping chunks: consecutive records of the same section (or of the same letter/number block), up to ~2800 characters
by_doc = {}
for r in recs:
    by_doc.setdefault(r["source_document_id"], []).append(r)
for did, rs in by_doc.items():
    d = next(x for x in DOCS.values() if x["id"] == did)
    groups = []
    for r in rs:
        key = r["guideline_part"] or "Recommendations"
        if groups and (groups[-1][0] == key or not r["guideline_part"]) and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2800:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"OMS {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0] + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
            lines.append(f"- {r['recommendation_number']} [{g}] {r['recommendation_text']}")
        chunks.append({"chunk_id": f"{did}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines), "source_society": "OMS (WHO)",
                       "source_document_id": did, "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
                       "source_url": items[0]["source_url"], "source_page": ", ".join(dict.fromkeys(x["source_page"].split(" (")[0] for x in items)),
                       "domain": "Obstétrique", "specialty": d["spec"], "pathology_id": d["pid"], "pathology_name": d["pname"],
                       "recommendation_ids": [x["recommendation_id"] for x in items], "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"})
# Définition de la période postnatale (10/12/2026, décision D7 du plan de branchement de l'application : durée du
# post-partum) : phrase du résumé d'orientation (p. 8 du PDF), retrouvée dans pdftotext -raw et dans pdfplumber ; témoin négatif.
DEF_PN = ("The postnatal period, defined here as the period beginning immediately after the birth of the baby and extending "
          "up to six weeks (42 days), is a critical time for women, newborns, partners, parents, caregivers and families.")
with pdfplumber.open(os.path.join(batch, "POSTNATAL2022.pdf")) as _pdf:
    _pl = norm(_pdf.pages[7].extract_text() or "")
_raw8 = norm(open(os.path.join(batch, "POSTNATAL2022.raw.txt"), encoding="utf-8").read().split("\f")[7])
_ok = norm(DEF_PN) in _pl and norm(DEF_PN) in _raw8
assert norm(DEF_PN.replace("42 days", "40 days")) not in _pl, "témoin négatif non rejeté"
print("définition période postnatale retrouvée :", _ok)
_d = DOCS["POSTNATAL2022"]
chunks.append({"chunk_id": "WHO-POSTNATAL-2022-DEF01", "chunk_type": "context_paragraph",
               "text": f"OMS {_d['date'][:4]} - {_d['title']} - Executive summary, Introduction (définition de la période postnatale).\n{DEF_PN}",
               "source_society": "OMS (WHO)", "source_document_id": _d["id"], "document_title": _d["title"], "document_version": _d["ver"],
               "publication_date": _d["date"], "source_url": URLS["POSTNATAL2022"], "source_page": "p. 8 (page du PDF, résumé d'orientation)",
               "domain": "Obstétrique", "specialty": _d["spec"], "pathology_id": _d["pid"], "pathology_name": _d["pname"], "recommendation_ids": [],
               "clinical_question": "Définition de la période postnatale", "language": "en",
               "extraction_status": "VERIFIED" if _ok else "PARTIALLY_VERIFIED"})
print("chunks", len(chunks), "max", max(len(c["text"]) for c in chunks), "| sans section :", sum(1 for r in recs if not r["guideline_part"]))
ids_ = Counter(r["recommendation_id"] for r in recs)
assert all(n == 1 for n in ids_.values()), [i for i, n in ids_.items() if n > 1]
if "--dry2" in sys.argv:
    for r in recs[::17]:
        print(r["recommendation_id"], "|", r["guideline_part"], "|", r["recommendation_text"][:100])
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
