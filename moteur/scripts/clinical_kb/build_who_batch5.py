"""WHO batch 5 (20/11/2026): HIV, malaria and tuberculosis guidelines - pregnancy and breastfeeding content only.

Usage: python -P -E build_who_batch5.py <batch_dir> <out_dir> [--dry [filter]]

Scope: these consolidated guidelines (500-600 pages each) mostly concern other populations. Records are the statements of
each guideline's own summary of recommendations whose text, title or remarks mention pregnancy, breastfeeding, lactation,
the first trimester, antenatal or postpartum care, the mother or women of childbearing potential (regex KW below). The
selection rule is stated in each record; nothing outside the source text is added.
  - HIV2021 Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring (OB-45):
    'Summary of recommendations' (PDF p. 16-44), one table cell per statement, read with pdfplumber geometry (paragraph =
    lines separated by <= 12 pt; bold lines = headings); graded statements end with '(strong|conditional recommendation,
    ...)'; statements under a 'Good practice statement(s)' heading are good practice statements; 'Remarks' bullets are
    attached to the preceding statement; footnotes (< 7.5 pt) dropped. Identical statements repeated in several sections
    are kept once (the other sections are listed in the remark).
  - MALARIA2026 WHO guidelines for malaria, 10 September 2026 (OB-49): summary of recommendations (PDF p. 5-28), blocks
    '<Strong|Conditional> recommendation <for|against> , <certainty> evidence' + title '(year)' + text + 'Remark:'; the
    navigation list printed in the margin (lines '5.2.1.4.2 Young children ...'), running heads and 'n of 494' removed.
  - TBM1-2024 TB module 1, TB preventive treatment, 2nd ed. (OB-34, OB-45): recommendation 1 (mentions pregnant women) +
    the 'Pregnancy' subsection (chunk).
  - TBM4-2026 TB module 4, treatment and care, 2nd ed. (OB-34): no statement of the summary Table C mentions pregnancy;
    the 'Pregnant and breastfeeding women' / 'Pregnancy' subgroup considerations of the drug-resistant TB regimens and
    the BPaLM/BPaL/BPaLC remark excluding pregnant and breastfeeding women are stored as chunks.
Second selection (user request, 20/11/2026), records marked 'Énoncé général' in document_remark (GEN_NOTE):
  - HIV2021: statements of chapters 3 (prevention) and 4 (ART) not addressed only to infants, children or adolescents
    (ids -G###; stem + item statements judged on the item).
  - TBM4-2026: rows of summary Table C (p. 19-27, pdfplumber columns: ID < 120, text 120-350, strength/certainty 350-425,
    status >= 425; every cell fragment found in pdftotext -raw) not addressed only to children; pointers to the pregnancy
    chunks of the same regimen; chunk PREG0 = pregnant/breastfeeding/postpartum women excluded from the 4-month HPMZ regimen.
  - TBM1-2024: TB preventive treatment options 19-21 (rifapentine regimens quote the 'Pregnancy' subsection).
Verification: every line found in the independent extraction of its page (pdftotext -raw for pdfplumber reads and the
reverse); grade text found on the page; negative control on altered copies.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber
import pypdfium2 as pdfium

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = "© World Health Organization ; licence CC BY-NC-SA 3.0 IGO ; licence détenue par le projet HawaeMD."
KW = re.compile(r"pregnan|breastfe|lactat|trimester|antenatal|postpartum|post-partum|childbearing|IPTp|\bmothers?\b|maternal", re.I)
SEL = ("Sélection : énoncé du récapitulatif dont le texte, le titre ou les remarques mentionnent la grossesse, l'allaitement, "
       "le post-partum, le suivi prénatal, la mère ou les femmes en âge de procréer.")
# second selection, added at the user's request (20/11/2026): general statements that do not name pregnancy
SEL_GEN = ("Sélection « énoncés généraux » (ajoutée à la demande de l'utilisateur) : énoncé du récapitulatif qui ne nomme pas la grossesse, "
           "retenu parce qu'il porte sur la prévention, le traitement ou le suivi chez l'adulte (VIH : chapitres 3 et 4 ; tuberculose : tableau C "
           "du module 4, options de traitement préventif du module 1) ; énoncés réservés aux nourrissons, enfants ou adolescents exclus.")
GEN_NOTE = ("Énoncé général : la source ne nomme pas la grossesse ou l'allaitement dans cet énoncé ; son application pendant la grossesse "
            "n'est ni affirmée ni exclue par ce texte.")
GEN_HIV_CHAPTERS = ("Chapter 3", "Chapter 4")


def CHILD_ONLY(text, sub=""):
    """statements addressed only to infants, children or adolescents (no adult, woman or 'all people' in the text)"""
    young = re.search(r"\b(infants?|children|child|neonates?|adolescents?|newborns?)\b", text + " " + sub, re.I)
    adult = re.search(r"\badults?\b|\bwomen\b|\bpeople\b|\bpersons\b|\bpatients\b|\bindividuals\b|\bpartners?\b|\bcouples?\b", text, re.I)
    return bool(young) and not adult
DOCS = {
    "HIV2021": dict(id="WHO-HIV-CONSOLIDATED-2021", title="Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach",
                    date="2021-07", ver="WHO, 2021 (ISBN 978-92-4-003159-3)", pid="OB-45", pname="Infection par le VIH et grossesse", rel=None,
                    dom=("Obstétrique", "Obstétrique / infections"), handle="10665/342899", ref="OB-45 « OMS – Consolidated guidelines on HIV (mises à jour continues) »"),
    "MALARIA2026": dict(id="WHO-MALARIA-2026", title="WHO guidelines for malaria", date="2026-09-10", ver="WHO, version du 10 septembre 2026",
                        pid="OB-49", pname="Paludisme, Zika et infections tropicales (voyage)", rel=None, dom=("Obstétrique", "Obstétrique / infections"),
                        handle=None, ref="OB-49 « OMS – Guidelines for malaria (mises à jour continues) »"),
    "TBM1-2024": dict(id="WHO-TB-TPT-2024", title="WHO consolidated guidelines on tuberculosis. Module 1: prevention - tuberculosis preventive treatment, second edition",
                      date="2024-08", ver="WHO, 2024, 2e édition (ISBN 978-92-4-009619-6)", pid="OB-34", pname="Asthme et pathologies respiratoires",
                      rel=["OB-45"], dom=("Obstétrique", "Obstétrique / infections"), handle=None,
                      ref="OB-34 « OMS – Guidelines on tuberculosis treatment (grossesse) »"),
    "TBM4-2026": dict(id="WHO-TB-TREATMENT-2026", title="WHO consolidated guidelines on tuberculosis. Module 4: treatment and care, second edition",
                      date="2026-09", ver="WHO, 2026, 2e édition (ISBN 978-92-4-012512-4)", pid="OB-34", pname="Asthme et pathologies respiratoires",
                      rel=None, dom=("Obstétrique", "Obstétrique / infections"), handle=None,
                      ref="OB-34 « OMS – Guidelines on tuberculosis treatment (grossesse) »"),
}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("‐", "-").replace("–", "-").replace("‒", "-")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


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


def join(lines):
    t = "\n".join(lines)
    t = re.sub(r"\n(?!• |‒ |– |◦ )", " ", t)
    # compound words broken at a line end keep their hyphen (certainty, HIV-exposed...); suspended hyphens ('multidrug- or') kept as printed
    t = re.sub(r"(\w)- (?!(?:or|and|to)\b)(?=[a-z])", r"\1-", t)
    return re.sub(r"[ \t]+", " ", t).strip()


GRADE_HIV = re.compile(r"\(((?:[^()]|\([^()]*\))*?\b(?:strong|conditional) recommendations?\b(?:[^()]|\([^()]*\))*?)\)\.?[a-z]?\s*$", re.I)  # optional footnote call


def glue(ws):
    """words of a line joined; no space when the printed gap is < 1 pt (superscripts such as mm3)"""
    out, prev = "", None
    for w in sorted(ws, key=lambda w: w["x0"]):
        if prev is not None:
            out += "" if w["x0"] - prev["x1"] < 1.0 else " "
        out += w["text"]
        prev = w
    return out


def split_grade(g):
    m = re.fullmatch(r"(strong|conditional) recommendation,\s*(.+?)\s*", g, re.I)
    if m:
        return ("forte" if m.group(1).lower() == "strong" else "conditionnelle") + f" (« {m.group(1)} recommendation »)", m.group(2)
    return f"voir la mention imprimée : « {g} »", None


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    pdfp = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    P = RAW.split("\f")
    PN = {}

    def rawn(i):
        if i not in PN:
            PN[i] = norm(P[i - 1])
        return PN[i]
    PLN = {}
    PDFIUM = pdfium.PdfDocument(pdfp) if name == "MALARIA2026" else None

    def pln(i):
        if i not in PLN:
            # second extractor: pdfium (pdfplumber reads almost no word on the malaria pages)
            PLN[i] = norm(PDFIUM[i - 1].get_textpage().get_text_range()) if name == "MALARIA2026" else norm(pdf.pages[i - 1].extract_text() or "")
        return PLN[i]
    out, och, bad = [], [], []

    def check(key, lines, pg, against="raw"):
        f = rawn if against == "raw" else pln
        miss = [l for l in lines if norm(l) and norm(l) not in f(pg)]
        if miss:
            bad.append((key, miss[:2]))
        return not miss

    if name == "HIV2021":
        paras = []  # dicts: kind, text lines, page(s), section, sub
        section, sub, chapter, under_gps, under_rem = None, None, None, False, False
        for pn in range(16, 45):
            p = pdf.pages[pn - 1]
            ws = [w for w in p.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5) if w["top"] > 30]
            L = []
            for w in sorted(ws, key=lambda w: (round(w["top"]), w["x0"])):
                if L and abs(L[-1][0] - w["top"]) <= 2.5:
                    L[-1][1].append(w)
                else:
                    L.append([w["top"], [w]])
            prev_y = None
            for y, lw in L:
                main = [w for w in lw if w["size"] >= 7.5]
                if not main:
                    continue  # footnote line
                if lw[0]["size"] < 7.5 and all(w["size"] < 7.5 for w in lw[1:]):
                    continue  # footnote starting with its call letter (a call raised just above a text line is merged with it: kept)
                t = glue([w for w in lw if not (w["size"] < 7.5 and re.fullmatch(r"[a-z]", w["text"]))])  # footnote call letters dropped
                tv = glue(lw)  # verification text, as printed
                bold = all("Bold" in w["fontname"] for w in main)
                if bold:
                    if t.startswith("Chapter"):
                        chapter = t.replace(" (continued)", "")
                    elif re.match(r"^\d+(\.\d+)*\.? ", t):
                        section, sub, under_gps, under_rem = t, None, False, False
                    elif t.startswith("Good practice statement"):
                        under_gps, under_rem = True, False
                    elif t == "Remarks":
                        under_rem = True
                    elif t in ("Summary recommendations", "Summary of recommendations", "Critical enablers"):
                        pass
                    else:
                        sub, under_gps, under_rem = t, False, False
                    prev_y = y
                    continue
                if t in ("Summary recommendations",) or re.fullmatch(r"[ivxl]+", t):
                    continue
                newp = prev_y is None or y - prev_y > 12.5 or t.startswith(("• ", "Note:"))
                if prev_y is None and paras and paras[-1]["page"][-1] == pn - 1 and not paras[-1]["closed"] and t[:1].islower():
                    newp = False  # cell continued on the next page
                if newp:
                    paras.append({"lines": [], "page": [pn], "section": section, "sub": sub, "chapter": chapter, "gps": under_gps,
                                  "rem": under_rem or t.startswith("• "), "bullet": t.startswith("• ") and not under_rem,
                                  "note": t.startswith("Note:"), "closed": False})
                cur = paras[-1]
                cur["lines"].append((pn, t, tv))
                if pn not in cur["page"]:
                    cur["page"].append(pn)
                cur["closed"] = t.rstrip().endswith((")", ".", ").", ":"))
                prev_y = y
        # build statements
        stm, stem = [], None
        for pa in paras:
            text = join([t for _, t, _ in pa["lines"]])
            # footnote calls printed at text size and glued to the word ('HIVb', 'HBsAga', '%%a'); space left by a removed call
            text = re.sub(r"(HIV|HBsAg|%)([ab])(?=[\s,.;:)]|$)", r"\1", text)
            text = re.sub(r" ([,;.)])", r"\1", text)
            g0 = GRADE_HIV.search(text)
            # sub-population lines printed without a bullet ('Adults and adolescents (strong recommendation, ...)') behave like bullets
            short = bool(g0) and len(text[:g0.start()].strip()) < 70 and "." not in text[:g0.start()]
            is_item = pa["bullet"] or short
            gb = g0 if is_item else None
            if not is_item:
                stem = None
            if gb and (stem is not None or (stm and stm[-1]["kind"] == "other")):
                # graded bullets under an ungraded stem (4.4 'ART should be initiated ...' + '• Pregnant and breastfeeding women (strong ...)')
                if stem is None:
                    stem = stm[-1]
                    stem["kind"] = "stem"
                stm.append({**pa, "lines": stem["lines"] + pa["lines"], "page": list(dict.fromkeys(stem["page"] + pa["page"])), "kind": "graded",
                            "grade": gb.group(1), "text": stem["text"] + "\n" + text[:gb.start()].rstrip(), "full": text, "remarks": []})
                continue
            if pa["rem"] or pa["note"]:
                if stm:
                    stm[-1]["remarks"].append(text)
                continue
            # two statements printed in one cell without a paragraph gap: split after a closing grade
            for piece in re.split(r"(?<=evidence\)\.) (?=[A-Z])", text):
                g = GRADE_HIV.search(piece)
                if g:
                    kind, grade_txt, body = "graded", g.group(1), piece[:g.start()].rstrip()
                elif pa["gps"]:
                    kind, grade_txt, body = "gps", None, piece
                else:
                    kind, grade_txt, body = "other", None, piece
                stm.append({**pa, "kind": kind, "grade": grade_txt, "text": body, "full": piece, "remarks": []})
        gps_texts = {norm(s["text"]) for s in stm if s["kind"] == "gps"}
        for s in stm:
            if s["kind"] == "other" and (norm(s["text"]) in gps_texts or any(
                    ("Good practice statement\n" + s["text"][:50]) in P[x - 1] for x in s["page"])):
                s["kind"] = "gps"  # printed under a 'Good practice statement' heading (seen in pdftotext when pdfplumber merged the cell)
        seen = {}
        k = kg = 0
        other = [s for s in stm if s["kind"] == "other"]
        for s in stm:
            if s["kind"] == "stem" or (s["kind"] == "other" and (s["text"].startswith("Remarks") or not s["text"].rstrip().endswith("."))):
                continue  # stems are kept inside their bullets; ungraded paragraphs kept only when they are complete sentences
            specific = bool(KW.search(s["text"]))  # the statement itself names pregnancy, breastfeeding, mothers...
            item = s["text"].split("\n")[-1] if "\n" in s["text"] else s["text"]  # for 'stem + item' statements, the item names the population
            general = (s["chapter"] or "").startswith(GEN_HIV_CHAPTERS) and not CHILD_ONLY(item, s["sub"] or "")
            if not (specific or general):
                continue
            key = norm(s["text"])
            where = " / ".join(x for x in (s["chapter"], s["section"], s["sub"]) if x)
            if key in seen:
                seen[key]["also"].append(where)
                continue
            ok = all(check(f"HIV {s['text'][:30]}", [tv], pn) for pn, _, tv in s["lines"])
            if s["kind"] == "graded":
                grade, ev = split_grade(s["grade"])
                gv = GRADE_HIV.search(join([tv for _, _, tv in s["lines"]]))  # as printed, footnote calls included ('HBsAga')
                if not gv or norm(gv.group(1)) not in "".join(rawn(x) for x in s["page"]):  # the grade may run over a page break
                    bad.append(("HIV grade", [s["grade"]]))
                    ok = False
                st = "recommandation"
            elif s["kind"] == "gps":
                grade, ev, st = "Good practice statement (non gradé)", None, "énoncé de bonne pratique"
            else:
                grade, ev, st = "Aucune cotation imprimée avec cet énoncé dans le récapitulatif", None, "énoncé du récapitulatif sans cotation"
            if specific:
                k += 1
                rid, num = f"{d['id']}-S{k:03d}", f"Summary, item {k}"
            else:
                kg += 1
                rid, num = f"{d['id']}-G{kg:03d}", f"Summary, general item {kg}"
            r = mkrec(d, name, rid, num, where, s["sub"] or s["section"] or s["chapter"], s["text"], grade, ev, s["page"],
                      "Récapitulatif lu avec pdfplumber (cellules de tableau : paragraphes séparés par l'interligne, intertitres en gras) ; chaque ligne "
                      "retrouvée dans l'extraction indépendante pdftotext -raw de sa page ; mention de cotation retrouvée sur la page. "
                      + (SEL if specific else SEL_GEN), remark=None, stype=st, ok=ok)
            r["_remarks"] = s["remarks"] + ([] if specific else [GEN_NOTE])
            seen[key] = {"rec": r, "also": []}
            out.append(r)
        for v in seen.values():
            notes = []
            rem = [x for x in v["rec"]["_remarks"] if x != GEN_NOTE]
            if rem:
                notes.append("Remarks : " + " ".join(rem))
            if GEN_NOTE in v["rec"]["_remarks"]:
                notes.insert(0, GEN_NOTE)
            if v["also"]:
                notes.append("Énoncé repris à l'identique dans : " + " ; ".join(dict.fromkeys(v["also"])) + ".")
            v["rec"]["document_remark"] = " ".join(notes) or None
            del v["rec"]["_remarks"]
        report[name + "_other_paragraphs"] = len(other)
        report[name + "_other_with_keyword"] = [s["text"][:160] for s in other if KW.search(s["text"])]
    elif name == "MALARIA2026":
        lines, done = [], False
        for pn in range(5, 29):
            if done:
                break
            for l in P[pn - 1].split("\n"):
                s = l.strip()
                if s == "ABT artemisinin-based treatment":  # the list of abbreviations follows the summary on the same page
                    done = True
                    break
                if not s or re.match(r"^\d+(\.\d+)+ \S", s) or re.match(r"^\d+\. [A-Z]", s) or s.startswith("WHO guidelines for malaria - ") \
                        or re.fullmatch(r"\d+ of \d+", s) or s == "Summary of recommendations":
                    continue
                lines.append((pn, s))
        GL = re.compile(r"^(Strong|Conditional) recommendation (for|against)(?: ,\s*(High|Moderate|Low|Very low) certainty evidence)?(?: (New|Updated))?$|^Good practice statement( New| Updated)?$")
        blocks = []
        for pn, s in lines:
            m = GL.match(s)
            if m:
                blocks.append({"grade": m, "glabel": s, "lines": [], "pages": [pn]})
            elif blocks:
                blocks[-1]["lines"].append((pn, s))
                if pn not in blocks[-1]["pages"]:
                    blocks[-1]["pages"].append(pn)
        for i, b in enumerate(blocks, 1):
            ls = b["lines"]
            if not ls:
                continue
            title = ls[0][1]
            j = 1
            while j < len(ls) and not re.search(r"\(\d{4}\)$", title):  # titles may run over two lines
                title += " " + ls[j][1]
                j += 1
            body = ls[j:]
            r_at = next((x for x, (_, s) in enumerate(body) if s in ("Remark:", "Remarks:") or s.startswith("Note:")), None)
            text_l = body[:r_at] if r_at is not None else body
            rem_l = body[r_at + 1:] if r_at is not None else []
            if r_at is not None and body[r_at][1].startswith("Note:"):
                rem_l = body[r_at:]
            text = join([s for _, s in text_l])
            rem = join([s for _, s in rem_l]) or None
            if not (KW.search(title) or KW.search(text) or (rem and KW.search(rem))):
                continue
            ok = all(check(f"MAL {title[:30]}", [s], pn, against="pl") for pn, s in [ls[0]] + body)
            ok = check("MAL grade", [b["glabel"].replace(" ,", ",")], b["pages"][0], against="pl") and ok
            g = b["grade"]
            if g.group(1):
                grade = ("forte" if g.group(1) == "Strong" else "conditionnelle") + f" {'pour' if g.group(2) == 'for' else 'contre'} (« {g.group(1)} recommendation {g.group(2)} »)"
                ev = f"{g.group(3)} certainty evidence" if g.group(3) else None
                st = "recommandation"
            else:
                grade, ev, st = "Good practice statement (non gradé)", None, "énoncé de bonne pratique"
            notes = []
            if rem:
                notes.append("Remark : " + rem)
            if g.group(1) and g.group(4) or (not g.group(1) and g.group(5)):
                notes.append(f"Statut imprimé : « {(g.group(4) or g.group(5) or '').strip()} ».")
            if g.group(1) and not g.group(3):
                notes.append("Aucune certitude des preuves imprimée avec cette recommandation.")
            out.append(mkrec(d, name, f"{d['id']}-B{i:03d}", f"Summary, block {i}", "Summary of recommendations", title, text, grade, ev, b["pages"],
                             "Récapitulatif lu dans pdftotext -raw (liste de navigation en marge, titres courants et numéros de page retirés) ; chaque ligne "
                             "retrouvée dans l'extraction indépendante pypdfium2 de sa page (pdfplumber ne lit pas ces pages) ; mention de cotation retrouvée "
                             "sur la page. " + SEL,
                             remark=" ".join(notes) or None, stype=st, ok=ok))
        report[name + "_blocks"] = len(blocks)
    elif name == "TBM1-2024":
        # the statement is printed several times (executive summary, section 1.1): the occurrence not broken by a page is used
        pat = re.compile(r"\nPeople with HIV\n1\. (Adults and adolescents living with HIV who are unlikely to have TB disease[^\f]*?)\((Strong recommendation), "
                         r"(high certainty of the estimates of effect)\)", re.S)
        m = next(x for x in pat.finditer(RAW) if "\f" not in x.group(0))
        pg = RAW[:m.start()].count("\f") + 1
        ok = check("TPT R1", [l for l in m.group(0).split("\n") if l.strip()], pg, against="pl")
        out.append(mkrec(d, name, f"{d['id']}-R1", "1", "1.1 Identifying populations for TB preventive treatment", "People with HIV",
                         join(m.group(1).splitlines()), "forte (« Strong recommendation »)", m.group(3), [pg],
                         "Énoncé lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction pdfplumber de sa page. " + SEL, ok=ok))
        s0 = RAW.index("\nPregnancy\nIn preparation for the 2020 update")
        s1 = RAW.index("\nOther subgroups and settings\n", s0)
        seg = [l for l in RAW[s0 + 1:s1].split("\n") if l.strip()]
        pos = s0 + 1
        okc = True
        for l in RAW[s0 + 1:s1].split("\n"):
            pg_ = RAW[:pos].count("\f") + 1
            if "\f" in l:
                pg_ = RAW[:pos + l.index("\f") + 1].count("\f") + 1  # text after the form feed is on the next page
            ll = l.replace("\f", "")
            if ll.strip() and not ll.startswith("WHO consolidated guidelines on tuberculosis") and not re.fullmatch(r"\d+", ll.strip()):
                okc = check("TPT pregnancy", [ll], pg_, against="pl") and okc
            pos += len(l) + 1
        seg = [l.replace("\f", "") for l in seg]
        seg = [l for l in seg if not l.startswith("WHO consolidated guidelines on tuberculosis") and not re.fullmatch(r"\d+", l.strip())]
        pgs = sorted({RAW[:s0].count("\f") + 1, RAW[:s1].count("\f") + 1})
        och.append(mkchunk(d, name, f"{d['id']}-PREGNANCY", "information_text", "TB preventive treatment in pregnancy (isoniazid, rifampicin, rifapentine)",
                           f"OMS 2024 - {d['title']} - section 1.4, sous-section « Pregnancy » (p. {pgs[0]}-{pgs[-1]}).\n" + join(seg[1:]), pgs,
                           [f"{d['id']}-R1", f"{d['id']}-R19", f"{d['id']}-R20"], ok=okc))
        # general statements (user request): TB preventive treatment options, section 1.4 (recommendations 19-21)
        quote = "precluding use of 3HP and 1HP in pregnancy until more information on the appropriate dosing and safety of these regimens becomes available"
        assert norm(quote) in norm(RAW[s0:s1])
        for n in (19, 20, 21):
            pat = re.compile(r"\n%d\. ([^\f]*?)\((Strong|Conditional) recommendation, ([^)]*?)\)" % n)
            m = next(x for x in pat.finditer(RAW) if x.group(1).startswith(("The following", "In contacts")))
            pg = RAW[:m.start()].count("\f") + 1
            ok = check(f"TPT R{n}", [l for l in m.group(0).split("\n") if l.strip()], pg, against="pl")
            notes = [GEN_NOTE]
            if "rifapentine" in m.group(1):
                notes.append(f"Grossesse : la sous-section « Pregnancy » de la même guideline (chunk {d['id']}-PREGNANCY) indique « {quote} ».")
            out.append(mkrec(d, name, f"{d['id']}-R{n}", str(n), "1.4 TB preventive treatment options", "TB preventive treatment options",
                             join(m.group(1).splitlines()), ("forte" if m.group(2) == "Strong" else "conditionnelle") + f" (« {m.group(2)} recommendation »)",
                             m.group(3), [pg], "Énoncé lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction pdfplumber de sa page. " + SEL_GEN,
                             remark=" ".join(notes), ok=ok))
    elif name == "TBM4-2026":
        heads = [("\nPregnant and breastfeeding women\nPregnant and breastfeeding women were excluded from the ZeNix", "\nExtrapulmonary TB\n",
                  "6-month BPaL/M/C regimens (bedaquiline, pretomanid, linezolid +/- moxifloxacin or clofazimine): pregnant and breastfeeding women"),
                 ("\nPregnant and breastfeeding women\nThe components of BDLLfx/C", "\nExtrapulmonary TB\n",
                  "BDLLfx/C regimen (bedaquiline, delamanid, linezolid, levofloxacin +/- clofazimine): pregnant and breastfeeding women"),
                 ("\nPregnant and breastfeeding women\nIn the research studies analysed, pregnant women were not identified", "\nExtrapulmonary TB\n",
                  "9-month all-oral regimen (linezolid instead of ethionamide): pregnant and breastfeeding women"),
                 ("\nPregnant and breastfeeding women\nThere were no data from the endTB trial", "\nExtrapulmonary TB\n",
                  "BLMZ, BLLfxCZ and BDLLfxZ regimens (endTB): pregnant and breastfeeding women"),
                 ("\nPregnancy\nAmikacin, streptomycin, prothionamide and ethionamide", "\nHIV infection\n",
                  "Longer regimens for MDR/RR-TB: pregnancy")]
        for ci, (a, b, q) in enumerate(heads, 1):
            s0 = RAW.index(a)
            s1 = re.compile("[\n\f]" + re.escape(b.strip("\n")) + "\n").search(RAW, s0).start()
            body, pos, okc, pgs, in_note = [], s0 + 1, True, set(), False
            for l in RAW[s0 + 1:s1].split("\n"):
                pg_ = RAW[:pos].count("\f") + 1
                if "\f" in l:
                    in_note = False  # footnotes end with their page
                s = l.replace("\f", "").strip()
                pos += len(l) + 1
                if re.match(r"^\d{1,3} [A-Z“]", s):
                    in_note = True  # footnote: skipped until the end of the page
                if in_note or not s or s.startswith(("WHO consolidated guidelines on tuberculosis", "Chapter 2 Drug-resistant TB", "Chapter 3")) \
                        or re.fullmatch(r"\d+", s) or re.search(r"Recommendations \d+$", s):
                    continue  # running heads, page numbers, footnotes
                pgs.add(pg_)
                okc = check(f"TBM4 {ci}", [s], pg_, against="pl") and okc
                body.append(s)
            pgs = sorted(pgs)
            och.append(mkchunk(d, name, f"{d['id']}-PREG{ci}", "information_text", q,
                               f"OMS 2026 - {d['title']} - considérations par sous-groupe : {q} (p. {', '.join(map(str, pgs))}).\n" + join(body[1:]), pgs, ok=okc))
        a = RAW.index("\n• This recommendation does not apply to pregnant and breastfeeding women owing to limited\nevidence on the safety of pretomanid.")
        m = re.compile(r"\n• (This recommendation does not apply to pregnant and breastfeeding women owing to limited\nevidence on the safety of pretomanid\.)").search(RAW, a)
        pg = RAW[:m.start()].count("\f") + 1
        okb = check("TBM4 remark", m.group(1).split("\n"), pg, against="pl")
        och.append(mkchunk(d, name, f"{d['id']}-PREG-REMARK", "practical_box", "BPaLM / BPaL / BPaLC regimens: not for pregnant or breastfeeding women",
                           f"OMS 2026 - {d['title']} - remarque imprimée sous la recommandation sur les schémas BPaLM, BPaL et BPaLC (p. {pg}).\n• "
                           + join(m.group(1).split("\n")), [pg], ok=okb))
        # 4-month HPMZ regimen: 'Subgroups excluded from the recommendation' bullet on pregnant, breastfeeding and postpartum women
        s0 = RAW.index("• pregnant, breastfeeding and postpartum women (NB: Pregnant or breastfeeding women were")
        s1 = RAW.index("reported on study forms).", s0) + len("reported on study forms).")
        pg = RAW[:s0].count("\f") + 1
        hl = [l.replace("\f", "") for l in RAW[s0:s1].split("\n")]
        hl = [l for l in hl if l.strip() and not l.startswith(("WHO consolidated guidelines on tuberculosis", "Chapter 1 Drug-susceptible")) and not re.fullmatch(r"\d+", l.strip())]
        okh = all(check("TBM4 HPMZ", [l], RAW[:RAW.index(l, s0)].count("\f") + 1, against="pl") for l in hl)
        och.append(mkchunk(d, name, f"{d['id']}-PREG0", "practical_box", "4-month rifapentine-moxifloxacin (HPMZ) regimen: subgroups excluded - pregnant, breastfeeding and postpartum women",
                           f"OMS 2026 - {d['title']} - schéma de 4 mois rifapentine-moxifloxacine, « Subgroups excluded from the recommendation » : "
                           f"« the use of the shorter regimen outside the research environment is not indicated in these populations » (p. {pg}).\n" + join(hl),
                           [pg], ok=okh))
        assert norm("the use of the shorter regimen outside the research environment is not indicated in these populations") in rawn(pg)
        # Table C (summary of recommendations, p. 19-27): columns ID x<120, recommendation 120-350, strength/certainty 350-425, status >= 425
        rows, group, chapter_c = [], None, None
        for pn in range(19, 28):
            p = pdf.pages[pn - 1]
            ws = p.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5)
            hdr = [w["top"] for w in ws if w["text"] == "Status" and w["x0"] > 400]
            y0 = (hdr[0] + 14) if hdr else 40
            L = []
            for w in sorted([w for w in ws if y0 < w["top"] < 800], key=lambda w: (round(w["top"]), w["x0"])):
                if L and abs(L[-1][0] - w["top"]) <= 2.5:
                    L[-1][1].append(w)
                else:
                    L.append([w["top"], [w]])
            for y, lw in L:
                cols = [[w for w in lw if w["x0"] < 120], [w for w in lw if 120 <= w["x0"] < 350], [w for w in lw if 350 <= w["x0"] < 425],
                        [w for w in lw if w["x0"] >= 425]]
                first = cols[0][0]["text"] if cols[0] else ""
                full = glue(lw)
                if full.startswith("Chapter "):
                    chapter_c = full
                    continue
                if re.fullmatch(r"[A-Z]\d+\.", first):  # group heading 'A1. Treatment of DS-TB ...'
                    group = full
                    continue
                if re.fullmatch(r"[A-Z]\d+(\.\d+)+[a-z]?", first):
                    rows.append({"id": first, "group": group, "chapter": chapter_c, "pages": [pn], "c": [[], [], [], []], "lines": []})
                    cols[0] = cols[0][1:]
                if not rows or not full.strip():
                    continue
                for i in range(4):
                    if cols[i]:
                        rows[-1]["c"][i].append(glue(cols[i]))
                rows[-1]["lines"].append((pn, [glue(c) for c in cols if c]))
                if pn not in rows[-1]["pages"]:
                    rows[-1]["pages"].append(pn)
        PREG = [(r"BPaL|pretomanid", ["PREG1", "PREG-REMARK"]), (r"BDLLfx/C|BDLLfxC", ["PREG2"]), (r"9-month|ethionamide", ["PREG3"]),
                (r"BLMZ|BLLfxCZ|BDLLfxZ", ["PREG4"]), (r"longer regimen|longer treatment", ["PREG5"]), (r"rifapentine|HPMZ|4-month regimen", ["PREG0"])]
        for r_ in rows:
            text = join(r_["c"][1])
            sc = " ".join(r_["c"][2])
            status = " ".join(r_["c"][3])
            if CHILD_ONLY(text) or KW.search(text):
                continue
            ok = all(check(f"TBM4 {r_['id']}", frags, pn, against="raw") for pn, frags in r_["lines"])
            m = re.fullmatch(r"(Strong|Conditional) ?/ ?(.+)", sc.strip())
            grade = (("forte" if m.group(1) == "Strong" else "conditionnelle") + f" (« {m.group(1)} »)") if m else f"voir la mention imprimée : « {sc} »"
            ev = f"{m.group(2)} (certainty)" if m else None
            notes = [GEN_NOTE, f"Statut imprimé : « {status} »."]
            ptr = [c for pat, cs in PREG if re.search(pat, text + " " + (r_["group"] or ""), re.I) for c in cs]
            if ptr:
                notes.append("Grossesse et allaitement : voir les passages de la même guideline (chunks " + ", ".join(f"{d['id']}-{c}" for c in dict.fromkeys(ptr)) + ").")
            out.append(mkrec(d, name, f"{d['id']}-{r_['id']}", r_["id"], r_["chapter"] or "Table C", r_["group"] or "Table C. Summary of recommendations", text,
                             grade, ev, r_["pages"], "Tableau C lu avec pdfplumber (colonnes par abscisse : identifiant, recommandation, force/certitude, statut) ; "
                             "chaque fragment de cellule retrouvé dans l'extraction indépendante pdftotext -raw de sa page. " + SEL_GEN,
                             remark=" ".join(notes), ok=ok))
            for c in dict.fromkeys(ptr):
                for ch in och:
                    if ch["chunk_id"] == f"{d['id']}-{c}":
                        ch["recommendation_ids"].append(f"{d['id']}-{r_['id']}")
        report[name + "_tableC_rows"] = len(rows)
    # negative control
    neg = []
    for item in [r["recommendation_text"] for r in out[:10]] + [c["text"].split("\n", 1)[-1] for c in och[:4]]:
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), item, count=1) if re.search(r"\d", item) else item[::-1]
        if alt == item:
            alt = item[::-1]
        neg.append(norm(alt) in norm(RAW))
    report[name] = dict(records=len(out), chunks=len(och), grades=dict(Counter(r["recommendation_grade"].split(" (")[0] for r in out)),
                        not_verified=bad[:5], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": d["id"], "source_society": "OMS (WHO)", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": f"https://iris.who.int/handle/{d['handle']}" if d["handle"] else URLS[name],
                 "access_date": "2026-11-20", "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
                 "language": "en", "status": "en vigueur (IRIS OMS)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et certitude des preuves dans deux champs, telles qu'imprimées.", "scope": SEL},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": LIC,
                 "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for name, d in DOCS.items():
    rs = [r for r in recs if r["source_document_id"] == d["id"]]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2400:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"OMS {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0] + (f" ; {r['evidence_level']}" if r["evidence_level"] else "")
            lines.append(f"- [{g}] {r['recommendation_text']}")
        pages = list(dict.fromkeys(p.strip() for x in items for p in x["source_page"].split(" (")[0].split(",")))
        chunks.append({**mkchunk(d, name, f"{d['id']}-K{ci:02d}", "recommendation_group", q, "\n".join(lines), [], [x["recommendation_id"] for x in items]),
                       "source_page": ", ".join(pages)})

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
assert all(n == 1 for n in Counter(c["chunk_id"] for c in chunks).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], r["source_page"], "|", r["recommendation_grade"][:45], "|", r["evidence_level"], "|", r["clinical_question"], "|",
              r["recommendation_text"][:400])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:300])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], c["source_page"], len(c["text"]), "\n", c["text"][:900], "\n")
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
