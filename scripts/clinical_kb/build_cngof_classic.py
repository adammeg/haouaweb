"""Build verified records for the classic CNGOF RPC short texts of batch 2 (19/11/2026).

Usage: python -P -E build_cngof_classic.py <batch_dir> <out_dir> [--dry]     (pdfplumber in the user site-packages)

Input per document (batch_dir): <name>.pdf (official CNGOF PDF from cngof.fr), <name>.parsed.json
(parse_cngof_rpc_classic.py, from pdftotext -raw), urls.txt.

- Each tagged sentence becomes one record. A sentence carrying a grade ('grade A/B/C', 'accord professionnel', 'AP') is a
  recommendation; a sentence carrying only a level of evidence ('NP1'...'NP4') is kept as a statement of evidence. Grade
  (strength of the recommendation) and level of evidence are stored in separate fields, exactly as printed; when a
  sentence carries several tags, each tag applies to the clause it follows and the text keeps them in place.
- Verification: every sentence must be found in the text of the same PDF extracted independently with pdfplumber
  (letters and digits only, accents kept); a negative control (altered copies) must be rejected.
- Tables: extracted cell by cell with pdfplumber (lines of a cell kept in order, superscript footnote calls written
  '^a'); every cell line must be found in the pdftotext text of the page; the table footnotes are copied.
- Figures (algorithms) are not transcribed (failed_extractions.jsonl, PARTIALLY_VERIFIED).
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-19"
URLS = dict(l.split() for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip())
LICENCE = "© CNGOF ; licence détenue par le projet HawaeMD (clinical_review.json)."
CONV = {"note": ("Gradation HAS utilisée par le CNGOF : grades A, B, C et accord professionnel (AP) pour la force des "
                 "recommandations ; niveaux de preuve NP1 à NP4 pour les données. Les définitions ne figurent pas en texte "
                 "dans ce PDF (tableau ou figure) et ne sont pas reproduites ici. Un grade est une force de recommandation, "
                 "pas un niveau de preuve.")}

DOCS = {
    "dystocie2015": dict(id="CNGOF-DYSTOCIE-EPAULES-2015", title="La dystocie des épaules : recommandations pour la pratique clinique (texte court)",
                         version="RPC CNGOF 2015 (40es Journées nationales, texte court)", date="2015", pid="OB-66", rel=[],
                         spec="Obstétrique", ref="OB-66 « CNGOF – RPC Dystocie des épaules (2015) »"),
    "rciu2013": dict(id="CNGOF-RCIU-2013", title="Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court)",
                     version="RPC CNGOF 2013 (37es Journées nationales, texte court)", date="2013", pid="OB-52", rel=[],
                     spec="Obstétrique", ref="OB-52 « CNGOF – RPC Retard de croissance intra-utérin (2013) »"),
    "siege2020": dict(id="CNGOF-SIEGE-2020", title="Présentation du siège : recommandations pour la pratique clinique (texte court)",
                      version="RPC CNGOF 2020 (texte court)", date="2020", pid="OB-65", rel=[], spec="Obstétrique",
                      ref="OB-65 « CNGOF – RPC / recommandations sur la présentation du siège (version courante) »"),
    "perinee2018": dict(id="CNGOF-PREVENTION-PERINEALE-2018", title="Prévention et protection périnéale en obstétrique : recommandations pour la pratique clinique (texte court)",
                        version="RPC CNGOF 2018 (texte court)", date="2018", pid="OB-70", rel=["OB-80"], spec="Obstétrique",
                        ref="OB-70 et OB-80 « CNGOF – RPC Prévention et protection périnéale en obstétrique (2018) »"),
    "contraception2018": dict(id="CNGOF-CONTRACEPTION-2018", title="Contraception : recommandations pour la pratique clinique (texte court)",
                              version="RPC CNGOF 2018 (texte court)", date="2018", pid="GY-25", rel=["GY-26", "GY-27"],
                              spec="Gynécologie", ref="GY-25, GY-26 et GY-27 « CNGOF – RPC Contraception (2018) »"),
    "infgen2018": dict(id="CNGOF-SPILF-IGH-2018", title="Les infections génitales hautes : mise à jour des recommandations pour la pratique clinique (texte court, CNGOF et SPILF)",
                       version="RPC CNGOF-SPILF 2018 (texte court)", date="2018", pid="GY-21", rel=[], spec="Gynécologie",
                       ref=("Pas de citation nominative pour GY-21 (Infections génitales hautes et abcès tubo-ovarien) ; RPC du "
                            "CNGOF sur le sujet de la fiche, listée sur cngof.fr/rpc. Le référentiel cite pour GY-20 la RPC "
                            "historique sur les infections cervico-vaginales, non ingérée.")),
}
NAMES = {"OB-66": "Dystocie des épaules", "OB-52": "Restriction de croissance fœtale et petit pour l’âge gestationnel",
         "OB-65": "Présentation du siège et présentations dystociques", "OB-70": "Lésions obstétricales du périnée et épisiotomie",
         "GY-25": "Contraception hormonale", "GY-21": "Infections génitales hautes et abcès tubo-ovarien"}
TABLES = {"perinee2018": [5], "contraception2018": [18], "infgen2018": [8, 10]}
ANAPHOR = re.compile(r"^(Elle|Il|Ils|Elles|Cette|Ce|Ces|Cet|Son|Sa|Ses|Leur|Leurs|Cependant|En revanche|De plus|Néanmoins|"
                     r"Toutefois|Dans ce|Dans cette|Dans ces|Par ailleurs|Ainsi|À l’inverse|Inversement|Celle|Celui|En effet)\b")


def norm(s):
    s = unicodedata.normalize("NFC", s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("œ", "oe").replace("Œ", "oe"))
    return re.sub(r"[\W_]", "", s.lower())


def tag_kind(t):
    t = re.sub(r"\s+", " ", t.strip())
    if re.fullmatch(r"(?i)grade [ABC]", t):
        return "grade", "Grade " + t[-1].upper()
    if re.fullmatch(r"(?i)accord professionnel|AP", t):
        return "grade", "Accord professionnel"
    return "np", t.upper().replace(" ", "")


def cell_lines(page, bbox):
    cs = [c for c in page.chars if bbox[0] - 0.5 <= (c["x0"] + c["x1"]) / 2 <= bbox[2] + 0.5 and bbox[1] - 0.5 <= (c["top"] + c["bottom"]) / 2 <= bbox[3] + 0.5]
    if not cs:
        return []
    big = max(c["size"] for c in cs)
    rows = []
    for c in sorted(cs, key=lambda c: (c["top"], c["x0"])):
        small = c["size"] < 0.8 * big
        for r in rows:
            if abs(r[0] - c["top"]) <= (4 if small else 2):
                r[1].append(c)
                break
        else:
            rows.append([c["top"], [c]])
    out = []
    for top, rc in sorted(rows, key=lambda r: r[0]):
        rc.sort(key=lambda c: c["x0"])
        big_r = max(c["size"] for c in rc)
        txt, prev, sup = "", None, False
        for c in rc:
            small = c["size"] < 0.8 * big_r
            if prev is not None and c["x0"] - prev["x1"] > 0.15 * c["size"] and not small and not txt.endswith(" "):
                txt += " "
            if small and not sup:
                txt += "^"
            sup = small
            txt += c["text"]
            prev = c
        out.append(" ".join(txt.split()))
    return [l for l in out if l]


all_recs, all_chunks, all_src, all_failed, report = [], [], [], [], {}
neg_checked = False
for name, M in DOCS.items():
    pdfp = os.path.join(batch, f"{name}.pdf")
    sha = hashlib.sha256(open(pdfp, "rb").read()).hexdigest()
    P = json.load(open(os.path.join(batch, f"{name}.parsed.json"), encoding="utf-8"))
    raw_pages = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().split("\f")
    pdf = pdfplumber.open(pdfp)
    furn = set(P["furniture"])
    plumb = norm(" ".join(l for p in pdf.pages for l in (p.extract_text() or "").splitlines()
                          if l.strip() and l.strip() not in furn and not re.fullmatch(r"\d{1,4}", l.strip())
                          and not re.search(r"\d{1,2}:\d{2}\s+Page\s*\d+\s*$", l)))  # invisible printer slug read by pdfplumber
    doc_id = M["id"]
    recs, n_fail = [], 0
    for k, s in enumerate(P["sentences"], 1):
        kinds = [tag_kind(t) for t in s["tags"]]
        grades = list(dict.fromkeys(v for kd, v in kinds if kd == "grade"))
        nps = list(dict.fromkeys(v for kd, v in kinds if kd == "np"))
        ok = norm(s["text"]) in plumb
        n_fail += not ok
        is_rec = bool(grades)
        multi = len(s["tags"]) > 1
        remark = []
        if s.get("previous_sentence") and ANAPHOR.match(s["text"]):
            remark.append(f"Contexte (phrase précédente du document) : « {s['previous_sentence']} »")
        if multi:
            remark.append("Plusieurs mentions dans la phrase : chacune s'applique à la proposition qu'elle suit (voir le texte).")
        recs.append({
            "recommendation_id": f"{doc_id}-S{k:03d}", "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
            "related_pathology_ids": M["rel"] or None, "specialty": M["spec"], "source_society": "CNGOF",
            "source_document_id": doc_id, "document_title": M["title"], "document_version": M["version"],
            "publication_date": M["date"],
            "recommendation_number": f"S{k:03d} (numéro d'ordre attribué à l'extraction ; phrase du texte court)",
            "guideline_part": s["heading"], "clinical_question": s["heading"], "recommendation_text": s["text"],
            "recommendation_text_language": "fr", "statement_type": "recommandation" if is_rec else "énoncé de niveau de preuve",
            "document_remark": " ".join(remark) or None,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                 "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                 "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                 "emergency_management", "pregnancy_postpartum_specifics")},
            "evidence_level": " ; ".join(nps) + (" (niveau de preuve des données citées dans la phrase)" if nps else "") or None,
            "recommendation_grade": (" ; ".join(grades) + " (CNGOF, gradation HAS)") if grades else "Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation",
            "version_tag": M["date"], "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": URLS[name], "source_page": ", ".join(f"p. {p}" for p in s["pages"]) + " (pages du PDF)",
            "source_excerpt": " ".join(s["text"].split()[:25]) + (" ..." if len(s["text"].split()) > 25 else ""),
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
            "verification_method": ("Phrase extraite du texte pdftotext du PDF officiel (corps du texte, hors résumé) ; mention de grade ou de NP "
                                    "lue telle qu'imprimée ; phrase retrouvée à l'identique dans l'extraction indépendante pdfplumber.")
                                   if ok else "Phrase non retrouvée à l'identique dans pdfplumber : à relire sur le PDF.",
            "licence_note": LICENCE})
    # negative control on the first document
    if not neg_checked:
        probe = next(r for r in recs if re.search(r"\d", r["recommendation_text"]))["recommendation_text"]
        negs = [re.sub(r"\d+", lambda m: str(int(m.group(0)) + 3), probe, 1), probe.replace("recommandé", "déconseillé", 1),
                probe.replace(" est ", " n'est pas ", 1)]
        neg_ok = all(norm(x) not in plumb for x in negs if x != probe)
        neg_checked = True
    # tables
    chunks, failed = [], []
    for ti, pno in enumerate(TABLES.get(name, []), 1):
        page = pdf.pages[pno - 1]
        tbs = page.find_tables()
        tb = max(tbs, key=lambda t: (t.bbox[2] - t.bbox[0]) * (t.bbox[3] - t.bbox[1]))
        rawn = norm(raw_pages[pno - 1])
        rows, bad = [], []
        for row in tb.rows:
            cells = []
            for cb in row.cells:
                ls = cell_lines(page, cb) if cb else []
                for l in ls:
                    if norm(l.replace("^", "")) not in rawn:
                        bad.append(l)
                cells.append(" / ".join(ls))
            if any(cells):
                rows.append(cells)
        cap = next(c["caption"] for c in P["captions"] if c["page"] == pno and c["caption"].startswith("Tableau"))
        L = raw_pages[pno - 1].splitlines()
        notes, cur = [], None
        for l in L:
            l = l.strip()
            if re.match(r"^([a-h] [A-ZÉÀ]|[A-Z]{2,5} : )", l):
                cur = [l]; notes.append(cur)
            elif cur is not None and l and (l[:1].islower() or re.match(r"^[A-Z]{2,5} : ", l)) and not l.startswith("Tableau"):
                cur.append(l)
            else:
                cur = None
        notes = [" ".join(n) for n in notes]
        header = rows[0]
        lines = [f"{M['title'].split(' :')[0]} ({M['version']}) - {cap} (page {pno} du PDF)."]
        lines.append("En-têtes : " + " | ".join(h or "-" for h in header))
        for r in rows[1:]:
            lines.append("- " + " | ".join(f"{(header[i] or 'col. ' + str(i + 1))} : {c}" for i, c in enumerate(r) if c))
        if notes:
            lines.append("Notes du tableau : " + " ".join(notes))
        lines.append("Dans une cellule, les éléments séparés par « / » se lisent dans l'ordre, ligne à ligne avec les cellules voisines.")
        status = "VERIFIED" if not bad else "PARTIALLY_VERIFIED"
        chunks.append({"chunk_id": f"{doc_id}-T{ti}", "chunk_type": "table", "text": "\n".join(lines), "source_society": "CNGOF",
                       "source_document_id": doc_id, "document_title": M["title"], "document_version": M["version"],
                       "publication_date": M["date"], "source_url": URLS[name], "source_page": f"p. {pno}", "domain": M["spec"],
                       "specialty": M["spec"], "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "recommendation_ids": None,
                       "clinical_question": cap, "language": "fr", "extraction_status": status,
                       "verification": {"cells_lines_checked": sum(len(c.split(" / ")) for r in rows for c in r if c), "not_found": bad}})
        report.setdefault(doc_id + " tables", []).append((pno, len(rows), len(bad)))
    for c in P["captions"]:
        if c["caption"].startswith("Figure"):
            failed.append({"source_document_id": doc_id, "element": c["caption"], "source_page": f"p. {c['page']}",
                           "status": "PARTIALLY_VERIFIED", "reason": "Figure (algorithme ou schéma) : non transcrite.", "source_url": URLS[name]})
    # chunks of sentences: one per section, split when long, never mixing sections
    groups = []
    for r in recs:
        if groups and groups[-1][0] == r["guideline_part"] and sum(len(x["recommendation_text"]) for x in groups[-1][1]) < 2200:
            groups[-1][1].append(r)
        else:
            groups.append((r["guideline_part"], [r]))
    short = M["title"].split(" :")[0]
    for ci, (h, items) in enumerate(groups, 1):
        lines = [f"CNGOF {M['date']} - {short} - {h or 'Texte'}."]
        for r in items:
            lab = r["recommendation_grade"].split(" (")[0] if r["statement_type"] == "recommandation" else "Énoncé de preuve"
            lines.append(f"- [{lab}] {r['recommendation_text']}")
        pages = sorted({int(x) for r in items for x in re.findall(r"p\. (\d+)", r["source_page"])})
        chunks.append({"chunk_id": f"{doc_id}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                       "source_society": "CNGOF", "source_document_id": doc_id, "document_title": M["title"],
                       "document_version": M["version"], "publication_date": M["date"], "source_url": URLS[name],
                       "source_page": ", ".join(f"p. {p}" for p in pages), "domain": M["spec"], "specialty": M["spec"],
                       "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "recommendation_ids": [r["recommendation_id"] for r in items],
                       "clinical_question": h, "language": "fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in items) else "PARTIALLY_VERIFIED"})
    src = {"source_document_id": doc_id, "source_society": "CNGOF", "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": URLS[name], "landing_url": "https://cngof.fr/rpc/", "access_date": ACCESS,
           "sha256": sha, "pages_total": len(pdf.pages), "language": "fr", "status": "listé sur cngof.fr/rpc au 19/11/2026",
           "supersedes": None, "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}" if not M["ref"].startswith("Pas ") else M["ref"],
           "strength_convention": CONV, "pathology_ids": sorted({M["pid"], *M["rel"]}),
           "counts": {"sentences": len(recs), "recommendations": sum(r["statement_type"] == "recommandation" for r in recs),
                      "evidence_statements": sum(r["statement_type"] != "recommandation" for r in recs),
                      "by_grade": dict(Counter(g for s in P["sentences"] for kd, g in map(tag_kind, s["tags"]) if kd == "grade")),
                      "tables": len(TABLES.get(name, [])), "figures_not_transcribed": len(failed), "not_verified": n_fail, "chunks": len(chunks)},
           "scope_note": "Seul le corps du texte court est extrait (le résumé en tête reprend les mêmes recommandations).",
           "licence_note": LICENCE, "extraction_status": "VERIFIED" if n_fail == 0 else "PARTIALLY_VERIFIED"}
    report[doc_id] = src["counts"]
    all_recs += recs; all_chunks += chunks; all_src.append(src); all_failed += failed

print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif rejeté :", neg_ok, "| total", len(all_recs), "phrases,", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:160])
for c in all_chunks:
    if c["chunk_type"] == "table" and c["verification"]["not_found"]:
        print("CELLULES NON RETROUVÉES", c["chunk_id"], c["verification"]["not_found"][:5])
if DRY:
    sys.exit(0)
ids = {s["source_document_id"] for s in all_src}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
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
