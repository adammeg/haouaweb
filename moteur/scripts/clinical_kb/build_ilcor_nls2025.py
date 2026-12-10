"""Build verified records for the ILCOR 2025 Neonatal Life Support CoSTR (author manuscript, line-numbered), PDF supplied by the
project lead (04/12/2026).

Usage: python -P -E build_ilcor_nls2025.py <batch_dir> <out_dir> [--dry] [--show]

batch_dir = data/clinical_kb/sources/_lot4_batch: ilcor_nls2025.pdf + ilcor_nls2025.raw.txt (pdftotext -raw, second reader).
Rules:
- lines rebuilt with pdfplumber; the line numbers of the manuscript (left margin) and the running head ('Liley N') are
  dropped; headings = rows printed in bold (small capitals are merged with their 12 pt initial on the same row);
- a block starts at 'Treatment Recommendation(s) (year…)' and ends at the next heading or at the next sub-part
  (Justification…, Task Force Insights, Knowledge Gaps…); blocks marked 'Superseded' are not extracted;
- one record per statement ending with its printed certainty in brackets: '(strong recommendation, moderate-certainty
  evidence)', '(weak recommendation, very low-certainty evidence)' or '(good practice statement)'. The strength goes to
  recommendation_grade, the certainty of evidence to evidence_level (GRADE, both printed);
- a lead-in sentence of the task force ending with a colon ('…the following statement was justified:') is not part of
  the statement and is kept in document_remark;
- every statement is verified in pdftotext -raw (line numbers removed, alphanumeric normalisation).
"""
import hashlib, json, os, re, sys
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
DOC = "ILCOR-NLS-COSTR-2025"
TITLE = "2025 International Liaison Committee on Resuscitation Consensus on Science With Treatment Recommendations – Neonatal Life Support"
LIC = "© ILCOR ; PDF fourni par le responsable du projet le 04/12/2026 ; licence détenue par le projet HawaeMD (clinical_review.json)."
URL = "https://www.ilcor.org/"
STOP = re.compile(r"^(Justification and Evidence|Justification|Task Force Insights|Knowledge Gaps|Consensus on Science|Evidence Update|"
                  r"Population, Intervention|Implementation|Values and Preferences|Evidence-to-Decision|Rationale|Treatment Recommendations? \(|"
                  r"Table \d|Figure \d|Scoping Review|Systematic Review|Evidence Summary)")
GR = re.compile(r"\((strong|weak|conditional) recommendation,\s*([a-z][a-z \-–]*?)[\-–]?\s*certainty evidence\)\.?|\((good practice statement)\)\.?", re.I)


def clean(s):
    return s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", clean(s).lower())


def lines_of(pdf):
    L = []
    for pno, page in enumerate(pdf.pages, 1):
        cs = [c for c in page.chars if c["x0"] > 60 and c["top"] > 50 and c["top"] < page.height - 40]
        rows = []
        for c in sorted(cs, key=lambda c: (round(c["top"]), c["x0"])):
            # a subscript ('CO2', smaller and lower) stays on the row of the text it belongs to
            if rows and (abs(c["top"] - rows[-1][0]["top"]) <= 3 or (c["size"] < 10 and 0 < c["top"] - rows[-1][0]["top"] <= 6)):
                rows[-1].append(c)
            else:
                rows.append([c])
        for r in rows:
            r.sort(key=lambda c: c["x0"])
            t, prev = "", None
            for c in r:
                if c["text"].isspace():
                    if t and not t.endswith(" "):
                        t += " "
                    prev = None
                    continue
                if prev is not None and c["x0"] - prev["x1"] > 0.2 * min(c["size"], prev["size"]) and not t.endswith(" "):
                    t += " "
                t += c["text"]
                prev = c
            vis = [c for c in r if c["text"].strip()]
            if not vis:
                continue
            bold = sum("Bold" in c["fontname"] for c in vis) > 0.5 * len(vis)
            L.append({"page": pno, "text": " ".join(clean(t).split()), "bold": bold, "size": max(c["size"] for c in vis)})
    return L


def join(parts):
    t = ""
    for l in parts:
        if re.search(r"[a-z]-$", t) and re.match(r"[a-z]", l):
            t = t[:-1] + l
        else:
            t += (" " if t else "") + l
    return " ".join(t.split())


pdf_path = os.path.join(batch, "ilcor_nls2025.pdf")
pdf = pdfplumber.open(pdf_path)
raw = open(os.path.join(batch, "ilcor_nls2025.raw.txt"), encoding="utf-8").read()
raw_c = "\n".join(l for l in raw.splitlines() if not re.fullmatch(r"\s*\d{1,3}\s*", l) and not re.match(r"^Liley \d+", l.strip()))
NR = norm(raw_c)
L = lines_of(pdf)
blocks, heads, cur = [], [], None
L_prev, pending = None, []
for l in L:
    t = l["text"]
    m = re.match(r"^Treatment Recommendations? \((.+?)\)\s*$", t)
    prev_bold = bool(L_prev and L_prev["bold"])
    L_prev = l
    if not m and l["bold"] and len(t) > 3:
        # topic headings only: a part title in capitals or a review title '(NLS nnnn: SysRev/EvUp/ScopRev …)'; the generic
        # sub-parts ('Summary of Evidence', 'Prior Treatment Recommendations') are not questions
        if t.isupper() and len(re.sub(r"[^A-Z]", "", t)) >= 6:
            heads.append((l["page"], t)); pending = []
        else:
            # a review title may wrap: keep consecutive bold lines until the one carrying '(NLS nnnn: …)'
            pending = (pending if prev_bold else []) + [t]
            if re.search(r"\(NLS \d", t):
                heads.append((l["page"], " ".join(pending))); pending = []
        cur = None
        continue
    if m:
        cur = {"tag": m.group(1), "page": l["page"], "lines": [],
               # topic title of the current part only (a title read before the last part heading belongs to another part)
               "head": next(iter([h for _, h in reversed(heads[[k for k, (_, x) in enumerate(heads) if x.isupper()][-1]:])
                                   if not h.isupper()][:1] or [None])) if any(x.isupper() for _, x in heads) else None,
               "parent": next((h for _, h in reversed(heads) if h.isupper()), None)}
        blocks.append(cur)
        continue
    if cur is not None:
        if STOP.match(t):
            cur = None
            continue
        cur["lines"].append((l["page"], t))
recs, skipped = [], []
for b in blocks:
    if "Superseded" in b["tag"]:
        skipped.append(b)
        continue
    text = join([t for _, t in b["lines"]])
    pos = 0
    for m in GR.finditer(text):
        stmt = text[pos:m.start()].strip()
        pos = m.end()
        lead = None
        lm = re.match(r"^(.*?(?:task force|following statement|statement was|following recommendation)[^:]*:)\s*(.*)$", stmt, re.I | re.S)
        if lm:
            lead, stmt = lm.group(1).strip(), lm.group(2).strip()
        if m.group(3):
            strength, cert = "good practice statement", None
        else:
            strength, cert = f"{m.group(1).lower()} recommendation", f"{m.group(2).strip().rstrip('-–')}-certainty evidence"
        recs.append({"text": stmt, "strength": strength, "cert": cert, "printed": m.group(0).rstrip("."), "lead": lead, "block": b})
    rest = text[pos:].strip()
    if rest:
        # text of the block after the last graded statement (or a block without any grade): kept as an ungraded statement
        # of the task force (e.g. 'there is insufficient evidence to make a recommendation')
        b["rest"] = rest
        recs.append({"text": rest, "strength": None, "cert": None, "printed": "", "lead": None, "block": b})
out = []
nfail = 0
for k, r in enumerate(recs, 1):
    b = r["block"]
    n = norm(r["text"])
    ok = bool(n) and n in NR and (not r["printed"] or norm(r["text"] + " " + r["printed"]) in NR)
    st = "VERIFIED" if ok else "PARTIALLY_VERIFIED"
    nfail += not ok
    page = next((p for p, t in b["lines"] if norm(t)[:30] and norm(t)[:30] in n), b["page"])
    q = " > ".join(x for x in (b["parent"], b["head"]) if x) or None
    remark = f"Treatment Recommendation ({b['tag']})" + (f" ; phrase d'introduction du groupe de travail : « {r['lead']} »" if r["lead"] else "") \
        + ("" if r["strength"] else " ; texte du bloc sans cotation imprimée (constat ou remarque du groupe de travail)")
    out.append({
        "recommendation_id": f"{DOC}-R{k:03d}", "pathology_id": "OB-81", "pathology_name": "Réanimation du nouveau-né en salle de naissance",
        "related_pathology_ids": None, "specialty": "Obstétrique / néonatologie", "source_society": "ILCOR",
        "source_document_id": DOC, "document_title": TITLE,
        "document_version": "CoSTR 2025, chapitre Neonatal Life Support (manuscrit à lignes numérotées, 118 p.)",
        "publication_date": "2025", "recommendation_number": f"R{k:03d} (numéro d'ordre attribué à l'extraction)",
        "guideline_part": b["parent"], "clinical_question": q, "recommendation_text": r["text"], "recommendation_text_language": "en",
        "document_remark": remark, "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
        "diagnostic_criteria": None, "biological_thresholds": None, "imaging_criteria": None, "treatment_indications": None,
        "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None, "contraindications": None,
        "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
        "evidence_level": f"{r['cert']} (GRADE, ILCOR)" if r["cert"] else None,
        "recommendation_grade": (f"{r['strength']} (ILCOR, GRADE)" if r["cert"] else
                                 "good practice statement (ILCOR : avis d'experts du groupe de travail)" if r["strength"] else None),
        "grade_definition": None, "version_tag": b["tag"], "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
        "source_url": URL, "source_page": f"p. {page} (PDF)",
        "source_excerpt": " ".join(r["text"].split()[:25]) + (" ..." if len(r["text"].split()) > 25 else ""),
        "extraction_status": st,
        "verification_method": ("Énoncé du bloc « Treatment Recommendation(s) » lu avec pdfplumber (numéros de ligne retirés), terminé par sa "
                                "cotation imprimée entre parenthèses ; texte et cotation retrouvés à l'identique dans pdftotext.") if ok else
                               "Texte non retrouvé à l'identique dans pdftotext : à relire sur le PDF.",
        "licence_note": LIC})
conv = {"note": ("Cotation GRADE imprimée après chaque énoncé : force (strong / weak) et certitude des preuves (high, moderate, low, "
                 "very low) ; « good practice statement » = avis des experts du groupe de travail en l'absence de preuves suffisantes. "
                 "L'année entre parenthèses (Treatment Recommendation (2022)…) est la date de la dernière revue du sujet."),
        "source": "Introduction du chapitre (p. 1-3)"}
chunks, groups = [], []
for r in out:
    key = (r["clinical_question"], r["version_tag"])
    if groups and groups[-1][0] == key:
        groups[-1][1].append(r)
    else:
        groups.append((key, [r]))
for ci, ((q, tag), part) in enumerate(groups, 1):
    lines = [f"ILCOR 2025 CoSTR Neonatal Life Support - {q or 'Treatment recommendations'} (Treatment Recommendation {tag})."]
    for r in part:
        g = (r["recommendation_grade"] or "non coté").split(" (")[0] + (f", {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
        lines.append(f"- [{g}] {r['recommendation_text']}")
    chunks.append({"chunk_id": f"{DOC}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines), "source_society": "ILCOR",
                   "source_document_id": DOC, "document_title": TITLE, "document_version": out[0]["document_version"],
                   "publication_date": "2025", "source_url": URL,
                   "source_page": ", ".join(dict.fromkeys(r["source_page"] for r in part)), "domain": "Obstétrique / néonatologie",
                   "specialty": "Obstétrique / néonatologie", "pathology_id": "OB-81",
                   "pathology_name": "Réanimation du nouveau-né en salle de naissance",
                   "recommendation_ids": [r["recommendation_id"] for r in part], "clinical_question": q, "language": "en+fr",
                   "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in part) else "PARTIALLY_VERIFIED"})
t = next(r["recommendation_text"] for r in out if re.search(r"\d", r["recommendation_text"]))
alts = [x for x in (t.replace("suggest", "recommend", 1), re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), t, count=1),
                    t.replace("preterm", "term", 1)) if norm(x) != norm(t)]
neg = (len(alts), norm(t) in NR and not any(norm(x) in NR for x in alts))
r0 = next(r for r in out if r["evidence_level"] and "low" in r["evidence_level"])
alt_g = r0["recommendation_text"] + " (strong recommendation, high-certainty evidence)"
neg += (norm(alt_g) not in NR,)
src = {"source_document_id": DOC, "source_society": "ILCOR", "document_title": TITLE, "document_version": out[0]["document_version"],
       "publication_date": "2025", "source_url": URL, "access_date": "2026-12-04",
       "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "en",
       "status": "manuscrit CoSTR 2025 fourni par le responsable du projet le 04/12/2026 (version publiée à confirmer)",
       "supersedes": None, "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : OB-81 « ILCOR – Consensus on Science with Treatment Recommendations (néonatal) »",
       "strength_convention": conv, "pathology_ids": ["OB-81"],
       "qc_notes": [f"{len(skipped)} bloc(s) « Superseded » non extraits : " + "; ".join(b["head"] or "?" for b in skipped)],
       "counts": {"recommendations": len(out), "blocks": len(blocks), "by_grade": dict(Counter((r["recommendation_grade"] or "non coté").split(" (")[0] for r in out)),
                  "not_verified": nfail, "chunks": len(chunks)},
       "licence_note": LIC, "extraction_status": "VERIFIED" if nfail == 0 else "PARTIALLY_VERIFIED"}
failed = [{"source_document_id": DOC, "element": "Résumés des preuves, tableaux et justification (evidence-to-decision)", "source_page": None,
           "status": "PARTIALLY_VERIFIED", "reason": "Seuls les énoncés des blocs « Treatment Recommendation(s) » sont extraits.", "source_url": URL}]
assert max(len(c["text"]) for c in chunks) < 3700
print(json.dumps(src["counts"], ensure_ascii=False), "| témoin négatif", neg, "|", src["qc_notes"])
print("tokens de cotation dans pdftotext :", len(re.findall(r"recommendation,[^)]*certainty evidence\)|good practice statement\)", " ".join(raw_c.split()))))
for b in blocks:
    if b.get("rest"):
        print("RESTE NON COTÉ", b["page"], b["tag"], "|", b["rest"][:200])
for r in out:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:200])
if DRY:
    if "--show" in sys.argv:
        for r in out:
            print(r["recommendation_id"], (r["recommendation_grade"] or "non coté")[:22], (r["evidence_level"] or "")[:28], r["source_page"], "|",
                  (r["clinical_question"] or "")[:60], "|", r["recommendation_text"][:300])
    sys.exit(0)
assert all(neg[1:]), neg


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC] \
        if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", out)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", failed)
print("écrit")
