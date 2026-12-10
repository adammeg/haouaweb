"""Build verified records for ACOG PB 213, ACOG/SMFM Obstetric Care Consensus No. 7, ACOG Committee Opinion 811 (summary)
and FIGO PAS consensus guidelines part 1 (prenatal diagnosis and screening), PDFs supplied by the project lead (04/12/2026).

Usage: python -P -E build_acog_figo_batch3.py <batch_dir> <out_dir> [--dry] [--show]

batch_dir = data/clinical_kb/sources/_acog_batch3: <key>.pdf and <key>.raw.txt (pdftotext -enc UTF-8 -raw).
The recommendation lists are read in the pdftotext text (single reading order for these pages); every text is then
verified in the pdfplumber text of the PDF (second, independent reader; alphanumeric normalisation).
- PB 213 'Summary of Recommendations': one triangle bullet ('<' in pdftotext) = one recommendation; level of the last
  heading 'The following recommendations are based on ... (Level X)'. ACOG prints Level A/B/C as the grade of the
  recommendation: recommendation_grade; evidence_level null (same rule as build_acog_pb.py).
- OCC 7 Table 1: 'Recommendation | Grade of Recommendation'; GRADE code printed with its wording ('1B Strong
  recommendation, moderate-quality evidence'): number = strength (recommendation_grade), letter = quality of evidence
  (evidence_level), both as printed (the source misprints 'Week recommendation' for 2C: kept verbatim).
- CO 811 summary 'Recommendations and Conclusions': bullets ('c' in pdftotext), not graded (grade null).
- FIGO PAS part 1, Table 3: recommendation | resource settings | 'quality of evidence and strength of recommendation'
  ('High and Strong'): quality -> evidence_level, strength -> recommendation_grade, setting -> population_concerned.
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-12-04"
LIC = "PDF fourni par le responsable du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json)."
FURN = re.compile(r"^(VOL\. \d+, NO\. \d+|e\d{1,3} (Practice Bulletin|Obstetric Care Consensus)|\d{3} VOL\. |© 20\d\d by|Copyright ª|and Gynecologists\. Published by|"
                  r"Unauthorized reproduction|\d{3}\s+\|\s+Jauniaux|Jauniaux ET AL\.)")
D = {
    "pb213": dict(doc_id="ACOG-PB-213-2019", society="ACOG", pid="GY-30", specialty="Gynécologie",
                  title="Female Sexual Dysfunction (Practice Bulletin No. 213)", date="2019-07",
                  version="ACOG Practice Bulletin No. 213 (remplace le PB 119, avril 2011) ; Obstet Gynecol 2019;134:e1–18 (publié en ligne le 25/06/2019)",
                  url="https://www.acog.org/clinical/clinical-guidance/practice-bulletin/articles/2019/07/female-sexual-dysfunction",
                  ref="GY-30 « ACOG PB 213 – Female Sexual Dysfunction (2019) »"),
    "occ7": dict(doc_id="ACOG-SMFM-OCC7-2018", society="ACOG/SMFM", pid="OB-50", specialty="Obstétrique",
                 title="Placenta Accreta Spectrum (Obstetric Care Consensus No. 7)", date="2018-12",
                 version="ACOG/SMFM Obstetric Care Consensus No. 7 (remplace le Committee Opinion 529, 2012) ; Obstet Gynecol 2018;132:e259–75",
                 url="https://www.acog.org/clinical/clinical-guidance/obstetric-care-consensus/articles/2018/12/placenta-accreta-spectrum",
                 ref="OB-50 « ACOG/SMFM – Obstetric Care Consensus No. 7 : Placenta Accreta Spectrum (2018) »"),
    "co811": dict(doc_id="ACOG-CO-811-2020", society="ACOG", pid="GY-09", specialty="Gynécologie",
                  title="The Initial Reproductive Health Visit (Committee Opinion No. 811, résumé)", date="2020-10",
                  version=("ACOG Committee Opinion No. 811, résumé imprimé (remplace le CO 598, 2014) ; Obstet Gynecol 2020;136:e70–80 "
                           "(texte complet publié en ligne le 24/09/2020) ; seul le résumé de 2 pages a été fourni"),
                  url="http://dx.doi.org/10.1097/AOG.0000000000004094",
                  ref=("GY-09 « ACOG CO 811 – Gynecologic Examination for Adolescents in the Pediatric and Obstetric–Gynecologic Office "
                       "Setting » : le PDF fourni porte le n° 811 mais le titre « The Initial Reproductive Health Visit » ; titre du référentiel à vérifier")),
    "figo_pas1": dict(doc_id="FIGO-PAS-DIAG-2018", society="FIGO", pid="OB-50", specialty="Obstétrique",
                      title="FIGO consensus guidelines on placenta accreta spectrum disorders: Prenatal diagnosis and screening",
                      date="2018-03", version="Int J Gynecol Obstet 2018;140:274–280 (partie 1 sur 3)",
                      url="https://doi.org/10.1002/ijgo.12408",
                      ref="OB-50 « FIGO – Guidelines on placenta accreta spectrum disorders (3 parties, 2018) » : partie 1 seulement"),
}
NAMES = {"GY-30": "Dysfonctions sexuelles féminines", "OB-50": "Placenta praevia, placenta accreta spectrum (PAS), vasa praevia",
         "GY-09": "Puberté précoce/retardée et gynécologie de l’enfant et de l’adolescente"}
KEEP = ("cognitive–", "low-", "moderate-to-", "short-", "long-", "pre-", "non-", "first-", "mid-", "high-", "follow-", "well-",
        "self-", "age-", "youth-", "trauma-", "gender-", "evidence-", "one-")


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


def join(lines, vocab):
    t = ""
    for l in lines:
        l = clean(l).strip()
        if not l:
            continue
        if re.search(r"[A-Za-z]-$", t) and re.match(r"[a-z]", l):
            a = re.search(r"([A-Za-z]+)-$", t).group(1)
            b = re.match(r"[a-z]+", l).group(0)
            if (a + "-" + b).lower() in vocab or any(t.lower().endswith(k) for k in KEEP):
                t += l
            else:
                t = t[:-1] + l
        elif t.endswith("–") and re.match(r"[a-z]", l):
            t += l  # 'obstetrician–' + 'gynecologist'
        elif t.endswith("-") and re.match(r"[A-Z0-9]", l):
            t += l  # 'genito–' / 'Wing-' + capital: compound, no space
        else:
            t += (" " if t else "") + l
    t = re.sub(r"\s+\)", ")", t)  # 'CO2\n)' (subscript on its own line in pdftotext)
    return " ".join(t.split())


def chars_text(page, x0, x1):
    """characters of a column read row by row with a 5 pt tolerance, so that a subscript ('CO2', 6.6 pt, 4.3 pt lower)
    stays on its line"""
    cs = sorted((c for c in page.chars if x0 <= (c["x0"] + c["x1"]) / 2 < x1), key=lambda c: c["top"])
    rows = []
    for c in cs:
        if rows and c["top"] - rows[-1][0]["top"] <= 5:
            rows[-1].append(c)
        else:
            rows.append([c])
    return "".join("".join(c["text"] for c in sorted(r, key=lambda c: c["x0"])) for r in rows)


def body_lines(raw):
    return [l for l in (clean(x).rstrip() for x in raw.splitlines()) if l.strip() and not FURN.search(l.strip())]


def parse_pb213(raw):
    L = body_lines(raw)
    i0 = next(i for i, l in enumerate(L) if l == "of Recommendations" and L[i - 1] == "Summary")
    i1 = next(i for i, l in enumerate(L) if i > i0 and l == "References")
    items, level, cur = [], None, None
    for l in L[i0 + 1:i1]:
        m = re.search(r"\(Level ([ABC])\):$", l)
        if l.startswith("The following recommendations"):
            cur = None
            continue
        if m:
            level = m.group(1)
            continue
        if l.startswith("< "):
            cur = {"level": level, "lines": [l[2:]]}
            items.append(cur)
        elif cur:
            cur["lines"].append(l)
    return [{"text": it["lines"], "grade": f"Level {it['level']}", "ev": None, "setting": None, "q": None} for it in items]


def parse_occ7(raw):
    L = body_lines(raw)
    i0 = next(i for i, l in enumerate(L) if l == "Recommendation Grade of Recommendation")
    i1 = next(i for i, l in enumerate(L) if i > i0 and l.startswith("Abbreviations:"))
    out, cur, q = [], [], None
    for l in L[i0 + 1:i1]:
        m = re.match(r"^([12])([ABC]) (Strong|Weak|Week) recommendation, (.+)$", l)
        if m:
            out.append({"text": cur, "grade": f"{m.group(1)} – {m.group(3)} recommendation (GRADE, imprimé « {l} »)",
                        "ev": f"{m.group(2)} – {m.group(4)} (GRADE)", "setting": None, "q": q})
            cur = []
        elif not cur and len(l) < 45 and not l.endswith("."):
            q = l  # row heading of Table 1 ('Diagnosis of Placenta Accreta Spectrum', 'Management')
        else:
            cur.append(l)
    return out


def parse_co811(raw):
    L = body_lines(raw)
    i0 = next(i for i, l in enumerate(L) if l == "Recommendations and Conclusions")
    i1 = next(i for i, l in enumerate(L) if i > i0 and l.startswith("Full-text document published online"))
    items, cur = [], None
    for l in L[i0 + 1:i1]:
        if l == "c":
            cur = []
            items.append(cur)
        elif cur is not None:
            cur.append(l)
    return [{"text": it, "grade": None, "ev": None, "setting": None, "q": None} for it in items]


def parse_figo(raw):
    L = body_lines(raw)
    i0 = next(i for i, l in enumerate(L) if l == "strength of recommendation")
    i1 = next(i for i, l in enumerate(L) if i > i0 and (l.startswith("REFERENCES") or re.match(r"^\d{3}\s+\|", l)))
    out, cur = [], []
    pat = re.compile(r"^(All|High-?income|Low-?income|Middle-?income|Low- and middle-income)\s+(High|Medium|Low|Very low) and (Strong|Weak)$")
    pending = ""
    for l in L[i0 + 1:i1]:
        test = (pending + l) if pending else l
        m = pat.match(test)
        if m:
            out.append({"text": cur, "grade": f"{m.group(3)} (FIGO)", "ev": f"{m.group(2)} (FIGO)",
                        "setting": f"Resource settings : {m.group(1)}", "q": None})
            cur, pending = [], ""
        elif l in ("High-", "Low-", "Middle-"):
            pending = l
        else:
            cur.append(l)
    return out


P_FUN = {"pb213": parse_pb213, "occ7": parse_occ7, "co811": parse_co811, "figo_pas1": parse_figo}
all_recs, all_chunks, all_src, all_failed, report, NEG = [], [], [], [], {}, {}
for key, M in D.items():
    pdf_path = os.path.join(batch, f"{key}.pdf")
    raw = open(os.path.join(batch, f"{key}.raw.txt"), encoding="utf-8").read()
    vocab = Counter(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)+", clean(raw)))
    pdf = pdfplumber.open(pdf_path)
    # page text read whole AND column by column (two-column pages: whole-page lines mix both columns)
    pages_txt = []
    for p in pdf.pages:
        x0, top, x1, bottom = p.bbox
        mid = (x0 + x1) / 2
        cols = [p.crop((x0, top, mid, bottom)).extract_text() or "", p.crop((mid, top, x1, bottom)).extract_text() or "",
                chars_text(p, x0, mid), chars_text(p, mid, x1)]
        rh = [w for w in p.extract_words() if w["text"] == "Resource"]
        if key == "figo_pas1" and rh:  # Table 3: the recommendation column alone (left of 'Resource settings')
            cols.append(chars_text(p, x0, rh[0]["x0"] - 3))
        pages_txt.append(norm(p.extract_text() or "") + "#" + "#".join(norm(c) for c in cols))
    PL = "".join(pages_txt)
    items = P_FUN[key](raw)
    recs, nfail = [], 0
    for k, it in enumerate(items, 1):
        text = join(it["text"], vocab)
        n = norm(text)
        ok = bool(n) and n in PL
        by_line = False
        if not ok and n and all(norm(l) in PL for l in it["text"] if norm(l)):
            # statement interrupted by a column or page change (running footer between its lines): each printed line is
            # found in the second reader
            ok = by_line = True
        page = next((i for i, t in enumerate(pages_txt, 1) if n[:60] in t), None)
        st = "VERIFIED" if ok and page else "PARTIALLY_VERIFIED"
        nfail += st != "VERIFIED"
        rid = f"{M['doc_id']}-R{k:02d}"
        recs.append({
            "recommendation_id": rid, "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "related_pathology_ids": None,
            "specialty": M["specialty"], "source_society": M["society"], "source_document_id": M["doc_id"],
            "document_title": M["title"], "document_version": M["version"], "publication_date": M["date"],
            "recommendation_number": f"R{k:02d} (numéro d'ordre attribué à l'extraction ; non numérotées dans le document)",
            "guideline_part": {"pb213": "Summary of Recommendations", "occ7": "Table 1. Recommendations Regarding Management of Placenta Accreta Spectrum",
                               "co811": "Recommendations and Conclusions", "figo_pas1": "Table 3. Recommendations for prenatal diagnosis and screening of PAS disorders"}[key],
            "clinical_question": it["q"], "recommendation_text": text, "recommendation_text_language": "en",
            "document_remark": None, "population_concerned": it["setting"], "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None,
            "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None, "contraindications": None,
            "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": it["ev"], "recommendation_grade": it["grade"],
            "grade_definition": None, "version_tag": M["date"][:4], "supersedes": None, "summary_of_findings_ref": None,
            "divergences": None, "source_url": M["url"], "source_page": f"p. {page} (PDF)" if page else None,
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": st,
            "verification_method": ("Texte lu dans pdftotext (liste ou tableau de recommandations) et retrouvé à l'identique dans "
                                    "l'extraction indépendante pdfplumber" + (" (ligne par ligne : énoncé coupé par un changement de colonne ou de page)" if by_line else "")
                                    + " ; cotation lue sur la même ligne ou le même intertitre.") if st == "VERIFIED"
                                   else "Texte non retrouvé à l'identique dans pdfplumber : à relire sur le PDF.",
            "licence_note": f"© {M['society']} ; {LIC}"})
    if key == "pb213":
        defs = {"A": "Recommendations are based on good and consistent scientific evidence.",
                "B": "Recommendations are based on limited or inconsistent scientific evidence.",
                "C": "Recommendations are based primarily on consensus and expert opinion."}
        assert all(norm(v) in PL for v in defs.values())
        for r in recs:
            r["grade_definition"] = f"Level {r['recommendation_grade'][-1]}—" + defs[r["recommendation_grade"][-1]]
        conv = {**{f"Level {k}": v for k, v in defs.items()},
                "note": "Niveau imprimé par l'ACOG comme grade de la recommandation ; aucun niveau de preuve distinct par recommandation."}
    elif key == "occ7":
        for r in recs:
            r["grade_definition"] = r["recommendation_grade"].split("imprimé « ")[1].rstrip("»)").strip()
        conv = {"note": ("Cotation GRADE imprimée dans la colonne « Grade of Recommendation » (chiffre = force, lettre = qualité des preuves), "
                         "avec son libellé ; « Week recommendation » (2C) est une coquille de la source, recopiée telle quelle.")}
    elif key == "co811":
        conv = {"note": "Recommandations et conclusions non gradées (Committee Opinion)."}
        for r in recs:
            r["document_remark"] = "Non gradé dans le document (Committee Opinion)."
    else:
        conv = {"note": ("Qualité des preuves (High/Medium) et force (Strong/Weak) imprimées ensemble dans la dernière colonne du "
                         "Tableau 3 ; leurs définitions ne sont pas imprimées dans cette partie 1.")}
    chunks = []
    groups = []
    for r in recs:
        if groups and groups[-1][0] == (r["clinical_question"], r["recommendation_grade"] if key == "pb213" else None):
            groups[-1][1].append(r)
        else:
            groups.append(((r["clinical_question"], r["recommendation_grade"] if key == "pb213" else None), [r]))
    for ci, ((q, lv), part) in enumerate(groups, 1):
        head = f"{M['society']} {M['date'][:4]} - {M['title']} - {q or recs[0]['guideline_part']}" + (f" ({lv})" if lv else "") + "."
        lines = [head]
        for r in part:
            g = " ; ".join(x.split(" (")[0] for x in (r["recommendation_grade"], r["evidence_level"]) if x) or "non gradé"
            st_ = f" [{r['population_concerned']}]" if r["population_concerned"] else ""
            lines.append(f"- [{g}]{st_} {r['recommendation_text']}")
        pages = sorted({r["source_page"] for r in part if r["source_page"]})
        chunks.append({"chunk_id": f"{M['doc_id']}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                       "source_society": M["society"], "source_document_id": M["doc_id"], "document_title": M["title"],
                       "document_version": M["version"], "publication_date": M["date"], "source_url": M["url"],
                       "source_page": ", ".join(pages), "domain": M["specialty"], "specialty": M["specialty"],
                       "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "recommendation_ids": [r["recommendation_id"] for r in part],
                       "clinical_question": q, "language": "en+fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
    # negative control
    t = recs[0]["recommendation_text"]
    alts = [x for x in (t.replace("should", "should not", 1), re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), t, count=1),
                        t.replace("women", "men", 1), t[:-12] + "pregnancy.") if norm(x) != norm(t)]
    NEG[M["doc_id"]] = (len(alts), norm(t) in PL and not any(norm(x) in PL for x in alts))
    src = {"source_document_id": M["doc_id"], "source_society": M["society"], "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": M["url"], "access_date": ACCESS,
           "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
           "status": "version fournie par le responsable du projet le 04/12/2026 (statut en vigueur à confirmer)",
           "supersedes": None, "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
           "strength_convention": conv, "pathology_ids": [M["pid"]],
           "counts": {"recommendations": len(recs), "by_grade": dict(Counter((r["recommendation_grade"] or "non gradé").split(" (")[0] for r in recs)),
                      "not_verified": nfail, "chunks": len(chunks)},
           "licence_note": f"© {M['society']} ; {LIC}", "extraction_status": "VERIFIED" if nfail == 0 else "PARTIALLY_VERIFIED"}
    report[M["doc_id"]] = src["counts"]
    all_recs += recs; all_chunks += chunks; all_src.append(src)
    all_failed.append({"source_document_id": M["doc_id"], "element": "Texte argumentaire, tableaux et figures hors liste de recommandations",
                       "source_page": None, "status": "PARTIALLY_VERIFIED",
                       "reason": "Seule la liste (ou le tableau) de recommandations est extraite.", "source_url": M["url"]})

assert all(v == 1 for v in Counter(r["recommendation_id"] for r in all_recs).values())
assert max(len(c["text"]) for c in all_chunks) < 3700
print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif :", NEG, "| total", len(all_recs), "recs", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:200])
if DRY:
    if "--show" in sys.argv:
        for r in all_recs:
            print(r["recommendation_id"], (r["recommendation_grade"] or "-")[:18], (r["evidence_level"] or "")[:16], r["source_page"], "|",
                  (r["clinical_question"] or "")[:30], "|", r["recommendation_text"])
    sys.exit(0)
assert all(v[1] for v in NEG.values()), NEG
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
