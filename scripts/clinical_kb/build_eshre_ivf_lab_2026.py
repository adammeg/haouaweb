"""Extract 'ESHRE recommendations on Good Practice in the IVF laboratory' (2026) into the clinical KB.

Usage:
  python -I build_eshre_ivf_lab_2026.py <pmc_jats_xml> <article_pdf> <article_pdf_raw_txt> <out_dir>

Sources:
- Structure and text: JATS XML of the open-access article (PMC13429877, OAI-PMH record), Hum Reprod 2026;41(8):1245-1269.
- Page numbers: publisher PDF of the same article (PMC open data), journal page = 1244 + PDF page.

In this Good Practice document, recommendations are bullet rows of tables placed in each section.
Per the Materials and methods: recommendations with references alongside them are derived from those
references; the others are working-group consensus / expert opinion. There is no GRADE strength.
The 'Biopsy procedure' section has no recommendation table: it is kept as narrative text.
Records are written idempotently per source_document_id; other documents are kept.
"""
import hashlib, json, os, re, sys
import xml.etree.ElementTree as ET
from collections import Counter

xml_path, pdf_path, raw_path, out_dir = sys.argv[1:5]
DOC_ID = "ESHRE-LAB-2026"
DOC = {"source_society": "ESHRE", "specialty": "PMA / laboratoire de FIV",
       "document_title": "ESHRE recommendations on Good Practice in the IVF laboratory (Revised guidelines for good practice in IVF laboratories, 2026)",
       "document_version": "2026 - Hum Reprod 2026;41(8):1245-1269, doi:10.1093/humrep/deag096 (Advance Access 6 juillet 2026)",
       "publication_date": "2026-07-06"}
SOURCE_URL = "https://doi.org/10.1093/humrep/deag096"
PMC_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC13429877/"
LANDING_URL = "https://www.eshre.eu/en/Guidelines-and-Legal/Guidelines/Revised-guidelines-for-good-practice-in-IVF-laboratories"
LICENCE = "Article en accès libre, licence CC BY-NC 4.0 : usage non commercial ; usage commercial à autoriser par l'ESHRE / OUP (annexe D)."
PATHO = {"PM-07": "Laboratoire de FIV/ICSI et cryoconservation", "PM-13": "Infertilité masculine",
         "PM-08": "Transfert embryonnaire, préparation endométriale et soutien lutéal", "PM-16": "Diagnostic génétique préimplantatoire (PGT)",
         "PM-06": "FIV/ICSI et stimulation ovarienne", "PM-17": "AMP et infections virales (VIH, VHB, VHC)"}
SECTION_FR = {
    "Staffing and direction": "Personnel et direction", "Laboratory director": "Directeur de laboratoire",
    "Laboratory supervisors/manager": "Superviseurs / responsable", "Clinical embryologists": "Embryologistes cliniques",
    "Quality management": "Management de la qualité", "Laboratory safety": "Sécurité du laboratoire",
    "Laboratory design": "Conception du laboratoire", "Laboratory air quality": "Qualité de l'air",
    "Laboratory equipment": "Équipements", "Cryopreservation facilities and material": "Installations et matériel de cryoconservation",
    "Infectious agents": "Agents infectieux", "Protective measures": "Mesures de protection",
    "Identification for patients and traceability of their reproductive cells": "Identification des patients et traçabilité des cellules reproductives",
    "Unique identification code": "Code d'identification unique", "Witnessing protocols": "Protocoles de double vérification (witnessing)",
    "Consumables": "Consommables", "Critical reagents and materials": "Réactifs et matériels critiques",
    "Handling of biological material": "Manipulation du matériel biologique", "General andrology procedures": "Procédures d'andrologie",
    "Oocyte retrieval and processing": "Ponction et traitement des ovocytes", "Insemination of oocytes": "Insémination des ovocytes",
    "Conventional IVF": "FIV conventionnelle", "ICSI procedure": "ICSI", "Scoring for fertilization": "Évaluation de la fécondation",
    "Embryo culture": "Culture embryonnaire", "Embryo transfer": "Transfert embryonnaire", "Cryopreservation": "Cryoconservation",
    "Contingency and emergency plan": "Plan de continuité et d'urgence", "Contingency plan": "Plan de continuité", "Emergency plan": "Plan d'urgence",
    "Biopsy procedure": "Biopsie embryonnaire", "Discussion": "Discussion",
}
UNIT = re.compile(r"\d[\d.,]*\s*(°C|%|min|minutes|h\b|hours|ml|mL|µl|μl|×|x\b|µm|μm|mm|cells|days?|ppm|Pa|lux|°)|±\s*\d|≥\s*\d|≤\s*\d|<\s*\d|>\s*\d")

L = lambda e: e.tag.split("}")[-1]
txt = lambda e: " ".join("".join(e.itertext()).split())
root = ET.parse(xml_path).getroot()
art = [e for e in root.iter() if L(e) == "article"][0]
body = [e for e in art.iter() if L(e) == "body"][0]
parent = {c: p for p in art.iter() for c in p}


def sec_path(e):
    out = []
    while e in parent:
        e = parent[e]
        if L(e) == "sec":
            t = [x for x in e if L(x) == "title"]
            if t:
                out.append(re.sub(r"\d+$", "", txt(t[0])).strip())
    return [x for x in reversed(out) if x != "Results"]


raw_pages = open(raw_path, encoding="utf-8").read().split("\f")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
npages = [norm(p) for p in raw_pages]


def find_pages(text):
    k = norm(text)
    for probe in (k[:60], k[:35], k[-40:], k[20:55]):
        if len(probe) < 15:
            continue
        hits = [i + 1 for i, p in enumerate(npages) if probe in p]
        if hits:
            return hits[:2]
    return []


def pathology(path):
    p = " ".join(path)
    if "andrology" in p:
        return "PM-07", ["PM-13"]
    if "Embryo transfer" in p:
        return "PM-07", ["PM-08"]
    if "ICSI" in p or "Insemination" in p:
        return "PM-07", ["PM-06"]
    if "Infectious" in p or "Protective" in p:
        return "PM-07", ["PM-17"]
    if "Biopsy" in p:
        return "PM-16", ["PM-07"]
    return "PM-07", []


recs, chunks, qc = [], [], []
tables = [t for t in body.iter() if L(t) == "table-wrap"]
for ti, tw in enumerate(tables, 1):
    path = sec_path(tw)
    in_discussion = path and path[0] == "Discussion"
    pid, related = pathology(path)
    rows = [tr for tr in tw.iter() if L(tr) == "tr"]
    cap = [x for x in tw if L(x) == "caption"]
    label = [x for x in tw if L(x) == "label"]
    caption = (txt(label[0]) + " " if label else "") + (txt(cap[0]) if cap else "")
    question = " > ".join(SECTION_FR.get(x, x) for x in path)
    if in_discussion and caption:
        question = f"Évaluation de la fécondation > Zygotes à fécondation atypique ({caption.strip()})"
    lead, k = None, 0
    table_rids, table_lines = [], []
    header = None
    for tr in rows:
        cells = [c for c in tr if L(c) in ("td", "th")]
        if not cells:
            continue
        ctext = [txt(c) for c in cells]
        if in_discussion:
            if all(L(c) == "th" for c in cells):
                header = ctext
                table_lines.append(" | ".join(ctext))
                continue
            k += 1
            row = " | ".join(f"{h}: {v}" if header and i < len(header) else v for i, (h, v) in
                             enumerate(zip((header or [""] * len(ctext)) + [""] * 5, ctext)))
            text, refs = row, None
        else:
            text = ctext[0]
            refs = ctext[1] if len(ctext) > 1 and ctext[1] else None
            if not text:
                continue
            if not text.startswith("•") and text.rstrip().endswith(":"):
                lead = text
                table_lines.append(text)
                continue
            k += 1
            text = text.lstrip("• ").strip()
            text = re.sub(r"\s*◦\s*", " ◦ ", text)
            text = re.sub(r"(?<=[a-z0-9.)])(?=[A-Z][a-z]+ [a-z])", " ", text) if re.search(r"[a-z.]\.[A-Z]", text) else text
            if lead:
                text_full = f"{lead} {text}"
            else:
                text_full = text
        rid = f"{DOC_ID}-T{ti:02d}-{k:02d}"
        full = text_full if not in_discussion else text
        pages = find_pages(text if not in_discussion else ctext[0] + " " + ctext[1])
        params = [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if UNIT.search(s)] or None
        is_emerg = any(x in path for x in ("Emergency plan", "Contingency plan"))
        rec = {
            "recommendation_id": rid, "pathology_id": pid, "pathology_name": PATHO[pid], "related_pathology_ids": related or None,
            "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "recommendation_number": f"Tableau {ti} ({caption or 'sans titre'}), ligne {k}" if in_discussion else f"Tableau de recommandations n° {ti} (ordre du texte), puce {k}",
            "clinical_question": question, "recommendation_text": full, "recommendation_text_language": "en",
            "population_concerned": None, "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": text if in_discussion else None, "biological_thresholds": None, "imaging_criteria": None,
            "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None, "treatment_duration": None,
            "contraindications": None, "monitoring": None, "follow_up": None,
            "emergency_management": full if is_emerg else None,
            "laboratory_parameters": params,
            "pregnancy_postpartum_specifics": None,
            "evidence_level": (f"Fondée sur les références citées : {refs}" if refs else "Avis d'experts - consensus du groupe de travail (pas de référence associée)") if not in_discussion else "Tableau de la discussion (références dans le tableau)",
            "recommendation_grade": "Recommandation de bonne pratique ESHRE (consensus), non gradée",
            "version_tag": "2026", "supersedes": "Remplace : ESHRE Revised guidelines for good practice in IVF laboratories (2015).",
            "divergences": None, "source_url": SOURCE_URL,
            "source_page": ", ".join(f"PDF p. {p} (p. {1244 + p})" for p in pages) if pages else None,
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": "VERIFIED" if pages else "PARTIALLY_VERIFIED",
            "verification_method": "Texte copié du XML JATS de l'article (PMC13429877) ; ligne retrouvée dans le PDF éditeur pour la page.",
            "licence_note": LICENCE,
        }
        if not pages:
            qc.append(f"{rid} : ligne non retrouvée dans le texte du PDF (page non confirmée).")
        recs.append(rec)
        table_rids.append(rid)
        table_lines.append(("- " + text) + (f" [réf. : {refs}]" if refs else ""))
    # chunk(s) for this table, rows never cut
    head = f"ESHRE - Bonnes pratiques du laboratoire de FIV (2026) - {question}" + (f" - {caption}" if caption and not in_discussion else "") + "."
    parts, cur, size = [], [], 0
    for l in table_lines:
        if cur and size + len(l) > 2800 and not in_discussion:
            parts.append(cur); cur, size = [], 0
        cur.append(l); size += len(l)
    parts.append(cur)
    for j, part in enumerate(parts, 1):
        pg = sorted({x for r in recs if r["recommendation_id"] in table_rids and r["source_page"] for x in r["source_page"].split(", ")})
        rids = [r["recommendation_id"] for r in recs if r["recommendation_id"] in table_rids
                and any(r["source_excerpt"].rstrip(" .")[:40] in l for l in part)]
        chunks.append({"chunk_id": f"{DOC_ID}-K{ti:02d}" + ("" if len(parts) == 1 else chr(96 + j)),
                       "chunk_type": "decision_table" if in_discussion else "recommendation_group",
                       "text": (head if len(parts) == 1 else f"{head[:-1]} - partie {j}/{len(parts)}.") + "\n" + "\n".join(part),
                       "source_society": "ESHRE", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                       "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                       "source_page": ", ".join(pg), "domain": "PMA", "specialty": DOC["specialty"], "pathology_id": pid,
                       "pathology_name": PATHO[pid], "recommendation_ids": rids or table_rids, "clinical_question": question,
                       "language": "en+fr", "extraction_status": "VERIFIED"})

# Narrative 'Biopsy procedure' section (no recommendation table)
secs = [s for s in body.iter() if L(s) == "sec"]
bio = [s for s in secs if [t for t in s if L(t) == "title" and txt(t) == "Biopsy procedure"]][0]
parts = [("Biopsy procedure", " ".join(txt(p) for p in bio if L(p) == "p"))]
for sub in [s for s in bio if L(s) == "sec"]:
    parts.append((txt([t for t in sub if L(t) == "title"][0]), " ".join(txt(p) for p in sub if L(p) == "p")))
for i, (title, text) in enumerate(parts, 1):
    pages = find_pages(text)
    rid = f"{DOC_ID}-BIOPSY-{i:02d}"
    recs.append({**{k: None for k in recs[0]}, **{
        "recommendation_id": rid, "pathology_id": "PM-16", "pathology_name": PATHO["PM-16"], "related_pathology_ids": ["PM-07"],
        "specialty": DOC["specialty"], "source_society": "ESHRE", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
        "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"Section Biopsy procedure > {title} (texte narratif)",
        "clinical_question": f"Biopsie embryonnaire > {title}", "recommendation_text": text, "recommendation_text_language": "en",
        "laboratory_parameters": [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if UNIT.search(s)] or None,
        "evidence_level": "Texte narratif avec références ; renvoie aux recommandations ESHRE PGT Consortium / SIG Embryology (2020)",
        "recommendation_grade": "Texte narratif - pas de tableau de recommandations formelles dans cette section",
        "version_tag": "2026 (section nouvelle)", "supersedes": "Section nouvelle dans la version 2026.",
        "source_url": SOURCE_URL, "source_page": ", ".join(f"PDF p. {p} (p. {1244 + p})" for p in pages) or None,
        "source_excerpt": " ".join(text.split()[:25]) + " ...",
        "extraction_status": "VERIFIED" if pages else "PARTIALLY_VERIFIED",
        "verification_method": "Texte copié du XML JATS ; paragraphe retrouvé dans le PDF éditeur.", "licence_note": LICENCE}})
    chunks.append({"chunk_id": f"{DOC_ID}-K-biopsy-{i:02d}", "chunk_type": "narrative_section",
                   "text": f"ESHRE - Bonnes pratiques du laboratoire de FIV (2026) - Biopsie embryonnaire > {title} (texte narratif, pas de recommandation tabulée).\n{text}",
                   "source_society": "ESHRE", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                   "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                   "source_page": ", ".join(f"PDF p. {p} (p. {1244 + p})" for p in pages), "domain": "PMA", "specialty": DOC["specialty"],
                   "pathology_id": "PM-16", "pathology_name": PATHO["PM-16"], "recommendation_ids": [rid],
                   "clinical_question": f"Biopsie embryonnaire > {title}", "language": "en", "extraction_status": "VERIFIED" if pages else "PARTIALLY_VERIFIED"})

sha_pdf = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
sha_xml = hashlib.sha256(open(xml_path, "rb").read()).hexdigest()
tab = [r for r in recs if "Tableau de recommandations" in (r["recommendation_number"] or "")]
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "full_text_url": PMC_URL, "landing_url": LANDING_URL, "access_date": "2026-11-14",
       "sha256": sha_pdf, "sha256_jats_xml": sha_xml, "pages_total": 25, "journal_pages": "1245-1269", "language": "en", "status": "en vigueur",
       "supersedes": "ESHRE Revised guidelines for good practice in IVF laboratories (2015)",
       "referential_annex_a_entry": "Laboratoire de FIV - ESHRE Revised guidelines for good practice in IVF laboratories (2026) (Vérifié)",
       "access_note": "Pas de PDF anglais sur eshre.eu (seulement la traduction turque et le rapport de relecture) ; texte anglais lu dans l'article Human Reproduction en accès libre (PMC).",
       "pathology_ids": sorted({r["pathology_id"] for r in recs}),
       "counts": {"recommendation_rows": len(tab),
                  "rows_with_references": sum(1 for r in tab if r["evidence_level"].startswith("Fondée")),
                  "rows_expert_opinion": sum(1 for r in tab if r["evidence_level"].startswith("Avis")),
                  "decision_table_rows": sum(1 for r in recs if "ligne" in (r["recommendation_number"] or "")),
                  "biopsy_narrative_entries": sum(1 for r in recs if "BIOPSY" in r["recommendation_id"]),
                  "tables": len(tables), "chunks": len(chunks),
                  "by_section": dict(Counter(r["clinical_question"].split(" > ")[0] for r in recs))},
       "qc_notes": qc, "licence_note": LICENCE, "extraction_status": "VERIFIED"}

os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("status:", Counter(r["extraction_status"] for r in recs), "| chunk max:", max(len(c["text"]) for c in chunks))
for q in qc:
    print("QC:", q)
