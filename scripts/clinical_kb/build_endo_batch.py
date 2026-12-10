"""Build verified records for the Endocrine Society / Pituitary Society documents supplied as PDF by the project lead (04/12/2026).

Usage: python -P -E build_endo_batch.py <batch_dir> <out_dir> [--dry] [--show] [--only pheo2014,prl2011,pituitary2023]

batch_dir = data/clinical_kb/sources/_endo_batch (<name>.pdf + <name>.raw.txt = pdftotext -raw, independent extractor).
- Endocrine Society clinical practice guidelines (JCEM): pheochromocytoma/paraganglioma 2014, hyperprolactinemia 2011.
  The 'SUMMARY OF RECOMMENDATIONS' list is read with pdfplumber in reading order (left then right column). Each numbered
  recommendation may hold several graded statements: one record per statement '(1|⊕⊕⊕○)', or '(Ungraded recommendation)'.
  The grade is printed with three fonts: number in Sabon-Bold, the bar in MathematicalPi-Three '(cid:2)', the circles in
  OurOwn-CJS as letters 'Q' (cross-filled circle ⊕) and 'E' (open circle ○): read on the rendered page (04/12/2026).
  Strength (1 = strong, 'we recommend'; 2 = weak, 'we suggest') and quality of evidence (⊕ circles) are two printed fields
  kept apart (recommendation_grade / evidence_level), with the definitions copied from the PDF.
- Pituitary Society international Consensus Statement 2023 (Nat Rev Endocrinol 19:722-740): bullet statements ending with
  '(strong)' or '(weak)'; strength only (Box 1: weak = very low or low quality evidence, strong = moderate or high
  quality evidence); evidence_level null (no separate level is printed per statement).
Every text is verified in pdftotext -raw (alphanumeric normalisation); the OUP download watermark lines are dropped.
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
ACCESS = "2026-12-04"
LIC = "PDF fourni par le responsable du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json)."
WM = re.compile(r"Downloaded from https://|by guest on \d")
FURN = re.compile(r"^\d{3,4}$|^\d{3,4} (Melmed|Lenders) et al|J Clin Endocrin|jcem\.endojournals\.org|^doi: 10\.1210|Nature Reviews Endocrinology \| Volume|^Consensus statement$")
D = {
    "pheo2014": dict(fmt="endo", doc_id="ENDO-PPGL-2014", society="Endocrine Society",
                     title="Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline",
                     version="J Clin Endocrinol Metab 2014;99(6):1915–1942", date="2014-06", doi="10.1210/jc.2014-1498",
                     pid="OB-24", rel=[], specialty="Obstétrique", end="METHOD OF DEVELOPMENT OF EVIDENCE",
                     ref="OB-24 « Endocrine Society – Pheochromocytoma and paraganglioma (2014) »",
                     scope="Guideline générale (adultes) ; la fiche OB-24 la cite pour les endocrinopathies maternelles : les énoncés ne sont pas spécifiques de la grossesse sauf mention."),
    "prl2011": dict(fmt="endo", doc_id="ENDO-HYPERPRL-2011", society="Endocrine Society",
                    title="Diagnosis and Treatment of Hyperprolactinemia: An Endocrine Society Clinical Practice Guideline",
                    version="J Clin Endocrinol Metab 2011;96(2):273–288", date="2011-02", doi="10.1210/jc.2010-1692",
                    pid="GY-04", rel=[], specialty="Gynécologie", end="Acknowledgments",
                    ref="GY-04 « Endocrine Society – Diagnosis and treatment of hyperprolactinemia (2011) »", scope=None),
    "pituitary2023": dict(fmt="pit", doc_id="PITUITARY-PRL-2023", society="Pituitary Society",
                          title="Diagnosis and management of prolactin-secreting pituitary adenomas: a Pituitary Society international Consensus Statement",
                          version="Nat Rev Endocrinol 2023;19:722–740", date="2023-12", doi="10.1038/s41574-023-00886-5",
                          pid="GY-04", rel=[], specialty="Gynécologie",
                          ref="GY-04 « Pituitary Society – International consensus statement on diagnosis and management of prolactinomas (2023) »",
                          scope=None),
}
NAMES = {"OB-24": "Autres endocrinopathies maternelles", "GY-04": "Hyperprolactinémie et adénomes hypophysaires"}
QUAL = {"⊕○○○": "very low quality", "⊕⊕○○": "low quality", "⊕⊕⊕○": "moderate quality", "⊕⊕⊕⊕": "high quality"}


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


# symbol-font glyphs read on the rendered pages (04/12/2026); a code is only valid in its own PDF (font subsets differ)
SYM = {"pheo2014": {("MathematicalPi-Three", "(cid:2)"): "|", ("MathematicalPi-One", "(cid:2)"): "α",
                    ("Universal-GreekwithMathPi", "(cid:2)"): ">"},
       "prl2011": {("Universal-GreekwithMathPi", "(cid:1)"): "|"}}
CUR = {"sym": {}}


def glyph(c):
    f = c["fontname"].split("+")[-1]
    if f.startswith("OurOwn"):
        return {"Q": "⊕", "E": "○"}.get(c["text"], c["text"])
    return CUR["sym"].get((f, c["text"]), c["text"])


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
        for k, c in enumerate(r):
            if c["text"].isspace():
                nxt = next((d for d in r[k + 1:] if not d["text"].isspace()), None)
                if (prev is not None and c["x0"] < prev["x1"] - 1) or (nxt is not None and nxt["x0"] < c["x1"] - 1):
                    continue
                if not t.endswith(" "):
                    t += " "
                prev = c
                continue
            if prev is not None and c["x0"] - prev["x1"] > 0.1 * c["size"] and not t.endswith(" "):
                t += " "
            t += glyph(c)
            prev = c
        out.append({"top": r[0]["top"], "x0": min((c["x0"] for c in r if c["text"].strip()), default=r[0]["x0"]), "text": t.strip(), "fonts": Counter(c["fontname"].split("+")[-1] for c in r if c["text"].strip()),
                    "size": Counter(round(c["size"], 1) for c in r if c["text"].strip()).most_common(1)[0][0] if any(c["text"].strip() for c in r) else 0})
    return out


def reading_lines(pdf, min_size=6.0, keep=None):
    """lines of every page, left column then right column; superscript reference calls (< min_size) dropped"""
    L = []
    for pno, page in enumerate(pdf.pages, 1):
        mid = (page.bbox[0] + page.bbox[2]) / 2  # the 2011 PDF has a page box shifted by 9 pt
        for side in (0, 1):
            # ArialMT = the publisher's vertical download watermark (never copied)
            pool = [c for c in page.chars if not c["fontname"].endswith("ArialMT") and (keep is None or keep(c)) and ((c["x0"] + c["x1"]) / 2 < mid) == (side == 0)
                    and c["x0"] < page.bbox[2] - 15]
            cs = [c for c in pool if c["size"] >= min_size]
            # small glyphs: superscript reference calls are dropped; a subscript glued to the previous glyph and sitting on
            # or below its baseline is kept on that line ('β2-transferrin', Pituitary Society p. 8)
            for c in pool:
                if c["size"] >= min_size or not c["text"].strip():
                    continue
                left = [d for d in cs if abs(d["x1"] - c["x0"]) < 0.8 and abs(d["top"] - c["top"]) < 8]
                if left and c["bottom"] >= left[0]["bottom"] - 0.5:
                    cs.append({**c, "top": left[0]["top"]})
            for r in rows_of(cs):
                if r["text"] and not WM.search(r["text"]) and not FURN.search(r["text"]):
                    L.append({**r, "page": pno, "side": side})
    return L


HYPH_KEEP = ("non", "pre", "post", "anti", "self", "well", "long", "short", "high", "low", "first", "second", "third", "half",
             "co", "re", "multi", "follow", "dose", "life", "ultra", "cross", "mid")


def join(lines, vocab):
    t = ""
    for l in lines:
        if t.endswith("-") and re.search(r"[A-Za-z]-$", t) and re.match(r"[a-z]", l):
            a = re.search(r"([A-Za-z]+)-$", t).group(1)
            b = re.match(r"[a-z]+", l).group(0)
            if (a + b).lower() in vocab and (a + "-" + b).lower() not in vocab:
                t = t[:-1] + l
            elif (a + "-" + b).lower() in vocab or a.lower() in HYPH_KEEP:
                t += l
            else:
                t = t[:-1] + l
        else:
            t += (" " if t else "") + l
    return " ".join(clean(t).split())


GR = re.compile(r"\((?:([12])\s*[|/]\s*([⊕○]{4})|(Ungraded (?:recommendation|best practice statement)))\)\.?")


def parse_endo(pdf, M, vocab):
    L = reading_lines(pdf)
    i0 = next(i for i, l in enumerate(L) if l["text"] == "SUMMARY OF RECOMMENDATIONS")
    i1 = next(i for i, l in enumerate(L) if i > i0 and l["text"].startswith(M["end"]))
    items, sec = [], None
    for l in L[i0 + 1:i1]:
        t = l["text"]
        m_sec = re.match(r"^(\d{1,2})\.0\.?\s+(.*)", t)
        m_rec = re.match(r"^(\d{1,2}\.\d{1,2})\.?\s*(.*)", t)
        if m_sec:
            sec = {"num": m_sec.group(1), "title": m_sec.group(2), "page": l["page"]}
            items.append({"kind": "sec", **sec, "lines": []})
        elif m_rec and not m_rec.group(1).endswith(".0"):
            items.append({"kind": "rec", "num": m_rec.group(1), "page": l["page"], "lines": [m_rec.group(2)], "sec": sec})
        elif items:
            items[-1]["lines"].append(t)
    out = []
    for it in items:
        if it["kind"] == "sec":
            continue
    # section titles may wrap over two lines
    for k, it in enumerate(items):
        if it["kind"] == "sec" and it["lines"]:
            it["title"] = join([it["title"]] + it["lines"], vocab)
    for it in items:
        if it["kind"] != "rec":
            continue
        text = join(it["lines"], vocab)
        parts, pos = [], 0
        for m in GR.finditer(text):
            parts.append((text[pos:m.start()].strip(), m))
            pos = m.end()
        tail = text[pos:].strip()
        sec = next((s for s in items if s["kind"] == "sec" and s["num"] == it["num"].split(".")[0]), None)
        for j, (stmt, m) in enumerate(parts, 1):
            out.append({"num": it["num"] + (f" (énoncé {j})" if len(parts) > 1 else ""), "page": it["page"],
                        "section": f"{sec['num']}.0 {sec['title']}" if sec else None, "text": stmt,
                        "strength": m.group(1), "quality": m.group(2), "ungraded": m.group(3), "raw_grade": m.group(0)})
        if tail or not parts:
            out.append({"num": it["num"], "page": it["page"], "section": None, "text": tail or text, "strength": None,
                        "quality": None, "ungraded": None, "raw_grade": None, "problem": "texte sans cotation à la fin"})
    return out


def parse_pit(pdf, vocab):
    # body text = HardingText; boxes, figure captions and running heads = GraphikNaturel, except the section titles
    # (GraphikNaturel-Semibold 10.8 pt): Box 1 sits inside a column and would otherwise interrupt a statement (p. 3)
    keep = lambda c: "GraphikNaturel" not in c["fontname"] or ("Semibold" in c["fontname"] and 10 <= c["size"] < 12)
    L = reading_lines(pdf, min_size=7.0, keep=keep)
    left = {}
    for l in L:
        k = (l["page"], l["side"])
        left[k] = min(left.get(k, 1e9), l["x0"])
    bullets, sec, sub, cur, last, last_sub = [], None, None, None, None, None
    for l in L:
        t = l["text"]
        f = l["fonts"].most_common(1)[0][0] if l["fonts"] else ""
        if (f.startswith("HardingText-Bold") or f.startswith("GraphikNaturel-Semibold")) and l["size"] >= 10:
            sec, sub, cur, last_sub = t, None, None, None
            continue
        if f.startswith("HardingText-Semibold") and 8.5 <= l["size"] < 10:
            # a sub-heading may wrap over two lines
            if last_sub is not None and last_sub["page"] == l["page"] and last_sub["side"] == l["side"] and l["top"] - last_sub["top"] < 14:
                sub = sub + " " + t
            else:
                sub = t
            last_sub, cur = l, None
            continue
        last_sub = None
        if t.startswith("•"):
            cur = {"page": l["page"], "lines": [t.lstrip("• \t").strip()], "section": sec, "sub": sub}
            bullets.append(cur)
            last = l
            continue
        if cur is None:
            continue
        indented = l["x0"] - left[(l["page"], l["side"])] >= 12
        new_col = (l["page"], l["side"]) != (last["page"], last["side"])
        if indented and (new_col or l["top"] - last["top"] < 14):
            cur["lines"].append(t)  # hanging indent of the bullet text (17 pt), line pitch about 11 pt
            last = l
        else:
            cur = None  # first-line indent of a body paragraph (larger gap above): the bullet is over
    out = []
    for b in bullets:
        txt = join(b["lines"], vocab)
        pos = 0
        ms = list(re.finditer(r"\((strong|weak)\)\.?", txt))
        if not ms:
            continue  # bullet of the running text, not a consensus statement
        for m in ms:
            out.append({"page": b["page"], "section": b["section"], "sub": b["sub"], "text": txt[pos:m.start()].strip(),
                        "lines": b["lines"], "strength": m.group(1), "raw_grade": m.group(0)})
            pos = m.end()
        tail = txt[pos:].strip()
        if tail:
            out.append({"page": b["page"], "section": b["section"], "sub": b["sub"], "text": tail, "lines": b["lines"],
                        "strength": None, "raw_grade": ""})
    return out


all_recs, all_chunks, all_src, all_failed, report, NEG = [], [], [], [], {}, {}
for key, M in D.items():
    if ONLY and key not in ONLY:
        continue
    CUR["sym"] = SYM.get(key, {})
    pdf_path = os.path.join(batch, f"{key}.pdf")
    pdf = pdfplumber.open(pdf_path)
    raw = open(os.path.join(batch, f"{key}.raw.txt"), encoding="utf-8").read()
    raw_c = "\n".join(l for l in raw.splitlines() if not WM.search(l) and not FURN.search(l.strip()))
    vocab = Counter(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", clean(raw_c)))
    NR = norm(raw_c)
    # pdftotext writes the grade circles as letters Q/E and the bar as an unknown glyph: compare with that spelling
    NRq = NR
    url = f"https://doi.org/{M['doi']}"
    if M["fmt"] == "endo":
        P = parse_endo(pdf, M, vocab)
        dehy = re.sub(r"([a-z])-\s+([a-z])", lambda x: x.group(1) + x.group(2), " ".join(clean(raw_c).split()))
        m = re.search(r"(strong\s+recommendations\s+use\s+the\s+phrase.*?high\s+quality\.)", dehy)
        conv = {"strength": " ".join(m.group(1).split()).replace("QEEE", "⊕○○○").replace("QQEE", "⊕⊕○○").replace("QQQE", "⊕⊕⊕○").replace("QQQQ", "⊕⊕⊕⊕"),
                "source": "Méthode GRADE décrite dans le guideline (section « Method of development of evidence-based clinical practice guidelines »).",
                "note": "Force (1 = forte, « we recommend » ; 2 = faible, « we suggest ») et qualité des preuves (cercles ⊕/○) sont deux champs distincts."}
    else:
        P = parse_pit(pdf, vocab)
        b = " ".join(clean(raw_c).split())
        m = re.search(r"(Weak: based on very low quality or low quality evidence).*?(Strong: based on moderate quality or high quality evidence)", b)
        conv = {"weak": m.group(1), "strong": m.group(2), "source": "Box 1 du Consensus Statement",
                "note": "Seule la force (strong/weak) est imprimée après chaque énoncé ; aucun niveau de preuve distinct par énoncé."}
    recs, nfail = [], 0
    for k, r in enumerate(P, 1):
        if M["fmt"] == "endo":
            probe = r["text"] + " " + (r["raw_grade"] or "").replace("⊕", "Q").replace("○", "E")
            ok = r.get("problem") is None and "(cid:" not in r["text"] and norm(r["text"]) in NR and norm(probe) in NRq
            grade = (f"{r['strength']} – {'recommandation forte (« we recommend »)' if r['strength'] == '1' else 'recommandation faible (« we suggest »)'} (Endocrine Society, GRADE)"
                     if r["strength"] else ("Ungraded recommendation (énoncé non gradé, imprimé tel quel)" if r["ungraded"] else None))
            ev = f"{r['quality']} – {QUAL[r['quality']]} (GRADE, Endocrine Society)" if r["quality"] else None
            num, part, q = r["num"], r["section"], r["section"]
        else:
            ok = norm(r["text"]) in NR and norm(r["text"] + r["raw_grade"]) in NR
            if not ok and all(norm(x) in NR for x in r["lines"]) and norm(r["raw_grade"]) in NR:
                # pdftotext places a Greek letter of another font elsewhere on the line (p. 8, beta-transferrin): each printed
                # line is found, in its own words
                ok = True
            grade = (f"{r['strength']} (Pituitary Society : {'strong = preuves de qualité modérée ou élevée' if r['strength'] == 'strong' else 'weak = preuves de qualité très faible ou faible'})"
                     if r["strength"] else None)
            ev, num = None, f"S{k:03d} (numéro d'ordre attribué à l'extraction ; énoncés non numérotés)"
            part = r["section"]
            q = " > ".join(x for x in (r["section"], r["sub"]) if x)
        st = "VERIFIED" if ok else "PARTIALLY_VERIFIED"
        nfail += not ok
        rid = f"{M['doc_id']}-R{k:03d}"
        recs.append({
            "recommendation_id": rid, "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
            "related_pathology_ids": M["rel"] or None, "specialty": M["specialty"], "source_society": M["society"],
            "source_document_id": M["doc_id"], "document_title": M["title"], "document_version": M["version"],
            "publication_date": M["date"], "recommendation_number": num, "guideline_part": part, "clinical_question": q,
            "recommendation_text": r["text"], "recommendation_text_language": "en", "document_remark": M["scope"],
            "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None, "diagnostic_criteria": None,
            "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None, "medication": None,
            "dosage": None, "administration_route": None, "treatment_duration": None, "contraindications": None,
            "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": ev, "recommendation_grade": grade, "grade_definition": None,
            "version_tag": M["date"][:4], "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": url, "source_page": f"p. {r['page']} (PDF)",
            "source_excerpt": " ".join(r["text"].split()[:25]) + (" ..." if len(r["text"].split()) > 25 else ""),
            "extraction_status": st,
            "verification_method": (("Énoncé lu dans la liste « Summary of recommendations » (pdfplumber, colonnes dans l'ordre de lecture) ; "
                                     "cotation imprimée lue glyphe par glyphe (⊕ = « Q », ○ = « E » de la police OurOwn-CJS, vérifié sur le rendu) ; "
                                     "texte et cotation retrouvés à l'identique dans pdftotext") if M["fmt"] == "endo" else
                                    ("Énoncé à puce terminé par « (strong) » ou « (weak) » (pdfplumber, colonnes dans l'ordre de lecture) ; "
                                     "texte et force retrouvés à l'identique dans pdftotext")) + "." if ok else
                                   "Texte non retrouvé à l'identique dans pdftotext : à relire sur le PDF.",
            "licence_note": f"© {M['society']} ; {LIC}"})
    for r in recs:
        if r["recommendation_grade"] and M["fmt"] == "endo":
            r["grade_definition"] = conv["strength"]
        elif M["fmt"] == "pit" and r["recommendation_grade"]:
            r["grade_definition"] = conv["strong"] if r["recommendation_grade"].startswith("strong") else conv["weak"]
        elif M["fmt"] == "pit":
            r["document_remark"] = ("Phrase imprimée dans la même puce qu'un énoncé coté, sans cotation propre : "
                                    "aucune force n'est attribuée (non coté dans le document).")
    # chunks: one per section (split when long)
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
            n = len(r["recommendation_text"]) + 90
            if cur and size + n > 3200:
                parts.append(cur); cur, size = [], 0
            cur.append(r); size += n
        parts.append(cur)
        for part in parts:
            ci += 1
            head = f"{M['society']} {M['date'][:4]} - {M['title'].split(':')[0]} - {q or 'Recommandations'}."
            lines = [head]
            for r in part:
                g = r["recommendation_grade"] or "non gradé"
                if M["fmt"] == "endo":
                    g = (r["recommendation_grade"] or "").split(" (")[0] + (f" | {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
                    lines.append(f"- {r['recommendation_number']} [{g}] {r['recommendation_text']}")
                else:
                    lines.append(f"- [{g.split(' (')[0]}] {r['recommendation_text']}")
            pages = sorted({int(re.search(r"\d+", r["source_page"]).group(0)) for r in part})
            chunks.append({"chunk_id": f"{M['doc_id']}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                           "source_society": M["society"], "source_document_id": M["doc_id"], "document_title": M["title"],
                           "document_version": M["version"], "publication_date": M["date"], "source_url": url,
                           "source_page": ", ".join(f"p. {p}" for p in pages) + " (PDF)", "domain": M["specialty"], "specialty": M["specialty"],
                           "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
                           "recommendation_ids": [r["recommendation_id"] for r in part], "clinical_question": q, "language": "en+fr",
                           "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
    # negative control
    pr = next(r for r in recs if re.search(r"\d", r["recommendation_text"]) or "recommend" in r["recommendation_text"])
    t = pr["recommendation_text"]
    alts = [x for x in (t.replace("recommend", "do not recommend", 1), re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), t, count=1),
                        t.replace("patients", "women", 1)) if norm(x) != norm(t)]
    NEG[M["doc_id"]] = (len(alts), norm(t) in NR and not any(norm(x) in NR for x in alts))
    if M["fmt"] == "endo":
        # grade altered: same text with another quality must be rejected
        r0 = next(r for r in P if r["quality"])
        alt_q = r0["text"] + " " + r0["raw_grade"].replace("⊕", "Q").replace("○", "E").replace("E", "Q", 1) if "○" in r0["raw_grade"] else \
            r0["text"] + " " + r0["raw_grade"].replace("⊕", "Q").replace("Q", "E", 1)
        NEG[M["doc_id"]] += (norm(alt_q) not in NRq,)
    src = {"source_document_id": M["doc_id"], "source_society": M["society"], "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": url, "access_date": ACCESS,
           "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
           "status": "version fournie par le responsable du projet le 04/12/2026",
           "supersedes": None, "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
           "strength_convention": conv, "pathology_ids": sorted({M["pid"], *M["rel"]}),
           "qc_notes": ["Filigrane de téléchargement de l'éditeur (ligne en pied de page) retiré, jamais recopié."],
           "counts": {"recommendations": len(recs), "by_grade": dict(Counter((r["recommendation_grade"] or "—").split(" (")[0] for r in recs)),
                      "not_verified": nfail, "chunks": len(chunks)},
           "licence_note": f"© {M['society']} ; {LIC}", "extraction_status": "VERIFIED" if nfail == 0 else "PARTIALLY_VERIFIED"}
    report[M["doc_id"]] = src["counts"]
    all_recs += recs; all_chunks += chunks; all_src.append(src)
    all_failed.append({"source_document_id": M["doc_id"], "element": "Texte argumentaire, tableaux et figures",
                       "source_page": None, "status": "PARTIALLY_VERIFIED",
                       "reason": "Seuls les énoncés cotés sont extraits (liste récapitulative ou énoncés à puce).", "source_url": url})

assert all(v == 1 for v in Counter(r["recommendation_id"] for r in all_recs).values())
assert max(len(c["text"]) for c in all_chunks) < 3700
assert not any(WM.search(json.dumps(x, ensure_ascii=False)) for x in all_recs + all_chunks + all_src)
print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif (n altérations, rejet) :", NEG, "| total", len(all_recs), "recs", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:200])
if DRY:
    if "--show" in sys.argv:
        for r in all_recs:
            print(r["recommendation_id"], r["recommendation_number"][:12], (r["recommendation_grade"] or "")[:14], (r["evidence_level"] or "")[:5],
                  r["source_page"], "|", (r["clinical_question"] or "")[:50], "|", r["recommendation_text"])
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
