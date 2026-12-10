"""ASH ISTH NHF WFH 2021 guidelines on the management of von Willebrand disease (OB-30), published version in the UCL
Discovery repository (Blood Advances 2021;5(1):301-325, PMC7805326). 21/11/2026.

Usage: python -P -E build_ash_vwd_2021.py <batch_dir> <out_dir> [--dry]

Records: the 12 recommendations of the body ('Recommendation 1', '2a', '2b', ... '8'), text up to the closing parenthesis of
'(conditional|strong recommendation based on <certainty> certainty in the evidence of effects <symbols>)', with the
'Remarks' and 'Good practice statements' printed after them in document_remark; each compared with the summary list at
the start of the article (p. 2-5).
Symbol font: comparison signs are printed in fonts whose text layer is wrong in every extractor ('<' read ',', '>' read '.',
'=' read '5', '−' read '2' in AdvPS586B; '≥' read '$' in AdvPS3D56D5). The mapping was read on page renders (p. 2, 3, 9).
Only the characters actually set in these fonts are replaced, located through pdfplumber by their surrounding characters.
The download watermark of the publisher PDF ('Downloaded from ... by guest on ...') is page furniture, never copied.
Verification: each line found in pdfplumber's text of its page; record = summary text; counts (12 announced in the
abstract); negative control.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
NAME = "ASH-VWD-2021"
D = dict(id=NAME, soc="ASH / ISTH / NHF / WFH", pid="OB-30", rel=None, date="2021-01",
         title="ASH ISTH NHF WFH 2021 guidelines on the management of von Willebrand disease",
         ver="Blood Adv 2021;5(1):301-325, doi:10.1182/bloodadvances.2020003264 (version publiée, dépôt UCL Discovery 10119839 ; PMC7805326)",
         lic="Licence indiquée dans l'article (accès ouvert) ; licence détenue par le projet HawaeMD.",
         ref="OB-30 « ASH/ISTH/NHF/WFH – Guidelines on von Willebrand disease (2021) »")
MAP = {"AdvPS586B": {",": "<", ".": ">", "5": "=", "2": "−"}, "AdvPS3D56D5": {"$": "≥"}}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'")
    return re.sub(r"[^0-9a-z<>=≥−⊕◯]+", "", s.lower())


def FURN(s):
    return (s.startswith("Downloaded from http") or re.match(r"^\d{3} [A-Z]+ et al \d{1,2} [A-Z]+ 2021 x VOLUME", s) is not None
            or re.match(r"^\d{1,2} [A-Z]+ 2021 x VOLUME 5, NUMBER 1 .* \d{3}$", s) is not None or s in ("CLINICAL GUIDELINES",))


pdf = pdfplumber.open(os.path.join(batch, NAME + ".pdf"))
RAW = open(os.path.join(batch, NAME + ".raw.txt"), encoding="utf-8").read()
P = RAW.split("\f")
# symbol characters: (page, wrong, right, before, after) from pdfplumber, characters without spaces
SYMS = []
for pi, p in enumerate(pdf.pages, 1):
    ch = [c for c in p.chars if c["text"].strip()]
    for i, c in enumerate(ch):
        f = c["fontname"].split("+")[-1]
        if f in MAP and c["text"] in MAP[f]:
            SYMS.append((pi, c["text"], MAP[f][c["text"]], "".join(x["text"] for x in ch[max(0, i - 6):i]), "".join(x["text"] for x in ch[i + 1:i + 7])))
PLN = {}


def pln(i):
    if i not in PLN:
        t = pdf.pages[i - 1].extract_text() or ""
        PLN[i] = norm(t)
    return PLN[i]


def fix_symbols(text, pages):
    """replace the symbol-font characters of these pages that occur in text (located by their neighbours)"""
    n = 0
    for pg, wrong, right, pre, post in SYMS:
        if pg not in pages:
            continue
        idx = [i for i, c in enumerate(text) if not c.isspace()]
        ns = "".join(text[i] for i in idx)
        k = ns.find(pre + wrong + post)
        if k < 0:
            continue
        pos = idx[k + len(pre)]
        if text[pos] == wrong:
            text = text[:pos] + right + text[pos + 1:]
            n += 1
    return text, n


def join_lines(lines):
    t = "\n".join(lines)
    t = re.sub(r"(\w)-\n(?=[a-z])", r"\1", t)
    t = re.sub(r"\n(?!• )", " ", t)
    return re.sub(r"[ \t]+", " ", t).strip()


lines = RAW.split("\n")
offs, acc = [], 0
for l in lines:
    offs.append(acc)
    acc += len(l) + 1


def pg_at(i):
    return RAW[:offs[i]].count("\f") + 1


heads = [(i, re.match(r"^Recommendation (\d+[ab]?)$", l.replace("\f", "").strip()).group(1)) for i, l in enumerate(lines)
         if re.match(r"^Recommendation (\d+[ab]?)$", l.replace("\f", "").strip())]
summary0 = RAW.index("Recommendations\nProphylaxis. Recommendation 1.")
summary1 = offs[heads[0][0]]
SUMM = norm(RAW[summary0:summary1])
recs, bad, nfix = [], [], 0
for hi, (i, num) in enumerate(heads):
    stop = heads[hi + 1][0] if hi + 1 < len(heads) else len(lines)
    seg, j, closed = [], i + 1, False
    while j < stop and not closed:
        s = lines[j].replace("\f", "").strip()
        if s and not FURN(s):
            seg.append(s)
            if s.endswith(")."):
                closed = re.search(r"\((?:conditional|strong) recommendation[^()]*?\)\.$", join_lines(seg)) is not None
        j += 1
    rem = []
    while j < stop:
        s = lines[j].replace("\f", "").strip()
        if s.startswith(("Summary of the evidence", "Benefits, harms", "Table ", "Figure ")) or re.match(r"^Recommendation \d", s):
            break
        if s and not FURN(s):
            rem.append("•" if s == "c" else s)  # 'c' = bullet glyph of the Remarks list
        j += 1
    pages = sorted({pg_at(i), pg_at(j - 1)})
    text = join_lines(seg)
    m = re.search(r"\(((conditional|strong) recommendation based on ([a-z ]+?) certainty in the evidence(?: of effects)? ([⊕◯]+))\)\.$", text)
    if not m:
        bad.append((num, "grade"))
        continue
    body = text[:m.start()].rstrip()
    body, n1 = fix_symbols(body, pages)
    nfix += n1
    remark = join_lines([x for x in rem]).replace("• ", "\n• ").strip() if rem else None
    if remark:
        remark, n2 = fix_symbols(remark, pages)
        nfix += n2
    ok = all(norm(fix_symbols(x, pages)[0]) in "".join(pln(q) for q in pages) or norm(x) in "".join(pln(q) for q in pages) for x in seg)
    if not ok:
        bad.append((num, [x for x in seg if norm(x) not in "".join(pln(q) for q in pages)][:2]))
    same = norm(text) in SUMM
    rec = {"recommendation_id": f"{NAME}-R{num}", "pathology_id": D["pid"], "pathology_name": PATH[D["pid"]]["title"], "related_pathology_ids": D["rel"],
           "specialty": "Obstétrique / hématologie", "source_society": D["soc"], "source_document_id": NAME, "document_title": D["title"],
           "document_version": D["ver"], "publication_date": D["date"], "recommendation_number": num, "guideline_part": "Recommendations",
           "clinical_question": f"Von Willebrand disease management - recommendation {num}", "recommendation_text": body + f" ({m.group(1)}).",
           "recommendation_text_language": "en", "statement_type": "recommandation",
           "document_remark": " ".join(x for x in [("Remarques / bonnes pratiques imprimées : " + remark) if remark else None,
                                                    "Identique dans le résumé des recommandations (p. 2-5)." if same else "Formulation légèrement différente dans le résumé des recommandations (p. 2-5)."] if x),
           **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                "summary_of_findings_ref", "divergences")},
           "evidence_level": f"{m.group(3)} certainty in the evidence{' of effects' if 'of effects' in m.group(1) else ''} {m.group(4)}",
           "recommendation_grade": ("conditionnelle" if m.group(2) == "conditional" else "forte") + f" (« {m.group(2)} recommendation »)",
           "version_tag": "2021", "source_url": URLS[NAME], "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)",
           "source_excerpt": " ".join(body.split()[:25]) + " ...", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
           "verification_method": ("Énoncé lu dans pdftotext -raw ; lignes retrouvées dans l'extraction pdfplumber de la page ; comparé au résumé des "
                                   "recommandations ; signes de comparaison de la police symbole corrigés d'après le rendu des pages (voir la note du script)."),
           "licence_note": D["lic"]}
    recs.append(rec)
# clinical questions from the section headings printed in the summary list ('Prophylaxis. Recommendation 1.')
for mm in re.finditer(r"\n([A-Z][^.\n]{2,90})\.?\s*(?:Recommendation|RECOMMENDATION) (\d+[ABab]?)\.", RAW[summary0:summary1]):
    for r in recs:
        if r["recommendation_number"] == mm.group(2).lower():
            r["clinical_question"] = f"Von Willebrand disease - {mm.group(1)}"
            if "sleeding" in mm.group(1):  # misprint of the summary heading, kept as printed
                r["document_remark"] += " Intitulé imprimé « heavy menstrual sleeding » (coquille de la source, recopiée telle quelle)."
for r in recs:
    if r["recommendation_number"] == "8" and "postpartum period)" in r["recommendation_text"]:
        r["document_remark"] += " La parenthèse après « postpartum period » est imprimée ainsi dans la source."
# propagate the topic to the 'b' recommendation of a pair
topics = {r["recommendation_number"]: r["clinical_question"] for r in recs}
for r in recs:
    if r["recommendation_number"].endswith("b") and r["clinical_question"].endswith(r["recommendation_number"]):
        r["clinical_question"] = topics.get(r["recommendation_number"][:-1] + "a", r["clinical_question"])
def alter(t):
    u = re.sub(r"\d+", lambda x: str(int(x.group(0)) + 7), t, count=1)
    return u if u != t else " ".join(reversed(t.split()))


# negative control: the same page check must reject an altered copy of each statement (first number +7, else words reversed)
neg = []
for r in recs:
    pages = [int(x) for x in re.findall(r"p\. (\d+)", r["source_page"])]
    body = r["recommendation_text"].rsplit(" (", 1)[0]
    neg.append(norm(alter(body)) in "".join(pln(q) for q in pages))
for r in recs:
    r["clinical_question"] = r["clinical_question"].strip()
print("records", len(recs), "stated 12", "not_verified", bad[:3], "symbols fixed", nfix, "neg_rejected", not any(neg))
print(Counter(r["recommendation_grade"] for r in recs))
chunks = []
groups = []
for r in recs:
    if groups and groups[-1][0] == r["clinical_question"]:
        groups[-1][1].append(r)
    else:
        groups.append((r["clinical_question"], [r]))
for ci, (q, items) in enumerate(groups, 1):
    chunks.append({"chunk_id": f"{NAME}-K{ci:02d}", "chunk_type": "recommendation_group",
                   "text": "\n".join([f"ASH/ISTH/NHF/WFH 2021 - {D['title']} - {q}."] + [f"- {x['recommendation_number']} [{x['recommendation_grade'].split(' (')[0]} ; "
                                                                                          f"{x['evidence_level']}] {x['recommendation_text']}" for x in items]),
                   "source_society": D["soc"], "source_document_id": NAME, "document_title": D["title"], "document_version": D["ver"],
                   "publication_date": D["date"], "source_url": URLS[NAME], "source_page": ", ".join(dict.fromkeys(x["source_page"].split(" (")[0] for x in items)),
                   "domain": "Obstétrique", "specialty": "Obstétrique / hématologie", "pathology_id": D["pid"], "pathology_name": PATH[D["pid"]]["title"],
                   "recommendation_ids": [x["recommendation_id"] for x in items], "clinical_question": q, "language": "en", "extraction_status": "VERIFIED"})
if DRY:
    for r in recs:
        print(r["recommendation_id"], r["source_page"], "|", r["clinical_question"], "|", r["recommendation_text"][:300])
        print("   ", (r["document_remark"] or "")[:300])
    sys.exit(0)
src = {"source_document_id": NAME, "source_society": D["soc"], "document_title": D["title"], "document_version": D["ver"], "publication_date": D["date"],
       "source_url": URLS[NAME], "access_date": "2026-11-21", "sha256": hashlib.sha256(open(os.path.join(batch, NAME + ".pdf"), "rb").read()).hexdigest(),
       "pages_total": len(pdf.pages), "language": "en", "status": "publié (accès ouvert)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + D["ref"],
       "strength_convention": {"note": "GRADE : force (strong/conditional) et certitude des preuves recopiées séparément."}, "pathology_ids": [D["pid"]],
       "licence_note": D["lic"], "counts": {"records": len(recs), "stated": 12, "not_verified": len(bad)},
       "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != NAME]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
