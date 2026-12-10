"""ESC 2025 CVD & pregnancy: information tables (not recommendations) from the publisher PDF.

Usage: python -P -E build_esc_info_tables_2025.py <esc_pdf> <esc_raw_txt> <page49_png_3600px> <out_dir>
(-P -E rather than -I: pdfplumber is installed in the user site-packages.)

Tables handled (chunk_type 'information_table'; they inform but are not graded recommendations):
  6  mWHO 2.0 classification of maternal cardiovascular risk (p. 4476-4478)  - pdfplumber grid + row labels by position
  11 LMWH dosing regimens (p. 4490)                                         - pdfplumber grid + row labels by position
  13 Reasons for antepartum/post-partum thromboprophylaxis (p. 4510)        - answers are pictograms: colour of each
     cell measured on the rendered page (legend printed under the table: green thumb = yes, red = no, grey = individualise)
  14 Hypertensive disorders of pregnancy, 15 Risk factors for pre-eclampsia  - single-column lists, raw text block
Checks: every grid cell is found verbatim (normalised) in the raw text of the same PDF, and the cells of each row appear
in left-to-right order in that text; list tables are found verbatim in the pdfplumber page text; table 13 cells must be
unambiguous in colour. Tables 7-10 and 12 are not structured (row labels cannot be attached reliably).
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber
from PIL import Image

pdf_path, raw_path, png49, out_dir = sys.argv[1:5]
DOC_ID = "ESC-CVD-PREG-2025"
PDF_URL = "https://www.northwestchdnetwork.nhs.uk/wp-content/uploads/2025/12/ESC-Guidelines-for-the-management-of-CVD-in-Pregnancy-2025.pdf"
pdf = pdfplumber.open(pdf_path)
raw = open(raw_path, encoding="utf-8").read()
RAW_PAGES = raw.split(chr(12))
norm = lambda s: re.sub(r"[^a-z0-9%<>≥≤]", "", (s or "").lower())
RAWN = norm(raw)
CLASSES = ["mWHO 2.0 I", "mWHO 2.0 II", "mWHO 2.0 II–III", "mWHO 2.0 III", "mWHO 2.0 IV"]
qc, chunks = [], []
rec = [json.loads(l) for l in open(os.path.join(out_dir, "recommendations.jsonl"), encoding="utf-8") if f'"{DOC_ID}-RT' in l]
ids_of = lambda *tabs: [r["recommendation_id"] for r in rec if int(r["recommendation_id"].split("-RT")[1][:2]) in tabs]
base = next(json.loads(l) for l in open(os.path.join(out_dir, "clinical_chunks.jsonl"), encoding="utf-8") if json.loads(l)["source_document_id"] == DOC_ID)


def journal_page(pn):
    m = re.search(r"(?:ESC Guidelines (\d{4})|(\d{4}) ESC Guidelines)", RAW_PAGES[pn - 1])
    return m.group(1) or m.group(2) if m else f"PDF {pn}"


def clean(c):
    return re.sub(r"\s+", " ", (c or "").replace("\n", " ")).strip()


def grid(pn, min_rows=3):
    """main table of the page: rows of (left label, cells) with labels attached by vertical position"""
    pg = pdf.pages[pn - 1]
    t = max((t for t in pg.find_tables() if len(t.rows) >= min_rows), key=lambda t: len(t.rows))
    words = [w for w in pg.extract_words() if w["x1"] < t.bbox[0] - 2]
    out = []
    for row, cells in zip(t.rows, t.extract()):
        top, bottom = row.bbox[1], row.bbox[3]
        lab = " ".join(w["text"] for w in words if top - 1 <= (w["top"] + w["bottom"]) / 2 <= bottom + 1)
        out.append((lab, [clean(c) for c in cells]))
    return out


def check_row(cells, where, page):
    """each cell found verbatim in the raw text of its page (or the next one), the cells of a row in left-to-right order:
    every cell is searched after the previous one, so repeated texts ('Local hospital') are matched in sequence"""
    hay = norm(RAW_PAGES[page - 1] + " " + (RAW_PAGES[page] if page < len(RAW_PAGES) else ""))
    p = 0
    for c in cells:
        if not c or c in ("—",):
            continue
        q = hay.find(norm(c), p)
        if q < 0:
            msg = "introuvable" if hay.find(norm(c)) < 0 else "hors de l'ordre gauche-droite"
            qc.append(f"{where} : cellule {msg} dans le texte du PDF : « {c[:60]} »"); return False
        p = q + len(norm(c))
    return True


def raw_block(start, end_marker="© ESC 2025"):
    i = next(m.start() for m in re.finditer(re.escape(start), raw) if not re.match(r" ?\.{3}", raw[m.end():m.end() + 4]))  # skip table-of-contents entry
    j = raw.index(end_marker, i)
    return raw[i:j], raw[j + len(end_marker):]


def notes_after(start, stop_pat=r"\n(?:ESC Guidelines \d{4}|\d{4} ESC Guidelines|Recommendation Table \d+|Downloaded from|Table \d+ )"):
    _, rest = raw_block(start)
    return clean(re.split(stop_pat, rest)[0])


def chunk(cid, title, text, pages, ids, ok, extra=None):
    chunks.append({**{k: base[k] for k in ("source_society", "source_document_id", "document_title", "document_version", "publication_date", "domain",
                                         "specialty", "pathology_id", "pathology_name")},
                   "chunk_id": f"{DOC_ID}-{cid}", "chunk_type": "information_table", "text": text, "source_url": [base["source_url"], PDF_URL],
                   "source_page": ", ".join(f"p. {journal_page(p)}" for p in pages) + " (PDF éditeur)", "recommendation_ids": ids,
                   "clinical_question": title, "language": "en+fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", **(extra or {})})


# ---------- Table 6 (mWHO 2.0) ----------
HEAD6 = ("ESC 2025 - Tableau 6 (information, non gradé) : classification mWHO 2.0 du risque cardiovasculaire maternel. "
         "Colonnes : " + " | ".join(CLASSES) + ".")
sections, cur, ok6 = [], None, True
for pn in (16, 17):
    for lab, cells in grid(pn):
        data = cells[-5:]
        study = cells[0] if len(cells) == 6 else ""
        if data == CLASSES:
            continue
        if data[0] and not any(data[1:]) and not study:  # category heading row ('Diagnosis' is the block label on the left)
            cur = {"name": data[0], "rows": []}; sections.append(cur); continue
        ok6 &= check_row(data, f"Tableau 6 p{pn} {study or lab or cur['name']}", pn)
        if study:  # 'Average maternal cardiac event rates' block: one row per source study
            if not sections or sections[-1]["name"] != "Average maternal cardiac event rates (note a)":
                sections.append({"name": "Average maternal cardiac event rates (note a)", "rows": []})
            sections[-1]["rows"].append((study, data)); cur = None
        elif lab and pn == 17:
            sections.append({"name": lab, "rows": [("", data)]}); cur = None
        else:
            cur["rows"].append(("", data))
care = []
for lab, cells in grid(18):
    if cells[-5:] == CLASSES:
        continue
    ok6 &= check_row(cells[-5:], f"Tableau 6 p18 {lab}", 18)
    care.append((lab, cells[-5:]))
carpreg = [clean(c) for c in next(t for t in pdf.pages[16].find_tables() if len(t.rows) == 1).extract()[0]]
ok6 &= check_row(carpreg, "Tableau 6 CARPREG II", 17)
fmt = lambda data: " | ".join(f"{CLASSES[i].replace('mWHO 2.0 ', '')} : {d or '—'}" for i, d in enumerate(data))
diag = [s for s in sections if s["name"] in ("Ventricular (dys)function + pulmonary hypertension", "Arrhythmias", "Cardiomyopathy", "Congenital heart disease")]
diag2 = [s for s in sections if s["name"] in ("Valvular heart disease", "Aortopathy", "Acquired + coronary heart disease + other")]
other = [s for s in sections if s not in diag and s not in diag2]
assert len(diag) == 4 and len(diag2) == 3, [s["name"] for s in sections]
for k, (grp, pages) in enumerate(((diag, [16]), (diag2, [17])), 1):
    body = "\n".join(f"- Diagnostic - {s['name']} : " + " ; ".join(fmt(d) for _, d in s["rows"]) for s in grp)
    chunk(f"T6-{k}", "Classification mWHO 2.0 (Tableau 6) - diagnostics", f"{HEAD6} Partie {k}/4 : diagnostics.\n{body}", pages, ids_of(1), ok6)
risk = "\n".join(f"- {s['name']} : " + " ; ".join((f"{l} : " if l else "") + fmt(d) for l, d in s["rows"]) for s in other)
risk = risk.replace("- Risk :", "- Risque (Risk) :")
care_txt = "\n".join(f"- {lab} : {fmt(d)}" for lab, d in care)
notes6 = notes_after("Location of delivery Local hospital Local hospital")
i6 = notes6.index("aDefinition of cardiac events")
abbr6, fn6 = notes6[:i6].strip(), notes6[i6:].strip()
chunk("T6-3", "Classification mWHO 2.0 (Tableau 6) - niveau de risque et taux d'événements",
      f"{HEAD6} Partie 3/4 : niveau de risque et taux moyens d'événements cardiaques maternels.\n{risk}\n"
      f"- CARPREG II (intégré à l'estimation, note b) : {carpreg[0]} ; {carpreg[1]}\n"
      "Notes : " + fn6.replace("aDefinition", "a : Definition").replace(" bEstimation", " b : Estimation"), [17], ids_of(1), ok6)
chunk("T6-4", "Classification mWHO 2.0 (Tableau 6) - organisation des soins",
      f"{HEAD6} Partie 4/4 : organisation des soins selon la classe mWHO 2.0.\n{care_txt}\nAbréviations du tableau : {abbr6}", [18], ids_of(1), ok6)

# ---------- Table 11 (LMWH dosing) ----------
rows11 = grid(30, min_rows=3)
head11 = rows11[0][1]
ok11 = all(check_row(c, f"Tableau 11 {l}", 30) for l, c in rows11[1:])
labels11 = [l for l, _ in rows11[1:]]
assert len(rows11) == 4 and all(labels11), rows11
txt11 = "\n".join(f"- {l} : " + " | ".join(f"{h} : {c}" for h, c in zip(head11, cells)) for l, cells in rows11[1:])
chunk("T11", "Posologies des HBPM (Tableau 11)", "ESC 2025 - Tableau 11 (information, non gradé) : schémas posologiques des héparines de bas poids moléculaire "
      "couramment utilisées.\n" + txt11 + "\nAbréviations : " + notes_after("Table 11 Dosing regimens for the commonly used low-molecular-weight heparins"), [30], ids_of(11, 19), ok11)

# ---------- Table 13 (pictograms) ----------
pg49 = pdf.pages[48]
t13 = max(pg49.find_tables(), key=lambda t: len(t.rows))
img = Image.open(png49).convert("RGB")
sc = img.width / float(pg49.width)
words = [w for w in pg49.extract_words() if w["x1"] < t13.bbox[0] - 2]


def pictogram(bbox):
    x0, y0, x1, y1 = [int(v * sc) for v in bbox]
    cnt = Counter()
    for x in range(x0, x1, 2):
        for y in range(y0, y1, 2):
            r, g, b = img.getpixel((x, y))
            if g > r + 50 and g > b + 50:
                cnt["oui"] += 1
            elif r > g + 80 and r > b + 80:
                cnt["non"] += 1
            elif max(r, g, b) - min(r, g, b) < 18 and 50 < r < 130:
                cnt["à individualiser"] += 1
    best = cnt.most_common(2)
    if not best or best[0][1] < 30 or (len(best) > 1 and best[1][1] > best[0][1] / 4):
        return None, dict(cnt)
    return best[0][0], dict(cnt)


rows13, ok13 = [], True
for row, cells in list(zip(t13.rows, t13.extract()))[1:]:
    top, bottom = row.bbox[1], row.bbox[3]
    lab = " ".join(w["text"] for w in words if top - 1 <= (w["top"] + w["bottom"]) / 2 <= bottom + 1)
    res = []
    for cb, ctext in zip(row.cells, cells):
        v, cnt = pictogram(cb)
        if v is None:
            ok13 = False; qc.append(f"Tableau 13 {lab} : pictogramme ambigu {cnt}")
        res.append((v or "?") + (f" (note {clean(ctext)})" if clean(ctext) else ""))
    if norm(lab) not in RAWN:
        ok13 = False; qc.append(f"Tableau 13 : libellé introuvable « {lab} »")
    rows13.append((lab, res))
assert len(rows13) == 10, len(rows13)
legend = "= yes; = no; = no clear evidence to administer or not—to be individualized."
ok13 &= norm(legend) in RAWN
fn13 = re.search(r"aWith family history of VTE.*?bWith history of VTE or pregnancy loss\.", raw, re.S).group(0)
txt13 = "\n".join(f"- {l} : anté-partum {a} | post-partum {p}" for l, (a, p) in rows13)
chunk("T13", "Indications de la thromboprophylaxie anté- et post-partum (Tableau 13)",
      "ESC 2025 - Tableau 13 (information, non gradé) : raisons d'une thromboprophylaxie anté-partum / post-partum selon la situation médicale. "
      "Réponses données par pictogrammes (légende imprimée : pouce vert = oui ; pouce rouge = non ; pouce gris = pas de preuve claire, à individualiser), "
      "lues par mesure de couleur sur la page rendue.\n" + txt13 + "\nNotes : " + clean(fn13).replace("aWith", "a : With").replace(" bWith", " b : With") +
      " Adapté de Nichols et al. (CC BY-NC-ND).", [49], ids_of(11), ok13, {"pictogram_check": f"{sum(1 for _, r in rows13 for x in r if not x.startswith('?'))}/20"})

# ---------- Tables 14 and 15 (lists) ----------
for n, start, pn, title, links in ((14, "Table 14 Hypertensive disorders of pregnancy", 55, "Troubles hypertensifs de la grossesse (Tableau 14)", (13,)),
                                   (15, "Table 15 Risk factors for pre-eclampsia", 56, "Facteurs de risque de prééclampsie (Tableau 15)", (13,))):
    block, _ = raw_block(start)
    body = "\n".join(clean(l) for l in block.split("\n")[1:] if l.strip())
    page_txt = norm(" ".join((pdf.pages[p - 1].extract_text() or "") for p in (pn, pn + 1)))
    # line by line: pdfplumber interleaves a half-width table with the neighbouring text column
    missing = [l for l in body.split("\n") if norm(l) not in page_txt]
    ok = not missing
    if not ok:
        qc.append(f"Tableau {n} : {len(missing)} ligne(s) non retrouvée(s) dans le texte pdfplumber : {missing[:3]}")
    chunk(f"T{n}", title, f"ESC 2025 - {start} (information, non gradé).\n{body}\nSource et abréviations : {notes_after(start)}", [pn], ids_of(*links), ok)

assert all(len(c["text"]) < 3700 for c in chunks), [(c["chunk_id"], len(c["text"])) for c in chunks]
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
keep = [l.rstrip("\n") for l in open(cp, encoding="utf-8") if l.strip() and not re.match(rf"{DOC_ID}-T\d", json.loads(l)["chunk_id"])]
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["counts"]["information_table_chunks"] = len(chunks)
        s["info_tables_note"] = ("Tableaux d'information 6, 11, 13, 14 et 15 extraits du PDF éditeur (pdfplumber + contrôle sur le texte brut ; tableau 13 par couleur des "
                                 "pictogrammes, page rendue SHA-256 " + hashlib.sha256(open(png49, "rb").read()).hexdigest()[:16] + "). Tableaux 7-10 et 12 non structurés.")
        s["qc_notes"] = [q for q in s.get("qc_notes", []) if not q.startswith("Tableaux d'information")] + [f"Tableaux d'information : {q}" for q in qc]
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
for c in chunks:
    print(c["chunk_id"], c["extraction_status"], len(c["text"]), c["source_page"])
for q in qc:
    print("QC:", q)
