"""FIGO Cancer Report articles (IJGO, open access in PMC) of the WHO/FIGO batch (19/11/2026), from their JATS XML.

Usage: python -I build_figo_cancer_reports.py <batch_dir> <out_dir> [--dry]

These articles are narrative state-of-the-art reviews: they contain no graded recommendations. They are ingested as
chunks only (no recommendation records): one chunk per section (split at paragraph boundaries when long) and one chunk
per table, cell by cell. Text is copied from the publisher's JATS XML (Europe PMC full text); citation calls (<xref>)
are left out; superscripts are written '^x'. Status VERIFIED: the XML is the publisher's structured full text (no layout
extraction step); the PDF could not be fetched (PMC proof-of-work page, not bypassed).
"""
import hashlib, json, os, re, sys
import xml.etree.ElementTree as ET

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
DOCS = {
    "figo_vulva2025": dict(id="FIGO-CANCER-REPORT-VULVA-2025", title="Cancer of the vulva: 2025 update (FIGO Cancer Report 2025)",
                           ver="Int J Gynecol Obstet 2025;171(Suppl 1):36-47, doi:10.1002/ijgo.70390", date="2025-09", pid="ON-08",
                           name="Cancers de la vulve et du vagin", ref="ON-08 « FIGO – Cancer Report 2021 : vulva ; vagina » (version 2025 retenue)"),
    "figo_vagina2025": dict(id="FIGO-CANCER-REPORT-VAGINA-2025", title="Cancer of the vagina: 2025 update (FIGO Cancer Report 2025)",
                            ver="Int J Gynecol Obstet 2025;171(Suppl 1):48-59, doi:10.1002/ijgo.70325", date="2025-09", pid="ON-08",
                            name="Cancers de la vulve et du vagin", ref="ON-08 « FIGO – Cancer Report 2021 : vulva ; vagina » (version 2025 retenue)"),
    "figo_gtd2025": dict(id="FIGO-CANCER-REPORT-GTD-2025", title="Diagnosis and management of gestational trophoblastic disease: 2025 update (FIGO Cancer Report 2025)",
                         ver="Int J Gynecol Obstet 2025;171(Suppl 1):78-86, doi:10.1002/ijgo.70275", date="2025-09", pid="ON-09",
                         name="Maladie trophoblastique gestationnelle", ref="ON-09 « FIGO – Cancer Report 2018 : update on gestational trophoblastic neoplasia (Ngan) » (version 2025 retenue)"),
    "figo_gtnstaging2026": dict(id="FIGO-GTN-STAGING-2026", title="FIGO staging for gestational trophoblastic neoplasia: 2026",
                                ver="Int J Gynecol Obstet 2026;174(3):1172-1180, doi:10.1002/ijgo.71229", date="2026-07", pid="ON-09",
                                name="Maladie trophoblastique gestationnelle", ref="ON-09 (stadification FIGO 2026 des néoplasies trophoblastiques, plus récente que le document cité)"),
}
SKIP_SECTIONS = re.compile(r"^(AUTHOR CONTRIBUTIONS|CONFLICT OF INTEREST|ACKNOWLEDG|DATA AVAILABILITY|FUNDING|REFERENCES)", re.I)


def txt(el, skip_tables=True):
    """text of an element: bibliographic citation calls (<xref ref-type="bibr">) dropped, table footnote calls kept, superscripts '^x', tables and figures left for their own chunks"""
    out = []

    def walk(e):
        tag = e.tag.split("}")[-1]
        if (tag == "xref" and e.attrib.get("ref-type") == "bibr") or (skip_tables and tag in ("table-wrap", "fig", "boxed-text", "table")):
            if e.tail:
                out.append(e.tail)
            return
        if tag == "sup":
            out.append("^" + "".join(e.itertext()).strip())
        elif tag == "sub":
            out.append("".join(e.itertext()))
        else:
            if e.text:
                out.append(e.text)
            for c in e:
                walk(c)
        if e.tail:
            out.append(e.tail)
    if el.text:
        out.append(el.text)
    for c in el:
        walk(c)
    s = " ".join("".join(out).split())
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    s = re.sub(r"\(\s*\)|\[\s*[,–-]*\s*\]", "", s)  # empty brackets left by removed citation calls
    s = re.sub(r"(\^\s*)+(?=[,.;:\s]|$)", "", s)  # superscript citation remnants
    s = re.sub(r"([.;:])(\s*,)+", lambda m: m.group(1), s)  # '.,,' left where a list of citation calls was removed
    s = re.sub(r",(\s*,)+", ",", s)
    return " ".join(s.split())


chunks, srcs, report = [], [], {}
for name, M in DOCS.items():
    raw = open(os.path.join(batch, f"{name}.xml"), encoding="utf-8").read()
    if re.search(r"<!ENTITY|<!DOCTYPE[^>]*\[", raw):  # downloaded file: refuse internal entity declarations (billion laughs / XXE)
        raise SystemExit(f"{name}: DTD with entity declarations refused")
    root = ET.fromstring(raw)
    body = root.find(".//body")
    lic = root.find(".//license")
    lic_url = next((v for k, v in (lic.attrib.items() if lic is not None else []) if k.endswith("href")), None) or \
        next((e.attrib.get("{http://www.w3.org/1999/xlink}href") for e in root.iter() if e.tag.endswith("ext-link") and "creativecommons" in (e.attrib.get("{http://www.w3.org/1999/xlink}href") or "")), None)
    lic_txt = " ".join("".join(lic.itertext()).split())[:300] if lic is not None else None
    abstract = root.find(".//abstract")
    n = 0
    base = {"source_society": "FIGO", "source_document_id": M["id"], "document_title": M["title"], "document_version": M["ver"],
            "publication_date": M["date"], "source_url": URLS[name], "domain": "Oncologie gynécologique", "specialty": "Oncologie gynécologique",
            "pathology_id": M["pid"], "pathology_name": M["name"], "recommendation_ids": None, "language": "en", "extraction_status": "VERIFIED"}
    if abstract is not None:
        n += 1
        chunks.append({**base, "chunk_id": f"{M['id']}-K{n:02d}", "chunk_type": "section_text", "source_page": "résumé",
                       "clinical_question": "Abstract", "text": f"FIGO {M['date'][:4]} - {M['title']} - Abstract.\n" + txt(abstract)})

    def sections(sec, path):
        global n
        title = sec.find("title")
        t = txt(title) if title is not None else ""
        if SKIP_SECTIONS.match(t):
            return
        p_list = [txt(p) for p in sec.findall("p") if txt(p)]
        here = path + [t] if t else path
        if p_list:
            parts, cur = [], []
            for p in p_list:
                if cur and sum(len(x) for x in cur) + len(p) > 2400:
                    parts.append(cur); cur = []
                cur.append(p)
            parts.append(cur)
            for k, part in enumerate(parts, 1):
                n += 1
                head = " > ".join(here) + (f" (partie {k}/{len(parts)})" if len(parts) > 1 else "")
                chunks.append({**base, "chunk_id": f"{M['id']}-K{n:02d}", "chunk_type": "section_text", "source_page": "texte intégral (XML JATS)",
                               "clinical_question": head, "text": f"FIGO {M['date'][:4]} - {M['title']} - {head}.\n" + "\n".join(part)})
        for b in sec.findall("boxed-text"):
            bt = txt(b, skip_tables=False)
            if bt:
                n += 1
                chunks.append({**base, "chunk_id": f"{M['id']}-K{n:02d}", "chunk_type": "boxed_text", "source_page": "texte intégral (XML JATS)",
                               "clinical_question": " > ".join(here) + " (encadré)", "text": f"FIGO {M['date'][:4]} - {M['title']} - {' > '.join(here)} - encadré.\n" + bt})
        for s2 in sec.findall("sec"):
            sections(s2, here)
    for sec in body.findall("sec"):
        sections(sec, [])
    # tables
    nt = 0
    for tw in root.iter():
        if not tw.tag.endswith("table-wrap"):
            continue
        lab = tw.find("label"); cap = tw.find("caption")
        caption = " ".join(x for x in [txt(lab) if lab is not None else "", txt(cap) if cap is not None else ""] if x)
        rows = []
        for tr in tw.iter():
            if tr.tag.endswith("tr"):
                cells = [txt(c, skip_tables=False) for c in tr if c.tag.endswith(("td", "th"))]
                rows.append(cells)
        foot = tw.find("table-wrap-foot")
        notes = txt(foot, skip_tables=False) if foot is not None else ""
        if not rows:
            continue
        nt += 1
        header = rows[0]
        lines = [f"FIGO {M['date'][:4]} - {M['title']} - {caption}", "En-têtes : " + " | ".join(h or "-" for h in header)]
        for r in rows[1:]:
            lines.append("- " + " | ".join(c if c else "-" for c in r))
        if notes:
            lines.append("Notes du tableau : " + notes)
        chunks.append({**base, "chunk_id": f"{M['id']}-T{nt}", "chunk_type": "table", "source_page": "texte intégral (XML JATS)",
                       "clinical_question": caption, "text": "\n".join(lines)})
    xml_sha = hashlib.sha256(open(os.path.join(batch, f"{name}.xml"), "rb").read()).hexdigest()
    srcs.append({"source_document_id": M["id"], "source_society": "FIGO", "document_title": M["title"], "document_version": M["ver"],
                 "publication_date": M["date"], "source_url": URLS[name], "access_date": "2026-11-19", "sha256": xml_sha,
                 "sha256_of": "XML JATS Europe PMC", "language": "en", "status": "publié (FIGO Cancer Report), libre accès",
                 "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}",
                 "strength_convention": {"note": "Revue de synthèse FIGO sans recommandations gradées : intégrée en sections de texte et tableaux (aucun enregistrement de recommandation)."},
                 # OB-17 (môle hydatiforme / NTG) : la fiche du référentiel renvoie à ON-09 (« Fiche détaillée : voir ON-09 »)
                 "pathology_ids": [M["pid"]] + (["OB-17"] if M["pid"] == "ON-09" else []), "licence_note": f"Licence de l'article : {lic_url or lic_txt} ; licence détenue par le projet HawaeMD.",
                 "counts": {"chunks": sum(1 for c in chunks if c["source_document_id"] == M["id"]), "tables": nt},
                 "scope_note": "Texte copié du XML JATS de l'éditeur (Europe PMC) ; appels de références retirés ; PDF non récupéré (page PMC à défi anti-robot, non contournée).",
                 "extraction_status": "VERIFIED"})
    report[M["id"]] = srcs[-1]["counts"]
print(json.dumps(report, ensure_ascii=False))
for c in chunks:
    if c["chunk_type"] == "table" and "GTN-STAGING" in c["chunk_id"] and c["chunk_id"].endswith(("T4", "T5")):
        print(c["text"][:1500], "\n")
if DRY:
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


upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", srcs)
print("écrit")
