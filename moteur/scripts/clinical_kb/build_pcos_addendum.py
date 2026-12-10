"""Addendum SOPK 2023 (06/12/2026) : énoncés de la section « Discussion » de l'article JCEM 2023 (PMC10505534) qui
donnent la combinaison diagnostique (« two of the following ») absente du tableau des recommandations.

Usage : python -I build_pcos_addendum.py <eshre_batch_dir> <out_dir> [--dry]

À relancer après build_eshre_hro.py (qui réécrit toutes les lignes de PCOS-INTL-2023). Écriture idempotente par
identifiant de recommandation et de chunk : les énoncés existants du document ne sont pas touchés.
Vérification : chaque énoncé est retrouvé (comparaison normalisée : minuscules, lettres et chiffres seuls) dans deux
lectures indépendantes du XML : texte du paragraphe par ElementTree (section Discussion) et texte brut sans balises
(expression régulière). Témoin négatif : un énoncé altéré (mot ou chiffre) doit être rejeté.
La note de la figure 1 (causes à exclure) n'est pas reprise : la légende précise que ce contenu n'est pas couvert
par la licence Creative Commons de l'article.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
XML = os.path.join(batch, "PCOS2023.xml")
DOC = "PCOS-INTL-2023"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.replace("’", "'").lower())


tree = ET.parse(XML)
DISC = []
for sec in tree.iter("sec"):
    t = sec.find("title")
    if t is not None and "".join(t.itertext()).strip() == "Discussion":
        DISC += [norm("".join(p.itertext())) for p in sec.iter("p")]
RAW = norm(re.sub(r"<[^>]+>", "", open(XML, encoding="utf-8").read()))


def found(text):
    n = norm(text)
    return any(n in p for p in DISC) and n in RAW


STMTS = [
    ("DX-CRITERIA", "Diagnostic criteria (combination)",
     "Key recommendations and updates include that PCOS should be diagnosed using the 2018 International Evidence-based "
     "Guideline criteria, which built on the consensus based 2003 Rotterdam criteria. This requires the presence of two of "
     "the following: i) clinical/biochemical hyperandrogenism; ii) ovulatory dysfunction; and iii) polycystic ovaries on "
     "ultrasound; and here in 2023, alternatively anti-Müllerian hormone (AMH) can now be used instead of ultrasound. "
     "Exclusion of other aetiologies."),
    ("DX-SIMPLIFIED", "Diagnostic criteria (irregular cycles and hyperandrogenism)",
     "Importantly, where irregular menstrual cycles and hyperandrogenism are present, diagnosis is simplified and ultrasound "
     "or AMH are not required for diagnosis."),
    ("DX-ADOLESCENTS", "Diagnostic criteria (adolescents)",
     "In adolescents, both hyperandrogenism and ovulatory dysfunction are required, with ultrasound and AMH not recommended "
     "due to poor specificity."),
]

# témoins négatifs
for _, _, text in STMTS:
    assert found(text), text[:60]
for bad in (STMTS[0][2].replace("two of", "three of"), STMTS[2][2].replace("both", "either"),
            STMTS[0][2].replace("2018", "2019")):
    assert not found(bad), "témoin négatif accepté"

out_path = os.path.join(out_dir, "recommendations.jsonl")
rows = [json.loads(l) for l in open(out_path, encoding="utf-8")]
base = next(r for r in rows if r["recommendation_id"] == DOC + "-1.4.4")
new = []
for key, q, text in STMTS:
    r = dict(base)
    r.update({k: None for k in ("population_concerned", "diagnostic_criteria", "divergences", "evidence_level")})
    r.update({
        "recommendation_id": "%s-DISC-%s" % (DOC, key), "recommendation_number": "Discussion",
        "guideline_part": "Discussion (article JCEM 2023)", "clinical_question": "Screening, diagnostic and risk assessment - " + q,
        "recommendation_text": text, "statement_type": "énoncé de synthèse (hors tableau des recommandations)",
        "recommendation_grade": None,
        "document_remark": "Énoncé de la section Discussion de l'article, qui résume les critères diagnostiques de la "
                           "guideline ; il ne figure pas dans le tableau des recommandations et n'a pas de cotation propre.",
        "source_page": "texte intégral XML (sans pagination), section Discussion",
        "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
        "extraction_status": "VERIFIED",
        "verification_method": "Texte structuré JATS de l'éditeur (Europe PMC) : paragraphe de la section Discussion recopié ; "
                               "énoncé retrouvé (comparaison normalisée) dans le paragraphe lu par ElementTree et dans le "
                               "texte brut sans balises ; témoins négatifs rejetés.",
    })
    new.append(r)
ids = {r["recommendation_id"] for r in new}
rows = [r for r in rows if r["recommendation_id"] not in ids] + new

cpath = os.path.join(out_dir, "clinical_chunks.jsonl")
chunks = [json.loads(l) for l in open(cpath, encoding="utf-8")]
tmpl = next(c for c in chunks if c.get("source_document_id") == DOC)
newc = []
for r in new:
    c = {k: tmpl.get(k) for k in tmpl}
    c.update({"chunk_id": r["recommendation_id"] + "-K", "chunk_type": "recommendation_group",
              "text": "SOPK 2023 (international) - %s : %s" % (r["clinical_question"], r["recommendation_text"]),
              "source_page": r["source_page"], "recommendation_ids": [r["recommendation_id"]],
              "clinical_question": r["clinical_question"], "extraction_status": "VERIFIED"})
    newc.append(c)
cids = {c["chunk_id"] for c in newc}
chunks = [c for c in chunks if c["chunk_id"] not in cids] + newc

spath = os.path.join(out_dir, "source_documents.jsonl")
srcs = [json.loads(l) for l in open(spath, encoding="utf-8")]
NOTE = " Addendum 06/12/2026 : 3 énoncés de la section Discussion (combinaison diagnostique), build_pcos_addendum.py."
for s in srcs:
    if s["source_document_id"] == DOC and NOTE not in (s.get("qc_notes") or ""):
        s["qc_notes"] = (s.get("qc_notes") or "") + NOTE

print("énoncés :", len(new), "chunks :", len(newc), "tous VERIFIED :", all(r["extraction_status"] == "VERIFIED" for r in new))
if not DRY:
    for p, data in ((out_path, rows), (cpath, chunks), (spath, srcs)):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            for x in data:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
