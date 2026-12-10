"""ATA 2026 thyroid & pregnancy guideline: the 6 'Boxes' (practical considerations), from the publisher PDF text layer.

Usage: python -I build_ata_boxes_2026.py <pdf_raw_txt> <pdf_layout_txt> <pdf_url> <out_dir>

Boxes are practical guidance, not graded recommendations: they become information chunks (chunk_type 'practical_box')
linked to the recommendation tables on the same topic, never recommendation records.
- box boundaries (raw text): from 'Box n.' to the first page header, bare page number or 'Level #' (start of a
  recommendation table printed on the same page);
- the PDF raw text glues some words ('emergenciesduring'); a glued token is split only where the layout text of the same
  PDF has the two words side by side;
- check: every rebuilt paragraph, without spaces (and doubled letters squashed, a known layout-mode artefact), is found in
  the layout text (VERIFIED), else PARTIALLY_VERIFIED.
Run after build_ata_thyroid_pregnancy_2026.py (idempotent: previous BOX chunks are replaced).
"""
import json, os, re, sys

raw_path, lay_path, pdf_url, out_dir = sys.argv[1:5]
DOC_ID = "ATA-THYROID-PREG-2026"
FIRST_PAGE = 481
LINKS = {1: [1], 2: [4, 5, 6, 7, 8], 3: [9], 4: [11], 5: [13, 15], 6: [15, 17, 18]}
TITLE_FR = {1: "Définitions des anomalies du bilan thyroïdien pendant la grossesse", 2: "Infertilité et traitements de l'infertilité",
            3: "Hypothyroïdie avant et pendant la grossesse", 4: "Anticorps anti-thyroglobuline et autres signes d'auto-immunité",
            5: "Dosage de la (F)T3 dans l'hyperthyroïdie gestationnelle", 6: "Hyperthyroïdie non contrôlée et crise aiguë thyrotoxique"}
fix = lambda s: s.replace("ﬁ", "fi").replace("ﬂ", "fl")
raw_pages = fix(open(raw_path, encoding="utf-8").read()).split("\f")
lay = fix(open(lay_path, encoding="utf-8").read())
lay_words = lay.split()
lay_tokens = set(lay_words)
lay_bigrams = set(zip(lay_words, lay_words[1:]))
squash = lambda x: re.sub(r"(.)(?=\1)", "", re.sub(r"\s+", "", x))  # layout mode sometimes drops a doubled letter (wil, suficient): runs of a repeated character are reduced to one on both sides
lay_norm = squash(lay)
HDR = re.compile(r"^(PRECONCEPTION, PREGNANCY, AND POSTPARTUM THYROID GUIDELINES \d+|\d+ KOREVAAR ET AL\.|\d{3}|Level #)$")


def unglue(tok):
    if tok in lay_tokens:
        return tok
    for i in range(2, len(tok) - 1):
        if (tok[:i], tok[i:]) in lay_bigrams:
            return tok[:i] + " " + tok[i:]
    return tok


lines, where = [], []
for pi, p in enumerate(raw_pages):
    for l in p.split("\n"):
        lines.append(l.strip()); where.append(pi)
starts = [i for i, l in enumerate(lines) if re.match(r"^Box \d+\. ", l)]
base = next(json.loads(l) for l in open(os.path.join(out_dir, "clinical_chunks.jsonl"), encoding="utf-8") if json.loads(l)["source_document_id"] == DOC_ID)
rec_ids = [json.loads(l)["recommendation_id"] for l in open(os.path.join(out_dir, "recommendations.jsonl"), encoding="utf-8") if f'"{DOC_ID}-RT' in l]
chunks, report = [], []
for s in starts:
    e = next(i for i in range(s + 1, len(lines)) if HDR.match(lines[i]) or re.match(r"^Box \d+\. ", lines[i]))
    n = int(re.match(r"^Box (\d+)\.", lines[s]).group(1))
    title = lines[s]
    items, cur = [], ""
    for l in lines[s + 1:e]:
        if not l:
            continue
        l = " ".join(unglue(t) for t in l.split())
        if re.match(r"^(•|o )", l) or (cur and re.match(r"^\(?[A-Z][A-Za-z0-9()/-]*\)?, [a-z]", l)):  # bullet / abbreviation line
            if cur:
                items.append(cur)
            cur = l
        else:
            cur = (cur + " " + l).strip() if cur else l
    if cur:
        items.append(cur)
    items = [re.sub(r"(\w)- (\w)", r"\1-\2", re.sub(r"\s+", " ", it)) for it in items]
    ok = [squash(it) in lay_norm for it in items]
    for it, k in zip(items, ok):
        if not k:
            print("  NON RETROUVÉ (Box %d) :" % n, it[:160])
    pages = sorted({FIRST_PAGE + where[i] for i in range(s, e)})
    linked = [r for r in rec_ids if int(r.split("-RT")[1][:2]) in LINKS[n]]
    text = (f"ATA 2026 - Thyroïde, préconception, grossesse et post-partum - {title} ({TITLE_FR[n]}). "
            "Encadré de considérations pratiques (non gradé, ce n'est pas une recommandation).\n" + "\n".join(items))
    chunks.append({**{k: base[k] for k in ("source_society", "source_document_id", "document_title", "document_version", "publication_date", "domain",
                                         "specialty", "pathology_id", "pathology_name")},
                   "chunk_id": f"{DOC_ID}-BOX{n}", "chunk_type": "practical_box", "text": text, "source_url": [base["source_url"], pdf_url],
                   "source_page": ", ".join(f"p. {p}" for p in pages) + " (PDF éditeur)", "recommendation_ids": linked,
                   "clinical_question": f"Encadré {n} : {TITLE_FR[n]}", "language": "en+fr",
                   "verification": f"{sum(ok)}/{len(ok)} paragraphes retrouvés dans le texte du PDF",
                   "extraction_status": "VERIFIED" if all(ok) else "PARTIALLY_VERIFIED"})
    report.append((n, len(items), sum(ok), len(text), pages))
assert [c["chunk_id"] for c in chunks] == [f"{DOC_ID}-BOX{i}" for i in range(1, 7)], [c["chunk_id"] for c in chunks]
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
keep = [l.rstrip("\n") for l in open(cp, encoding="utf-8") if l.strip() and not json.loads(l)["chunk_id"].startswith(f"{DOC_ID}-BOX")]
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s_ in sd:
    if s_["source_document_id"] == DOC_ID:
        s_["counts"]["practical_boxes"] = len(chunks)
        s_["access_note"] = s_["access_note"].replace("Boxes 1-4 (considérations pratiques) non extraites.", "Boxes 1-6 (considérations pratiques) extraites en chunks d'information non gradés.")
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s_ in sd:
        f.write(json.dumps(s_, ensure_ascii=False) + "\n")
for r in report:
    print("Box %d : %d paragraphes, %d vérifiés, %d car., pages %s" % r)
