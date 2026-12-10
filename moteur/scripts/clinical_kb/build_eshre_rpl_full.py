"""ESHRE Recurrent Pregnancy Loss guideline, update 2022 (full web version, eshre.eu, January 2023 v2), from the
'List of all recommendations' table (PDF pages 8-16), parsed by parse_eshre_rpl_full.py. Batch of 20/11/2026.

Usage: python -I build_eshre_rpl_full.py <rpl_full_dir> <hro_xml> <out_dir> [--dry]

One record per numbered row (77 recommendations; the row printed '10' (italic) under chapter 10 repeats recommendation 10
and is kept with its own id) and per 'Conclusion' row (3, no grade). Strength (Strong / Conditional / GPP) and quality of
evidence are kept in separate fields. Quality: the PDF prints ⊕ (SymbolMT) and an empty box (Wingdings 2 glyph, rendered
as a small square); transcribed ⊕ / ○, the count is the printed one. Justification and Remarks (UPDATED/New 2022,
SOF table) go to document_remark; for the 12 rows updated or added in 2022 the 2017 wording is taken from the HRO paper
(Hum Reprod Open 2023, hoad002) and the HRO text, strength and ⊕ count are compared with the PDF row.
Verification: every cell line of the recommendation text found in the independent pdftotext -raw text of its page;
strength word found on the page; negative control (altered texts rejected).
"""
import hashlib, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET

rdir, hro_xml, out_dir = sys.argv[1:4]
DRY = "--dry" in sys.argv
DOC_ID = "ESHRE-RPL-2022"
TITLE = "Recurrent Pregnancy Loss - Guideline of the European Society of Human Reproduction and Embryology (update 2022)"
VERSION = "Update 2022, version web finale janvier 2023 v2 (fichier ESHRE-RPL-Guideline-_-Update-2022_-Final-Version-January-2023_v2.pdf)"
URL = open(os.path.join(rdir, "urls.txt"), encoding="utf-8").read().split()[1]
PDF = os.path.join(rdir, "ESHRE-RPL-2022-full.pdf")
LICENCE = "© ESHRE 2022 (document du site eshre.eu) ; licence détenue par le projet HawaeMD."
CHAPTERS = {"1": "Risk factors for RPL", "2": "Health behaviour modifications", "3": "Medical and family history", "4": "Screening for genetic factors",
            "5": "Thrombophilia screening", "6": "Immunological screening", "7": "Metabolic and endocrinologic factors", "8": "Anatomical investigations",
            "9": "Male factors", "10": "Assessing prognosis of a couple with RPL", "11": "Treatment for RPL with genetic background",
            "12": "Treatment for RPL and Thrombophilia", "13": "Treatment for RPL with immunological background",
            "14": "Treatment of RPL with metabolic or endocrinologic abnormalities", "15": "Treatment for uterine abnormalities in RPL",
            "16": "Treatment for RPL with Male factor", "17": "Treatment for unexplained RPL", "18": "Non-conventional treatments for RPL"}
GR = {"Strong": "forte", "Conditional": "conditionnelle", "GPP": "GPP (good practice point, sans gradation)", "/": "Conclusion (énoncé du groupe, sans gradation)"}
CONV = ("Force (Strong / Conditional / GPP) et qualité des preuves (GRADE, ⊕ sur 4) recopiées séparément depuis la liste de toutes les "
        "recommandations ; cases vides imprimées en glyphe Wingdings 2 (petit carré), transcrites ○.")


def words(s):
    return re.findall(r"[0-9a-z]+", unicodedata.normalize("NFKC", s).lower())


def sim(a, b):
    A, B = set(words(a)), set(words(b))
    return len(A & B) / max(1, len(A | B))


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("◯", "○")
    return re.sub(r"[^0-9a-z⊕○]+", "", s.lower())


P = json.load(open(os.path.join(rdir, "rpl_list.parsed.json"), encoding="utf-8"))
rows = P["rows"]
RAW = open(os.path.join(rdir, "rpl_raw.txt"), encoding="utf-8").read().split("\f")

# HRO 2022 paper: 2017 vs 2022 columns
raw = open(hro_xml, encoding="utf-8").read()
if "<!ENTITY" in raw:
    raise SystemExit("ENTITY refusé")
root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", raw))
T = lambda e: e.tag.split("}")[-1]
hro = []
for tw in [e for e in root.iter() if T(e) == "table-wrap"]:
    for tr in [e for e in tw.iter() if T(e) == "tr"][1:]:
        old, new = [" ".join("".join(c.itertext()).split()) for c in tr if T(c) in ("td", "th")]
        m = re.search(r"\s*\((Strong|Conditional|GPP)(?:;\s*([⊕○]{4}))?\)\.?$", new)
        hro.append(dict(old=old, text=new[:m.start()].strip(), strength=m.group(1), qual=m.group(2)))

recs, bad, cross, k_c = [], [], [], 0
for r in rows:
    nr, chap = r["nr"], r["chapter"]
    if nr:
        rid = f"{DOC_ID}-R{nr}" + (f"-CH{chap}" if nr == "10" and chap == "10" else "")
        num = f"n° {nr}" + (" (répétition de la recommandation 10 au chapitre 10, numéro en italique dans la source)" if nr == "10" and chap == "10" else "")
    else:
        k_c += 1
        rid, num = f"{DOC_ID}-C{k_c}", f"Conclusion {k_c} (sans numéro)"
    q = "⊕" * r["quality_plus"] + "○" * r["quality_empty"]
    if r["strength"] in ("Strong", "Conditional") and r["quality_plus"] + r["quality_empty"] != 4:
        raise SystemExit(f"{rid}: qualité illisible {q!r}")
    # verification: each cell line piece on its own page
    miss = [ln["text"] for ln in r["text_lines"] if norm(ln["text"]) not in norm(RAW[ln["page"] - 1])]
    if r["strength"] and r["strength"] != "/" and r["strength"] not in RAW[r["page"] - 1]:
        miss.append("force:" + r["strength"])
    if miss:
        bad.append((rid, miss))
    h = [x for x in hro if norm(x["text"]) == norm(r["text"])]
    exact = bool(h)
    if not h and ("UPDATED" in r["remarks"].upper() or r["remarks"].upper().startswith("NEW")):
        h = [x for x in hro if sim(x["text"], r["text"]) >= 0.75]
    remark = []
    if r["justification"] and r["justification"] != "/":
        remark.append("Justification (liste des recommandations) : " + r["justification"])
    if r["remarks"]:
        remark.append("Remarque de la source : " + r["remarks"])
    if h:
        x = h[0]
        cross.append((rid, x["strength"] == r["strength"], (x["qual"] or "") == (q if r["strength"] != "GPP" else ""), exact))
        if not exact:
            remark.append("Formulation de l'article HRO 2023 légèrement différente : « " + x["text"] + " ».")
        remark.append("Recommandation nouvelle en 2022." if x["old"] == "None" else "Formulation 2017 (article HRO 2023, tableau de comparaison) : " + x["old"])
    upd = "UPDATED" in r["remarks"].upper()
    new = r["remarks"].upper().startswith("NEW")
    sec = r["section"].capitalize().replace(" rpl", " RPL") if r["section"] else None
    cq = " - ".join(x for x in [sec, CHAPTERS.get(chap)] if x)
    recs.append({"recommendation_id": rid, "pathology_id": "OB-15", "pathology_name": "Fausses couches à répétition", "related_pathology_ids": None,
                 "specialty": "Obstétrique / début de grossesse", "source_society": "ESHRE", "source_document_id": DOC_ID, "document_title": TITLE,
                 "document_version": VERSION, "publication_date": "2022-11",
                 "recommendation_number": num + (f" (chapitre {chap})" if chap and not (nr == "10" and chap == "10") else ""),
                 "guideline_part": r["section"], "clinical_question": cq or None, "recommendation_text": r["text"], "recommendation_text_language": "en",
                 "statement_type": "conclusion" if r["strength"] == "/" else "good practice point" if r["strength"] == "GPP" else "recommandation",
                 "document_remark": " ".join(remark) or None,
                 **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                      "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                      "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                      "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences")},
                 "evidence_level": f"{q} (qualité des preuves GRADE, {r['quality_plus']} ⊕ sur 4)" if q else None,
                 "recommendation_grade": GR[r["strength"]],
                 "version_tag": "2022 (nouvelle recommandation)" if new else "2022 (mise à jour)" if upd else "2017, reconduite dans la mise à jour 2022",
                 "source_url": URL,
                 "source_page": ", ".join(f"p. {p} (page imprimée [{p - 1}])" for p in range(r["page"], r["page_last"] + 1)) + " - liste de toutes les recommandations",
                 "source_excerpt": " ".join(r["text"].split()[:25]) + " ...", "extraction_status": "VERIFIED" if not miss else "PARTIALLY_VERIFIED",
                 "verification_method": ("Tableau réglé « List of all recommendations », cellules lues par géométrie (pdfplumber) ; chaque ligne de cellule "
                                         "retrouvée dans l'extraction indépendante pdftotext -raw de sa page ; " + CONV),
                 "licence_note": LICENCE})

# grouping chunks per chapter, with justifications
chunks, groups = [], []
for r, src in zip(recs, rows):
    key = r["clinical_question"] or "Recurrent pregnancy loss"
    if groups and groups[-1][0] == key and sum(len(x[0]["recommendation_text"]) + len(x[1]["justification"]) for x in groups[-1][1]) < 2600:
        groups[-1][1].append((r, src))
    else:
        groups.append((key, [(r, src)]))
for ci, (q, items) in enumerate(groups, 1):
    lines = [f"ESHRE 2022 - Recurrent Pregnancy Loss (guideline complète) - {q}."]
    seen_j = set()
    for r, s_ in items:
        g = r["recommendation_grade"].split(" (")[0] + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
        lines.append(f"- {r['recommendation_number'].split(' (')[0]} [{g}] {r['recommendation_text']}")
        if s_["justification"] and s_["justification"] not in seen_j:
            seen_j.add(s_["justification"])
            lines.append(f"  Justification : {s_['justification']}")
    chunks.append({"chunk_id": f"{DOC_ID}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines), "source_society": "ESHRE",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2022-11", "source_url": URL,
                   "source_page": ", ".join(sorted({x[0]["source_page"].split(" - ")[0] for x in items})), "domain": "Obstétrique",
                   "specialty": "Obstétrique / début de grossesse", "pathology_id": "OB-15", "pathology_name": "Fausses couches à répétition",
                   "recommendation_ids": [x[0]["recommendation_id"] for x in items], "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"})

# negative control
pages_txt = {p: norm(RAW[p - 1]) for p in P["pages"]}
negs = []
for r in rows:
    for ln in r["text_lines"]:
        t = ln["text"]
        alt = re.sub(r"\b(\d+)\b", lambda m: str(int(m.group(1)) + 1), t, count=1) if re.search(r"\d", t) else t.replace(" not ", " ", 1)
        if alt != t:
            negs.append(norm(alt) in pages_txt[ln["page"]])
neg_ok = not any(negs)
nums = sorted(int(r["nr"]) for r in rows if r["nr"])
print("lignes", len(recs), "| numérotées", len(nums), "| manquants", sorted(set(range(1, 78)) - set(nums)), "| conclusions", k_c)
print("non vérifiées", bad)
print("témoin négatif : altérations testées", len(negs), "rejetées", not any(negs))
print("contrôle croisé HRO (12 attendues) :", len(cross), "| force identique", sum(c[1] for c in cross), "| ⊕ identiques", sum(c[2] for c in cross),
      "| texte identique", sum(c[3] for c in cross), [c for c in cross if not (c[1] and c[2])])
print("lignes marquées UPDATED/New :", [(r["nr"], r["chapter"], r["remarks"][:14]) for r in rows if "UPDATED" in r["remarks"].upper() or r["remarks"].upper().startswith("NEW")])
for rr, src_ in zip(recs, rows):
    if "légèrement différente" in (rr["document_remark"] or ""):
        print("  ", rr["recommendation_id"], "| PDF :", src_["text"], "|| HRO :", rr["document_remark"].split("« ")[1].split(" »")[0])
from collections import Counter
print(Counter(r["recommendation_grade"].split(" (")[0] for r in recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
if DRY:
    for r in recs[:3] + recs[40:42]:
        print(json.dumps({k: r[k] for k in ("recommendation_id", "recommendation_number", "clinical_question", "recommendation_grade", "evidence_level",
                                             "version_tag", "source_page", "document_remark", "recommendation_text")}, ensure_ascii=False)[:900])
    sys.exit(0)
src = {"source_document_id": DOC_ID, "source_society": "ESHRE", "document_title": TITLE, "document_version": VERSION, "publication_date": "2022-11",
       "source_url": URL, "access_date": "2026-11-20", "sha256": hashlib.sha256(open(PDF, "rb").read()).hexdigest(), "sha256_of": "PDF eshre.eu",
       "pages_total": None, "language": "en", "status": "en vigueur (site ESHRE)",
       "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-15 « ESHRE – Guideline Recurrent Pregnancy Loss (update 2022) »",
       "strength_convention": {"note": CONV}, "pathology_ids": ["OB-15"], "licence_note": LICENCE,
       "counts": {"rows": len(recs), "numbered": len(nums), "conclusions": k_c, "chunks": len(chunks), "pieces_not_found": len(bad),
                  "hro_cross_check": f"{len(cross)}/12"},
       "scope_note": "Liste de toutes les recommandations (p. 8-16 du PDF) ; le texte des chapitres (justifications détaillées) n'est pas intégré.",
       "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"}


def upsert(fname, rows_):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for x in rows_:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
