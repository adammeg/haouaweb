"""Réseau de Périnatalité Occitanie (RPO) – Référentiel « Cardiopathie et grossesse », version 1 (2025, validé par le conseil
scientifique RPO le 20/02/2026), PDF déposé par le responsable du projet le 04/12/2026 (OB-25).

Usage: python -P -E build_rpo_cardio.py <batch_dir> <out_dir> [--dry]

Regional, non-graded protocol (orientation, follow-up, delivery planning, emergencies, mWHO classification tables): one chunk per
page (same method as build_fr_batch3.py). Text from pdftotext -raw (document order); every word checked against pdfplumber's
words of the page; pages with boxes, tables or drawings (rects >= 3 or curves >= 40) -> PARTIALLY_VERIFIED (words verified,
reading order across cells not).
Pages kept: 4-8, 11-19, 26-32. Left out: title page, contents and list of references (1-3), regional organisation and contact
lists (9, 33-34). Pages 20-25 and 35-40 are images only (flowcharts, delivery form, SFAR sheet): not transcribed.
"""
import hashlib, json, os, re, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
NAME = "RPO-CARDIO-GROSSESSE-2025"
URL = "https://www.perinatalite-occitanie.fr/"
TITLE = "Référentiel « Cardiopathie et grossesse »"
VER = "Version n° 1 (2025), validée par le conseil scientifique RPO le 20/02/2026 ; révision tous les 5 ans"
LIC = ("Référentiel régional diffusé sur perinatalite-occitanie.fr ; PDF fourni par le responsable du projet le 04/12/2026 ; "
       "licence détenue par le projet HawaeMD (clinical_review.json).")
PAGES_KEPT = [4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 16, 17, 18, 19, 26, 27, 28, 29, 30, 31, 32]
FOOT = "Référentiel Cardiopathie et grossesse– Réseau de Périnatalité"


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‐", "-").replace("–", "-")
    s = "".join(c for c in s if not (0xF000 <= ord(c) <= 0xF0FF))
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]+", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


p = os.path.join(batch, "rpo_cardio.pdf")
pdf = pdfplumber.open(p)
RAW = open(os.path.join(batch, "rpo_cardio.raw.txt"), encoding="utf-8").read().split(chr(12))
chunks, report = [], []
for pn in PAGES_KEPT:
    page = pdf.pages[pn - 1]
    lines = [l.strip() for l in RAW[pn - 1].split("\n") if l.strip() and not re.fullmatch(r"\d{1,2}", l.strip()) and not l.strip().startswith(FOOT)]
    lines = ["".join("•" if 0xF000 <= ord(ch) <= 0xF0FF else ch for ch in l) for l in lines]
    WORDS = {norm(w["text"]) for w in page.extract_words()}
    PT = norm(page.extract_text() or "")
    miss = [l for l in lines if any(norm(x) and norm(x) not in WORDS and norm(x) not in PT for x in l.split())]
    complex_ = len(page.rects) >= 3 or len(page.curves) >= 40
    ok = not miss and not complex_
    body = "\n".join(lines)
    parts = [body]
    while any(len(x) > 2900 for x in parts):
        x = max(parts, key=len)
        i = parts.index(x)
        cut = x.rfind("\n", 0, len(x) // 2 + 200)
        parts[i:i + 1] = [x[:cut], x[cut + 1:]]
    for pi, part in enumerate(parts, 1):
        head = (f"RPO 2025 - {TITLE} - page {pn}" + (f" (partie {pi})" if len(parts) > 1 else "")
                + (" ; mise en page en tableau, encadrés ou schéma : ordre de lecture à vérifier sur le PDF" if complex_ else "") + ".")
        chunks.append({"chunk_id": f"{NAME}-P{pn:02d}" + (f"-{pi}" if len(parts) > 1 else ""), "chunk_type": "regional_protocol_page",
                       "text": head + "\n" + part, "source_society": "Réseau de Périnatalité Occitanie", "source_document_id": NAME,
                       "document_title": TITLE, "document_version": VER, "publication_date": "2026-02", "source_url": URL,
                       "source_page": f"p. {pn} (pages du PDF)", "domain": "Obstétrique", "specialty": "Cardiologie et grossesse",
                       "pathology_id": "OB-25", "pathology_name": PATH["OB-25"]["title"], "recommendation_ids": [],
                       "clinical_question": "Cardiopathie et grossesse : orientation, suivi, accouchement, urgences (protocole régional)",
                       "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})
    report.append((pn, len(body), "complex" if complex_ else "", len(miss), miss[:1]))
# negative control: a line with an altered number must not be found in either reader
probe = next(l for l in RAW[3].split("\n") if re.search(r"\d", l) and len(l) > 30)
alt = re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), probe, count=1)
assert norm(probe) in norm(RAW[3])
neg_rejected = norm(alt) not in norm(RAW[3]) and norm(alt) not in norm(pdf.pages[3].extract_text() or "")
for r in report:
    print(r)
print("chunks", len(chunks), "verified", sum(c["extraction_status"] == "VERIFIED" for c in chunks), "max", max(len(c["text"]) for c in chunks),
      "neg_rejected", neg_rejected)
assert neg_rejected and max(len(c["text"]) for c in chunks) < 3700
if DRY:
    sys.exit(0)
src = {"source_document_id": NAME, "source_society": "Réseau de Périnatalité Occitanie", "document_title": TITLE, "document_version": VER,
       "publication_date": "2026-02", "source_url": URL, "access_date": "2026-12-04", "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
       "pages_total": len(pdf.pages), "language": "fr", "status": "version 1, validée le 20/02/2026 (protocole régional, non opposable)",
       "referential_annex_a_entry": "Document non cité par le référentiel ; ajouté à la demande du responsable du projet (protocole régional fondé sur l'ESC 2025)",
       "strength_convention": {"note": "Protocole régional non gradé : versé en chunks par page, sans enregistrement de recommandation."},
       "pathology_ids": ["OB-25"], "licence_note": LIC, "counts": {"chunks": len(chunks)},
       "qc_notes": ["Pages d'organisation régionale et de contacts (9, 33-34) non versées."],
       "extraction_status": "PARTIALLY_VERIFIED" if any(c["extraction_status"] != "VERIFIED" for c in chunks) else "VERIFIED"}
failed = [{"source_document_id": NAME, "element": ("Pages en image : algorithmes défaillance cardiaque, IDM et arrêt cardiaque par hémi-région (p. 20-25), "
                                                   "fiche de recommandations pour l'accouchement et recommandations SFAR (p. 35-40)"),
           "source_page": "p. 20-25, 35-40", "status": "PARTIALLY_VERIFIED",
           "reason": "Images non transcrites (transcription, contrôle OCR et validation clinique nécessaires).", "source_url": URL}]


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
upsert("failed_extractions.jsonl", failed)
print("écrit")
