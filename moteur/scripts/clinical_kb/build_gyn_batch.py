"""Lot « gynécologie » (phase 2 de la refonte HawaeMD, 29/11/2026). Extraction document par document, à mesure des incréments.

Usage : python -P -E build_gyn_batch.py <batch_dir> <out_dir> [--dry]

Téléchargements autorisés et licences déclarées détenues par le porteur du projet le 29/11/2026 (voir README.txt, sha256.txt).
  - WHO-MEC-2025        OMS, critères de recevabilité contraceptive, 6e édition 2025 : catégories 1 à 4 (Box 3.1, section 3.2) et
                        tableau récapitulatif (section 5.12, 129 lignes, cellules lues par pdfplumber et PDFium : mec_2025_summary.py).
                        Interactions avec les antirétroviraux et PrEP non transcrites.
  - FIGO-AUB-2018       Munro, Critchley, Fraser, FIGO 2018 (manuscrit accepté) : SUA chronique et aigu, régularité normale,
                        PALM-COEIN, LSM/LO, types FIGO 0 à 8 des léiomyomes (légende de la figure 4). Tables 1 et 3 et figures non transcrites.
  - HAS-HPV-DEPISTAGE-2019  HAS, recommandation en santé publique de juillet 2019 (synthèse) : intervalles du dépistage de
                        routine (25-29 ans : deux cytologies à un an, puis 3 ans ; dès 30 ans : test HPV 3 ans après la dernière
                        cytologie normale, puis tous les 5 ans si négatif) et triage d'un test HPV positif. Rapport complet téléchargé,
                        non extrait.
  - ACR-ORADS-US-2020   Andreotti et al., O-RADS US Risk Stratification and Management System, Radiology 2020;294:168-185.
                        Extrait : les six catégories et leur risque de malignité (Risk Stratification Methodology, p. 2).
                        Les signes « < » et « ≥ » de la police sont perdus par les extracteurs (lus « , » et rien) : énoncé
                        vérifié sur le rendu de la page 2 le 29/11/2026. La figure 2 (conduite par catégorie) est une image :
                        non transcrite.
Écriture idempotente (upsert par source_document_id). Témoin négatif : énoncés altérés rejetés.
"""
import hashlib, json, os, re, subprocess, sys

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-29"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
PID_COL = "ON-01"  # Dépistage du cancer du col et vaccination HPV
LIC = "Licence détenue par le projet HawaeMD (porteur du projet, 29/11/2026)."


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def raw(pdf):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", os.path.join(batch, pdf), "-"], capture_output=True, text=True, encoding="utf-8").stdout


def sha(p):
    return hashlib.sha256(open(os.path.join(batch, p), "rb").read()).hexdigest()


recs, chunks, srcs, failed, neg, report = [], [], [], [], [], {}

# ─────────────────────────────── O-RADS US 2020 ───────────────────────────────
PDF = "andreotti_orads_2020.pdf"
NR = norm(raw(PDF))
d = dict(id="ACR-ORADS-US-2020", soc="ACR (comité O-RADS)", pid="GY-19", rel=["ON-06"],
         title="O-RADS US Risk Stratification and Management System: A Consensus Guideline from the ACR Ovarian-Adnexal Reporting and Data System Committee",
         ver="Radiology 2020;294(1):168-185, doi:10.1148/radiol.2019191150", date="2020-01", url=URLS[PDF])
ENONCE = ("Based on expert opinion, the O-RADS US working group defined six categories for risk classification. These include O-RADS 0, an incomplete "
          "evaluation; O-RADS 1, the physiologic category (normal premenopausal ovary); O-RADS 2, the almost certainly benign category (<1% risk of "
          "malignancy); O-RADS 3, lesions with low risk of malignancy (1% to <10%); O-RADS 4, lesions with intermediate risk of malignancy (10% to <50%); "
          "and O-RADS 5, lesions with high risk of malignancy (≥50%).")
ok = norm(ENONCE) in NR
if not ok:
    print("NON RETROUVÉ : O-RADS")
neg.append(norm(ENONCE.replace("10% to <50%", "10% to <40%")) not in NR)
CATS = [("0", "Évaluation incomplète", None), ("1", "Physiologique (ovaire préménopausique normal)", None), ("2", "Presque certainement bénin", "< 1 %"),
        ("3", "Risque faible", "1 % à < 10 %"), ("4", "Risque intermédiaire", "10 % à < 50 %"), ("5", "Risque élevé", "≥ 50 %")]
rid = "ACR-ORADS-US-2020-CAT"
recs.append({"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
             "specialty": "Gynécologie", "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
             "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": "Risk Stratification Methodology",
             "guideline_part": "Risk stratification", "clinical_question": "O-RADS US : catégories de risque et risque de malignité",
             "recommendation_text": ENONCE, "recommendation_text_language": "en", "statement_type": "consensus",
             "document_remark": "Catégories définies par avis d'experts ; risques issus des études IOTA phases 1 à 3. « < » et « ≥ » vérifiés sur le rendu de la page 2.",
             "evidence_level": None, "recommendation_grade": "Consensus d'experts (non gradé)", "version_tag": "2020", "source_url": d["url"],
             "source_page": "p. 2 (PDF)", "source_excerpt": " ".join(ENONCE.split()[:25]) + " ...",
             "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
             "verification_method": "Énoncé retrouvé dans pdftotext -raw (hors ponctuation) ; signes de comparaison relus sur le rendu de la page.",
             "licence_note": LIC})
chunks.append({"chunk_id": "ACR-ORADS-US-2020-T-CAT", "chunk_type": "classification_table", "text": "ACR O-RADS US (Andreotti 2020) - catégories de risque :\n"
               + "\n".join(f"- O-RADS {c} : {l}" + (f", risque de malignité {r}" if r else "") for c, l, r in CATS),
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 2 (PDF)", "domain": "Gynécologie", "specialty": "Gynécologie",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"], "recommendation_ids": [rid],
               "clinical_question": "O-RADS US : catégories de risque", "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Figure 2 (conduite par catégorie) et lexique des descripteurs", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Figure en image et descripteurs non transcrits ; seules les catégories et leur risque le sont.",
               "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 18, "language": "en",
             "status": "publié (2020) ; une version O-RADS US v2022 existe (non téléchargée)", "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC,
             "strength_convention": {"note": "Consensus d'experts, non gradé."}, "counts": {"records": 1, "not_verified": int(not ok)},
             "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── HAS 2019, dépistage du col par test HPV ───────────────────────────────
PDF = "has_hpv_2019_synthese.pdf"
NR = norm(raw(PDF))
d = dict(id="HAS-HPV-DEPISTAGE-2019", soc="HAS", pid=PID_COL, rel=["ON-02", "GY-23"],
         title="Évaluation de la recherche des papillomavirus humains (HPV) en dépistage primaire des lésions précancéreuses et cancéreuses du col de l’utérus et de la place du double immuno-marquage p16/Ki67 - Synthèse",
         ver="HAS, recommandation en santé publique, juillet 2019 (décision n° 2019.0143/DC/SEESP du 10 juillet 2019)", date="2019-07",
         url=URLS[PDF])
HAS_ENONCES = [
    ("C", "Contexte", "réalisation d’un examen cytologique chez les femmes asymptomatiques de 25 à 65 ans tous les 3 ans, après deux examens consécutifs normaux à un an d’intervalle"),
    ("1", "Femmes de 25 à 30 ans", "entre 25 et 30 ans, le dépistage du CCU reste fondé sur la réalisation de deux examens cytologiques à un an d’intervalle, puis 3 ans après si le résultat des deux premiers est normal"),
    ("2", "Femmes de 30 à 65 ans", "à partir de 30 ans, la HAS recommande que le test HPV remplace l’examen cytologique en dépistage primaire du CCU"),
    ("3", "Femmes de 30 à 65 ans", "le test HPV chez les femmes à partir de 30 ans, sera réalisé 3 ans après le dernier examen cytologique dont le résultat était normal"),
    ("4", "Femmes de 30 à 65 ans", "le rythme entre deux dépistages par test HPV est de 5 ans, dès lors que le résultat du test est négatif"),
    ("5", "Auto-prélèvement vaginal", "L’APV doit être proposé, à partir de 30 ans, aux femmes non dépistées ou insuffisamment dépistées"),
    ("6", "Triage d'un test HPV positif", "Après un test HPV positif, un examen cytologique réflexe doit être réalisé"),
    ("7", "Triage d'un test HPV positif", "si le résultat de la cytologie est ASC-US ou anomalies plus sévères, la femme doit être rappelée pour colposcopie"),
    ("8", "Triage d'un test HPV positif", "si le résultat de la cytologie est négatif, un test HPV est réalisé un an plus tard (voir algorithme). Si ce test HPV de triage, réalisé un an plus tard, est positif, une colposcopie doit être faite ; si ce test HPV de triage est négatif, un nouveau test de dépistage par test HPV doit être proposé 5 ans plus tard"),
    ("9", "Double immuno-marquage p16/Ki67", "l’utilisation du double immuno-marquage p16/Ki67 en dépistage primaire ou comme test de triage après un test HPV positif n’est pas recommandée"),
]
SCOPE = "Les recommandations formulées concernent les femmes éligibles au dépistage du cancer du col de l’utérus, immuno-compétentes, n’ayant pas eu d’hystérectomie totale et âgées de 25 à 65 ans"
ok_h = all(norm(t) in NR for _, _, t in HAS_ENONCES) and norm(SCOPE) in NR
for num, q, t in HAS_ENONCES:
    if norm(t) not in NR:
        print("NON RETROUVÉ :", t[:80])
    recs.append({"recommendation_id": f"HAS-HPV-DEPISTAGE-2019-R{num}", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                 "related_pathology_ids": d["rel"], "specialty": "Gynécologie", "source_society": d["soc"], "source_document_id": d["id"],
                 "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num,
                 "guideline_part": "Principales recommandations" if num != "C" else "Contexte (rappel du programme national, arrêté du 4 mai 2018)",
                 "clinical_question": q, "recommendation_text": t[0].upper() + t[1:] + ".", "recommendation_text_language": "fr",
                 "statement_type": "recommendation" if num != "C" else "context",
                 "document_remark": "Champ : " + SCOPE + ".", "evidence_level": None, "recommendation_grade": "Recommandation en santé publique (non gradée)",
                 "version_tag": "2019", "source_url": d["url"], "source_page": "p. 1-4", "source_excerpt": " ".join(t.split()[:25]) + (" ..." if len(t.split()) > 25 else ""),
                 "extraction_status": "VERIFIED" if norm(t) in NR else "PARTIALLY_VERIFIED",
                 "verification_method": "Énoncé copié du PDF officiel et retrouvé dans l'extraction indépendante pdftotext -raw.", "licence_note": LIC})
neg.append(norm(HAS_ENONCES[4][2].replace("5 ans", "3 ans")) not in NR)
failed.append({"source_document_id": d["id"], "element": "Rapport complet (argumentaire, 3,5 Mo, téléchargé)", "source_page": None, "status": "PARTIALLY_VERIFIED",
               "reason": "Seule la synthèse est extraite ; le rapport est conservé dans le lot.", "source_url": URLS.get("has_hpv_2019_rapport.pdf", d["url"])})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 4, "language": "fr", "status": "en vigueur (juillet 2019)",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC, "strength_convention": {"note": "Recommandation en santé publique, non gradée."},
             "counts": {"records": len(HAS_ENONCES), "not_verified": int(not ok_h)}, "extraction_status": "VERIFIED" if ok_h else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── FIGO 2018, saignements utérins anormaux (Munro) ───────────────────────────────
PDF = "munro_figo_aub_2018.pdf"
BOILER = ("This article is protected by copyright. All rights reserved.", "Accepted Article")
_t = raw(PDF)
for b in BOILER:
    _t = _t.replace(b, " ")
NR = norm(_t)
d = dict(id="FIGO-AUB-2018", soc="FIGO (Menstrual Disorders Committee)", pid="GY-01", rel=["GY-11", "GY-12", "GY-13", "GY-35"],
         title="The two FIGO systems for normal and abnormal uterine bleeding symptoms and classification of causes of abnormal uterine bleeding in the reproductive years: 2018 revisions",
         ver="Munro MG, Critchley HOD, Fraser IS. Int J Gynaecol Obstet 2018;143(3):393-408, doi:10.1002/ijgo.12666 (manuscrit accepté, Edinburgh Research Explorer)",
         date="2018-10", url=URLS[PDF])
FIGO_ENONCES = [
    ("CHRONIQUE", "Section 2", "Définition du SUA chronique et aigu",
     "Chronic nongestational AUB in the reproductive years is defined as bleeding from the uterine corpus that is abnormal in duration, volume, frequency, and/or regularity, and has been present for the majority of the preceding 6 months. Acute AUB, on the other hand, is defined as an episode of heavy bleeding that, in the opinion of the clinician, is of sufficient quantity to require immediate intervention to minimize or prevent further blood loss."),
    ("REGULARITE", "Section 3 (System 1)", "Régularité normale du cycle selon l'âge",
     "the definition of irregularity has been changed from one where the shortest to longest variation is up to 20 days, to variation of 7–9 days, depending upon age (18–25 years ≤9 days; 26–41 years ≤7 days; 42–45 years ≤9 days)"),
    ("OVULATION", "Section 5", "Statut ovulatoire",
     "Predictable cyclic menses every 24–38 days are usually (but not always) associated with ovulation whereas bleeding associated with ovulatory disorders is typically irregular in timing and flow, and often interspersed with episodes of amenorrhea."),
    ("PALM-COEIN", "Section 4 (System 2)", "Classification des causes (PALM-COEIN)",
     "There remain the nine main categories, arranged according to the acronym PALM-COEIN (pronounced “palm-koin”): Polyp; Adenomyosis; Leiomyoma; Malignancy and hyperplasia; Coagulopathy; Ovulatory dysfunction; Endometrial disorders; Iatrogenic; and Not otherwise classified."),
    ("STRUCTURE", "Figure 2 (légende)", "Causes structurelles et non structurelles ; LSM et LO",
     "The basic system comprises four categories that are defined by visually objective structural criteria (PALM: Polyp; Adenomyosis; Leiomyoma; and Malignancy and hyperplasia), four that are unrelated to structural anomalies (COEI: coagulopathy; Ovulatory dysfunction; Endometrial disorders; Iatrogenic causes), and one reserved for entities categorized as “Not otherwise classified”. The leiomyoma category (L) is subdivided into patients with at least one submucous myoma (LSM) and those with myomas that do not impact the endometrial cavity (Lo)."),
    ("MYOME-TYPES", "Figure 4 (légende)", "Sous-classification FIGO des léiomyomes (types 0 à 8)",
     "Intracavitary lesions are attached to the endometrium by a narrow stalk (≤10% or the mean of three diameters of the leiomyoma) and are classified as Type 0, whereas Types 1 and 2 require a portion of the lesion to be intramural—with Type 1 being less than 50% of the mean diameter and Type 2 at least 50%. Type 3 lesions are totally intramural but also abut the endometrium. Type 3 are formally distinguished from Type 2 with hysteroscopy using the lowest possible intrauterine pressure necessary to allow visualization. Type 4 lesions are intramural leiomyomas that are entirely within the myometrium, with no extension to the endometrial surface or to the serosa. Subserous (Types 5, 6, and 7) leiomyomas represent the mirror image of the submucous leiomyomas—with Type 5 being at least 50% intramural, Type 6 being less than 50% intramural, and Type 7 being attached to the serosa by a stalk that is also ≤10% or the mean of three diameters of the leiomyoma. Classification of lesions that are transmural are categorized by their relationship to both the endometrial and the serosal surfaces. The endometrial relationship is noted first, with the serosal relationship second (e.g. Type 2–5). An additional category, Type 8, is reserved for leiomyomas that do not relate to the myometrium at all, and would include cervical lesions (demonstrated), those that exist in the round or broad ligaments without direct attachment to the uterus, and other so-called “parasitic” lesions."),
    ("MYOME-TYPE3", "Section 4", "Type 3 et contact endométrial",
     "The only subtle difference is for Type 3 myomas, where contact with the endometrium is a feature shared by other submucous leiomyomas (Types 0, 1, and 2), whereas intramural location, without focal distortion of the endometrial cavity, is a characteristic of Types 4 and higher."),
    ("MYOME-DONNEES", "Section 4", "Jeu minimal de données pour décrire les léiomyomes",
     "A minimal data set for describing leiomyomas should include an estimate of total uterine volume based on imaging (transabdominal or transvaginal ultrasonography or MRI), as well as an estimate of the number of leiomyomas (1, 2, 3, 4, or greater than 4)."),
    ("AUB-M", "Section 4", "Lésions malignes et prémalignes (AUB-M)",
     "Women with AUB and associated malignant or premalignant lesions of the uterus (e.g. endometrial carcinoma, leiomyosarcoma, and atypical endometrial hyperplasia sometimes, referred to as endometrial intraepithelial neoplasia or EIN [34, 35]), are categorized as having AUB-M."),
]
ok_f = all(norm(t) in NR for *_, t in FIGO_ENONCES)
for code, part, q, t in FIGO_ENONCES:
    if norm(t) not in NR:
        print("NON RETROUVÉ :", code, t[:80])
    recs.append({"recommendation_id": f"FIGO-AUB-2018-{code}", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                 "related_pathology_ids": d["rel"], "specialty": "Gynécologie", "source_society": d["soc"], "source_document_id": d["id"],
                 "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": code,
                 "guideline_part": part, "clinical_question": q, "recommendation_text": t, "recommendation_text_language": "en",
                 "statement_type": "classification", "document_remark": "Systèmes de classification FIGO (consensus international), non gradés.",
                 "evidence_level": None, "recommendation_grade": "Classification de consensus (non gradée)", "version_tag": "2018",
                 "source_url": d["url"], "source_page": part, "source_excerpt": " ".join(t.split()[:25]) + (" ..." if len(t.split()) > 25 else ""),
                 "extraction_status": "VERIFIED" if norm(t) in NR else "PARTIALLY_VERIFIED",
                 "verification_method": "Énoncé retrouvé dans pdftotext -raw (hors ponctuation et mentions de bas de page du manuscrit).",
                 "licence_note": LIC})
neg.append(norm(FIGO_ENONCES[5][3].replace("Type 2 at least 50%", "Type 2 at least 30%")) not in NR)
neg.append(norm(FIGO_ENONCES[1][3].replace("26–41 years ≤7", "26–41 years ≤5")) not in NR)
MYOMES = [("0", "Intracavitaire pédiculé (pédicule ≤ 10 % du diamètre moyen)"), ("1", "Sous-muqueux, partie intramurale < 50 %"),
          ("2", "Sous-muqueux, partie intramurale ≥ 50 %"), ("3", "Intramural au contact de l'endomètre"),
          ("4", "Intramural strict (ni endomètre ni séreuse)"), ("5", "Sous-séreux, ≥ 50 % intramural"), ("6", "Sous-séreux, < 50 % intramural"),
          ("7", "Sous-séreux pédiculé (pédicule ≤ 10 % du diamètre moyen)"), ("8", "Autre (cervical, ligament rond ou large, « parasite »)")]
chunks.append({"chunk_id": "FIGO-AUB-2018-T-PALM-COEIN", "chunk_type": "classification_table",
               "text": "FIGO 2018 (Munro) - PALM-COEIN, causes de SUA en période d'activité génitale :\n"
                       "- Structurelles (PALM) : AUB-P polype ; AUB-A adénomyose ; AUB-L léiomyome (LSM : au moins un myome sous-muqueux ; LO : autres) ; AUB-M malignité et hyperplasie\n"
                       "- Non structurelles (COEI) : AUB-C coagulopathie ; AUB-O dysfonction ovulatoire ; AUB-E endométriale ; AUB-I iatrogène\n"
                       "- AUB-N : non classé ailleurs\n"
                       "Sous-classification FIGO des léiomyomes :\n" + "\n".join(f"- Type {c} : {l}" for c, l in MYOMES)
                       + "\n- Transmural : relation endométriale puis séreuse (ex. type 2-5)",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "Figures 2 et 4 (légendes)", "domain": "Gynécologie",
               "specialty": "Gynécologie", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": ["FIGO-AUB-2018-PALM-COEIN", "FIGO-AUB-2018-STRUCTURE", "FIGO-AUB-2018-MYOME-TYPES"],
               "clinical_question": "Classification PALM-COEIN et types FIGO des myomes", "language": "fr",
               "extraction_status": "VERIFIED" if ok_f else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Figure 1 (bornes de fréquence du System 1), figures 5 à 7 (matrice et algorithmes), Table 1 (durée normale des règles : colonnes mélangées par l'extraction), Table 3 (dépistage des coagulopathies)",
               "source_page": None, "status": "PARTIALLY_VERIFIED", "reason": "Figures en image et tableau non transcrits ; manuscrit accepté (la version éditeur peut différer en mise en page).",
               "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 48, "language": "en", "status": "publié (2018), en vigueur",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC, "strength_convention": {"note": "Classification de consensus FIGO, non gradée."},
             "counts": {"records": len(FIGO_ENONCES), "not_verified": int(not ok_f)}, "extraction_status": "VERIFIED" if ok_f else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── OMS MEC 2025 (6e édition), tableau récapitulatif ───────────────────────────────
import runpy  # noqa: E402

PDF = "who_mec_2025.pdf"
MEC = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mec_2025_summary.py"))
lect = MEC["Lecteurs"](os.path.join(batch, PDF))
anom, ok_rows = MEC["verifier"](lect)
orph = MEC["exhaustivite"](lect)
for a in anom:
    print("MEC CELLULE NON CONFIRMÉE :", a)
for o in orph:
    print("MEC VALEUR HORS LIGNE :", o)
# Témoin négatif : une cellule altérée doit être rejetée par la vérification.
_alt = [list(r) for r in MEC["ROWS"] if r[0] == "tabac_35p_15p"]
_alt[0][7] = ["3"] + _alt[0][7][1:]
neg.append(bool(MEC["verifier"](lect, [tuple(_alt[0])])[0]))
NR = norm(raw(PDF))
d = dict(id="WHO-MEC-2025", soc="OMS", pid="GY-25", rel=["GY-26", "GY-27"],
         title="Medical eligibility criteria for contraceptive use, sixth edition",
         ver="OMS, 6e édition, 2025 (ISBN 978-92-4-011558-3, version électronique)", date="2025", url=URLS[PDF])
MEC_ENONCES = [
    ("CAT1", "Box 3.1", "Catégorie MEC 1", "Category 1 A condition for which there is no restriction for the use of the contraceptive method."),
    ("CAT2", "Box 3.1", "Catégorie MEC 2", "Category 2 A condition where the advantages of using the contraceptive method generally outweigh the theoretical or proven risks."),
    ("CAT3", "Box 3.1", "Catégorie MEC 3", "Category 3 A condition where the theoretical or proven risks usually outweigh the advantages of using the contraceptive method."),
    ("CAT4", "Box 3.1", "Catégorie MEC 4", "Category 4 A condition which represents an unacceptable health risk if the contraceptive method is used."),
    ("PRATIQUE", "Section 3.2", "Utiliser les catégories en pratique",
     "Categories 1 and 4 are self-explanatory. Classification of a method/condition as Category 2 indicates the method can generally be used, but careful follow-up may be required. However, provision of a method to a woman with a condition classified as Category 3 requires careful clinical judgement and access to clinical services; for such a woman, the severity of the condition and the availability, practicality and acceptability of alternative methods should be considered. As a rule of thumb, when a method/ condition is classified as Category 3, use of that method is not usually recommended unless other more appropriate methods are not available or acceptable. If the method is provided, careful follow-up will be required."),
    ("NOTE-IC", "Section 5.12, note b", "Initiation et poursuite",
     "In the table columns for each type of contraceptive method, if I or C is not specified, then the MEC Category applies to both I and C."),
    ("NOTE-A", "Section 5.12, note a", "Renvoi « a »",
     "Please consult the relevant table for each contraceptive method in section 5 for a clarification to this classification."),
]
ok_m = all(norm(t) in NR for *_, t in MEC_ENONCES)
neg.append(norm(MEC_ENONCES[2][3].replace("usually outweigh", "always outweigh")) not in NR)
for code, part, q, t in MEC_ENONCES:
    if norm(t) not in NR:
        print("NON RETROUVÉ :", code)
    recs.append({"recommendation_id": f"WHO-MEC-2025-{code}", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                 "related_pathology_ids": d["rel"], "specialty": "Gynécologie", "source_society": d["soc"], "source_document_id": d["id"],
                 "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": code,
                 "guideline_part": part, "clinical_question": q, "recommendation_text": t, "recommendation_text_language": "en",
                 "statement_type": "definition", "document_remark": "Définition des catégories MEC (OMS 2025).", "evidence_level": None,
                 "recommendation_grade": "Critères de recevabilité OMS (catégories 1 à 4)", "version_tag": "2025", "source_url": d["url"],
                 "source_page": part, "source_excerpt": " ".join(t.split()[:25]) + (" ..." if len(t.split()) > 25 else ""),
                 "extraction_status": "VERIFIED" if norm(t) in NR else "PARTIALLY_VERIFIED",
                 "verification_method": "Énoncé retrouvé dans pdftotext -raw (hors ponctuation).", "licence_note": LIC})
ok_tab = not anom and not orph
for row in MEC["ROWS"]:
    code, page, y, g_en, l_en, g_fr, l_fr, cells, parent = row
    t = MEC["texte_ligne"](row)
    recs.append({"recommendation_id": f"WHO-MEC-2025-SUMM-{code}", "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"],
                 "related_pathology_ids": d["rel"], "specialty": "Gynécologie", "source_society": d["soc"], "source_document_id": d["id"],
                 "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": f"SUMM {code}",
                 "guideline_part": "5.12 Summary table (SUMM)", "clinical_question": f"Recevabilité contraceptive : {g_fr}, {l_fr}",
                 "recommendation_text": t, "recommendation_text_language": "en", "statement_type": "eligibility_table",
                 "document_remark": (f"Sous-ligne de « {parent} » : les colonnes vides reprennent la ligne parente. " if parent else "")
                 + "Cellules lues à l'identique par pdfplumber et PDFium dans le rectangle de chaque cellule ; I = initiation, C = poursuite ; « a » renvoie à la table de la méthode (section 5).",
                 "evidence_level": None, "recommendation_grade": "Critères de recevabilité OMS (catégories 1 à 4)", "version_tag": "2025",
                 "source_url": d["url"], "source_page": f"p. {page} (PDF)", "source_excerpt": t[:200],
                 "extraction_status": "VERIFIED" if ok_rows.get(code) and not orph else "PARTIALLY_VERIFIED",
                 "verification_method": "Double lecture par coordonnées (pdfplumber/pdfminer et PDFium), contrôle d'exhaustivité du tableau, témoin négatif.",
                 "licence_note": LIC})
chunks.append({"chunk_id": "WHO-MEC-2025-T-CATEGORIES", "chunk_type": "classification_table",
               "text": "OMS MEC 2025 - catégories de recevabilité :\n- 1 : aucune restriction\n- 2 : avantages généralement supérieurs aux risques\n"
                       "- 3 : risques généralement supérieurs aux avantages (méthode habituellement non recommandée sauf absence d'alternative acceptable)\n"
                       "- 4 : risque inacceptable\nI = initiation, C = poursuite.",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "Box 3.1, section 3.2", "domain": "Gynécologie", "specialty": "Gynécologie",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": [f"WHO-MEC-2025-CAT{i}" for i in range(1, 5)] + ["WHO-MEC-2025-PRATIQUE"],
               "clinical_question": "Catégories MEC de l'OMS", "language": "fr", "extraction_status": "VERIFIED" if ok_m else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Tableau récapitulatif : interactions avec les antirétroviraux (TAR) et prophylaxie pré-exposition (PrEP) ; tables détaillées par méthode (section 5) ; méthodes hors tableau récapitulatif (CU, DIU d'urgence, anneau à la progestérone, barrières, MAMA, stérilisation)",
               "source_page": None, "status": "PARTIALLY_VERIFIED", "reason": "Hors du périmètre de l'incrément (pratique gynécologique courante) ; non transcrits.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 218, "language": "en", "status": "en vigueur (6e édition, 2025)",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC, "strength_convention": {"note": "Catégories de recevabilité 1 à 4 (OMS)."},
             "counts": {"records": len(MEC_ENONCES) + len(MEC["ROWS"]), "not_verified": int(not ok_m) + sum(1 for v in ok_rows.values() if not v) + len(orph)},
             "extraction_status": "VERIFIED" if ok_m and ok_tab else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

print(json.dumps(report, ensure_ascii=False))
print("témoins négatifs rejetés :", all(neg), neg)
if DRY:
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs}


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids] if os.path.exists(path) else []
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
