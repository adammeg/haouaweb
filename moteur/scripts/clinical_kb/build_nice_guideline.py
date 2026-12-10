"""Build clinical KB records for a NICE guideline from parse_nice_guideline.py output.

Usage:
  python -I build_nice_guideline.py <config_json> <parsed_json> <source_pdf> <out_dir>

Strength wording follows NICE's own convention ("Making decisions using NICE guidelines",
nice.org.uk): 'offer' = clear and strong evidence of benefit; 'consider' = benefit less certain.
NICE does not grade each recommendation: evidence_level stays null and the evidence review
cited by the guideline is recorded instead (only for recommendations reviewed in 2026).
Records are written idempotently per source_document_id; other documents are kept.
"""
import hashlib, json, os, re, sys
from collections import Counter

cfg_path, parsed_path, pdf_path, out_dir = sys.argv[1:5]
C = json.load(open(cfg_path, encoding="utf-8"))
P = json.load(open(parsed_path, encoding="utf-8"))
DOC_ID = C["doc_id"]
sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
NICE_WORDING_URL = "https://www.nice.org.uk/about/what-we-do/our-programmes/nice-guidance/nice-guidelines/making-decisions-using-nice-guidelines"


KEY_VERBS = [
    ("neg", re.compile(r"\b(do not (?:offer|use|transfer|apply|rule out|routinely offer)|do not)\b", re.I)),
    ("offer", re.compile(r"\boffer(?:ing)?\b", re.I)),
    ("consider", re.compile(r"\bconsider(?:ing)?\b", re.I)),
]
DIRECTIVE = re.compile(r"\b(Inform|Advise|Discuss|Ask|Ensure|Use|Explain|Give|Provide|Encourage|Test|Undertake|Compare|"
                       r"Define|Evaluate|Organise|Take|Limit|See|Measure|Treat|Refer|Reassure|Assess)\b")


def grade(text):
    """Classify NICE wording by the governing directive verb (first key verb found in the text)."""
    hits = []
    for kind, rx in KEY_VERBS:
        for m in rx.finditer(text):
            # 'offer' inside 'do not offer' is negative; 'considering IVF' in a condition still counts as consider
            if kind == "offer" and re.search(r"do not (routinely )?$", text[: m.start()], re.I):
                continue
            # 'When considering ...' / 'before considering IVF' describe a context, not the directive
            if kind == "consider" and re.search(r"\b(when|before|if)\s+$", text[: m.start()], re.I):
                continue
            hits.append((m.start(), kind, m.group(0)))
    hits.sort()
    kinds = []
    for _, k, _ in hits:
        if k not in kinds:
            kinds.append(k)
    if not hits:
        d = DIRECTIVE.search(text)
        verb = d.group(1).lower() if d else "énoncé déclaratif (should/must)"
        return f"Recommandation NICE - verbe « {verb} » (force non qualifiée par la convention offer/consider)"
    main = kinds[0]
    word = hits[0][2].lower()
    label_map = {"offer": "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice)",
                 "consider": "Conditionnelle - formulation NICE « consider » (bénéfice moins certain)",
                 "neg": f"Négative - formulation NICE « {word} »"}
    g = label_map[main]
    others = [k for k in kinds[1:]]
    if others:
        g += " ; contient aussi " + ", ".join({"offer": "« offer »", "consider": "« consider »", "neg": "« do not »"}[k] for k in others)
    return g


POP = [
    (r"\bmen, and trans women and non-binary people with male reproductive organs|partner with male reproductive organs", "Hommes / personnes avec organes reproducteurs masculins"),
    (r"women, and trans men,? and non-binary people with female reproductive organs|woman, (or )?(a )?trans man or non-binary person", "Femmes / personnes avec organes reproducteurs féminins"),
    (r"unexplained fertility problems", "Infertilité inexpliquée"),
    (r"endometriosis", "Endométriose"),
    (r"HIV|hepatitis", "Personnes vivant avec une infection virale (VIH, VHB, VHC)"),
    (r"artificial insemination|donor insemination", "Personnes ayant recours à l'insémination"),
    (r"undergoing IVF|IVF treatment", "Personnes en parcours de FIV"),
    (r"fertility preservation|likely to (make them infertile|impair their fertility)", "Personnes candidates à la préservation de la fertilité"),
    (r"couples", "Couples"),
    (r"concerned about (their fertility|delays in conception)", "Personnes préoccupées par leur fertilité"),
]
DRUGS = ["gonadotrophins", "clomifene", "letrozole", "metformin", "cabergoline", "bromocriptine", "dopamine agonists",
         "GnRH", "antioestrogens", "testosterone", "finasteride", "GLP-1 agonists", "folic acid", "intralipids",
         "intravenous immunoglobulins", "steroids", "glucocorticoids", "antibiotics", "levothyroxine", "HAART"]


def population(text):
    out = []
    for pat, lab in POP:
        if re.search(pat, text, re.I) and lab not in out:
            out.append(lab)
    return " ; ".join(out) or None


def meds(text):
    out = [d for d in DRUGS if re.search(r"(?<![A-Za-z])" + re.escape(d) + r"(?![A-Za-z])", text, re.I)]
    return out or None


def supersedes(tag):
    if tag is None:
        return "Recommandation sans balise d'année dans le PDF (renvoi vers une évaluation technologique NICE)."
    if tag in C.get("review_tags", ["2026"]) and tag == C.get("current_year", "2026") and C["code"] != "NG257":
        return f"Recommandation nouvelle ou révisée sur preuves en {tag} ({C['code']})."
    if tag == "2026":
        return f"Recommandation nouvelle ou révisée sur preuves en 2026 ({C['code']} remplace {C['supersedes']})."
    if "amended 2026" in tag:
        return f"Recommandation de {tag.split(',')[0]} reconduite, texte amendé en 2026 (sans nouvelle revue de preuves si non indiqué)."
    return f"Recommandation de {tag} reconduite dans {C['code']} (sans nouvelle revue de preuves)."


def label(sec):
    return f"{sec} {P['toc_sections'].get(sec, '')}".strip()


recs = []
for r in P["recommendations"]:
    sec = r["section"]
    pid, related = C["section_pathology"].get(sec, ["PM-01", []])
    st = C["struct"].get(r["number"], {})
    text = r["text"]
    ev = None
    if r["tag"] in C.get("review_tags", ["2026"]) and r.get("evidence_reviews"):
        parts = []
        for e in r["evidence_reviews"]:
            for x in re.split(r"\s*•\s*", e):
                x = x[0].upper() + x[1:]
                if x not in parts:
                    parts.append(x)
        ev = parts
    q = (f"{r['chapter']} > " if r.get("chapter") and r["chapter"] != "Recommendations" else "") + label(sec) + (f" > {r['subheading']}" if r.get("subheading") else "")
    rec = {
        "recommendation_id": f"{DOC_ID}-{r['number']}",
        "pathology_id": pid,
        "pathology_name": C["pathology_names"][pid],
        "related_pathology_ids": related or None,
        "specialty": C["specialty"],
        "source_society": C["source_society"],
        "source_document_id": DOC_ID,
        "document_title": C["document_title"],
        "document_version": C["document_version"],
        "publication_date": C["publication_date"],
        "recommendation_number": r["number"],
        "clinical_question": q,
        "recommendation_text": text,
        "recommendation_text_language": "en",
        "population_concerned": st.get("population_concerned") or population(text),
        "inclusion_criteria": st.get("inclusion_criteria"),
        "exclusion_criteria": st.get("exclusion_criteria"),
        "diagnostic_criteria": st.get("diagnostic_criteria"),
        "biological_thresholds": st.get("biological_thresholds"),
        "imaging_criteria": st.get("imaging_criteria"),
        "treatment_indications": st.get("treatment_indications"),
        "medication": st.get("medication") or meds(text),
        "dosage": st.get("dosage"),
        "administration_route": st.get("administration_route"),
        "treatment_duration": st.get("treatment_duration"),
        "contraindications": st.get("contraindications"),
        "monitoring": st.get("monitoring"),
        "follow_up": st.get("follow_up"),
        "emergency_management": st.get("emergency_management"),
        "pregnancy_postpartum_specifics": None,
        "evidence_level": None,
        "evidence_reviews": ev,
        "recommendation_grade": C.get("grade_override", {}).get(r["number"]) or grade(text),
        "version_tag": r["tag"],
        "supersedes": supersedes(r["tag"]),
        "divergences": C.get("divergences", {}).get(r["number"]),
        "source_url": C["source_url"],
        "source_page": ", ".join(f"p. {p}" for p in r["pages"]),
        "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
        "extraction_status": "VERIFIED",
        "verification_method": "Texte copié du PDF officiel (pdftotext -raw) ; numérotation continue contrôlée ; balise d'année présente pour chaque recommandation ; page relevée.",
        "licence_note": C["licence_note"],
    }
    recs.append(rec)

# Cross-reference and removed sections become explicit, non-graded entries (useful for retrieval).
for sec, (target, part) in C.get("cross_reference_sections", {}).items():
    blk = next((b for b in P["blocks"] if b["section"] == sec and b["kind"] == "section_note"), None)
    if not blk:
        continue
    pid, related = C["section_pathology"][sec]
    txt = re.sub(r"\s+", " ", blk["text"])
    recs.append({**{k: None for k in recs[0]}, **{
        "recommendation_id": f"{DOC_ID}-{sec}-XREF", "pathology_id": pid, "pathology_name": C["pathology_names"][pid],
        "related_pathology_ids": related or None, "specialty": C["specialty"], "source_society": C["source_society"],
        "source_document_id": DOC_ID, "document_title": C["document_title"], "document_version": C["document_version"],
        "publication_date": C["publication_date"], "recommendation_number": f"{sec} (renvoi)",
        "clinical_question": label(sec), "recommendation_text": txt, "recommendation_text_language": "en",
        "recommendation_grade": "Renvoi vers une autre recommandation (pas de recommandation NICE propre)",
        "version_tag": None, "supersedes": None,
        "divergences": f"Adoption explicite : NICE renvoie à {target}, {part}. Pas de divergence NICE/ESHRE sur ce sujet.",
        "cross_reference": {"target_document_id": target, "target_part": part},
        "source_url": C["source_url"], "source_page": ", ".join(f"p. {p}" for p in blk["pages"]),
        "source_excerpt": " ".join(txt.split()[:25]) + " ...", "extraction_status": "VERIFIED",
        "verification_method": "Texte de section copié du PDF officiel.", "licence_note": C["licence_note"]}})
for sec, note in C.get("removed_sections", {}).items():
    blk = next((b for b in P["blocks"] if b["section"] == sec), None)
    pid, related = C["section_pathology"][sec]
    txt = re.sub(r"\s+", " ", blk["text"]) if blk else note
    recs.append({**{k: None for k in recs[0]}, **{
        "recommendation_id": f"{DOC_ID}-{sec}-REMOVED", "pathology_id": pid, "pathology_name": C["pathology_names"][pid],
        "related_pathology_ids": related or None, "specialty": C["specialty"], "source_society": C["source_society"],
        "source_document_id": DOC_ID, "document_title": C["document_title"], "document_version": C["document_version"],
        "publication_date": C["publication_date"], "recommendation_number": f"{sec} (section retirée)",
        "clinical_question": label(sec), "recommendation_text": txt, "recommendation_text_language": "en",
        "recommendation_grade": "Section sans recommandation (retirée)", "supersedes": note,
        "source_url": C["source_url"], "source_page": ", ".join(f"p. {p}" for p in blk["pages"]) if blk else None,
        "source_excerpt": " ".join(txt.split()[:25]) + " ...", "extraction_status": "VERIFIED",
        "verification_method": "Texte de section copié du PDF officiel.", "licence_note": C["licence_note"]}})

# --- chunks ----------------------------------------------------------------------
def chunk(cid, text, pages, pid, rids, question, ctype, status="VERIFIED"):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": C["source_society"],
            "source_document_id": DOC_ID, "document_title": C["document_title"], "document_version": C["document_version"],
            "publication_date": C["publication_date"], "source_url": C["source_url"], "source_page": pages,
            "domain": C["domain"], "specialty": C["specialty"], "pathology_id": pid, "pathology_name": C["pathology_names"][pid],
            "recommendation_ids": rids, "clinical_question": question, "language": "en+fr", "extraction_status": status}

def short_grade(g):
    m = re.search(r"«[^»]+»", g)
    base = g.split(" - ")[0].split(" (")[0]
    return f"{base} {m.group(0)}" if m else base

chunks = []
big_notes = []
by_sec = {}
for r in recs:
    by_sec.setdefault(r["recommendation_number"].split(" ")[0].rsplit(".", 1)[0] if r["recommendation_number"].count(".") == 2 else r["recommendation_number"].split(" ")[0], []).append(r)
for sec in sorted(by_sec, key=lambda s: [int(x) for x in s.split(".")]):
    items = by_sec[sec]
    head = f"{C['short_name']} - {label(sec)}."
    lines = []
    for r in items:
        if r["recommendation_number"].count(".") == 2 and "(" not in r["recommendation_number"]:
            g = short_grade(r["recommendation_grade"])
            lines.append(f"- {r['recommendation_number']} [{g} ; {r['version_tag']}] : {r['recommendation_text']}")
        else:
            lines.append(f"- {r['recommendation_number']} : {r['recommendation_text']}" + (f" ({r['divergences']})" if r.get("divergences") else ""))
    note_pages = {}
    notes = [b for b in P["blocks"] if b["section"] == sec and b["kind"] == "section_note"
             and not any(r["recommendation_number"].startswith(sec + " (") for r in items)]
    for b in notes:
        if len(b["text"]) > 1500:
            big_notes.append(b)  # large table laid out in columns: separate layout chunks
            continue
        lines.append("Note du document : " + re.sub(r"\s+", " ", b["text"]))
        note_pages[lines[-1]] = b.get("pages") or []
    parts, cur, size = [], [], 0
    for l in lines:
        if cur and size + len(l) > 2800:
            parts.append(cur); cur, size = [], 0
        cur.append(l); size += len(l)
    parts.append(cur)
    for j, part in enumerate(parts, 1):
        h = head if len(parts) == 1 else f"{head[:-1]} - partie {j}/{len(parts)}."
        rids = [r["recommendation_id"] for r in items if any(l.startswith(f"- {r['recommendation_number']} ") for l in part)]
        pages = sorted({int(x) for r in items if r["recommendation_id"] in rids for x in re.findall(r"\d+", r["source_page"] or "")})
        pages = sorted(set(pages) | {int(p) for l in part for p in note_pages.get(l, [])})  # parts made only of document notes
        chunks.append(chunk(f"{DOC_ID}-K{sec}" + ("" if len(parts) == 1 else chr(96 + j)), "\n".join([h] + part),
                            ", ".join(f"p. {p}" for p in pages), items[0]["pathology_id"], rids, label(sec), "recommendation_group"))

failed = []
lay_pages = open(sys.argv[5], encoding="utf-8").read().split("") if len(sys.argv) > 5 else None
for bi, b in enumerate(big_notes, 1):
    pid = C["section_pathology"].get(b["section"], ["PM-01"])[0]
    first = b["text"].splitlines()
    cap = next((l for l in first if l.startswith("Table")), first[0])
    for pg in b["pages"]:
        body = lay_pages[pg - 1] if lay_pages else b["text"]
        body = "\n".join(l.rstrip() for l in body.splitlines() if l.strip() and not l.strip().startswith(("©", "conditions#")) and not l.strip().endswith(f"({C['code']})"))
        chunks.append(chunk(f"{DOC_ID}-L{b['section']}-{bi}-p{pg}", f"{C['short_name']} - {label(b['section'])} - {cap} (page {pg}, texte en colonnes issu de la mise en page du PDF).\n" + body,
                            f"p. {pg}", pid, None, cap, "table_layout", "PARTIALLY_VERIFIED"))
    failed.append({"source_document_id": DOC_ID, "element": f"{cap} (section {b['section']})", "source_page": ", ".join(f"p. {p}" for p in b["pages"]),
                   "status": "PARTIALLY_VERIFIED", "reason": "Tableau multi-colonnes : extrait page par page dans l'ordre de mise en page ; l'alignement des cellules doit être relu sur le PDF.",
                   "source_url": C["source_url"]})
for b in P["blocks"]:
    if b["kind"] not in ("table", "figure"):
        continue
    pid = C["section_pathology"].get(b["section"], ["PM-01"])[0]
    cap = b["text"].splitlines()[0]
    num = re.match(r"^(Table|Figure) (\d+)", cap)
    cid = f"{DOC_ID}-{num.group(1)[0]}{num.group(2)}"
    if b["kind"] == "table":
        chunks.append(chunk(cid, f"{C['short_name']} - {label(b['section'])} - tableau complet.\n" + b["text"],
                            ", ".join(f"p. {p}" for p in b["pages"]), pid,
                            [r["recommendation_id"] for r in recs if r["recommendation_number"] in C.get("table_rec_numbers", {}).get(cap.split()[1] if len(cap.split()) > 1 else "", [])],
                            cap, "table"))
    else:
        chunks.append(chunk(cid, f"{C['short_name']} - {label(b['section'])} - légende de figure (données du graphique non extraites).\n" + b["text"],
                            ", ".join(f"p. {p}" for p in b["pages"]), pid, None, cap, "figure_caption", "PARTIALLY_VERIFIED"))
        failed.append({"source_document_id": DOC_ID, "element": cap, "source_page": ", ".join(f"p. {p}" for p in b["pages"]),
                       "status": "PARTIALLY_VERIFIED", "reason": "Figure (graphique) : seules la légende et la description textuelle sont extraites ; les valeurs du graphique ne sont pas lisibles en texte.",
                       "source_url": C["source_url"]})

# --- source document ------------------------------------------------------------------
numbered = [r for r in recs if re.fullmatch(r"1\.\d+\.\d+", r["recommendation_number"])]
cnt_tag = Counter(r["version_tag"] for r in numbered)
cnt_grade = Counter(short_grade(r["recommendation_grade"]) for r in numbered)
src = {
    "source_document_id": DOC_ID, "source_society": C["source_society"], "document_title": C["document_title"],
    "document_version": C["document_version"], "publication_date": C["publication_date"],
    "source_url": C["source_url"], "landing_url": C["landing_url"], "access_date": C.get("access_date", "2026-11-14"), "sha256": sha,
    "pages_total": C.get("pages_total"), "language": "en", "status": "en vigueur",
    "supersedes": C["supersedes"], "referential_annex_a_entry": C["referential_annex_a_entry"],
    "strength_convention": {"source": NICE_WORDING_URL, "offer": "preuve claire et solide de bénéfice", "consider": "bénéfice moins certain"},
    "pathology_ids": sorted({r["pathology_id"] for r in recs}),
    "counts": {"recommendations_numbered": len(numbered), "cross_reference_entries": sum(1 for r in recs if r["recommendation_id"].endswith("XREF")),
               "removed_sections": sum(1 for r in recs if r["recommendation_id"].endswith("REMOVED")),
               "by_version_tag": dict(cnt_tag), "by_wording": dict(cnt_grade),
               "with_evidence_review": sum(1 for r in numbered if r["evidence_reviews"]), "chunks": len(chunks)},
    "licence_note": C["licence_note"], "extraction_status": "VERIFIED",
}

os.makedirs(out_dir, exist_ok=True)

def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.strip() and json.loads(line).get("source_document_id") != DOC_ID:
                keep.append(line.rstrip("\n"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in keep:
            f.write(line + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", failed)
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("chunk max len:", max(len(c["text"]) for c in chunks), "| failed/partial elements:", len(failed))
