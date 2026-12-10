"""Open-access batch 3 (21/11/2026): five ISUOG Practice Guidelines (PDFs distributed by ISUOG on isuog.org, or the publisher
version in the St George's University of London repository for the Doppler guideline).

Usage: python -P -E build_oa_batch3.py <batch_dir> <out_dir> [--dry [filter]]

  ISUOG-CARDIAC-2023  fetal cardiac screening (EC-05)            ISUOG-CNS1-2020  fetal CNS, part 1: screening (EC-06)
  ISUOG-CNS2-2021     fetal CNS, part 2: targeted neurosonography ISUOG-T3-2024    third-trimester scan (EC-03)
  ISUOG-DOPPLER-2021  Doppler velocimetry in obstetrics (EC-04)
Records: the paragraphs ending with '(GOOD PRACTICE POINT)' or '(GRADE OF RECOMMENDATION: X)' (tag broken over lines and the
source's misspellings 'RECOMENDATION' / 'RECCOMENDATION' accepted; printed form kept in the remark). Paragraph start read with
pdfplumber geometry (first line indented, or first line after a bold or italic heading; symbol-font lines such as the '+' of
'11 + 0' ignored); text from pdftotext -raw. Wiley download watermarks ('Downloaded from ... by ...') are page furniture and
are never copied (some carry a person's name).
Verification: every line found in pdftotext text of its page; tags counted against the tags found in the text; negative control.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
IMG = ("Échographie / imagerie", "Échographie obstétricale")
DOCS = {
    "ISUOG-CARDIAC-2023": dict(pid="EC-05", rel=["OB-11"], date="2023-06", title="ISUOG Practice Guidelines (updated): fetal cardiac screening",
                               ver="Ultrasound Obstet Gynecol 2023;61:788-803, doi:10.1002/uog.26224 (PDF diffusé par l'ISUOG)", lic="CC BY",
                               ref="EC-05 « ISUOG – Practice Guidelines : fetal cardiac screening examination (2013 ; actualisations) »"),
    "ISUOG-CNS1-2020": dict(pid="EC-06", rel=["OB-11"], date="2020-09",
                            title="ISUOG Practice Guidelines (updated): sonographic examination of the fetal central nervous system. Part 1: performance of screening examination and indications for targeted neurosonography",
                            ver="Ultrasound Obstet Gynecol 2020;56:476-484, doi:10.1002/uog.22145 (PDF diffusé par l'ISUOG)", lic="licence indiquée dans le PDF",
                            ref="EC-06 « ISUOG – Sonographic examination of the fetal CNS : Part 1 et Part 2 »"),
    "ISUOG-CNS2-2021": dict(pid="EC-06", rel=["OB-11"], date="2021-04",
                            title="ISUOG Practice Guidelines (updated): sonographic examination of the fetal central nervous system. Part 2: performance of targeted neurosonography",
                            ver="Ultrasound Obstet Gynecol 2021;57:661-671, doi:10.1002/uog.23616 (PDF diffusé par l'ISUOG)", lic="licence indiquée dans le PDF",
                            ref="EC-06 « ISUOG – Sonographic examination of the fetal CNS : Part 1 et Part 2 »"),
    "ISUOG-T3-2024": dict(pid="EC-03", rel=["OB-52", "OB-53"], date="2024-01", title="ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan",
                          ver="Ultrasound Obstet Gynecol 2024;63:131-147, doi:10.1002/uog.27538 (PDF diffusé par l'ISUOG)", lic="CC BY",
                          ref="EC-03 « ISUOG – Practice Guidelines : performance of third-trimester obstetric ultrasound scan »"),
    "ISUOG-DOPPLER-2021": dict(pid="EC-04", rel=None, date="2021-08", title="ISUOG Practice Guidelines (updated): use of Doppler velocimetry in obstetrics",
                               ver="Ultrasound Obstet Gynecol 2021;58:331-339, doi:10.1002/uog.23698 (version éditeur, dépôt St George's University of London)",
                               lic="CC BY-NC-ND", ref="EC-04 « ISUOG – Practice Guidelines (updated) : use of Doppler velocimetry in obstetrics »"),
}
TAG = re.compile(r"\((GOOD\s+PRACTICE\s+POINT|GRADE\s+OF\s+RE[CO]+M[A-Z\-\s]*?DATION:\s*([A-D]))\)")


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("­", "")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def FURN(s):
    return ("Downloaded from https://" in s or "See the Terms and Conditions" in s or "Wiley Online Library for rules" in s
            or s.startswith(("Copyright ©", "© 20")) or re.fullmatch(r"\d{1,3}|isuog|\.org|GUIDELINES|ISUOG Practice Guidelines", s) is not None
            or bool(re.match(r"^\d{8}, \d{4}, \d+, ", s)) or s.startswith(("Ultrasound Obstet Gynecol 20", "Published online in Wiley"))
            or s.startswith("on behalf of International Society of Ultrasound") or re.fullmatch(r"(\d{1,3} )?ISUOG Guidelines( \d{1,3})?|ISUOG GUIDELINES", s) is not None)


def join_lines(lines):
    t = "\n".join(lines).replace("­\n", "").replace("­", "")
    t = re.sub(r"(\w)-\n(?=[a-z])", r"\1", t)
    t = re.sub(r"\n(?!• )", " ", t)
    return re.sub(r"[ \t]+", " ", t).strip()


def mkrec(d, rid, num, q, text, grade, pages, method, remark=None, stype="bonne pratique", ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
            "specialty": IMG[1], "source_society": "ISUOG", "source_document_id": d["id"], "document_title": d["title"],
            "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": "ISUOG Practice Guidelines",
            "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en", "statement_type": stype,
            "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": None, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method,
            "licence_note": f"© ISUOG ; {d['lic']} ; licence détenue par le projet HawaeMD."}


def mkchunk(d, cid, q, text, pages, rec_ids):
    return {"chunk_id": cid, "chunk_type": "recommendation_group", "text": text, "source_society": "ISUOG", "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[d["id"]],
            "source_page": pages, "domain": IMG[0], "specialty": IMG[1], "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
            "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"}


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    d["id"] = name
    pdfp = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    P = RAW.split("\f")
    RN = [norm(x) for x in P]
    # paragraph starts from pdfplumber geometry
    START, HEADS = set(), set()
    for p in pdf.pages:
        ws = p.extract_words(extra_attrs=["fontname", "size"])
        if not ws:
            continue
        W = p.width
        g = min(range(int(W * 0.42), int(W * 0.58)), key=lambda x: sum(1 for w in ws if w["x0"] < x < w["x1"]))
        for a, b in ((0, g), (g, W)):
            L = {}
            for w in sorted([w for w in ws if a <= w["x0"] < b and w["size"] > 9], key=lambda w: (round(w["top"]), w["x0"])):
                L.setdefault(round(w["top"]), []).append(w)
            if not L:
                continue
            left = min(l[0]["x0"] for l in L.values())
            colw = max(l[-1]["x1"] for l in L.values()) - left
            prev_head = prev_bold = in_bullet = bullet_next = False
            first_content = True
            for y, l in L.items():
                if all("MTSY" in w["fontname"] or "Symbol" in w["fontname"] for w in l):
                    if "".join(w["text"] for w in l).strip() == "•":
                        bullet_next = True  # bullet glyph printed in a symbol font, slightly above its text line
                    continue
                tb = "".join(w["text"] for w in l)
                if FURN(" ".join(w["text"] for w in l)) or re.search(r"ISUOGGuidelines|InternationalSocietyofUltrasound|TheAuthors", tb):
                    continue  # running head / foot: neither a heading nor a paragraph start
                if first_content:
                    first_content = False
                    if l[0]["x0"] >= left + 8 and not bullet_next and not tb.startswith("•"):
                        in_bullet = True  # an indented first line at the top of a column continues a bullet of the previous column
                if tb.startswith("•") or bullet_next:
                    bullet_next = False
                    START.add(norm(tb)[:40])  # a bullet opens a recommendation; its indented lines continue it
                    in_bullet, prev_head = True, False
                    continue
                if in_bullet and l[0]["x0"] >= left + 8:
                    continue
                in_bullet = False
                styled = sum("Bold" in w["fontname"] or "Italic" in w["fontname"] for w in l) > len(l) / 2  # '(Figure 17)' may be roman
                # the ISUOG tag '(GOOD PRACTICE POINT)' is itself bold: its words do not count when judging a bold paragraph
                lw = [w for w in l if not re.fullmatch(r"\(?(GOOD|PRACTICE|POINT|GRADE|OF|RECOM\S*|MENDATION|DATION|TION|[A-D])\)?[.:]?\)?\.?", w["text"])] or l
                bold = sum("Bold" in w["fontname"] for w in lw) > len(lw) / 2
                t = "".join(w["text"] for w in l)
                # recommendations are printed in bold full-width lines: a heading is a short styled line or a question
                head = styled and ((l[-1]["x1"] - l[0]["x0"]) < 0.6 * colw or t.endswith("?"))
                if head:
                    HEADS.add(norm(t)[:40])
                if not head and ((l[0]["x0"] >= left + 8 and not t.startswith("-")) or prev_head or (bold and not prev_bold)):
                    START.add(norm(t)[:40])
                prev_head, prev_bold = head, bold
    lines = RAW.split("\n")
    # tables printed in the middle of a sentence ('Table n' after a line without final punctuation, up to the line where
    # the sentence resumes in lower case): the backward scan goes through them (their bullets are not paragraph starts)
    TBL = set()
    for i, l in enumerate(lines):
        if re.match(r"^Table \d+\b", l.replace("\f", "").strip()):
            pv = next((lines[q].replace("\f", "").strip() for q in range(i - 1, max(i - 6, 0), -1)
                       if lines[q].strip() and not FURN(lines[q].replace("\f", "").strip())), "")
            # the sentence resumes on a lower-case line after the table's last line (which ends with a full stop: footnote)
            rs = next((q for q in range(i + 2, min(i + 40, len(lines))) if lines[q].replace("\f", "").strip()[:1].islower()
                       and lines[q - 1].replace("\f", "").strip().endswith(".")), None)
            if pv and not pv.endswith((".", ":", ")")) and rs:
                TBL.update(range(i, rs))
    offs, acc = [], 0
    for l in lines:
        offs.append(acc)
        acc += len(l) + 1
    flat = "\n".join(lines)
    tags = list(TAG.finditer(flat))
    out, bad = [], []
    prev_end_line = -1
    for k, m in enumerate(tags, 1):
        end = max(i for i, o in enumerate(offs) if o <= m.end() - 1)
        tagline = max(i for i, o in enumerate(offs) if o <= m.start())
        j = tagline
        while j > prev_end_line:
            s = lines[j].replace("\f", "").strip()
            if not s or FURN(s) or j in TBL:
                j -= 1
                continue  # page furniture and tables inside a sentence never decide a boundary
            if j < tagline and (s.endswith("?") or (s.isupper() and len(s) > 6) or re.match(r"^(Recommendations?|Appendix \d+|Table \d+\b)", s)):
                break
            if s.startswith("•") or (norm(s) and norm(s)[:40] in START):
                j -= 1  # the paragraph (or bullet) starts on this line
                break
            j -= 1
        seg = [x.replace("\f", "").strip() for x in lines[j + 1:end + 1]]
        seg = [x for x in seg if x and not FURN(x)]
        # a table printed inside the paragraph: drop it, up to the line where the interrupted sentence resumes (lower case)
        ti = next((i for i, x in enumerate(seg) if i > 0 and re.match(r"^Table \d+\b", x)), None)
        if ti is not None:
            resume = next((i for i in range(ti + 1, len(seg)) if seg[i][:1].islower() and seg[i - 1].endswith(".")), len(seg) - 1)
            seg = seg[:ti] + seg[resume:]
        cuts = [i for i, x in enumerate(seg[:-1]) if norm(x) and norm(x)[:40] in HEADS or re.fullmatch(r"[A-Z][^.]{3,60}\(Figure \d+\)", x)]
        if cuts:
            seg = seg[cuts[-1] + 1:]  # a heading inside the span: the paragraph starts after it
        while len(seg) > 1 and (seg[0][:1].islower() or (len(seg[0]) < 60 and not seg[0].startswith("•") and not seg[0].endswith((".", ":", ",", ";")) and seg[1][:1].isupper())):
            if seg[0][:1].islower() and ". " in seg[0]:
                seg[0] = seg[0].split(". ", 1)[1]
                break
            seg = seg[1:]
        text = join_lines(seg)
        cut = TAG.search(text)
        text = text[:cut.end()] if cut else text  # nothing after the tag (rest of the line belongs to the next sentence)
        text = TAG.sub(lambda mm: re.sub(r"-\s+", "", mm.group(0)), text)  # 'RECOM- MENDATION' broken at a line end
        text = re.sub(r"(?<=[a-z.,)])\d+(?:[,–-]\d+)*(?= \((?:GOOD|GRADE))", "", text)  # reference numbers glued before the tag
        prev_end_line = end
        pg = RAW[:offs[j + 1]].count("\f") + 1
        pages = sorted({pg, RAW[:m.end()].count("\f") + 1})
        ok = all(any(norm(x) in RN[q - 1] for q in range(max(1, pages[0]), min(len(RN), pages[-1]) + 1)) for x in seg)
        if not ok:
            bad.append((k, [x for x in seg if not any(norm(x) in RN[q - 1] for q in range(pages[0], pages[-1] + 1))][:2]))
        printed = re.sub(r"-\s+", "", " ".join(m.group(0).split()))  # line-break hyphens are not part of the printed wording
        if m.group(2):
            grade = f"Grade de recommandation {m.group(2)} (ISUOG)"
            st = "recommandation"
        else:
            grade, st = "Good practice point (ISUOG)", "bonne pratique"
        remark = None if printed in ("(GOOD PRACTICE POINT)", f"(GRADE OF RECOMMENDATION: {m.group(2)})") else f"Mention imprimée : « {printed} »."
        q = None
        for back in range(j, max(j - 60, 0), -1):
            s = lines[back].replace("\f", "").strip()
            if s.endswith("?") and not FURN(s):
                q = s
                prev = lines[back - 1].replace("\f", "").strip()
                if s[:1].islower() and prev and not prev.endswith((".", "?", ")")):
                    q = prev + " " + s
                break
        out.append(mkrec(d, f"{name}-R{k:02d}", str(k), q or d["title"].split(": ", 1)[-1], text, grade, pages,
                         "Paragraphe délimité par la géométrie pdfplumber (retrait, intertitre gras ou italique) et lu dans pdftotext -raw jusqu'à la "
                         "mention ISUOG ; lignes retrouvées sur la page ; témoin négatif.", remark=remark, stype=st, ok=ok))
    neg = []
    allraw = norm(RAW)
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), t, count=1) if re.search(r"\d", t) else t[::-1]
        neg.append(norm(alt) in allraw if alt != t else norm(t[::-1]) in allraw)
    report[name] = dict(records=len(out), tags_in_text=len(tags), grades=dict(Counter(r["recommendation_grade"] for r in out)),
                        longest=max((len(r["recommendation_text"]) for r in out), default=0), not_verified=bad[:3], neg_rejected=not any(neg))
    recs += out
    srcs.append({"source_document_id": name, "source_society": "ISUOG", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
                 "status": "publié (accès ouvert)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Mentions ISUOG recopiées : GOOD PRACTICE POINT ou GRADE OF RECOMMENDATION A-D."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": f"© ISUOG ; {d['lic']} ; licence détenue par le projet HawaeMD.",
                 "counts": {"records": len(out), "not_verified": len(bad)}, "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})
    groups = []
    for r in out:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2600:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines_ = [f"ISUOG {d['date'][:4]} - {d['title']} - {q}"] + [f"- [{x['recommendation_grade'].split(' (')[0]}] {x['recommendation_text']}" for x in items]
        pages = ", ".join(dict.fromkeys(p_.strip() for x in items for p_ in x["source_page"].split(" (")[0].split(",")))
        chunks.append(mkchunk(d, f"{name}-K{ci:02d}", q, "\n".join(lines_), pages, [x["recommendation_id"] for x in items]))

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], r["source_page"], len(r["recommendation_text"]), "|", r["recommendation_grade"], "|", r["clinical_question"][:60], "|",
              r["recommendation_text"][:160], "...", r["recommendation_text"][-60:])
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
