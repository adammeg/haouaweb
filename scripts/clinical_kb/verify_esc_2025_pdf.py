"""Cross-check the ESC 2025 CVD & pregnancy records (transcribed from the Recommendation Table images on the OUP site)
against the text layer of the publisher PDF (Eur Heart J 2025;46(43):4462-4568). Run after build_esc_cvd_pregnancy_2025.py.

Usage: python -I verify_esc_2025_pdf.py <pdf_raw_txt> <pdf_file> <pdf_url> <out_dir>

- reference citations glued to the text in the PDF ('classificationc.44,45,47-49,54') are removed before comparison;
- footnote call letters (a-h) printed as superscripts are the only other tolerated difference;
- class and level printed right after the statement ('I C', 'IIa B') must equal esc_class / esc_level.
A record stays VERIFIED only if text and grading match; otherwise PARTIALLY_VERIFIED with the PDF wording stored.
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter

pdf_raw, pdf_file, pdf_url, out_dir = sys.argv[1:5]
DOC_ID = "ESC-CVD-PREG-2025"
raw = open(pdf_raw, encoding="utf-8").read().replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'")
pages = raw.split("\f")
CIT = re.compile(r"(?<=[a-z\.\)\]])(?<![0-9]\.)(?<!cm)(?<!mm)(?<!m)(\d{1,3}(?:[,–-]\s?\d{1,3})*)(?=[\s\.,;:)]|$)")  # citations follow a lower-case word or punctuation, not an acronym (LQTS2, MYH11)
CIT2 = re.compile(r"(?<=\. )\d{1,3}(?:[,–-]\s?\d{1,3})*(?=\s+(?:IIa|IIb|III|I)\s+[ABC]\b)")  # citation separated by a space, right before the class
flat, page_start = "", []
for p in pages:
    page_start.append(len(flat))
    flat += CIT2.sub("", CIT.sub("", " ".join(p.split()))) + " "
nmap, chars = [], []
for i, ch in enumerate(flat):
    c = re.sub(r"[^a-z0-9]", "", ch.lower())
    if c:
        chars.append(c); nmap.append(i)
cat = "".join(chars)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.replace("’", "'").lower())
strip_fn = lambda s: re.sub(r"\s*\(footnotes? [a-h](?:[,;] ?[a-h])*(?::[^()]*(?:\([^()]*\)[^()]*)*)?\)", "", s)
GR = re.compile(r"^\s*(IIa|IIb|III|I)\s+([ABC])\b")
JOURNAL = re.compile(r"ESC Guidelines (\d{4})|(\d{4}) ESC Guidelines")

path = os.path.join(out_dir, "recommendations.jsonl")
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
esc = [r for r in rows if r["source_document_id"] == DOC_ID]
stats, qc = Counter(), []
for r in esc:
    t = norm(strip_fn(r["recommendation_text"]))
    cands = set()
    for off in range(0, max(1, len(t) - 30), 15):
        for m in re.finditer(re.escape(t[off:off + 30]), cat):
            cands.add(max(0, m.start() - off))
    pos, best = -1, 0.0
    for c0 in cands:
        lo = max(0, c0 - 25)
        sm0 = difflib.SequenceMatcher(None, t, cat[lo:c0 + len(t) + 25], autojunk=False)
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
    # extend the window so trailing footnote letters are absorbed, then compare
    window = cat[pos:pos + len(t) + 6]
    sm = difflib.SequenceMatcher(None, t, window, autojunk=False)
    ops = [(op, t[i1:i2], window[j1:j2], i2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    real = [o for o in ops if not (o[0] == "insert" and re.fullmatch(r"[a-h]{1,2}", o[2])) and not (o[0] == "insert" and o[3] == len(t))]
    end_i = pos + len(t) - 1
    # last matched char of the statement in cat -> flat position
    last_b = max((b.b + b.size for b in sm.get_matching_blocks() if b.size), default=len(t))
    e_flat = nmap[min(len(nmap) - 1, pos + last_b - 1)]
    s_flat = nmap[pos]
    after = flat[e_flat + 1:e_flat + 40]
    after = re.sub(r"^[\s%\)\]\.,;:a-h]*(?:\d{1,3}(?:[,–-]\s?\d{1,3})*\s*)?", "", after)
    g = GR.match(" " + after)
    got = f"{g.group(1)} {g.group(2)}" if g else None
    exp = f"{r['esc_class']} {r['esc_level']}"
    pidx = max(i for i, o in enumerate(page_start) if o <= s_flat)
    jm = JOURNAL.search(pages[pidx])
    r["publisher_pdf_page"] = f"p. {jm.group(1) or jm.group(2)}" if jm else f"PDF p. {pidx + 1}"
    if not real and got == exp:
        stats["identique"] += 1
        r["extraction_status"] = "VERIFIED"
        r["verification_method"] = ("Transcription de l'image comparée à la couche texte du PDF éditeur : texte identique (hors appels de référence et de note), "
                                    f"classe et niveau identiques ({got}).")
    else:
        stats["écart"] += 1
        r["extraction_status"] = "PARTIALLY_VERIFIED"
        r["publisher_text"] = flat[s_flat:e_flat + 1]
        r["publisher_grade"] = got
        diff = "; ".join(f"{op} « {a} » → « {b} »" for op, a, b, _ in real[:6])
        r["verification_method"] = f"Contrôle PDF éditeur : écart de texte [{diff}] et/ou de cotation (transcription {exp} / PDF {got})."
        qc.append(f"{r['recommendation_id']} : écart texte [{diff}] ; cotation transcrite {exp} / PDF {got}.")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
st = {r["recommendation_id"]: r["extraction_status"] for r in esc}
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
ch = [json.loads(l) for l in open(cp, encoding="utf-8") if l.strip()]
for c in ch:
    if c["source_document_id"] == DOC_ID and c.get("recommendation_ids"):
        c["extraction_status"] = "VERIFIED" if all(st.get(i) == "VERIFIED" for i in c["recommendation_ids"] if i in st) else "PARTIALLY_VERIFIED"
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for c in ch:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["publisher_pdf_copy_url"] = pdf_url
        s["publisher_pdf_note"] = ("PDF éditeur (Eur Heart J 2025;46(43):4462-4568, mention « Downloaded from academic.oup.com ») diffusé par le "
                                   "North West Congenital Heart Disease Network (NHS) ; utilisé uniquement pour la vérification (OUP bloque les téléchargements automatisés).")
        s["sha256_publisher_pdf"] = hashlib.sha256(open(pdf_file, "rb").read()).hexdigest()
        s.setdefault("counts", {})["verified_against_pdf"] = sum(1 for v in st.values() if v == "VERIFIED")
        s["qc_notes"] = [q for q in s.get("qc_notes", []) if not q.startswith("Contrôle PDF")] + [f"Contrôle PDF : {q}" for q in qc]
        s["extraction_status"] = "VERIFIED" if all(v == "VERIFIED" for v in st.values()) else "PARTIALLY_VERIFIED"
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print(dict(stats))
for q in qc:
    print("QC:", q)
