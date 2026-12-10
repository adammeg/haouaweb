"""Register documents of Annex A that could not be accessed (INACCESSIBLE). Nothing is extracted for them.
Usage: python -I register_inaccessible.py <out_dir>"""
import json, os, sys
out = sys.argv[1]
ROWS = [
    {"source_document_id": "IMS-MENOPAUSE-2025", "element": "International Menopause Society (IMS) recommendations and key messages on women's midlife health and menopause (Climacteric, décembre 2025, doi:10.1080/13697137.2025.2585487)",
     "status": "INACCESSIBLE", "pathology_id": "GY-32",
     "reason": "Site de l'éditeur (Taylor & Francis) et site imsociety.org protégés par une vérification anti-robot (Cloudflare) ; pas de texte intégral en accès libre sur Europe PMC/PMC. Rien n'a été extrait.",
     "action_needed": "Fournir le PDF de l'article (ou le document IMS), puis relancer l'extraction.",
     "source_url": "https://doi.org/10.1080/13697137.2025.2585487", "access_date": "2026-11-15"},
]
path = os.path.join(out, "failed_extractions.jsonl")
ids = {r["source_document_id"] for r in ROWS}
keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l)["source_document_id"] not in ids]
with open(path, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for r in ROWS:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(keep) + len(ROWS), "failed entries")
