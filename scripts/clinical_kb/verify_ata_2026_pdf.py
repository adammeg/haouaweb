"""Cross-check the ATA 2026 records (transcribed from the Recommendations Tables images) against the text layer of the
publisher PDF (Thyroid 2026;36(5):481-544). Run after build_ata_thyroid_pregnancy_2026.py.

Usage: python -I verify_ata_2026_pdf.py <pdf_raw_txt> <pdf_file> <pdf_url> <out_dir>

For each record:
- text: the transcription (footnote calls written '(footnote x ...)') is searched in the PDF text; the only accepted
  differences are footnote call letters printed as superscripts in the PDF ('intervala', 'PTUa');
- grading: the PDF prints '<certainty> <strength>' or 'Good Practice Statement' right before each recommendation.
Both must match for the record to stay VERIFIED; otherwise it becomes PARTIALLY_VERIFIED with the PDF wording stored.
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter

pdf_raw, pdf_file, pdf_url, out_dir = sys.argv[1:5]
DOC_ID = "ATA-THYROID-PREG-2026"
FIRST_PAGE = 481  # journal page of PDF page 1
raw = open(pdf_raw, encoding="utf-8").read().replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'")
pages = raw.split("\f")
flat, page_start = "", []
for p in pages:
    page_start.append(len(flat)); flat += " ".join(p.split()) + " "
nmap, chars = [], []
for i, ch in enumerate(flat):
    c = re.sub(r"[^a-z0-9]", "", ch.lower())
    if c:
        chars.append(c); nmap.append(i)
cat = "".join(chars)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.replace("’", "'").lower())
strip_fn = lambda s: re.sub(r"\s*\(footnotes? [a-e](?:[,;] ?[a-e])*(?::[^()]*(?:\([^()]*\)[^()]*)*)?\)", "", s)
GRADE = re.compile(r"(Good Practice Statement|(?:Very Low|High|Moderate|Low)\s+(?:Strong|Conditional))\s*$")

path = os.path.join(out_dir, "recommendations.jsonl")
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
ata = [r for r in rows if r["source_document_id"] == DOC_ID]
stats, qc = Counter(), []
for r in ata:
    t = norm(strip_fn(r["recommendation_text"]))
    # candidate starts from several 30-char anchors, refined by local alignment; best overall similarity wins
    cands = set()
    for off in range(0, max(1, len(t) - 30), 15):
        for m in re.finditer(re.escape(t[off:off + 30]), cat):
            cands.add(max(0, m.start() - off))
    pos, best = -1, 0.0
    for c0 in cands:
        lo = max(0, c0 - 25)
        wide = cat[lo:c0 + len(t) + 25]
        sm0 = difflib.SequenceMatcher(None, t, wide, autojunk=False)
        blk = sm0.get_matching_blocks()[0]
        st0 = lo + blk.b - blk.a
        ratio = difflib.SequenceMatcher(None, t, cat[st0:st0 + len(t) + 4], autojunk=False).ratio()
        if ratio > best:
            pos, best = st0, ratio
    if pos < 0:
        stats["introuvable"] += 1
        r["extraction_status"] = "PARTIALLY_VERIFIED"
        r["verification_method"] += " | Contrôle PDF : énoncé introuvable dans la couche texte du PDF éditeur."
        qc.append(f"{r['recommendation_id']} : introuvable dans le PDF.")
        continue
    window = cat[pos:pos + len(t) + 12]
    sm = difflib.SequenceMatcher(None, t, window, autojunk=False)
    ops = [(op, t[i1:i2], window[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    # trailing extra chars of the window are not part of the statement
    while ops and ops[-1][0] == "insert" and sm.get_opcodes()[-1][0] == "insert":
        ops.pop(); break
    real = [o for o in ops if not (o[0] == "insert" and re.fullmatch(r"[a-e]{1,2}", o[2]))]
    s_flat, e_flat = nmap[pos], nmap[min(len(nmap) - 1, pos + len(t) - 1)]
    pdf_text = flat[s_flat:e_flat + 1]
    before = flat[max(0, s_flat - 70):s_flat]
    g = GRADE.search(before)
    exp = "Good Practice Statement" if r["ata_strength"] == "GPS" else f"{r['ata_certainty']} {r['ata_strength']}"
    got = " ".join(g.group(1).split()) if g else None
    page = FIRST_PAGE + max(i for i, o in enumerate(page_start) if o <= s_flat)
    r["publisher_pdf_page"] = f"p. {page}"
    r["source_page"] = f"Thyroid 36(5) p. {page} (PDF éditeur) ; Recommendations Table {int(r['recommendation_id'].split('-RT')[1][:2])}"
    r["source_url"] = pdf_url and r["source_url"]
    if not real and got == exp:
        stats["identique"] += 1
        r["extraction_status"] = "VERIFIED"
        r["verification_method"] = ("Transcription de l'image comparée à la couche texte du PDF éditeur : texte identique (hors appels de note en exposant), "
                                    f"force et certitude identiques ({got}) ; page relevée.")
    else:
        stats["écart"] += 1
        r["extraction_status"] = "PARTIALLY_VERIFIED"
        r["publisher_text"] = pdf_text
        r["publisher_grade"] = got
        diff = "; ".join(f"{op} « {a} » → « {b} »" for op, a, b in real[:6])
        r["verification_method"] = f"Contrôle PDF éditeur : écart de texte [{diff}] et/ou de cotation (transcription {exp} / PDF {got})."
        qc.append(f"{r['recommendation_id']} : écart texte [{diff}] ; cotation transcrite {exp} / PDF {got}.")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
st = {r["recommendation_id"]: r["extraction_status"] for r in ata}
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
ch = [json.loads(l) for l in open(cp, encoding="utf-8") if l.strip()]
for c in ch:
    if c["source_document_id"] == DOC_ID and c.get("recommendation_ids"):
        c["extraction_status"] = "VERIFIED" if all(st[i] == "VERIFIED" for i in c["recommendation_ids"]) else "PARTIALLY_VERIFIED"
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for c in ch:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["publisher_pdf_copy_url"] = pdf_url
        s["publisher_pdf_note"] = ("PDF éditeur (mise en page Thyroid 36(5):481-544, DOI imprimé p. 481) obtenu via une copie hébergée par un site tiers, "
                                   "le site SAGE bloquant les téléchargements automatisés ; utilisé uniquement pour la vérification.")
        s["sha256"] = hashlib.sha256(open(pdf_file, "rb").read()).hexdigest()
        s["pages_total"] = len([p for p in pages if p.strip()])
        s["counts"]["verified_against_pdf"] = sum(1 for v in st.values() if v == "VERIFIED")
        s["counts"]["partially_verified"] = sum(1 for v in st.values() if v != "VERIFIED")
        s["qc_notes"] = qc
        s["extraction_status"] = "VERIFIED" if all(v == "VERIFIED" for v in st.values()) else "PARTIALLY_VERIFIED"
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print(dict(stats))
for q in qc:
    print("QC:", q)
