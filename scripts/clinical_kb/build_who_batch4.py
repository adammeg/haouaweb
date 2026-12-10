"""WHO batch 4 (20/11/2026): seven WHO documents cited by the referential for fiches that had no clinical content.

Usage: python -P -E build_who_batch4.py <batch_dir> <out_dir> [--dry]

Records (one per printed recommendation or statement):
  - GDM2013   Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy (OB-21): Recommendations 1-3
              read in section 4 (body) and compared with the executive summary; wording differences are quoted in
              document_remark. Quality of evidence and strength copied separately, as printed.
  - SEPSIS2017 Statement on maternal sepsis (OB-48): the definition (Box 2) + a chunk with the agreed attributes (p. 2).
  - HPV2022   HPV vaccines: WHO position paper, WER 2022 (GY-23, OB-05): one record per paragraph of the 'WHO position'
              section (English column of the bilingual pages 24-28, x < 289); superscript note calls (size < 6) removed
              from the text but kept for the verification; footnotes (size < 8.6) and running heads dropped.
              'Research priorities' is stored as a chunk only.
  - FISTCATH2018 WHO recommendation on duration of bladder catheterization after repair of simple obstetric urinary
              fistula (GY-38): the single recommendation (p. 12) checked against the executive summary (p. 6) + remarks chunk.
Chunks only (no discrete graded recommendations in the source):
  - NEARMISS2011 WHO near-miss approach (OB-76): definitions 2.1.1 (p. 11), Box 1 (p. 13), Box 3 (p. 16), Box 4 (p. 17),
              Annex 1 glossary (p. 23-24). Two-column boxes and term/definition tables read with pdfplumber geometry.
  - SCC2015   WHO Safe Childbirth Checklist (implementation guide, checklist p. 14-17) (OB-84): one chunk per pause point,
              left column (checks) then right column (guidance), read by geometry.
  - FISTULA2006 Obstetric fistula: guiding principles (GY-38): chapter 3 (clinical and surgical principles, p. 41-51) and
              Annex A (classification, p. 52-54) split on the bold headings; the Annex A tables read by geometry.
Verification: every line of every record and chunk is found in the independent pdftotext -raw text of its page
(normalised: lower case, letters and digits only); negative control on altered copies.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = "© World Health Organization ; licence indiquée dans le document ; licence détenue par le projet HawaeMD."
DOCS = {
    "GDM2013": dict(id="WHO-GDM-DIAG-2013", title="Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy",
                    date="2013", ver="WHO, 2013 (WHO/NMH/MND/13.2)", pid="OB-21", pname="Diabète gestationnel", rel=None,
                    dom=("Obstétrique", "Obstétrique / diabète"), handle="10665/85975", stated=3,
                    ref="OB-21 « OMS – Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy (2013) »"),
    "SEPSIS2017": dict(id="WHO-MATERNAL-SEPSIS-2017", title="Statement on maternal sepsis", date="2017", ver="WHO, 2017 (WHO/RHR/17.02)",
                       pid="OB-48", pname="Sepsis maternel et infections puerpérales", rel=None, dom=("Obstétrique", "Obstétrique / infections"),
                       handle="10665/254608", stated=1, ref="OB-48 « OMS – Statement on maternal sepsis (2017) »"),
    "HPV2022": dict(id="WHO-HPV-VACCINE-PP-2022", title="Human papillomavirus vaccines: WHO position paper (2022 update)", date="2022-12-16",
                    ver="Weekly Epidemiological Record, 2022, 97(50):645-672", pid="GY-23", pname="Infection à HPV, condylomes et lésions associées",
                    rel=["OB-05"], dom=("Gynécologie", "Gynécologie / HPV et vaccination"), handle="10665/365351", stated=None,
                    ref="GY-23 « OMS – Position paper on human papillomavirus vaccines (2022) » ; OB-05 « OMS – Position papers vaccins (SAGE) »"),
    "FISTCATH2018": dict(id="WHO-FISTULA-CATHETER-2018", title="WHO recommendation on duration of bladder catheterization after surgical repair of simple obstetric urinary fistula",
                         date="2018", ver="WHO, 2018 (ISBN 978-92-4-155019-2)", pid="GY-38", pname="Fistules uro-génitales et obstétricales", rel=None,
                         dom=("Gynécologie", "Gynécologie / fistules"), handle="10665/259818", stated=1,
                         ref="GY-38 (document OMS complémentaire de « Obstetric fistula : guiding principles (2006) »)"),
    "NEARMISS2011": dict(id="WHO-NEAR-MISS-2011", title="Evaluating the quality of care for severe pregnancy complications: the WHO near-miss approach for maternal health",
                         date="2011", ver="WHO, 2011 (ISBN 978-92-4-150222-1)", pid="OB-76", pname="Réanimation maternelle, near-miss et mortalité maternelle",
                         rel=["OB-48", "OB-73"], dom=("Obstétrique", "Obstétrique / morbidité maternelle sévère"), handle="10665/44692", stated=None,
                         ref="OB-76 « OMS – Evaluating the quality of care for severe pregnancy complications : the WHO near-miss approach (2011) »"),
    "SCC2015": dict(id="WHO-SAFE-CHILDBIRTH-CHECKLIST-2015", title="WHO Safe Childbirth Checklist implementation guide: improving the quality of facility-based delivery for mothers and newborns",
                    date="2015", ver="WHO, 2015 (ISBN 978-92-4-154945-5) ; liste WHO/HIS/SDS/2015.26", pid="OB-84", pname="Organisation des soins périnatals",
                    rel=["OB-61"], dom=("Obstétrique", "Obstétrique / organisation des soins"), handle="10665/199177", stated=None,
                    ref="OB-84 « OMS – Safe Childbirth Checklist (2015) »"),
    "FISTULA2006": dict(id="WHO-OBSTETRIC-FISTULA-2006", title="Obstetric fistula: guiding principles for clinical management and programme development",
                        date="2006", ver="WHO, 2006 (ISBN 92 4 159367 9)", pid="GY-38", pname="Fistules uro-génitales et obstétricales", rel=None,
                        dom=("Gynécologie", "Gynécologie / fistules"), handle="10665/43343", stated=None,
                        ref="GY-38 « OMS/UNFPA – Obstetric fistula : guiding principles for clinical management and programme development (2006) »"),
}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("µ", "μ").replace("‘", "'")
    return re.sub(r"[^0-9a-zμ]+", "", s.lower())


def lines_geo(words, y_tol=2.5):
    L = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if L and abs(L[-1][0] - w["top"]) <= y_tol:
            L[-1][1].append(w)
        else:
            L.append([w["top"], [w]])
    return [(y, sorted(ws, key=lambda w: w["x0"])) for y, ws in L]


def words(page, x0=0, x1=None, y0=0, y1=None):
    x1 = page.width if x1 is None else x1
    y1 = page.height if y1 is None else y1
    return [w for w in page.extract_words(extra_attrs=["size", "fontname"], x_tolerance=1.5)
            if x0 <= w["x0"] < x1 and y0 <= w["top"] < y1]


def gutter(page, lo, hi, y0=60, y1=790):
    """x of a vertical gap between lo and hi crossed by no word between y0 and y1 (middle of the widest free run)"""
    ws = [w for w in page.extract_words(x_tolerance=1.5) if y0 <= w["top"] < y1]
    free = [x for x in range(int(lo), int(hi)) if not any(w["x0"] - 1 < x < w["x1"] + 1 for w in ws)]
    if not free:
        raise ValueError("no gutter")
    runs, cur = [], [free[0]]
    for x in free[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            runs.append(cur)
            cur = [x]
    runs.append(cur)
    r = max(runs, key=len)
    return (r[0] + r[-1]) / 2


def txt(ws):
    """words of one line joined; no space when the printed gap is < 1 pt (subscripts, 'µ' + 'mol', '(' + '7')"""
    out = ""
    prev = None
    for w in sorted(ws, key=lambda w: w["x0"]):
        if prev is not None:
            out += "" if w["x0"] - prev["x1"] < 1.0 else " "
        out += w["text"]
        prev = w
    return out


PREFIX = {"non", "pre", "post", "anti", "co", "re", "multi", "semi", "self", "well", "high", "low", "short", "long", "life", "cost",
           "inter", "intra", "sub", "over", "under", "mid", "one", "two", "three", "single", "full", "part", "follow", "first", "second"}


def dehyph(text, doctxt):
    """'coor- dinated' -> 'coordinated', 'pre- eclampsia' -> 'pre-eclampsia': forms counted in the document text where line-end
    hyphens were removed (doctxt); when neither form occurs elsewhere, hyphen kept only after a usual prefix"""
    def fix(m):
        a, b = m.group(1), m.group(2)
        j, h = doctxt.count((a + b).lower()), doctxt.count((a + "-" + b).lower())
        if j or h:
            return a + b if j > h else a + "-" + b
        return a + "-" + b if a.lower() in PREFIX or a[:1].isupper() and len(a) <= 4 else a + b
    return re.sub(r"(\w+)- ([a-z]\w*)", fix, text)


def mkrec(d, name, rid, num, part, q, text, grade, ev, pages, method, remark=None, stype="recommandation", ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": d["pname"], "related_pathology_ids": d["rel"], "specialty": d["dom"][1],
            "source_society": "OMS (WHO)", "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
            "publication_date": d["date"], "recommendation_number": num, "guideline_part": part, "clinical_question": q, "recommendation_text": text,
            "recommendation_text_language": "en", "statement_type": stype, "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": ev, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[name],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": LIC}


def mkchunk(d, name, cid, ctype, q, text, pages, rec_ids=(), ok=True):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": "OMS (WHO)", "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[name],
            "source_page": ", ".join(f"p. {p}" for p in pages), "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"],
            "pathology_name": d["pname"], "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "en",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


def two_col_rows(L, xsplit, gap, win=8):
    """term/definition tables: rows = blocks of lines separated by a vertical gap > gap; returns [(term, definition, lines)]"""
    rows = []
    prev = None
    for y, ws in L:
        # the text column starts at a fixed abscissa (xsplit .. xsplit + 8); a line with no word there is a full-width label
        start = next((w["x0"] for w in ws if xsplit <= w["x0"] < xsplit + win), None)
        left = [w for w in ws if start is None or w["x0"] < start]
        right = [w for w in ws if start is not None and w["x0"] >= start]
        if prev is None or y - prev > gap:
            rows.append([[], [], []])
        if left:
            rows[-1][0].append(txt(left))
        if right:
            rows[-1][1].append(txt(right))
        rows[-1][2].append((txt(left), txt(right)))
        prev = y
    return rows


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    pdfp = os.path.join(batch, f"{name}.pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
    RAWN = [norm(p) for p in RAW]
    DOCTXT = re.sub(r"\S*-\n\S*", " ", " ".join(RAW)).lower()  # words broken at a line end are not counted
    out, och, bad = [], [], []

    def check(key, lines, pg):
        """each line must be found in pdftotext -raw of page pg (1-based)"""
        miss = [l for l in lines if l.strip() and norm(l) and norm(l) not in RAWN[pg - 1]]
        if miss:
            bad.append((key, miss[:3]))
        return not miss

    M_PL = ("Texte lu avec pdfplumber (géométrie : colonnes par abscisse) ; chaque ligne retrouvée dans l'extraction indépendante "
            "pdftotext -raw de sa page.")
    M_RAW = ("Énoncé lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction indépendante pdfplumber de sa page ; cotation "
             "retrouvée sur la page.")

    if name == "GDM2013":
        full = "\f".join(RAW)
        s4 = full.index("4. Recommendations\n4.1.")
        summ = norm(" ".join(RAW[2:7]))  # executive summary, PDF pages 3-7
        pat = re.compile(r"Recommendation (\d)\n(.*?)Quality of evidence: (.*?)\nStrength of recommendation: (.*?)\n", re.S)
        heads = {"1": "4.1. Classification of hyperglycaemia first detected during pregnancy", "2": "4.2. Diagnosis of diabetes mellitus in pregnancy",
                 "3": "4.3. Diagnosis of gestational diabetes mellitus"}
        es = re.compile(r"\n(\d)\. ((?:Hyperglycaemia|Diabetes|Gestational).*?)Quality of evidence", re.S)
        esum = {m.group(1): m.group(2) for m in es.finditer("\f".join(RAW[2:7]))}
        for m in pat.finditer(full, s4):
            n = m.group(1)
            pg = full[:m.start()].count("\f") + 1
            body = m.group(2)
            lines = [l for l in body.splitlines() if l.strip()]
            pltxt = norm(pdf.pages[pg - 1].extract_text() or "")
            miss = [l for l in lines if norm(l) not in pltxt]
            if miss:
                bad.append((n, miss))
            text = "\n".join(("• " + l[1:].strip()) if l.startswith("") else l for l in lines)
            text = re.sub(r"\n(?!• |\*)", " ", text)
            text = re.sub(r"(\S)\n\*", r"\1\n*", text)
            q, s = m.group(3).strip(), m.group(4).strip()
            if norm(f"Quality of evidence: {q}") not in pltxt or norm(f"Strength of recommendation: {s}") not in pltxt:
                bad.append((n, ["grade"]))
            e = esum.get(n)
            if e is None:
                bad.append((n, ["absent du résumé"]))
                remark = None
            elif norm(e) == norm(body):
                remark = "Formulation identique dans le résumé d'orientation (p. 4-6)."
            else:
                et = " ".join(e.replace("", "•").split())
                remark = f"Formulation différente dans le résumé d'orientation (p. 4-6) : « {et} »"
            out.append(mkrec(d, name, f"{d['id']}-R{n}", f"Recommendation {n}", "4. Recommendations", heads[n], text,
                             f"{s} (« Strength of recommendation »)", f"{q} (« Quality of evidence »)", [pg],
                             M_RAW + " Comparée au résumé d'orientation.", remark=remark,
                             stype="critères diagnostiques" if n != "1" else "classification", ok=not miss))
        if len(out) != 3:
            bad.append(("count", [len(out)]))
    elif name == "SEPSIS2017":
        p = pdf.pages[2]
        L = [l for l in (p.extract_text() or "").splitlines()]
        i = next(i for i, l in enumerate(L) if l.startswith("Box 2: The new WHO definition"))
        dl = L[i + 1:i + 3]
        ok = check("def", dl, 3)
        text = " ".join(" ".join(dl).split())
        assert text.startswith("Maternal sepsis is a life-threatening condition") and text.endswith("postpartum period."), text
        out.append(mkrec(d, name, f"{d['id']}-DEF", "Box 2", "Box 2: The new WHO definition of maternal sepsis", "Definition of maternal sepsis", text,
                         "Non gradée : définition proposée après une revue de la littérature et une consultation d'experts (avril 2016), p. 2",
                         None, [3], M_PL, stype="définition", ok=ok))
        # attributes agreed during the consultation: p. 2, right column (x >= 295) above Box 1 (top < 490), checked on the render
        pg = pdf.pages[1]
        flat = [(2, l) for l in (pg.crop((295, 60, pg.width, 490)).extract_text() or "").splitlines()]
        i0 = next(k for k, (pn, l) in enumerate(flat) if l.startswith("During the consultation, experts agreed"))
        i1 = next(k for k, (pn, l) in enumerate(flat) if k > i0 and l.startswith("comparability of data."))
        att = flat[i0:i1 + 1]
        ok2 = all(check("attr", [l], pn) for pn, l in att)
        body = re.sub(r"\s*\n\s*", " ", "\n".join(l for _, l in att))
        body = body.replace(" – ", "\n  – ").replace("  ", " ")
        body = re.sub(" ?[" + chr(0xF0B7) + chr(0xF09F) + "] ?", chr(10) + chr(0x2022) + " ", body)
        och.append(mkchunk(d, name, f"{d['id']}-C01", "practical_box", "Maternal sepsis: attributes of the identification criteria agreed by the experts",
                           f"OMS 2017 - {d['title']} - attributs des critères d'identification retenus par les experts (p. 2-3).\n" + body,
                           [2, 3], [f"{d['id']}-DEF"], ok=ok2))
    elif name == "HPV2022":
        paras, head, started, research = [], None, False, []
        prev_bold = False
        for pn in range(24, 29):
            page = pdf.pages[pn - 1]
            prev_y = None
            for y, ws in lines_geo(words(page, 0, 289, 40, 830)):
                main = [w for w in ws if w["size"] >= 8.6]
                if not main or "RELEVÉ" in txt(main) or "WEEKLY EPIDEMIOLOGICAL" in txt(main):
                    continue  # footnotes, page number, running head
                line_t = txt([w for w in ws if w["size"] >= 6])
                line_v = txt(ws)
                bold = all("Black" in w["fontname"] for w in main)
                if not started:
                    if bold and line_t == "WHO position":
                        started, head, prev_bold, prev_y = True, "WHO position", True, y
                    continue
                if bold:
                    head = head + " " + line_t if prev_bold and prev_y is not None and y - prev_y < 14 else line_t
                    prev_bold, prev_y = True, y
                    continue
                newp = prev_bold or not paras or (prev_y is not None and y - prev_y > 14) or \
                    (prev_y is None and paras[-1]["lines"][-1][1].rstrip().endswith(".") and not paras[-1]["lines"][-1][1].rstrip().endswith("e.g."))
                if newp:
                    paras.append({"head": head, "lines": [], "pages": []})
                cur = paras[-1]
                cur["lines"].append((pn, line_t, line_v))
                if pn not in cur["pages"]:
                    cur["pages"].append(pn)
                prev_bold, prev_y = False, y
        k = 0
        for p_ in paras:
            if p_.get("heading") or not p_["lines"]:
                continue
            ok = all(check(p_["head"], [lv], pn) for pn, _, lv in p_["lines"])
            text = " ".join(" ".join(t for _, t, _ in p_["lines"]).split()).replace(" - ", "- ")
            text = dehyph(text, DOCTXT)
            if p_["head"] == "Research priorities":
                research.append((text, p_["pages"], ok))
                continue
            k += 1
            out.append(mkrec(d, name, f"{d['id']}-P{k:02d}", f"WHO position, § {k}", "WHO position", p_["head"], text,
                             "Non indiquée dans le texte de la note de synthèse (tableaux GRADE et « evidence-to-recommendation » publiés à part, p. 1)",
                             None, p_["pages"], M_PL + " Colonne anglaise (x < 289) des pages bilingues ; appels de note retirés du texte.",
                             stype="position OMS", ok=ok))
        if research:
            och.append(mkchunk(d, name, f"{d['id']}-RESEARCH", "information_text", "HPV vaccines: research priorities (WHO position paper 2022)",
                               f"OMS 2022 - {d['title']} - Research priorities.\n" + "\n".join(t for t, _, _ in research),
                               sorted({p for _, ps, _ in research for p in ps}), ok=all(o for _, _, o in research)))
    elif name == "FISTCATH2018":
        full = "\f".join(RAW)
        m = re.search(r"RECOMMENDATION: (For women in the postoperative period.*?duration of catheterization\.)\nRemarks\n(.*?)\n3\.2 Summary of evidence", full, re.S)
        pg = full[:m.start()].count("\f") + 1
        lines = [l for l in m.group(1).splitlines() if l.strip()]
        pltxt = norm(pdf.pages[pg - 1].extract_text() or "")
        miss = [l for l in lines if norm(l) not in pltxt]
        if miss:
            bad.append(("R1", miss))
        text = " ".join(m.group(1).split())
        m2 = re.search(r"repair of simple obstetric urinary fistula:\n(For women in the postoperative period.*?duration of catheterization\.)", full, re.S)
        pg2 = full[:m2.start()].count("\f") + 1
        e = " ".join(m2.group(1).split())
        remark = ("Formulation identique dans le résumé d'orientation." if norm(e) == norm(text)
                  else f"Formulation du résumé d'orientation (p. {pg2}) : « {e} »")
        mq = re.search(r"The overall quality of the evidence was (low to moderate for critical outcomes)\.", full)
        pq = full[:mq.start()].count("\f") + 1
        out.append(mkrec(d, name, f"{d['id']}-R1", "Recommendation (unique)", "3.1 Recommendation",
                         "Duration of bladder catheterization after surgical repair of simple obstetric urinary fistula", text,
                         "Force non imprimée avec la recommandation (« is recommended as an alternative to longer duration of catheterization »)",
                         f"{mq.group(1)} (« overall quality of the evidence », p. {pq})", [pg], M_RAW, remark=remark, ok=not miss))
        rem = m.group(2)
        rl = [l for l in rem.splitlines() if l.strip()]
        ok = not [l for l in rl if norm(l) not in pltxt]
        rb = re.sub(r"\n(?!• )", " ", "\n".join(rl))
        och.append(mkchunk(d, name, f"{d['id']}-REMARKS", "practical_box", "Remarks of the Guideline Development Group on the recommendation",
                           f"OMS 2018 - {d['title']} - Recommendation and remarks (p. {pg}).\nRECOMMENDATION: {text}\nRemarks:\n{rb}",
                           [pg], [f"{d['id']}-R1"], ok=ok))
    elif name == "NEARMISS2011":
        # 2.1.1 definitions, p. 11 (two columns)
        p = pdf.pages[10]
        g = gutter(p, 272, 300, 100, 790)
        ls = []
        for a, b in ((0, g), (g, p.width)):
            ls += [txt(ws) for y, ws in lines_geo(words(p, a, b, 60, 800))]
        i0 = ls.index("This section provides essential operational defini-")
        i1 = next(i for i, l in enumerate(ls) if i > i0 and l.startswith("Sentinel units"))
        seg = ls[i0:i1]  # the last definition ('Sentinel units', organisational) runs onto p. 12 and is not kept
        ok = check("def", seg, 11)
        body = dehyph(" ".join(" ".join(seg).split()), DOCTXT)
        och.append(mkchunk(d, name, f"{d['id']}-DEF", "information_text", "WHO near-miss approach: definition of terms (section 2.1.1)",
                           f"OMS 2011 - {d['title']} - 2.1.1 Definition of terms used in the WHO near-miss approach (p. 11 ; colonne gauche puis "
                           f"droite ; la définition des « sentinel units », qui se poursuit p. 12, n'est pas reprise).\n" + body, [11], ok=ok))
        # Box 1, p. 13 (box rectangle, two columns)
        p = pdf.pages[12]
        r = max(p.rects, key=lambda r: (r["x1"] - r["x0"]) * (r["bottom"] - r["top"]))
        g = gutter(p.crop((r["x0"], r["top"], r["x1"], r["bottom"])), r["x0"] + 150, r["x1"] - 150)
        parts = []
        for a, b in ((r["x0"], g), (g, r["x1"])):
            L = lines_geo(words(p, a, b, r["top"], r["bottom"]))
            col = [txt(ws) for y, ws in L]
            ok_c = check("box1", col, 13)
            ok = ok and ok_c
            parts += col
        b1 = "\n".join(parts)
        b1 = re.sub(r"\n(?!• |–– |Severe maternal complications|Critical interventions|Life-threatening conditions|Maternal vital status)", " ", b1)
        b1 = dehyph(b1, DOCTXT)
        och.append(mkchunk(d, name, f"{d['id']}-BOX1", "information_table", "WHO near-miss approach: inclusion criteria (Box 1), including the near-miss criteria",
                           f"OMS 2011 - {d['title']} - Box 1. Inclusion criteria for baseline assessment of quality of care (p. 13 ; encadré à deux colonnes, "
                           f"colonne gauche puis colonne droite). Les valeurs sont recopiées telles qu'imprimées (créatinine en « µmol/ml » dans l'encadré, "
                           f"« µmol/l » dans le glossaire de l'annexe 1).\n" + b1, [13], ok=ok))
        # Box 3, p. 16 (below the Box 2 table)
        p = pdf.pages[15]
        L = lines_geo(words(p, 0, p.width, 0, 790))
        i0 = next(i for i, (y, ws) in enumerate(L) if txt(ws).startswith("Box 3. Maternal near-miss indicators"))
        col = [txt(ws) for y, ws in L[i0:]]
        ok = check("box3", col, 16)
        rows = []
        for y, ws in L[i0 + 1:]:
            t = txt(ws)
            if rows and y - prev > 14:
                rows.append(t)
            elif rows:
                rows[-1] += " " + t
            else:
                rows.append(t)
            prev = y
        rows = [dehyph(r_, DOCTXT) for r_ in rows]
        och.append(mkchunk(d, name, f"{d['id']}-BOX3", "information_table", "WHO near-miss approach: maternal near-miss indicators (Box 3)",
                           f"OMS 2011 - {d['title']} - Box 3. Maternal near-miss indicators (p. 16).\n" + "\n".join("- " + r_ for r_ in rows), [16], ok=ok))
        # Box 4, p. 17: label column x < 170, text column x >= 170; rows separated by gaps > 13
        p = pdf.pages[16]
        L = lines_geo(words(p, 0, p.width, 140, 800))
        fi = next(i for i, (y, ws) in enumerate(L) if txt(ws).startswith("aLower proportions"))
        foot = [txt(ws) for y, ws in L[fi:]]  # box footnote 'a', full width
        L = L[:fi]
        rows = two_col_rows(L, 170, 13)
        ok = all(check("box4", [a for a, b in r_[2] if a] + [b for a, b in r_[2] if b], 17) for r_ in rows) and check("box4-note", foot, 17)
        out_rows = []
        for lab, dfn, _ in rows:
            lab_t = re.sub(r"indicatora$", "indicator (note a)", " ".join(lab)).rstrip(":")
            dfn_t = dehyph(" ".join(" ".join(dfn).split()), DOCTXT)
            out_rows.append(f"{lab_t} : {dfn_t}" if dfn_t else f"## {lab_t}")
        out_rows.append("Note a : " + " ".join(foot)[1:])
        och.append(mkchunk(d, name, f"{d['id']}-BOX4", "information_table",
                           "WHO near-miss approach: operational definitions of severe maternal complications, standard care and process indicators (Box 4)",
                           f"OMS 2011 - {d['title']} - Box 4. Operational definitions of severe maternal complication, selected evidence-based "
                           f"recommendations and process indicators (p. 17 ; tableau sans filets lu par géométrie, libellé : texte).\n" + "\n".join(out_rows),
                           [17], ok=ok))
        # Annex 1 glossary p. 23-24: definition column = most frequent abscissa right of 150 on each page
        gl = []
        okg = True
        for pn in (23, 24):
            p = pdf.pages[pn - 1]
            L = lines_geo(words(p, 0, p.width, 60, 800))
            L = [(y, ws) for y, ws in L if not txt(ws).startswith("Annex 1.")]
            xdef = Counter(round(w["x0"]) for y, ws in L for w in ws if w["x0"] > 150).most_common(1)[0][0]  # definition column (204 odd / 232 even page)
            rows = two_col_rows(L, xdef - 3, 13.5)
            okg = okg and all(check("gloss", [a for a, b in r_[2] if a] + [b for a, b in r_[2] if b], pn) for r_ in rows)
            for lab, dfn, _ in rows:
                gl.append(f"- {' '.join(lab)} : {dehyph(' '.join(' '.join(dfn).split()), DOCTXT)}")
        half = (len(gl) + 1) // 2
        for ci, part in enumerate((gl[:half], gl[half:]), 1):
            och.append(mkchunk(d, name, f"{d['id']}-GLOSS{ci}", "information_table", "WHO near-miss approach: near-miss criteria glossary (Annex 1)",
                               f"OMS 2011 - {d['title']} - Annex 1. The near-miss criteria glossary (p. 23-24 ; partie {ci}/2).\n" + "\n".join(part),
                               [23, 24], ok=okg))
    elif name == "SCC2015":
        names = {14: "Pause point 1 - On admission", 15: "Pause point 2 - Just before pushing (or before caesarean)",
                 16: "Pause point 3 - Soon after birth (within 1 hour)", 17: "Pause point 4 - Before discharge"}
        for pn, q in names.items():
            # text in the order of the PDF text layer (pdftotext -raw), which follows the blocks of the checklist design;
            # each line checked against pdfplumber's text of the page; tick-box glyphs (private-use characters) dropped
            ls = [re.sub("[\ue000-\uf8ff]", "", l).strip() for l in RAW[pn - 1].splitlines()]
            ls = [" ".join(re.sub("[" + chr(0) + "-" + chr(31) + "]", " ", l).split()) for l in ls]
            ls = [l for l in ls if l and not l.isdigit() and not l.startswith(("For more information", "Responsibility for the interpretation", "from its use."))]
            pltxt = norm(pdf.pages[pn - 1].extract_text() or "")
            miss = [l for l in ls if norm(l) and norm(l) not in pltxt]
            if miss:
                bad.append((q, miss[:3]))
            body = "\n".join(ls)
            body = re.sub(r"•\n", "• ", body)
            och.append(mkchunk(d, name, f"{d['id']}-PP{pn - 13}", "practical_box", f"WHO Safe Childbirth Checklist: {q}",
                               f"OMS 2015 - WHO Safe Childbirth Checklist - {q} (p. {pn} ; texte dans l'ordre de la couche texte du PDF, "
                               f"cases à cocher rendues par leurs libellés).\n" + body, [pn], ok=not miss))
    elif name == "FISTULA2006":
        secs, cur = [], None
        tables = []
        TPAGES = {pn for pn in range(41, 55) if "Defining criteria" in (pdf.pages[pn - 1].extract_text() or "")}
        for pn in range(41, 55):
            p = pdf.pages[pn - 1]
            L = lines_geo(words(p, 0, p.width, 70, 790))
            for y, ws in L:
                t = txt(ws)
                sz = max(w["size"] for w in ws)
                bold = all("Bold" in w["fontname"] for w in ws)
                if sz >= 15.5:
                    secs.append({"head": t, "lines": [], "pages": [pn], "lvl": 0})
                    continue
                if abs(sz - 10) < 0.3 and pn in TPAGES:  # Annex A grid (p. 52)
                    tables.append((pn, y, ws))
                    continue
                if bold and sz >= 11:
                    if secs and secs[-1]["lines"] == [] and secs[-1]["lvl"] == 1 and pn == secs[-1]["pages"][-1] and y - secs[-1]["y"] < 20:
                        secs[-1]["head"] += " " + t
                        secs[-1]["y"] = y
                        continue
                    secs.append({"head": t, "lines": [], "pages": [pn], "lvl": 1, "y": y})
                    continue
                if not secs:
                    continue
                if all("Myriad-Italic" in w["fontname"] for w in ws):
                    t = "## " + t + " :"  # run-in sub-heading (Myriad italic)
                elif pn >= 52 or (secs[-1]["lines"] and secs[-1]["lines"][-1][1].startswith("## ")):
                    t = "|| " + t  # Annex A lists (one item per line) and first line after a sub-heading
                secs[-1]["lines"].append((pn, t))
                if pn not in secs[-1]["pages"]:
                    secs[-1]["pages"].append(pn)
        # merge chapter-title entries (lvl 0) into following headings
        chap = "3 Clinical and surgical principles for the management and repair of obstetric fistula"  # title above y = 70 on p. 41
        k = 0
        for s_ in secs:
            if s_["lvl"] == 0:
                if s_["head"].startswith("Annex A"):
                    chap = "Annex A: The classification of obstetric fistula"
                if not s_["lines"]:
                    continue
            if not s_["lines"] or s_["head"].startswith("Suggestions for further reading"):
                continue
            ok = all(check(s_["head"], [t[3:].removesuffix(" :") if t[:3] in ("## ", "|| ") else t], pn) for pn, t in s_["lines"])
            body = "\n".join(t for _, t in s_["lines"])
            body = re.sub(r"\n(?!• |– |## |\|\| )", " ", body)
            body = body.replace("|| ", "")
            body = dehyph(body, DOCTXT)
            pieces = [body]
            if len(body) > 3300:
                sents = re.split(r"(?<=[.;:])\s+(?=[A-Z•])", body)
                pieces, acc = [], ""
                for s2 in sents:
                    if acc and len(acc) + len(s2) > 3000:
                        pieces.append(acc)
                        acc = s2
                    else:
                        acc = (acc + " " + s2).strip()
                pieces.append(acc)
            for pi, piece in enumerate(pieces, 1):
                k += 1
                suffix = f" (partie {pi}/{len(pieces)})" if len(pieces) > 1 else ""
                och.append(mkchunk(d, name, f"{d['id']}-S{k:02d}", "information_text", f"Obstetric fistula: {s_['head']}",
                                   f"OMS 2006 - {d['title']} - {chap or ''} - {s_['head']}{suffix} (p. {', '.join(map(str, s_['pages']))}).\n" + piece,
                                   s_["pages"], ok=ok))
        # Annex A tables: header row gives the column bounds
        by_page = {}
        for pn, y, ws in tables:
            by_page.setdefault(pn, []).append((y, ws))
        ti = 0
        for pn, L in by_page.items():
            hdr = next(((y, ws) for y, ws in L if txt(ws).startswith("Defining criteria")), None)
            if hdr is None:
                rows = [txt(ws) for y, ws in L]
                ok = check("annexA", rows, pn)
                ti += 1
                och.append(mkchunk(d, name, f"{d['id']}-T{ti}", "information_table", "Obstetric fistula: classification (Annex A)",
                                   f"OMS 2006 - {d['title']} - Annex A, tableau (p. {pn}, lignes dans l'ordre de lecture).\n" + "\n".join(rows), [pn], ok=ok))
                continue
            hy, hws = hdr
            xs = [hws[0]["x0"]] + [w["x0"] for w in hws if w["text"].startswith(("Good", "Complicated"))]
            body = [(y, ws) for y, ws in L if y > hy + 2]
            rows = []
            prev = None
            for y, ws in body:
                cells = [[w for w in ws if xs[i] - 2 <= w["x0"] < (xs[i + 1] - 2 if i + 1 < len(xs) else 9999)] for i in range(len(xs))]
                if txt(ws).startswith("*"):
                    rows.append(["NOTE", txt(ws), ""])
                    prev = y
                    continue
                if cells[0] and (prev is None or y - prev > 13.5) or not rows:
                    rows.append([txt(c) for c in cells])
                else:
                    rows[-1] = [(a + " " + txt(c)).strip() for a, c in zip(rows[-1], cells)]
                prev = y
            # each cell fragment of each printed line found in pdftotext -raw (whole lines are not: raw reads the grid by column)
            frags = [txt([w for w in ws if xs[i] - 2 <= w["x0"] < (xs[i + 1] - 2 if i + 1 < len(xs) else 9999)]) for y, ws in L for i in range(len(xs))]
            ok = check("annexA-cell", [f for f in frags if f], pn)
            head = " | ".join(txt([w for w in hws if xs[i] - 2 <= w["x0"] < (xs[i + 1] - 2 if i + 1 < len(xs) else 9999)]) for i in range(len(xs)))
            lines = [head] + [(" | ".join(r_) if r_[0] != "NOTE" else r_[1]) for r_ in rows]
            ti += 1
            och.append(mkchunk(d, name, f"{d['id']}-T{ti}", "information_table",
                               "Obstetric fistula: classification by anticipated difficulty of repair (Annex A)",
                               f"OMS 2006 - {d['title']} - Annex A, criteria based on the degree of anticipated difficulty of the repair (p. {pn} ; "
                               f"tableau lu par géométrie, colonnes : critère | bon pronostic/simple | compliqué/incertain).\n" + "\n".join(lines), [pn], ok=ok))
    # negative control on records and chunks
    neg = []
    for item in [r_["recommendation_text"] for r_ in out[:10]] + [c["text"].split("\n", 1)[-1] for c in och[:6]]:
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), item, count=1) if re.search(r"\d", item) else item[::-1]
        a_l = [l for l in alt.split("\n") if len(norm(l)) > 8]
        neg.append(all(any(norm(l) in rp for rp in RAWN) for l in a_l) if a_l else False)
    report[name] = dict(records=len(out), chunks=len(och), stated=d["stated"], not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": d["id"], "source_society": "OMS (WHO)", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": f"https://iris.who.int/handle/{d['handle']}", "access_date": "2026-11-20",
                 "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
                 "status": "en vigueur (IRIS OMS)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et qualité/certitude recopiées séparément, telles qu'imprimées ; vides quand le document n'en donne pas."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": LIC,
                 "counts": {"records": len(out), "chunks": len(och), "stated": d["stated"], "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

# recommendation-group chunks
for did in dict.fromkeys(r["source_document_id"] for r in recs):
    d = next(x for x in DOCS.values() if x["id"] == did)
    name = next(k for k, x in DOCS.items() if x["id"] == did)
    rs = [r for r in recs if r["source_document_id"] == did]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2800:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"OMS {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0].split(" :")[0] + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
            lines.append(f"- {r['recommendation_number']} [{g}] {r['recommendation_text']}")
        pages = list(dict.fromkeys(p.strip() for x in items for p in x["source_page"].split(" (")[0].split(",")))
        chunks.append({**mkchunk(d, name, f"{did}-K{ci:02d}", "recommendation_group", q, "\n".join(lines), [], [x["recommendation_id"] for x in items]),
                       "source_page": ", ".join(pages)})

for k_, v in report.items():
    print(k_, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
assert all(n == 1 for n in Counter(c["chunk_id"] for c in chunks).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], "|", r["recommendation_grade"][:40], "|", r["evidence_level"], "|", r["clinical_question"], "|", r["recommendation_text"][:300])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:400])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], c["source_page"], len(c["text"]), "\n", c["text"][:1500], "\n")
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
