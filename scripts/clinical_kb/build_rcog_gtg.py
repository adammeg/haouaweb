"""Build verified records for the RCOG Green-top Guidelines of the CNGOF/RCOG batch (19/11/2026).

Usage: python -I build_rcog_gtg.py <batch_dir> <out_dir> [--dry] [--only 37a[,NN...]]

--only : traite seulement les guidelines indiquées (lot séparé, ex. _scores_obst_batch pour la GTG 37a, 29/11/2026).
Sans --only, le comportement est inchangé (9 guidelines du lot CNGOF/RCOG du 19/11/2026).

Input per guideline (batch_dir): gtgNN.pdf (official RCOG PDF), gtgNN.parsed.json (parse_rcog_gtg.py: text + grade read
from the page geometry), gtgNN.raw.txt (pdftotext -raw, independent extractor used for verification),
rcog_version_history.json (version history copied from the RCOG guideline web page).

Rules applied:
- every recommendation text must be found (alphanumeric-normalised) in the pdftotext text; otherwise it is not VERIFIED;
- the executive summary repeats the recommendations of the body, sometimes with small wording differences: one record
  is kept (body text, which carries the section) and the executive-summary wording is kept verbatim when it differs;
- RCOG grade (A-D, good practice point) is the grade of recommendation, defined by RCOG from the evidence levels of the
  supporting studies; the grade definitions are copied from each PDF. The evidence level of a single recommendation is
  not printed with it, so evidence_level stays null (the grade is not presented as a level of evidence);
- the clinical algorithms and figures are not transcribed (listed in failed_extractions.jsonl as PARTIALLY_VERIFIED).
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
ACCESS = "2026-11-19"
VH = json.load(open(os.path.join(batch, "rcog_version_history.json"), encoding="utf-8"))
URLS = dict(l.split() for l in open(os.path.join(batch, "rcog_urls.txt"), encoding="utf-8") if l.strip())
LICENCE = "© Royal College of Obstetricians and Gynaecologists ; licence détenue par le projet HawaeMD (clinical_review.json)."

G = {
    "13": dict(title="Chickenpox in Pregnancy (Green-top Guideline No. 13)", date="2015-01", year="2015",
               version="4e édition, janvier 2015 ; mise à jour mineure 2024 (recommandations UKHSA 2023 sur la prophylaxie post-exposition)",
               doc_year="2024", pid="OB-42", rel=[], specialty="Obstétrique", ref="OB-42 « RCOG GTG 13 – Chickenpox in Pregnancy (2015) »"),
    "29": dict(title="The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29)", date="2015-06", year="2015",
               version="3e édition, juin 2015 (4e édition en préparation selon le site RCOG)", doc_year="2015", pid="OB-70", rel=["GY-40"],
               specialty="Obstétrique", ref="OB-70 et GY-40 « RCOG GTG 29 – Management of Third- and Fourth-Degree Perineal Tears (2015) »"),
    "34": dict(title="The Management of Ovarian Cysts in Postmenopausal Women (Green-top Guideline No. 34)", date="2016-07", year="2016",
               version="Édition de juillet 2016, mise à jour mineure de décembre 2025 (kystes simples uniloculaires unilatéraux asymptomatiques ≤ 3 cm)",
               doc_year="2025", pid="GY-19", rel=[], specialty="Gynécologie", ref="GY-19 « RCOG GTG 62 (2011) et GTG 34 (2016) »"),
    "41": dict(title="The Initial Management of Chronic Pelvic Pain (Green-top Guideline No. 41)", date="2012-05", year="2012",
               version="2e édition, mai 2012 (3e édition en préparation selon le site RCOG)", doc_year="2012", pid="GY-17", rel=[],
               specialty="Gynécologie", ref="GY-17 « RCOG GTG 41 – The Initial Management of Chronic Pelvic Pain (2012) »"),
    "50": dict(title="Umbilical Cord Prolapse (Green-top Guideline No. 50)", date="2014-11", year="2014",
               version="2e édition, novembre 2014 (revue 2024 : pas de mise à jour nécessaire)", doc_year="2014", pid="OB-71", rel=[],
               specialty="Obstétrique", ref="OB-71 « RCOG GTG 50 – Umbilical Cord Prolapse (2014) »"),
    "53": dict(title="Female Genital Mutilation and its Management (Green-top Guideline No. 53)", date="2015-07", year="2015",
               version="2e édition, juillet 2015 (mise à jour en préparation selon le site RCOG)", doc_year="2015", pid="GY-31", rel=[],
               specialty="Gynécologie", ref="GY-31 « RCOG GTG 53 – Female Genital Mutilation and its Management (2015) »"),
    "62": dict(title="Management of Suspected Ovarian Masses in Premenopausal Women (Green-top Guideline No. 62, RCOG/BSGE)", date="2011-11",
               year="2011", version="1re édition, novembre 2011 (2e édition en préparation selon le site RCOG)", doc_year="2011", pid="GY-19",
               rel=[], specialty="Gynécologie", ref="GY-19 « RCOG GTG 62 (2011) et GTG 34 (2016) »"),
    "63": dict(title="Antepartum Haemorrhage (Green-top Guideline No. 63)", date="2011-11", year="2011",
               version="1re édition, novembre 2011 (mise à jour en préparation selon le site RCOG)", doc_year="2011", pid="OB-51", rel=[],
               specialty="Obstétrique", ref="OB-51 « RCOG GTG 63 – Antepartum Haemorrhage (2011) »"),
    "37a": dict(title="Reducing the Risk of Venous Thromboembolism during Pregnancy and the Puerperium (Green-top Guideline No. 37a)",
                date="2015-04", year="2015", access="2026-11-29",
                version=("3e édition, avril 2015 (fichier « amended-2023 » de rcog.org.uk) ; mise à jour en cours : à appliquer avec les "
                         "amendements de la position statement RCOG (RCOG-GTG37A-PS), qui remplacent l'annexe I et le tableau des doses"),
                doc_year="2015", pid="OB-26", rel=["OB-79", "OB-36"], specialty="Obstétrique",
                ref="OB-26 « RCOG GTG 37a – Reducing the Risk of VTE during Pregnancy and the Puerperium (2015) »",
                only=True),
    "67": dict(title="Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE)", date="2016-02", year="2016",
               version="1re édition, février 2016 (mise à jour en préparation selon le site RCOG)", doc_year="2016", pid="GY-13", rel=[],
               specialty="Gynécologie", ref="GY-13 « RCOG/BSGE – GTG 67 : Management of Endometrial Hyperplasia (2016) »"),
}
NAMES = {"OB-26": "Maladie thromboembolique veineuse et thrombophilies", "OB-42": "Varicelle, rubéole, parvovirus B19, rougeole", "OB-70": "Lésions obstétricales du périnée et épisiotomie",
         "GY-40": "Incontinence anale et troubles ano-rectaux", "GY-19": "Kystes ovariens et masses annexielles",
         "GY-17": "Douleurs pelviennes chroniques et dyspareunie", "OB-71": "Procidence et anomalies du cordon",
         "GY-31": "Violences sexuelles et mutilations sexuelles féminines (MSF)",
         "OB-51": "Hématome rétroplacentaire et hémorragies du 2e/3e trimestre", "GY-13": "Polypes et hyperplasie de l’endomètre"}
GRADE_FR = {"A": "Grade A (RCOG)", "B": "Grade B (RCOG)", "C": "Grade C (RCOG)", "D": "Grade D (RCOG)",
            "GPP": "Point de bonne pratique ✓ (RCOG, good practice point)"}


def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def conventions(raw):
    """Grade definitions copied from the PDF ('Grades of recommendations' box)."""
    m = re.search(r"Grades of recommendations?\s*\n(.*?)Good practice point\s*\n(.*?development\s+group)", raw, re.S)
    if not m:
        return None
    body = " ".join(m.group(1).split())
    cuts = [body.find("At least one meta-analysis"), body.find("A body of evidence including studies rated as 2++"),
            body.find("A body of evidence including studies rated as 2+ "), body.find("Evidence level 3 or 4")]
    if any(c < 0 for c in cuts) or cuts != sorted(cuts):
        return None
    parts = [body[a:b].strip() for a, b in zip(cuts, cuts[1:] + [len(body)])]
    conv = dict(zip("ABCD", parts))
    conv["GPP"] = " ".join(m.group(2).split())
    conv["note"] = ("Le grade RCOG est une force de recommandation fondée sur le niveau des études qui la soutiennent "
                    "(niveaux 1++ à 4). Le niveau de preuve d'une recommandation donnée n'est pas imprimé avec elle.")
    return conv


TAG = re.compile(r"\[(New|Updated|Amended)\s+(\d{4})\]")
TAG_ANY = re.compile(r"\[(?:New|Updated|Amended)(?:\s+\d{4}\])?")
all_recs, all_chunks, all_src, all_failed, report = [], [], [], [], {}
SELECTED = {g: M for g, M in G.items() if (g in ONLY if ONLY else not M.get("only"))}
for g, M in SELECTED.items():
    doc_id = f"RCOG-GTG{g.upper()}-{M['doc_year']}"
    pdf = os.path.join(batch, f"gtg{g}.pdf")
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    raw = open(os.path.join(batch, f"gtg{g}.raw.txt"), encoding="utf-8").read()
    NR = norm(raw)
    P = json.load(open(os.path.join(batch, f"gtg{g}.parsed.json"), encoding="utf-8"))
    R = P["recommendations"]
    conv = conventions(raw)
    if conv is None and "Grades of recommendations" in raw:
        conv = {"note": ("Les définitions des grades A à D de l'encadré « Grades of recommendations » sont imprimées en image dans ce "
                         "PDF et ne sont pas extraites. Seule la définition du point de bonne pratique est en texte."),
                "GPP": "Recommended best practice based on the clinical experience of the guideline development group"}
    fixes = {}
    if g == "34":
        # (1) Greek letters drawn with a symbol font (MathematicalPi): pdfplumber gives (cid:0)/(cid:1), pdftotext gives
        #     control pictures; read on the rendered page 10 (2026-11-19): alpha-FP and beta-hCG.
        # (2) The box amended in December 2025 (pages 4 and 19) is an overlay whose characters are out of order in the
        #     page geometry; its text is taken from pdftotext (paragraph ending 'surgical fitness.') and was compared with
        #     the rendered pages 4 and 19 (2026-11-19).
        lines = raw.splitlines()
        paras = []
        for i, l in enumerate(lines):
            if l.startswith("Asymptomatic, simple, unilateral, unilocular ovarian cysts of 3 cm"):
                j = i
                while not lines[j].rstrip().endswith("fitness."):
                    j += 1
                paras.append(" ".join(" ".join(lines[i:j + 1]).split()))
        assert len(paras) == 2, paras
        k = 0
        for r in R:
            if r["text"].startswith("Asymptomatic, simple, unilateral, unilocula"):
                r["text"] = paras[k]; k += 1
                fixes[r["text"]] = ("Encadré modifié en décembre 2025 (texte superposé dans le PDF) : texte repris de pdftotext "
                                    "et comparé au rendu de la page ; grade lu dans la case en marge.")
            if "(cid:" in r["text"]:
                r["text"] = r["text"].replace("(cid:0)", "α").replace("(cid:1)", "β")
                fixes[r["text"]] = "Lettres grecques α et β (police symbole non décodable) lues sur le rendu de la page 10."
        assert k == 2
    if g == "37a":
        # « β2-glycoprotein 1 » : β (HelveticaNeue-Bold) et 2 (police des capitales) sont lus par pdfplumber mais perdus par la
        # reconstruction des lignes ; pdftotext les donne sur des lignes séparées. Relu dans les caractères de la page 5 (29/11/2026).
        for r in R:
            if "and/or -glycoprotein 1" in r["text"]:
                r["text"] = r["text"].replace("and/or -glycoprotein 1", "and/or β2-glycoprotein 1")
                fixes[r["text"]] = "« β2 » (police distincte) relu dans les caractères pdfplumber de la page et dans pdftotext."
    # merge executive-summary copies with their body version (same grade, similar wording)
    merged, used = [], set()
    for i, r in enumerate(R):
        if i in used:
            continue
        twin = None
        for j in range(i + 1, len(R)):
            if j not in used and R[j]["grade"] == r["grade"] and min(R[j]["pages"]) > max(r["pages"]) and \
                    difflib.SequenceMatcher(None, TAG.sub("", r["text"]), TAG.sub("", R[j]["text"])).ratio() >= 0.85:
                twin = j
                break
        if twin is None:
            merged.append({"body": r, "summary": None})
        else:
            used.add(twin)
            merged.append({"body": R[twin], "summary": r})
    merged.sort(key=lambda m: (min(m["body"]["pages"]), R.index(m["body"])))
    recs, n_fail = [], 0
    for k, m in enumerate(merged, 1):
        b, s = m["body"], m["summary"]
        text = b["text"]
        # the [New 2015]/[Updated 2024] tags are sometimes placed at the right of the box: compare without them;
        # alpha/beta are compared without the glyph (not decodable in pdftotext)
        NRt = norm(TAG_ANY.sub("", raw))
        chk = lambda t: norm(TAG_ANY.sub("", t).replace("α", "").replace("β", "")) in NRt
        ok, ok_s = chk(text), s is None or chk(s["text"])
        tags = TAG.findall((s or b)["text"]) or TAG.findall(text)
        pages = sorted(set(b["pages"]) | set(s["pages"] if s else []))
        remark = None
        if s and norm(TAG.sub("", s["text"])) != norm(TAG.sub("", text)):
            remark = f"Formulation du résumé exécutif (p. {', '.join(map(str, s['pages']))}) : « {s['text']} »"
        status = "VERIFIED" if ok and ok_s else "PARTIALLY_VERIFIED"
        n_fail += status != "VERIFIED"
        q = b["question"] or b["section"]
        if b["question"] and b["section"] and b["section"] not in b["question"]:
            q = f"{b['section']} > {b['question']}"
        recs.append({
            "recommendation_id": f"{doc_id}-R{k:03d}", "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]],
            "related_pathology_ids": M["rel"] or None, "specialty": M["specialty"], "source_society": "RCOG",
            "source_document_id": doc_id, "document_title": M["title"], "document_version": M["version"],
            "publication_date": M["date"], "recommendation_number": f"R{k:03d} (numéro d'ordre attribué à l'extraction ; les recommandations RCOG ne sont pas numérotées)",
            "guideline_part": b["section"], "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en",
            "document_remark": remark, "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None,
            "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None, "contraindications": None,
            "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
            "evidence_level": None, "recommendation_grade": GRADE_FR[b["grade"]],
            "grade_definition": (conv or {}).get(b["grade"]),
            "version_tag": " ; ".join(f"{a} {y}" for a, y in tags) or M["year"],
            "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
            "source_url": URLS[f"gtg{g}"], "source_page": ", ".join(f"p. {p}" for p in pages),
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": status,
            "verification_method": ("Texte et grade lus dans la géométrie du PDF officiel RCOG (pdfplumber : texte en gras + case de grade "
                                    "en marge) ; texte retrouvé à l'identique dans l'extraction indépendante pdftotext"
                                    + (" ; version du résumé exécutif rapprochée (même grade)" if s else "")
                                    + (" ; " + fixes[text] if text in fixes else "") + ".")
                                   if status == "VERIFIED" else "Texte non retrouvé à l'identique dans pdftotext : à relire sur le PDF.",
            "licence_note": LICENCE})
    # chunks: one per clinical question (consecutive recommendations), never mixing questions
    chunks, groups = [], []
    for r in recs:
        if groups and groups[-1][0] == r["clinical_question"]:
            groups[-1][1].append(r)
        else:
            groups.append((r["clinical_question"], [r]))
    short = f"RCOG GTG {g} ({M['year']}" + (f", mise à jour {M['doc_year']})" if M["doc_year"] != M["year"] else ")")
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{short} - {M['title'].split(' (')[0]} - {q or 'Recommandations'}."]
        for r in items:
            gr = r["recommendation_grade"].replace(" (RCOG)", "").replace(" (RCOG, good practice point)", "")
            lines.append(f"- [{gr}] {r['recommendation_text']}")
        pages = sorted({int(x) for r in items for x in re.findall(r"\d+", r["source_page"])})
        chunks.append({"chunk_id": f"{doc_id}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                       "source_society": "RCOG", "source_document_id": doc_id, "document_title": M["title"],
                       "document_version": M["version"], "publication_date": M["date"], "source_url": URLS[f"gtg{g}"],
                       "source_page": ", ".join(f"p. {p}" for p in pages), "domain": M["specialty"], "specialty": M["specialty"],
                       "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "recommendation_ids": [r["recommendation_id"] for r in items],
                       "clinical_question": q, "language": "en+fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in items) else "PARTIALLY_VERIFIED"})
    failed = [{"source_document_id": doc_id, "element": "Algorithmes cliniques, figures et tableaux du guideline",
               "source_page": None, "status": "PARTIALLY_VERIFIED",
               "reason": "Seules les recommandations gradées (encadrés) sont extraites ; les algorithmes et figures ne sont pas transcrits.",
               "source_url": URLS[f"gtg{g}"]}]
    src = {"source_document_id": doc_id, "source_society": "RCOG", "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": URLS[f"gtg{g}"], "landing_url": f"https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/",
           "access_date": M.get("access", ACCESS), "sha256": sha, "pages_total": P["pages"], "language": "en",
           "status": f"en vigueur (version courante sur rcog.org.uk au {'/'.join(reversed(M.get('access', ACCESS).split('-')))})"
                     + (" ; mise à jour en cours, amendements de la position statement à appliquer" if g == "37a" else ""),
           "rcog_version_history": VH.get(g),
           "supersedes": None, "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
           "strength_convention": conv, "pathology_ids": sorted({M["pid"], *M["rel"]}),
           "counts": {"recommendations": len(recs), "by_grade": dict(Counter(r["recommendation_grade"] for r in recs)),
                      "with_executive_summary_twin": sum(1 for m in merged if m["summary"]),
                      "executive_summary_wording_differs": sum(1 for r in recs if r["document_remark"]),
                      "not_verified": n_fail, "chunks": len(chunks)},
           "licence_note": LICENCE, "extraction_status": "VERIFIED" if n_fail == 0 and conv else "PARTIALLY_VERIFIED"}
    report[doc_id] = {**src["counts"], "convention": bool(conv)}
    all_recs += recs; all_chunks += chunks; all_src.append(src); all_failed += failed

# negative control: altered texts must be rejected by the verification (GTG 63 by default, else the first selected guideline)
neg_g = "63" if "63" in SELECTED else next(iter(SELECTED))
neg_prefix = f"RCOG-GTG{neg_g.upper()}"
raw63 = norm(open(os.path.join(batch, f"gtg{neg_g}.raw.txt"), encoding="utf-8").read())
probe = next(r for r in all_recs if r["source_document_id"].startswith(neg_prefix) and "30 minutes" in r["recommendation_text"]) \
    if any("30 minutes" in r["recommendation_text"] for r in all_recs if r["source_document_id"].startswith(neg_prefix)) else \
    next(r for r in all_recs if r["source_document_id"].startswith(neg_prefix))
neg = [probe["recommendation_text"].replace("should", "should not", 1), re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), probe["recommendation_text"], 1),
       probe["recommendation_text"].replace("women", "men", 1)]
neg_ok = all(norm(x) not in raw63 for x in neg if x != probe["recommendation_text"])
print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif rejeté :", neg_ok, "| total", len(all_recs), "recs", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:150])
if DRY:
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
