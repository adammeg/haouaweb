"""Lot « biologie de la grossesse » (29/11/2026, phase 1B, § 6.4 du cahier des charges HawaeMD).

Usage : python -P -E build_bio_grossesse_batch.py <batch_dir> <out_dir> [--dry]

Téléchargements autorisés par le porteur du projet le 29/11/2026 ; licences déclarées détenues (voir urls.txt, sha256.txt).
  - HAS-SUIVI-GROSSESSE-2016   HAS, Suivi et orientation des femmes enceintes en fonction des situations à risque identifiées,
                               recommandations, mise à jour mai 2016 : encadrés 4, 6, 8 et 10 (examens à prescrire ou à proposer
                               selon la consultation). Encadré 8 (tableau à croix) : croix lues sur le rendu de la page 23 et
                               contrôlées par la géométrie (une rangée de croix par ligne, dans l'ordre des lignes).
  - ANAES-SGB-2001             ANAES, Prévention anténatale du risque infectieux bactérien néonatal précoce, septembre 2001,
                               section V (dépistage du streptocoque B).
  - CNGOF-SFD-DG-2010          CNGOF / SFD, RPC Le diabète gestationnel, 2010 : facteurs de risque, calendrier et critères du
                               dépistage. Le signe « ≥ » est imprimé dans une police Symbol (lu « ! » par les extracteurs) :
                               vérifié sur le rendu de la page 8.
  - CNGOF-ANTI-RH1-2024        CNGOF, Prévention de l'allo-immunisation anti-RH1 au premier trimestre, GOFS 2024;52:446-453 :
                               R1 à R3 (texte reconstitué avec les accents par pdf_text_gofs.py).
Chaque énoncé est copié du PDF et retrouvé dans une extraction indépendante (pdftotext -raw). Témoins négatifs : énoncés
altérés rejetés. Écriture idempotente (upsert par source_document_id).
"""
import hashlib, json, os, re, subprocess, sys, unicodedata
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-29"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = "Licence détenue par le projet HawaeMD (porteur du projet, 29/11/2026)."


def norm(s):
    s = unicodedata.normalize("NFKD", s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("œ", "oe"))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def raw(pdf):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", os.path.join(batch, pdf), "-"], capture_output=True, text=True, encoding="utf-8").stdout


def sha(p):
    return hashlib.sha256(open(os.path.join(batch, p), "rb").read()).hexdigest()


NULLS = ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
         "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
         "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
         "summary_of_findings_ref", "divergences")


def mkrec(d, rid, num, q, text, ok, page, grade=None, remark=None, pid=None, method=None):
    pid = pid or d["pid"]
    return {"recommendation_id": rid, "pathology_id": pid, "pathology_name": PATH[pid]["title"], "related_pathology_ids": d["rel"],
            "specialty": "Obstétrique", "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
            "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": d.get("part"),
            "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "fr", "statement_type": d["stype"],
            "document_remark": remark, **{f: None for f in NULLS}, "evidence_level": None, "recommendation_grade": grade,
            "version_tag": d["date"][:4], "source_url": d["url"], "source_page": page,
            "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED",
            "verification_method": method or ("Énoncé copié du PDF officiel et retrouvé à l'identique (hors ponctuation et mise en page) "
                                              "dans l'extraction indépendante pdftotext -raw." if ok else "Énoncé non retrouvé : à relire."),
            "licence_note": LIC}


def mkchunk(d, cid, ctype, q, text, page, ok, rec_ids=(), extra=None, pid=None):
    pid = pid or d["pid"]
    c = {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
         "document_version": d["ver"], "publication_date": d["date"], "source_url": d["url"], "source_page": page, "domain": "Obstétrique",
         "specialty": "Obstétrique", "pathology_id": pid, "pathology_name": PATH[pid]["title"], "related_pathology_ids": d["rel"],
         "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}
    c.update(extra or {})
    return c


recs, chunks, srcs, failed, neg, report = [], [], [], [], [], {}


def check(items, NR):
    bad = [t for t in items if norm(t) not in NR]
    for t in bad:
        print("NON RETROUVÉ :", t[:90])
    return not bad


def source(d, pdf, pages, n, status, extra=None):
    s = {"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
         "publication_date": d["date"], "source_url": d["url"], "access_date": ACCESS, "sha256": sha(pdf), "pages_total": pages, "language": "fr",
         "status": status, "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC,
         "strength_convention": {"note": d["conv"]}, "counts": n,
         "extraction_status": "VERIFIED" if n.get("not_verified", 0) == 0 else "PARTIALLY_VERIFIED"}
    s.update(extra or {})
    srcs.append(s)
    report[d["id"]] = n


# ─────────────────────────────── HAS 2016 ───────────────────────────────
PDF = "has_suivi_femmes_enceintes.pdf"
NR = norm(raw(PDF))
d = dict(id="HAS-SUIVI-GROSSESSE-2016", soc="HAS", pid="OB-02", rel=["OB-56", "OB-41", "OB-42", "OB-47", "OB-31", "OB-28"],
         title="Suivi et orientation des femmes enceintes en fonction des situations à risque identifiées - Recommandations professionnelles",
         ver="HAS, recommandations professionnelles de mai 2007, mise à jour mai 2016", date="2016-05", url=URLS["has_suivi_femmes_enceintes.pdf"],
         stype="recommendation", part="4. Suivi de la grossesse (examens par consultation)",
         conv="Les encadrés d'examens ne portent pas de grade ; l'encadré 8 est imprimé « accord professionnel ».")
BOX = {
    "E4": ("Encadré 4. Examen à prescrire lors de la 1re consultation de suivi de grossesse", "p. 17 (PDF p. 19)", [
        ("Examens à prescrire obligatoirement", ["Glycosurie et protéinurie", "Toxoplasmose et rubéole", "Syphilis",
                                                  "Groupe sanguin (ABO, phénotypes rhésus complet et Kell)",
                                                  "Recherche d’agglutinines irrégulières, à l’exclusion des anticorps dirigés contre les antigènes A et B",
                                                  "Recherche de l’antigène HBs"]),
        ("Examens à proposer systématiquement", ["Échographie (entre 11 et 13 SA et 6 jours)",
                                                  "Sérologie VIH 1 et 2 ; information sur les risques de contamination materno-fœtale par le VIH"]),
        ("Examens à prescrire éventuellement", ["Examen cytobactériologique des urines (ECBU)", "Dépistage d’une anémie (hémogramme) en cas de facteurs de risque",
                                                 "Frottis cervical de dépistage des dysplasies cervicales s’il date de plus de 2 à 3 ans"]),
    ], ["(a) En l’absence de documents écrits permettant de considérer l’immunité comme acquise (décret n° 92-143 du 14 février 1992).",
        "(b) Si la patiente ne possède pas de carte de groupe sanguin complète (2 déterminations sont nécessaires).",
        "(c) Si la recherche est positive, l’identification et le titrage des anticorps sont obligatoires.",
        "(e) Ration alimentaire insuffisante (< 2 000 kcal/j) peu variée et excluant des aliments d'origine animale"]),
    "E6": ("Encadré 6. Examens à prescrire au cours de la 2e consultation de grossesse", "p. 19 (PDF p. 21)", [
        ("Systématiquement", ["Glycosurie et protéinurie", "Sérologie de la toxoplasmose en cas de négativité du résultat précédent",
                              "Sérologie de la rubéole en cas de négativité du résultat précédent (jusqu’à 18 SA)"]),
    ], []),
    "E10": ("Encadré 10. Examens à prescrire ou à proposer au cours de la consultation du 9e mois de grossesse", "p. 23 (PDF p. 25)", [
        ("Obligatoirement", ["Sérologie de la toxoplasmose en cas de négativité du résultat à la consultation précédente", "Glycosurie et protéinurie"]),
        ("Éventuellement", ["Examen cytobactériologique des urines (ECBU) en cas d’antécédents ou de diabète."]),
    ], []),
}
for key, (title, page, groups, notes) in BOX.items():
    items = [t for _, its in groups for t in its] + notes
    ok = check(items + [title], NR)
    ids = []
    for gi, (g, its) in enumerate(groups, 1):
        rid = f"HAS-SUIVI-GROSSESSE-2016-{key}-{gi}"
        ids.append(rid)
        recs.append(mkrec(d, rid, f"{key}.{gi}", f"{title} - {g}", f"{g} : " + " ; ".join(its), ok, page))
    chunks.append(mkchunk(d, f"HAS-SUIVI-GROSSESSE-2016-{key}", "exam_box", title,
                          f"HAS 2016 - {title}.\n" + "\n".join(f"{g} : " + " ; ".join(its) for g, its in groups) + ("\n" + "\n".join(notes) if notes else ""),
                          page, ok, ids))

# Encadré 8 : tableau à croix (mois de grossesse 4 à 8 = consultations 3 à 7)
MOIS = ["4e mois", "5e mois", "6e mois", "7e mois", "8e mois"]
E8 = [  # (groupe, intitulé, colonnes cochées (index dans MOIS), note de la croix)
    ("Examens à prescrire obligatoirement", "Glycosurie et protéinurie", [0, 1, 2, 3, 4], ""),
    ("Examens à prescrire obligatoirement", "2e détermination (si non faite avant) du groupe sanguin", [4], ""),
    ("Examens à prescrire obligatoirement", "RAI : si Rhésus D négatif à toutes les femmes, et si Rhésus D positif, aux femmes avec un passé transfusionnel", [2, 4],
     "6e mois (b) : Recommandations « Prévention de l’allo-immunisation Rhésus D fœto-maternelle », CNGOF 2005 ; 8e mois (c) : sauf si une injection anti-D a été pratiquée à 28 SA"),
    ("Examens à prescrire obligatoirement", "Sérologie de la toxoplasmose en cas de négativité du résultat précédent", [0, 1, 2, 3, 4], ""),
    ("Examens à prescrire obligatoirement", "Hémogramme", [2], ""),
    ("Examens à proposer systématiquement", "2e échographie (entre 20 et 25 SA)", [1], ""),
    ("Examens à proposer systématiquement", "3e échographie (entre 30 et 35 SA)", [3], ""),
    ("Examens à proposer systématiquement", "Prélèvement vaginal avec recherche de streptocoque B (entre 35 et 38 SA)", [4], ""),
    ("Examens à proposer systématiquement", "Dépistage d’infections urinaires asymptomatiques à la bandelette urinaire", [0, 1, 2, 3, 4], ""),
    ("Examens à proposer éventuellement", "ECBU en cas d’antécédents d’infections urinaires, de diabète ou de bandelette urinaire positive", [0, 1, 2, 3, 4], ""),
]
with pdfplumber.open(os.path.join(batch, PDF)) as pdf:
    words = pdf.pages[22].extract_words()
cols = sorted(w["x0"] for w in words if w["text"] == "mois" and w["top"] < 180)  # en-têtes « 4e mois » … « 8e mois »
marks = sorted((w["top"], w["x0"], w["text"]) for w in words if w["text"] in ("X", "-") and 180 < w["top"] < 500 and w["x0"] > 240)
clusters = []
for top, x, t in marks:  # une rangée = croix et tirets à moins de 6 pt les uns des autres
    if not clusters or top - clusters[-1][0][0] > 6:
        clusters.append([])
    clusters[-1].append((top, x, t))
grid = [sorted(min(range(5), key=lambda k: abs(cols[k] - x)) for _, x, t in c if t == "X") for c in clusters]
ok_geo = grid == [r[2] for r in E8]
if not ok_geo:
    print("GRILLE :", grid)
ok_e8 = ok_geo and check([r[1] for r in E8] + ["Encadré 8. Examens à prescrire ou à proposer au cours des consultations prénatales intermédiaires (accord professionnel)",
                                                 "Sauf si une injection anti-D a été pratiquée à 28 SA."], NR)
neg.append([r[2] if k != 4 else [1] for k, r in enumerate(E8)] != grid)  # hémogramme déplacé au 5e mois : rejeté
ids = []
for i, (g, lab, idx, note) in enumerate(E8, 1):
    rid = f"HAS-SUIVI-GROSSESSE-2016-E8-{i:02d}"
    ids.append(rid)
    txt = f"{g} : {lab} - " + ", ".join(MOIS[j] for j in idx) + (f" ({note})" if note else "")
    recs.append(mkrec(d, rid, f"E8.{i}", "Encadré 8. Examens des consultations prénatales intermédiaires (4e au 8e mois)", txt, ok_e8,
                      "p. 21 (PDF p. 23)", grade="Accord professionnel",
                      method="Intitulé retrouvé dans pdftotext -raw ; croix lues sur le rendu de la page 23 et contrôlées par la géométrie (rangée de croix alignée sur la ligne)."))
chunks.append(mkchunk(d, "HAS-SUIVI-GROSSESSE-2016-E8", "exam_table",
                      "Encadré 8. Examens à prescrire ou à proposer au cours des consultations prénatales intermédiaires (accord professionnel)",
                      "HAS 2016 - Encadré 8 (accord professionnel). Consultations 3 à 7 = 4e à 8e mois de grossesse.\n"
                      + "\n".join(f"- [{g}] {lab} : " + ", ".join(MOIS[j] for j in idx) + (f" ({note})" if note else "") for g, lab, idx, note in E8)
                      + "\n(a) Si la recherche est positive, l’identification et le titrage des anticorps sont obligatoires.",
                      "p. 21 (PDF p. 23)", ok_e8, ids, {"table_title": "Encadré 8", "table_rows_total": len(E8)}))
CONS1 = "Il est recommandé que la première consultation prénatale ait lieu avant 10 SA."
ok = check([CONS1], NR)
recs.append(mkrec(d, "HAS-SUIVI-GROSSESSE-2016-R4", "4", "Calendrier des consultations prénatales", CONS1, ok, "p. 12 (PDF p. 14)"))
neg.append(norm(CONS1.replace("10 SA", "12 SA")) not in NR)
failed.append({"source_document_id": d["id"], "element": "Tableau 1 (situations à risque : suivi A, A1, A2, B) et texte d'orientation", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Seuls les encadrés d'examens (4, 6, 8, 10) et la date de la 1re consultation sont extraits pour le calendrier biologique.",
               "source_url": d["url"]})
nv = sum(r["extraction_status"] != "VERIFIED" for r in recs if r["source_document_id"] == d["id"])
source(d, PDF, None, {"records": sum(r["source_document_id"] == d["id"] for r in recs), "not_verified": nv}, "en vigueur (mise à jour mai 2016)",
       {"qc_notes": "Encadré 8 vérifié sur le rendu de la page ; le texte linéaire décale les croix d'une ligne."})

# ─────────────────────────────── ANAES 2001, streptocoque B ───────────────────────────────
PDF = "anaes_sgb_2001_rec.pdf"
NR = norm(raw(PDF))
d = dict(id="ANAES-SGB-2001", soc="ANAES (HAS)", pid="OB-47", rel=["OB-02"], title="Prévention anténatale du risque infectieux bactérien néonatal précoce - Recommandations",
         ver="ANAES, septembre 2001 (publié par la HAS)", date="2001-09", url=URLS["anaes_sgb_2001_rec.pdf"], stype="recommendation",
         part="V. Recherche systématique du portage du streptocoque du groupe B",
         conv="Grades ANAES A, B, C ; l'énoncé principal n'est pas gradé, ses justifications le sont (grades imprimés).")
SGB = ("Le dépistage systématique du portage de Streptococcus agalactiae ou streptocoque du groupe B (SGB) (prescrit comme tel) est recommandé "
       "en fin de grossesse, idéalement entre 34 et 38 semaines d’aménorrhée (SA)")
SGB_TEST = ("Le prélèvement est réalisé à l'écouvillon sur l'ensemble de la cavité vaginale incluant absolument le balayage des parois de la moitié "
            "inférieure du vagin jusqu'au vestibule et la vulve (grade B).")
ok = check([SGB, SGB_TEST], NR)
recs.append(mkrec(d, "ANAES-SGB-2001-V1", "V", "Recherche systématique du portage du streptocoque B : quand et comment ?", SGB + ".", ok, "p. 6",
                  remark="Justifications gradées dans le document : prévalence (A), efficacité de l'antibioprophylaxie guidée par le dépistage (A), coût (C), test (B)."))
recs.append(mkrec(d, "ANAES-SGB-2001-V2", "V", "Modalités du prélèvement", SGB_TEST, ok, "p. 6", grade="B"))
neg.append(norm(SGB.replace("34 et 38", "32 et 36")) not in NR)
failed.append({"source_document_id": d["id"], "element": "Sections I à IV et VI (infections cervico-vaginales, rupture des membranes, antibioprophylaxie)", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Seule la section V (dépistage du SGB) est extraite.", "source_url": d["url"]})
source(d, PDF, None, {"records": 2, "not_verified": int(not ok)}, "publié (2001) ; divergence de fenêtre avec HAS 2016 (35-38 SA)")

# ─────────────────────────────── CNGOF-SFD 2010, diabète gestationnel ───────────────────────────────
PDF = "cngof_sfd_diabete_2010.pdf"
NR = norm(raw(PDF))
d = dict(id="CNGOF-SFD-DG-2010", soc="CNGOF / SFD", pid="OB-21", rel=["OB-02"], title="Recommandations pour la pratique clinique - Le diabète gestationnel",
         ver="CNGOF et Société francophone du diabète, Mises à jour en gynécologie et obstétrique, 10 décembre 2010", date="2010-12",
         url=URLS["cngof_sfd_diabete_2010.pdf"], stype="recommendation", part="4 à 7 : dépistage et diagnostic",
         conv="Grades A, B, C et accord professionnel tels qu'imprimés.")
DG = [
    ("4", "Indications du dépistage", "Nous recommandons le dépistage du DG en présence d’au moins un des critères suivants : âge maternel ≥ 35 ans, IMC ≥ 25 kg/m2, "
     "antécédents de diabète chez les apparentés au 1er degré, antécédents personnels de DG ou d’enfant macrosome", "A"),
    ("4", "Indications du dépistage", "En l’absence de ces facteurs de risque, le bénéfice et le rapport coût-efficacité du dépistage restent à évaluer. "
     "Il n’y a donc pas d’arguments suffisants pour recommander un dépistage systématique", "Accord professionnel"),
    ("5", "Quand dépister ?", "Chez les patientes non diagnostiquées préalablement, le dépistage du DG par une hyperglycémie provoquée par voie orale est recommandé "
     "entre 24 et 28 SA, date à laquelle la tolérance au glucose se détériore au cours de la grossesse", "B"),
    ("5", "Quand dépister ?", "Chez les femmes ayant des facteurs de risque qui n’ont pas eu de dépistage du DG, celui-ci peut être fait au 3e trimestre, "
     "au minimum par une glycémie à jeun.", None),
    ("6", "Méthodes de dépistage", "Au premier trimestre, en présence de facteurs de risque, il est recommandé de réaliser une glycémie à jeun", "B"),
    ("6", "Méthodes de dépistage", "Entre 24 et 28 SA, l’HGPO avec 75 g de glucose avec mesure des glycémies à 0, 1 et 2 h est recommandée pour le diagnostic du DG",
     "Accord professionnel"),
    ("7", "Critères diagnostiques", "critères diagnostiques entre 24 et 28 SA : glycémie à jeun ≥ 0,92 g/l (5,1 mmol/l) et/ou glycémie 1 heure après une charge orale "
     "de 75 g de glucose ≥ 1,80 g/l (10,0 mmol/l) et/ou glycémie 2 heures après la charge ≥ 1,53 g/l (8,5 mmol/l). Nous recommandons d’appliquer ces critères",
     "Accord professionnel"),
    # Ajouté le 10/12/2026 (R08, à la suite pour garder les identifiants R01-R07) : seuil du DT2 en début de grossesse,
    # en g/l, utilisé par la règle OB-DG-AVERE-001 (glycémies saisies en g/l dans le dossier).
    ("7", "Critères diagnostiques", "En début de grossesse, il est admis de porter le diagnostic de DT2 sur une glycémie à jeun ≥ 1,26 g/l (7 mmol/l)",
     "Accord professionnel"),
]
ok = check([t for _, _, t, _ in DG], NR)
for i, (sec, q, t, g) in enumerate(DG, 1):
    recs.append(mkrec(d, f"CNGOF-SFD-DG-2010-R{i:02d}", sec, q, t if t.endswith(".") else t + ".", ok, "p. 5-8", grade=g,
                      remark="« ≥ » imprimé en police Symbol (lu « ! » par l'extraction), vérifié sur le rendu de la page 8." if "≥" in t else None))
neg.append(norm(DG[0][2].replace("35 ans", "30 ans")) not in NR)
neg.append(norm(DG[7][2].replace("1,26", "1,25")) not in NR)
failed.append({"source_document_id": d["id"], "element": "Sections 1-3 et 8-12 (définition, complications, traitement, accouchement, post-partum)", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Seuls le dépistage et le diagnostic sont extraits.", "source_url": d["url"]})
source(d, PDF, None, {"records": len(DG), "not_verified": int(not ok) * len(DG)}, "publié (2010) ; pas de mise à jour connue du CNGOF sur le dépistage")

# ─────────────────────────────── CNGOF 2024, anti-RH1 au 1er trimestre ───────────────────────────────
PDF = "cngof_anti_rh1_2024.pdf"
NR = norm(raw(PDF))
d = dict(id="CNGOF-ANTI-RH1-2024", soc="CNGOF", pid="OB-56", rel=["OB-14", "OB-16"],
         title="Prévention de l’allo-immunisation anti-RH1 au premier trimestre de la grossesse : recommandations pour la pratique clinique du CNGOF",
         ver="Gynécologie Obstétrique Fertilité & Sénologie 2024;52:446-453", date="2024", url=URLS["cngof_anti_rh1_2024.pdf"], stype="recommendation",
         conv="GRADE : force (forte, faible, absence) et qualité de la preuve imprimées ; jamais converties.")
RH = [
    ("R1", "IVG, grossesse arrêtée ou fausse couche avant 12 SA (patiente RH1 négatif, géniteur RH1 positif ou inconnu)",
     "Il est recommandé de ne pas administrer d’immunoglobulines anti-D avant 12 semaines d’aménorrhée dans le but de réduire le risque d’allo-immunisation, "
     "en cas d’interruption volontaire de grossesse, de grossesse arrêtée ou de fausse couche", "Recommandation faible ; qualité de la preuve très basse"),
    ("R2", "Métrorragies avant 12 SA sur grossesse intra-utérine évolutive",
     "Il est recommandé de ne pas administrer d’immunoglobulines anti-D avant 12 semaines d’aménorrhée dans le but de réduire le risque d’allo-immunisation, "
     "en cas de métrorragies sur une grossesse intra-utérine évolutive", "Recommandation faible ; qualité de la preuve très basse"),
    ("R3", "Grossesse extra-utérine",
     "Les données de la littérature sont insuffisantes en qualité et en nombre pour déterminer si l’injection d’immunoglobulines anti-D permet de réduire "
     "le risque d’allo-immunisation en cas de grossesse extra-utérine", "Absence de recommandation ; qualité de la preuve très basse"),
]
ok = check([t for _, _, t, _ in RH], NR)
for num, q, t, g in RH:
    recs.append(mkrec(d, f"CNGOF-ANTI-RH1-2024-{num}", num, q, t + ".", ok, "p. 446-452", grade=g))
neg.append(norm(RH[0][2].replace("12 semaines", "10 semaines")) not in NR)
failed.append({"source_document_id": d["id"], "element": "Prophylaxie systématique à 28 SA et après événements à risque des 2e et 3e trimestres", "source_page": None,
               "status": "NOT_FOUND", "reason": "Hors du champ de ce document (1er trimestre) ; relève des RPC CNGOF 2005 et 2017, non téléchargées.",
               "source_url": d["url"]})
source(d, PDF, 8, {"records": 3, "not_verified": int(not ok) * 3}, "en vigueur (remplace, pour le 1er trimestre, les RPC 2005 et 2017)")

print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoins négatifs rejetés :", all(neg), neg)
bad = [r["recommendation_id"] for r in recs if r["extraction_status"] != "VERIFIED"] + [c["chunk_id"] for c in chunks if c["extraction_status"] != "VERIFIED"]
print("non vérifiés :", bad or "aucun", "| total", len(recs), "recs", len(chunks), "chunks")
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
