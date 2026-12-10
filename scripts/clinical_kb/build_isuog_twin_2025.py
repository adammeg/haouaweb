"""Extract 'ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy' (UOG 2025;65:253-276)
into the clinical KB.

Usage:
  python -I build_isuog_twin_2025.py <pmc_jats_xml> <article_pdf> <article_pdf_raw_txt> <out_dir>

- Structure/text: JATS XML of the open-access article (PMC11788470, CC BY 4.0).
- Pages: publisher PDF of the same article (PMC open data); journal page = 252 + PDF page.
- Each RECOMMENDATIONS sub-section starts with a box paragraph listing its recommendations; each
  ends with '(GRADE OF RECOMMENDATION: A-D)' or '(GOOD PRACTICE POINT)'. Grades are defined in Appendix 1
  (SIGN-type: the grade reflects the level of supporting evidence).
- Table 1 (Quintero staging of TTTS) and Table 2 (TAPS staging) are kept intact as chunks.
Records are written idempotently per source_document_id; other documents are kept.
"""
import hashlib, json, os, re, sys
import xml.etree.ElementTree as ET
from collections import Counter

xml_path, pdf_path, raw_path, out_dir = sys.argv[1:5]
DOC_ID = "ISUOG-TWIN-2025"
DOC = {"source_society": "ISUOG", "specialty": "Échographie obstétricale / médecine fœtale",
       "document_title": "ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy",
       "document_version": "Mise à jour 2025 - Ultrasound Obstet Gynecol 2025;65(2):253-276, doi:10.1002/uog.29166 (en ligne le 15 janvier 2025)",
       "publication_date": "2025-01-15"}
SOURCE_URL = "https://doi.org/10.1002/uog.29166"
PMC_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC11788470/"
LICENCE = "Article en accès libre, licence CC BY 4.0 : réutilisation permise avec citation."
PATHO = {"OB-55": "Grossesse gémellaire et multiple", "OB-12": "Thérapie et chirurgie fœtales"}
GRADE_DEF = {
    "A": "Grade A : au moins une méta-analyse, revue systématique ou ECR de niveau 1++ directement applicable, ou ensemble de preuves principalement de niveau 1+ cohérent",
    "B": "Grade B : ensemble de preuves de niveau 2++ directement applicable et cohérent, ou extrapolation d'études de niveau 1++ ou 1+",
    "C": "Grade C : ensemble de preuves de niveau 2+ directement applicable et cohérent, ou extrapolation d'études de niveau 2++",
    "D": "Grade D : preuves de niveau 3 (séries de cas) ou 4 (avis d'experts)",
}
SEC_FR = {
    "Dating of twin pregnancy": "Datation de la grossesse gémellaire",
    "Determining chorionicity and amnionicity in twin pregnancy": "Détermination de la chorionicité et de l'amnionicité",
    "Labeling of twin fetuses": "Étiquetage des jumeaux",
    "Routine monitoring of twin pregnancy with ultrasound": "Surveillance échographique de routine",
    "Screening for chromosomal abnormalities in twin pregnancy": "Dépistage des anomalies chromosomiques",
    "Invasive prenatal diagnosis in twin pregnancy": "Diagnostic prénatal invasif",
    "Implications of discordance in NT or CRL in the first trimester in twin pregnancy": "Discordance de clarté nucale ou de LCC au 1er trimestre",
    "Ultrasound screening for structural abnormalities in twin pregnancy": "Dépistage échographique des anomalies morphologiques",
    "Managing twin pregnancy discordant for fetal anomaly": "Grossesse gémellaire discordante pour une anomalie",
    "Selective feticide in twin pregnancy": "Fœticide sélectif",
    "Screening for risk of preterm birth in twin pregnancy": "Dépistage du risque d'accouchement prématuré",
    "Diagnostic criteria and investigations for sFGR": "RCIU sélectif : critères diagnostiques et bilan",
    "Screening for FGR in twin pregnancy": "Dépistage du RCIU",
    "Classification of monochorionic twin pregnancy complicated by sFGR": "Classification du RCIU sélectif monochorial",
    "Managing dichorionic twin pregnancy complicated by sFGR": "RCIU sélectif bichorial : prise en charge",
    "Managing monochorionic twin pregnancy complicated by sFGR": "RCIU sélectif monochorial : prise en charge",
    "Managing the surviving twin after demise of its cotwin": "Jumeau survivant après décès du cojumeau",
    "Screening, diagnosis and management of FGR in twin pregnancy": "RCIU en grossesse gémellaire",
    "Screening, diagnosis, staging and management of TTTS": "Syndrome transfuseur-transfusé (STT)",
    "Staging of TTTS": "STT : stadification", "Screening for TTTS": "STT : dépistage",
    "Prognosis for monochorionic twin pregnancy with amniotic fluid discordance": "Discordance de liquide amniotique en monochorial",
    "Treatment of TTTS": "STT : traitement",
    "Follow‐up and optimal gestational age for delivery in twin pregnancy with TTTS": "STT : suivi et terme d'accouchement",
    "Screening, diagnosis and management of TAPS": "TAPS : dépistage, diagnostic et prise en charge",
    "Management of TRAP sequence": "Séquence TRAP", "Management of MCMA twins": "Jumeaux monochoriaux monoamniotiques (MCMA)",
    "Diagnosis and management of conjoined twins": "Jumeaux conjoints",
}
FETAL_THERAPY = ("feticide", "TTTS", "TAPS", "TRAP", "conjoined", "sFGR", "demise")

L = lambda e: e.tag.split("}")[-1]
txt = lambda e: " ".join("".join(e.itertext()).split())
root = ET.parse(xml_path).getroot()
art = [e for e in root.iter() if L(e) == "article"][0]
body = [e for e in art.iter() if L(e) == "body"][0]
parent = {c: p for p in art.iter() for c in p}
MK = re.compile(r"\((GRADE OF RECOMMENDATION: ?([A-D])|GOOD PRACTICE POINT)\)\.?", re.I)

raw_pages = open(raw_path, encoding="utf-8").read().split("\f")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("ﬁ", "fi").replace("ﬂ", "fl").replace("‐", "-"))
npages = [norm(p) for p in raw_pages]


def find_pages(text):
    k = norm(re.sub(r"\(GRADE OF RECOMMENDATION.*$|\(GOOD PRACTICE POINT.*$", "", text, flags=re.I))
    for probe in (k[:60], k[:35], k[-40:], k[15:50]):
        if len(probe) < 15:
            continue
        hits = [i + 1 for i, p in enumerate(npages) if probe in p]
        if hits:
            return hits[:2]
    return []


def sec_titles(e):
    out = []
    while e in parent:
        e = parent[e]
        if L(e) == "sec":
            t = [x for x in e if L(x) == "title"]
            if t:
                out.append(txt(t[0]))
    return [x for x in reversed(out) if x not in ("RECOMMENDATIONS",)]


boxes = [e for e in body.iter() if L(e) == "p" and L(parent[e]) == "sec" and MK.search(txt(e))]
recs, qc = [], []
for bi, box in enumerate(boxes, 1):
    path = sec_titles(box)
    title = path[-1]
    lis = [li for li in box.iter() if L(li) == "list-item" and MK.search(txt(li))]
    items = [txt(li) for li in lis]
    rest = txt(box)
    for it in items:
        rest = rest.replace(it, " ")
    rest = re.sub(r"^\s*\d+\s*", "", rest).strip()  # leading footnote/xref number
    for m in re.finditer(r"(.+?" + MK.pattern + r")", rest, re.I):
        frag = m.group(1).strip()
        if len(frag) > 20:
            items.append(frag)
    n_markers = len(MK.findall(txt(box)))
    if len(items) != n_markers:
        qc.append(f"Encadré « {title} » : {n_markers} grades pour {len(items)} recommandations extraites.")
    is_mc = any(k in " ".join(path) for k in ("COMPLICATIONS UNIQUE",))
    pid = "OB-55"
    related = ["OB-12"] if any(k.lower() in (title + " " + " ".join(items)).lower() for k in FETAL_THERAPY) else []
    for k, it in enumerate(items, 1):
        it = re.sub(r"\s+", " ", it).strip()
        m = list(MK.finditer(it))[-1]
        grade = m.group(2).upper() if m.group(2) else None
        text = it[: m.start()].strip().rstrip(".") + "."
        pages = find_pages(it)
        rid = f"{DOC_ID}-S{bi:02d}-{k:02d}"
        rec = {
            "recommendation_id": rid, "pathology_id": pid, "pathology_name": PATHO[pid], "related_pathology_ids": related or None,
            "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "recommendation_number": f"Encadré {bi} « {title} », recommandation {k} (non numérotée par l'ISUOG)",
            "clinical_question": " > ".join(SEC_FR.get(x, x) for x in path if x != "COMPLICATIONS UNIQUE TO MONOCHORIONIC TWIN PREGNANCY")
                                 + (" (complications propres au monochorial)" if is_mc else ""),
            "recommendation_text": text, "recommendation_text_language": "en",
            "population_concerned": "Grossesses gémellaires" + (" monochoriales" if is_mc or "monochorionic" in text.lower() and "dichorionic" not in text.lower() else ""),
            "inclusion_criteria": None, "exclusion_criteria": None, "diagnostic_criteria": None, "biological_thresholds": None,
            "imaging_criteria": None, "treatment_indications": None, "medication": None, "dosage": None, "administration_route": None,
            "treatment_duration": None, "contraindications": None, "monitoring": None, "follow_up": None, "emergency_management": None,
            "pregnancy_postpartum_specifics": "Grossesse (échographie anténatale)",
            "numeric_criteria": [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if re.search(r"\d", s)] or None,
            "evidence_level": GRADE_DEF[grade] if grade else "Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe",
            "recommendation_grade": f"Grade {grade} (ISUOG, Appendix 1)" if grade else "Good practice point (GPP), non gradé",
            "version_tag": "2025 (mise à jour)", "supersedes": "Remplace : ISUOG Practice Guidelines: role of ultrasound in twin pregnancy (UOG 2016;47:247-263).",
            "divergences": None, "source_url": SOURCE_URL,
            "source_page": ", ".join(f"PDF p. {p} (p. {252 + p})" for p in pages) if pages else None,
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": "VERIFIED" if pages else "PARTIALLY_VERIFIED",
            "verification_method": "Texte copié du XML JATS (PMC11788470) ; recommandation retrouvée dans le PDF éditeur pour la page.",
            "licence_note": LICENCE,
        }
        # targeted structured fields, copied from the text
        t = text
        if re.search(r"chorionicity|amnionicity|lambda|T sign", t, re.I):
            rec["imaging_criteria"] = t
        if re.search(r"\bdated?\b|crown|head circumference", t, re.I):
            rec["diagnostic_criteria"] = t
        if re.search(r"every \d+ weeks|weekly|scanned|Doppler should be assessed|follow", t, re.I):
            rec["monitoring"] = t
        if re.search(r"cervical.length|\bmm\b", t, re.I) and "preterm" in (title + t).lower():
            rec["imaging_criteria"] = t
        if re.search(r"laser|feticide|potassium chloride|coagulation|Cesarean|delivery|treatment of choice|radiofrequency", t, re.I):
            rec["treatment_indications"] = t
        if re.search(r"defined|diagnosis of TAPS|is based on|discordance is|MoM|centile", t, re.I):
            rec["diagnostic_criteria"] = t
        meds = [d for d in ("potassium chloride", "lignocaine", "vaginal progesterone", "progesterone", "corticosteroids", "aspirin")
                if d in t.lower()]
        if "vaginal progesterone" in meds and "progesterone" in meds:
            meds.remove("progesterone")
        if meds:
            rec["medication"] = meds
            if "vaginal progesterone" in meds:
                rec["administration_route"] = "Voie vaginale"
                rec["treatment_indications"] = t
        if re.search(r"referred to a (regional|tertiary)", t, re.I):
            rec["follow_up"] = t
        if not pages:
            qc.append(f"{rid} : recommandation non retrouvée dans le texte du PDF.")
        recs.append(rec)

# Staging tables (Table 1 Quintero, Table 2 TAPS)
chunks = []
tables = [t for t in body.iter() if L(t) == "table-wrap"]
for ti, tw in enumerate(tables, 1):
    cap = " ".join(txt(x) for x in tw if L(x) in ("label", "caption"))
    cap = re.sub(r"\s*\d+(\s*,\s*\d+)*\s*$", "", cap)
    rows = []
    for tr in [x for x in tw.iter() if L(x) == "tr"]:
        rows.append(" | ".join(txt(c) for c in tr if L(c) in ("td", "th")))
    pages = find_pages(rows[1] if len(rows) > 1 else cap)
    path = sec_titles(tw)
    rid = f"{DOC_ID}-TABLE{ti}"
    recs.append({**{k: None for k in recs[0]}, **{
        "recommendation_id": rid, "pathology_id": "OB-55", "pathology_name": PATHO["OB-55"], "related_pathology_ids": ["OB-12"],
        "specialty": DOC["specialty"], "source_society": "ISUOG", "source_document_id": DOC_ID, "document_title": DOC["document_title"],
        "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"Tableau {ti} (classification)", "clinical_question": " > ".join(SEC_FR.get(x, x) for x in path[1:]) or cap,
        "recommendation_text": cap + " : " + " / ".join(rows), "recommendation_text_language": "en",
        "diagnostic_criteria": " / ".join(rows[1:]),
        "recommendation_grade": "Tableau de classification (non gradé)", "evidence_level": None,
        "version_tag": "2025 (mise à jour)", "source_url": SOURCE_URL,
        "source_page": ", ".join(f"PDF p. {p} (p. {252 + p})" for p in pages) or None,
        "source_excerpt": cap[:150], "extraction_status": "VERIFIED" if pages else "PARTIALLY_VERIFIED",
        "verification_method": "Tableau copié du XML JATS ; ligne retrouvée dans le PDF éditeur.", "licence_note": LICENCE}})


def chunk(cid, text, pages, rids, q, ctype, pid="OB-55"):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": "ISUOG", "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "source_url": SOURCE_URL, "source_page": pages, "domain": "Obstétrique / échographie", "specialty": DOC["specialty"],
            "pathology_id": pid, "pathology_name": PATHO[pid], "recommendation_ids": rids, "clinical_question": q, "language": "en+fr",
            "extraction_status": "VERIFIED"}


groups = {}
for r in recs:
    groups.setdefault(r["clinical_question"], []).append(r)
for gi, (q, rs) in enumerate(groups.items(), 1):
    if rs[0]["recommendation_number"].startswith("Tableau"):
        r = rs[0]
        chunks.append(chunk(f"{DOC_ID}-T{r['recommendation_id'][-1]}", "ISUOG - Grossesse gémellaire (2025) - tableau complet - " + r["recommendation_text"].replace(" / ", "\n"),
                            r["source_page"], [r["recommendation_id"]], q, "table"))
        continue
    lines = [f"ISUOG - Échographie et grossesse gémellaire (2025) - {q}."]
    for r in rs:
        g = r["recommendation_grade"].split(" (")[0]
        lines.append(f"- [{g}] {r['recommendation_text']}")
    pg = sorted({x for r in rs if r["source_page"] for x in r["source_page"].split(", ")})
    chunks.append(chunk(f"{DOC_ID}-K{gi:02d}", "\n".join(lines), ", ".join(pg), [r["recommendation_id"] for r in rs], q, "recommendation_group",
                        "OB-55"))
chunks.append(chunk(f"{DOC_ID}-K-grading",
    "ISUOG - Grossesse gémellaire (2025) - lecture des grades (Appendix 1) : niveaux de preuve 1++ à 4 ; grade A (méta-analyses/ECR de niveau 1++ "
    "ou 1+ cohérents), B (niveau 2++ ou extrapolation de 1++/1+), C (niveau 2+ ou extrapolation de 2++), D (niveau 3 ou 4 : séries de cas, avis d'experts). "
    "Le grade ISUOG traduit le niveau des preuves disponibles ; les zones sans preuve sont des « good practice points ».",
    ", ".join(f"PDF p. {i + 1} (p. {253 + i})" for i, p in enumerate(open(raw_path, encoding="utf-8").read().split("")) if "1++" in p) or None,
    None, "Interprétation des grades ISUOG", "methodology"))  # page of Appendix 1 (grading table)

sha_pdf = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
sha_xml = hashlib.sha256(open(xml_path, "rb").read()).hexdigest()
main = [r for r in recs if not r["recommendation_id"].split("-")[-1].startswith("TABLE")]
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "full_text_url": PMC_URL, "access_date": "2026-11-14", "sha256": sha_pdf, "sha256_jats_xml": sha_xml,
       "pages_total": 24, "journal_pages": "253-276", "language": "en", "status": "en vigueur",
       "supersedes": "ISUOG Practice Guidelines: role of ultrasound in twin pregnancy (2016)",
       "referential_annex_a_entry": "Grossesses gémellaires (échographie) - ISUOG Twin pregnancy, update 2025 (Vérifié)",
       "pathology_ids": ["OB-55", "OB-12"],
       "counts": {"recommendations": len(main), "by_grade": dict(Counter(r["recommendation_grade"].split(" (")[0] for r in main)),
                  "boxes": len(boxes), "staging_tables": len(tables), "chunks": len(chunks)},
       "qc_notes": qc, "licence_note": LICENCE, "extraction_status": "VERIFIED"}

os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for l in keep:
            fh.write(l + "\n")
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("status:", Counter(r["extraction_status"] for r in recs), "| chunk max:", max(len(c["text"]) for c in chunks))
for q in qc:
    print("QC:", q)
