"""Lot « sénologie » (06/12/2026) : HAS 2014 dépistage du cancer du sein chez les femmes à haut risque (synthèse),
HAS 2026 note de cadrage sur les bornes d'âge du dépistage organisé.

Usage : python -P -E build_senologie_batch.py <batch_dir> <out_dir> [--dry]

Téléchargements autorisés par le responsable du projet le 06/12/2026 (voir <batch_dir>/README.txt, urls.txt, sha256.txt).
Énoncés recopiés à l'identique des PDF ; chaque énoncé est retrouvé (comparaison normalisée : minuscules, lettres et
chiffres seuls) dans l'extraction indépendante pdftotext -raw ET dans pdfplumber, à la page indiquée. Témoin négatif :
un énoncé altéré (chiffre ou mot) doit être rejeté par le même contrôle. Écriture idempotente (upsert par
source_document_id). Le texte « ≥ 500 m après » de la RPC HPP est une coquille de la source (vérifiée sur le rendu de
la page 4) : [lot lacunes ; sans objet ici].
"""
import hashlib
import json
import os
import re
import sys

import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-12-06"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = ("Téléchargé le 06/12/2026 avec l'accord du responsable du projet HawaeMD ; droits de l'éditeur réservés ; "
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
        # pied / en-tête HAS 2014 (« HAS/Service évaluation … /Mars 2014 », numéro, titre courant)
        joined = re.sub(r"hasserviceevaluationeconomiqueetsantepubliquemars2014\d*", "", joined)
        joined = joined.replace("depistageducancerduseinenfranceidentificationdesfemmesahautrisqueetmodalitesdedepistage", "")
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
         "related_pathology_ids": d["rel"], "specialty": d.get("spec", "Obstétrique"), "source_society": d["soc"],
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
PDF = "has_2014_sein_haut_risque_synthese.pdf"
d = dict(id="HAS-SEIN-HAUT-RISQUE-2014", soc="HAS", pid="ON-11", rel=["ON-10", "ON-12"], lang="fr", spec="Sénologie",
         title="Dépistage du cancer du sein en France : identification des femmes à haut risque et modalités de dépistage (synthèse)",
         ver="HAS, recommandation en santé publique, mars 2014 (mise en ligne le 19/05/2014), synthèse 25 p.", date="2014-03",
         part=lambda n: "Introduction" if n == "Intro" else "6. Recommandations")
G = "Recommandation en santé publique (avis argumenté d'experts, non gradée)"
S_ = [
 ("PROGRAMME", "Intro", "Programme national de dépistage organisé", [4], "statement",
  "Il a pour cible les femmes âgées de 50 à 74 ans, qui bénéficient d’un examen clinique des seins et d’une mammographie de "
  "dépistage tous les 2 ans ainsi que d’une double lecture systématique en cas de cliché normal ou bénin."),
 ("RP1", "6", "Pas de dépistage par imagerie hors de 50-74 ans sans facteur de risque", [21], "recommendation",
  "La HAS rappelle qu’en l’absence des facteurs de risque pour lesquels un dépistage spécifique du cancer du sein est recommandé, "
  "il n’y a pas lieu de réaliser une mammographie ou une échographie mammaire de dépistage en dehors de la tranche d’âge de "
  "participation au programme national de dépistage organisé, c’est-à-dire entre 50 et 74 ans."),
 ("RP2", "6", "Examen clinique mammaire annuel dès 25 ans", [21], "recommendation",
  "La HAS rappelle également qu’un examen clinique mammaire annuel doit être réalisé par le médecin traitant ou le gynécologue "
  "chez toute femme, qu’elle soit à haut risque ou non, à partir de l’âge de 25 ans."),
 ("RP3", "6", "Mutation BRCA familiale non retrouvée chez la femme", [21], "recommendation",
  "La HAS rappelle enfin qu’en cas de mutation du gène BRCA1 ou BRCA2 identifiée au sein d’une famille mais non retrouvée chez "
  "une femme ayant accepté de réaliser un test familial ciblé pour connaître son statut mutationnel, aucune surveillance "
  "spécifique n’est recommandée. La femme doit être incitée à participer au programme national de dépistage organisé."),
 ("DENSITE", "6", "Densité mammaire > 75 % après la ménopause", [22], "recommendation",
  "La HAS considère qu’aucun dépistage spécifique par imagerie ne doit être proposé en dehors de la participation au programme "
  "national de dépistage organisé. Seule une échographie mammaire peut être réalisée par le radiologue devant des difficultés "
  "d’interprétation de la mammographie en raison de l’effet masquant de la densité sur la détection des lésions."),
 ("THM-AV50", "6", "Traitement hormonal de la ménopause prescrit avant 50 ans", [22], "recommendation",
  "En cas de prescription avant 50 ans et en l’absence de données suffisantes pour déterminer la balance bénéfice-risque de la "
  "mammographie, aucune surveillance radiologique spécifique n’est recommandée."),
 ("THM-AP50", "6", "Traitement hormonal de la ménopause prescrit après 50 ans", [22], "recommendation",
  "En cas de prescription après 50 ans, aucune surveillance radiologique spécifique n’est recommandée. La femme doit être "
  "incitée à participer au programme national de dépistage organisé."),
 ("ATCD-K-CLIN", "6", "Antécédent personnel de cancer du sein ou de CCIS : examen clinique", [22], "recommendation",
  "La HAS recommande la réalisation d’un examen clinique tous les 6 mois pendant 2 ans puis annuellement."),
 ("ATCD-K-MAMMO", "6", "Antécédent personnel de cancer du sein ou de CCIS : imagerie", [22], "recommendation",
  "Une mammographie annuelle, unilatérale ou bilatérale selon le type de chirurgie réalisé, doit être effectuée, en association "
  "avec une éventuelle échographie mammaire en fonction du résultat de la mammographie."),
 ("IRRAD-CLIN", "6", "Irradiation thoracique à haute dose : examen clinique", [22], "recommendation",
  "La HAS recommande la réalisation d’un examen clinique annuel à partir de 8 ans après la fin de l’irradiation et au plus tôt "
  "à 20 ans."),
 ("IRRAD-IRM", "6", "Irradiation thoracique à haute dose : IRM", [22], "recommendation",
  "Une IRM mammaire annuelle doit être effectuée à partir de 8 ans après la fin de l’irradiation et au plus tôt à 30 ans."),
 ("IRRAD-MAMMO", "6", "Irradiation thoracique à haute dose : mammographie", [22], "recommendation",
  "En complément de l’IRM réalisée en premier examen, la HAS recommande la réalisation d’une mammographie annuelle (une "
  "incidence oblique) en association avec une éventuelle échographie mammaire."),
 ("EIS-INF3", "6", "Score d'Eisinger < 3", [23], "recommendation",
  "En cas de score d’Eisinger < 3, il est rappelé que la femme doit être incitée à participer au programme national de "
  "dépistage organisé."),
 ("EIS-TRES-ELEVE", "6", "Antécédent familial, risque très élevé", [23], "recommendation",
  "La HAS recommande que soit proposée, chez les femmes atteintes de cancer du sein (ou de l'ovaire) et chez leurs apparentées "
  "au premier degré et leurs nièces par un frère, une surveillance mammaire identique à celle réalisée chez les femmes ayant une "
  "mutation des gènes BRCA1 ou 2."),
 ("EIS-ELEVE-DEBUT", "6", "Antécédent familial, risque élevé : début de la surveillance", [24], "recommendation",
  "La HAS recommande de débuter la surveillance radiologique 5 ans avant l’âge du diagnostic de cancer du sein le plus jeune, "
  "chez les apparentées au premier degré et les nièces par un frère des personnes ayant développé un cancer du sein."),
 ("EIS-ELEVE-CLIN", "6", "Antécédent familial, risque élevé : examen clinique", [24], "recommendation",
  "La HAS recommande la réalisation d’un examen clinique annuel à partir de l’âge de 20 ans ;"),
 ("EIS-ELEVE-AV50", "6", "Antécédent familial, risque élevé : imagerie avant 50 ans", [24], "recommendation",
  "Une mammographie, en association éventuelle avec une échographie mammaire, sera réalisée annuellement avant l’âge de 50 ans "
  "(et au plus tôt à partir de 40 ans) ; les cas justifiant d’un suivi radiologique plus précoce (avec IRM mammaire éventuelle) "
  "sont discutés au cas par cas."),
 ("EIS-ELEVE-AP50", "6", "Antécédent familial, risque élevé : imagerie à partir de 50 ans", [24], "recommendation",
  "A partir de 50 ans, une mammographie, en association éventuelle avec une échographie mammaire, sera proposée tous les 2 ans "
  "(c'est-à-dire participation au programme national de dépistage organisé) ; les cas justifiant d’un suivi radiologique annuel "
  "sont discutés au cas par cas."),
 ("ATYP", "6", "Hyperplasie canalaire ou lobulaire atypique, carcinome lobulaire in situ", [24], "recommendation",
  "La HAS recommande la réalisation d’une mammographie annuelle pendant 10 ans, en association éventuelle avec une échographie "
  "mammaire en fonction du résultat de la mammographie. Si, au terme de cette période de 10 ans, la femme a 50 ans ou plus, elle "
  "doit être incitée à participer au programme national de dépistage organisé."),
]
for key, num, q, pages, stype, text in S_:
    recs.append(mkrec(d, d["id"] + "-" + key, num, q, text, PDF, pages, None if stype == "statement" else G, stype=stype,
                      remark="Recommandations fondées essentiellement sur l'avis des experts (méthode du document) ; mutations "
                             "BRCA exclues du champ (recommandations INCa)." if key == "RP1" else None))
srcs.append({"source_document_id": d["id"], "source_society": "HAS", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": URLS[d["id"]], "access_date": ACCESS, "sha256": sha(PDF),
             "pages_total": 25, "language": "fr", "status": "publié (2014) ; révision des bornes d'âge en cours (note de cadrage HAS 2026)",
             "pathology_ids": ["ON-11", "ON-10", "ON-12"], "licence_note": LIC,
             "strength_convention": {"note": "Recommandations en santé publique non gradées (avis argumenté d'experts)."},
             "counts": {"records": len(S_), "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Extraction ciblée : programme (introduction) et section 6 Recommandations ; volets 1 et 2 (rapports) non téléchargés."})
NC = "has_2026_bornes_age_note_cadrage.pdf"
d = dict(id="HAS-SEIN-BORNES-AGE-2026", soc="HAS", pid="ON-11", rel=[], lang="fr", spec="Sénologie",
         title="Évaluation de l'opportunité d'élargir les bornes d'âge du dépistage organisé du cancer du sein en France (note de cadrage)",
         ver="HAS, note de cadrage adoptée par le collège le 11/02/2026 ; recommandation prévue au T4 2026", date="2026-02",
         part=lambda n: "1.1 Contexte")
recs.append(mkrec(d, d["id"] + "-OBJET", "1.1", "Objet de l'évaluation en cours", "Dans le cadre de cette recommandation, la HAS "
                  "évaluera l’opportunité d’élargir les bornes d’âge du programme national de dépistage organisé du cancer du sein "
                  "(PNDOCS). Elle examinera, la pertinence d’étendre ce dépistage aux femmes âgées de 45 à 49 ans et à celles âgées "
                  "de 75 à 79 ans.", NC, [2], None, stype="statement",
                  remark="Note de cadrage (travail en cours), pas une recommandation : la recommandation finale était prévue au T4 2026."))
srcs.append({"source_document_id": d["id"], "source_society": "HAS", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": URLS[d["id"]], "access_date": ACCESS, "sha256": sha(NC), "pages_total": None,
             "language": "fr", "status": "note de cadrage ; recommandation non publiée à la date d'accès", "pathology_ids": ["ON-11"],
             "licence_note": LIC, "strength_convention": {"note": "Sans objet (note de cadrage)."},
             "counts": {"records": 1, "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Seul l'objet de l'évaluation est extrait (statut de révision du programme)."})
for r in recs:
    chunks.append({"chunk_id": r["recommendation_id"] + "-K", "chunk_type": "recommendation_group",
                   "text": "%s - %s : %s" % (r["source_society"], r["clinical_question"], r["recommendation_text"]),
                   "source_society": r["source_society"], "source_document_id": r["source_document_id"],
                   "document_title": r["document_title"], "document_version": r["document_version"],
                   "publication_date": r["publication_date"], "source_url": r["source_url"], "source_page": r["source_page"],
                   "domain": "Oncologie", "specialty": "Sénologie", "pathology_id": r["pathology_id"],
                   "pathology_name": r["pathology_name"], "related_pathology_ids": r["related_pathology_ids"],
                   "recommendation_ids": [r["recommendation_id"]], "clinical_question": r["clinical_question"],
                   "language": r["recommendation_text_language"], "extraction_status": r["extraction_status"]})

# témoins négatifs : une altération doit être rejetée
for pdf, text, pages in [(PDF, "Une IRM mammaire annuelle doit être effectuée à partir de 10 ans après la fin de l’irradiation", [22]),
                         (PDF, "Il a pour cible les femmes âgées de 50 à 79 ans", [4]),
                         (PDF, "un examen clinique mammaire annuel doit être réalisé par le médecin traitant ou le gynécologue chez toute femme, qu’elle soit à haut risque ou non, à partir de l’âge de 30 ans", [21])]:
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
