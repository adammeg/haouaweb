"""French-language and open batch 1 (21/11/2026): HAS tobacco 2014, SFAR-SPILF antibiotic prophylaxis 2024, RCOG
termination of pregnancy for fetal abnormality 2010.

Usage: python -P -E build_fr_batch1.py <batch_dir> <out_dir> [--dry [filter]]

  - HAS-TABAC-2014   HAS, « Arrêt de la consommation de tabac : du dépistage individuel au maintien de l'abstinence en premier
                     recours » (recommandation de bonne pratique, octobre 2014) (OB-06). Each recommendation is a table row:
                     a coloured cell on the left holds the grade (A green, B yellow, C pink, AE blue: colour and printed letter
                     both read and compared), the text is in the right cell (pdfplumber crop of the row). A cell without
                     letter at the top of a page continues the row of the previous page. Superscript footnote calls (size < 8)
                     removed. Clinical question = numbered headings (size >= 13) + the bold lead-in line printed before
                     the row when there is one (« Pour les femmes enceintes »).
  - SFAR-ABP-2024    SFAR-SPILF RFE « Antibioprophylaxie en chirurgie et médecine interventionnelle (adulte et
                     pédiatrique) », 2024, V3.0 du 04/05/2026 (GY-43): the 11 general recommendations of Champ 1 (R1.1 ...
                     R1.7.3, 'GRADE 1|2 (accord X)' or 'Avis d'experts (accord X)'); the gynaecology / ART / obstetrics table
                     (adult Partie 6, pp. 64-71) as one chunk per page in its printed column layout (pdftotext -layout):
                     the merged cells do not allow a verified cell-by-cell reading -> PARTIALLY_VERIFIED.
  - RCOG-TOPFA-2010  RCOG Working Party report « Termination of Pregnancy for Fetal Abnormality in England, Scotland and
                     Wales » (May 2010) (OB-13): the 13 numbered recommendations of the Executive Summary, each compared with
                     the 'RECOMMENDATIONS' bullets of the chapters (not graded).
Verification: every line found in pdfplumber's text of its page (independent of pdftotext); counts compared with the stated
counts (SFAR: 11 general recommendations; RCOG: 13); HAS grade colour = printed letter; negative control.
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
    "HAS-TABAC-2014": dict(soc="HAS", pid="OB-06", rel=None, dom=("Obstétrique", "Addictologie / tabac"), date="2014-10", lang="fr",
                           title="Arrêt de la consommation de tabac : du dépistage individuel au maintien de l'abstinence en premier recours",
                           ver="Recommandation de bonne pratique HAS, adoptée par le Collège en octobre 2014 (mise en ligne le 17/11/2014)",
                           lic="Document public de la HAS ; licence détenue par le projet HawaeMD.",
                           ref="OB-06 « HAS – Arrêt de la consommation de tabac : du dépistage individuel au maintien de l'abstinence en premier recours (2014) »"),
    "SFAR-ABP-2024": dict(soc="SFAR / SPILF", pid="GY-43", rel=None, dom=("Gynécologie", "Chirurgie / anesthésie"), date="2024-01", lang="fr",
                          title="Antibioprophylaxie en chirurgie et médecine interventionnelle (adulte et pédiatrique) – RFE SFAR-SPILF 2024",
                          ver="RFE SFAR-SPILF 2024, V3.0 du 04/05/2026 (champs 1-2 validés en 2023, champ 3 pédiatrique en 2026)",
                          lic="Document diffusé par la SFAR ; licence détenue par le projet HawaeMD.",
                          ref="GY-43 « SFAR – RFE Antibioprophylaxie en chirurgie et médecine interventionnelle (actualisation 2017) » ; version 2024 qui la remplace"),
    "RCOG-TOPFA-2010": dict(soc="RCOG", pid="OB-13", rel=None, dom=("Obstétrique", "Médecine fœtale / IMG"), date="2010-05", lang="en",
                            title="Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party)",
                            ver="RCOG Working Party report, May 2010",
                            lic="Document diffusé par le RCOG ; licence détenue par le projet HawaeMD.",
                            ref="OB-13 « RCOG – Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (2010) »"),
}
HAS_COL = {(0.8, 1.0, 0.8): "A", (1.0, 1.0, 0.6): "B", (1.0, 0.6, 0.8): "C", (0.6, 0.8, 1.0): "AE"}
HAS_GRADE = {"A": "Grade A (preuve scientifique établie)", "B": "Grade B (présomption scientifique)", "C": "Grade C (faible niveau de preuve)",
             "AE": "Accord d'experts (AE)"}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("‐", "-").replace("–", "-")
    s = "".join(c for c in s if not (0xF000 <= ord(c) <= 0xF0FF))
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]+", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def mkrec(d, rid, num, part, q, text, grade, ev, method, pages, remark=None, stype="recommandation", ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
            "specialty": d["dom"][1], "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
            "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": part,
            "clinical_question": q, "recommendation_text": text, "recommendation_text_language": d["lang"], "statement_type": stype,
            "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": ev, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": d["lic"]}


def mkchunk(d, cid, ctype, q, text, pages, rec_ids=(), ok=True):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "domain": d["dom"][0], "specialty": d["dom"][1],
            "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q,
            "language": d["lang"], "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


def joiner(alltext):
    """join lines; a hyphen at a line end is dropped when the joined word is printed elsewhere in the document"""
    vocab = Counter(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿœŒ’'-]+", alltext))

    def join(lines):
        out = ""
        for l in lines:
            l = l.strip()
            if not l:
                continue
            if not out:
                out = l
                continue
            if l.startswith("•") or out.endswith(":"):
                out += "\n" + l
                continue
            m = re.search(r"([A-Za-zÀ-ÿœ]+)-$", out)
            n = re.match(r"([a-zà-ÿœ]+)", l)
            if m and n:
                joined = (m.group(1) + n.group(1)).lower()
                hyph = (m.group(1) + "-" + n.group(1)).lower()
                if vocab.get(joined, 0) >= vocab.get(hyph, 0) and vocab.get(joined, 0) > 0:
                    out = out[:-1] + l
                else:
                    out += l
                continue
            out += " " + l
        return out
    return join


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    d["id"] = name
    p = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(p)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    PAGES = RAW.split("\f")
    join = joiner(RAW)
    PL = {}

    def pl(i):
        if i not in PL:
            PL[i] = norm(pdf.pages[i - 1].extract_text() or "")
        return PL[i]
    out, och, bad = [], [], []

    def verify(lines, pages, key):
        txt_pages = "".join(pl(q) for q in pages)
        miss = [x for x in lines if norm(x) and norm(x) not in txt_pages]
        if miss:
            bad.append((key, miss[:2]))
        return not miss

    if name == "HAS-TABAC-2014":
        M = ("Ligne du tableau de recommandations lue par la géométrie pdfplumber (cellule de grade colorée + cellule de texte) ; grade = "
             "couleur de la cellule et lettre imprimée (concordants) ; chaque ligne retrouvée dans le texte pdftotext de la page ; témoin négatif rejeté.")
        heads, rows, mism = {}, [], 0
        lead, stem = None, None
        for pn, page in enumerate(pdf.pages, 1):
            cells = sorted([r for r in page.rects if r.get("fill") and 50 <= r["x0"] <= 54 and 82 <= r["x1"] <= 86 and r["bottom"] - r["top"] > 8
                            and isinstance(r.get("non_stroking_color"), tuple) and tuple(round(x, 3) for x in r["non_stroking_color"]) in HAS_COL],
                           key=lambda r: r["top"])
            ws = page.extract_words(extra_attrs=["fontname", "size"])
            # headings and bold lead-in lines outside the rows, in reading order
            lines = {}
            cur = None
            for w in sorted((w for w in ws if 45 < w["top"] < 780), key=lambda w: w["top"]):  # running head at y < 40
                if cur is None or w["top"] - cur > 3:  # words of one printed line (fonts of different heights)
                    cur = w["top"]
                lines.setdefault(round(cur), []).append(w)
            stem = None
            prev_big = None
            events = []
            for top, lw in sorted(lines.items()):
                lw.sort(key=lambda w: w["x0"])
                if any(c["top"] - 2 <= top <= c["bottom"] for c in cells):
                    continue
                t = re.sub(" ([’']) ", lambda mm: mm.group(1), " ".join(w["text"] for w in lw))
                # headings: bold words of size >= 12 (levels 1-3: 17, 14, 12 pt); a small footnote call on the same y is ignored
                big = [w for w in lw if w["size"] >= 11.9 and "Bold" in w["fontname"]]
                tb = re.sub(" ([’']) ", lambda mm: mm.group(1), " ".join(w["text"] for w in big))
                pua = any(0xF000 <= ord(ch) <= 0xF0FF for ch in t)
                if big and len(big) >= len(lw) - 1 and big[0]["x0"] < 170 and (re.match(r"^\d+(?:\.\d+)*\.?$", big[0]["text"]) or big[0]["size"] >= 13
                                                                               or (prev_big and abs(big[0]["size"] - prev_big) < 0.5)):
                    events.append((top, "H", tb, round(big[0]["size"])))
                    prev_big = big[0]["size"]
                    continue
                prev_big = None
                if (all("Bold" in w["fontname"] for w in lw) and 9.5 <= lw[0]["size"] <= 11.6 and lw[0]["x0"] < 100 and len(t) < 120
                        and not t.startswith("Voir") and not pua and not t[:1].islower()):
                    events.append((top, "L", t.rstrip(" ►").rstrip(), None))  # bold lead-in (« Pour les femmes enceintes », « En ambulatoire ► »)
                elif lw[0]["x0"] < 70 and t.endswith(":") and lw[0]["size"] >= 9.5:
                    events.append((top, "S", t, None))  # stem printed above the rows it introduces
                else:
                    events.append((top, "O", t, None))
            for c in cells:
                events.append((c["top"], "C", c, None))
            events.sort(key=lambda e: e[0])
            prev_h = None
            for top, kind, obj, size in events:
                if kind == "H":
                    m = re.match(r"^(\d+(?:\.\d+)*)\.?\s", obj)
                    # a heading printed on two lines: same size, next line; unnumbered large titles (running title, « Recommandations ») ignored
                    if not m and prev_h is not None and prev_h[1] == size and top - prev_h[0] < 25 and heads:
                        k = max(heads)
                        heads[k] = heads[k] + " " + obj
                    elif m:
                        depth = m.group(1).count(".") + 1
                        heads = {k: v for k, v in heads.items() if k < depth}
                        heads[depth] = obj
                    else:
                        prev_h = None
                        continue
                    prev_h = (top, size)
                    lead, stem = None, None
                    continue
                prev_h = None
                if kind == "L":
                    lead, stem = obj, None
                    continue
                if kind == "S":
                    stem = obj
                    continue
                if kind == "O":
                    stem = None
                    continue
                c = obj
                g = HAS_COL[tuple(round(x, 3) for x in c["non_stroking_color"])]
                let = " ".join(w["text"] for w in ws if w["x0"] >= 55 and w["x1"] <= 84 and c["top"] - 1 <= w["top"] <= c["bottom"] and "Bold" in w["fontname"])
                if let and let != g:
                    mism += 1
                # characters of the row only, filtered before cropping (crop clips the boxes of a line above that overlaps); superscript footnote calls (small digits) removed
                ct, cb = c["top"], c["bottom"]
                crop = page.filter(
                    lambda o: (o.get("object_type") != "char") or (o["top"] >= ct - 1.5 and o["bottom"] <= cb + 1.5
                                                                    and not (o.get("size", 10) < 8 and o["text"].isdigit()))).crop((86, ct - 1, 546, cb + 1))
                tl = (crop.extract_text() or "").split("\n")
                tl = [("• " + l[1:].strip()) if l and 0xF000 <= ord(l[0]) <= 0xF0FF else l for l in tl]
                # Wingdings U+F0E0 inside a line = right arrow (read on the render of p. 33: « (→ voir algorithme IDEAL) »)
                tl = [l.replace(chr(0xF0E0), "→") for l in tl]
                q = " > ".join(heads[k] for k in sorted(heads))
                if lead:
                    q += " > " + lead
                if not let and pn > 1 and rows and c["top"] < 130:
                    rows[-1]["lines"] += tl
                    rows[-1]["pages"].append(pn)
                    continue
                first = next((l for l in tl if l.strip()), "").lstrip("• ")
                st_used = stem if (stem and first[:1].islower()) else None  # the stem completes rows that start in lower case
                rows.append({"g": g, "lines": ([st_used] if st_used else []) + tl, "pages": [pn], "q": q, "stem": st_used})
        for k, r in enumerate(rows, 1):
            text = re.sub(r" +([.,;:])(?=\s|$)", lambda mm: mm.group(1), join(r["lines"]))  # space left by a removed footnote call
            ok = all(norm(x) in "".join(norm(PAGES[q - 1]) for q in r["pages"]) for x in r["lines"] if norm(x))
            if not ok:
                # superscript footnote calls glued to a word in pdftotext (« scale4 », « TNS14 ») are tolerated
                PT = "".join(norm(re.sub(r"(?<=[A-Za-zéèà)])\d{1,2}(?=[\s,.;:)])", "", PAGES[q - 1])) for q in r["pages"])
                ok = all(norm(x) in PT for x in r["lines"] if norm(x))
            if not ok:
                bad.append((k, [x for x in r["lines"] if norm(x) and norm(x) not in "".join(norm(PAGES[q - 1]) for q in r["pages"])][:2]))
            out.append(mkrec(d, f"{name}-R{k:03d}", str(k), "Recommandations", r["q"], text, HAS_GRADE[r["g"]], None, M, r["pages"], ok=ok,
                             remark=(f"Phrase d'introduction « {r['stem']} » imprimée au-dessus de la ligne du tableau, commune aux lignes qui suivent."
                                     if r["stem"] else None)))
        report[name + "_grades"] = dict(Counter(r["g"] for r in rows))
        report[name + "_colour_letter_mismatch"] = mism
    elif name == "SFAR-ABP-2024":
        M = ("Énoncé lu dans pdftotext -raw (de « Rx.y – » à la ligne de cotation) ; chaque ligne retrouvée dans l'extraction pdfplumber "
             "de sa page ; 11 recommandations générales annoncées, 11 lues ; témoin négatif rejeté.")
        a = RAW.index("CHAMP 1. Recommandations générales")
        b = RAW.index("CHAMP 2", a)
        seg = RAW[a:b]
        qs = [(m.start(), m.group(1).strip()) for m in re.finditer(r"\nQuestion : (.*?)\n", seg)]
        ms = list(re.finditer(r"[\n\f](R\.?\d+(?:\.\d+)+) – ", seg))  # R1.7.3 follows a page break
        for k, m in enumerate(ms, 1):
            g = re.compile(r"\n(GRADE [12] \(accord [A-Z]+\)|Avis d’experts \(accord [A-Z]+\))").search(seg, m.end())
            body = seg[m.end():g.start()].replace("\f", "\n")
            lines = [x for x in body.split("\n") if x.strip()]
            text = join([("• " + x[2:]) if x.startswith("- ") else x for x in lines])
            pg = sorted({RAW[:a + m.start() + 1].count("\f") + 1, RAW[:a + g.end()].count("\f") + 1})
            ok = verify(lines + [g.group(1)], list(range(pg[0], pg[-1] + 1)), m.group(1))
            gr = g.group(1)
            grade = (f"{gr.split(' (')[0]} ({'forte' if gr.startswith('GRADE 1') else 'optionnelle'}, méthode GRADE adaptée SFAR)" if gr.startswith("GRADE")
                     else "Avis d'experts")
            q = next((t for s0, t in reversed(qs) if s0 < m.start()), None)
            num = m.group(1).replace("R.", "R")
            out.append(mkrec(d, f"{name}-{num}", num, "Champ 1 – Recommandations générales", q, text, grade, None, M, pg,
                             remark=f"Cotation imprimée : « {gr} »." + (" Numéro imprimé « R.1.3.2 »." if m.group(1) == "R.1.3.2" else ""), ok=ok))
        report[name + "_stated"] = (11, len(ms))
        # Partie 6 tables (adult): one chunk per page, printed column layout
        LAY = open(os.path.join(batch, name + ".layout.txt"), encoding="utf-8").read().split("\f")
        for pn in range(64, 72):
            lt = [re.sub(r" {4,}", "   ", l.rstrip()) for l in LAY[pn - 1].split("\n")]
            lt = [l for l in lt if l.strip()]
            parts = [lt]
            if sum(len(l) for l in lt) > 3000:
                # split at a section line (upper-case act group in column 0) near the middle, never inside a row
                cand = [i for i, l in enumerate(lt) if i > 5 and re.match(r"^[A-ZÉÈ][^§]{3,}$", l) and not l.startswith(" ")]
                mid = min(cand, key=lambda i: abs(sum(len(x) for x in lt[:i]) - sum(len(x) for x in lt) / 2)) if cand else None
                if mid:
                    parts = [lt[:mid], lt[mid:]]
            for pi, part in enumerate(parts, 1):
                ok = all(norm(x) in norm(PAGES[pn - 1]) or all(norm(y) in pl(pn) for y in re.split(r" {3,}", x.strip()) if norm(y)) for x in part)
                cid = f"{name}-T6-p{pn}" + (f"-{pi}" if len(parts) > 1 else "")
                och.append(mkchunk(d, cid, "information_table", "Antibioprophylaxie en chirurgie gynécologique, PMA, obstétrique et radiologie interventionnelle",
                                   f"SFAR-SPILF 2024 - Antibioprophylaxie en chirurgie et médecine interventionnelle - Partie 6 (adulte) : chirurgie "
                                   f"gynécologique, PMA, obstétrique et radiologie interventionnelle gynécologique et obstétricale - tableau, page {pn}"
                                   + (f" (partie {pi})" if len(parts) > 1 else "") + " ; mise en colonnes du PDF conservée (lecture pdftotext -layout ; "
                                   "cellules fusionnées : association des cellules à vérifier sur le PDF).\n" + "\n".join(part), [pn], ok=False))
    elif name == "RCOG-TOPFA-2010":
        M = ("Énoncé numéroté du résumé (« Recommendations ») lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction pdfplumber "
             "de sa page ; comparé aux puces « RECOMMENDATIONS » des chapitres ; 13 annoncés, 13 lus ; témoin négatif rejeté.")
        a = RAW.index("viii\n\fRecommendations\n") + len("viii\n\fRecommendations\n")
        b = RAW.index("1. Introduction\nThe Working Party", a)
        seg = RAW[a:b]
        FURN = {"Termination of Pregnancy for Fetal Abnormality", "Royal College of Obstetricians and Gynaecologists", "ix", "x"}
        lines = [l for l in seg.replace("\f", "\n").split("\n") if l.strip() and l.strip() not in FURN]
        items, cur = [], None
        for l in lines:
            m = re.match(r"^(\d{1,2})\. (.*)", l)
            if m and int(m.group(1)) == (len(items) + 1):
                items.append([m.group(1), [m.group(2)]])
            else:
                items[-1][1].append(l)
        chap = norm(RAW[b:])
        for num, ls in items:
            text = join(ls)
            pos = a + seg.find(num + ". " + ls[0])
            end = a + seg.find(ls[-1], pos - a)  # last line of the item (an item can run onto the next page)
            pg = list(range(RAW[:pos].count("\f") + 1, RAW[:end].count("\f") + 2))
            okk = verify(ls, pg, num)
            sec = re.search(r"\(section (\d+)\)\.?$", text)
            body = re.sub(r"\s*\(section \d+\)\.?$", "", text)
            again = norm(body) in chap
            out.append(mkrec(d, f"{name}-R{int(num):02d}", num, "Executive Summary – Recommendations",
                             f"Termination of pregnancy for fetal abnormality - recommendation {num}" + (f" (section {sec.group(1)})" if sec else ""),
                             text, None, None, M, pg,
                             remark="Recommandation de groupe de travail, non gradée. " + ("Reprise mot pour mot dans les « RECOMMENDATIONS » du chapitre cité."
                                                                                            if again else "Formulation différente ou absente dans le chapitre cité."),
                             ok=okk))
        report[name + "_stated"] = (13, len(items))
    neg = []
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\d+", lambda mm: str(int(mm.group(0)) + 7), t, count=1)
        alt = alt if alt != t else " ".join(reversed(t.split()))
        pages = [int(x) for x in re.findall(r"p\. (\d+)", r["source_page"])]
        neg.append(norm(alt) in "".join(pl(q) for q in pages))
    report[name] = dict(records=len(out), chunks=len(och), not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": d["lang"],
                 "status": "publié", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force recopiée selon la convention imprimée par le document ; niveau de preuve à null quand il n'est pas imprimé séparément."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for name, d in DOCS.items():
    rs = [r for r in recs if r["source_document_id"] == name]
    groups = []
    for r in rs:
        key = r["clinical_question"] if name != "RCOG-TOPFA-2010" else "Recommendations"
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 1900:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{d['soc']} {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            lines.append(f"- {r['recommendation_number']}{' [' + r['recommendation_grade'] + ']' if r['recommendation_grade'] else ''} {r['recommendation_text']}")
        pages = sorted({int(x) for r in items for x in re.findall(r"p\. (\d+)", r["source_page"])})
        chunks.append(mkchunk(d, f"{name}-G{ci:02d}", "recommendation_group", q, "\n".join(lines), pages, [x["recommendation_id"] for x in items],
                              ok=all(x["extraction_status"] == "VERIFIED" for x in items)))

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
        print("R", r["recommendation_id"], r["source_page"], "|", r["recommendation_grade"], "|", (r["clinical_question"] or "")[:90], "|", r["recommendation_text"][:260])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], len(c["text"]), c["extraction_status"])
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
