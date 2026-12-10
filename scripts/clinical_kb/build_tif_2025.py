"""Build verified records from the TIF Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (5th edition, 2025),
PDF supplied by the project lead (04/12/2026): 'Key points and recommendations' of chapter 1 (genetic basis, diagnosis,
carriers) and chapter 7 (fertility and pregnancy).

Usage: python -P -E build_tif_2025.py <batch_dir> <out_dir> [--dry] [--show]

batch_dir = data/clinical_kb/sources/_lot4_batch: tif2025.pdf + tif2025.raw.txt (pdftotext -enc UTF-8 -raw).
Rules:
- items read in pdftotext between 'KEY POINTS AND RECOMMENDATIONS' and 'REFERENCES' of each chapter; running heads and
  page numbers removed; the bullet glyph (Wingdings 'l') starts an item; '-' lines are sub-items kept with their item;
  in chapter 7 a numbered line without rating is a topic heading ('1. Recommendations for evaluation and treatment of…');
- rating printed after the statement: '(Grade C, Class I)'. TIF defines Grade A-C as the LEVEL OF EVIDENCE and Class
  I-III as the CLASS OF RECOMMENDATION (definitions copied from the 'Grading of recommendations' page): Grade ->
  evidence_level, Class -> recommendation_grade, never merged;
- every item is verified in the pdfplumber text of its pages (second reader, alphanumeric normalisation).
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
DOC = "TIF-TDT-2025"
TITLE = "Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition"
LIC = "© Thalassaemia International Federation ; PDF fourni par le responsable du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json)."
URL = "https://thalassaemia.org.cy/"
CH = {1: dict(start=1380, pid="OB-10", rel=["OB-29"], name="Chapter 1 – Genetic basis, pathophysiology, and diagnosis"),
      7: dict(start=10018, pid="OB-29", rel=[], name="Chapter 7 – Fertility and pregnancy")}
NAMES = {"OB-10": "Conseil génétique, dépistage des porteurs et maladies héréditaires fréquentes",
         "OB-29": "Hémoglobinopathies : drépanocytose et thalassémies"}
# 'Class 1' is printed with an arabic numeral in two items of chapter 7: kept as printed
RATE = re.compile(r"\((Grade [ABC])(?:,\s*(Class (?:IIa|IIb|III|II|I|1)))?\)")


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff").replace("ﬃ", "ffi").replace("ﬄ", "ffl")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


raw = open(os.path.join(batch, "tif2025.raw.txt"), encoding="utf-8").read()
HYPH = {w.lower() for w in re.findall(r"[^\W\d_]+-[^\W\d_]+", clean(raw))}
lines = raw.split("\n")
page_of, pg = [], 1
for l in lines:
    pg += l.count(chr(12))
    page_of.append(pg)
pdf_path = os.path.join(batch, "tif2025.pdf")
pdf = pdfplumber.open(pdf_path)
defs_txt = " ".join(clean(" ".join(lines[780:806])).split())
CONV = {"Grade A": "Data derived from multiple randomised clinical trials or meta-analyses.",
        "Grade B": "Data derived from a single randomised clinical trial or large non-randomised studies.",
        "Grade C": "Consensus of the experts and/or small studies, retrospective studies, or registries.",
        "Class I": "There is evidence and/or general agreement that a given treatment or procedure is beneficial, useful, effective.",
        "Class IIa": "The weight of evidence is in favor of usefulness/efficacy and therefore should be considered.",
        "Class IIb": "The usefulness/efficacy is less well established by evidence/opinion and therefore may be considered.",
        "Class III": "There is evidence or general agreement that the given treatment or procedure is not useful/effective, and in some cases may be harmful."}
for v in CONV.values():
    assert norm(v) in norm(defs_txt), v
recs, nfail, pages_cache = [], 0, {}


def page_norm(p):
    if p not in pages_cache:
        # the bullet glyph (ZapfDingbats 'l') is dropped: pdfplumber may place it inside the previous line
        pg_ = pdf.pages[p - 1].filter(lambda o: o.get("object_type") != "char" or "ZapfDingbats" not in o.get("fontname", ""))
        pages_cache[p] = norm(pg_.extract_text() or "")
    return pages_cache[p]


for ch, C in CH.items():
    i = C["start"] - 1  # 1-based line number of the 'KEY POINTS AND RECOMMENDATIONS' heading
    j = next(k for k in range(i + 1, len(lines)) if lines[k].strip().upper() == "REFERENCES")  # printed 'REfERENCES' in chapter 1
    items, topic, cur = [], None, None
    for k in range(i + 1, j):
        l = clean(lines[k]).replace(chr(12), "").strip()
        if not l or re.fullmatch(r"\d{1,3}", l) or l.startswith("GUIDELINES FOR THE MANAGEMENT OF TRANSFUSION") or re.fullmatch(r"CHAPTER \d+", l):
            continue
        if l == "l":
            cur = {"lines": [], "page": page_of[k + 1], "kind": "bullet", "topic": topic}
            items.append(cur)
            continue
        m = re.match(r"^(\d{1,2})\.\s+(.*)", l)
        if m:
            cur = {"lines": [m.group(2)], "page": page_of[k], "kind": "num", "num": m.group(1), "topic": topic}
            items.append(cur)
            continue
        if cur is not None:
            cur["lines"].append(l)
    out = []
    for it in items:
        t = ""
        for l in it["lines"]:
            if l.startswith("- "):
                t += " " + l
            elif re.search(r"[^\W\d_]-$", t) and re.match(r"[a-z]", l):
                a_ = re.search(r"([^\W\d_]+)-$", t).group(1)
                b_ = re.match(r"[a-z]+", l).group(0)
                # keep the hyphen of a compound printed elsewhere with it ('transfusion-free', 'ligation-dependent', 'β-thalassaemia')
                t = t + l if ((a_ + "-" + b_).lower() in HYPH or a_ in ("β", "α") or a_.lower() in ("non", "pre", "post", "self")) else t[:-1] + l
            else:
                t += (" " if t else "") + l
        it["text"] = " ".join(t.split())
        if it["kind"] == "num" and not RATE.search(it["text"]) and ch == 7:
            topic = f"{it['num']}. {it['text']}"
            continue
        it["topic"] = topic if it["kind"] == "bullet" else it.get("topic")
        out.append(it)
    for it in out:
        ms = list(RATE.finditer(it["text"]))
        text = it["text"]
        lv = cl = None
        if ms:
            lv, cl = ms[0].group(1), ms[0].group(2)
        n = norm(text)
        pages = [it["page"], it["page"] + 1]
        ok = any(n in page_norm(p) for p in pages) or n in page_norm(it["page"]) + page_norm(it["page"] + 1)
        if not ok and all(norm(l) in page_norm(it["page"]) + page_norm(it["page"] + 1) for l in it["lines"] if norm(l)):
            ok = True  # item cut by a page break (running foot between its lines): every printed line is found
        st = "VERIFIED" if ok else "PARTIALLY_VERIFIED"
        nfail += not ok
        k = len(recs) + 1
        recs.append({
            "recommendation_id": f"{DOC}-R{k:03d}", "pathology_id": C["pid"], "pathology_name": NAMES[C["pid"]],
            "related_pathology_ids": C["rel"] or None, "specialty": "Obstétrique", "source_society": "TIF",
            "source_document_id": DOC, "document_title": TITLE, "document_version": "5e édition (mai 2025)", "publication_date": "2025-05",
            "recommendation_number": (f"Ch. {ch}, point {it['num']}" if it["kind"] == "num" else f"Ch. {ch}, {it['topic'].split('.')[0]}. (puce)")
                                     if it["kind"] == "num" or it["topic"] else f"Ch. {ch}",
            "guideline_part": C["name"], "clinical_question": it["topic"] or C["name"], "recommendation_text": text,
            "recommendation_text_language": "en",
            "document_remark": (None if len(ms) == 1 else "Point clé sans cotation imprimée." if not ms else
                                "Plusieurs cotations imprimées dans ce point : " + " ; ".join(m.group(0) for m in ms)
                                + " (champs remplis avec la première)") if not (cl and cl.endswith("1")) else
                               "Classe imprimée en chiffre arabe (« Class 1 ») dans la source ; recopiée telle quelle.",
            "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None, "diagnostic_criteria": None,
            "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None, "medication": None, "dosage": None,
            "administration_route": None, "treatment_duration": None, "contraindications": None, "monitoring": None, "follow_up": None,
            "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": f"{lv} (TIF : niveau de preuve)" if lv else None,
            "recommendation_grade": f"{cl} (TIF : classe de recommandation)" if cl else None,
            "grade_definition": CONV.get(cl) if cl and cl in CONV else None, "version_tag": "2025", "supersedes": None,
            "summary_of_findings_ref": None, "divergences": None, "source_url": URL, "source_page": f"p. {it['page']} (PDF)",
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": st,
            "verification_method": ("Point de la liste « Key points and recommendations » lu dans pdftotext, cotation imprimée entre parenthèses "
                                    "(Grade = niveau de preuve, Class = classe de recommandation) ; texte retrouvé à l'identique dans pdfplumber.")
                                   if ok else "Texte non retrouvé à l'identique dans pdfplumber : à relire sur le PDF.",
            "licence_note": LIC})
chunks, groups = [], []
for r in recs:
    if groups and groups[-1][0] == r["clinical_question"]:
        groups[-1][1].append(r)
    else:
        groups.append((r["clinical_question"], [r]))
ci = 0
for q, items in groups:
    parts, cur, size = [], [], 0
    for r in items:
        n_ = len(r["recommendation_text"]) + 60
        if cur and size + n_ > 3200:
            parts.append(cur); cur, size = [], 0
        cur.append(r); size += n_
    parts.append(cur)
    for part in parts:
        ci += 1
        lines_ = [f"TIF 2025 - {TITLE} - {q}."] + [f"- {r['recommendation_text']}" for r in part]
        chunks.append({"chunk_id": f"{DOC}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines_), "source_society": "TIF",
                       "source_document_id": DOC, "document_title": TITLE, "document_version": "5e édition (mai 2025)", "publication_date": "2025-05",
                       "source_url": URL, "source_page": ", ".join(dict.fromkeys(r["source_page"] for r in part)), "domain": "Obstétrique",
                       "specialty": "Obstétrique", "pathology_id": part[0]["pathology_id"], "pathology_name": part[0]["pathology_name"],
                       "recommendation_ids": [r["recommendation_id"] for r in part], "clinical_question": q, "language": "en+fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
r0 = next(r for r in recs if r["evidence_level"] and re.search(r"\d", r["recommendation_text"]))
t, p0 = r0["recommendation_text"], int(re.search(r"\d+", r0["source_page"]).group(0))
ref = page_norm(p0) + page_norm(p0 + 1)
alts = [x for x in (re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), t, count=1), t.replace("Grade B", "Grade A", 1).replace("Grade C", "Grade A", 1),
                    t.replace("Class I)", "Class III)", 1)) if norm(x) != norm(t)]
neg = (len(alts), norm(t) in ref and not any(norm(x) in ref for x in alts))
src = {"source_document_id": DOC, "source_society": "TIF", "document_title": TITLE, "document_version": "5e édition (mai 2025)",
       "publication_date": "2025-05", "source_url": URL, "access_date": "2026-12-04",
       "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
       "status": "5e édition fournie par le responsable du projet le 04/12/2026 (remplace la 4e édition 2021 citée par le référentiel)",
       "supersedes": "4e édition (2021)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-29, OB-10 « TIF – Guidelines for the management of transfusion-dependent thalassaemia (4e éd., 2021) »",
       "strength_convention": {**CONV, "note": "Grade A-C = niveau de preuve ; Class I-III = classe de recommandation (deux champs distincts, définitions de la page « Grading of recommendations »)."},
       "pathology_ids": ["OB-10", "OB-29"],
       "qc_notes": ["Seuls les chapitres 1 (diagnostic, porteurs) et 7 (fertilité et grossesse) sont extraits ; les autres chapitres ne le sont pas."],
       "counts": {"recommendations": len(recs), "by_class": dict(Counter((r["recommendation_grade"] or "—").split(" (")[0] for r in recs)),
                  "not_verified": nfail, "chunks": len(chunks)},
       "licence_note": LIC, "extraction_status": "VERIFIED" if nfail == 0 else "PARTIALLY_VERIFIED"}
failed = [{"source_document_id": DOC, "element": "Chapitres 2-6 et 8-17 (transfusion, chélation, complications…), texte et tableaux",
           "source_page": None, "status": "PARTIALLY_VERIFIED", "reason": "Non extraits : seules les listes de points clés des chapitres 1 et 7 le sont.",
           "source_url": URL}]
assert max(len(c["text"]) for c in chunks) < 3700
print(json.dumps(src["counts"], ensure_ascii=False), "| témoin négatif", neg)
for r in recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:200])
if DRY:
    if "--show" in sys.argv:
        for r in recs:
            print(r["recommendation_id"], (r["evidence_level"] or "-")[:8], (r["recommendation_grade"] or "-")[:9], r["source_page"], "|",
                  r["clinical_question"][:50], "|", r["recommendation_text"][:260])
    sys.exit(0)
assert neg[1], neg


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC] \
        if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", failed)
print("écrit")
