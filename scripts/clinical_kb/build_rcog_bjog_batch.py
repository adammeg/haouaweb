"""Build verified records for the RCOG Green-top Guidelines supplied as PDF by the project lead (04/12/2026).

Usage: python -P -E build_rcog_bjog_batch.py <batch_dir> <out_dir> [--dry] [--only 27a,48,...]

batch_dir = data/clinical_kb/sources/_rcog_bjog_batch (gtgNN.pdf + gtgNN.raw.txt = pdftotext -raw + gtgNN.lay.txt = -layout).
Three layouts:
- 'margin' (GTG 27a 2018, GTG 48 2016; BJOG e-pages reprint): text + grade read from the page geometry by
  parse_rcog_bjog.py (gtgNN.parsed.json, to run first); text verified in pdftotext -raw (independent extractor);
  grades compared page by page with the isolated grade letters of pdftotext.
- 'table' (GTG 43 2022, BJOG 2022;129:e95-e114): 'Recommendation | Evidence quality | Strength | Rationale' tables, read
  here with pdfplumber (header cells = shaded rectangles, table end = first horizontal rule below, one row per Strength
  entry). Evidence quality (SIGN levels 1++ to 4) and strength (A-D, GPP) are two distinct printed fields and are kept
  in evidence_level and recommendation_grade respectively. Rec text verified in pdftotext -raw.
- 'manuscript' (GTG 27b 2018, RCOG final manuscript with line numbers): paragraphs ending with an inline grade '[B]' /
  '[GPP]' read from pdftotext -raw (line numbers removed); verified in the pdfplumber text of the PDF.
Wiley download watermark (vertical text at x > 560 pt and the 'Downloaded from ...' lines of pdftotext) is removed and
never copied. Grade definitions are copied from each PDF (appendix). Executive summary copies are merged with the body
version (same grade, similar wording), as in build_rcog_gtg.py; the GTG 43 'Key recommendations' list (page 1) restates
the tables in a shorter form and is not extracted as separate records.
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
ACCESS = "2026-12-04"
LICENCE = ("© Royal College of Obstetricians and Gynaecologists (publication BJOG, John Wiley & Sons) ; PDF fourni par le responsable "
           "du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json).")
LANDING = "https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/"
G = {
    # 4th edition, superseded by the 5th edition (key 27a2026): not in the active base (05/12/2026); --only 27a to regenerate it
    "27a": dict(fmt="margin", skip=True, title="Placenta Praevia and Placenta Accreta: Diagnosis and Management (Green-top Guideline No. 27a)",
                date="2018-09", year="2018", doi="10.1111/1471-0528.15306",
                version="4e édition, septembre 2018 ; publiée dans BJOG (« BJOG 2018 », pages e1-e48 du volume 126 selon le pied de page)",
                pid="OB-50", rel=[], specialty="Obstétrique", superseded_by="RCOG-GTG27A-2026",
                ref="OB-50 « RCOG GTG 27a – Placenta Praevia and Placenta Accreta : Diagnosis and Management (2018) »"),
    # manuscript of GTG 27b, replaced on 05/12/2026 by the published BJOG version (key 27bbjog, same document id)
    "27b": dict(fmt="manuscript", skip=True, title="Vasa Praevia: Diagnosis and Management (Green-top Guideline No. 27b)",
                date="2018-05", year="2018", doi=None,
                version=("4e édition, mai 2018 ; manuscrit final RCOG à lignes numérotées (pied de page « © 2017 », marqueurs de mise en "
                         "page « [Heading n] »), antérieur à la mise en page BJOG"),
                pid="OB-50", rel=[], specialty="Obstétrique",
                ref="OB-50 « RCOG GTG 27b – Vasa Praevia : Diagnosis and Management (2018) »"),
    "27bbjog": dict(fmt="margin", doc_id="RCOG-GTG27B-2018", title="Vasa Praevia: Diagnosis and Management (Green-top Guideline No. 27b)",
                    date="2018-09", year="2018", doi="10.1111/1471-0528.15307",
                    version="4e édition, septembre 2018 ; version publiée dans BJOG (« BJOG 2018 ») ; remplace le manuscrit à lignes numérotées extrait le 04/12/2026",
                    pid="OB-50", rel=[], specialty="Obstétrique",
                    ref="OB-50 « RCOG GTG 27b – Vasa Praevia : Diagnosis and Management (2018) »"),
    "27a2026": dict(fmt="table", doc_id="RCOG-GTG27A-2026",
                    title="Placenta Praevia and Placenta Accreta Spectrum: Diagnosis and Management (Green-top Guideline No. 27a)",
                    date="2026-03", year="2026", doi="10.1111/1471-0528.70239",
                    version="5e édition (acceptée le 30/03/2026) ; BJOG 2026;133:e93–e128 ; remplace la 4e édition (2018)",
                    pid="OB-50", rel=[], specialty="Obstétrique", supersedes="RCOG-GTG27A-2018",
                    ref="OB-50 « RCOG GTG 27a – Placenta Praevia and Placenta Accreta : Diagnosis and Management (2018) » : 5e édition 2026"),
    "43": dict(fmt="table", title="Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43)",
               date="2022-06", year="2022", doi="10.1111/1471-0528.17206",
               version="3e édition, juin 2022 ; BJOG 2022;129:e95–e114 (publiée en ligne le 9 août 2022)",
               pid="OB-32", rel=["OB-39"], specialty="Obstétrique",
               ref="OB-32, OB-39 « RCOG GTG 43 – Intrahepatic Cholestasis of Pregnancy (2022) »"),
    "48": dict(fmt="margin", title="Management of Premenstrual Syndrome (Green-top Guideline No. 48)",
               date="2016-11", year="2016", doi="10.1111/1471-0528.14260",
               version="2e édition (2016) ; BJOG 2017;124:e73–e105",
               pid="GY-03", rel=[], specialty="Gynécologie",
               ref="GY-03 « RCOG GTG 48 – Management of Premenstrual Syndrome (2016) »"),
}
NAMES = {"OB-50": "Placenta praevia, placenta accreta spectrum (PAS), vasa praevia", "OB-32": "Hépatopathies de la grossesse",
         "OB-39": "Dermatoses de la grossesse", "GY-03": "Dysménorrhée, syndrome prémenstruel et TDPM"}
GRADE_FR = {"A": "Grade A (RCOG)", "B": "Grade B (RCOG)", "C": "Grade C (RCOG)", "D": "Grade D (RCOG)",
            "GPP": "Point de bonne pratique ✓ (RCOG, good practice point)"}
WM = re.compile(r"Downloaded from https://|onlinelibrary\.wiley\.com|Wiley Online Library")
TAG = re.compile(r"\[(New|Updated|Amended)\s+(\d{4})\]")
TAG_ANY = re.compile(r"\[(?:New|Updated|Amended)(?:\s+\d{4}\])?")


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


def drop_wm(text):
    return "\n".join(l for l in text.splitlines() if not WM.search(l))


# ---------------------------------------------------------------- grade definitions (copied from each PDF)
def conv_margin(pdf):
    """Appendix 'Grades of recommendation(s)': right column of a two-column box; letters A-D at the left of each definition."""
    for page in pdf.pages:
        ws = page.extract_words()
        hit = [w for i, w in enumerate(ws) if w["text"] == "Grades" and i + 2 < len(ws) and ws[i + 2]["text"].startswith("recommendation")]
        if not hit:
            continue
        h = hit[0]
        col = page.crop((h["x0"] - 4, h["bottom"] + 1, min(page.width, 560), page.height - 60))
        lines = (col.extract_text(x_tolerance=1) or "").splitlines()
        # the grade letter (tick = 'P' / Wingdings for the good practice point) is vertically centred on its definition and
        # comes out as its own line after the first line of that definition
        # GTG 48: the Wingdings tick is on the first line of the good-practice definition ('(cid:2) Recommended ...')
        inline = {i for i, l in enumerate(lines) if l.startswith("(cid:2) Recommended")}
        for i in inline:
            lines[i:i + 1] = ["(cid:2)", lines[i][len("(cid:2) "):]]
            lines.insert(i, lines.pop(i + 1))  # same order as the other layout: first definition line, then the mark
        marks = [i for i, l in enumerate(lines) if l.strip() in ("A", "B", "C", "D", "P", "(cid:2)")]
        if [lines[i].strip() for i in marks][:4] != ["A", "B", "C", "D"] or len(marks) != 5:
            return None
        conv = {}
        for n, i in enumerate(marks):
            end = marks[n + 1] - 1 if n + 1 < len(marks) else len(lines)
            body = [l for l in lines[i - 1:end] if l.strip() not in ("A", "B", "C", "D", "P", "(cid:2)")]
            if n == 3:
                body = body[:next((k for k, l in enumerate(body) if l.startswith("Good practice point")), len(body))]
            key = "ABCD"[n] if n < 4 else "GPP"
            conv[key] = re.sub(r"(\w)- (\w)", r"\1-\2", " ".join(clean(" ".join(body)).split()))
        return conv
    return None


def conv_table(raw):
    txt = " ".join(clean(drop_wm(raw)).split())
    txt = re.sub(r"(\w)-\s+(\w)", r"\1-\2", txt)
    i = txt.index("Grades of Recommendation")
    seg = txt[i:]
    conv = {}
    for g, body in re.findall(r"Grade of Recommendation: ([ABCD✓]) (.*?)(?= Good Practice Points| Grade of Recommendation:| e1\d\d \|)", seg):
        conv["GPP" if g == "✓" else g] = body.strip()
    if not conv:
        # 2026 layout: 'Grades of Recommendation A <def> B <def> C <def> D <def> Good Practice Points (GPP) GPP <def>.*'
        m = re.match(r"Grades of Recommendation A (.*?) B (A body of evidence.*?) C (A body of evidence.*?) D (Evidence level.*?) "
                     r"Good Practice Points \(GPP\) GPP (Recommended best practice.*?group)", seg)
        if m:
            conv = dict(zip(("A", "B", "C", "D", "GPP"), (x.strip() for x in m.groups())))
    return conv


def conv_manuscript(paras):
    # the heading is glued to the end of the evidence-level table paragraph; the letters A-D are printed in a separate
    # column and come out after 'Good Practice Points' (page 12 of the manuscript)
    i = next(k for k, p in enumerate(paras) if "Grades of Recommendation " in p)
    defs = [paras[i].split("Grades of Recommendation ", 1)[1]]
    for p in paras[i + 1:]:
        if p.startswith("Good Practice Points"):
            gpp = re.search(r"Recommended best practice.*?group", p).group(0)
            break
        defs.append(p)
    conv = dict(zip("ABCD", defs[:4]))
    conv["GPP"] = gpp
    return conv if len(defs) == 4 else None


# ---------------------------------------------------------------- 27b: manuscript paragraphs
def manuscript_paras(raw, with_pages=False):
    """paragraphs of the line-numbered manuscript (two consecutive line numbers = blank line) with the PDF page of their
    first line (pages = form feeds of pdftotext)"""
    paras, cur, nums, page, start = [], [], 0, 1, 1
    for l in raw.split(chr(10)):
        page += l.count(chr(12))
        s = l.replace(chr(12), "").strip()
        if re.match(r"^RCOG Green-top Guideline No\. 27b Page \d+ of \d+", s) or s == "[insert RCOG logo]":
            continue
        if re.fullmatch(r"\d{1,4}", s):
            nums += 1
            if nums >= 2 and cur:
                paras.append((" ".join(cur), start)); cur = []
            continue
        if not s:
            continue
        nums = 0
        if not cur:
            start = page
        cur.append(s)
    if cur:
        paras.append((" ".join(cur), start))
    out = [(re.sub(r"\s+", " ", clean(t)).strip(), pg) for t, pg in paras]
    return out if with_pages else [t for t, _ in out]


GRADE_END = re.compile(r"\s*\[(A|B|C|D|GPP)\]((?:\s*\[(?:New|Updated) \d{4}\])?)$")


def parse_manuscript(raw):
    out, sec, q = [], None, None
    for p, pg in manuscript_paras(raw, with_pages=True):
        h = re.match(r"^\[Heading (\d)\]\s*(.*)", p)
        if h:
            if h.group(1) == "1":
                sec, q = h.group(2), None
            else:
                q = h.group(2)
            continue
        m = GRADE_END.search(p)
        if not m:
            continue
        text = (p[:m.start()] + (" " + m.group(2).strip() if m.group(2).strip() else "")).strip()
        out.append({"grade": m.group(1), "pages": [pg], "section": sec, "question": q, "text": text})
    return out


# ---------------------------------------------------------------- 43: recommendation tables
def line_text(chars):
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
            if c["text"].isspace():  # explicit space characters of the PDF
                nxt = next((d for d in r[k + 1:] if not d["text"].isspace()), None)
                if (prev is not None and c["x0"] < prev["x1"] - 1) or (nxt is not None and nxt["x0"] < c["x1"] - 1):
                    continue  # stray space drawn under a glyph ('co-m orbidities', '19– 39', GTG 43 p. 6, checked on the render)
                if not t.endswith(" "):
                    t += " "
                prev = c
                continue
            if prev is not None and c["x0"] - prev["x1"] > 0.18 * c["size"] and not t.endswith(" "):
                t += " "
            t += c["text"]
            prev = c
        out.append(t.strip())
    return out


def join_lines(ls):
    # a line ending with a soft hyphen (U+00AD) or a slash continues the same word on the next line ('19–' + '39',
    # 'and/' + 'or'): join without a space
    t = ""
    for l in (l for l in ls if l):
        t += l if (not t or t.endswith(("­", "/"))) else " " + l
    t = clean(t)
    t = re.sub(r"(\w)- (\w)", r"\1-\2", t)
    return " ".join(t.split())


def parse_tables(pdf):
    recs = []
    for pno, page in enumerate(pdf.pages, 1):
        words = page.extract_words()
        seen = set()
        for h in [w for w in words if w["text"] == "Recommendation"]:
            side = h["x0"] < 300
            cells = sorted([r for r in page.rects if r["top"] < h["top"] < r["bottom"] and (r["x0"] < 300) == side], key=lambda r: r["x0"])
            if len(cells) != 4 or (side, round(cells[0]["top"])) in seen:
                continue
            seen.add((side, round(cells[0]["top"])))
            xs = [c["x0"] for c in cells] + [cells[3]["x1"]]
            hb = cells[0]["bottom"]
            hl = sorted(l["top"] for l in page.lines if l["top"] > hb + 1 and l["x0"] >= xs[0] - 2 and l["x1"] <= xs[4] + 2)
            bot = hl[0] if hl else page.height - 35
            chars = [c for c in page.chars if hb < c["top"] < bot and xs[0] - 1 <= (c["x0"] + c["x1"]) / 2 <= xs[4] + 1 and c["text"] != ""]
            col = lambda c: max(i for i in range(4) if (c["x0"] + c["x1"]) / 2 >= xs[i] - 1)
            st = [w for w in words if xs[2] <= (w["x0"] + w["x1"]) / 2 < xs[3] and hb < w["top"] < bot]
            assert st and all(w["text"] in ("A", "B", "C", "D", "GPP") for w in st), (pno, [w["text"] for w in st])
            starts = [hb] + [w["top"] - 4 for w in st[1:]] + [bot]
            for k, w in enumerate(st):
                cs = [c for c in chars if starts[k] <= c["top"] < starts[k + 1]]
                parts = [join_lines(line_text([c for c in cs if col(c) == i])) for i in range(4)]
                recs.append({"grade": w["text"], "pages": [pno], "text": parts[0], "evidence": parts[1], "rationale": parts[3],
                             "top": w["top"], "side": 0 if side else 1})
    return recs


def headings_43(pdf):
    """numbered headings '4.1 | How should ...' (MinionPro-Bold 12 pt, may wrap over two lines), in reading order
    (page, column, top)"""
    hs = []
    for pno, page in enumerate(pdf.pages, 1):
        for side in (0, 1):
            cs = [c for c in page.chars if c["x0"] < 560 and ((c["x0"] + c["x1"]) / 2 < 297.6) == (side == 0)
                  # 2022 layout: MinionPro 12 pt ; 2026 layout: STIXTwoText 9-10 pt
                  and ((c["fontname"].split("+")[-1] in ("MinionPro-Bold", "MinionPro-Regular") and round(c["size"]) == 12)
                       or (c["fontname"].split("+")[-1] in ("STIXTwoText-Bold", "STIXTwoText") and 8.5 <= c["size"] <= 10.5))]
            rows = []
            for c in sorted(cs, key=lambda c: (round(c["top"]), c["x0"])):
                if rows and abs(c["top"] - rows[-1][0]["top"]) <= 2.5:
                    rows[-1].append(c)
                else:
                    rows.append([c])
            cur = None
            for r in rows:
                if sum(c["fontname"].endswith("-Bold") for c in r) < 0.8 * len(r):  # the bar '|' is the only regular glyph
                    cur = None
                    continue
                t = line_text(r)[0]
                m = re.match(r"^(\d{1,2}(?:\.\d{1,2})?)\s*\|\s*(.*)", t)
                if m:
                    cur = [pno, side, r[0]["top"], m.group(1), m.group(2), r[0]["top"]]
                    hs.append(cur)
                elif cur and r[0]["top"] - cur[5] < 18 and cur[0] == pno:
                    cur[4] += " " + t; cur[5] = r[0]["top"]
                else:
                    cur = None
    return [(pg, sd, top, num, re.sub(r"(\w)- (\w)", lambda m: m.group(1) + "-" + m.group(2), " ".join(clean(t).split()))) for pg, sd, top, num, t, _ in hs]


# ---------------------------------------------------------------- build
all_recs, all_chunks, all_src, all_failed, report, checks, CHK = [], [], [], [], {}, {}, {}
SELECTED = {g: M for g, M in G.items() if (g in ONLY if ONLY else not M.get("skip"))}
for g, M in SELECTED.items():
    doc_id = M.get("doc_id") or f"RCOG-GTG{g.upper()}-{M['year']}"
    pdf_path = os.path.join(batch, f"gtg{g}.pdf")
    sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
    raw = open(os.path.join(batch, f"gtg{g}.raw.txt"), encoding="utf-8").read()
    pdf = pdfplumber.open(pdf_path)
    url = f"https://doi.org/{M['doi']}" if M["doi"] else LANDING
    if M["fmt"] == "margin":
        P = json.load(open(os.path.join(batch, f"gtg{g}.parsed.json"), encoding="utf-8"))
        R = P["recommendations"]
        for r in R:
            r["text"] = clean(r["text"])
            for k in ("section", "question"):
                r[k] = clean(r[k]) if r[k] else r[k]
        conv = conv_margin(pdf)
        NR = norm(TAG_ANY.sub("", drop_wm(raw)))
        chk = lambda t: norm(TAG_ANY.sub("", t)) in NR
        method = ("Texte et grade lus dans la géométrie du PDF (pdfplumber : texte en gras + grade imprimé dans la marge, coche = point de "
                  "bonne pratique vérifiée sur le rendu) ; texte retrouvé à l'identique dans l'extraction indépendante pdftotext")
        # grades: page by page against the grade letters of pdftotext (isolated, or glued at the end of a line)
        pc, rc = Counter(), Counter()
        for r in R:
            for p in r["pages"]:
                if r["grade"] != "GPP":
                    pc[(p, r["grade"])] += 1
        for i, pg in enumerate(raw.split("\f"), 1):
            for l in pg.splitlines():
                m = re.search(r"(?:^|[\].] )([ABCD])$", l.strip())
                if m:
                    rc[(i, m.group(1))] += 1
        checks[doc_id] = {"grade_letters_parsed_vs_pdftotext": {f"p{k[0]} {k[1]}": [pc.get(k, 0), rc.get(k, 0)]
                                                                for k in sorted(set(pc) | set(rc)) if pc.get(k, 0) != rc.get(k, 0)}}
    elif M["fmt"] == "manuscript":
        R = parse_manuscript(raw)
        paras = manuscript_paras(raw)
        conv = conv_manuscript(paras)
        plumb = "\n".join((p.extract_text() or "") for p in pdf.pages)
        plumb = "\n".join(re.sub(r"^\d{1,4}\s*", "", l) for l in plumb.splitlines())
        NR = norm(TAG_ANY.sub("", plumb))
        chk = lambda t: norm(TAG_ANY.sub("", t)) in NR
        method = ("Paragraphe terminé par le grade imprimé entre crochets (« [B] », « [GPP] ») dans le manuscrit à lignes numérotées "
                  "(pdftotext, numéros de ligne retirés) ; texte retrouvé à l'identique dans l'extraction indépendante pdfplumber")
    else:
        T = parse_tables(pdf)
        conv = conv_table(raw)
        hs = headings_43(pdf)
        NR = norm(drop_wm(raw))
        chk = lambda t: norm(t) in NR
        R = []
        for t in T:
            prev = [h for h in hs if (h[0], h[1], h[2]) < (t["pages"][0], t["side"], t["top"])]
            sec = next((h for h in reversed(prev) if "." not in h[3]), None)
            q = prev[-1] if prev else None
            R.append({**t, "section": f"{sec[3]} {sec[4]}" if sec else None,
                      "question": f"{q[3]} {q[4]}" if q and q is not sec else None})
        method = ("Tableau « Recommendation | Evidence quality | Strength | Rationale » lu dans la géométrie du PDF (pdfplumber : cellules "
                  "d'en-tête, une ligne par force imprimée) ; texte retrouvé à l'identique dans l'extraction indépendante pdftotext")
    # merge executive-summary copies with their body version (margin / manuscript layouts)
    merged, used = [], set()
    for i, r in enumerate(R):
        if i in used:
            continue
        twin = None
        if M["fmt"] != "table":
            for j in range(i + 1, len(R)):
                if j not in used and R[j]["grade"] == r["grade"] and (min(R[j]["pages"]) or 0) > (max(r["pages"]) or 0) and \
                        difflib.SequenceMatcher(None, TAG.sub("", r["text"]), TAG.sub("", R[j]["text"])).ratio() >= 0.80:
                    # 0.80: abbreviations expanded in the executive summary ('ART' / 'Assisted reproductive technology');
                    # every pairing below 0.85 is listed in the run output for review
                    twin = j
                    ratio = difflib.SequenceMatcher(None, TAG.sub("", r["text"]), TAG.sub("", R[j]["text"])).ratio()
                    if ratio < 0.85:
                        checks.setdefault(doc_id, {}).setdefault("summary_pairs_below_0.85", []).append([round(ratio, 3), r["text"], R[j]["text"]])
                    break
        if twin is None:
            merged.append({"body": r, "summary": None})
        else:
            used.add(twin)
            merged.append({"body": R[twin], "summary": r})
    merged.sort(key=lambda m: ((min(m["body"]["pages"]) or 0), m["body"].get("side", 0), m["body"].get("top", 0), R.index(m["body"])))
    recs, n_fail = [], 0
    for k, m in enumerate(merged, 1):
        b, s = m["body"], m["summary"]
        text = b["text"]
        ok, ok_s = chk(text), s is None or chk(s["text"])
        tags = TAG.findall((s or b)["text"]) or TAG.findall(text)
        pages = sorted({p for p in b["pages"] + (s["pages"] if s else []) if p})
        remark = None
        if s and norm(TAG.sub("", s["text"])) != norm(TAG.sub("", text)):
            remark = f"Formulation du résumé exécutif (p. {', '.join(map(str, s['pages']))}) : « {s['text']} »"
        if M["fmt"] == "table":
            remark = f"Justification imprimée dans le tableau (« Rationale for the recommendation ») : « {b['rationale']} »"
        status = "VERIFIED" if ok and ok_s and pages else "PARTIALLY_VERIFIED"
        n_fail += status != "VERIFIED"
        # the executive summary prints the clinical question right above each recommendation; in the body a table or a
        # figure caption may stand between them (GTG 48): prefer the question of the summary copy
        q = (s["question"] if s and s["question"] else b["question"]) or b["section"]
        if q and b["section"] and norm(q) in norm(b["section"]):
            q = b["section"]  # summary heading = body section title without its number
        elif q and b["section"] and q != b["section"] and b["section"] not in q:
            q = f"{b['section']} > {q}"
        ev = None
        if M["fmt"] == "table":
            ev = f"Evidence quality {b['evidence']} (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline)"
        recs.append({
            "recommendation_id": f"{doc_id}-R{k:03d}", "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
            "related_pathology_ids": M["rel"] or None, "specialty": M["specialty"], "source_society": "RCOG",
            "source_document_id": doc_id, "document_title": M["title"], "document_version": M["version"],
            "publication_date": M["date"],
            "recommendation_number": f"R{k:03d} (numéro d'ordre attribué à l'extraction ; les recommandations RCOG ne sont pas numérotées)",
            "guideline_part": b["section"], "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en",
            "document_remark": remark, "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None,
            "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None, "contraindications": None,
            "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": ev, "recommendation_grade": GRADE_FR[b["grade"]],
            "grade_definition": (conv or {}).get(b["grade"]),
            "version_tag": " ; ".join(f"{a} {y}" for a, y in tags) or M["year"],
            "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": url, "source_page": ", ".join(f"p. {p}" for p in pages),
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": status,
            "verification_method": (method + (" ; version du résumé exécutif rapprochée (même grade)" if s else "") + ".")
                                   if status == "VERIFIED" else "Texte non retrouvé à l'identique dans l'extraction de contrôle : à relire sur le PDF.",
            "licence_note": LICENCE})
    chunks, groups = [], []
    for r in recs:
        if groups and groups[-1][0] == r["clinical_question"]:
            groups[-1][1].append(r)
        else:
            groups.append((r["clinical_question"], [r]))
    short = f"RCOG GTG {g} ({M['year']})"
    ci = 0
    for q, items in groups:
        # keep chunks below ~3 700 characters: split a long group
        parts, cur, size = [], [], 0
        for r in items:
            ln = len(r["recommendation_text"]) + 60 + (len(r["evidence_level"] or "") if M["fmt"] == "table" else 0)
            if cur and size + ln > 3300:
                parts.append(cur); cur, size = [], 0
            cur.append(r); size += ln
        parts.append(cur)
        for part in parts:
            ci += 1
            lines_ = [f"{short} - {M['title'].split(' (')[0]} - {q or 'Recommandations'}."]
            for r in part:
                gr = r["recommendation_grade"].replace(" (RCOG)", "").replace(" (RCOG, good practice point)", "")
                lv = f" [{r['evidence_level'].split(' (')[0]}]" if r["evidence_level"] else ""
                lines_.append(f"- [{gr}]{lv} {r['recommendation_text']}")
            pages = sorted({int(x) for r in part for x in re.findall(r"\d+", r["source_page"])})
            chunks.append({"chunk_id": f"{doc_id}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines_),
                           "source_society": "RCOG", "source_document_id": doc_id, "document_title": M["title"],
                           "document_version": M["version"], "publication_date": M["date"], "source_url": url,
                           "source_page": ", ".join(f"p. {p}" for p in pages), "domain": M["specialty"], "specialty": M["specialty"],
                           "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
                           "recommendation_ids": [r["recommendation_id"] for r in part], "clinical_question": q, "language": "en+fr",
                           "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
    failed = [{"source_document_id": doc_id, "element": "Algorithmes cliniques, figures, tableaux d'information et annexes du guideline",
               "source_page": None, "status": "PARTIALLY_VERIFIED",
               "reason": "Seules les recommandations gradées sont extraites ; algorithmes, figures et annexes ne sont pas transcrits.",
               "source_url": url}]
    if conv:
        conv["note"] = ("Le grade RCOG est une force de recommandation fondée sur le niveau des études qui la soutiennent (niveaux 1++ à 4). "
                        + ("Dans cette édition, le niveau de preuve (« Evidence quality ») est imprimé à côté de chaque recommandation : "
                           "champ evidence_level." if M["fmt"] == "table" else
                           "Le niveau de preuve d'une recommandation donnée n'est pas imprimé avec elle (evidence_level = null)."))
    qc = ["Filigrane de téléchargement Wiley (texte vertical en marge, repris en lignes isolées par pdftotext) retiré, jamais recopié."
          if "Downloaded from" in raw or g == "48" else "Pas de filigrane de téléchargement dans ce PDF."]
    if M["fmt"] == "table":
        qc.append("La liste « Key recommendations » (p. 1) reformule les tableaux en plus court : non extraite en enregistrements distincts.")
    if M["fmt"] == "manuscript":
        qc.append("Manuscrit final RCOG (lignes numérotées), pas la mise en page BJOG : pagination = pages du PDF déposé.")
    src = {"source_document_id": doc_id, "source_society": "RCOG", "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": url, "landing_url": LANDING, "access_date": ACCESS, "sha256": sha,
           "pages_total": len(pdf.pages), "language": "en",
           "status": (f"REMPLACÉE par la 5e édition ({M['superseded_by']}, 2026) ; gardée pour mémoire" if M.get("superseded_by") else
                      "version fournie par le responsable du projet (statut en vigueur à confirmer sur rcog.org.uk)"),
           "superseded_by": M.get("superseded_by"),
           "supersedes": M.get("supersedes"), "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
           "strength_convention": conv, "pathology_ids": sorted({M["pid"], *M["rel"]}), "qc_notes": qc,
           "counts": {"recommendations": len(recs), "by_grade": dict(Counter(r["recommendation_grade"] for r in recs)),
                      "with_executive_summary_twin": sum(1 for m in merged if m["summary"]),
                      "executive_summary_wording_differs": sum(1 for r in recs if r["document_remark"] and M["fmt"] != "table"),
                      "not_verified": n_fail, "chunks": len(chunks)},
           "licence_note": LICENCE, "extraction_status": "VERIFIED" if n_fail == 0 and conv else "PARTIALLY_VERIFIED"}
    report[doc_id] = {**src["counts"], "convention": sorted(conv) if conv else None}
    # bind this document's reference text (chk reads the loop variable NR, which the next document replaces)
    CHK[doc_id] = lambda t, _nr=NR, _tab=(M["fmt"] == "table"): (norm(t) if _tab else norm(TAG_ANY.sub("", t))) in _nr
    all_recs += recs; all_chunks += chunks; all_src.append(src); all_failed += failed

# negative control: altered texts must be rejected by each document's verification
neg = {}
for s in all_src:
    rr = [r for r in all_recs if r["source_document_id"] == s["source_document_id"]]
    # probe: a recommendation with a number outside the [New 2018] tag (the tag is ignored by the comparison)
    probe = next((r for r in rr if re.search(r"\d", TAG.sub("", r["recommendation_text"]))), rr[0])["recommendation_text"]
    alts = [a for a in (probe.replace("should", "should not", 1),
                        re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), TAG.sub("", probe), count=1),
                        probe.replace("women", "men", 1)) if norm(TAG_ANY.sub("", a)) != norm(TAG_ANY.sub("", probe))]
    chk = CHK[s["source_document_id"]]
    neg[s["source_document_id"]] = (len(alts), chk(probe) and not any(chk(a) for a in alts))
for s in all_src:
    for k in ("A", "B", "C", "D", "GPP"):
        assert s["strength_convention"] and k in s["strength_convention"], (s["source_document_id"], k)
assert all(ok for _, ok in neg.values()), neg
assert all(v == 1 for v in Counter(r["recommendation_id"] for r in all_recs).values())
assert max(len(c["text"]) for c in all_chunks) < 3700, max(len(c["text"]) for c in all_chunks)
assert not any(WM.search(json.dumps(x, ensure_ascii=False)) for x in all_recs + all_chunks + all_src)
print(json.dumps(report, ensure_ascii=False, indent=1))
print(json.dumps(checks, ensure_ascii=False))
print("témoin négatif rejeté :", neg, "| total", len(all_recs), "recs", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:150])
if DRY:
    if "--show" in sys.argv:
        for r in all_recs:
            print(r["recommendation_id"], r["recommendation_grade"][:8], (r["evidence_level"] or "")[:20], r["source_page"], "|",
                  (r["clinical_question"] or "")[:60], "|", r["recommendation_text"])
        for s in all_src:
            print(s["source_document_id"], json.dumps(s["strength_convention"], ensure_ascii=False)[:900])
    sys.exit(0)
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
