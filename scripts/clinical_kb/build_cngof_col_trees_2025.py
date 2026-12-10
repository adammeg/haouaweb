"""Records for the 17 decision trees of the CNGOF CFE 2025 on abnormal cervical cytology (figures = raster images).

Usage: python -I build_cngof_col_trees_2025.py <transcription_txt> <batch_dir> <out_dir> [--dry]

- Transcription: cngof_col_2025_trees_transcription.txt (visual reading of the pages rendered at 3600 px; notation in
  its header). The text of every box is checked against an independent reader, the Windows OCR (fr-FR) of the same
  pages (col_trees/figNN.ocr.json, scripts/clinical_kb/tools/ocr_windows.ps1):
    * every word of the transcription (boxes, conditions, milestones, notes) must be found among the OCR words of the
      page, numbers and thresholds exactly;
    * every OCR word of the figure (above the caption) must be used by the transcription (no box forgotten).
  The branches (which arrow goes where) are read visually only: the records stay PARTIALLY_VERIFIED until the clinical
  reviewer validates them (clinical_review.json).
- Per-tree agreement (Delphi, 2nd round) from Tableau 2 of the article (text), checked in pdftotext.
- One record per decision path (from the situation to the final step, verbatim box texts joined by arrows), one chunk
  per tree with the whole tree and its notes.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter

trans_path, batch, out_dir = sys.argv[1:4]
DRY = "--dry" in sys.argv
DOC_ID = "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025"
URL = dict(l.split() for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip())["depistagecol2025"]
TITLE = ("Conduite à tenir devant une femme ayant une cytologie cervico-utérine anormale : actualisation des recommandations "
         "INCa après la mise en place du dépistage par le test HPV (consensus formalisé d'experts)")
VERSION = "CFE CNGOF 2025, Gynécol Obstét Fertil Sénol 2025;53:54-75 (arbres 1 à 17 : © 2024 CNGOF ; source initiale INCa 2016, non validée par l'INCa pour la version modifiée)"
LICENCE = "© 2024 CNGOF / Elsevier Masson ; source initiale © INCa 2016 ; licence détenue par le projet HawaeMD (clinical_review.json)."


def fold(s):
    s = s.replace("’", "'").replace("ﬁ", "fi").replace("1ère", "1 ère").replace("2ème", "2 ème")
    return unicodedata.normalize("NFC", s).lower()


def words(s):
    return re.findall(r"[a-zà-ÿœ0-9]+", fold(s))


# ---------------------------------------------------------------- transcription
trees, cur = [], None
for line in open(trans_path, encoding="utf-8"):
    if not line.strip() or line.startswith("#"):
        continue
    m = re.match(r"TREE (\d+) \| p\. (\d+)", line)
    if m:
        cur = {"n": int(m.group(1)), "page": int(m.group(2)), "lines": [], "notes": []}
        trees.append(cur)
        continue
    if line.startswith("~ "):
        cur["notes"].append(line[2:].strip())
        continue
    ind = (len(line) - len(line.lstrip(" "))) // 2
    t = line.strip()
    kind = {">>": "option", ">": "box", "?": "condition", "!": "notice", "=>": "ref"}
    k = next(key for key in (">>", "=>", ">", "?", "!") if t.startswith(key))
    t = t[len(k):].strip()
    ref = False
    if k == ">>" and t.startswith("=>"):
        t, ref = t[2:].strip(), True
    mm = re.search(r"\s*\[([^\]]+)\]$", t)
    ms = mm.group(1) if mm else None
    if mm:
        t = t[:mm.start()]
    cur["lines"].append({"depth": ind, "kind": kind[k], "text": t, "milestone": ms, "ref": ref or k == "=>"})
for tr in trees:  # build the tree
    stack, nodes = [], []
    for i, n in enumerate(tr["lines"]):
        n["children"] = []
        while stack and stack[-1]["depth"] >= n["depth"]:
            stack.pop()
        if stack:
            stack[-1]["children"].append(n)
        stack.append(n)
    tr["root"] = tr["lines"][0]

# ---------------------------------------------------------------- OCR check
# OCR errors adjudicated on crops of the rendered pages (19/11/2026, col_trees/adjudication*.png): the printed word is
# the one on the right. OCR_MISSED: printed words the OCR did not return (seen on the crops). OCR_NOISE: OCR tokens that
# are not text (a dashed line read as '1').
OCR_FIX = {"ian": ["1", "an"], "onction": ["jonction"], "istologiqu": ["histologique"], "p161nk4a": ["p16ink4a"]}
OCR_SPLIT = {("h", "pv"): "hpv"}
OCR_MISSED = {7: ["m6"], 15: ["m6"], 16: ["m6"], 17: ["m6", "rcp", "éliminer"]}
OCR_NOISE = {17: ["1"]}


def ocr_words(lines):
    out = []
    for l in lines:
        ws = words(l["text"])
        i = 0
        while i < len(ws):
            if i + 1 < len(ws) and (ws[i], ws[i + 1]) in OCR_SPLIT:
                out.append(OCR_SPLIT[(ws[i], ws[i + 1])]); i += 2; continue
            out += OCR_FIX.get(ws[i], [ws[i]]); i += 1
    return out



report, all_ok = {}, True
for tr in trees:
    ocr = json.load(open(os.path.join(batch, "col_trees", f"fig{tr['page']}.ocr.json"), encoding="utf-8"))
    cap = next(i for i, l in enumerate(ocr) if l["text"].startswith("Fig."))
    cap_y = ocr[cap]["words"][0]["y"]
    fig_lines = [l for l in ocr if l["words"][0]["y"] < cap_y - 5]
    o_list = ocr_words(fig_lines) + OCR_MISSED.get(tr["n"], [])
    o_list = [w for w in o_list if w not in OCR_NOISE.get(tr["n"], [])]
    o_words = Counter(o_list)
    t_texts = [n["text"] for n in tr["lines"]] + [n["milestone"] for n in tr["lines"] if n["milestone"]] + tr["notes"]
    t_words = Counter(w for s in t_texts for w in words(s))
    # each distinct word of the transcription must be read by the OCR; each OCR word must be used by the transcription
    missing = sorted(w for w in t_words if w not in o_words)
    unused = sorted(w for w in o_words if w not in t_words and not (w in ("h", "pv") and "hpv" in t_words))
    nums_t = Counter(w for w in t_words.elements() if w.isdigit())
    nums_o = Counter(w for w in o_words.elements() if w.isdigit())
    # numbers: same set (counts may differ because a repeated box is transcribed once as a reference '=>')
    num_diff = sorted(set(nums_t) ^ set(nums_o))
    ok = not missing and not unused and not num_diff
    all_ok &= ok
    report[tr["n"]] = {"ok": ok, "missing_in_ocr": missing, "ocr_words_not_transcribed": unused, "number_mismatch": num_diff,
                       "ocr_caption": ocr[cap]["text"]}
    tr["caption"] = ocr[cap]["text"]

# ---------------------------------------------------------------- Delphi agreement (Tableau 2, text)
gofs = open(os.path.join(batch, "depistagecol2025.gofs.txt"), encoding="utf-8").read().splitlines()
def bare(x):
    x = "".join(c for c in unicodedata.normalize("NFD", fold(x)) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", x)


raw = bare(open(os.path.join(batch, "depistagecol2025.raw.txt"), encoding="utf-8").read())
i0 = next(i for i, l in enumerate(gofs) if l.startswith("Arbre décisionnel Agrément"))
agree = {}
for l in gofs[i0 + 1:i0 + 18]:
    m = re.match(r"(\d+)\. (.+) (\d+)$", l)
    agree[int(m.group(1))] = {"label": m.group(2), "agreement_pct": int(m.group(3))}
j0 = next(i for i, l in enumerate(gofs) if i > i0 and l.strip() == "(min–max) (min–max)")
for k, l in enumerate(gofs[j0 + 1:j0 + 18], 1):
    m = re.match(r"(\d) \((\d)–(\d)\) (\d) \((\d)–(\d)\)$", l)
    agree[k]["validity_median"] = f"{m.group(1)} ({m.group(2)}–{m.group(3)})"
    agree[k]["clarity_median"] = f"{m.group(4)} ({m.group(5)}–{m.group(6)})"
# pdftotext prints each row of Tableau 2 on one line: number, label, agreement, validity, clarity
agree_ok = all(bare(f"{n}. {a['label']} {a['agreement_pct']} {a['validity_median']} {a['clarity_median']}") in raw
               for n, a in agree.items())

# ---------------------------------------------------------------- paths -> records, tree -> chunk
def label(n):
    t = n["text"] + (f" [{n['milestone']}]" if n["milestone"] else "")
    if n["kind"] == "condition":
        return f"si « {t} »"
    if n["kind"] == "option":
        return f"option (flèche en pointillés) : « {t} »" if not n["ref"] else f"option : voir « {t} » ci-dessus"
    if n["ref"]:
        return f"voir l'étape « {t} » ci-dessus"
    return f"« {t} »"


def paths(n, acc):
    acc = acc + [n] if n["kind"] != "notice" else acc
    kids = [c for c in n["children"] if c["kind"] != "notice"]
    if not kids:
        yield acc
    for c in kids:
        yield from paths(c, acc)


def render(n, depth=0):
    out = []
    if n["kind"] == "notice":
        out.append("  " * depth + f"Encadré : « {n['text']} »")
    else:
        out.append("  " * depth + "- " + label(n)[0].upper() + label(n)[1:])
    for c in n["children"]:
        out += render(c, depth + 1)
    return out


recs, chunks = [], []
for tr in trees:
    a = agree[tr["n"]]
    notices = [n["text"] for n in tr["lines"] if n["kind"] == "notice"]
    st = "PARTIALLY_VERIFIED"
    vm = ("Arbre décisionnel imprimé en image (p. %d du PDF) : transcription visuelle de la page rendue à 3600 px ; texte de chaque "
          "boîte contrôlé par l'OCR Windows (fr-FR), lecteur indépendant : %s. Les branches (sens des flèches) sont lues visuellement "
          "et restent à valider par le relecteur clinique." % (tr["page"], "tous les mots retrouvés dans les deux sens, nombres identiques"
                                                               if report[tr["n"]]["ok"] else "ÉCARTS, voir le rapport"))
    grade = (f"Consensus formalisé d'experts (méthode Delphi modifiée) ; arbre {tr['n']} : agrément {a['agreement_pct']} % au 2e tour, "
             f"validité médiane {a['validity_median']}, clarté médiane {a['clarity_median']} (Tableau 2 de l'article ; échelle de 1 à 9)")
    for k, pth in enumerate(paths(tr["root"], []), 1):
        steps = " → ".join(label(n) for n in pth)
        rid = f"{DOC_ID}-A{tr['n']:02d}-{k:02d}"
        recs.append({"recommendation_id": rid, "pathology_id": "ON-02", "pathology_name": "Lésions précancéreuses du col (CIN, AIS) et colposcopie",
                     "related_pathology_ids": ["ON-01"], "specialty": "Gynécologie / oncologie gynécologique", "source_society": "CNGOF",
                     "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2025",
                     "recommendation_number": f"Arbre {tr['n']}, chemin {k} (numéro de chemin attribué à l'extraction)",
                     "guideline_part": f"Arbre {tr['n']} : {tr['root']['text']}", "clinical_question": tr["caption"],
                     "recommendation_text": f"Arbre {tr['n']} – {steps}.", "recommendation_text_language": "fr",
                     "statement_type": "chemin d'arbre décisionnel",
                     "document_remark": " ".join([f"Encadré de l'arbre : « {x} »." for x in notices] + [f"Note de l'arbre : « {x} »" for x in tr["notes"]]) or None,
                     **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                          "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                          "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                          "emergency_management", "pregnancy_postpartum_specifics")},
                     "evidence_level": None, "recommendation_grade": grade, "version_tag": "2025 (actualisation des arbres INCa 2016)",
                     "supersedes": "Actualise les arbres décisionnels INCa 2016 (Conduite à tenir devant une femme ayant une cytologie cervico-utérine anormale).",
                     "summary_of_findings_ref": None, "divergences": None, "source_url": URL, "source_page": f"p. {tr['page']} (page du PDF)",
                     "source_excerpt": f"Arbre {tr['n']} : {tr['root']['text']}", "extraction_status": st, "verification_method": vm,
                     "licence_note": LICENCE})
    text = "\n".join([f"CNGOF 2025 - Cytologie cervico-utérine anormale - {tr['caption']}",
                      f"Agrément des experts : {a['agreement_pct']} % (validité {a['validity_median']}, clarté {a['clarity_median']}).",
                      "Arbre (chaque niveau d'indentation suit une flèche ; [M12], [M24]… = repère temporel imprimé en marge de la figure) :"]
                     + render(tr["root"]) + [f"Note : {x}" for x in tr["notes"]])
    chunks.append({"chunk_id": f"{DOC_ID}-A{tr['n']:02d}", "chunk_type": "decision_tree", "text": text, "source_society": "CNGOF",
                   "source_document_id": DOC_ID, "document_title": TITLE, "document_version": VERSION, "publication_date": "2025",
                   "source_url": URL, "source_page": f"p. {tr['page']}", "domain": "Gynécologie", "specialty": "Gynécologie / oncologie gynécologique",
                   "pathology_id": "ON-02", "pathology_name": "Lésions précancéreuses du col (CIN, AIS) et colposcopie",
                   "recommendation_ids": [r["recommendation_id"] for r in recs if r["recommendation_id"].startswith(f"{DOC_ID}-A{tr['n']:02d}-")],
                   "clinical_question": tr["caption"], "language": "fr", "extraction_status": "PARTIALLY_VERIFIED"})

src = {"source_document_id": DOC_ID, "source_society": "CNGOF", "document_title": TITLE, "document_version": VERSION,
       "publication_date": "2025", "source_url": URL, "landing_url": "https://cngof.fr/rpc/", "access_date": "2026-11-19",
       "sha256": hashlib.sha256(open(os.path.join(batch, "depistagecol2025.pdf"), "rb").read()).hexdigest(), "language": "fr",
       "status": "listé sur cngof.fr/rpc au 19/11/2026 (« Reco dépistage col GOFS 2025 »)",
       "referential_annex_a_entry": "ON-01 et ON-02 « CNGOF – RPC Dépistage du cancer du col de l'utérus (2025) » : le fichier lié est ce CFE",
       "strength_convention": {"note": "Consensus formalisé d'experts, méthode Delphi modifiée en 2 tours ; agrément, validité et clarté de chaque arbre au Tableau 2 de l'article (scores de 1 à 9)."},
       "pathology_ids": ["ON-01", "ON-02"],
       "ocr_adjudication": {"fix": OCR_FIX, "split": {" ".join(k): v for k, v in OCR_SPLIT.items()}, "missed": OCR_MISSED,
                            "noise": OCR_NOISE, "transcription_corrected": "arbre 2 : « reflexe » (et non « réflexe »), relevé par l'OCR et confirmé sur l'image"},
       "counts": {"decision_trees": len(trees), "paths": len(recs), "ocr_checked_trees": sum(r["ok"] for r in report.values()), "chunks": len(chunks)},
       "scope_note": ("Les recommandations sont 17 arbres décisionnels imprimés en image. Textes des boîtes contrôlés par OCR indépendant ; "
                      "structure des branches lue visuellement, à valider par le relecteur clinique."),
       "licence_note": LICENCE, "extraction_status": "PARTIALLY_VERIFIED"}
failed = [{"source_document_id": DOC_ID, "element": "17 arbres décisionnels : structure des branches", "source_page": "pp. 6-22",
           "status": "PARTIALLY_VERIFIED", "reason": ("Textes des boîtes vérifiés par OCR (lecteur indépendant) ; branches lues visuellement "
                                                      "(un seul lecteur) : validation clinique demandée avant de passer en VERIFIED."),
           "source_url": URL}]

print(json.dumps({k: v for k, v in report.items() if not v["ok"]}, ensure_ascii=False, indent=1))
print("arbres OK OCR :", sum(r["ok"] for r in report.values()), "/", len(trees), "| chemins :", len(recs), "| agrément Tableau 2 vérifié :", agree_ok)
if DRY or not all_ok or not agree_ok:
    sys.exit(0 if DRY else 1)


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", failed)
print("écrit")
