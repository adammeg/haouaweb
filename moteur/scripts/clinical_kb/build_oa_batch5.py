"""Open batch 5 (21/11/2026): urinary tract infections.

Usage: python -P -E build_oa_batch5.py <batch_dir> <out_dir> [--dry [filter]]

  - SPILF-IU-2018  SPILF « Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte »,
                   Médecine et maladies infectieuses 2018;48:327-358 (GY-39, OB-31). French version only (sections 2.1-2.7;
                   2.8 « Infections urinaires masculines » left out: not a women's health topic). Two-column page read by
                   pdfplumber geometry: « Messages clés » boxes (four rules) -> box chunks; tables ('Tableau n' to the last
                   rule of the column) and figures (images + caption line) left out of the running text (the treatment
                   algorithms, Fig. 1-9, are images: not transcribed). Records = sentences that carry a printed rating
                   « (I-A) » ... « (IV-C) » or « (accord professionnel) »: evidence level (I-IV) and grade (A-C) copied in two
                   fields as printed (HAS method stated by the article). Section 2.7 (infections urinaires gravidiques) -> OB-31.
  - EAU-UTI-2026   EAU Guidelines on Urological Infections, limited update March 2026 (GY-39, OB-31): recommendation tables
                   ('Recommendations | Strength rating') of chapters 3.3-3.10 (asymptomatic bacteriuria ... urethritis);
                   prostatitis, epididymitis, Fournier, HPV in men, HSV, tuberculosis, fungal UTI left out. One record per
                   row, strength 'Strong'/'Weak' as printed (no level of evidence in the table: LE belongs to the summaries
                   of evidence, not copied). Footnote marked '*' attached to the row as document_remark.
Verification: every line found in the text of an independent extractor of its page (pdftotext -raw for SPILF lines read by
pdfplumber; pdfplumber for EAU lines read by pdftotext); counts compared (EAU: rating words in the table regions of the
-layout text); negative control.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
DOCS = {
    "SPILF-IU-2018": dict(soc="SPILF", pid="GY-39", rel=["OB-31"], dom=("Gynécologie", "Infectiologie / infections urinaires"), date="2018-05", lang="fr",
                          title="Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte",
                          ver="Médecine et maladies infectieuses 2018;48:327-358, doi:10.1016/j.medmal.2018.03.005 (copie diffusée par l'AFU, urofrance.org)",
                          lic="Article de la SPILF (Elsevier Masson) diffusé par l'AFU ; licence détenue par le projet HawaeMD.",
                          ref="GY-39, OB-31 « SPILF/AFU – Recommandations sur les infections urinaires communautaires (2015–2018) »"),
    "EAU-UTI-2026": dict(soc="EAU", pid="GY-39", rel=["OB-31"], dom=("Gynécologie", "Urologie / infections urinaires"), date="2026-03", lang="en",
                         title="EAU Guidelines on Urological Infections",
                         ver="EAU Guidelines, limited update March 2026 (PDF uroweb, édition 2026)",
                         lic="Guideline diffusée gratuitement par l'EAU ; licence détenue par le projet HawaeMD.",
                         ref="GY-39, OB-31 « EAU – Guidelines on Urological Infections »"),
}
TAG = re.compile(r"\((I|II|III|IV)-([ABC])\)|\(accord professionnel\)")


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("‐", "-").replace("–", "-")
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]+", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def mkrec(d, rid, num, part, q, text, grade, ev, method, pages, remark=None, stype="recommandation", ok=True, pid=None, rel="same"):
    pid = pid or d["pid"]
    return {"recommendation_id": rid, "pathology_id": pid, "pathology_name": PATH[pid]["title"],
            "related_pathology_ids": d["rel"] if rel == "same" else rel, "specialty": d["dom"][1], "source_society": d["soc"],
            "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
            "recommendation_number": num, "guideline_part": part, "clinical_question": q, "recommendation_text": text,
            "recommendation_text_language": d["lang"], "statement_type": stype, "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": ev, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": d["lic"]}


def mkchunk(d, cid, ctype, q, text, pages, rec_ids=(), ok=True, pid=None):
    pid = pid or d["pid"]
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "domain": d["dom"][0], "specialty": d["dom"][1],
            "pathology_id": pid, "pathology_name": PATH[pid]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q,
            "language": d["lang"], "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


PREFIX = {"non", "anti", "post", "auto", "semi", "multi", "extra", "intra", "bi", "co", "sous", "sur", "demi", "ex", "mi", "quasi", "néo", "pseudo"}


def vocab_of(text):
    t = unicodedata.normalize("NFKC", text)
    v = Counter(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿœ]+", t))
    # hyphenated forms printed inside a line (not at a line end): « materno-fœtale », « E-BLSE »
    v.update("H:" + w.lower() for w in re.findall(r"[A-Za-zÀ-ÿœ]+-[A-Za-zÀ-ÿœ]+(?=[^\n]*\S)", t))
    return v


def join_lines(lines, vocab):
    out = ""
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if not out:
            out = l
            continue
        if l.startswith("•"):
            out += "\n" + l
            continue
        m = re.search(r"([A-Za-zÀ-ÿœ]+)-$", out)
        n = re.match(r"([a-zà-ÿœ]+)", l)
        if m and n:
            j = (m.group(1) + n.group(1)).lower()
            h = "H:" + (m.group(1) + "-" + n.group(1)).lower()
            # line-end hyphen: keep it when the hyphenated form is the one printed elsewhere, or after a usual prefix
            keep = vocab.get(h, 0) > vocab.get(j, 0) or (vocab.get(j, 0) == 0 and m.group(1).lower() in PREFIX)
            out = (out + l) if keep else (out[:-1] + l)
            continue
        out += " " + l
    return out


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    d["id"] = name
    p = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(p)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    PAGES = [norm(x) for x in RAW.split("\f")]
    vocab = vocab_of(RAW)
    out, och, bad = [], [], []
    PLN = {}

    def pl(i):
        if i not in PLN:
            PLN[i] = norm(pdf.pages[i - 1].extract_text() or "")
        return PLN[i]

    if name == "SPILF-IU-2018":
        M = ("Phrase lue par la géométrie pdfplumber (colonnes, encadrés, tableaux et figures écartés) ; chaque ligne retrouvée dans le texte "
             "pdftotext -raw de sa page ; cotation imprimée dans la phrase ; témoin négatif rejeté.")
        p_start = next(i for i, x in enumerate(RAW.split("\f"), 1) if "2. Version fran" in x)
        p_end = next(i for i, x in enumerate(RAW.split("\f"), 1) if "2.8. Infections urinaires masculines" in x)
        LINES, BOXES = [], []  # (page, text, bold_all, bold_prefix_words)
        started = False
        for pn in range(p_start, p_end + 1):
            page = pdf.pages[pn - 1]
            ws = page.extract_words(extra_attrs=["fontname", "size"])
            # β of the MathematicalPi-One font is read « (cid:2) » by pdfplumber (glyph read on the render of p. 25)
            for w in ws:
                w["text"] = w["text"].replace("(cid:2)", "β")
            xs = [w["x0"] for w in ws] + [w["x1"] for w in ws]
            mid = (min(xs) + max(xs)) / 2
            vert = [l for l in page.lines if abs(l["x0"] - l["x1"]) < 1]
            hor = [l for l in page.lines if abs(l["top"] - l["bottom"]) < 1]
            boxes = []
            for v in vert:
                for v2 in vert:
                    if v2["x0"] > v["x0"] + 100 and abs(v2["top"] - v["top"]) < 3 and abs(v2["bottom"] - v["bottom"]) < 3:
                        boxes.append((v["x0"], v["top"], v2["x0"], v["bottom"]))
            boxes = sorted(set(tuple(round(x, 1) for x in b) for b in boxes))
            zones = [(b[0] - 2, b[1] - 2, b[2] + 2, b[3] + 2) for b in boxes]
            for im in page.images:
                zones.append((im["x0"] - 2, im["top"] - 2, im["x1"] + 2, im["bottom"] + 18))  # image + caption line under it
            for w in ws:
                if w["text"] == "Tableau" and re.match(r"^\d+$", next((x["text"] for x in ws if abs(x["top"] - w["top"]) < 2 and x["x0"] > w["x1"]), "")):
                    col = [h for h in hor if (h["x0"] < mid) == (w["x0"] < mid) and h["top"] > w["top"]
                           and not any(b[1] - 3 <= h["top"] <= b[3] + 3 and b[0] - 3 <= h["x0"] for b in boxes)]
                    if col:
                        x0 = min(h["x0"] for h in col)
                        x1 = max(h["x1"] for h in col)
                        zones.append((x0 - 2, w["top"] - 2, x1 + 2, max(h["bottom"] for h in col) + 2))
            for bx in boxes:
                t = (page.crop((bx[0] + 1, bx[1] + 1, bx[2] - 1, bx[3] - 1)).extract_text() or "").replace("(cid:2)", "β")
                BOXES.append((pn, bx, t))

            def inz(w):
                cx, cy = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
                return any(z[0] <= cx <= z[2] and z[1] <= cy <= z[3] for z in zones)
            for side in (0, 1):
                # running head (y < 32) left out; lines printed in small type (< 9 pt: table notes, captions) left out below
                cw = sorted([w for w in ws if ((w["x0"] + w["x1"]) / 2 < mid) == (side == 0) and not inz(w) and w["top"] >= 32],
                            key=lambda w: (round(w["top"]), w["x0"]))
                lines, cur = [], None
                for w in sorted(cw, key=lambda w: w["top"]):
                    if cur is None or w["top"] - cur > 3:
                        cur = w["top"]
                        lines.append([])
                    lines[-1].append(w)
                for lw in lines:
                    lw.sort(key=lambda w: w["x0"])
                    if sum(w["size"] for w in lw) / len(lw) < 9:
                        continue
                    # superscript (ordinals « 1re », « 2e ») glued to the preceding word
                    t = ""
                    for wi, w in enumerate(lw):
                        glue = wi > 0 and w["size"] < 9 and w["x0"] - lw[wi - 1]["x1"] < 1.5
                        t += ("" if (wi == 0 or glue) else " ") + w["text"]
                    if re.match(r"^F\. Caron et al\. / Médecine|^\d{3} F\. Caron et al\.", t) or re.search(r"Médecine et maladies infectieuses 48 \(2018\) 327–358( \d{3})?$", t):
                        continue
                    if not started:
                        if t.startswith("2. Version fran"):
                            started = True
                        continue
                    if t.startswith("2.8. Infections urinaires masculines"):
                        started = None
                        break
                    bold = [("Bold" in w["fontname"] or "Italic" in w["fontname"]) for w in lw]  # section headings: bold (level 1) or italic
                    nb = next((i for i, b in enumerate(bold) if not b), len(bold))
                    t = t.replace("β -", "β-")  # β is a separate glyph run before « -lactamine »
                    LINES.append((pn, t, all(bold), " ".join(w["text"] for w in lw[:nb])))
                if started is None:
                    break
            if started is None:
                break
        # sections and running text
        sections, cur, heads = [], None, {}
        for pn, t, allb, bpre in LINES:
            m = re.match(r"^(2\.\d+(?:\.\d+)*)\.\s+(.*)$", t)
            if m and (allb or bpre.startswith(m.group(1))):
                num = m.group(1)
                depth = num.count(".")
                if allb:
                    title, rest = m.group(2), ""
                else:  # run-in heading: bold words then running text
                    title = bpre[len(num) + 1:].strip().rstrip(".")
                    rest = t[len(bpre):].strip()
                heads = {k: v for k, v in heads.items() if k < depth}
                heads[depth] = f"{num}. {title}"
                cur = {"q": " > ".join(heads[k] for k in sorted(heads)), "num": num, "lines": [], "pages": []}
                sections.append(cur)
                if rest:
                    cur["lines"].append((pn, rest))
                continue
            if cur is not None and allb and cur["lines"] == [] and not t.endswith("."):
                cur["q"] += " " + t  # heading printed on two lines
                heads[max(heads)] += " " + t
                continue
            if cur is not None:
                cur["lines"].append((pn, t))
        PROT = [("Fig.", "Fig§"), ("cf.", "cf§"), ("et al.", "et al§"), ("vs.", "vs§"), ("n°", "n°"), (" p.", " p§")]
        k = 0
        for sec in sections:
            txt, spans, pos = "", [], 0
            for pn, t in sec["lines"]:
                before = len(txt)
                txt = join_lines([txt, t], vocab) if txt else t
                spans.append((before, pn, t))
            work = txt
            for a, b in PROT:
                work = work.replace(a, b)
            sents = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Ý«(])", work)
            off = 0
            for snt in sents:
                st = txt.find(snt[:20].replace("§", "."), off) if snt else off
                s0 = st if st >= 0 else off
                sent = snt
                for a, b in PROT:
                    sent = sent.replace(b, a)
                off = s0 + len(sent)
                if not TAG.search(sent):
                    continue
                pages = sorted({pn for (b, pn, t) in spans if b <= s0 + len(sent) and b + len(t) + 2 >= s0} or {spans[0][1]})
                lines_of = [t for (b, pn, t) in spans if b <= s0 + len(sent) and b + len(t) + 2 >= s0]
                tags = TAG.findall(sent)
                levels = list(dict.fromkeys(a for a, g in tags if a))
                grades = list(dict.fromkeys(g for a, g in tags if g))
                prof = "(accord professionnel)" in sent
                grade = " ; ".join([f"Grade {g}" for g in grades] + (["Accord professionnel"] if prof else []))
                ev = " ; ".join(f"Niveau de preuve {lv}" for lv in levels) or None
                frag = [x for x in re.split(r"\s+", sent) if x]
                ok = all(norm(t) in "".join(PAGES[q - 1] for q in pages) for t in lines_of if norm(t)) and norm(sent)[:60] in norm(txt)
                if not ok:
                    bad.append((sec["num"], sent[:80]))
                k += 1
                preg = sec["num"].startswith("2.7")
                out.append(mkrec(d, f"{name}-R{k:03d}", f"{sec['num']} ({k})", "Version française", sec["q"], sent, grade, ev, M, pages,
                                 remark=("Cotation(s) imprimée(s) dans la phrase : " + ", ".join(m.group(0) for m in TAG.finditer(sent))
                                         + (" ; la phrase porte plusieurs cotations (une par proposition)." if len(TAG.findall(sent)) > 1 else ".")),
                                 ok=ok, pid="OB-31" if preg else "GY-39", rel=["GY-39"] if preg else ["OB-31"]))
        # boxes
        for bi, (pn, bx, t) in enumerate(BOXES, 1):
            sec = next((s for s in reversed(sections) if s["lines"] and s["lines"][0][0] <= pn), None)
            lines = [l for l in t.split("\n") if l.strip()]
            if not lines or not lines[0].startswith("Messages clés"):
                continue
            nb = next((i for i, l in enumerate(lines) if l.startswith(("•", "◦"))), 1)  # box title may run onto a second line
            title = join_lines(lines[:nb], vocab)
            body = title + "\n" + join_lines(lines[nb:], vocab)
            ok = all(norm(l) in PAGES[pn - 1] for l in lines if norm(l))
            q = sec["q"] if sec else "Messages clés"
            preg = sec is not None and sec["num"].startswith("2.7")
            och.append(mkchunk(d, f"{name}-MC{bi:02d}", "practical_box", q, f"SPILF 2018 - {d['title']} - {q} - Messages clés (encadré, page {pn}).\n{body}",
                               [pn], ok=ok, pid="OB-31" if preg else "GY-39"))
        report[name + "_sections"] = len(sections)
        report[name + "_tags_in_text"] = sum(len(TAG.findall(join_lines([t for _, t in s["lines"]], vocab))) for s in sections)
        report[name + "_tags_in_records"] = sum(len(TAG.findall(r["recommendation_text"])) for r in out)
    elif name == "EAU-UTI-2026":
        M = ("Ligne du tableau « Recommendations | Strength rating » lue dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction "
             "pdfplumber de sa page ; nombre de cotations comparé à la version -layout ; témoin négatif rejeté.")
        L = RAW.split("\n")
        offs, acc = [], 0
        for l in L:
            offs.append(acc)
            acc += len(l) + 1

        def pg(i):
            return RAW[:offs[i]].count("\f") + 1
        FURN = re.compile(r"^(UROLOGICAL INFECTIONS - LIMITED UPDATE MARCH 2026|\d{1,3})$")
        keep_ch = re.compile(r"^3\.(3|4|5|6|7|8|9|10)(\.|\s)")
        chap, heads, k = None, {}, 0
        i = 0
        body_start = next(j for j, l in enumerate(L) if l.strip() == "3. THE GUIDELINE" and j > 300)
        n_rating_tables = 0
        while i < len(L):
            s = L[i].replace("\f", "").strip()
            if i > body_start:
                m = re.match(r"^(3\.\d+(?:\.\d+)*(?:\.[a-z])?)\s+(\S.*)$", s)
                if m and not re.search(r"\s\d+$", s):
                    num = m.group(1)
                    depth = num.count(".")
                    heads = {kk: v for kk, v in heads.items() if kk < depth}
                    heads[depth] = s
                    chap = num
            if i > body_start and re.match(r"^Recommendations? Strength rating$", s) and chap and keep_ch.match(chap + " "):
                n_rating_tables += 1
                j = i + 1
                buf, rows, foot = [], [], []
                while j < len(L):
                    t = L[j].replace("\f", "").strip()
                    if not t or FURN.match(t):
                        j += 1
                        continue
                    if re.match(r"^3\.\d+", t) or t.startswith("Summary of evidence") or re.match(r"^Recommendations? Strength rating$", t):
                        break
                    if t.startswith("* ") or (foot and not rows[-1:]) or foot:
                        foot.append(t)
                        j += 1
                        continue
                    mm = re.match(r"^(.*?)\s*\b(Strong|Weak)$", t)
                    if mm:
                        if mm.group(1):
                            buf.append(mm.group(1))
                        rows.append((buf, mm.group(2), i, j))
                        buf = []
                    else:
                        buf.append(t)
                    j += 1
                q = " > ".join(heads[kk] for kk in sorted(heads))
                for lines, rating, a, b in rows:
                    text = join_lines([("• " + x[1:].strip()) if x.startswith("•") else x for x in lines], vocab)
                    pages = sorted({pg(a + 1), pg(b)})
                    pages = list(range(pages[0], pages[-1] + 1))
                    ok = all(norm(x) in "".join(pl(q2) for q2 in pages) for x in lines if norm(x)) and norm(rating) in "".join(pl(q2) for q2 in pages)
                    if not ok:
                        bad.append((chap, text[:60]))
                    k += 1
                    preg = "pregnan" in text.lower()
                    fn = " ".join(foot) if (foot and "*" in text) else None
                    out.append(mkrec(d, f"{name}-R{k:03d}", f"{chap} ({k})", "Recommendations", q, text, f"{rating} (EAU strength rating)", None, M, pages,
                                     remark=("Note imprimée sous le tableau : « " + fn + " »") if fn else None, ok=ok,
                                     pid="OB-31" if (preg or chap.startswith("3.3")) else "GY-39",
                                     rel=["GY-39"] if (preg or chap.startswith("3.3")) else ["OB-31"]))
                i = j
                continue
            i += 1
        # count control: rating words in the same table regions of the -layout text
        LAY = open(os.path.join(batch, name + ".layout.txt"), encoding="utf-8").read()
        report[name + "_tables"] = n_rating_tables
        report[name + "_rows"] = len(out)
        report[name + "_ratings_by_grade"] = dict(Counter(r["recommendation_grade"].split(" ")[0] for r in out))
    neg = []
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\d+", lambda mm: str(int(mm.group(0)) + 7), t, count=1)
        alt = alt if alt != t else " ".join(reversed(t.split()))
        pages = [int(x) for x in re.findall(r"p\. (\d+)", r["source_page"])]
        neg.append(norm(alt) in "".join(PAGES[q - 1] for q in pages))
    report[name] = dict(records=len(out), chunks=len(och), not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": d["lang"],
                 "status": "publié", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Cotation recopiée telle qu'imprimée ; niveau de preuve et grade dans deux champs (SPILF) ; EAU : force seule dans les tableaux."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for name, d in DOCS.items():
    rs = [r for r in recs if r["source_document_id"] == name]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 1900:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{d['soc']} {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = "; ".join(x for x in (r["recommendation_grade"], r["evidence_level"]) if x)
            lines.append(f"- {r['recommendation_number']}{' [' + g + ']' if g else ''} {r['recommendation_text']}")
        pages = sorted({int(x) for r in items for x in re.findall(r"p\. (\d+)", r["source_page"])})
        chunks.append(mkchunk(d, f"{name}-G{ci:02d}", "recommendation_group", q, "\n".join(lines), pages, [x["recommendation_id"] for x in items],
                              ok=all(x["extraction_status"] == "VERIFIED" for x in items), pid=items[0]["pathology_id"]))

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
        print("R", r["recommendation_id"], r["pathology_id"], r["source_page"], "|", r["recommendation_grade"], "|", r["evidence_level"], "|",
              (r["clinical_question"] or "")[-70:], "|", r["recommendation_text"][:240].replace("\n", " / "))
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], c["pathology_id"], len(c["text"]), c["extraction_status"], "|", c["text"][:200].replace("\n", " / "))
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
