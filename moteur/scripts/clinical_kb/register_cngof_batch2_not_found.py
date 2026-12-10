"""Register the CNGOF RPCs cited by the referential that are not published on cngof.fr/rpc (NOT_FOUND, 19/11/2026).
Nothing is extracted for them. Usage: python -I register_cngof_batch2_not_found.py <out_dir>"""
import json, os, sys
out = sys.argv[1]
CHECK = ("La page RPC du CNGOF (cngof.fr/rpc, copie archivée dans data/clinical_kb/sources/_cngof_rcog_batch/cngof_rpc.html, "
         "consultée le 2026-11-19) ne contient ni le mot « syphilis » ni « urgences vitales » ; aucun PDF correspondant n'y est lié. "
         "Rien n'a été extrait.")
ROWS = [
    {"source_document_id": "CNGOF-SYPHILIS-GROSSESSE-2025", "element": "CNGOF – RPC Syphilis et grossesse (2025) (référentiel : OB-44)",
     "status": "NOT_FOUND", "pathology_id": "OB-44", "reason": CHECK,
     "action_needed": "Fournir le PDF de la RPC si elle est publiée ailleurs (GOFS, congrès), puis relancer l'extraction.",
     "source_url": "https://cngof.fr/rpc/", "access_date": "2026-11-19"},
    {"source_document_id": "CNGOF-URGENCES-VITALES-MATERNELLES-2025", "element": "CNGOF – RPC Urgences vitales maternelles (2025) (référentiel : OB-48, OB-76)",
     "status": "NOT_FOUND", "pathology_id": "OB-48", "related_pathology_ids": ["OB-76"], "reason": CHECK,
     "action_needed": "Fournir le PDF de la RPC si elle est publiée ailleurs, puis relancer l'extraction.",
     "source_url": "https://cngof.fr/rpc/", "access_date": "2026-11-19"},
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
