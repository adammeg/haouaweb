"""Build clinical KB records for the ATA 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy,
and Postpartum (Thyroid 2026;36(5), doi:10.1177/10507256261445624, published online 31 May 2026).

Usage:
  python -I build_ata_thyroid_pregnancy_2026.py <transcription_txt> <pathologies_jsonl> <out_dir>

The 25 'Recommendations Tables' are published only as images on journals.sagepub.com (free access).
They were transcribed word for word into ata_thyroid_pregnancy_2026_transcription.txt.
Grading (GRADE, from the Methods section): strength Strong / Conditional, certainty High / Moderate / Low /
Very Low; Good Practice Statements (GPS) are not graded and are operationally similar to strong recommendations.
Records are written idempotently per source_document_id; other documents are kept.
"""
import json, os, re, sys
from collections import Counter

tr_path, patho_path, out_dir = sys.argv[1:4]
DOC_ID = "ATA-THYROID-PREG-2026"
DOC = {"source_society": "ATA (American Thyroid Association)",
       "document_title": "American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum",
       "document_version": "2026 - Thyroid 2026;36(5), doi:10.1177/10507256261445624 (en ligne le 31 mai 2026)",
       "publication_date": "2026-05-31", "specialty": "Endocrinologie / obstétrique"}
SOURCE_URL = "https://doi.org/10.1177/10507256261445624"
LICENCE = "Article en accès gratuit (SAGE / Mary Ann Liebert) ; droits réservés : usage commercial soumis à autorisation (annexe D)."
STRENGTH = {"Strong": "Forte (strong) - GRADE : toute personne raisonnablement informée suivrait la recommandation",
            "Conditional": "Conditionnelle (conditional) - GRADE : la plupart suivraient la recommandation, mais un nombre substantiel non (selon les préférences)",
            "GPS": "Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte)"}
LEVEL = {"High": "Certitude des preuves élevée (GRADE)", "Moderate": "Certitude des preuves modérée (GRADE)",
         "Low": "Certitude des preuves faible (GRADE)", "Very Low": "Certitude des preuves très faible (GRADE)"}
TABLE_FR = {1: "Définition d'un bilan thyroïdien (anormal)", 2: "Indications du bilan thyroïdien", 3: "Apports en iode",
            4: "Bilan thyroïdien et infertilité", 5: "Hypothyroïdie franche et infertilité", 6: "Hypothyroïdie infraclinique et infertilité",
            7: "Auto-immunité thyroïdienne et infertilité", 8: "Hyperthyroïdie infraclinique et franche avant la conception",
            9: "Hypothyroïdie franche avant et pendant la grossesse", 10: "Hypothyroïdie infraclinique avant et pendant la grossesse",
            11: "Auto-immunité thyroïdienne avant et pendant la grossesse", 12: "Hypothyroxinémie isolée",
            13: "Évaluation de l'hyperthyroïdie pendant la grossesse", 14: "Maladie de Basedow avant la conception",
            15: "Hyperthyroïdie infraclinique et franche pendant la grossesse", 16: "Surveillance de la maladie de Basedow pendant la grossesse",
            17: "Antithyroïdiens de synthèse avant et pendant la grossesse", 18: "Chirurgie thyroïdienne pour Basedow pendant la grossesse",
            19: "Hyperthyroïdie fœtale", 20: "Nodules thyroïdiens autonomes", 21: "Cancer différencié de la thyroïde",
            22: "Cancer thyroïdien et allaitement", 23: "Cancers médullaires et avancés de la thyroïde", 24: "Thyroïdite du post-partum",
            25: "Autres dysthyroïdies du post-partum"}
RELATED = {**{k: ["PM-02"] for k in (4, 5, 6, 7, 8)}, 24: ["OB-79"], 25: ["OB-79", "OB-78"], 22: ["OB-78"], 3: ["OB-01"]}
DIVERGENCES = {
    (4, 1): "Divergence : NICE NG257 1.18.12 (2004) - ne doser la fonction thyroïdienne chez les femmes infertiles qu'en cas de symptômes ; ATA 2026 : TSH chez toutes les femmes non enceintes consultant pour infertilité ou fausses couches à répétition (GPS). OMS Infertilité 2025 (n° 12, GPS) : TSH selon la présentation clinique en cas d'anovulation suspectée.",
    (7, 3): "Concordant : NICE NG257 1.42.1 (pas d'agents immunologiques - immunoglobulines IV, corticoïdes - dans le traitement de l'infertilité).",
    (7, 1): "Contexte : NICE NG257 (2026) a réalisé une revue sur l'hypothyroïdie infraclinique et n'a émis qu'une recommandation de recherche (section 1.18).",
}

pnames = {json.loads(l)["id"]: json.loads(l)["title"] for l in open(patho_path, encoding="utf-8")}
tables, cur, sub = [], None, None
for raw in open(tr_path, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line or line.startswith("#"):
        continue
    kind, _, rest = line.partition(" ")
    if kind == "TABLE":
        n, cap = [x.strip() for x in rest.split("|", 1)]
        cur = {"n": int(n), "caption": cap, "recs": [], "note": None, "lowres": False}
        tables.append(cur); sub = None
    elif kind == "LOWRES":
        cur["lowres"] = True
    elif kind == "SUB":
        sub = rest.strip()
    elif kind == "REC":
        st, lv, text = [x.strip() for x in rest.split("|", 2)]
        assert st in STRENGTH and (lv in LEVEL or (st == "GPS" and lv == "-")), line
        cur["recs"].append({"st": st, "lv": lv, "text": text, "sub": sub})
    elif kind == "NOTE":
        cur["note"] = rest.strip()
assert [t["n"] for t in tables] == list(range(1, 26))

recs, chunks = [], []
for t in tables:
    for k, r in enumerate(t["recs"], 1):
        txt = r["text"]
        num = re.search(r"\d", txt) is not None
        meds = sorted({m.lower() for m in re.findall(r"\b(levothyroxine|LT4|LT3|liothyronine|methimazole|MMI|propylthiouracil|PTU|propranolol|metoprolol|"
                                                     r"selenium|iodine|iodized oil|SSKI|glucocorticoids|prednisolone|intravenous immunoglobulin|"
                                                     r"I-131|dopamine agonist|ATDs?|beta-blocker)\b", txt, re.I)})
        rec = {
            "recommendation_id": f"{DOC_ID}-RT{t['n']:02d}-{k:02d}", "pathology_id": "OB-23", "pathology_name": pnames.get("OB-23"),
            "related_pathology_ids": RELATED.get(t["n"]), "specialty": DOC["specialty"], "source_society": DOC["source_society"],
            "source_document_id": DOC_ID, "document_title": DOC["document_title"], "document_version": DOC["document_version"],
            "publication_date": DOC["publication_date"], "recommendation_number": f"Recommendations Table {t['n']}, ligne {k}",
            "clinical_question": TABLE_FR[t["n"]] + (f" > {r['sub']}" if r["sub"] else ""),
            "recommendation_text": txt, "recommendation_text_language": "en",
            "population_concerned": "Femmes en préconception, enceintes ou en post-partum" + (" avec infertilité" if t["n"] in (4, 5, 6, 7, 8) else ""),
            "inclusion_criteria": None, "exclusion_criteria": None,
            "diagnostic_criteria": txt if t["n"] in (1, 13) else None,
            "biological_thresholds": txt if num and re.search(r"mU/L|mcg|mg|fold|weeks?|months?|FT4|T3", txt) else None,
            "imaging_criteria": txt if re.search(r"ultrason|scintigraphy|isotope|imaging", txt, re.I) else None,
            "treatment_indications": None, "medication": meds or None,
            "dosage": txt if re.search(r"\d+\s*(-|–)?\s*\d*\s*(mcg|mg)", txt) else None,
            "administration_route": None, "treatment_duration": None,
            "contraindications": txt if re.search(r"should not|do not offer|not to be used|contraindicated|avoided|not suggested", txt, re.I) else None,
            "monitoring": txt if re.search(r"monitor|every \d|checked|rechecking|testing", txt, re.I) else None,
            "follow_up": txt if re.search(r"post-?partum|after one year|follow-up", txt, re.I) else None,
            "emergency_management": None,
            "pregnancy_postpartum_specifics": (r["sub"] or "") + (" ; post-partum / allaitement" if t["n"] in (22, 24, 25) else ""),
            "evidence_level": LEVEL.get(r["lv"]) if r["st"] != "GPS" else None,
            "recommendation_grade": STRENGTH[r["st"]], "ata_strength": r["st"], "ata_certainty": None if r["lv"] == "-" else r["lv"],
            "version_tag": "2026", "supersedes": "Remplace les ATA Guidelines 2017 (Thyroid 2017;27:315-389).",
            "divergences": DIVERGENCES.get((t["n"], k)), "source_url": SOURCE_URL,
            "source_page": f"Recommendations Table {t['n']} (image de l'article en ligne)",
            "source_excerpt": " ".join(txt.split()[:25]) + (" ..." if len(txt.split()) > 25 else ""),
            "table_footnotes": t["note"],
            "extraction_status": "PARTIALLY_VERIFIED" if t["lowres"] else "VERIFIED",
            "verification_method": ("Image source en basse résolution (440x333 px) : lignes lues mais notes non transcrites ; seuil TSH 0,1-4,0 mU/L confirmé dans le texte de l'article. À relire sur le PDF éditeur."
                                    if t["lowres"] else "Tableau publié en image : transcription mot à mot depuis l'image officielle, force et certitude lues dans les colonnes ; transcription simple."),
            "licence_note": LICENCE,
        }
        recs.append(rec)
    head = f"ATA 2026 - Thyroïde, préconception, grossesse et post-partum - Recommendations Table {t['n']} : {TABLE_FR[t['n']]} ({t['caption']})."
    lines, cs = [], None
    for r in t["recs"]:
        if r["sub"] and r["sub"] != cs:
            lines.append(f"[{r['sub']}]"); cs = r["sub"]
        g = "Good Practice Statement" if r["st"] == "GPS" else f"{r['st']}, certitude {r['lv']}"
        lines.append(f"- [{g}] {r['text']}")
    if t["note"]:
        lines.append("Notes : " + t["note"])
    ids = [x["recommendation_id"] for x in recs if x["recommendation_id"].startswith(f"{DOC_ID}-RT{t['n']:02d}-")]
    chunks.append({"chunk_id": f"{DOC_ID}-K{t['n']:02d}", "chunk_type": "recommendation_table", "text": head + "\n" + "\n".join(lines),
                   "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                   "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                   "source_page": f"Recommendations Table {t['n']}", "domain": "Obstétrique / endocrinologie", "specialty": DOC["specialty"],
                   "pathology_id": "OB-23", "pathology_name": pnames.get("OB-23"), "recommendation_ids": ids,
                   "clinical_question": TABLE_FR[t["n"]], "language": "en+fr",
                   "extraction_status": "PARTIALLY_VERIFIED" if t["lowres"] else "VERIFIED"})
chunks.append({"chunk_id": f"{DOC_ID}-K-grading", "chunk_type": "methodology",
               "text": "ATA 2026 - lecture des grades (section Methods) : GRADE ; recommandation forte = toute personne raisonnablement informée suivrait la recommandation ; "
                       "conditionnelle = la plupart la suivraient mais un nombre substantiel non, selon les préférences. Certitude des preuves : élevée, modérée, faible, très faible. "
                       "Les Good Practice Statements (GPS) ne sont pas gradés : preuve directe insuffisante mais forte certitude de bénéfice ; opérationnellement proches d'une recommandation forte. "
                       "Selon les auteurs, la qualité de la plupart des preuves reste faible.",
               "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
               "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
               "source_page": "B. Methods", "domain": "Obstétrique / endocrinologie", "specialty": DOC["specialty"], "pathology_id": "OB-23",
               "pathology_name": pnames.get("OB-23"), "recommendation_ids": None, "clinical_question": "Interprétation des grades ATA",
               "language": "fr", "extraction_status": "VERIFIED"})

src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "landing_url": "https://journals.sagepub.com/doi/10.1177/10507256261445624", "access_date": "2026-11-15",
       "sha256": None, "language": "en", "status": "en vigueur", "supersedes": "ATA Guidelines 2017 (thyroid disease during pregnancy and the postpartum)",
       "endorsements": "AACE, ACOG, AOTA, Endocrine Society, EBCOG, ESE, ESHRE, ETA (liste partielle lue dans l'article)",
       "referential_annex_a_entry": "Dysthyroïdies et grossesse - ATA Guidelines 2026 (Vérifié)",
       "access_note": "Recommandations publiées en images sur le site SAGE (25 Recommendations Tables), transcrites puis contrôlées sur la couche texte du PDF éditeur (verify_ata_2026_pdf.py) ; Boxes 1-4 (considérations pratiques) non extraites.",
       "pathology_ids": ["OB-23"],
       "counts": {"recommendations": len(recs), "by_strength": dict(Counter(r["ata_strength"] for r in recs)),
                  "by_certainty": dict(Counter(r["ata_certainty"] for r in recs if r["ata_certainty"])),
                  "partially_verified": sum(1 for r in recs if r["extraction_status"] != "VERIFIED"), "chunks": len(chunks)},
       "licence_note": LICENCE, "extraction_status": "VERIFIED"}
failed = [] if not any(t["lowres"] for t in tables) else [{"source_document_id": DOC_ID, "element": "ATA 2026 Recommendations Table 1 (Definitions of (ab)normal thyroid function tests) - notes de bas de tableau",
           "status": "PARTIALLY_VERIFIED", "pathology_id": "OB-23",
           "reason": "Image publiée en 440x333 px : lignes lisibles, notes b à e (calculs de TT4 ajusté, intervalles) non transcrites. Relire sur le PDF éditeur.",
           "source_url": SOURCE_URL}]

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
upsert("failed_extractions.jsonl", failed)
print(json.dumps(src["counts"], ensure_ascii=False))
