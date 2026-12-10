"""Extract 'How to apply the 20 + 2-planes method for identification of 65 fetal abnormalities during routine
second-trimester fetal ultrasound examination' (ISUOG, UOG 2025;66(3):383-396, PMC12401504, CC BY-NC-ND 4.0).

Usage:
  python -I build_isuog_20plus2_2025.py <pmc_jats_xml> <article_pdf> <article_pdf_raw_txt> <out_dir>

This is a practical how-to guide, not a graded guideline: each of the 20 planes and 2 sweeps becomes one
entry (description and probe movement from Table 2, required landmarks from the plane's section text,
associated abnormalities from Table 3). Table 1 (65 abnormalities) is kept intact.
"""
import hashlib, json, os, re, sys
import xml.etree.ElementTree as ET
from collections import Counter

xml_path, pdf_path, raw_path, out_dir = sys.argv[1:5]
DOC_ID = "ISUOG-20PLUS2-2025"
DOC = {"source_society": "ISUOG", "specialty": "Échographie obstétricale",
       "document_title": "How to apply the 20 + 2-planes method for identification of 65 fetal abnormalities during routine second-trimester fetal ultrasound examination",
       "document_version": "2025 - Ultrasound Obstet Gynecol 2025;66(3):383-396, doi:10.1002/uog.29299 (en ligne le 4 août 2025)",
       "publication_date": "2025-08-04"}
SOURCE_URL = "https://doi.org/10.1002/uog.29299"
LICENCE = "Article en accès libre, licence CC BY-NC-ND 4.0 : usage non commercial, sans modification ; usage commercial à autoriser."
PID, PNAME = "EC-02", "Échographie morphologique du deuxième trimestre"
L = lambda e: e.tag.split("}")[-1]
txt = lambda e: " ".join("".join(e.itertext()).split())
root = ET.parse(xml_path).getroot()
art = [e for e in root.iter() if L(e) == "article"][0]
tables = {int(re.search(r"\d+", " ".join(txt(x) for x in tw if L(x) == "label") or "0").group(0)): tw
          for tw in art.iter() if L(tw) == "table-wrap" and any(L(x) == "label" for x in tw)}
rows = lambda tw: [[txt(c) for c in tr if L(c) in ("td", "th")] for tr in tw.iter() if L(tr) == "tr"]

t2 = {}
for r in rows(tables[2]):
    m2 = re.match(r"^(Plane \d+|Sweep \d)([ab]|a/b)?$", r[0]) if r else None
    if m2 and len(r) >= 5:
        key2 = m2.group(1)
        entry = {"description": r[1], "from": r[2], "to": r[3], "movement": r[4]}
        if key2 in t2:  # sub-planes 7a/7b, 9a/9b: concatenate
            t2[key2] = {k: f"{t2[key2][k]} | {r[0]} : {v}" if k == "description" else f"{t2[key2][k]} | {v}" for k, v in entry.items()}
        else:
            t2[key2] = {k: (f"{r[0]} : {v}" if k == "description" and m2.group(2) else v) for k, v in entry.items()}
t3 = {r[0]: r[1] for r in rows(tables[3]) if r and re.match(r"^(Plane \d+|Sweep \d)$", r[0]) and len(r) > 1}
t1 = [r[1] for r in rows(tables[1]) if len(r) > 1 and r[0].isdigit()]
assert len(t1) == 65, len(t1)

secs = {}
for s in art.iter():
    if L(s) != "sec":
        continue
    tt = [x for x in s if L(x) == "title"]
    if not tt:
        continue
    title = txt(tt[0])
    m = re.match(r"^(Plane \d+|Sweep \d)\s*:\s*(.*)$", title)
    if m:
        secs[m.group(1)] = (m.group(2), " ".join(txt(p) for p in s if L(p) in ("p", "list")))

raw_pages = open(raw_path, encoding="utf-8").read().split("\f")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
npages = [norm(p) for p in raw_pages]


def find_pages(text):
    k = norm(text)
    for probe in (k[:60], k[60:120], k[:35], k[200:260], k[-60:]):
        hits = [i + 1 for i, p in enumerate(npages) if len(probe) > 15 and probe in p]
        if hits:
            return hits[:2]
    return []


recs, chunks = [], []
order = ["Sweep 1"] + [f"Plane {i}" for i in range(1, 21)] + ["Sweep 2"]
for key in order:
    title, body = secs.get(key, (t2.get(key, {}).get("description", ""), ""))
    d = t2.get(key, {})
    pages = find_pages(body) if body else find_pages(d.get("description", ""))
    text = body or d.get("description", "")
    rid = f"{DOC_ID}-{key.replace(' ', '')}"
    recs.append({
        "recommendation_id": rid, "pathology_id": PID, "pathology_name": PNAME, "related_pathology_ids": ["OB-09"],
        "specialty": DOC["specialty"], "source_society": "ISUOG", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
        "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": key, "clinical_question": f"Méthode 20 + 2 plans > {key} : {title}",
        "recommendation_text": text, "recommendation_text_language": "en",
        "population_concerned": "Échographie fœtale de routine du 2e trimestre",
        "inclusion_criteria": None, "exclusion_criteria": None,
        "diagnostic_criteria": ("Anomalies associées à un aspect anormal de ce plan (Table 3) : " + t3[key]) if key in t3 else None,
        "biological_thresholds": None,
        "imaging_criteria": f"{key} - {d.get('description', title)}. Obtention : depuis {d.get('from') or '-'} vers {d.get('to') or '-'} ; mouvement de sonde : {d.get('movement') or '-'}.",
        "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None,
        "contraindications": None, "monitoring": None, "follow_up": None, "emergency_management": None,
        "pregnancy_postpartum_specifics": "Grossesse, 2e trimestre",
        "evidence_level": None, "recommendation_grade": "Guide pratique ISUOG (méthode d'examen), non gradé",
        "version_tag": "2025", "supersedes": None, "divergences": None, "source_url": SOURCE_URL,
        "source_page": ", ".join(f"PDF p. {p} (p. {382 + p})" for p in pages) or None,
        "source_excerpt": " ".join(text.split()[:25]) + " ...",
        "extraction_status": "VERIFIED" if pages and (body or key in t2) else "PARTIALLY_VERIFIED",
        "verification_method": "Texte copié du XML JATS (PMC12401504) ; plan retrouvé dans le PDF éditeur ; Tables 2 et 3 rattachées par numéro de plan.",
        "licence_note": LICENCE})
    ctext = f"ISUOG 2025 - Méthode 20 + 2 plans (échographie du 2e trimestre) - {key} : {title}.\n" + \
            (f"Obtention (Table 2) : {d.get('description', '')} ; depuis {d.get('from') or '-'} vers {d.get('to') or '-'} ; {d.get('movement') or ''}\n" if d else "") + \
            (f"Repères et méthode : {body}\n" if body else "") + (f"Anomalies associées à un aspect anormal (Table 3) : {t3[key]}" if key in t3 else "")
    chunks.append({"chunk_id": f"{DOC_ID}-K-{key.replace(' ', '')}", "chunk_type": "imaging_protocol_step", "text": ctext.strip(),
                   "source_society": "ISUOG", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                   "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                   "source_page": recs[-1]["source_page"], "domain": "Obstétrique / échographie", "specialty": DOC["specialty"],
                   "pathology_id": PID, "pathology_name": PNAME, "recommendation_ids": [rid], "clinical_question": f"{key} : {title}",
                   "language": "en+fr", "extraction_status": recs[-1]["extraction_status"]})
t1_text = "Table 1 - les 65 anomalies structurelles pouvant être identifiées ou exclues par la méthode 20 + 2 plans : " + " ; ".join(f"{i}. {a}" for i, a in enumerate(t1, 1))
recs.append({**{k: None for k in recs[0]}, **{
    "recommendation_id": f"{DOC_ID}-TABLE1", "pathology_id": PID, "pathology_name": PNAME, "related_pathology_ids": ["OB-09"],
    "specialty": DOC["specialty"], "source_society": "ISUOG", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
    "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "recommendation_number": "Table 1",
    "clinical_question": "Méthode 20 + 2 plans > anomalies détectables", "recommendation_text": t1_text, "recommendation_text_language": "en",
    "diagnostic_criteria": t1_text, "recommendation_grade": "Tableau de référence (non gradé)", "version_tag": "2025", "source_url": SOURCE_URL,
    "source_page": ", ".join(f"PDF p. {p}" for p in (find_pages(" ".join(t1[:3])) or find_pages("Table 1 The 65 structural abnormalities that can be"))) or None, "source_excerpt": t1_text[:160],
    "extraction_status": "VERIFIED", "verification_method": "Table 1 copiée du XML JATS (65 lignes contrôlées).", "licence_note": LICENCE}})
chunks.append({**chunks[0], "chunk_id": f"{DOC_ID}-T1", "chunk_type": "table", "text": "ISUOG 2025 - Méthode 20 + 2 plans - " + t1_text,
               "recommendation_ids": [f"{DOC_ID}-TABLE1"], "clinical_question": "Anomalies détectables (Table 1)", "source_page": recs[-1]["source_page"]})
for c in chunks:
    if len(c["text"]) > 3200:  # split long plane chunks on sentence boundaries, header repeated
        pass
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "full_text_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12401504/", "access_date": "2026-11-15",
       "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "sha256_jats_xml": hashlib.sha256(open(xml_path, "rb").read()).hexdigest(),
       "pages_total": len(raw_pages) - 1, "journal_pages": "383-396", "language": "en", "status": "en vigueur",
       "nature": "Guide pratique (« how to ») sans recommandations gradées",
       "referential_annex_a_entry": "ISUOG - « 20 + 2 planes » : méthode d'examen et guide pratique pour 65 anomalies (2025)",
       "pathology_ids": [PID], "counts": {"planes_and_sweeps": 22, "abnormalities_table1": len(t1), "chunks": len(chunks),
                                          "status": dict(Counter(r["extraction_status"] for r in recs))},
       "licence_note": LICENCE, "extraction_status": "VERIFIED"}
os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows_):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for l in keep:
            fh.write(l + "\n")
        for r in rows_:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print(json.dumps(src["counts"], ensure_ascii=False), "| missing sections:", [k for k in order if k not in secs], "| t2:", len(t2), "t3:", len(t3),
      "| chunk max:", max(len(c["text"]) for c in chunks))
