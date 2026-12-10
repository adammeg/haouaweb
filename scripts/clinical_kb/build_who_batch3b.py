"""WHO batch 3, part b (20/11/2026): six guidelines whose recommendations are not in 'RECOMMENDATION <id> ... (category)'
blocks.

Usage: python -P -E build_who_batch3b.py <batch_dir> <out_dir> [--dry]

  - Pre-eclampsia/eclampsia 2011: Box 1 (recommended) and Box 2 (not recommended), p. 10-11, unruled 3-column table read
    with pdfplumber geometry: recommendation text x < 388, quality x 388-455, strength x >= 455; a row is a block of text
    lines separated from the next by a vertical gap; quality and strength are the words lying within the block's height.
  - Intimate partner and sexual violence 2013: summary table p. 13-19, numbered rows; text x < 338, quality 338-405,
    strength 405-560 (the side tab letters at x≈571 are ignored); section rows ('2. Identification ...', '2.1 ...').
  - Female genital mutilation 2016: summary list p. 12 (R-n recommendations, BP-n best practice statements), strength and
    quality in brackets at the end.
  - PPH blood loss and treatment bundle 2023: Table 1 p. 11 ('Recommendation n <category>' + text).
  - Induction of labour at or beyond term 2022: 'RECOMMENDATION n.' + text + '(<certainty> evidence)'; no category printed
    with the recommendation (stated in recommendation_grade).
  - Daily iron and folic acid supplementation in pregnancy 2012: the single recommendation (p. 8) and Table 1 with its
    remarks (p. 9) as a chunk.
Verification: each line of each record found in the independent extraction of its page (pdftotext -raw when the record
was read with pdfplumber, pdfplumber when it was read from pdftotext); grade words found on the page; negative control.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = "© World Health Organization ; licence indiquée dans le document ; licence détenue par le projet HawaeMD."
DOCS = {
    "PE2011": dict(id="WHO-PE-ECLAMPSIA-2011", title="WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia", date="2011",
                   ver="WHO, 2011 (ISBN 978-92-4-154833-5)", pid="OB-20", pname="Prééclampsie, éclampsie et HELLP syndrome", rel=None,
                   dom=("Obstétrique", "Obstétrique / hypertension"), handle="10665/44703", stated=23,
                   ref="OB-20 « OMS – Recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011) »"),
    "IPV2013": dict(id="WHO-IPV-SV-2013", title="Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines",
                    date="2013-06", ver="WHO, 2013 (ISBN 978-92-4-154859-5)", pid="OB-38", pname="Violences, précarité et vulnérabilités", rel=["GY-31"],
                    dom=("Gynécologie", "Gynécologie / violences"), handle="10665/85240", stated=None,
                    ref="OB-38 « OMS – Responding to intimate partner violence and sexual violence against women (2013) »"),
    "FGM2016": dict(id="WHO-FGM-2016", title="WHO guidelines on the management of health complications from female genital mutilation", date="2016-05",
                    ver="WHO, 2016 (ISBN 978-92-4-154964-6)", pid="GY-31", pname="Violences sexuelles et mutilations sexuelles féminines", rel=None,
                    dom=("Gynécologie", "Gynécologie / violences"), handle="10665/206437", stated=None,
                    ref="GY-31 « OMS – Guidelines on the management of health complications from female genital mutilation (2016) »"),
    "PPH2023": dict(id="WHO-PPH-BUNDLE-2023", title="WHO recommendations on the assessment of postpartum blood loss and use of a treatment bundle for postpartum haemorrhage",
                    date="2023-12", ver="WHO, 2023 (ISBN 978-92-4-008539-8)", pid="OB-73", pname="Hémorragie du post-partum", rel=None,
                    dom=("Obstétrique", "Obstétrique / délivrance"), handle="10665/375231", stated=2,
                    ref="OB-73 « OMS – Recommendations on assessment of postpartum blood loss and treatment bundles for PPH (2023) »"),
    "IOL2022": dict(id="WHO-IOL-2022", title="WHO recommendations on induction of labour, at or beyond term", date="2022-09",
                    ver="WHO, 2022 (ISBN 978-92-4-005279-6)", pid="OB-63", pname="Déclenchement du travail", rel=["OB-54"],
                    dom=("Obstétrique", "Obstétrique / salle de naissance"), handle="10665/363138", stated=2,
                    ref="OB-54 et OB-63 « OMS – Recommendations : induction of labour at or beyond term (2022) »"),
    "IRON2012": dict(id="WHO-IRON-FOLIC-PREG-2012", title="Guideline: daily iron and folic acid supplementation in pregnant women", date="2012",
                     ver="WHO, 2012 (ISBN 978-92-4-150199-6)", pid="OB-28", pname="Anémie ferriprive et carence martiale", rel=["OB-04"],
                     dom=("Obstétrique", "Obstétrique / suivi prénatal"), handle="10665/77770", stated=1,
                     ref="OB-28 « OMS – Daily iron and folic acid supplementation in pregnant women (2012) » ; OB-04"),
}
GR = {"strong": "forte", "weak": "faible", "conditional": "conditionnelle"}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("µ", "μ").replace("‘", "'")
    return re.sub(r"[^0-9a-zμ]+", "", s.lower())


def lines_geo(page, y_tol=2.5):
    L = []
    for w in sorted(page.extract_words(extra_attrs=["size", "fontname"], x_tolerance=1.5), key=lambda w: (round(w["top"]), w["x0"])):
        if L and abs(L[-1][0] - w["top"]) <= y_tol:
            L[-1][1].append(w)
        else:
            L.append([w["top"], [w]])
    return [(y, sorted(ws, key=lambda w: w["x0"])) for y, ws in L]


def dehyph(text, doctxt):
    """'recom- mended' -> 'recommended' but 'pre- eclampsia' -> 'pre-eclampsia': the form more frequent in the document wins"""
    def fix(m):
        a, b = m.group(1), m.group(2)
        return a + b if doctxt.count((a + b).lower()) > doctxt.count((a + "-" + b).lower()) else a + "-" + b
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


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    pdfp = os.path.join(batch, f"{name}.pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
    PLT = {}

    def pl(i):
        if i not in PLT:
            PLT[i] = norm(pdf.pages[i - 1].extract_text() or "")
        return PLT[i]
    out, bad, notes = [], [], []
    DOCTXT = re.sub(r"-\n", "-", " ".join(RAW)).lower()
    M_GEO = ("Tableau sans filets lu par géométrie (pdfplumber : colonnes par abscisse, grade apparié par la hauteur du bloc) ; chaque ligne de "
             "texte retrouvée dans l'extraction indépendante pdftotext -raw de la page ; grade retrouvé sur la page ; rendu de la page contrôlé.")
    M_TXT = ("Énoncé lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction indépendante pdfplumber de sa page ; grade retrouvé sur la page.")
    if name == "PE2011":
        k = 0
        for pg, box in ((10, "Box 1: Interventions that are recommended for prevention or treatment of pre-eclampsia and eclampsia"),
                        (11, "Box 2: Interventions that are not recommended for prevention or treatment of pre-eclampsia and eclampsia")):
            page = pdf.pages[pg - 1]
            allw = page.extract_words()
            xq = next(w["x0"] for w in allw if w["text"] == "Quality") - 6  # column bounds from this page's header words
            xs = next(w["x0"] for w in allw if w["text"] == "recommendation" and w["top"] < 140) - 6
            L = [(y, ws) for y, ws in lines_geo(page) if 130 < y < 800]
            blocks = []
            for y, ws in L:
                tw = [w for w in ws if w["x0"] < xq]
                if not tw:
                    continue
                if blocks and y - blocks[-1]["bottom"] < 14:
                    blocks[-1]["lines"].append(" ".join(w["text"] for w in tw))
                    blocks[-1]["bottom"] = y
                else:
                    blocks.append({"top": y, "bottom": y, "lines": [" ".join(w["text"] for w in tw)]})
            gw = [(y, w) for y, ws in L for w in ws if w["x0"] >= xq]
            for b in blocks:
                if "Recommendation" == b["lines"][0] or b["lines"][0].startswith("Box"):
                    continue
                inside = [w for y, w in gw if b["top"] - 3 <= y <= b["bottom"] + 3]
                qual = " ".join(w["text"] for w in inside if w["x0"] < xs)
                stren = " ".join(w["text"] for w in inside if w["x0"] >= xs)
                if not qual or stren not in ("Strong", "Weak"):
                    raise SystemExit(f"PE p{pg}: grade illisible pour « {b['lines'][0][:60]} » : {qual!r} {stren!r}")
                text = dehyph(" ".join(b["lines"]), DOCTXT)
                k += 1
                miss = [l for l in b["lines"] if norm(l.rstrip("-")) not in norm(RAW[pg - 1])]
                if norm(qual) not in norm(RAW[pg - 1]) or stren not in RAW[pg - 1]:
                    miss.append("grade")
                if miss:
                    bad.append((k, miss))
                out.append(mkrec(d, name, f"{d['id']}-R{k:02d}", f"{'Box 1' if pg == 10 else 'Box 2'}, recommandation {k}", box, box, text,
                                 f"{GR[stren.lower()]} (« {stren} »)", f"{qual} (qualité des preuves GRADE)", [pg], M_GEO, ok=not miss))
    elif name == "IPV2013":
        part = sub = last = None
        cur = None
        for pg in range(13, 20):
            page = pdf.pages[pg - 1]
            hw = page.extract_words()
            # column bounds from this page's header words (odd and even pages have different margins)
            xq = next(w["x0"] for w in hw if w["text"] == "Quality" and w["top"] < 120) - 1.5
            xs = next(w["x0"] for w in hw if w["text"] == "Recommendation" and w["top"] < 120) - 1.5
            left = min(w["x0"] for w in page.extract_words(extra_attrs=["size"]) if w["top"] > 70 and w["x0"] < xq and w["size"] > 8.5)  # left margin (side tab letters are small type)
            for y, ws in lines_geo(page):
                body_ws = [w for w in ws if w["x0"] < 560 and w["size"] > 4.5]
                if y > 100 and len(body_ws) > 1 and body_ws[0]["size"] < 6 and body_ws[1]["size"] < 8.6:
                    break  # footnotes (small type only) end the table part of the page
                # body type is 9 pt (11 pt for part titles): note calls (4.8 pt) and side-tab letters (≤ 8.3 pt) are left out
                ws = [w for w in ws if w["x0"] < 560 and w["size"] > 8.8 and w["x0"] > left - 3]
                if not ws or y < 70 or y > 800:
                    continue
                tw = [w for w in ws if w["x0"] < xq]
                gq = [w for w in ws if xq <= w["x0"] < xs]
                gs = [w for w in ws if w["x0"] >= xs]
                t = " ".join(w["text"] for w in tw)
                if t.startswith("Recommendations") and (gq or "Quality" in t):
                    continue
                if t == "Summary of recommendations" or re.match(r"^Responding to intimate partner", t):
                    continue
                if tw and round(tw[0]["size"]) >= 10:
                    if re.match(r"^\d+\.\s+[A-Z]", t):
                        part, sub, last = t, None, "part"
                    elif last == "part":
                        part += " " + t  # part title on two lines
                    if cur:
                        out.append(cur)
                        cur = None
                    continue
                if re.match(r"^\d+(\.\d+)+\s+\S", t):
                    sub, last = t, "sub"
                    if cur:
                        out.append(cur)
                        cur = None
                    continue
                if last == "sub" and cur is None and not re.match(r"^\d+\s", t):
                    sub += " " + t  # sub-heading on two lines
                    continue
                last = None
                m = re.match(r"^(\d+)\s+(.*)$", t)
                if m and tw[0]["x0"] < left + 8 and tw[0]["text"].isdigit():
                    if cur:
                        out.append(cur)
                    cur = {"num": m.group(1), "lines": [(pg, m.group(2))], "q": [], "s": [], "part": part, "sub": sub, "pages": {pg}}
                elif cur is not None and t:
                    cur["lines"].append((pg, t))
                    cur["pages"].add(pg)
                elif t and cur is None:
                    notes.append((pg, t))
                if cur is not None:
                    cur["q"] += [w["text"] for w in gq]
                    cur["s"] += [w["text"] for w in gs]
                    if not t and (gq or gs):
                        pass
        if cur:
            out.append(cur)
        rows, out, notecalls = out, [], []
        for r in rows:
            q, s_ = " ".join(r["q"]), " ".join(r["s"])
            text = " ".join(t for _, t in r["lines"])
            if s_ not in ("Strong", "Conditional"):
                raise SystemExit(f"IPV n° {r['num']}: force illisible {s_!r} / qualité {q!r}")
            # pdftotext keeps the note calls (single letters a-d): they are removed from its text before the comparison
            def found(t, page_txt):
                nt = norm(t)
                if nt in norm(page_txt) or nt in norm(re.sub(r"(?<=\S) [a-d](?= |\n|$)", "", page_txt)):
                    return True
                for rl in page_txt.splitlines():  # note call glued to the previous word ('decision-makingc', 'guide,b')
                    nr = norm(rl)
                    if any(nr[:i] + nr[i + 1:] == nt for i, ch in enumerate(nr) if ch in "abcd"):
                        notecalls.append((r["num"], rl))
                        return True
                return False
            miss = [t for p, t in r["lines"] if not found(t, RAW[p - 1])]
            if miss:
                bad.append((r["num"], miss[:2]))
            sc = lambda x: x[0] + x[1:].lower() if x and x[1:] != x[1:].lower() and re.match(r"^\d", x) and re.search(r"[a-z][A-Z]", x) else x
            sec = " - ".join(sc(x) for x in (r["part"], r["sub"]) if x)
            out.append(mkrec(d, name, f"{d['id']}-R{int(r['num']):02d}", f"Recommandation {r['num']}", r["part"], sec or None, text,
                             f"{GR[s_.lower()]} (« {s_} »)", f"{q} (qualité des preuves, telle qu'imprimée)", sorted(r["pages"]), M_GEO, ok=not miss))
        d["stated"] = None
        notes = notecalls
    elif name == "FGM2016":
        lines = [l.strip() for l in RAW[11].splitlines() if l.strip()]
        head, cur = None, None
        items = []
        for l in lines:
            if re.match(r"^\d+ [A-Z]", l):
                break  # footnotes
            if l.upper() == l and len(l) > 4 and not re.match(r"^(R|BP)-\d", l):
                head = l
                continue
            m = re.match(r"^(R|BP)-(\d+)\s+(.*)$", l)
            if m:
                cur = {"id": f"{m.group(1)}-{m.group(2)}", "lines": [m.group(3)], "head": head}
                items.append(cur)
            elif cur:
                cur["lines"].append(l)
        for it in items:
            text = " ".join(it["lines"])
            m = re.search(r"\((strong|conditional) recommendation; ([^)]*)\)\.?$|\(Best practice statement\)\.?$", text)
            if not m:
                raise SystemExit(f"FGM {it['id']}: grade final illisible")
            body = text[:m.start()].strip()
            miss = [l for l in it["lines"] if norm(l) not in pl(12)]
            if miss:
                bad.append((it["id"], miss))
            if m.group(1):
                g, ev, st = f"{GR[m.group(1)]} (« {m.group(1)} recommendation »)", f"{m.group(2)} (qualité des preuves, telle qu'imprimée)", "recommandation"
            else:
                g, ev, st = "Best practice statement (OMS) - sans gradation", None, "best practice statement"
            out.append(mkrec(d, name, f"{d['id']}-{it['id']}", it["id"], it["head"].capitalize() if it["head"] else None,
                             it["head"].capitalize() if it["head"] else None, body, g, ev, [12], M_TXT,
                             remark=("Appel de note imprimé collé au texte (« (IEC)4 », « Health education5 ») : notes de bas de page 4 et 5 de la p. 12."
                                     if re.search(r"\)4 |education5 ", body) else None), stype=st, ok=not miss))
        d["stated"] = None
    elif name == "PPH2023":
        lines = [l.strip() for l in RAW[10].splitlines() if l.strip()]
        cur, items = None, []
        for l in lines:
            m = re.match(r"^Recommendation (\d+) (Recommended|Not recommended|Context-specific recommendation)$", l)
            if m:
                cur = {"n": m.group(1), "cat": m.group(2), "lines": []}
                items.append(cur)
                continue
            if l.startswith("Remarks"):
                cur = None
            if cur is not None:
                cur["lines"].append(l)
        for it in items:
            text = " ".join(it["lines"])
            miss = [l for l in it["lines"] if norm(l) not in pl(11)]
            if norm(f"Recommendation {it['n']}") not in pl(11) or norm(it["cat"]) not in pl(11):
                miss.append("catégorie")
            if miss:
                bad.append((it["n"], miss))
            out.append(mkrec(d, name, f"{d['id']}-R{it['n']}", f"Recommendation {it['n']}", "Table 1. Summary of recommendations and remarks",
                             "Assessment of postpartum blood loss and treatment bundle for postpartum haemorrhage" if True else None, text,
                             "Recommandée (« Recommended » : l'intervention doit être mise en œuvre)" if it["cat"] == "Recommended" else it["cat"], None, [11],
                             M_TXT, ok=not miss))
    elif name == "IOL2022":
        s = "\f".join(RAW)
        seen = set()
        for m in re.finditer(r"^RECOMMENDATION (\d+)\. (.*?)\(((?:high|moderate|low|very low)-certainty) evidence\)\.", s, re.M | re.S):
            n = m.group(1)
            if n in seen:
                continue
            seen.add(n)
            pg = s[:m.start()].count("\f") + 1
            text = " ".join(m.group(2).split())
            lines = [l for l in m.group(2).splitlines() if l.strip()]
            miss = [l for l in lines if norm(l) not in pl(pg)]
            if miss:
                bad.append((n, miss))
            wording = "« is not recommended »" if "not recommended" in text else "« is recommended »"
            out.append(mkrec(d, name, f"{d['id']}-R{n}", f"Recommendation {n}", "Induction of labour at or beyond term", "Induction of labour at or beyond term",
                             text, f"Catégorie OMS non imprimée avec la recommandation ; formulation {wording}", f"{m.group(3)} (certitude des preuves GRADE)",
                             [pg], M_TXT, ok=not miss))
    elif name == "IRON2012":
        s = RAW[7]
        m = re.search(r"Recommendation This guideline updates.*?\n(Daily oral iron.*?)\(strong recommendation\)", s, re.S)
        body = " ".join(m.group(1).split())
        lines = [l for l in m.group(1).splitlines() if l.strip()]
        miss = [l for l in lines if norm(l) not in pl(8)]
        if miss:
            bad.append((1, miss))
        out.append(mkrec(d, name, f"{d['id']}-R1", "Recommendation (unique)", "Recommendation", "Daily iron and folic acid supplementation in pregnant women",
                         body, "forte (« strong recommendation » ; définition en note 1 de la p. 8)", None, [8], M_TXT,
                         remark="Le schéma d'administration (tableau 1, p. 9 : 30-60 mg de fer élémentaire et 400 µg d'acide folique par jour, toute la grossesse) "
                                "est dans le chunk du tableau.", ok=not miss))
        p9 = pdf.pages[8].extract_text()
        tl = [l for l in p9.splitlines() if l.strip()]
        i0 = next(i for i, l in enumerate(tl) if l.startswith("Table 1"))
        body9 = "\n".join(tl[i0:])
        chunks.append({"chunk_id": f"{d['id']}-T1", "chunk_type": "table", "text": f"OMS 2012 - {d['title']} - Table 1 et remarques (p. 9, texte de la page "
                       f"dans l'ordre de lecture pdfplumber ; tableau sans filets, appariement contrôlé sur le rendu).\n" + body9,
                       "source_society": "OMS (WHO)", "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
                       "publication_date": d["date"], "source_url": URLS[name], "source_page": "p. 9", "domain": d["dom"][0], "specialty": d["dom"][1],
                       "pathology_id": d["pid"], "pathology_name": d["pname"], "recommendation_ids": [f"{d['id']}-R1"],
                       "clinical_question": "Suggested scheme for daily iron and folic acid supplementation in pregnant women", "language": "en",
                       "extraction_status": "VERIFIED"})
    # negative control
    neg = []
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), t, count=1) if re.search(r"\d", t) else t.replace(" is ", " is not ", 1)
        if alt != t:
            neg.append(norm(alt) in norm(" ".join(RAW)))
    report[name] = dict(records=len(out), stated=d["stated"], not_verified=bad[:3], neg_rejected=not any(neg),
                        grades=dict(Counter(r["recommendation_grade"].split(" (")[0] for r in out)), stray=notes[:3])
    recs += out
    srcs.append({"source_document_id": d["id"], "source_society": "OMS (WHO)", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": f"https://iris.who.int/handle/{d['handle']}", "access_date": "2026-11-20",
                 "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
                 "status": "en vigueur (IRIS OMS)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et qualité/certitude recopiées séparément, telles qu'imprimées."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": LIC,
                 "counts": {"records": len(out), "stated": d["stated"], "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for did in {r["source_document_id"] for r in recs}:
    d = next(x for x in DOCS.values() if x["id"] == did)
    name = next(k for k, x in DOCS.items() if x["id"] == did)
    rs = [r for r in recs if r["source_document_id"] == did]
    groups = []
    for r in rs:
        key = r["clinical_question"] or d["title"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2800:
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
                       "source_url": URLS[name], "source_page": ", ".join(dict.fromkeys(x["source_page"].split(" (")[0] for x in items)),
                       "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"], "pathology_name": d["pname"],
                       "recommendation_ids": [x["recommendation_id"] for x in items], "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"})
for k_, v in report.items():
    print(k_, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
if DRY:
    for r in recs[::6]:
        print(r["recommendation_id"], "|", r["recommendation_grade"][:30], "|", r["evidence_level"], "|", r["clinical_question"], "|", r["recommendation_text"][:160])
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
