"""Extract the CNGOF RPC 'Le cancer du col de l'utérus' (GOFS 2025;53:365-489) into the clinical KB.

Usage:
  python -I build_cngof_col_2025.py <raw_txt> <pdf> <pathologies_jsonl> <out_dir>

Text and grade of each recommendation come from 'Tableau 1 - Synthèse des recommandations' (PDF pages 5-12),
numbered by PICO question (130 PICO, 158 statements). Grades: GRADE strength (forte / faible) and quality
of evidence (élevée / modérée / basse / très basse); 'Pas de recommandation' = insufficient data.
Counts are checked against the totals announced in the Results section (35 strong, 52 weak, 71 none).
The PDF hosted by cngof.fr carries a publisher watermark naming the downloader: never copied.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter

raw_path, pdf_path, patho_path, out_dir = sys.argv[1:5]
DOC_ID = "CNGOF-COL-2025"
DOC = {"source_society": "CNGOF (et sociétés partenaires)",
       "document_title": "Le cancer du col de l'utérus : recommandations pour la pratique clinique",
       "document_version": "RPC 2025 - Gynécol Obstét Fertil Sénol 2025;53:365-489",
       "publication_date": "2025", "specialty": "Oncologie gynécologique"}
SOURCE_URL = "https://cngof.fr/app/uploads/2026/02/COL-CNGOF-2025.pdf"
LICENCE = "Article GOFS (Elsevier Masson) diffusé par le CNGOF ; droits à vérifier avec le CNGOF et l'éditeur (annexe D)."
WM = re.compile(r"Document t[ée]l[ée]charg[ée].*$")
FIELDS = [(1, 4, "1.1 Bilan initial - examen clinique et biologie"), (5, 10, "1.2 Bilan initial - imagerie"),
          (11, 22, "1.3 Bilan initial - conisation de stadification"), (23, 44, "1.4 Bilan initial - stadification ganglionnaire chirurgicale"),
          (45, 53, "2.1 Traitement - chirurgie exclusive"), (54, 59, "2.2 Traitement - curiethérapie"),
          (60, 66, "2.3 Traitement - radio-chimiothérapie concomitante"), (67, 76, "2.4 Traitement - chirurgie post-radio-chimiothérapie"),
          (77, 80, "2.5 Traitement - traitements adjuvants"), (81, 83, "2.6 Traitement - patientes métastatiques d'emblée"),
          (84, 91, "3 Préservation de la fertilité"), (92, 96, "4 Estimation de la réponse thérapeutique"),
          (97, 106, "5 Surveillance post-thérapeutique"), (107, 110, "6 Prise en charge des récidives"),
          (111, 120, "7.1 Cancer de découverte fortuite sur pièce d'hystérectomie"), (121, 124, "7.2 Cancer sur col restant après hystérectomie subtotale"),
          (125, 130, "7.3 Cancer du col chez la femme âgée")]
nfc = lambda s: unicodedata.normalize("NFC", s)
field = lambda n: next(f for a, b, f in FIELDS if a <= n <= b)

pages = [nfc(p) for p in open(raw_path, encoding="utf-8").read().split("\f")]
t_pages = [i for i, p in enumerate(pages) if "PICO Recommandations Grade" in p]
lines = []
for i in t_pages:
    for l in pages[i].splitlines():
        l = WM.sub("", l).strip()
        if not l or l.startswith(("X. Carcopino", "PICO Recommandations", "Tableau 1", "Synthèse des recommandations", "©")) or re.fullmatch(r"\d{3}", l):
            continue
        lines.append((i + 1, l))
END = re.compile(r"(Pas de recommandation|Qualité de (la )?preuve (élevée|modérée|basse|très basse))\s*$")
items, cur = [], None
for pg, l in lines:
    m = re.match(r"^(\d{1,3}) (\S.*)$", l)
    if m and (cur is None or cur["done"]) and 1 <= int(m.group(1)) <= 130:
        cur = {"pico": int(m.group(1)), "page": pg, "lines": [m.group(2)], "done": False}
        items.append(cur)
    elif cur is not None and not cur["done"]:
        cur["lines"].append(l)
    if cur is not None and END.search(" ".join(cur["lines"])):
        cur["done"] = True

# PICO 79: two 'no recommendation' statements share a single grade cell in Tableau 1 -> split them.
split = []
for it in items:
    t = " ".join(it["lines"])
    if it["pico"] == 79 and t.count("Chez une femme") == 2 and t.endswith("Pas de recommandation"):
        a, b = t.split(" Chez une femme ayant un cancer du col non contrôlé", 1)
        split.append({**it, "lines": [a + " Pas de recommandation"], "split_note": "Énoncé 1/2 : la cellule de grade du Tableau 1 est partagée avec l'énoncé suivant."})
        split.append({**it, "lines": ["Chez une femme ayant un cancer du col non contrôlé" + b], "split_note": "Énoncé 2/2 : la cellule de grade du Tableau 1 est partagée avec l'énoncé précédent."})
    else:
        split.append(it)
items = split
recs = []
cnt = Counter()
for k, it in enumerate(items, 1):
    t = re.sub(r"\s+", " ", " ".join(it["lines"])).strip()
    t = re.sub(r"(\w)- (\w)", lambda m: m.group(1) + "-" + m.group(2), t)
    if t.endswith("Pas de recommandation"):
        strength, quality, text = None, None, t[: -len("Pas de recommandation")].strip()
    else:
        m = re.search(r"Recommandation (forte|faible)\s+Qualité de (la )?preuve (élevée|modérée|basse|très basse)\s*$", t)
        assert m, (it["pico"], t[-120:])
        strength, quality, text = m.group(1), m.group(3), t[: m.start()].strip()
    cnt[strength or "none"] += 1
    rec = {
        "recommendation_id": f"{DOC_ID}-PICO{it['pico']:03d}-{sum(1 for x in items[:k] if x['pico'] == it['pico'])}",
        "pathology_id": "ON-03", "pathology_name": None, "related_pathology_ids": ["ON-14"] if 84 <= it["pico"] <= 91 else None,
        "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
        "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"PICO {it['pico']} (Tableau 1)",
        "clinical_question": field(it["pico"]), "recommendation_text": text, "recommendation_text_language": "fr",
        "population_concerned": "Femmes ayant un cancer du col de l'utérus" + (" (selon le stade FIGO 2018 précisé dans l'énoncé)" if "stade" in text else ""),
        "inclusion_criteria": None, "exclusion_criteria": None,
        "diagnostic_criteria": text if it["pico"] <= 22 or 92 <= it["pico"] <= 96 else None,
        "biological_thresholds": text if re.search(r"\d+\s*(mm|cm|mois|ans|%|Gy)", text) else None,
        "imaging_criteria": text if re.search(r"IRM|TEP|scanner|échographie|imagerie", text) else None,
        "treatment_indications": text if 45 <= it["pico"] <= 91 or it["pico"] >= 107 else None,
        "medication": None, "dosage": text if re.search(r"\d+\s*Gy", text) else None, "administration_route": None, "treatment_duration": None,
        "contraindications": text if re.search(r"recommandé de ne pas", text) else None,
        "monitoring": text if 97 <= it["pico"] <= 106 else None, "follow_up": text if 97 <= it["pico"] <= 106 else None,
        "emergency_management": None, "pregnancy_postpartum_specifics": "Préservation de la fertilité" if 84 <= it["pico"] <= 91 else None,
        "evidence_level": f"Qualité de la preuve {quality} (GRADE)" if quality else None,
        "recommendation_grade": (f"Recommandation {strength} (GRADE)" if strength else "Pas de recommandation (données de la littérature insuffisantes)"),
        "version_tag": "RPC 2025", "supersedes": "Remplace les recommandations CNGOF antérieures sur le cancer du col (2007).",
        "divergences": None, "source_url": SOURCE_URL, "source_page": f"PDF p. {it['page']} (Tableau 1)",
        "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
        "extraction_status": "VERIFIED",
        "verification_method": "Texte et grade copiés du Tableau 1 (synthèse) du PDF ; totaux contrôlés contre ceux annoncés dans les Résultats (35 fortes, 52 faibles, 71 absences de recommandation).",
        "licence_note": LICENCE,
    }
    recs.append(rec)
pnames = {json.loads(l)["id"]: json.loads(l)["title"] for l in open(patho_path, encoding="utf-8")}
for r in recs:
    r["pathology_name"] = pnames.get("ON-03")
expected = {"forte": 35, "faible": 52, "none": 71}
ok = dict(cnt) == expected and len(set(i["pico"] for i in items)) == 130
qc = [] if ok else [f"Décompte extrait {dict(cnt)} / {len(set(i['pico'] for i in items))} PICO ≠ annoncé {expected} / 130"]
if not ok:
    for r in recs:
        r["extraction_status"] = "PARTIALLY_VERIFIED"

chunks = []
for a, b, f in FIELDS:
    rs = [r for r in recs if a <= int(r["recommendation_number"].split()[1]) <= b]
    lines_ = [f"CNGOF 2025 - Cancer du col de l'utérus - {f}."]
    for r in rs:
        g = r["recommendation_grade"].replace(" (GRADE)", "") + (f", {r['evidence_level'].replace(' (GRADE)', '').lower()}" if r["evidence_level"] else "")
        lines_.append(f"- {r['recommendation_number'].split(' (')[0]} [{g}] : {r['recommendation_text']}")
    parts, cur_, size = [], [], 0
    for l in lines_[1:]:
        if cur_ and size + len(l) > 2800:
            parts.append(cur_); cur_, size = [], 0
        cur_.append(l); size += len(l)
    parts.append(cur_)
    for j, p in enumerate(parts, 1):
        ids = [r["recommendation_id"] for r in rs if any(r["recommendation_text"][:60] in l for l in p)]
        chunks.append({"chunk_id": f"{DOC_ID}-K{f.split()[0]}" + ("" if len(parts) == 1 else chr(96 + j)), "chunk_type": "recommendation_group",
                       "text": (lines_[0] if len(parts) == 1 else f"{lines_[0][:-1]} - partie {j}/{len(parts)}.") + "\n" + "\n".join(p),
                       "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                       "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                       "source_page": ", ".join(sorted({r["source_page"] for r in rs})), "domain": "Oncologie gynécologique",
                       "specialty": DOC["specialty"], "pathology_id": "ON-03", "pathology_name": pnames.get("ON-03"), "recommendation_ids": ids,
                       "clinical_question": f, "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})
chunks.append({"chunk_id": f"{DOC_ID}-K-method", "chunk_type": "methodology",
               "text": "CNGOF 2025 - Cancer du col - méthode : GRADE ; qualité de la preuve élevée / modérée / basse / très basse ; force forte ou faible "
                       "(formulation binaire positive ou négative) ; Delphi auprès de 87 experts (validation si ≥ 75 % des réponses dans la même section avec médiane ≥ 7), "
                       "2 tours. 130 questions PICO, 158 énoncés : 35 recommandations fortes (dont 5 avec une preuve très basse), 52 faibles, 71 absences de recommandation "
                       "faute de données. Classification FIGO 2018.",
               "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
               "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
               "source_page": "PDF p. 3-4", "domain": "Oncologie gynécologique", "specialty": DOC["specialty"], "pathology_id": "ON-03",
               "pathology_name": pnames.get("ON-03"), "recommendation_ids": None, "clinical_question": "Méthode et grades",
               "language": "fr", "extraction_status": "VERIFIED"})
for x in recs + chunks:
    for v in x.values():
        if isinstance(v, str) and WM.search(v):
            raise SystemExit("watermark leaked")
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "landing_url": "https://cngof.fr/rpc/", "access_date": "2026-11-15",
       "sha256": hashlib.sha256(open(pdf_path, "rb").read()).hexdigest(), "pages_total": len(pages), "language": "fr", "status": "en vigueur",
       "supersedes": "RPC CNGOF Cancer du col 2007", "referential_annex_a_entry": "Cancer du col - CNGOF RPC cancer du col (2025) (Vérifié)",
       "pathology_ids": ["ON-03"],
       "counts": {"statements": len(recs), "picos": len(set(i["pico"] for i in items)), "by_strength": dict(cnt),
                  "by_quality": dict(Counter(r["evidence_level"] for r in recs if r["evidence_level"])), "chunks": len(chunks)},
       "qc_notes": qc + ["Le PDF diffusé par cngof.fr porte un filigrane nominatif de l'éditeur : non recopié."],
       "licence_note": LICENCE, "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}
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
print(json.dumps(src["counts"], ensure_ascii=False), "| ok:", ok, qc)
