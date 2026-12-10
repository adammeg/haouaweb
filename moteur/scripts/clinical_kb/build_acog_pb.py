# -*- coding: utf-8 -*-
"""Build verified records for four ACOG Practice Bulletins (PB 189, 151, 220, 216), PDFs provided on 24/11/2026.

Usage: python -P -E build_acog_pb.py <batch_dir> <out_dir> [--dry] [--selftest]

Input (batch_dir): ob_18.pdf, ob_40.pdf, ob_43.pdf, ob_53.pdf and the pdftotext -enc UTF-8 -raw text of each
(<key>.raw.txt), used only as a second, independent reader. pdfplumber (user site-packages) reads the geometry,
hence -P -E instead of -I.

Rules:
- only the printed "Summary of Recommendations (and Conclusions)" is read, column by column;
- one printed triangle = one recommendation. The triangles are vector curves (PB 189, 151) or the glyph printed in
  the bullet font (PB 220, 216); they are never guessed from capitals or full stops;
- the level (A, B, C) is the one of the last printed heading "The following recommendations ... (Level X)". ACOG
  prints it as the grade of the recommendation: it goes to recommendation_grade, evidence_level stays null;
- text is never added, reworded or translated. Line-end hyphens are joined, except after the compounds listed in KEEP;
- every text must be found in the raw text of its page(s) with the same words in the same order, and every number must
  be identical; the number of triangles must equal the number of records;
- the watermark and the running headers are outside the cropped columns.
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

BATCH, OUT = sys.argv[1:3]
DRY, SELFTEST = "--dry" in sys.argv, "--selftest" in sys.argv
ACCESS = "2026-11-24"
LIC = ("© American College of Obstetricians and Gynecologists ; PDF fourni par le responsable du projet le 24/11/2026 ; "
       "licence détenue par le projet (clinical_review.json, 25/11/2026).")
CUR = ("réaffirmé {y} selon le guide de la bibliothèque de l'Université du Missouri (libraryguides.missouri.edu/ACOG, "
       "mis à jour le 09/11/2026) ; page ACOG non consultée")
N = {"OB-18": "Nausées et vomissements de la grossesse, hyperémèse gravidique",
     "OB-40": "Infection à cytomégalovirus (CMV)", "OB-41": "Toxoplasmose",
     "OB-42": "Varicelle, rubéole, parvovirus B19, rougeole", "OB-43": "Herpès génital et herpès néonatal",
     "OB-53": "Macrosomie, hydramnios et oligoamnios"}
DOCS = {
 "ob_18": dict(doc_id="ACOG-PB-189-2018", num="189", pid="OB-18", date="2018-01", reaff="2024", n=dict(A=3, B=2, C=4),
   title="Nausea and Vomiting of Pregnancy (Practice Bulletin No. 189)", doi="10.1097/AOG.0000000000002456",
   cite="Obstet Gynecol 2018;131:e15-e30 (remplace le PB 153)", cols=[(11, "L"), (11, "R")],
   missing=[("Table 1 (score PUQE modifié), Box 1 et Box 2, Figure 1 (algorithme thérapeutique)", "corps du texte")]),
 "ob_40": dict(doc_id="ACOG-PB-151-2015", num="151", pid="OB-40", date="2015-06", reaff="2024", n=dict(A=5, B=5, C=1),
   title="Cytomegalovirus, Parvovirus B19, Varicella Zoster, and Toxoplasmosis in Pregnancy (Practice Bulletin No. 151)",
   doi="10.1097/01.AOG.0000466430.19823.53", cite="Obstet Gynecol 2015;125:1510-25 (remplace le PB 20)",
   cols=[(9, "L"), (9, "R")],
   missing=[("Erratum signalé par le guide de l'Université du Missouri (« Correction ») : non retrouvé, non vérifié", "-"),
            ("Texte narratif (aucun tableau dans ce bulletin)", "corps du texte")]),
 "ob_43": dict(doc_id="ACOG-PB-220-2020", num="220", pid="OB-43", date="2020-05", reaff="2023", n=dict(B=4, C=4),
   title="Management of Genital Herpes in Pregnancy (Practice Bulletin No. 220)", doi="10.1097/AOG.0000000000003840",
   cite="Obstet Gynecol 2020;135:e193-e202", cols=[(5, "R"), (6, "L")], missing=[]),
 "ob_53": dict(doc_id="ACOG-PB-216-2020", num="216", pid="OB-53", date="2020-01", reaff="2023", n=dict(A=3, B=3, C=4),
   title="Macrosomia (Practice Bulletin No. 216)", doi="10.1097/AOG.0000000000003606",
   cite="Obstet Gynecol 2020;135:e18-e35", cols=[(10, "R"), (11, "L")],
   missing=[("Table 1 (percentiles de poids de naissance), Figures 1 et 2", "corps du texte")]),
}
LEVEL = {"A": "good and consistent scientific evidence", "B": "limited or inconsistent scientific evidence",
         "C": "consensus and expert opinion"}
KEEP = ("first-", "last-", "strength-", "type-", "laboratory-", "parvovirus-")
BOX = {"L": (38, 40, 272, 700), "R": (284, 40, 522, 700)}
CELLS = {
 "Primary or first-episode infection": ("400 mg orally, three times daily, for 7–10 days*", "1 g orally, twice daily, for 7–10 days*"),
 "Symptomatic recurrent episode": ("400 mg orally, three times daily, for 5 days or 800 mg orally, twice daily, for 5 days",
                                   "500 mg orally, twice daily, for 3 days or 1 g orally, daily, for 5 days"),
 "Daily suppression": ("400 mg orally, three times daily, from 36 weeks estimated gestational age until delivery",
                       "500 mg orally, twice daily, from 36 weeks estimated gestational age until delivery"),
 "Severe or disseminated disease": ("5–10 mg/kg, intravenously, every 8 hours for 2–7 days, then oral therapy for primary "
                                    "infection to complete 10 days", None)}
CAPTION = "Table 1. Recommended Doses of Antiviral Medications for Herpes in Pregnancy."
NOTE = "*Treatment may be extended if healing is incomplete after 10 days of therapy."


def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def join_lines(lines):
    t = ""
    for ln in lines:
        if t.endswith("-") and ln[:1].islower():
            t = (t if t.endswith(KEEP) else t[:-1]) + ln
        else:
            t = (t + " " + ln).strip()
    t = re.sub(r"\bB 6\b", "B6", t)
    t = t.replace("“ ", "“").replace(" ”", "”").replace("obstetrician – gynecologists", "obstetrician–gynecologists")
    return re.sub(r"\s+", " ", t).strip()


def column(page, side):
    """Lines (top, text) and triangle tops of one column."""
    x0, y0, x1, y1 = BOX[side]
    tops = [c["top"] for c in page.curves if x0 <= c["x0"] <= x0 + 14 and y0 <= c["top"] <= y1]
    glyph = [c for c in page.chars if c["text"] == "<" and c["fontname"].endswith("480274")]
    tops += [c["top"] for c in glyph if x0 <= c["x0"] <= x0 + 14 and y0 <= c["top"] <= y1]
    words = [w for w in page.filter(lambda o: not (o["object_type"] == "char" and o in glyph)).crop((x0, y0, x1, y1))
             .extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False) ]
    lines = []
    for w in sorted(words, key=lambda w: w["bottom"]):
        if lines and w["bottom"] - lines[-1][0] < 5:
            lines[-1][1].append(w)
        else:
            lines.append([w["bottom"], [w]])
    return ([(min(w["top"] for w in ws), " ".join(w["text"] for w in sorted(ws, key=lambda w: w["x0"]))) for _, ws in lines],
            sorted(tops))


def parse(D, pdf):
    items, level, started, buf, done, ntri = [], None, False, [], False, 0
    for pn, side in D["cols"]:
        lines, tris = column(pdf.pages[pn - 1], side)
        for top, text in lines:
            if done:
                break
            if not started:
                started = bool(re.match(r"Summary", text))
                continue
            if re.match(r"(References|Proposed Performance)", text):
                done = True
                break
            if buf or re.match(r"The following recommendation", text):
                buf.append(text)
                m = re.search(r"\(Level ([ABC])\)", " ".join(buf))
                if m:
                    level, buf = m.group(1), []
                continue
            if level is None:
                continue
            if any(abs(t - top) < 6 for t in tris):
                items.append(dict(level=level, lines=[], pages=[pn], col=(pn, side), seam=None)); ntri += 1
            if not items:
                raise SystemExit("texte avant la première puce : " + text)
            it = items[-1]
            if it["col"] != (pn, side):
                assert it["seam"] is None
                it["seam"], it["col"] = (it["lines"][-1], text), (pn, side)
            it["lines"].append(text)
            if pn not in items[-1]["pages"]:
                items[-1]["pages"].append(pn)
    for it in items:
        it["text"] = join_lines(it.pop("lines"))
    if not done:
        raise SystemExit("fin de la section non trouvée")
    return items, ntri


def raw_pages(key):
    return open(os.path.join(BATCH, key + ".raw.txt"), encoding="utf-8", errors="replace").read().split("\f")


def found(text, pages, raw, seam=None):
    """Independent control on pdftotext -raw. No cut is tolerated, except the printed column/page change: `seam` gives
    the last line before it and the first line after it, and the cut must fall exactly between these two lines."""
    n = norm(text)
    if seam is None:
        return any(n in norm(raw[p - 1]) for p in pages)
    a, b = norm(seam[0]), norm(seam[1])
    if n.count(a + b) != 1:
        return False
    cut = n.index(a + b) + len(a)
    return n[:cut] in norm(raw[pages[0] - 1]) and n[cut:] in norm(raw[pages[-1] - 1])


recs, chunks, srcs, fails = [], [], [], []
for key, D in DOCS.items():
    path = os.path.join(BATCH, key + ".pdf")
    raw, pdf = raw_pages(key), pdfplumber.open(path)
    items, ntri = parse(D, pdf)
    got = Counter(i["level"] for i in items)
    assert dict(got) == D["n"], (key, dict(got), D["n"])
    assert ntri == len(items)
    for it in items:
        assert found(it["text"], it["pages"], raw, it["seam"]), (key, it["text"])
        assert it["text"].endswith("."), (key, it["text"])
        assert not re.search(r"Downloaded|Copyright|lww|VOL\.", it["text"]), it["text"]
        if SELFTEST:      # negative controls: altered number/word, dropped word must be rejected
            alt = [it["text"].replace("not recommended", "recommended")] if "not recommended" in it["text"] else []
            alt += [re.sub(r"\d", lambda m: str((int(m.group()) + 1) % 10), it["text"], count=1)] if re.search(r"\d", it["text"]) else []
            w = it["text"].split(); alt += [" ".join(w[:len(w) // 2] + ["zqx"] + w[len(w) // 2:]), " ".join(w[:4] + w[6:])]
            for a in alt:
                assert not found(a, it["pages"], raw, it["seam"]), ("témoin négatif accepté", key, a)
    url = "https://doi.org/" + D["doi"]
    version = f"Practice Bulletin No. {D['num']}, {D['cite']}, doi:{D['doi']} ; réaffirmé {D['reaff']}"
    doc_recs = []
    for k, it in enumerate(items, 1):
        t = it["text"]
        pid = D["pid"]
        if key == "ob_40":
            pid = ("OB-40" if "CMV" in t else "OB-41" if "toxoplasmosis" in t else "OB-42")
        doc_recs.append({
            "recommendation_id": f"{D['doc_id']}-R{k:02d}", "pathology_id": pid, "pathology_name": N[pid],
            "related_pathology_ids": [], "specialty": "Obstétrique", "source_society": "ACOG",
            "source_document_id": D["doc_id"], "document_title": D["title"], "document_version": version,
            "publication_date": D["date"], "recommendation_number": D["num"],
            "guideline_part": f"Summary of Recommendations - Level {it['level']}", "clinical_question": D["title"],
            "recommendation_text": t, "recommendation_text_language": "en", "document_remark": None,
            "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None,
            "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None,
            "treatment_duration": None, "contraindications": None, "monitoring": None, "follow_up": None,
            "emergency_management": None, "pregnancy_postpartum_specifics": None, "evidence_level": None,
            "recommendation_grade": f"Level {it['level']} (ACOG) - {LEVEL[it['level']]}",
            "version_tag": None, "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": url, "source_page": "p. " + ", ".join(str(p) for p in it["pages"]) + " (PDF)", "source_excerpt": t,
            "extraction_status": "VERIFIED",
            "verification_method": ("Lecture géométrique (pdfplumber) : une puce imprimée = une recommandation ; énoncé retrouvé "
                                    "à l'identique dans le texte pdftotext -raw, second lecteur ; nombre de puces et niveaux "
                                    "relus sur le rendu des pages ; témoins négatifs rejetés. Aucune reformulation."),
            "licence_note": LIC})
    if key == "ob_40":       # cross-society divergence kept on both sides' wording
        for r in doc_recs:
            if r["pathology_id"] == "OB-40":
                r["divergences"] = ("Divergence : HAS 2025 (HAS-CMV-2025-R01) recommande un dépistage systématique national du CMV "
                                    "chez les femmes enceintes au statut sérologique négatif ou inconnu, avec réévaluation à trois ans ; "
                                    "l'ACOG (2015) ne recommande pas le dépistage sérologique de routine.")
    recs += doc_recs
    nk = 0
    for pid in sorted({r["pathology_id"] for r in doc_recs}):
        sel = [r for r in doc_recs if r["pathology_id"] == pid]
        body = [f"- {r['recommendation_id'].rsplit('-', 1)[1]} [{r['recommendation_grade']}] {r['recommendation_text']}" for r in sel]
        nk += 1
        chunks.append({"chunk_id": f"{D['doc_id']}-K{nk:02d}", "chunk_type": "recommendation_group",
            "text": f"ACOG — {D['title']} (recommandations citées telles que publiées).\n" + "\n".join(body),
            "source_society": "ACOG", "source_document_id": D["doc_id"], "document_title": D["title"], "document_version": version,
            "publication_date": D["date"], "source_url": url, "source_page": "; ".join(dict.fromkeys(r["source_page"] for r in sel)),
            "domain": "Obstétrique", "specialty": "Obstétrique", "pathology_id": pid, "pathology_name": N[pid],
            "recommendation_ids": [r["recommendation_id"] for r in sel], "clinical_question": D["title"], "language": "en",
            "extraction_status": "VERIFIED"})
    if key == "ob_43":       # Table 1: each row read left to right in the raw text of page 4
        pos, hay = 0, norm(raw[3])
        rows = []
        for piece in (CAPTION, *[x for lab, (a, v) in CELLS.items() for x in (lab, a, v) if x], NOTE):
            p = hay.find(norm(piece), pos)
            assert p >= 0, ("cellule absente", piece)
            pos = p + len(norm(piece))
        assert hay.find(norm(CELLS["Daily suppression"][0].replace("36", "35"))) < 0
        for lab, (a, v) in CELLS.items():
            rows.append(f"- {lab} | Acyclovir: {a} | Valacyclovir: {v or '(cellule vide dans le tableau)'}")
        nk += 1
        chunks.append({"chunk_id": f"{D['doc_id']}-T1", "chunk_type": "dosage_table",
            "text": f"ACOG — {D['title']}. {CAPTION}\n" + "\n".join(rows) + f"\n{NOTE}\nData from CDC 2015 STD treatment guidelines (source imprimée).",
            "source_society": "ACOG", "source_document_id": D["doc_id"], "document_title": D["title"], "document_version": version,
            "publication_date": D["date"], "source_url": url, "source_page": "p. 4 (PDF)", "domain": "Obstétrique",
            "specialty": "Obstétrique", "pathology_id": "OB-43", "pathology_name": N["OB-43"],
            "recommendation_ids": [r["recommendation_id"] for r in doc_recs if "suppressive" in r["recommendation_text"]],
            "clinical_question": CAPTION, "language": "en", "extraction_status": "VERIFIED"})
    for el, pg in D["missing"]:
        fails.append({"source_document_id": D["doc_id"], "element": el, "source_page": pg, "status": "PARTIALLY_VERIFIED",
                      "reason": "Non transcrit : seules les recommandations du résumé gradué sont extraites.", "source_url": url})
    srcs.append({"source_document_id": D["doc_id"], "source_society": "ACOG", "document_title": D["title"],
        "document_version": version, "publication_date": D["date"], "journal_publication": D["cite"], "source_url": url,
        "access_date": ACCESS, "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
        "language": "en", "status": CUR.format(y=D["reaff"]),
        "referential_annex_a_entry": "Document cité par le référentiel HawaeMD.",
        "strength_convention": {"note": "Level A/B/C : grade imprimé par l'ACOG ; aucun niveau de preuve distinct par recommandation."},
        "pathology_ids": sorted({r["pathology_id"] for r in doc_recs}), "licence_note": LIC,
        "counts": {"records": len(doc_recs), "chunks": nk, "rejected": 0}, "extraction_status": "VERIFIED"})
    print(key, D["doc_id"], dict(got), "chunks", nk)

assert all(v == 1 for v in Counter(r["recommendation_id"] for r in recs).values())
assert max(len(c["text"]) for c in chunks) < 3700
if DRY or SELFTEST:
    for r in recs:
        print(r["recommendation_id"], r["pathology_id"], r["recommendation_grade"][:7], r["source_page"], "|", r["recommendation_text"])
    print("total", len(recs), len(chunks), "SELFTEST OK" if SELFTEST else "")
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs} | {"ACOG-OB-18", "ACOG-OB-40", "ACOG-OB-43", "ACOG-OB-53"}
for fname, rows in (("recommendations.jsonl", recs), ("clinical_chunks.jsonl", chunks), ("source_documents.jsonl", srcs),
                    ("failed_extractions.jsonl", fails)):
    p = os.path.join(OUT, fname)
    keep = [l.rstrip("\n") for l in open(p, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids]
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("écrit", len(recs), len(chunks))
