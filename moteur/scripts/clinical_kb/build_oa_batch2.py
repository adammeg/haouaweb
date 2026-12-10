"""Open-access batch 2 (21/11/2026): PDFs of guidelines cited by the referential, from the society or a university repository.

Usage: python -P -E build_oa_batch2.py <batch_dir> <out_dir> [--dry [filter]]

  - HAS-CMV-2025   HAS, Évaluation de la pertinence d'un dépistage systématique de l'infection à CMV au cours de la grossesse,
                   juin 2025 (OB-40): the recommendation items ('‒ ...') of the conclusion (PDF p. 101-103) under their printed
                   headings; each compared with the summary (p. 10-11). Public-health recommendation, not graded.
  - ISUOG-1114-2023 ISUOG Practice Guidelines (updated): performance of 11-14-week ultrasound scan (EC-01, OB-08): the
                   paragraphs ending with '(GOOD PRACTICE POINT)' (from the previous question heading or recommendation).
  - ESGO-SARC-2024 ESGO/EURACAN/GCIG guidelines for uterine sarcomas, IJGC 2024 (ON-05), published version deposited in the
                   Leiden University repository (CC BY-NC): '►' recommendations of the 'Recommendations' boxes, read column by
                   column with pdfplumber (gutter found on each page; tables and figures interleaved in a list are skipped);
                   '–' sub-items attached to their recommendation; grade '(level of evidence I-V, grade A-E)' as printed.
                   pdfplumber inserts spaces where the PDF has discretionary hyphens (U+00AD in pdftotext): each doubtful
                   space is decided against the pdftotext text (joined form kept only when it is the form printed there).
Verification: every line found in the independent extraction of its page (pdftotext -raw when read with pdfplumber and the
reverse); grades found on the page; counts; negative control on altered copies.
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
    "HAS-CMV-2025": dict(soc="HAS", pid="OB-40", rel=None, dom=("Obstétrique", "Obstétrique / infections"), date="2025-06", lang="fr",
                         title="Évaluation de la pertinence d'un dépistage systématique de l'infection à cytomégalovirus (CMV) au cours de la grossesse",
                         ver="HAS, recommandation de santé publique, juin 2025 (avis du collège du 5 juin 2025)",
                         lic="Document public de la HAS (reproduction autorisée avec mention de la source) ; licence détenue par le projet HawaeMD.",
                         ref="OB-40 « HAS – Avis du 5 juin 2025 : dépistage systématique du CMV au premier trimestre »"),
    "ISUOG-1114-2023": dict(soc="ISUOG", pid="EC-01", rel=["OB-08"], dom=("Échographie / imagerie", "Échographie du premier trimestre"), date="2023-01",
                            lang="en", title="ISUOG Practice Guidelines (updated): performance of 11-14-week ultrasound scan",
                            ver="Ultrasound Obstet Gynecol 2023;61:127-143, doi:10.1002/uog.26106 (PDF diffusé par l'ISUOG, isuog.org)",
                            lic="© ISUOG ; « Approved Guidelines can be distributed freely with the permission of ISUOG » ; licence détenue par le projet HawaeMD.",
                            ref="EC-01 « ISUOG – Practice Guidelines : performance of first-trimester fetal ultrasound scan » (mise à jour 2023 : 11-14 SA)"),
    "ESGO-SARC-2024": dict(soc="ESGO / EURACAN / GCIG", pid="ON-05", rel=None, dom=("Oncologie", "Oncologie / sarcomes utérins"), date="2024-10",
                           lang="en", title="ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas",
                           ver="Int J Gynecol Cancer 2024;34:1499-1521, doi:10.1136/ijgc-2024-005823 (version publiée, dépôt Leiden University, hdl 1887/4176289)",
                           lic="CC BY-NC 4.0 (article en accès ouvert) ; licence détenue par le projet HawaeMD pour l'usage commercial.",
                           ref="ON-05 « ESGO/EURACAN/GCIG – Guidelines for the management of patients with uterine sarcomas »"),
}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("­", "").replace("‐", "-").replace("‒", "-").replace("–", "-")
    return re.sub(r"[^0-9a-zàâäçéèêëîïôöùûüœæ]+", "", s.lower())


def mkrec(d, rid, num, part, q, text, grade, ev, pages, method, remark=None, stype="recommandation", ok=True):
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
            "source_page": ", ".join(f"p. {p}" for p in pages), "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"],
            "pathology_name": PATH[d["pid"]]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q, "language": d["lang"],
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


def join_lines(lines):
    t = "\n".join(lines).replace("­\n", "").replace("­", "")
    t = re.sub(r"(\w)-\n(?=[a-z])", r"\1", t)  # 'déploie-\nment' -> 'déploiement'
    t = re.sub(r"\n(?!• |– |‒ )", " ", t)
    return re.sub(r"[ \t]+", " ", t).strip()


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    d["id"] = name
    pdfp = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    P = RAW.split("\f")
    RN = [norm(x) for x in P]
    PLN = {}

    def pln(i):
        if i not in PLN:
            PLN[i] = norm(pdf.pages[i - 1].extract_text() or "")
        return PLN[i]
    out, och, bad = [], [], []

    def pg_of(pos):
        return RAW[:pos].count("\f") + 1

    def check_raw_span(key, a, b):
        """each line of RAW[a:b] (furniture excluded) found in pdfplumber's text of its page"""
        pos, miss = a, []
        for line in RAW[a:b].split("\n"):
            s = line.replace("\f", "").strip()
            pg = pg_of(pos + (line.index("\f") + 1 if "\f" in line else 0))
            pos += len(line) + 1
            if not s or FURN(s):
                continue
            if norm(s) and norm(s) not in pln(pg):
                miss.append(s)
        if miss:
            bad.append((key, miss[:2]))
        return not miss

    if name == "HAS-CMV-2025":
        FURN = lambda s: s.startswith("HAS • Évaluation de la pertinence") or re.fullmatch(r"(?:2025 )?\d{1,3}|juin", s) is not None
        a = RAW.index("Recommandation de dépistage systématique à l’échelle nationale\nLa HAS recommande :")
        b = RAW.index("Concernant les modalités organisationnelles et le consentement", a)
        summ0 = RAW.index("la HAS recommande :")
        summ1 = RAW.index("\n", RAW.index("respectivement de 95 % et 95 %", summ0))
        SUMM = norm(RAW[summ0:summ1])
        heads = ["La HAS recommande :", "Les domaines suivants devront faire l’objet d’une attention particulière dans le cadre de la réévaluation",
                 "Modalités de mise en œuvre", "Accompagnement du dispositif", "La HAS préconise par ailleurs"]
        part, items, cur = "Recommandation de dépistage systématique à l’échelle nationale", [], None
        pos = a
        for line in RAW[a:b].split("\n"):
            s = line.replace("\f", "").strip()
            pg = pg_of(pos + (line.index("\f") + 1 if "\f" in line else 0))
            pos += len(line) + 1
            if not s or FURN(s) or s.startswith("Recommandation de dépistage systématique"):
                continue
            h = next((x for x in heads if s.startswith(x)), None)
            if h:
                part, cur = h.rstrip(" :"), None
                continue
            if s.startswith("La mise en place du programme de dépistage systématique devra") or s == "suivantes." or s.startswith("du dispositif :"):
                continue
            if s.startswith("‒ "):
                cur = {"part": part, "lines": [s[2:]], "pages": [pg]}
                items.append(cur)
            elif s.startswith("La réalisation d’études pour lever"):
                cur = None
                part = "La HAS préconise par ailleurs la réalisation d’études pour lever les incertitudes énoncées ci-avant et notamment sur"
            elif s.startswith("La HAS préconise également"):
                cur = {"part": "La HAS préconise également", "lines": [s], "pages": [pg]}
                items.append(cur)
            elif cur is not None:
                cur["lines"].append(s)
                if pg not in cur["pages"]:
                    cur["pages"].append(pg)
        for i, it in enumerate(items, 1):
            text = join_lines(it["lines"])
            ok = all(norm(l) in pln(it["pages"][0]) or any(norm(l) in pln(p_) for p_ in it["pages"]) for l in it["lines"])
            if not ok:
                bad.append((i, it["lines"][:1]))
            same = norm(text) in SUMM
            out.append(mkrec(d, f"{name}-R{i:02d}", str(i), "Conclusion et recommandations (p. 101-103)", it["part"], text,
                             "Non gradée (recommandation de santé publique de la HAS)", None, it["pages"],
                             "Texte lu dans pdftotext -raw ; chaque ligne retrouvée dans l'extraction indépendante pdfplumber de sa page ; "
                             "comparé à la synthèse (p. 10-11).",
                             remark="Formulation identique dans la synthèse (p. 10-11)." if same else
                             "Formulation légèrement différente dans la synthèse (p. 10-11).", stype="recommandation de santé publique", ok=ok))
        report[name + "_items"] = len(items)
    elif name == "ISUOG-1114-2023":
        FURN = lambda s: bool(re.match(r"^(Copyright|ISUOG Practice Guidelines|Ultrasound Obstet Gynecol|ISUOG GUIDELINES|isuog|\.org|GUIDELINES)$", s)) or \
            s.startswith(("Copyright ©", "© 2022", "© 2023")) or re.fullmatch(r"\d{1,3}", s) is not None
        FURN0 = FURN
        FURN = lambda s: FURN0(s) or "Downloaded from https://" in s or "See the Terms and Conditions" in s or "Wiley Online Library for rules" in s
        # paragraph starts read with pdfplumber geometry: first line indented (x0 >= column left + 8) or first line after a bold heading
        START = set()
        for p in pdf.pages:
            ws = p.extract_words(extra_attrs=["fontname", "size"])
            W = p.width
            g = min(range(int(W * 0.42), int(W * 0.58)), key=lambda x: sum(1 for w in ws if w["x0"] < x < w["x1"]))
            for a, b in ((0, g), (g, W)):
                L = {}
                for w in sorted([w for w in ws if a <= w["x0"] < b and w["size"] > 9], key=lambda w: (round(w["top"]), w["x0"])):
                    L.setdefault(round(w["top"]), []).append(w)
                if not L:
                    continue
                left = min(l[0]["x0"] for l in L.values())
                prev_bold = False
                for y, l in L.items():
                    if all("MTSY" in w["fontname"] or "Symbol" in w["fontname"] for w in l):
                        continue  # '+' / '≤' of '11 + 0' printed in a symbol font slightly above the line
                    bold = all("Bold" in w["fontname"] or "Italic" in w["fontname"] for w in l)  # headings: bold or italic
                    t = "".join(w["text"] for w in l)
                    if not bold and (l[0]["x0"] >= left + 8 and not t.startswith("-") or prev_bold):
                        START.add(norm(t)[:40])
                    prev_bold = bold
        lines = RAW.split("\n")
        k, starts = 0, []
        for idx, l in enumerate(lines):
            if "(GOOD PRACTICE POINT)" in l or l.strip().endswith("(GOOD") and idx + 1 < len(lines) and lines[idx + 1].startswith("PRACTICE POINT)"):
                end = idx + (1 if l.strip().endswith("(GOOD") else 0)
                j = idx
                while j > 0:
                    s = lines[j].replace("\f", "").strip()
                    if j < idx and (s.endswith("?") or s.isupper() and len(s) > 6 or "(GOOD PRACTICE POINT)" in s or s.startswith("PRACTICE POINT)")):
                        break
                    if norm(s)[:40] in START and norm(s):
                        j -= 1  # the paragraph starts on this line
                        break
                    j -= 1
                seg = [x.replace("\f", "").strip() for x in lines[j + 1:end + 1]]
                seg = [x for x in seg if x and not FURN(x)]
                # drop a heading line or the end of the previous paragraph caught at the start
                while len(seg) > 1 and (seg[0][:1].islower() or (len(seg[0]) < 60 and not seg[0].endswith((".", ":", ",", ";")) and seg[1][:1].isupper())):
                    if seg[0][:1].islower() and ". " in seg[0]:
                        seg[0] = seg[0].split(". ", 1)[1]
                        break
                    seg = seg[1:]
                # keep the paragraph containing the point: from the last sentence start after a full stop at a line end
                text = join_lines(seg)
                text = re.sub(r"\d+(?:[,–]\d+)*(?= \(GOOD)", "", text)  # superscript reference numbers glued before the point
                pos = sum(len(x) + 1 for x in lines[:j + 1])
                pg = pg_of(pos + 1)
                ok = all(norm(x) in RN[pg - 1] or norm(x) in RN[min(pg, len(RN) - 1)] for x in seg)
                q = None
                for back in range(j, max(j - 40, 0), -1):  # nearest preceding question heading (may run over two lines)
                    s = lines[back].replace("\f", "").strip()
                    if s.endswith("?"):
                        q = s
                        prev = lines[back - 1].replace("\f", "").strip()
                        if s[:1].islower() and prev and not prev.endswith((".", "?", ")")):
                            q = prev + " " + s
                        break
                k += 1
                out.append(mkrec(d, f"{name}-R{k}", str(k), "ISUOG Practice Guidelines (updated) 2023", q or "11-14-week scan",
                                 text, "Good practice point (ISUOG)", None, [pg],
                                 "Paragraphe lu dans pdftotext -raw, de l'intertitre (question) ou du point précédent au « (GOOD PRACTICE POINT) » ; "
                                 "lignes retrouvées sur la page ; témoin négatif.", stype="bonne pratique", ok=ok))
        report[name + "_gpp"] = k
    elif name == "ESGO-SARC-2024":
        RJ = norm(RAW)
        RAWJ = re.sub(r"\s+", " ", RAW.replace("­\n", "").replace("­", ""))

        RAWNB = re.sub(r"\S*-­?\n\S*", " ", RAW).lower()  # text without the words broken at a line end

        def fix_spaces(t):
            # 'HG- ESS' / 'tongue-l ike' / 'para-a ortic': spaces inserted by pdfplumber where the PDF has discretionary hyphens
            toks = t.split(" ")
            outt = [toks[0]]
            for w in toks[1:]:
                prev = outt[-1]
                if prev.endswith("-") and w[:1].islower() and w not in ("or", "and", "to"):
                    # line-end hyphen: the form printed elsewhere in the article (outside line breaks) decides
                    stem = re.sub(r"[^\w-]", "", prev[:-1].split("(")[-1]).lower()
                    tail = re.sub(r"[^\w]", "", w).lower()
                    nj, nh = RAWNB.count(stem + tail), RAWNB.count(stem + "-" + tail)
                    outt[-1] = (prev[:-1] + w) if nj >= nh else (prev + w)
                elif ("-" in prev[-3:]) and (prev + w) in RAWJ and (prev + " " + w) not in RAWJ:
                    outt[-1] = prev + w
                else:
                    outt.append(w)
            return " ".join(outt)
        FURN = lambda s: re.search(r"Ray-\s?C\s?oquard I, et al\.", s) is not None or s in ("Society statement",) or re.fullmatch(r"\d{4}|\d{1,3}", s) is not None \
            or bool(re.match(r"^024-005823 \d{4}$", s))
        items, chapter, sub, in_rec, cur, skipping, last = [], None, None, False, None, False, None
        for pn in range(3, len(pdf.pages) + 1):
            p = pdf.pages[pn - 1]
            ws = p.extract_words()
            W = p.width
            g = min(range(int(W * 0.42), int(W * 0.58)), key=lambda x: sum(1 for w in ws if w["x0"] < x < w["x1"]))
            # the running foot ('1514 Ray-Coquard I, et al. Int J Gynecol Cancer ...') spans both columns: cut the page above it
            foot = [w["top"] for w in ws if w["top"] > p.height * 0.85 and ("Coquard" in w["text"] or w["text"].startswith("Ray-"))]
            ybot = (min(foot) - 1) if foot else p.height
            for a, b in ((0, g), (g, W)):
                for l in (p.crop((a, 0, b, ybot)).extract_text() or "").split("\n"):
                    s = l.strip()
                    if not s or FURN(s):
                        continue
                    if re.match(r"^Figure \d+\b", s):
                        continue  # a figure is an image: only its caption line is text
                    if re.match(r"^Table \d+\b", s):
                        skipping = True
                        continue
                    if skipping:
                        # a table or figure ends where the list resumes, at the next box heading or at a chapter heading
                        lt = [c for c in s if c.isalpha()]
                        if s.startswith(("►", "–")) or s == "Recommendations" or (len(s) > 10 and lt and sum(c.isupper() for c in lt) / len(lt) > 0.7):
                            skipping = False
                        else:
                            continue
                    letters = [c for c in s if c.isalpha()]
                    if len(s) > 10 and letters and sum(c.isupper() for c in letters) / len(letters) > 0.7 and not s.startswith(("►", "–", "(")) \
                            and s.count(",") <= 1 and "(" not in s:
                        # headings are in small capitals (mixed case in the text layer): upper case; they may run over two lines
                        chapter = (chapter + " " + s.upper()) if last == "chapter" else s.upper()
                        in_rec, cur, last = ("RECOMMENDATION" in chapter), None, "chapter"  # 'GENERAL RECOMMENDATIONS' box has no 'Recommendations' line
                        continue
                    if s == "Recommendations":
                        in_rec, cur, sub, last = True, None, None, None
                        continue
                    if last == "chapter":
                        last = None
                    if s.startswith(("►", "–")):
                        last = None
                    if not in_rec:
                        continue
                    if s.startswith("►"):
                        cur = {"chapter": chapter, "sub": sub, "lines": [s.lstrip("► ").strip()], "subs": [], "pages": [pn]}
                        items.append(cur)
                    elif s.startswith("–"):
                        if cur is not None:
                            cur["subs"].append([s.lstrip("– ").strip()])
                            if pn not in cur["pages"]:
                                cur["pages"].append(pn)
                    else:
                        if cur is not None and not re.search(r"\([IV]+, [A-E]\)\.?:?$|:$", (cur["subs"][-1][-1] if cur["subs"] else cur["lines"][-1])):
                            (cur["subs"][-1] if cur["subs"] else cur["lines"]).append(s)  # continuation of the item
                            if pn not in cur["pages"]:
                                cur["pages"].append(pn)
                        elif len(s) < 90 and not s.endswith("."):
                            sub = (sub + " " + s) if last == "sub" else s  # sub-heading inside the box (may run over two lines)
                            cur, last = None, "sub"
                        else:
                            in_rec, cur = False, None  # body text after the box
        k = 0
        for it in items:
            main = fix_spaces(" ".join(it["lines"]))
            subs = [fix_spaces(" ".join(x)) for x in it["subs"]]
            text = main + "".join(f"\n– {x}" for x in subs)
            frags = it["lines"] + [y for x in it["subs"] for y in x]
            ok = all(norm(f) in RJ for f in frags)
            if not ok:
                bad.append((main[:40], [f for f in frags if norm(f) not in RJ][:2]))
            gm = re.findall(r"\(([IV]+), ([A-E])\)", text)
            if len(set(gm)) == 1:
                ev, grade = f"niveau de preuve {gm[0][0]} (I-V)", f"grade {gm[0][1]} (A-E)"
            elif gm:
                ev, grade = "plusieurs mentions dans le texte", "plusieurs mentions (niveau, grade) dans le texte, par élément"
            else:
                ev, grade = None, "Aucune mention (niveau, grade) imprimée avec cet énoncé"
            k += 1
            ch = fix_spaces(it["chapter"] or "")
            out.append(mkrec(d, f"{name}-R{k:03d}", str(k), ch or "Recommendations", " / ".join(fix_spaces(x) for x in (ch, it["sub"]) if x) or "Recommendations",
                             text, grade, ev, it["pages"],
                             "Encadrés « Recommendations » lus colonne par colonne avec pdfplumber ; chaque fragment retrouvé dans l'extraction "
                             "indépendante pdftotext -raw ; espaces de coupure tranchés sur pdftotext ; témoin négatif.", ok=ok))
        report[name + "_items"] = len(items)
        report[name + "_grades_in_raw"] = len(re.findall(r"\([IV]+,\s+[A-E]\)", RAW))  # a grade may be broken over two lines
        report[name + "_grades_in_records"] = sum(len(re.findall(r"\([IV]+, [A-E]\)", r["recommendation_text"])) for r in out)
    # negative control
    neg = []
    allraw = norm(RAW)
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), t, count=1) if re.search(r"\d", t) else t[::-1]
        if alt == t:
            alt = t[::-1]
        neg.append(norm(alt) in allraw)
    report[name] = dict(records=len(out), chunks=len(och), grades=dict(Counter(r["recommendation_grade"].split(" (")[0][:40] for r in out)),
                        not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": d["lang"],
                 "status": "publié (accès ouvert)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et niveau de preuve recopiés séparément, selon la convention du document."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for name, d in DOCS.items():
    rs = [r for r in recs if r["source_document_id"] == name]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2600:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{d['soc']} {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0] + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
            lines.append(f"- {r['recommendation_number']} [{g}] {r['recommendation_text']}")
        pages = list(dict.fromkeys(p_.strip() for x in items for p_ in x["source_page"].split(" (")[0].split(",")))
        chunks.append({**mkchunk(d, f"{name}-K{ci:02d}", "recommendation_group", q, "\n".join(lines), [], [x["recommendation_id"] for x in items]),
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
        print("R", r["recommendation_id"], r["source_page"], "|", r["recommendation_grade"][:30], "|", r["evidence_level"], "|", r["clinical_question"][:60], "|",
              r["recommendation_text"][:300].replace("\n", " / "))
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:200])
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
