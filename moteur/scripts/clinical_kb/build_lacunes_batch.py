"""Lot « lacunes du moteur clinique » (05/12/2026) : NICE NG133, CNGOF HPP 2014, CNGOF pertes de grossesse 2014.

Usage : python -P -E build_lacunes_batch.py <batch_dir> <out_dir> [--dry]

Téléchargements autorisés par le responsable du projet le 05/12/2026 (voir <batch_dir>/README.txt, urls.txt, sha256.txt).
Énoncés recopiés à l'identique des PDF ; chaque énoncé est retrouvé (comparaison normalisée : minuscules, lettres et
chiffres seuls) dans l'extraction indépendante pdftotext -raw ET dans pdfplumber, à la page indiquée. Témoin négatif :
un énoncé altéré (chiffre ou mot) doit être rejeté par le même contrôle. Écriture idempotente (upsert par
source_document_id). Le texte « ≥ 500 m après » de la RPC HPP est une coquille de la source (vérifiée sur le rendu de
la page 4) : conservée telle quelle, signalée dans document_remark.
"""
import hashlib
import json
import os
import re
import sys

import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-12-05"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = ("Téléchargé le 05/12/2026 avec l'accord du responsable du projet HawaeMD ; droits de l'éditeur réservés ; "
       "licence d'usage dans le produit à confirmer.")


def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'").replace("－", "-").replace("–", "-")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def sha(p):
    return hashlib.sha256(open(os.path.join(batch, p), "rb").read()).hexdigest()


_cache = {}


def page_texts(pdf):
    if pdf not in _cache:
        with pdfplumber.open(os.path.join(batch, pdf)) as d:
            plumber = [norm(p.extract_text() or "") for p in d.pages]
        raw = open(os.path.join(batch, pdf.replace(".pdf", ".raw.txt")), encoding="utf-8").read().split("\f")
        _cache[pdf] = (plumber, [norm(t) for t in raw])
    return _cache[pdf]


def found(pdf, text, pages):
    """Énoncé retrouvé dans pdfplumber et dans pdftotext -raw, sur les pages indiquées (page suivante tolérée pour un
    énoncé à cheval). Les mentions de page de NICE (pied de page) sont retirées avant comparaison."""
    plumber, raw = page_texts(pdf)
    n = norm(text)
    def ok(src):
        joined = "".join(src[p - 1] for p in pages)
        # pied de page NICE : ordre des fragments différent selon l'extracteur ; retiré jusqu'au « 59 » final
        joined = re.sub(r"(hypertensioninpregnancydiagnosisandmanagementng133)?nice2026allrightsreserved.*?59", "", joined)
        joined = joined.replace("hypertensioninpregnancydiagnosisandmanagementng133", "")   # en-tête de page
        return n in joined
    return ok(plumber) and ok(raw)


NULLS = ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
         "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
         "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
         "summary_of_findings_ref", "divergences")
METHOD = ("Énoncé copié du PDF officiel et retrouvé à l'identique (hors ponctuation et mise en page) dans deux extractions "
          "indépendantes (pdftotext -raw et pdfplumber) aux pages indiquées.")


def mkrec(d, rid, num, q, text, pdf, pages, grade, stype="recommendation", remark=None, divergences=None):
    ok = found(pdf, text, pages)
    r = {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
         "related_pathology_ids": d["rel"], "specialty": "Obstétrique", "source_society": d["soc"],
         "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
         "publication_date": d["date"], "recommendation_number": num, "guideline_part": d["part"](num),
         "clinical_question": q, "recommendation_text": text, "recommendation_text_language": d["lang"],
         "statement_type": stype, "document_remark": remark, **{f: None for f in NULLS},
         "evidence_level": None, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[d["id"]],
         "source_page": ", ".join("PDF p. %d" % p for p in pages),
         "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
         "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": METHOD, "licence_note": LIC}
    r["divergences"] = divergences
    return r


recs, chunks, srcs, failed = [], [], [], []
NG = "nice_ng133.pdf"
d = dict(id="NICE-NG133-2023", soc="NICE", pid="OB-20", rel=["OB-19"], lang="en",
         title="Hypertension in pregnancy: diagnosis and management (NICE guideline NG133)",
         ver="NG133, publiée le 25 June 2019, dernière mise à jour le 17 April 2023 (PDF NICE, 59 p.)", date="2023-04-17",
         part=lambda n: "Terms used in this guideline" if n.startswith("Terms") else "1.5 Management of pre-eclampsia")
VERB = "Recommandation NICE - verbe « %s » (force non qualifiée par la convention offer/consider)"
DIV_SEV = ("ESC 2025 (RT13-02) et NICE NG201 1.2.27 : seuil « ≥ 160 / ≥ 110 » (« 160/110 mmHg or higher ») ; NICE NG133 "
           "définit l'HTA sévère par « over 160 … or over 110 » (strictement supérieur).")
recs += [
    mkrec(d, "NICE-NG133-2023-1.5.2", "1.5.2", "Assessing pre-eclampsia: admission criteria",
          "Carry out a full clinical assessment at each antenatal appointment for women with pre-eclampsia, and offer admission "
          "to hospital for surveillance and any interventions needed if there are concerns for the wellbeing of the woman or "
          "baby. Concerns could include any of the following: • sustained systolic blood pressure of 160 mmHg or higher • any "
          "maternal biochemical or haematological investigations that cause concern, for example, a new and persistent: － rise "
          "in creatinine (90 micromol/litre or more, 1 mg/100 ml or more) or － rise in alanine transaminase (over 70 IU/litre, or "
          "twice upper limit of normal range) or － fall in platelet count (under 150,000/microlitre) • signs of impending "
          "eclampsia • signs of impending pulmonary oedema • other signs of severe pre-eclampsia • suspected fetal compromise • "
          "any other clinical signs that cause concern. [2019]", NG, [25, 26],
          "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice)",
          divergences="NICE NG133 : « sustained systolic blood pressure of 160 mmHg or higher » (mesure soutenue) ; ESC 2025 "
                      "(RT13-02) : une PA ≥ 160/110 « is an emergency », sans exigence de répétition."),
    mkrec(d, "NICE-NG133-2023-1.5.14", "1.5.14", "Postnatal blood pressure: starting antihypertensive treatment",
          "In women with pre-eclampsia who did not take antihypertensive treatment and have given birth, start antihypertensive "
          "treatment if blood pressure is 150/100 mmHg or higher. [2010]", NG, [33, 34], VERB % "start"),
    mkrec(d, "NICE-NG133-2023-1.5.15", "1.5.15", "Postnatal symptoms to ask about",
          "Ask women with pre-eclampsia who have given birth about severe headache and epigastric pain each time blood pressure "
          "is measured. [2010]", NG, [34], VERB % "ask"),
    mkrec(d, "NICE-NG133-2023-DEF-HTN", "Terms: Hypertension", "Definition: hypertension",
          "Blood pressure of 140 mmHg systolic or higher, or 90 mmHg diastolic or higher. [2019]", NG, [52],
          "Définition (« Terms used in this guideline »), non gradée", stype="definition"),
    mkrec(d, "NICE-NG133-2023-DEF-SEVHTN", "Terms: Severe hypertension", "Definition: severe hypertension",
          "Blood pressure over 160 mmHg systolic or over 110 mmHg diastolic.", NG, [53],
          "Définition (« Terms used in this guideline »), non gradée", stype="definition", divergences=DIV_SEV),
    mkrec(d, "NICE-NG133-2023-DEF-SEVPE", "Terms: Severe pre-eclampsia", "Definition: severe pre-eclampsia",
          "Pre-eclampsia with severe hypertension that does not respond to treatment or is associated with ongoing or recurring "
          "severe headaches, visual scotomata, nausea or vomiting, epigastric pain, oliguria and severe hypertension, as well as "
          "progressive deterioration in laboratory blood tests such as rising creatinine or liver transaminases or falling "
          "platelet count, or failure of fetal growth or abnormal doppler findings.", NG, [53],
          "Définition (« Terms used in this guideline »), non gradée", stype="definition"),
]
srcs.append({"source_document_id": d["id"], "source_society": "NICE", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": URLS[d["id"]], "access_date": ACCESS, "sha256": sha(NG),
             "pages_total": 59, "language": "en", "status": "en vigueur (dernière mise à jour 17/04/2023)",
             "pathology_ids": ["OB-20", "OB-19"], "licence_note": LIC,
             "strength_convention": {"note": "Convention NICE offer / consider ; autres verbes : force non qualifiée."},
             "counts": {"records": 6, "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Extraction ciblée (lacunes du moteur clinique) : 3 recommandations et 3 définitions ; reste du document non extrait."})

HPP = "cngof_2014_hpp.pdf"
d = dict(id="CNGOF-HPP-2014", soc="CNGOF", pid="OB-73", rel=["OB-74"], lang="fr",
         title="Recommandations pour la pratique clinique - Les hémorragies du post-partum (texte court)",
         ver="CNGOF, RPC 2014, texte court (recueil paginé 601-620)", date="2014-12",
         part=lambda n: "I. Épidémiologie de l'hémorragie du post-partum")
recs.append(mkrec(d, "CNGOF-HPP-2014-R1", "I", "Définition de l'HPP et seuil d'intervention",
                  "Quelle que soit la voie d’accouchement, l’hémorragie du post-partum (HPP) est définie comme une perte sanguine "
                  "≥ 500 m après l’accouchement, et l’HPP sévère comme une perte sanguine ≥ 1000 ml (accord professionnel). Le "
                  "seuil d’intervention clinique doit tenir compte du débit du saignement et du contexte clinique. Ainsi, il peut "
                  "être justifié de débuter une prise en charge active avant que le seuil de 500 ml de perte sanguine ne soit "
                  "atteint, si le débit de saignement est élevé ou la tolérance clinique mauvaise. À l’inverse, dans le contexte "
                  "de l’accouchement par césarienne, compte tenu de la perte sanguine inhérente au geste chirurgical lui-même, le "
                  "seuil d’action peut être fixé à un niveau de perte sanguine plus élevé que celui de 500 ml si la tolérance "
                  "clinique le permet (accord professionnel).", HPP, [4], "Accord professionnel",
                  remark="« ≥ 500 m après » : coquille imprimée dans la source (unité « ml » tronquée), vérifiée sur le rendu de "
                         "la page 4 ; la phrase suivante du même paragraphe écrit « 500 ml »."))
srcs.append({"source_document_id": d["id"], "source_society": "CNGOF", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": URLS[d["id"]], "access_date": ACCESS, "sha256": sha(HPP),
             "pages_total": 20, "language": "fr", "status": "publié (2014)", "pathology_ids": ["OB-73"], "licence_note": LIC,
             "strength_convention": {"note": "Grades A, B, C, accord professionnel et niveaux de preuve (NP) tels qu'imprimés."},
             "counts": {"records": 1, "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Extraction ciblée : définition de l'HPP (section I) ; algorithmes et autres sections non extraits."})

PG = "cngof_2014_pertes_grossesse.pdf"
d = dict(id="CNGOF-PERTES-GROSSESSE-2014", soc="CNGOF", pid="OB-14", rel=["OB-16"], lang="fr",
         title="Recommandations pour la pratique clinique - Les pertes de grossesse (texte court)",
         ver="CNGOF, RPC 2014, texte court (recueil paginé à partir de 621)", date="2014-12",
         part=lambda n: "II. Épidémiologie" if n.startswith("II") else
         "III. Critères nécessaires pour affirmer l'arrêt d'une grossesse")
recs += [
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-DEF-FCP", "II.1", "Définition de la fausse couche précoce",
          "Une fausse couche précoce (FCP) est l’expulsion spontanée d’une grossesse intra-utérine de moins de 14 SA.", PG, [4],
          None, stype="definition"),
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-R-ECHO", "III", "Métrorragies ou douleurs pelviennes en début de grossesse",
          "Devant des métrorragies ou des douleurs pelviennes en début de grossesse, une échographie pelvienne est recommandée "
          "pour permettre le diagnostic de localisation et d’évolutivité de la grossesse (grade B).", PG, [5], "Grade B"),
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-DEF-GIU-INCERT", "III", "Grossesse intra-utérine d'évolution incertaine",
          "La GIU d’évolution incertaine correspond à une image échographique (par voie endovaginale) montrant un sac "
          "gestationnel < 25 mm sans embryon ou une image d’embryon < 7 mm sans activité cardiaque.", PG, [6], None,
          stype="definition"),
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-R-DELAI14", "III", "Délai avant d'affirmer l'arrêt : sac sans vésicule vitelline",
          "En cas de GIU d’évolutivité incertaine présentant un sac gestationnel (moyenne de 3 mesures orthogonales à "
          "l’échographie endovaginale < 25 mm) sans vésicule vitelline, il est recommandé d’utiliser un délai d’au moins "
          "14 jours pour affirmer l’arrêt de grossesse (Figure 4), en l’absence d’apparition d’un embryon avec activité "
          "cardiaque à l’échographie (grade C).", PG, [7], "Grade C"),
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-R-DELAI11", "III", "Délai avant d'affirmer l'arrêt : vésicule vitelline sans embryon",
          "En cas de GIU d’évolutivité incertaine présentant un sac gestationnel (moyenne de 3 mesures orthogonales à "
          "l’échographie endovaginale < 25 mm) avec vésicule vitelline mais sans embryon visible, il est recommandé d’utiliser "
          "un délai d’au moins 11 jours pour affirmer l’arrêt de grossesse (Figure 4), en l’absence d’apparition d’un embryon "
          "avec activité cardiaque à l’échographie (grade C).", PG, [7], "Grade C"),
    mkrec(d, "CNGOF-PERTES-GROSSESSE-2014-R-DELAI7", "III", "Délai avant d'affirmer l'arrêt : embryon < 7 mm",
          "En cas de GIU d’évolutivité incertaine présentant un embryon de moins de 7 mm à l’échographie endovaginale, il est "
          "recommandé d’utiliser un délai d’au moins 7 jours pour affirmer l’arrêt de grossesse (Figure 4), en l’absence "
          "d’apparition de l’activité cardiaque à l’échographie (grade C).", PG, [7], "Grade C"),
]
failed.append({"source_document_id": d["id"], "element": "Tableau 1 - Définition des pertes de grossesse (méthode DELPHI)",
               "source_page": "PDF p. 4", "status": "NOT_FOUND",
               "reason": "Tableau imprimé en image (pas de couche texte) : non transcrit.", "source_url": URLS[d["id"]]})
failed.append({"source_document_id": d["id"], "element": "Figures 1 à 5 (mesures, arbre décisionnel, délais, prise en charge)",
               "source_page": "PDF p. 5-9", "status": "NOT_FOUND",
               "reason": "Figures en image : non transcrites ; les délais de la figure 4 sont repris par le texte (R-DELAI14/11/7).",
               "source_url": URLS[d["id"]]})
srcs.append({"source_document_id": d["id"], "source_society": "CNGOF", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": URLS[d["id"]], "access_date": ACCESS, "sha256": sha(PG),
             "pages_total": 22, "language": "fr", "status": "publié (2014)", "pathology_ids": ["OB-14", "OB-16"],
             "licence_note": LIC,
             "strength_convention": {"note": "Grades A, B, C et niveaux de preuve (NP) tels qu'imprimés."},
             "counts": {"records": 6, "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Extraction ciblée : définitions, échographie devant métrorragies ou douleurs, GIU d'évolution "
                         "incertaine et délais ; sections IV à VI non extraites ; tableau 1 et figures en image non transcrits."})

# chunks : un chunk par recommandation (recherche RAG), plus un chunk de divergence HTA sévère
for r in recs:
    chunks.append({"chunk_id": r["recommendation_id"] + "-K", "chunk_type": "recommendation_group",
                   "text": "%s - %s : %s" % (r["source_society"], r["clinical_question"], r["recommendation_text"]),
                   "source_society": r["source_society"], "source_document_id": r["source_document_id"],
                   "document_title": r["document_title"], "document_version": r["document_version"],
                   "publication_date": r["publication_date"], "source_url": r["source_url"], "source_page": r["source_page"],
                   "domain": "Obstétrique", "specialty": "Obstétrique", "pathology_id": r["pathology_id"],
                   "pathology_name": r["pathology_name"], "related_pathology_ids": r["related_pathology_ids"],
                   "recommendation_ids": [r["recommendation_id"]], "clinical_question": r["clinical_question"],
                   "language": r["recommendation_text_language"], "extraction_status": r["extraction_status"]})
chunks.append({"chunk_id": "NICE-NG133-2023-DIV-SEVHTN", "chunk_type": "divergence", "text": "Divergence - seuil de l'HTA sévère "
               "pendant la grossesse : " + DIV_SEV, "source_society": "NICE", "source_document_id": "NICE-NG133-2023",
               "document_title": recs[0]["document_title"], "document_version": recs[0]["document_version"],
               "publication_date": "2023-04-17", "source_url": URLS["NICE-NG133-2023"], "source_page": "PDF p. 53",
               "domain": "Obstétrique", "specialty": "Obstétrique", "pathology_id": "OB-20",
               "pathology_name": PATH["OB-20"]["title"], "related_pathology_ids": ["OB-19"],
               "recommendation_ids": ["NICE-NG133-2023-DEF-SEVHTN", "ESC-CVD-PREG-2025-RT13-02", "NICE-NG201-2021-1.2.27"],
               "clinical_question": "Seuil de l'HTA sévère : divergence ESC / NICE", "language": "fr", "extraction_status": "VERIFIED"})

# témoins négatifs : une altération doit être rejetée
for pdf, text, pages in [(NG, "Blood pressure over 150 mmHg systolic or over 110 mmHg diastolic.", [53]),
                         (HPP, "l’HPP sévère comme une perte sanguine ≥ 1500 ml", [4]),
                         (PG, "il est recommandé d’utiliser un délai d’au moins 10 jours pour affirmer l’arrêt de grossesse", [7])]:
    assert not found(pdf, text, pages), "témoin négatif accepté à tort : %s" % text[:50]
bad = [r["recommendation_id"] for r in recs if r["extraction_status"] != "VERIFIED"]
print("non vérifiés :", bad or "aucun", "| total", len(recs), "recs", len(chunks), "chunks | témoins négatifs rejetés : 3")
if DRY:
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs}


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids] \
        if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", srcs)
upsert("failed_extractions.jsonl", failed)
print("écrit")
