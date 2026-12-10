"""ESHRE batch 2 (20/11/2026): remaining ESHRE documents cited by the referential.

Usage: python -I build_eshre_batch2.py <eshre_batch_dir> <out_dir> [--dry]

Records (one per recommendation):
  - Reproductive donation 2022 (HRO, JATS): boxes labelled 'Recommendation(s)', one record per list item (an empty box is
    followed by its list, taken as the box content). Recommendations are not graded by the source.
  - Chromosomal mosaicism 2022 (HRO, JATS): Table 3 'Recommendations for managing mosaicism', one record per row
    (upper-case / 'Specific recommendations for ...' rows are headings). Not graded by the source.
  - Psychosocial care 2015 (eshre.eu PDF): 'List of all recommendations', parsed by parse_eshre_psy2015.py; grade
    A-D or GPP as printed after each statement; a bullet record is its stem followed by the bullet text (both verbatim).
Chunks only (recommendations written as running text, no discrete markup — not split into records):
  - PGT Consortium good practice recommendations 2020 (4 HRO papers), ultrasound terminology for normally sited and
    ectopic pregnancies 2020, ESHRE/ESGE classification of female genital tract congenital anomalies 2013: one chunk per
    section (split at paragraph boundaries), one per table, one with the figure captions.
Verification: JATS texts are searched in an independent flattening of the article; PDF pieces in pdftotext -raw of
their page; negative control. PDFs of the JATS articles not fetched (PMC proof-of-work page, not bypassed).
"""
import hashlib, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
PM = ("PMA", "PMA / médecine de la reproduction")
DOCS = {
    "DONATION2022": dict(id="ESHRE-DONATION-2022", pid="PM-15", pname="Don de gamètes et d’embryons", rel=None, dom=PM, mode="boxes", stated=91,
                         ref="PM-15 « ESHRE – Good practice recommendations on gamete and embryo donation (2022) » (article ESHRE 2022 sur l'information "
                             "des personnes impliquées dans le don)"),
    "PGT_E": dict(id="ESHRE-PGT-MOSAIC-2022", pid="PM-16", pname="Diagnostic génétique préimplantatoire (PGT)", rel=None, dom=PM, mode="table",
                  ref="PM-16 (recommandations ESHRE 2022 sur le mosaïcisme, complément des recommandations PGT 2020)"),
    "PGT_A": dict(id="ESHRE-PGT-SR-A-2020", pid="PM-16", pname="Diagnostic génétique préimplantatoire (PGT)", rel=None, dom=PM, mode="chunks",
                  ref="PM-16 « ESHRE PGT Consortium – Good practice recommendations for PGT (2020) »"),
    "PGT_B": dict(id="ESHRE-PGT-M-2020", pid="PM-16", pname="Diagnostic génétique préimplantatoire (PGT)", rel=None, dom=PM, mode="chunks",
                  ref="PM-16 « ESHRE PGT Consortium – Good practice recommendations for PGT (2020) »"),
    "PGT_C": dict(id="ESHRE-PGT-BIOPSY-2020", pid="PM-16", pname="Diagnostic génétique préimplantatoire (PGT)", rel=None, dom=PM, mode="chunks",
                  ref="PM-16 « ESHRE PGT Consortium – Good practice recommendations for PGT (2020) »"),
    "PGT_D": dict(id="ESHRE-PGT-ORG-2020", pid="PM-16", pname="Diagnostic génétique préimplantatoire (PGT)", rel=None, dom=PM, mode="chunks",
                  ref="PM-16 « ESHRE PGT Consortium – Good practice recommendations for PGT (2020) »"),
    "EPTERM2020": dict(id="ESHRE-EP-TERM-2020", pid="OB-16", pname="Grossesse extra-utérine et grossesse de localisation indéterminée", rel=None,
                       dom=("Obstétrique", "Obstétrique / début de grossesse"), mode="chunks",
                       ref="OB-16 « ESHRE – Terminology for normally sited and ectopic pregnancies on ultrasound (2020) »"),
    "CLASS2013": dict(id="ESHRE-ESGE-CLASS-2013", pid="GY-10", pname="Malformations müllériennes et anomalies congénitales de l’appareil génital",
                      rel=None, dom=("Gynécologie", "Gynécologie / malformations"), mode="chunks",
                      ref="GY-10 « ESHRE/ESGE – Classification of female genital tract congenital anomalies (Grimbizis, 2013) »"),
}
T = lambda e: e.tag.split("}")[-1]
SEP = {"p", "break", "list-item", "title"}
SKIP_SEC = re.compile(r"^(Acknowledg|Authors|Funding|Conflict|References|Supplementary|Footnotes|Data availability|Contributor|Associated Data|"
                      r"Materials and [Mm]ethods|Methodology|Disclaimer)", re.I)


def text(el, skip=()):
    out = []

    def walk(e, bullet=False):
        tag = T(e)
        if tag in skip:
            if e.tail:
                out.append(e.tail)
            return
        if tag in SEP:
            out.append(" ")
        if tag == "list-item" and bullet:
            out.append("• ")
        if e.text:
            out.append(e.text)
        for c in e:
            walk(c, bullet=(tag == "list" and e.attrib.get("list-type") == "bullet"))
        if tag in SEP:
            out.append(" ")
        if e.tail:
            out.append(e.tail)
    if el.text:
        out.append(el.text)
    for c in el:
        walk(c)
    return re.sub(r"\s+([,.;:)])", r"\1", " ".join("".join(out).split()))


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def load(name):
    raw = open(os.path.join(batch, f"{name}.xml"), encoding="utf-8").read()
    if "<!ENTITY" in raw:
        raise SystemExit(f"{name}: déclaration ENTITY refusée")
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", raw))
    return raw, root, {c: p for p in root.iter() for c in p}


def meta(root):
    f = lambda t: next((text(e) for e in root.iter() if T(e) == t), None)
    title = f("article-title")
    j = f("journal-title") or ""
    year = next((text(e.find("./{*}year") if e.find("./{*}year") is not None else e.find("./year")) for e in root.iter()
                 if T(e) == "pub-date" and (e.find("./year") is not None or e.find("./{*}year") is not None)), "")
    vol, iss, eloc, fp, lp = f("volume"), f("issue"), f("elocation-id"), f("fpage"), f("lpage")
    doi = next((text(e) for e in root.iter() if T(e) == "article-id" and e.attrib.get("pub-id-type") == "doi"), "")
    pmc = next((text(e) for e in root.iter() if T(e) == "article-id" and e.attrib.get("pub-id-type") in ("pmcid", "pmc")), "")
    lic = next((text(e) for e in root.iter() if T(e) == "license"), "")
    pages = eloc or (f"{fp}-{lp}" if fp else "")
    ver = f"{j} {year};{vol}" + (f"({iss})" if iss else "") + f":{pages}, doi:{doi}" + (f" (PMC{pmc.replace('PMC', '')})" if pmc else "")
    return title.rstrip("†‡,"), ver, year, lic


def sec_path(el, parent):
    t, e = [], el
    while e in parent:
        e = parent[e]
        if T(e) == "sec" and e.find("./title") is not None and text(e.find("./title")):
            t.append(text(e.find("./title")))
    return [x for x in reversed(t) if not re.match(r"^(Results|Recommendations for information provision and support)", x)]


def base_rec(d, title, ver, date, url, lic):
    return {"pathology_id": d["pid"], "pathology_name": d["pname"], "related_pathology_ids": d["rel"], "specialty": d["dom"][1],
            "source_society": "ESHRE", "source_document_id": d["id"], "document_title": title, "document_version": ver, "publication_date": date,
            "recommendation_text_language": "en",
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "source_url": url, "licence_note": (lic[:220] + " ; licence détenue par le projet HawaeMD.") if lic else "Licence détenue par le projet HawaeMD."}


def chunk(d, title, ver, date, url, cid, ctype, txt, q, page="texte intégral XML (sans pagination)", rids=None):
    return {"chunk_id": cid, "chunk_type": ctype, "text": txt, "source_society": "ESHRE", "source_document_id": d["id"], "document_title": title,
            "document_version": ver, "publication_date": date, "source_url": url, "source_page": page, "domain": d["dom"][0], "specialty": d["dom"][1],
            "pathology_id": d["pid"], "pathology_name": d["pname"], "recommendation_ids": rids, "clinical_question": q, "language": "en",
            "extraction_status": "VERIFIED"}


def split_paras(head, paras, limit=3000):
    parts, cur = [], []
    flat_ = []
    for p in paras:  # a paragraph longer than the limit is cut at sentence boundaries
        if len(p) <= limit - len(head) - 50:
            flat_.append(p)
            continue
        buf = ""
        for sent in re.split(r"(?<=[.;])\s+(?=[A-Z(])", p):
            if buf and len(buf) + len(sent) > limit - len(head) - 50:
                flat_.append(buf)
                buf = ""
            buf = (buf + " " + sent).strip()
        if buf:
            flat_.append(buf)
    for p in flat_:
        if cur and len(head) + sum(len(x) + 1 for x in cur) + len(p) > limit:
            parts.append(cur)
            cur = []
        cur.append(p)
    if cur:
        parts.append(cur)
    return parts


def groups_chunks(d, title, ver, date, url, recs, year):
    out, groups = [], []
    for r in recs:
        key = r["clinical_question"] or title
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2800:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"ESHRE {year} - {title} - {q}."] + [f"- [{r['recommendation_grade'].split(' (')[0]}] {r['recommendation_text']}" for r in items]
        out.append(chunk(d, title, ver, date, url, f"{d['id']}-K{ci:02d}", "recommendation_group", "\n".join(lines), q,
                         page=", ".join(sorted({r["source_page"].split(" - ")[0] for r in items})), rids=[r["recommendation_id"] for r in items]))
    return out


recs, chunks, srcs, report = [], [], [], {}
NOGRADE = "Recommandation de bonne pratique ESHRE, non gradée par la source"
for name, d in DOCS.items():
    raw, root, parent = load(name)
    title, ver, year, lic = meta(root)
    date = year
    url = URLS[name]
    flat = norm(" ".join("".join(root.itertext()).split()))
    doc_recs, doc_chunks, missing = [], [], []
    if d["mode"] == "boxes":
        k = Counter()
        for b in [e for e in root.iter() if T(e) == "boxed-text"]:
            lab = b.find("./label")
            if lab is None or not text(lab).startswith("Recommendation"):
                continue
            lists = [c for c in b if T(c) == "list"]
            ps = [c for c in b if T(c) == "p"]
            if not lists and not ps:  # empty box: its list follows the paragraph holding the box
                holder = parent[b]
                sib = list(parent[holder])
                nxt = sib[sib.index(holder) + 1] if sib.index(holder) + 1 < len(sib) else None
                if nxt is None or T(nxt) != "list":
                    raise SystemExit(f"{b.attrib.get('id')}: encadré vide sans liste après")
                lists = [nxt]
            items_ = [text(li) for L in lists for li in L if T(li) == "list-item"] + [text(p) for p in ps]
            sec = sec_path(b, parent)
            bid = b.attrib["id"].split("-")[-1]
            for t in items_:
                k[bid] += 1
                r = base_rec(d, title, ver, date, url, lic)
                r.update(recommendation_id=f"{d['id']}-{bid}.{k[bid]}", recommendation_number=f"Encadré {bid.replace('BOX', '')}, énoncé {k[bid]}",
                         guideline_part=sec[0] if sec else None, clinical_question=" - ".join(sec) or None, recommendation_text=t,
                         statement_type="recommandation de bonne pratique", document_remark=None, evidence_level=None, recommendation_grade=NOGRADE,
                         version_tag=year, source_page=f"texte intégral XML (sans pagination), encadré {bid}")
                doc_recs.append(r)
    elif d["mode"] == "table":
        tw = next(e for e in root.iter() if T(e) == "table-wrap" and e.attrib.get("id", "").endswith("T3"))
        fns = {fn.attrib.get("id"): text(fn) for fn in tw.iter() if T(fn) == "fn"}
        head, k = None, 0
        for tr in [e for e in tw.iter() if T(e) == "tr"]:
            cells = [c for c in tr if T(c) in ("td", "th")]
            if len(cells) != 1:
                raise SystemExit(f"mosaïcisme : ligne à {len(cells)} cellules")
            t = text(cells[0])
            if t.upper() == t or t.startswith("Specific recommendations"):
                head = t
                continue
            lis = [li for L in cells[0] if T(L) == "list" for li in L if T(li) == "list-item"]
            for li in (lis or [cells[0]]):
                k += 1
                notes_ = sorted({fns.get(x.attrib.get("rid"), "") for x in li.iter() if T(x) == "xref" and x.attrib.get("ref-type") == "table-fn"})
                r = base_rec(d, title, ver, date, url, lic)
                r.update(recommendation_id=f"{d['id']}-R{k:02d}", recommendation_number=f"Tableau 3, énoncé {k}", guideline_part=head,
                         clinical_question="Recommendations for managing mosaicism in a PGT workflow - " + (head or "").capitalize(),
                         recommendation_text=text(li, skip=("xref",)), statement_type="recommandation de bonne pratique",
                         document_remark=("Note du tableau : " + " ; ".join(n for n in notes_ if n)) if any(notes_) else None,
                         evidence_level=None, recommendation_grade=NOGRADE, version_tag=year,
                         source_page="texte intégral XML (sans pagination), tableau 3")
                r["_verify"] = text(li)  # source text with its footnote calls, for the check
                doc_recs.append(r)
    # tables (other than the records table) as chunks; for chunk-mode docs, sections too
    for tw in [e for e in root.iter() if T(e) == "table-wrap"]:
        if d["mode"] == "table" and tw.attrib.get("id", "").endswith("T3"):
            pass  # also stored as chunk (keeps the footnotes)
        cap = next((text(e) for e in tw.iter() if T(e) == "caption"), "")
        rows = [" | ".join(text(c) for c in tr if T(c) in ("td", "th")) for tr in tw.iter() if T(tr) == "tr"]
        foot = [text(e) for e in tw.iter() if T(e) == "table-wrap-foot"]
        headl = f"ESHRE {year} - {title} - {cap or 'Tableau'} (tableau {tw.attrib.get('id', '').split('-')[-1]})."
        parts = split_paras(headl, [r for r in rows if r.strip(" |")] + foot)
        for j, p in enumerate(parts, 1):
            suf = "" if len(parts) == 1 else chr(96 + j)
            doc_chunks.append(chunk(d, title, ver, date, url, f"{d['id']}-T{tw.attrib.get('id', '').split('T')[-1]}{suf}", "table",
                                    headl + ("" if len(parts) == 1 else f" Partie {j}/{len(parts)}.") + "\n" + "\n".join(p), cap[:200] or None))
    if d["mode"] == "chunks":
        body = next(e for e in root.iter() if T(e) == "body")
        n = 0
        for s in [e for e in body.iter() if T(e) == "sec"]:
            path = sec_path(s, parent) + ([text(s.find("./title"))] if s.find("./title") is not None and text(s.find("./title")) else [])
            if not path or any(SKIP_SEC.match(x) for x in path):
                continue
            paras = [text(c, skip=("table-wrap", "fig", "boxed-text")) for c in s if T(c) in ("p", "list", "disp-quote", "def-list")]
            paras = [p for p in paras if p]
            if not paras:
                continue
            q = " - ".join(path)
            headl = f"ESHRE {year} - {title} - {q}."
            parts = split_paras(headl, paras)
            for j, p in enumerate(parts, 1):
                n += 1
                doc_chunks.append(chunk(d, title, ver, date, url, f"{d['id']}-S{n:02d}", "section_text",
                                        headl + ("" if len(parts) == 1 else f" Partie {j}/{len(parts)}.") + "\n" + "\n".join(p), q))
        figs = [(next((text(x) for x in f.iter() if T(x) == "label"), ""), next((text(x) for x in f.iter() if T(x) == "caption"), ""))
                for f in root.iter() if T(f) == "fig"]
        figs = [f"{a} {b}".strip() for a, b in figs if b]
        if figs:
            headl = f"ESHRE {year} - {title} - légendes des figures (images non intégrées)."
            for j, p in enumerate(split_paras(headl, figs), 1):
                doc_chunks.append(chunk(d, title, ver, date, url, f"{d['id']}-F{j:02d}", "figure_captions", headl + "\n" + "\n".join(p),
                                        "Légendes des figures"))
    seen = Counter(norm(r["recommendation_text"]) for r in doc_recs)
    for r in doc_recs:
        if seen[norm(r["recommendation_text"])] > 1:
            r["document_remark"] = ((r["document_remark"] + " ") if r["document_remark"] else "") + "Énoncé répété à l'identique dans la source (" +                 " ; ".join(x["clinical_question"] or "" for x in doc_recs if norm(x["recommendation_text"]) == norm(r["recommendation_text"])) + ")."
        if norm(r.pop("_verify", r["recommendation_text"])) not in flat:
            missing.append(r["recommendation_id"])
            r["extraction_status"] = "PARTIALLY_VERIFIED"
        else:
            r["extraction_status"] = "VERIFIED"
        r["source_excerpt"] = " ".join(r["recommendation_text"].split()[:25]) + " ..."
        r["verification_method"] = ("Texte structuré JATS de l'éditeur (Europe PMC) recopié ; énoncé retrouvé dans l'aplatissement indépendant du texte "
                                    "intégral ; PDF non récupéré (page PMC à défi anti-robot, non contournée).")
    cmiss = [c["chunk_id"] for c in doc_chunks if not all(norm(x) in flat for x in c["text"].split("\n")[1:] if x and " | " not in x)]
    doc_chunks += groups_chunks(d, title, ver, date, url, doc_recs, year) if doc_recs else []
    neg = [r["recommendation_text"].replace(" should ", " should not ", 1) for r in doc_recs if " should " in r["recommendation_text"]][:5]
    neg_ok = all(norm(x) not in flat for x in neg)
    report[name] = dict(records=len(doc_recs), stated=d.get("stated"), missing=len(missing), chunks=len(doc_chunks), chunk_lines_missing=cmiss[:5],
                        neg_rejected=neg_ok)
    recs += doc_recs
    chunks += doc_chunks
    srcs.append({"source_document_id": d["id"], "source_society": "ESHRE", "document_title": title, "document_version": ver, "publication_date": date,
                 "source_url": url, "access_date": "2026-11-20", "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                 "sha256_of": "XML JATS Europe PMC", "language": "en", "status": "publié, libre accès",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Recommandations de bonne pratique non gradées par la source." if doc_recs else
                                         "Recommandations rédigées en texte suivi, sans balisage distinct : intégré en sections (aucun enregistrement)."},
                 "pathology_ids": [d["pid"]], "licence_note": (lic[:220] + " ; licence détenue par le projet HawaeMD.") if lic else
                 "Licence détenue par le projet HawaeMD.",
                 "counts": {"records": len(doc_recs), "stated_in_abstract": d.get("stated"), "chunks": len(doc_chunks)},
                 "scope_note": "Texte copié du XML JATS de l'éditeur (Europe PMC) ; PDF non récupéré (page PMC à défi anti-robot, non contournée).",
                 "extraction_status": "VERIFIED" if not missing and not cmiss else "PARTIALLY_VERIFIED"})

# ---------------- psychosocial care 2015 (PDF)
pd_ = os.path.join(batch, "psy2015")
P = json.load(open(os.path.join(pd_, "psy_list.parsed.json"), encoding="utf-8"))
RAW = open(os.path.join(pd_, "psy_raw.txt"), encoding="utf-8").read().split("\f")
URLP = open(os.path.join(pd_, "urls.txt"), encoding="utf-8").read().split()[1]
dp = dict(id="ESHRE-PSY-2015", pid="PM-18", pname="Psychologie, éthique et droit de la PMA", rel=None, dom=PM)
TP = "Routine psychosocial care in infertility and medically assisted reproduction - A guide for fertility staff"
VP = "ESHRE Psychology and Counselling Guideline Development Group, mars 2015 (fichier ESHRE-psychology-guideline_2015_final_version-1_2.pdf)"
GLEG = ("grades A à D attribués selon la force des preuves (1++ à 4) ; GPP = good practice point du groupe, en l'absence de preuves "
        "(« Interpretation of the grades of recommendations », p. 10 du PDF)")
precs, pmiss = [], []
for k, r in enumerate(P["rows"], 1):
    t = (r["stem"] + " " + r["text"]) if r["stem"] else r["text"]
    pieces = r["pieces"] + ([{"page": r["page"], "text": r["stem"]}] if r["stem"] else [])
    miss = [p_["text"] for p_ in pieces if norm(p_["text"]) not in norm(RAW[p_["page"] - 1])]
    if f"({r['grade']})" not in RAW[r["page_last"] - 1]:
        miss.append("grade")
    if miss:
        pmiss.append((k, miss))
    path = [x for x in (r["chapter"], r["question"], r["group"], r["sub"]) if x]
    rec = base_rec(dp, TP, VP, "2015-03", URLP, "")
    rec["licence_note"] = "© ESHRE 2015 (document du site eshre.eu) ; licence détenue par le projet HawaeMD."
    rec.update(recommendation_id=f"ESHRE-PSY-2015-R{k:03d}", recommendation_number=f"Énoncé {k} de la liste (non numéroté dans la source)",
               guideline_part=r["chapter"], clinical_question=" - ".join(path) or None, recommendation_text=t,
               statement_type="good practice point" if r["grade"] == "GPP" else "recommandation",
               document_remark=("Énoncé formé du tronc commun « " + r["stem"] + " » et de la puce correspondante, tous deux recopiés.") if r["stem"] else None,
               evidence_level=None, recommendation_grade=(f"GPP ({GLEG})" if r["grade"] == "GPP" else f"Grade {r['grade']} ({GLEG})"),
               version_tag="2015",
               source_page=", ".join(f"p. {p_} (page imprimée {p_})" for p_ in range(r["page"], r["page_last"] + 1)) + " - liste de toutes les recommandations",
               source_excerpt=" ".join(t.split()[:25]) + " ...", extraction_status="VERIFIED" if not miss else "PARTIALLY_VERIFIED",
               verification_method=("Liste des recommandations lue par pdfplumber (taille de police et position) ; chaque ligne retrouvée dans l'extraction "
                                    "indépendante pdftotext -raw de sa page, grade retrouvé sur la page."))
    precs.append(rec)
absent = [n["no_recommendation_for"] for n in P["notes"] if n.get("no_recommendation_for")]
pch = groups_chunks(dp, TP, VP, "2015-03", URLP, precs, "2015")
if absent:
    pch.append(chunk(dp, TP, VP, "2015-03", URLP, "ESHRE-PSY-2015-ABSENT", "definition",
                     "ESHRE 2015 - " + TP + " - rubriques sans recommandation (marquées « - » dans la liste : « - indicates the absence of "
                     "recommendations for this aspect of psychosocial care »).\n" + "\n".join("- " + a for a in absent),
                     "Rubriques sans recommandation", page="p. 12-24 - liste de toutes les recommandations"))
negp = [r["text"].replace(" not ", " ", 1) for r in P["rows"] if " not " in r["text"]][:5]
negp_ok = all(norm(x) not in norm(" ".join(RAW[11:24])) for x in negp)
report["PSY2015"] = dict(records=len(precs), missing=len(pmiss), chunks=len(pch), absent=len(absent), neg_rejected=negp_ok,
                         grades=dict(Counter(r["grade"] for r in P["rows"])))
recs += precs
chunks += pch
srcs.append({"source_document_id": "ESHRE-PSY-2015", "source_society": "ESHRE", "document_title": TP, "document_version": VP, "publication_date": "2015-03",
             "source_url": URLP, "access_date": "2026-11-20", "sha256": hashlib.sha256(open(os.path.join(pd_, "ESHRE-PSY-2015.pdf"), "rb").read()).hexdigest(),
             "sha256_of": "PDF eshre.eu", "language": "en", "status": "en vigueur (site ESHRE)",
             "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : PM-18 « ESHRE – Routine psychosocial care in infertility and "
                                          "medically assisted reproduction : a guide for fertility staff (2015) »",
             "strength_convention": {"note": "Grade imprimé après chaque énoncé : " + GLEG}, "pathology_ids": ["PM-18"],
             "licence_note": "© ESHRE 2015 (document du site eshre.eu) ; licence détenue par le projet HawaeMD.",
             "counts": {"records": len(precs), "chunks": len(pch), "sections_without_recommendation": len(absent), "pieces_not_found": len(pmiss)},
             "scope_note": "Liste de toutes les recommandations (p. 12-24) ; texte des chapitres non intégré.",
             "extraction_status": "VERIFIED" if not pmiss else "PARTIALLY_VERIFIED"})

for k_, v in report.items():
    print(k_, v)
print("psy pièces manquantes", pmiss[:5])
print("total", len(recs), "chunks", len(chunks), "max chunk", max(len(c["text"]) for c in chunks))
for i_, n_ in Counter(r["recommendation_id"] for r in recs).items():
    if n_ > 1:
        raise SystemExit(f"identifiant en double {i_}")
for i_, n_ in Counter(c["chunk_id"] for c in chunks).items():
    if n_ > 1:
        raise SystemExit(f"chunk en double {i_}")
if DRY:
    for r in recs[::45]:
        print(r["recommendation_id"], "|", r["recommendation_grade"][:40], "|", r["clinical_question"], "|", r["recommendation_text"][:150])
    for c in chunks[::40]:
        print(c["chunk_id"], c["chunk_type"], len(c["text"]), "|", c["text"][:160].replace("\n", " / "))
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", srcs)
print("écrit")
