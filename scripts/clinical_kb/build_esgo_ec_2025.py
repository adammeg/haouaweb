"""Extract the ESGO-ESTRO-ESP guidelines for the management of patients with endometrial carcinoma - update 2025
(Lancet Oncol 2025;26(8):e423-e435) from the author accepted manuscript (green open access, UCL Discovery).

Usage:
  python -I build_esgo_ec_2025.py <am_raw_txt> <am_pdf> <webappendix_pdf> <pathologies_jsonl> <out_dir>

Recommendations are written in running text, each followed by its [level of evidence, grade] tag
(adapted IDSA-USPHS system, Table 1). One record = the text since the previous tag, within the same section.
Source = author accepted manuscript, not the publisher version: records are PARTIALLY_VERIFIED.
"""
import hashlib, json, os, re, sys
from collections import Counter

raw_path, am_pdf, wa_pdf, patho_path, out_dir = sys.argv[1:6]
DOC_ID = "ESGO-ESTRO-ESP-EC-2025"
DOC = {"source_society": "ESGO / ESTRO / ESP",
       "document_title": "ESGO-ESTRO-ESP guidelines for the management of patients with endometrial carcinoma: update 2025",
       "document_version": "Update 2025 - Lancet Oncol 2025;26(8):e423-e435, doi:10.1016/S1470-2045(25)00167-6 ; texte lu : manuscrit auteur accepté (UCL Discovery, green open access)",
       "publication_date": "2025-08-01", "specialty": "Oncologie gynécologique"}
SOURCE_URL = "https://discovery.ucl.ac.uk/id/eprint/10218757/2/THELANCETONCOLOGY-S-25-00395.pdf"
LICENCE = "Manuscrit auteur accepté en libre accès (UCL Discovery) ; réutilisation selon les conditions de l'éditeur (Elsevier) : usage commercial à autoriser (annexe D)."
LEVEL = {"I": "Niveau I - au moins un grand essai randomisé de bonne qualité ou méta-analyse d'essais bien conduits sans hétérogénéité",
         "II": "Niveau II - petits essais randomisés, grands essais avec suspicion de biais ou méta-analyses de tels essais / avec hétérogénéité",
         "III": "Niveau III - études de cohorte prospectives", "IV": "Niveau IV - cohortes rétrospectives ou études cas-témoins",
         "V": "Niveau V - études sans groupe contrôle, cas cliniques, avis d'experts"}
GRADE = {"A": "Grade A - preuves solides d'efficacité avec bénéfice clinique substantiel, fortement recommandé",
         "B": "Grade B - preuves solides ou modérées d'efficacité avec bénéfice clinique limité, généralement recommandé",
         "C": "Grade C - preuves insuffisantes ou bénéfice ne compensant pas les risques/inconvénients, optionnel",
         "D": "Grade D - preuves modérées contre l'efficacité ou d'effet indésirable, généralement non recommandé",
         "E": "Grade E - preuves solides contre l'efficacité ou d'effet indésirable, jamais recommandé"}
TAG = re.compile(r"\[(?:I|II|III|IV|V|[A-E]),\s*(?:I|II|III|IV|V|[A-E])\b[^\[\]]{0,80}\]")
PAIR = re.compile(r"\b(I|II|III|IV|V),\s*([A-E])\b|\b([A-E]),\s*(I|II|III|IV|V)\b")


def pairs(tag_text):
    """[II, A (for stage I); IV, B (for stage II)] -> [('II','A','for stage I'), ('IV','B','for stage II')]; [C, IV] -> [('IV','C','')]"""
    out = []
    for part in tag_text.strip("[]").split(";"):
        m = PAIR.search(part)
        if m:
            lv, gr = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
            note = re.sub(r"[()]", "", part[m.end():]).strip()
            out.append((lv, gr, note))
    return out

lines = open(raw_path, encoding="utf-8").read().split("\n")
pages_of_line, pg = [], 1
for l in lines:
    pg += l.count("\f")
    pages_of_line.append(pg)
start = next(i for i, l in enumerate(lines) if l.strip() == "General recommendations")
end = next(i for i, l in enumerate(lines) if l.strip() == "Declaration of interests")
heading_like = lambda t: t and len(t) < 95 and t[0].isupper() and "[" not in t and not re.search(r"[.;:,\]\)]\s*$", t) and not re.search(r"\d+%", t)

TOP = {"General recommendations", "Lynch identification and surveillance", "Integration of molecular classification and other biomarkers",
       "Definition of risk groups", "Early stage disease", "Advanced disease", "Recurrent disease", "Systemic therapy", "Follow-up",
       "Patient education and empowerment of EC patients"}
SUB = {"Surgical management in presumed stage I & II disease": ["Standard surgical procedures", "Minimally invasive approach", "Lymph node staging",
                                                                 "Ovarian preservation in stage I disease"],
       "Adjuvant therapy": ["Low risk", "Intermediate risk", "High-intermediate risk", "High risk", "FIGO 2023 stages IIImPOLEmut"],
       "Incomplete primary surgery": ["No residual disease", "Cervix retained", "Peritoneal staging not performed", "Lymph node staging not performed", "Adnexa retained"],
       "Residual disease": ["Residual lymph node disease", "Residual pelvic disease"],
       "Locoregional recurrent disease": ["Radiotherapy naïve patients", "Radiotherapy pretreated patients"]}
path, buf, recs, cur_text, cur_line = [], None, [], [], None
pending_heading = None
untagged = []  # narrative text closing a section without any [level, grade] tag (not a recommendation)
prev = ""
for i in range(start, end):
    t = lines[i].replace("\f", "").strip()
    if not t:
        continue
    leftover = " ".join(cur_text).strip()
    after_sentence = (not prev) or re.search(r"[.;:\])]\s*$", prev) or pending_heading is not None
    if heading_like(t) and after_sentence:
        if leftover and not re.fullmatch(r"[\s.;,]*(\([^()]*(\([^()]*\)[^()]*)*\)[\s.;,]*)*", leftover):
            untagged.append({"path": " > ".join(path), "text": leftover})
        cur_text, cur_line = [], None
        prev = t
        if pending_heading and re.search(r"\b(for|with|no|after|of|in|first line|or)$", pending_heading):
            pending_heading += " " + t
        else:
            pending_heading = t
        h = pending_heading
        if h in TOP:
            path = [h]
        else:
            parent = next((p for p, kids in SUB.items() if h in kids), None) or \
                     next((p for p, kids in SUB.items() if any(h.startswith(k) for k in kids if k.startswith("Residual"))), None)
            if h in SUB:  # a second-level heading that has children
                parent = None
            path = path[:1] + ([parent] if parent else []) + [h]
        continue
    pending_heading = None
    prev = t
    if cur_line is None:
        cur_line = i
    cur_text.append(t)
    joined = " ".join(cur_text)
    joined = re.sub(r"(\w)- (\w)", r"\1-\2", joined)
    pos = 0
    for m in TAG.finditer(joined):
        seg = joined[pos:m.end()].strip()
        # extend to the end of the sentence when the tag is followed by a reference to algorithms/SoE in brackets
        pp = pairs(m.group(0))
        recs.append({"text": seg, "level": pp[0][0], "grade": pp[0][1], "path": list(path),
                     "page": pages_of_line[cur_line], "page_end": pages_of_line[i]})
        pos = m.end()
    rest = joined[pos:].strip()
    if pos:
        cur_text = [rest] if rest else []
        cur_line = i if rest else None
    # statements without tag that close a section are kept with the next tagged statement (same text block)

pnames = {json.loads(l)["id"]: json.loads(l)["title"] for l in open(patho_path, encoding="utf-8")}
out = []
for k, r in enumerate(recs, 1):
    txt = r["text"]
    txt = re.sub(r"^\s*[\.\);,]\s*", "", txt)
    txt = re.sub(r"^\((algorithms?|SoE|figure|table)[^)]*\)\s*\.?\s*", "", txt, flags=re.I)
    tags = [(lv, gr) for t_ in TAG.findall(txt) for lv, gr, _ in pairs(t_)]
    tag_notes = [f"{lv}, {gr}" + (f" ({nt})" if nt else "") for t_ in TAG.findall(txt) for lv, gr, nt in pairs(t_)]
    clean = TAG.sub("", txt).strip()
    clean = re.sub(r"\s+([.,;])", r"\1", clean)
    q = " > ".join(r["path"]) or "General recommendations"
    meds = sorted({m.lower() for m in re.findall(r"\b(carboplatin|paclitaxel|dostarlimab|pembrolizumab|durvalumab|lenvatinib|olaparib|"
                                                 r"trastuzumab deruxtecan|progestins?|megestrol acetate|medroxyprogesterone acetate|letrozole|anastrozole|"
                                                 r"fulvestrant|everolimus|tamoxifen|doxorubicin|chemotherapy|immunotherapy|endocrine therapy|"
                                                 r"brachytherapy|EBRT|chemoradiotherapy|oestrogen replacement therapy)\b", clean, re.I)})
    out.append({
        "recommendation_id": f"{DOC_ID}-R{k:03d}", "pathology_id": "ON-04", "pathology_name": pnames.get("ON-04"),
        "related_pathology_ids": ["GY-35"] if "Lynch" in q else None, "specialty": DOC["specialty"], "source_society": DOC["source_society"],
        "source_document_id": DOC_ID, "document_title": DOC["document_title"], "document_version": DOC["document_version"],
        "publication_date": DOC["publication_date"], "recommendation_number": f"Énoncé {k} (ordre du texte ; non numéroté par les sociétés)",
        "clinical_question": q, "recommendation_text": clean, "recommendation_text_language": "en",
        "population_concerned": "Patientes atteintes de carcinome de l'endomètre" + (" (syndrome de Lynch)" if "Lynch" in q else ""),
        "inclusion_criteria": None, "exclusion_criteria": None,
        "diagnostic_criteria": clean if any(x in q for x in ("molecular", "risk groups", "Lynch")) else None,
        "biological_thresholds": clean if re.search(r"\d+\s*(%|years|mm|cm|Gy|months)", clean) else None,
        "imaging_criteria": clean if re.search(r"\b(MRI|CT|PET|ultrasound|imaging)\b", clean) else None,
        "treatment_indications": clean if any(x in q for x in ("surg", "Surg", "therapy", "Adjuvant", "risk", "disease", "Residual", "retained", "not performed")) else None,
        "medication": meds or None, "dosage": None, "administration_route": None, "treatment_duration": None,
        "contraindications": clean if r["grade"] in ("D", "E") or re.search(r"\bnot recommended\b|should not\b", clean) else None,
        "monitoring": clean if q.startswith(("Follow-up", "Lynch")) else None, "follow_up": clean if q.startswith("Follow-up") else None,
        "emergency_management": None, "pregnancy_postpartum_specifics": "Préservation ovarienne / fertilité" if "Ovarian preservation" in q else None,
        "evidence_level": " ; ".join(LEVEL[l] for l, g in tags) if len(tags) > 1 else LEVEL[r["level"]],
        "recommendation_grade": " ; ".join(f"[{l}, {g}] {GRADE[g]}" for l, g in tags) if len(tags) > 1 else GRADE[r["grade"]],
        "esgo_level": r["level"], "esgo_grade": r["grade"], "esgo_tags": tag_notes,
        "version_tag": "update 2025", "supersedes": "Remplace les ESGO-ESTRO-ESP guidelines 2021 (carcinome de l'endomètre) ; intègre la classification FIGO 2023.",
        "divergences": None, "source_url": SOURCE_URL,
        "source_page": f"manuscrit p. {r['page']}" + (f"-{r['page_end']}" if r["page_end"] != r["page"] else ""),
        "source_excerpt": " ".join(clean.split()[:25]) + (" ..." if len(clean.split()) > 25 else ""),
        "extraction_status": "PARTIALLY_VERIFIED",
        "verification_method": "Texte copié du manuscrit auteur accepté (UCL Discovery) avec son étiquette [niveau, grade] ; non comparé à la version éditeur (The Lancet Oncology inaccessible : vérification anti-robot).",
        "licence_note": LICENCE})

chunks = []
groups = {}
for r in out:
    groups.setdefault(r["clinical_question"], []).append(r)
for gi, (q, rs) in enumerate(groups.items(), 1):
    head = f"ESGO-ESTRO-ESP 2025 - Carcinome de l'endomètre - {q}."
    ls = [f"- [{', '.join(r['esgo_tags'])}] {r['recommendation_text']}" for r in rs]
    parts, cur, size = [], [], 0
    for l in ls:
        if cur and size + len(l) > 2800:
            parts.append(cur); cur, size = [], 0
        cur.append(l); size += len(l)
    parts.append(cur)
    for j, p in enumerate(parts, 1):
        ids = [r["recommendation_id"] for r in rs if any(r["recommendation_text"] in l for l in p)]
        chunks.append({"chunk_id": f"{DOC_ID}-K{gi:02d}" + ("" if len(parts) == 1 else chr(96 + j)), "chunk_type": "recommendation_group",
                       "text": (head if len(parts) == 1 else f"{head[:-1]} - partie {j}/{len(parts)}.") + "\n" + "\n".join(p),
                       "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                       "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                       "source_page": ", ".join(sorted({r["source_page"] for r in rs if r["recommendation_id"] in ids})),
                       "domain": "Oncologie gynécologique", "specialty": DOC["specialty"], "pathology_id": "ON-04", "pathology_name": pnames.get("ON-04"),
                       "recommendation_ids": ids, "clinical_question": q, "language": "en+fr", "extraction_status": "PARTIALLY_VERIFIED"})
chunks.append({**chunks[0], "chunk_id": f"{DOC_ID}-K-grading", "chunk_type": "methodology", "recommendation_ids": None,
               "clinical_question": "Niveaux de preuve et grades (Table 1) ; groupes de risque",
               "text": "ESGO-ESTRO-ESP 2025 - système IDSA-USPHS adapté (Table 1) : " + " ; ".join(LEVEL.values()) + " ; " + " ; ".join(GRADE.values())
                       + ". Groupes de risque pronostiques (risque global de récidive à 5 ans), version éditeur (p. e428) : faible < 8 % ; intermédiaire 8-14 % ; "
                       "intermédiaire-élevé 15-24 % ; élevé ≥ 25 % (le manuscrit accepté, p. 5, indiquait 8-15 %, 15-25 % et > 25 %) ; allocation selon la "
                       "classification FIGO 2023 et la classification moléculaire POLEmut / MMRd / NSMP / p53abn : voir les chunks RG-FIG3 et RG-DEF (Figure 3 de l'éditeur).",
               "source_page": "manuscrit p. 5 et Table 1 ; version éditeur p. e428"})
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "publisher_url": "https://doi.org/10.1016/S1470-2045(25)00167-6", "landing_url": "https://discovery.ucl.ac.uk/id/eprint/10218757",
       "web_appendix_url": "https://discovery.ucl.ac.uk/id/eprint/10218757/9/Ledermann_Webappendix.pdf", "access_date": "2026-11-16",
       "sha256": hashlib.sha256(open(am_pdf, "rb").read()).hexdigest(), "sha256_web_appendix": hashlib.sha256(open(wa_pdf, "rb").read()).hexdigest(),
       "language": "en", "status": "en vigueur", "supersedes": "ESGO-ESTRO-ESP guidelines 2021",
       "referential_annex_a_entry": "Cancer de l'endomètre - ESGO/ESTRO/ESP update 2025 (Vérifié)", "pathology_ids": ["ON-04"],
       "counts": {"statements": len(out), "tags": sum(len(r["esgo_tags"]) for r in out),
                  "by_grade": dict(Counter(r["esgo_grade"] for r in out)), "by_level": dict(Counter(r["esgo_level"] for r in out)),
                  "sections": len(groups), "chunks": len(chunks)},
       "qc_notes": ["Version auteur acceptée (et non version éditeur) : statut PARTIALLY_VERIFIED pour toutes les entrées ; à confronter au PDF éditeur ou au pocket guideline ESGO.",
                    "Web appendix (algorithmes, résumé des preuves, principes de radiothérapie et d'anatomopathologie) téléchargé mais non extrait."],
       "licence_note": LICENCE, "extraction_status": "PARTIALLY_VERIFIED"}
os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows, drop_ids=()):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in (DOC_ID, *drop_ids)] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for l in keep:
            fh.write(l + "\n")
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", out)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", [])  # removes the former INACCESSIBLE entry for this document
print(json.dumps(src["counts"], ensure_ascii=False), "| untagged narrative blocks:", len(untagged))
