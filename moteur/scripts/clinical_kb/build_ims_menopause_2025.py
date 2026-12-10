"""Extract the International Menopause Society (IMS) recommendations and key messages on women's midlife health
and menopause (Climacteric 2025;28(6):634-656, doi:10.1080/13697137.2025.2585487) and apply its 2026 correction
(doi:10.1080/13697137.2026.2638063). Open-access copies: University of Otago repository.

Usage:
  python -I build_ims_menopause_2025.py <article_raw_txt> <correction_raw_txt> <article_pdf> <correction_pdf> <pathologies_jsonl> <out_dir>

Each bullet ends with its rating: level of evidence (⨁⨁⨁⨁ high ... ⨁◯◯◯ very low) and/or a grade
(A-D = strength of recommendation), 'GPP' (good practice point) or 'KM' (key message, no strength).
Correction: section 2 bullets replaced entirely; single bullets replaced/added by best text match in the section.
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter

art_raw, cor_raw, art_pdf, cor_pdf, patho_path, out_dir = sys.argv[1:7]
DOC_ID = "IMS-MENOPAUSE-2025"
DOC = {"source_society": "IMS (International Menopause Society)",
       "document_title": "International Menopause Society (IMS) recommendations and key messages on women's midlife health and menopause",
       "document_version": "Climacteric 2025;28(6):634-656, doi:10.1080/13697137.2025.2585487 (en ligne le 23 décembre 2025), avec correctif doi:10.1080/13697137.2026.2638063 (2026)",
       "publication_date": "2025-12-23", "specialty": "Gynécologie / ménopause"}
SOURCE_URL = "https://ourarchive.otago.ac.nz/esploro/outputs/journalArticle/International-Menopause-Society-IMS-recommendations-and/9926823724601891"
LICENCE = "© 2025 The Author(s), Informa UK (Taylor & Francis) ; Open Access CC BY-NC-ND 4.0 (mention p. 1 du PDF) : usage commercial et œuvres dérivées soumis à autorisation (annexe D)."
LEVEL = {"⨁⨁⨁⨁": "Niveau de preuve élevé (⨁⨁⨁⨁, GRADE)", "⨁⨁⨁◯": "Niveau de preuve modéré (⨁⨁⨁◯, GRADE)",
         "⨁⨁◯◯": "Niveau de preuve faible (⨁⨁◯◯, GRADE)", "⨁◯◯◯": "Niveau de preuve très faible (⨁◯◯◯, GRADE)"}
GRADE = {"A": "Grade A (force de recommandation IMS, Table 1)", "B": "Grade B (force de recommandation IMS, Table 1)",
         "C": "Grade C (force de recommandation IMS, Table 1)", "D": "Grade D (force de recommandation IMS, Table 1)",
         "GPP": "Good practice point - avis d'experts, non gradé", "KM": "Key message - énoncé d'information, sans force de recommandation",
         "A/B": "Grade A/B (double grade publié par l'IMS)", "B/C": "Grade B/C (double grade publié par l'IMS)", "C/D": "Grade C/D (double grade publié par l'IMS)"}
MARK = re.compile(r"(?:\s*([⨁◯]{4}))?\s*(KM|GPP|[A-D](?:/[A-D])?)\.?(?:\s+(https?://\S+(?:\s+\S+)?))?\s*$")
DROPPED = []
PID = {"22": "GY-07", "21": "GY-27", "12": "ON-11", "13": "GY-35"}
RELATED = {"14": ["ON-06"], "17": ["ON-03"], "12": ["GY-32", "ON-15"]}
NOISE = [re.compile(p) for p in (r"^Climacteric \d+$", r"^\d+ N\. PANAY ET AL\.$", r"^\d+$")]


def parse(lines, start_pat=None):
    sec, sub, items, cur = None, None, [], None
    for raw in lines:
        t = raw.strip()
        if not t or any(p.match(t) for p in NOISE):
            continue
        m = re.match(r"^(\d{1,2}[ab]?)\. ([A-Z‘'].*)$", t)
        if m and not t.endswith(".") and (cur is None or cur["done"]):
            sec, sub = (m.group(1), m.group(2)), None
            cur = None
            continue
        if t.startswith(("•", "○")):
            if cur and not cur["done"]:
                cur["done"] = True
            cur = {"sec": sec[0] if sec else None, "sec_title": sec[1] if sec else None, "sub": sub,
                   "level_sub": t.startswith("○"), "lines": [t[1:].strip()], "done": False}
            items.append(cur)
        elif cur and not cur["done"]:
            cur["lines"].append(t)
        elif sec and len(t) < 70 and not t.endswith((".", ":")) and not t.startswith("http") and "%" not in t:
            sub = t
        if cur and not cur["done"] and MARK.search(" ".join(cur["lines"])):
            j = " ".join(cur["lines"])
            m2 = MARK.search(j)
            if m2.group(1) or m2.group(2) in ("KM", "GPP"):
                cur["done"] = True
    out = []
    for it in items:
        j = re.sub(r"\s+", " ", " ".join(it["lines"]))
        j = re.sub(r"(\w)- (\w)", r"\1\2", j)
        m = MARK.search(j)
        if not m:
            if it["sec"] == "11" and "undergo oophorectomy" in j:  # bullet printed without any rating in the publication
                it["level"], it["grade"], it["url"], it["text"], it["inline"] = None, None, None, j.strip(), []
                out.append(it)
            else:
                DROPPED.append((it["sec"], j[:200]))
            continue
        it["level"], it["grade"], it["url"] = m.group(1), m.group(2), m.group(3)
        it["text"] = j[: m.start()].strip()
        it["inline"] = re.findall(r"([⨁◯]{4})\s*([A-D](?:/[A-D])?)", it["text"])
        out.append(it)
    return out


art_lines = open(art_raw, encoding="utf-8").read().replace("\f", "\n").split("\n")
s0 = next(i for i, l in enumerate(art_lines) if l.strip().startswith("1. Midlife body changes") and i > 300)
s1 = next(i for i, l in enumerate(art_lines) if l.strip() == "Discussion" and i > s0)
items = parse(art_lines[s0:s1])
# section titles wrapped over 2 lines: rebuild from the article TOC
toc = {}
for l in art_lines[100:145]:
    m = re.match(r"^(\d{1,2}[ab]?)\. (.+?)(?:\s+\d{3})?$", l.strip())
    if m:
        toc[m.group(1)] = m.group(2)
toc["2"] = "Diagnosis of menopause including Stages of Reproductive Aging Workshop+10 (STRAW+10)"
toc["4b"] = "Vasomotor symptoms: non-hormonal pharmacological"
toc["19"] = "Quality of life – psychosocial/psychological/cognitive"
toc["26"] = "Emerging insights, therapies and technologies in menopause"

# ---- correction ----------------------------------------------------------------
cor_lines = open(cor_raw, encoding="utf-8").read().replace("\f", "\n").split("\n")
cor_items = parse([l for l in cor_lines if not l.startswith(("© 2026", "https://doi.org", "2 CORRECTION", "Climacteric 3"))])
qc, n_rep = [], 0
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sec2 = [c for c in cor_items if c["sec"] == "2"]
if sec2:
    old = [i for i in items if i["sec"] == "2"]
    pos = items.index(old[0])
    items = [i for i in items if i["sec"] != "2"]
    for k, c in enumerate(sec2):
        c["corrected"] = "Section 2 remplacée intégralement par le correctif 2026"
        items.insert(pos + k, c)
    qc.append(f"Correctif : section 2 remplacée ({len(old)} énoncés d'origine {Counter(i['grade'] for i in old)} → {len(sec2)} {Counter(c['grade'] for c in sec2)}).")
for c in cor_items:
    if c["sec"] == "2":
        continue
    cands = [(difflib.SequenceMatcher(None, norm(c["text"])[:200], norm(i["text"])[:200]).ratio(), k) for k, i in enumerate(items) if i["sec"] == c["sec"]]
    best, k = max(cands) if cands else (0, None)
    if best >= 0.6:
        c["corrected"] = "Énoncé remplacé par le correctif 2026"
        c["sub"], c["level_sub"] = items[k]["sub"], items[k]["level_sub"]
        c["url"] = c.get("url") or items[k].get("url")
        if norm(items[k]["text"]) == norm(c["text"]) and items[k]["grade"] == c["grade"]:
            qc.append(f"Correctif section {c['sec']} : énoncé déjà conforme dans la copie (« {c['text'][:60]}… »).")
        else:
            qc.append(f"Correctif section {c['sec']} appliqué (similarité {best:.2f}) : « {c['text'][:70]}… ».")
        items[k] = c
        n_rep += 1
    else:
        last = max(k2 for k2, i in enumerate(items) if i["sec"] == c["sec"])
        c["corrected"] = "Énoncé ajouté par le correctif 2026"
        items.insert(last + 1, c)
        qc.append(f"Correctif section {c['sec']} : nouvel énoncé ajouté « {c['text'][:70]}… ».")

pnames = {json.loads(l)["id"]: json.loads(l)["title"] for l in open(patho_path, encoding="utf-8")}
recs, per_sec = [], Counter()
for it in items:
    per_sec[it["sec"]] += 1
    sec = it["sec"]
    pid = PID.get(sec, "GY-32")
    g = it["grade"]
    rid = f"{DOC_ID}-S{sec}-{per_sec[sec]:02d}"
    txt = it["text"]
    recs.append({
        "recommendation_id": rid, "pathology_id": pid, "pathology_name": pnames.get(pid), "related_pathology_ids": RELATED.get(sec) or (["GY-32"] if pid != "GY-32" else None),
        "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
        "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"Section {sec}, énoncé {per_sec[sec]}" + (" (sous-énoncé)" if it["level_sub"] else ""),
        "clinical_question": f"{sec}. {toc.get(sec, it['sec_title'])}" + (f" > {it['sub']}" if it.get("sub") else ""),
        "recommendation_text": txt, "recommendation_text_language": "en",
        "recommendation_type": {"KM": "key_message", "GPP": "good_practice_point"}.get(g, "recommendation"),
        "rating_note": None if g else "Puce publiée sans niveau de preuve ni grade (section 11, Dementia) ; comptée comme recommandation non cotée.",
        "population_concerned": "Femmes en péri- et post-ménopause" + (" ; insuffisance ovarienne prématurée / ménopause précoce" if sec == "22" else ""),
        "inclusion_criteria": None, "exclusion_criteria": None,
        "diagnostic_criteria": txt if sec in ("2", "22") else None,
        "biological_thresholds": txt if re.search(r"\d+\s*(IU/L|mg|years|%|months|pmol|ng)", txt) else None,
        "imaging_criteria": txt if re.search(r"\b(DXA|mammograph|ultrasound|scan|BMD)\b", txt) else None,
        "treatment_indications": txt if re.search(r"\b(MHT|estrogen|progest|therapy|treatment|recommended)\b", txt, re.I) else None,
        "medication": sorted({m.lower() for m in re.findall(r"\b(MHT|estradiol|estrogens?|progesterone|progestogens?|tibolone|estetrol|fezolinetant|elinzanetant|"
                                                             r"gabapentin|oxybutynin|paroxetine|clonidine|testosterone|DHEA|ospemifene|bisphosphonates?|"
                                                             r"denosumab|levonorgestrel|SERMs?|raloxifene|bazedoxifene|vaginal estrogen)\b", txt, re.I)}) or None,
        "dosage": txt if re.search(r"\d+\s*(mg|mcg|µg)", txt) else None, "administration_route": None, "treatment_duration": None,
        "contraindications": txt if re.search(r"should be avoided|not recommended|contraindicat|should not", txt, re.I) else None,
        "monitoring": None, "follow_up": None, "emergency_management": None, "pregnancy_postpartum_specifics": None,
        "evidence_level": LEVEL.get(it["level"]) if it["level"] else None,
        "recommendation_grade": GRADE.get(g, f"Grade {g}") if g else None, "ims_level": it["level"], "ims_grade": g,
        "ims_inline_ratings": [f"{a} {b}" for a, b in it["inline"]] or None, "linked_url": it.get("url"),
        "version_tag": "2025" + (" (corrigé 2026)" if it.get("corrected") else ""), "correction_note": it.get("corrected"),
        "supersedes": "Remplace les recommandations IMS 2016 (Climacteric 2016;19:109-150).", "divergences": None,
        "source_url": SOURCE_URL, "source_page": f"Climacteric 28(6) section {sec}" + (" ; correctif 2026" if it.get("corrected") else ""),
        "source_excerpt": " ".join(txt.split()[:25]) + (" ..." if len(txt.split()) > 25 else ""),
        "extraction_status": "VERIFIED" if g else "PARTIALLY_VERIFIED",
        "verification_method": "Texte et cotation copiés de l'article publié (PDF éditeur, dépôt Otago) ; correctif 2026 appliqué ; décompte contrôlé contre le résumé.",
        "licence_note": LICENCE})

cnt = Counter(r["ims_grade"] or "non coté" for r in recs)
n_rec = sum(v for k, v in cnt.items() if k != "KM")
n_gpp, n_km = cnt["GPP"], cnt["KM"]
ok = (n_rec, n_gpp, n_km) == (342, 57, 40)
if not ok:
    qc.append(f"Décompte extrait : {n_rec} recommandations ({n_rec - n_gpp} cotées ou non cotées + {n_gpp} GPP) et {n_km} key messages ; "
              f"annoncé dans le résumé corrigé : 342 (285 + 57 GPP) et 40 KM. Écart signalé, aucun énoncé ajouté ni retiré pour forcer le total.")
chunks = []
groups = {}
for r in recs:
    groups.setdefault(r["clinical_question"], []).append(r)
for gi, (q, rs) in enumerate(groups.items(), 1):
    head = f"IMS 2025 - Santé de la femme à mi-vie et ménopause - {q}."
    ls = [f"- [{(r['ims_level'] + ' ') if r['ims_level'] else ''}{r['ims_grade'] or 'non coté'}] {r['recommendation_text']}" for r in rs]
    parts, cur, size = [], [], 0
    for l in ls:
        if cur and size + len(l) > 2800:
            parts.append(cur); cur, size = [], 0
        cur.append(l); size += len(l)
    parts.append(cur)
    for j, p in enumerate(parts, 1):
        ids = [r["recommendation_id"] for r in rs if any(l.endswith(r["recommendation_text"]) for l in p)]
        chunks.append({"chunk_id": f"{DOC_ID}-K{gi:02d}" + ("" if len(parts) == 1 else chr(96 + j)), "chunk_type": "recommendation_group",
                       "text": (head if len(parts) == 1 else f"{head[:-1]} - partie {j}/{len(parts)}.") + "\n" + "\n".join(p),
                       "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                       "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                       "source_page": rs[0]["source_page"], "domain": "Gynécologie", "specialty": DOC["specialty"], "pathology_id": rs[0]["pathology_id"],
                       "pathology_name": rs[0]["pathology_name"], "recommendation_ids": ids, "clinical_question": q, "language": "en+fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in rs) else "PARTIALLY_VERIFIED"})
chunks.append({**chunks[0], "chunk_id": f"{DOC_ID}-K-grading", "chunk_type": "methodology", "recommendation_ids": None,
               "clinical_question": "Lecture des niveaux et grades IMS",
               "text": "IMS 2025 - lecture des cotations (Table 1) : les symboles ⨁ indiquent la qualité des preuves (⨁⨁⨁⨁ élevée, ⨁⨁⨁◯ modérée, ⨁⨁◯◯ faible, "
                       "⨁◯◯◯ très faible) ; les lettres A-D la force de la recommandation, qui tient compte aussi de la faisabilité, des valeurs, des préférences "
                       "et de la balance bénéfices-risques (une preuve élevée peut donner un grade B). GPP = good practice point (avis d'experts) ; "
                       "KM = key message (information, sans force de recommandation). Sections 27 à 29 : avis d'experts, pas de revue systématique."})
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "publisher_url": "https://doi.org/10.1080/13697137.2025.2585487",
       "correction_url": "https://doi.org/10.1080/13697137.2026.2638063", "access_date": "2026-11-16",
       "sha256": hashlib.sha256(open(art_pdf, "rb").read()).hexdigest(), "sha256_correction": hashlib.sha256(open(cor_pdf, "rb").read()).hexdigest(),
       "pages_total": 24, "journal_pages": "634-656", "language": "en", "status": "en vigueur", "supersedes": "IMS Recommendations 2016",
       "referential_annex_a_entry": "Ménopause (International) - IMS Recommendations and key messages (décembre 2025) (Vérifié)",
       "pathology_ids": sorted({r["pathology_id"] for r in recs}),
       "counts": {"items": len(recs), "recommendations_incl_gpp": n_rec, "gpp": n_gpp, "key_messages": n_km,
                  "by_grade": dict(cnt), "by_level": dict(Counter(r["ims_level"] for r in recs if r["ims_level"])), "by_status": dict(Counter(r["extraction_status"] for r in recs)),
                  "corrected": sum(1 for r in recs if r["correction_note"]), "sections": len({r["clinical_question"].split('.')[0] for r in recs}), "chunks": len(chunks)},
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
upsert("failed_extractions.jsonl", [])  # removes the former INACCESSIBLE entry
print(json.dumps(src["counts"], ensure_ascii=False))
for d in DROPPED:
    print("DROPPED:", d)
for q in qc:
    print("QC:", q)
