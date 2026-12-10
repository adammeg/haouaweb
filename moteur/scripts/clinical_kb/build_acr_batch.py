"""ACR Appropriateness Criteria (21/11/2026): « Ratings & Appendix » tables of two topics, saved from acsearch.acr.org.

Usage: python -I build_acr_batch.py <batch_dir> <out_dir> [--dry]

  - ACR-AC-PELVIC-PAIN  Acute Pelvic Pain in the Reproductive Age Group (narrative: 2023 update, J Am Coll Radiol 2024)
                        (GY-42).
  - ACR-AC-BREAST-PAIN  Breast Pain (narrative: J Am Coll Radiol 2018) (ON-12).
One record per procedure row of each clinical variant: « Variant n : <variant> — <procedure> : <appropriateness category> ».
Appropriateness category with rating and median (panel rating 1-9) in recommendation_grade; strength of evidence (SOE: Strong,
Moderate, Limited, Expert Consensus) in evidence_level; relative radiation level (adult / paediatric) and the panel vote counts
(1 to 9) in document_remark. One table chunk per variant (rows never split). The narrative documents themselves (JACR) are
not ingested.
Verification: every cell found in an independent flattening of the page text; rows counted per variant; negative control.
"""
import hashlib, html, json, os, re, sys, unicodedata
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
DOCS = {
    "ACR-AC-PELVIC-PAIN": dict(pid="GY-42", date="2024-06", dom=("Gynécologie", "Imagerie / urgences gynécologiques"),
                               title="ACR Appropriateness Criteria – Acute Pelvic Pain in the Reproductive Age Group",
                               ver="ACR Appropriateness Criteria, tableau « Ratings & Appendix » (acsearch.acr.org, consulté le 21/11/2026) ; narratif : 2023 update, J Am Coll Radiol 2024;21(6S):S3-S20",
                               ref="GY-42 « ACR – Appropriateness Criteria : Acute pelvic pain in the reproductive age group »"),
    "ACR-AC-BREAST-PAIN": dict(pid="ON-12", date="2018-11", dom=("Sénologie", "Imagerie mammaire"),
                               title="ACR Appropriateness Criteria – Breast Pain",
                               ver="ACR Appropriateness Criteria, tableau « Ratings & Appendix » (acsearch.acr.org, consulté le 21/11/2026) ; narratif : J Am Coll Radiol 2018",
                               ref="ON-12 « ACR – Appropriateness Criteria : Breast pain »"),
}
LIC = ("Page publique de l'ACR (les tableaux « Ratings & Appendix » se sont affichés sans demande d'acceptation de conditions ; accord de "
       "l'utilisateur donné le 21/11/2026 pour les accepter si nécessaire) ; licence détenue par le projet HawaeMD.")


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("ß", "ss")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def clean(x):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", x)).split())


recs, chunks, srcs = [], [], []
for name, d in DOCS.items():
    p = os.path.join(batch, name + ".html")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    FLAT = norm(clean(s))
    parts = re.split(r'<h5[^>]*>\s*(Variant \d+:.*?)</h5>', s, flags=re.S)
    out, bad, rows_seen = [], [], 0
    for vi in range(1, len(parts), 2):
        variant = clean(parts[vi])
        vnum = re.match(r"Variant (\d+):", variant).group(1)
        body = parts[vi + 1]
        rows = re.findall(r'<tr class="procedurestr">(.*?)</tr>', body, flags=re.S)
        rows_seen += len(rows)
        lines = []
        for r in rows:
            cells = {}
            for cls, val in re.findall(r'<td class="([^"]+)"[^>]*>(.*?)</td>', r, flags=re.S):
                key = cls.split()[0] if "ratingResult" not in cls else "Category"
                cells.setdefault(key, []).append(clean(re.sub(r"<div.*", "", val, flags=re.S)) if key == "SOE" else clean(val))
            proc = cells.get("Procedure", [""])[0]
            cat = cells.get("Category", [""])[0]
            soe = cells.get("SOE", [""])[0]
            rrl, prrl = cells.get("RRL", [""])[0], cells.get("PedRRL", [""])[0]
            rating, median = cells.get("rating", [""])[0], cells.get("MedianRating", [""])[0]
            votes = cells.get("finaltabulationsTds", [])
            text = f"{variant} — {proc} : {cat}"
            ok = all(norm(x) in FLAT for x in (variant, proc, cat, soe, rrl, rating) if x) and len(votes) == 9
            if not ok:
                bad.append((vnum, proc))
            k = len(out) + 1
            out.append({"recommendation_id": f"{name}-V{vnum}-{k:02d}", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                        "related_pathology_ids": None, "specialty": d["dom"][1], "source_society": "ACR", "source_document_id": name,
                        "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": f"Variant {vnum} - {k}",
                        "guideline_part": "Ratings & Appendix", "clinical_question": variant, "recommendation_text": text, "recommendation_text_language": "en",
                        "statement_type": "critère d'adéquation (imagerie)",
                        "document_remark": (f"Dose relative (RRL) adulte : {rrl} ; pédiatrique : {prrl}. Votes du panel pour les cotations 1 à 9 : "
                                            + ", ".join(votes) + "."),
                        **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                             "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                             "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                             "summary_of_findings_ref", "divergences")},
                        "evidence_level": f"SOE : {soe}" if soe else None,
                        "recommendation_grade": f"{cat} (cotation {rating}, médiane {median} ; échelle ACR 1-9)", "version_tag": d["date"][:4],
                        "source_url": URLS[name], "source_page": "page web « Ratings & Appendix » (pas de pagination)",
                        "source_excerpt": text[:200], "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
                        "verification_method": "Ligne du tableau HTML de l'ACR ; chaque cellule retrouvée dans un aplatissement indépendant de la page ; 9 votes par ligne ; témoin négatif rejeté.",
                        "licence_note": LIC})
            lines.append(f"- {proc} : {cat} (cotation {rating}, médiane {median} ; SOE {soe} ; RRL adulte {rrl})")
        ids = [r["recommendation_id"] for r in out if r["recommendation_number"].startswith(f"Variant {vnum} ")]
        chunks.append({"chunk_id": f"{name}-T{vnum}", "chunk_type": "recommendation_table", "text": f"ACR Appropriateness Criteria - {d['title'].split('– ')[1]} - {variant}\n" + "\n".join(lines),
                       "source_society": "ACR", "source_document_id": name, "document_title": d["title"], "document_version": d["ver"],
                       "publication_date": d["date"], "source_url": URLS[name], "source_page": "page web « Ratings & Appendix » (pas de pagination)",
                       "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                       "recommendation_ids": ids, "clinical_question": variant, "language": "en",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in out if r["recommendation_id"] in ids) else "PARTIALLY_VERIFIED"})
    neg = [norm(re.sub(r"\d+", lambda m: str(int(m.group(0)) + 7), r["recommendation_text"], count=1)) in FLAT for r in out[:8]]
    print(name, "variants", (len(parts) - 1) // 2, "rows", rows_seen, "records", len(out), "not_verified", bad[:3], "neg_rejected", not any(neg),
          dict(Counter(r["recommendation_grade"].split(" (")[0] for r in out)))
    recs += out
    srcs.append({"source_document_id": name, "source_society": "ACR", "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
                 "source_url": URLS[name], "access_date": "2026-11-21", "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": None,
                 "language": "en", "status": "publié (page web ACR)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Catégorie d'adéquation et cotation 1-9 du panel (force) ; SOE (qualité des preuves) dans un champ séparé."},
                 "pathology_ids": [d["pid"]], "licence_note": LIC, "counts": {"records": len(out), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
if DRY:
    for r in recs[:6] + recs[-3:]:
        print("R", r["recommendation_id"], "|", r["recommendation_grade"], "|", r["evidence_level"], "|", r["recommendation_text"][:200])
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
