# -*- coding: utf-8 -*-
"""Build verified records for the ACOG documents recovered for the clinical KB (21/11/2026).

Usage: python -I build_acog.py <batch_dir> <out_dir> [--dry [filtre]]

Input (batch_dir): <cle>.pdf downloaded from the Internet Archive copy of the PDF that ACOG published
in open access (the live PDF URLs now redirect to Obstetrics & Gynecology, whose Cloudflare check is
never bypassed). <cle>.raw.txt is the pdftotext -raw text used for parsing and verification.

Rules applied:
- the recommendation box is delimited by the heading printed by ACOG ("Recommendations",
  "Conclusions and Recommendations", "Recommendations and Conclusions", "Summary of Consensus
  Recommendations", or the sentence "The following recommendations represent the consensus of the
  committee") and by the first section heading printed after it;
- each bullet is one recommendation; the OCC 11 summary is parsed by its printed "GRADE xY" parentheses,
  which give the strength and the quality of evidence separately (the printed wording wins over the
  digit when the two disagree, as they do once in OCC 11);
- the running headers/footers are removed from the extracted block only; no text is added, reworded or
  translated (recommendations stay in English, as published);
- every recommendation text must be found, alphanumeric-normalised, in the page-by-page normalised PDF
  text; otherwise the record is rejected (never written as VERIFIED);
- the page is located in that same normalised text, so page numbers are those of the PDF;
- Committee Opinions carry no formal grade: recommendation_grade says so, evidence_level stays null.
"""
import hashlib, json, os, re, subprocess, sys
from collections import Counter

BATCH, OUT = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-21"
LIC = ("© American College of Obstetricians and Gynecologists ; licence détenue par le projet HawaeMD "
       "(clinical_review.json) ; copie archivée (Internet Archive) d'un PDF publié en libre accès par l'ACOG.")

# cle -> metadata. `end` is a regex (multiline) matching the first section heading printed after the box.
DOCS = {
 "ob_03": dict(doc_id="ACOG-OCC11-2022", pid="OB-03", part="Obstétrique", date="2022-08", rec_num="11",
               title="Pregnancy at Age 35 Years or Older (Obstetric Care Consensus No. 11)",
               version="Obstetric Care Consensus No. 11, août 2022",
               url="https://www.acog.org/clinical/guidance/obstetric-care-consensus/2022/08/pregnancy-at-age-35-years-or-older/",
               heading=r"(?m)^Summary of Consensus Recommendations\s*$",
               end=r"pregnancy care recommendations can be tailored better", mode="grade"),
 "ob_04b": dict(doc_id="ACOG-CO-804-2020", pid="OB-04", part="Obstétrique", rec_num="804", date="2020-04",
                title="Physical Activity and Exercise During Pregnancy and the Postpartum Period (Committee Opinion No. 804)",
                version="Committee Opinion No. 804, avril 2020 (remplace l'avis n° 650)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2020/04/physical-activity-and-exercise-during-pregnancy-and-the-postpartum-period/",
                heading=r"(?m)^Recommendations\s*$", end=r"(?m)^Introduction\s*$", mode="bullets"),
 "ob_06a": dict(doc_id="ACOG-CO-807-2020", pid="OB-06", part="Obstétrique", rec_num="807", date="2020-05",
                title="Tobacco and Nicotine Cessation During Pregnancy (Committee Opinion No. 807)",
                version="Committee Opinion No. 807, mai 2020 (remplace l'avis n° 721)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2020/05/tobacco-and-nicotine-cessation-during-pregnancy/",
                heading=r"(?m)^Recommendations and Conclusions\s*$", end=r"(?m)^Epidemiology\s*$", mode="bullets"),
 "ob_06b": dict(doc_id="ACOG-CO-711-2017", pid="OB-06", part="Obstétrique", rec_num="711", date="2017-08",
                title="Opioid Use and Opioid Use Disorder in Pregnancy (Committee Opinion No. 711)",
                version="Committee Opinion No. 711, août 2017 (remplace l'avis n° 524)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2017/08/opioid-use-and-opioid-use-disorder-in-pregnancy/",
                heading=None, end=None, mode="bullets",
                # the box runs over three pages (bottom of p.1, left column of p.2, right column of p.3)
                # and pdftotext -raw interleaves it with the body columns: the box is read from geometry.
                crops=[(1, (42, 485, 518, 657)), (2, (40, 50, 272, 480)), (3, (286, 50, 518, 360))],
                cut=r"Background|Obstetric care providers need to be knowledgeable"),
 "ob_07a": dict(doc_id="ACOG-CO-723-2017", pid="OB-07", part="Obstétrique", rec_num="723", date="2017-10",
                title="Guidelines for Diagnostic Imaging During Pregnancy and Lactation (Committee Opinion No. 723)",
                version="Committee Opinion No. 723, octobre 2017 (remplace l'avis n° 656)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2017/10/guidelines-for-diagnostic-imaging-during-pregnancy-and-lactation/",
                heading=r"(?m)^Recommendations\s*$", end=r"(?m)^Introduction\s*$", mode="bullets"),
 "ob_07b": dict(doc_id="ACOG-CO-775-2019", pid="OB-07", part="Obstétrique", rec_num="775", date="2019-04",
                title="Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update)",
                version="Committee Opinion No. 775, avril 2019, mise à jour intermédiaire (remplace l'avis n° 696) ; PDF archivé de 2 pages",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2019/04/nonobstetric-surgery-during-pregnancy/",
                heading=r"(?m)^The following recommendations represent the con-?\s*$",
                end=r"(?m)^(For More Information|References)\s*$", mode="bullets"),
 "ob_10": dict(doc_id="ACOG-CO-690-2017", pid="OB-10", part="Obstétrique", rec_num="690", date="2017-03",
               title="Carrier Screening in the Age of Genomic Medicine (Committee Opinion No. 690)",
               version="Committee Opinion No. 690, mars 2017 (réaffirmé 2020)",
               url="https://www.acog.org/clinical/guidance/committee-opinion/2017/03/carrier-screening-in-the-age-of-genomic-medicine/",
               heading=r"(?m)^Recommendations\s*$", end=r"(?m)^Introduction\s*$", mode="bullets"),
 "gy_02": dict(doc_id="ACOG-CO-651-2015", pid="GY-02", part="Gynécologie", rec_num="651", date="2015-12",
               title="Menstruation in Girls and Adolescents: Using the Menstrual Cycle as a Vital Sign (Committee Opinion No. 651)",
               version="Committee Opinion No. 651, décembre 2015 (remplace l'avis n° 349 ; réaffirmé 2020)",
               url="https://www.acog.org/clinical/guidance/committee-opinion/2015/12/menstruation-in-girls-and-adolescents-using-the-menstrual-cycle-as-a-vital-sign/",
               heading=r"(?m)^Conclusions and Recommendations\s*$", end=r"(?m)^Background\s*$", mode="bullets"),
 "gy_15a": dict(doc_id="ACOG-CO-800-2020", pid="GY-15", part="Gynécologie", rec_num="800", date="2020-03",
                title="The Use of Hysteroscopy for the Diagnosis and Treatment of Intrauterine Pathology (Committee Opinion No. 800)",
                version="Committee Opinion No. 800, mars 2020 (avec l'AAGL)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2020/03/the-use-of-hysteroscopy-for-the-diagnosis-and-treatment-of-intrauterine-pathology/",
                heading=r"(?m)^Recommendations and Conclusions\s*$",
                end=r"(?m)^This Committee Opinion provides guidance on the", mode="bullets"),
 "gy_15b": dict(doc_id="ACOG-CO-701-2017", pid="GY-15", part="Gynécologie", rec_num="701", date="2017-06",
                title="Choosing the Route of Hysterectomy for Benign Disease (Committee Opinion No. 701)",
                version="Committee Opinion No. 701, juin 2017 (remplace l'avis n° 444 ; réaffirmé 2019)",
                url="https://www.acog.org/clinical/guidance/committee-opinion/2017/06/choosing-the-route-of-hysterectomy-for-benign-disease/",
                heading=r"(?m)^Recommendations and Conclusions\s*$",
                end=r"(?m)^This updated Committee Opinion provides addi-", mode="bullets"),
 "gy_18": dict(doc_id="ACOG-CO-673-2016", pid="GY-18", part="Gynécologie", rec_num="673", date="2016-09",
               title="Persistent Vulvar Pain (Committee Opinion No. 673)",
               version="Committee Opinion No. 673, septembre 2016 (remplace l'avis n° 345 ; réaffirmé 2018)",
               url="https://www.acog.org/clinical/guidance/committee-opinion/2016/09/persistent-vulvar-pain/",
               heading=r"(?m)^Recommendations and Conclusions\s*$", end=r"(?m)^Introduction\s*$", mode="bullets"),
 "gy_42": dict(doc_id="ACOG-CO-783-2019", pid="GY-42", part="Gynécologie", rec_num="783", date="2019-08",
               title="Adnexal Torsion in Adolescents (Committee Opinion No. 783)",
               version="Committee Opinion No. 783, août 2019",
               url="https://www.acog.org/clinical/guidance/committee-opinion/2019/08/adnexal-torsion-in-adolescents/",
               heading=r"(?m)^Recommendations and Conclusions\s*$", end=r"(?m)^Background\s*$", mode="bullets"),
}
NAMES = {"OB-03": "Grossesse après 35 ans (âge maternel avancé)",
         "OB-04": "Nutrition, prise de poids, supplémentation et activité physique",
         "OB-06": "Tabac, alcool, cannabis, opioïdes et autres addictions",
         "OB-07": "Médicaments, imagerie et chirurgie non obstétricale pendant la grossesse et l'allaitement",
         "OB-10": "Conseil génétique, dépistage des porteurs et maladies héréditaires fréquentes",
         "GY-02": "Aménorrhées et oligo-aménorrhées", "GY-15": "Hystéroscopie et hystérectomie",
         "GY-18": "Vulvodynie, vestibulodynie et vaginisme",
         "GY-42": "Douleur pelvienne aiguë et urgences gynécologiques"}

# running headers/footers printed by Obstetrics & Gynecology
FOOTER = [
    re.compile(r"^\s*\d+\s+Committee Opinion No\.\s*\d+\s*$"),
    re.compile(r"^\s*e?\d*\s*VOL\.\s*\d+.*(?:OBSTETRICS\s*&\s*GYNECOLOGY|GYNECOLOGY)\s*$"),
    re.compile(r"^\s*\d+\s+Obstetric Care Consensus\b.*$"),
    re.compile(r"^\s*(?:ACOG\s+)?COMMITTEE OPINION\s*$"),
]
# first-page ACOG block (authors, disclaimers) printed in the middle of the text stream when a box
# runs over the page break; always delimited by the standard disclaimer sentence.
SIDEBAR = re.compile(r"(?s)^(?:ACOG\s+)?COMMITTEE OPINION\s*$.*?"
                     r"should not be construed as dictating an exclusive course of treatment or procedure "
                     r"to be followed\.\s*$", re.M)
# OCC 11 section headings inside the summary box
OCC_SECTIONS = re.compile(r"(?m)^(Antepartum Care|Intrapartum Care|Postpartum Care|Health Equity)\s*$")

GRADE_PAREN = re.compile(r"\((?:GRADE|Grade)\s*([12])([ABC])\b([^)]*)\)")
QUALITY = {"A": ("élevée", "high", "⊕⊕⊕⊕"), "B": ("modérée", "moderate", "⊕⊕⊕○"),
           "C": ("basse", "low", "⊕⊕○○")}


def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def strip_footers(block):
    return "\n".join(ln for ln in block.split("\n") if not any(p.match(ln) for p in FOOTER))


def clean_page(page):
    return strip_footers(SIDEBAR.sub("\n", page))


def join_lines(s):
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"-\s*\n\s*([a-zà-ÿ])", lambda m: m.group(1), s)
    s = re.sub(r"\s*\n\s*", " ", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def grade_labels(digit, letter, tail):
    """Strength/quality: the wording ACOG printed wins; the digit/letter is the fallback."""
    strong = re.search(r"(Strong|Weak)\s+recommendation", tail, re.I)
    strength = ("forte", "strong") if (strong and strong.group(1).lower() == "strong") else \
               ("faible", "weak") if strong else (("forte", "strong") if digit == "1" else ("faible", "weak"))
    printed = strong.group(1).lower() if strong else None
    q = re.search(r"(high|moderate|low)-quality", tail, re.I)
    ql = q.group(1).lower() if q else {"A": "high", "B": "moderate", "C": "low"}[letter]
    fr, en, dots = {"high": QUALITY["A"], "moderate": QUALITY["B"], "low": QUALITY["C"]}[ql]
    note = ""
    if printed and (printed[0] == "s") != (digit == "1"):
        note = " ; libellé ACOG contraire au chiffre GRADE, libellé conservé"
    return (f"GRADE {digit}{letter} - {strength[0]} ({strength[1]}) - recommandation ACOG/SMFM{note}",
            f"{dots} - qualité {fr} ({en}) (GRADE, ACOG/SMFM)")


recs, chunks, srcs, report = [], [], [], {}
for key, D in DOCS.items():
    pdf = os.path.join(BATCH, key + ".pdf")
    raw_path = os.path.join(BATCH, key + ".raw.txt")
    if not os.path.exists(raw_path):
        pt = r"C:\Program Files\Git\ucrt64\bin\pdftotext.exe"
        subprocess.run([pt, "-enc", "UTF-8", "-raw", pdf, raw_path], check=True)
    raw = open(raw_path, encoding="utf-8", errors="replace").read()
    flat = raw.replace("\f", "\n")   # same length: page breaks become line breaks

    if D.get("crops"):
        import pdfplumber
        pf = pdfplumber.open(pdf)
        pieces = [(pn, pf.pages[pn - 1].crop(box).extract_text() or "") for pn, box in D["crops"]]
        block = "\n".join(t for _, t in pieces)
        c = re.search(D["cut"], block)
        if c:
            block = block[:c.start()]
        # normalised text + page of each character, for this geometry-based block
        NFULL, NPAGE, off = "", [], 0
        for pn, t in pieces:
            n = norm(block[off:off + len(t)])
            NFULL += n
            NPAGE.extend([pn] * len(n))
            off += len(t) + 1
    else:
        # text cleaned page by page: page numbers stay those of the PDF, and the block search,
        # the extraction and the verification all use that same cleaned text
        pages = [clean_page(p) for p in raw.split("\f")]
        NFULL, NPAGE = "", []
        for pi, page in enumerate(pages, 1):
            n = norm(page)
            NFULL += n
            NPAGE.extend([pi] * len(n))
        clean = "\n".join(pages)

        m = re.search(D["heading"], clean)
        if not m:
            raise SystemExit(f"{key}: heading not found")
        body = clean[m.end():]
        e = re.search(D["end"], body)
        if not e:
            raise SystemExit(f"{key}: end not found")
        block = body[:e.start()]

    items = []
    if D["mode"] == "grade":
        hits = list(GRADE_PAREN.finditer(block))
        prev = 0
        for h in hits:
            txt = join_lines(block[prev:h.start()])
            # drop a section heading that opened the slice
            txt = re.sub(r"^(?:Antepartum Care|Intrapartum Care|Postpartum Care|Health Equity)\s*", "", txt).strip()
            prev = h.end()
            if len(norm(txt)) < 25:
                continue
            g, ev = grade_labels(h.group(1), h.group(2), h.group(3))
            items.append(dict(text=txt, grade=g, evidence=ev))
        # section attribution, by position inside the block
        marks = [(s.start(), s.group(1)) for s in OCC_SECTIONS.finditer(block)]

        def section_of(pos):
            cur = None
            for sp, name in marks:
                if sp < pos:
                    cur = name
            return cur
        starts, pos = [], 0
        for it in items:
            p = block.find(it["text"][:60], pos)
            starts.append(section_of(p if p >= 0 else pos))
            pos = p + 1 if p >= 0 else pos
        for it, sec in zip(items, starts):
            it["part"] = sec
    else:
        b = block
        if D.get("extra_split"):
            b = re.sub(r"(?m)^(?=" + D["extra_split"] + ")", "•\n", b)
        b = re.sub(r"(?m)^\s*[•c]\s*$", "•", b)
        b = re.sub(r"(?m)^\s*[•c]\s+", "•", b)
        for p in re.split(r"(?m)^•", b)[1:]:
            t = join_lines(p)
            if len(norm(t)) >= 25:
                items.append(dict(text=t, grade="Non graduée (ACOG Committee Opinion)",
                                  evidence=None, part=None))

    kept, bad = [], []
    for it in items:
        n = norm(it["text"])
        if n not in NFULL:
            bad.append(it["text"][:100])
            continue
        it["page"] = NPAGE[NFULL.find(n)]
        kept.append(it)

    seen, uniq = set(), []
    for it in kept:
        if norm(it["text"]) in seen:
            continue
        seen.add(norm(it["text"]))
        uniq.append(it)

    doc_recs = []
    for k, it in enumerate(uniq, 1):
        rid = f"{D['doc_id']}-R{k:02d}"
        doc_recs.append({
            "recommendation_id": rid, "pathology_id": D["pid"], "pathology_name": NAMES[D["pid"]],
            "related_pathology_ids": [], "specialty": D["part"], "source_society": "ACOG",
            "source_document_id": D["doc_id"], "document_title": D["title"], "document_version": D["version"],
            "publication_date": D["date"], "recommendation_number": D.get("rec_num"),
            "guideline_part": it["part"] or "Recommendations", "clinical_question": it["part"] or D["title"],
            "recommendation_text": it["text"], "recommendation_text_language": "en", "document_remark": None,
            "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None,
            "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None,
            "treatment_duration": None, "contraindications": None, "monitoring": None, "follow_up": None,
            "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": it["evidence"], "recommendation_grade": it["grade"],
            "version_tag": None, "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": D["url"], "source_page": f"p. {it['page']}", "source_excerpt": it["text"],
            "extraction_status": "VERIFIED",
            "verification_method": ("Texte extrait du PDF ACOG (pdftotext -raw) ; en-têtes de page retirés ; "
                                    "énoncé retrouvé à l'identique (normalisation alphanumérique) dans le texte du PDF ; "
                                    "page localisée dans le même texte. Aucune reformulation."),
            "licence_note": LIC,
        })
    recs.extend(doc_recs)

    groups, cur = [], []
    for r in doc_recs:
        line = f"- {r['recommendation_id'].rsplit('-', 1)[1]} [{r['recommendation_grade']}] {r['recommendation_text']}"
        if cur and sum(len(x) for x in cur) + len(line) > 3000:
            groups.append(cur); cur = []
        cur.append(line)
    if cur:
        groups.append(cur)
    pages = sorted({int(re.search(r"\d+", r["source_page"]).group()) for r in doc_recs})
    for gi, g in enumerate(groups, 1):
        chunks.append({
            "chunk_id": f"{D['doc_id']}-K{gi:02d}", "chunk_type": "recommendation_group",
            "text": f"ACOG — {D['title']} (recommandations citées telles que publiées).\n" + "\n".join(g),
            "source_society": "ACOG", "source_document_id": D["doc_id"], "document_title": D["title"],
            "document_version": D["version"], "publication_date": D["date"], "source_url": D["url"],
            "source_page": ", ".join(f"p. {p}" for p in pages),
            "domain": "Obstétrique" if D["part"] == "Obstétrique" else "Gynécologie",
            "specialty": D["part"], "pathology_id": D["pid"], "pathology_name": NAMES[D["pid"]],
            "recommendation_ids": [r["recommendation_id"] for r in doc_recs],
            "clinical_question": D["title"], "language": "en", "extraction_status": "VERIFIED",
        })
    srcs.append({
        "source_document_id": D["doc_id"], "source_society": "ACOG", "document_title": D["title"],
        "document_version": D["version"], "publication_date": D["date"], "source_url": D["url"],
        "access_date": ACCESS, "sha256": hashlib.sha256(open(pdf, "rb").read()).hexdigest(),
        "pages_total": raw.count("\f") + 1, "language": "en",
        "status": "en vigueur (site ACOG au 21/11/2026)",
        "referential_annex_a_entry": "Document cité par le référentiel HawaeMD (annexe A).",
        "strength_convention": {"note": "Les avis du Comité (Committee Opinions) ne comportent pas de grade formel ; "
                                        "l'OCC 11 imprime une force et une qualité GRADE, conservées séparément."},
        "pathology_ids": [D["pid"]], "licence_note": LIC,
        "counts": {"records": len(doc_recs), "chunks": len(groups), "rejected": len(bad)},
        "archive_copy": {"provider": "Internet Archive", "note": "copie du PDF ACOG autrefois publié en libre accès"},
        "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED",
    })
    report[key] = dict(doc=D["doc_id"], recs=len(doc_recs), rejected=len(bad),
                       pages=sorted({i["page"] for i in uniq}))

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max chunk", max((len(c["text"]) for c in chunks), default=0))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
assert all(n == 1 for n in Counter(c["chunk_id"] for c in chunks).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], "| p.", r["source_page"][3:], "|", r["guideline_part"], "|",
              r["recommendation_grade"][:46], "|", r["evidence_level"])
        print("   ", r["recommendation_text"])
    sys.exit(0)

ids = {s["source_document_id"] for s in srcs}
for fname, rows in (("recommendations.jsonl", recs), ("clinical_chunks.jsonl", chunks), ("source_documents.jsonl", srcs)):
    path = os.path.join(OUT, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8")
            if l.strip() and json.loads(l).get("source_document_id") not in ids]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("écrit")
