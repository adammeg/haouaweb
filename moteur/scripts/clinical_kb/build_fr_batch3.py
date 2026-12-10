"""French batch 3 (21/11/2026): ANSM risk-minimisation guide « Valproate et dérivés » for health professionals, version 8
(November 2025, posted 17/12/2025) (OB-33).

Usage: python -P -E build_fr_batch3.py <batch_dir> <out_dir> [--dry]

The guide is a regulatory risk-minimisation document (conditions of the pregnancy prevention programme, role of each
professional, risks during pregnancy) laid out in boxes, columns and one decision diagram: it is not split into recommendation
records (that would require interpreting the layout). Pages 3-23 (girls / women of childbearing potential, risks during
pregnancy) are kept as one chunk per page, text in pdfplumber reading order; pages 24-26 (adolescents / men), the contents page,
the order form, references and blank note pages are left out. Text from pdftotext -raw (document order); every word checked against pdfplumber's words of the page.
Pages with boxes or drawings (rects >= 3 or curves >= 40: decision diagram, role checklists) -> PARTIALLY_VERIFIED: the words
are verified, the reading order across boxes and arrows is not.
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
NAME = "ANSM-VALPROATE-2025"
d = dict(id=NAME, soc="ANSM", pid="OB-33", dom=("Obstétrique", "Neurologie / psychiatrie et grossesse"), date="2025-11",
         title="Guide Valproate et dérivés destiné aux professionnels de santé (programme de prévention des grossesses)",
         ver="Guide ANSM, version 8, novembre 2025 (mis en ligne le 17/12/2025)",
         lic="Document de réduction des risques diffusé par l'ANSM ; licence détenue par le projet HawaeMD.",
         ref="OB-33 « ANSM – Valproate et dérivés : programme de prévention des grossesses »")
PAGES_KEPT = range(3, 24)


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‐", "-").replace("–", "-")
    s = "".join(c for c in s if not (0xF000 <= ord(c) <= 0xF0FF))
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]+", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


p = os.path.join(batch, NAME + ".pdf")
pdf = pdfplumber.open(p)
RAW = open(os.path.join(batch, NAME + ".raw.txt"), encoding="utf-8").read().split("\f")
chunks, report = [], []
for pn in PAGES_KEPT:
    page = pdf.pages[pn - 1]
    # text in document order from pdftotext -raw (pdfplumber merges side-by-side columns into one line)
    lines = [l.strip() for l in RAW[pn - 1].split("\n") if l.strip() and not re.fullmatch(r"\d{1,2}", l.strip())]
    lines = ["".join("•" if 0xF000 <= ord(ch) <= 0xF0FF else ch for ch in l) for l in lines]
    # check: every word of every line is a word printed on the page according to pdfplumber (independent extractor)
    WORDS = {norm(w["text"]) for w in page.extract_words()}
    miss = [l for l in lines if any(norm(x) and norm(x) not in WORDS and norm(x) not in norm(page.extract_text() or "") for x in l.split())]
    complex_ = len(page.rects) >= 3 or len(page.curves) >= 40
    ok = not miss and not complex_
    body = "\n".join(lines)
    parts = [body]
    if len(body) > 2900:  # split at a line boundary near the middle
        cut = body.rfind("\n", 0, len(body) // 2 + 200)
        parts = [body[:cut], body[cut + 1:]]
    for pi, part in enumerate(parts, 1):
        head = (f"ANSM 2025 - {d['title']} - page {pn}" + (f" (partie {pi})" if len(parts) > 1 else "")
                + (" ; mise en page en encadrés ou schéma : ordre de lecture à vérifier sur le PDF" if complex_ else "") + ".")
        chunks.append({"chunk_id": f"{NAME}-P{pn:02d}" + (f"-{pi}" if len(parts) > 1 else ""), "chunk_type": "regulatory_guide_page",
                       "text": head + "\n" + part, "source_society": d["soc"], "source_document_id": NAME, "document_title": d["title"],
                       "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[NAME], "source_page": f"p. {pn} (pages du PDF)",
                       "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                       "recommendation_ids": [], "clinical_question": "Valproate chez les filles, adolescentes et femmes susceptibles de procréer",
                       "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})
    report.append((pn, len(body), "complex" if complex_ else "", len(miss), miss[:1]))
# negative control: an altered line must not be found
neg = norm(re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), "11% de malformations congénitales majeures", count=1)) in norm(RAW[2])
for r in report:
    print(r)
print("chunks", len(chunks), "verified", sum(c["extraction_status"] == "VERIFIED" for c in chunks), "max", max(len(c["text"]) for c in chunks), "neg_rejected", not neg)
if DRY:
    sys.exit(0)
src = {"source_document_id": NAME, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
       "source_url": URLS[NAME], "access_date": "2026-11-21", "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
       "language": "fr", "status": "publié (document de réduction des risques)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
       "strength_convention": {"note": "Document réglementaire non gradé : versé en chunks par page, sans enregistrement de recommandation."},
       "pathology_ids": [d["pid"]], "licence_note": d["lic"], "counts": {"chunks": len(chunks)},
       "extraction_status": "PARTIALLY_VERIFIED" if any(c["extraction_status"] != "VERIFIED" for c in chunks) else "VERIFIED"}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != NAME]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print("écrit")
