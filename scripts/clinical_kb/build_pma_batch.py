"""Lot « PMA » (phase 3 de la refonte HawaeMD, 30/11/2026). Extraction document par document, à mesure des incréments.

Usage : python -P -E build_pma_batch.py <batch_dir> <out_dir> [--dry]

Téléchargements autorisés par le porteur du projet le 30/11/2026 (voir README.txt, sha256.txt, urls.txt).
  - POSEIDON-2016   Humaidan, Alviggi, Fischer, Esteves, F1000Research 2016;5:2911 (CC BY). Groupes 1 à 4 et sous-groupes
                    a/b : figure 1 en image, transcrite et relue sur le rendu de la page 3 le 30/11/2026 ; seuils corroborés
                    par le texte (corps de l'article et réponse des auteurs aux relecteurs).
  - WHO-SEMEN-2021  OMS, manuel d'analyse du sperme, 6e édition 2021 (CC BY-NC-SA 3.0 IGO). Table 8.3 (centiles chez les
                    hommes dont la partenaire a conçu en 12 mois ou moins) et mises en garde d'interprétation (section 8.1).
  - ISTANBUL-2025   ESHRE/ALPHA, consensus d'Istanbul mis à jour (CC BY-NC 4.0) : points de consensus sur le blastocyste, table 9.
  - RCOG-GTG5-2016  RCOG, SHO, Green-top 5 (2016) : table 3 (gradation) et conduites ; grades lus en fin de ligne (texte mis en page).
  - BOLOGNA-YOUNIS-2015  Younis, Ben-Ami, Ben-Shlomo, J Ovarian Res 2015;8:76 (CC BY 4.0), PDF fourni par le médecin : critères
                    de Bologne (ESHRE 2011) cités par la revue (source secondaire acceptée) et liste de facteurs de risque.
Écriture idempotente (upsert par source_document_id). Témoins négatifs : énoncés altérés rejetés.
"""
import hashlib, json, os, re, subprocess, sys

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-30"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def text(pdf, mode="-raw"):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", mode, os.path.join(batch, pdf), "-"], capture_output=True, text=True, encoding="utf-8").stdout


def sha(p):
    return hashlib.sha256(open(os.path.join(batch, p), "rb").read()).hexdigest()


recs, chunks, srcs, failed, neg, report = [], [], [], [], [], {}


def rec(d, rid, num, part, q, t, stype, grade, page, status, method, remark="", lang="en"):
    recs.append({"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
                 "specialty": "PMA", "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
                 "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": part,
                 "clinical_question": q, "recommendation_text": t, "recommendation_text_language": lang, "statement_type": stype,
                 "document_remark": remark, "evidence_level": None, "recommendation_grade": grade, "version_tag": d["date"][:4],
                 "source_url": d["url"], "source_page": page, "source_excerpt": " ".join(t.split()[:25]) + (" ..." if len(t.split()) > 25 else ""),
                 "extraction_status": status, "verification_method": method, "licence_note": d["lic"]})


# ─────────────────────────────── POSEIDON 2016 ───────────────────────────────
PDF = "poseidon/humaidan_poseidon_2016.pdf"
NR = norm(text(PDF))
d = dict(id="POSEIDON-2016", soc="POSEIDON Group (Humaidan, Alviggi, Fischer, Esteves)", pid="PM-06", rel=["PM-02"],
         title="The novel POSEIDON stratification of 'Low prognosis patients in Assisted Reproductive Technology' and its proposed marker of successful outcome",
         ver="F1000Research 2016;5:2911, version 1 (doi:10.12688/f1000research.10382.1)", date="2016-12", url=URLS[PDF],
         lic="Licence Creative Commons Attribution (CC BY), téléchargement autorisé par le porteur du projet le 30/11/2026.")
CORPS = ("four subgroups have been suggested based on quantitative and qualitative parameters, namely, i. Age and the expected aneuploidy rate; "
         "ii. Ovarian biomarkers (i.e. antral follicle count [AFC] and anti-Müllerian hormone [AMH]), and iii. Ovarian response - provided a "
         "previous stimulation cycle was performed (Figure 1)")
SEUILS_TEXTE = "of AFC and AMH set at < 5 antral follicles and < 1.2 ng/ml"
SUBOPT_TEXTE = "the Poseidon stratification classifies 4-9 oocytes as a suboptimal response"
ok_corps, ok_seuils, ok_subopt = norm(CORPS) in NR, norm(SEUILS_TEXTE) in NR, norm(SUBOPT_TEXTE) in NR
for nom, ok in [("corps", ok_corps), ("seuils", ok_seuils), ("sous-optimale", ok_subopt)]:
    if not ok:
        print("NON RETROUVÉ : POSEIDON", nom)
neg.append(norm(SEUILS_TEXTE.replace("1.2", "1.5")) not in NR)
GROUPES = [
    ("G1", "POSEIDON group 1: young patients <35 years with adequate ovarian reserve parameters (AFC≥5; AMH≥1.2 ng/ml) and with an unexpected poor or suboptimal ovarian response. Subgroup 1a: <4 oocytes; subgroup 1b: 4-9 oocytes retrieved, after standard ovarian stimulation."),
    ("G2", "POSEIDON group 2: older patients ≥35 years with adequate ovarian reserve parameters (AFC≥5; AMH≥1.2 ng/ml) and with an unexpected poor or suboptimal ovarian response. Subgroup 2a: <4 oocytes; subgroup 2b: 4-9 oocytes retrieved, after standard ovarian stimulation."),
    ("G3", "POSEIDON group 3: young patients (<35 years) with poor ovarian reserve pre-stimulation parameters (AFC<5; AMH<1.2 ng/ml)."),
    ("G4", "POSEIDON group 4: older patients (≥35 years) with poor ovarian reserve pre-stimulation parameters (AFC<5; AMH<1.2 ng/ml)."),
]
methode_fig = ("Figure 1 en image : transcrite et relue sur le rendu de la page 3 (30/11/2026) ; seuils d'AMH et de CFA et fourchette "
               "de 4 à 9 ovocytes corroborés par le texte de l'article (réponse des auteurs aux relecteurs).")
ok_fig = ok_seuils and ok_subopt
rec(d, "POSEIDON-2016-STRAT", "Text", "Introduction", "POSEIDON : critères de la stratification", CORPS + ".", "classification",
    "Classification de consensus (groupe POSEIDON, non gradée)", "p. 3", "VERIFIED" if ok_corps else "PARTIALLY_VERIFIED",
    "Énoncé retrouvé dans pdftotext -raw (hors ponctuation).")
for code, t in GROUPES:
    rec(d, f"POSEIDON-2016-{code}", f"Figure 1, {code}", "Figure 1", f"POSEIDON : groupe {code[1]}", t, "classification",
        "Classification de consensus (groupe POSEIDON, non gradée)", "p. 3 (figure 1)", "VERIFIED" if ok_fig else "PARTIALLY_VERIFIED", methode_fig,
        remark="Les deux marqueurs sont séparés par « ; » dans la figure : la conduite si l'AMH et la CFA sont discordantes n'est pas précisée par la source.")
chunks.append({"chunk_id": "POSEIDON-2016-T-GROUPES", "chunk_type": "classification_table",
               "text": "POSEIDON 2016 - groupes de patientes à faible pronostic :\n"
                       "- Groupe 1 : < 35 ans, réserve adéquate (CFA ≥ 5 ; AMH ≥ 1,2 ng/mL), réponse inattendue faible ou sous-optimale ; 1a < 4 ovocytes, 1b 4 à 9 ovocytes après stimulation standard\n"
                       "- Groupe 2 : ≥ 35 ans, réserve adéquate, réponse inattendue faible ou sous-optimale ; 2a < 4 ovocytes, 2b 4 à 9 ovocytes\n"
                       "- Groupe 3 : < 35 ans, réserve basse (CFA < 5 ; AMH < 1,2 ng/mL)\n"
                       "- Groupe 4 : ≥ 35 ans, réserve basse (CFA < 5 ; AMH < 1,2 ng/mL)",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 3 (figure 1)", "domain": "PMA", "specialty": "PMA",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": [f"POSEIDON-2016-{c}" for c, _ in GROUPES], "clinical_question": "Groupes POSEIDON", "language": "fr",
               "extraction_status": "VERIFIED" if ok_fig else "PARTIALLY_VERIFIED"})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 12, "language": "en", "status": "publié (2016)",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "strength_convention": {"note": "Classification de consensus, non gradée."},
             "counts": {"records": 1 + len(GROUPES), "not_verified": int(not ok_corps) + (0 if ok_fig else len(GROUPES))},
             "extraction_status": "VERIFIED" if ok_corps and ok_fig else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── OMS 2021, manuel d'analyse du sperme ───────────────────────────────
PDF = "who_semen/who_semen_manual_2021.pdf"
NR = norm(text(PDF))
LAY = re.sub(r"[ \t]+", " ", text(PDF, "-layout"))
d = dict(id="WHO-SEMEN-2021", soc="OMS", pid="PM-13", rel=["PM-01", "PM-07"],
         title="WHO laboratory manual for the examination and processing of human semen, sixth edition",
         ver="OMS, 6e édition, 2021 (ISBN 978-92-4-003078-7)", date="2021-07", url=URLS[PDF],
         lic="Licence CC BY-NC-SA 3.0 IGO (OMS), téléchargement autorisé par le porteur du projet le 30/11/2026.")
# Lignes de la table 8.3 : effectif, 2,5e centile, 5e centile (IC 95 %) ; vérifiées sur le texte mis en page.
LIGNES = [
    ("VOLUME", "Semen volume (ml)", r"Semen volume \(ml\) 3586 1\.0 1\.4 \(1\.3–1\.5\)", "1.4", "ml", "(1.3–1.5)"),
    ("CONCENTRATION", "Sperm concentration (10^6 per ml)", r"Sperm 3587 11 16 \(15–18\)", "16", "10^6/ml", "(15–18)"),
    ("NOMBRE_TOTAL", "Total sperm number (10^6 per ejaculate)", r"Total sperm number per ejaculate\) 3584 29 39 \(35–40\)", "39", "10^6", "(35–40)"),
    ("MOBILITE_TOTALE", "Total motility (PR + NP, %)", r"Total motility 3488 35 42 \(40–43\)", "42", "%", "(40–43)"),
    ("MOBILITE_PROGRESSIVE", "Progressive motility (PR, %)", r"Progressive 3389 24 30 \(29–31\)", "30", "%", "(29–31)"),
    ("VITALITE", "Vitality (%)", r"Vitality \(%\) 1337 45 54 \(50–56\)", "54", "%", "(50–56)"),
    ("FORMES_TYPIQUES", "Normal forms (%)", r"Normal forms \(%\) 3335 3 4 \(3\.9–4\.0\)", "4", "%", "(3.9–4.0)"),
]
titre_t83 = ("Table 8.3 Distribution of semen examination results from men in couples starting a pregnancy within one year of unprotected sexual "
             "intercourse leading to a natural conception. From Campbell et al. (5); fifth percentile given with variability (95% confidence interval)")
ok_titre = norm(titre_t83) in NR
ok_lignes = {}
for code, lib, motif, v5, unite, ic in LIGNES:
    ok_lignes[code] = bool(re.search(motif, LAY)) and ok_titre
    if not ok_lignes[code]:
        print("NON RETROUVÉ : OMS 2021", code)
    rec(d, f"WHO-SEMEN-2021-T83-{code}", f"Table 8.3, {code}", "8.1.1 Distribution of results (TTP ≤ 12 months)", f"Spermogramme : 5e centile, {lib}",
        f"WHO 2021, Table 8.3 (men in couples with a natural conception within one year): {lib}, fifth percentile {v5} {ic}.",
        "reference_value", "Distribution de référence (OMS), non gradée", "p. 213 (table 8.3)",
        "VERIFIED" if ok_lignes[code] else "PARTIALLY_VERIFIED", "Valeurs relues dans pdftotext -layout (effectif, 2,5e et 5e centiles, IC 95 %).",
        remark="Le 5e centile n'est pas une limite entre hommes fertiles et infertiles (section 8.1, voir WHO-SEMEN-2021-INTERP).")
neg.append(not re.search(r"Sperm 3587 11 15 \(15–18\)", LAY))
MISES_EN_GARDE = [
    ("PAS-UNE-RECO", "This manual is not a guideline for clinical decisions as the choice of treatment modalities for male factor infertility."),
    ("INTERP", "the lower fifth percentile of this distribution has then often been interpreted as a true limit between fertile and infertile men. It is therefore essential to expand the concept of interpretation of results of semen examination."),
    ("PRUDENCE", "The lower fifth percentile represents the level under which only results from 5% of the men in the reference population were found. This can be of help to interpret results from an individual patient. Caution is needed to avoid over-interpretation."),
    ("CHEVAUCHEMENT", "It is also well known that there is a substantial overlap of semen examination results between fertile and infertile men"),
]
ok_mg = all(norm(t) in NR for _, t in MISES_EN_GARDE)
for code, t in MISES_EN_GARDE:
    if norm(t) not in NR:
        print("NON RETROUVÉ : OMS 2021", code)
    rec(d, f"WHO-SEMEN-2021-{code}", code, "8.1 Interpretation of semen examination results", "Spermogramme : interprétation des valeurs de référence",
        t, "information", "Énoncé d'information (OMS), non gradé", "p. 211-212", "VERIFIED" if norm(t) in NR else "PARTIALLY_VERIFIED",
        "Énoncé retrouvé dans pdftotext -raw (hors ponctuation).")
neg.append(norm(MISES_EN_GARDE[2][1].replace("5%", "10%")) not in NR)
chunks.append({"chunk_id": "WHO-SEMEN-2021-T-T83", "chunk_type": "reference_table",
               "text": "OMS 2021 - spermogramme, 5e centile chez les hommes dont la partenaire a conçu en 12 mois ou moins (table 8.3) :\n"
                       + "\n".join(f"- {lib} : {v5} {ic}" for _c, lib, _m, v5, _u, ic in LIGNES)
                       + "\nLe 5e centile n'est pas une limite entre fertilité et infertilité ; chevauchement important entre hommes fertiles et infertiles.",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 211-213", "domain": "PMA", "specialty": "PMA",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": [f"WHO-SEMEN-2021-T83-{c}" for c, *_ in LIGNES], "clinical_question": "Valeurs de référence du spermogramme",
               "language": "fr", "extraction_status": "VERIFIED" if all(ok_lignes.values()) and ok_mg else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Méthodes de laboratoire (chapitres 2 à 7) et autres tables", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Seules la table 8.3 et les mises en garde de la section 8.1 sont extraites.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 292, "language": "en", "status": "en vigueur (6e édition, 2021)",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "strength_convention": {"note": "Distribution de référence, non gradée."},
             "counts": {"records": len(LIGNES) + len(MISES_EN_GARDE), "not_verified": sum(1 for v in ok_lignes.values() if not v) + int(not ok_mg)},
             "extraction_status": "VERIFIED" if all(ok_lignes.values()) and ok_mg else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── Consensus d'Istanbul, mise à jour 2025 (ESHRE/ALPHA) ───────────────────────────────
PDF = "istanbul/istanbul_consensus_2025.pdf"
NR = norm(text(PDF))
LAY = re.sub(r"[ \t]+", " ", text(PDF, "-layout"))
d = dict(id="ISTANBUL-2025", soc="ESHRE / ALPHA (Working Group on the update of the Istanbul Consensus)", pid="PM-07", rel=["PM-06", "PM-08"],
         title="The Istanbul consensus update: a revised ESHRE/ALPHA consensus on oocyte and embryo static and dynamic morphological assessment",
         ver="Hum Reprod 2025;40(6):989-1035 (doi:10.1093/humrep/deaf021), version éditeur déposée au Kent Academic Repository", date="2025-04", url=URLS[PDF],
         lic="Licence CC BY-NC 4.0, téléchargement autorisé par le porteur du projet le 30/11/2026.")
POINTS = [
    ("BLASTO-BUT", "Ultimately, the goal of blastocyst grading is ranking for order of use."),
    ("BLASTO-GARDNER", "The Gardner grading system for blastocyst scoring should be used (Table 9; Supplementary Data SIV, Fig. 1). This system is distinguished from the prior Consensus grading by using letters for the ICM/TE grades and adding additional expansion stages (e.g. hatched blastocyst)."),
    ("BLASTO-D", "Non-viable blastocysts should be graded as ‘D’ as opposed to ‘C’ based on degenerative features or absence of a distinct ICM."),
    ("BLASTO-CRITERES", "The common features that are clearly associated with implantation potential include day of blastocyst formation (Days 4–7), stage of expansion (3, 4, 5, 6), and grade of ICM (A, B, C) and TE (A, B, C)."),
    ("BLASTO-C-J7", "Blastocysts with grade C ICM and/or TE and Day 7 blastocysts can be viable and could be considered suitable for clinical use."),
    ("BLASTO-2ICM", "Blastocysts with two ICM indicating potential for monozygotic twinning should not be transferred without thorough patient counselling."),
]
ok_points = {c: norm(t) in NR for c, t in POINTS}
for c, t in POINTS:
    if not ok_points[c]:
        print("NON RETROUVÉ : Istanbul", c)
    rec(d, f"ISTANBUL-2025-{c}", c, "6. Blastocyst assessment, consensus points", "Évaluation des blastocystes", t, "consensus",
        "Point de consensus (ESHRE/ALPHA), non gradé", "p. 1018", "VERIFIED" if ok_points[c] else "PARTIALLY_VERIFIED",
        "Énoncé retrouvé dans pdftotext -raw (hors ponctuation).")
neg.append(norm(POINTS[3][1].replace("(Days 4–7)", "(Days 5–7)")) not in NR)
# Table 9 : stades d'expansion 1 à 6, grades A à D de l'ICM puis du TE (ordre de la table).
T9_EXP = [
    ("1", "Early blastocyst: blastocoel less than half of the volume of the embryo."),
    ("2", "Blastocyst: blastocoel that is half of or greater than half of the volume of the embryo."),
    ("3", "Full blastocyst: blastocoel completely fills the embryo."),
    ("4", "Expanded blastocyst: blastocoel larger than that of the early embryo, with a clearly thinning zona."),
    ("5", "Hatching blastocyst: trophectoderm starting to herniate though the zona."),
    ("6", "Hatched blastocyst: blastocyst has completely escaped from the zona"),
]
T9_ICM = [
    ("A", "Prominent, easily discernible, with many cells that are compacted and tightly adhered together."),
    ("B", "Easily discernible, with several cells that are loosely grouped together."),
    ("C", "Very few cells visible."),
    ("D", "No visible cells, or presence of degenerating cells."),
]
T9_TE = [
    ("A", "Many cells forming a cohesive epithelium."),
    ("B", "Moderate number of cells forming a loose epithelium."),
    ("C", "Few and larger cells with poor epithelia formation."),
    ("D", "Sparse or degenerating cells surrounding the ICM"),
]
ok_t9 = norm("Table 9. Consensus scoring system for blastocysts.") in NR
for k, t in T9_EXP + T9_ICM + T9_TE:
    if f"{k} {t}" not in LAY:
        ok_t9 = False
        print("NON RETROUVÉ : Istanbul table 9", k, t[:40])
# L'ordre ICM puis TE est vérifié par la position des lignes dans la table.
pos = [LAY.find(f"{k} {t}") for k, t in T9_ICM + T9_TE]
ok_t9 = ok_t9 and pos == sorted(pos)
neg.append("4 Expanded blastocyst: blastocoel larger than that of the early embryo, with a clearly thick zona." not in LAY)
for code, lignes, q in [("T9-EXPANSION", T9_EXP, "stade d'expansion"), ("T9-ICM", T9_ICM, "grade de la masse cellulaire interne (ICM)"), ("T9-TE", T9_TE, "grade du trophectoderme (TE)")]:
    t = "Istanbul consensus 2025, Table 9 (consensus scoring system for blastocysts), " + q + ": " + " ".join(f"{k} = {v}" for k, v in lignes)
    rec(d, f"ISTANBUL-2025-{code}", f"Table 9, {code}", "Table 9", f"Blastocyste : {q}", t, "classification",
        "Point de consensus (ESHRE/ALPHA), non gradé", "p. 1019 (table 9)", "VERIFIED" if ok_t9 else "PARTIALLY_VERIFIED",
        "Lignes de la table relues dans pdftotext -layout ; ordre ICM puis TE vérifié par la position des lignes.")
chunks.append({"chunk_id": "ISTANBUL-2025-T-T9", "chunk_type": "classification_table",
               "text": "Consensus d'Istanbul 2025 - score des blastocystes (système de Gardner, table 9) :\n"
                       "- Expansion : 1 blastocyste précoce ; 2 blastocyste ; 3 blastocyste plein ; 4 expansé ; 5 en éclosion ; 6 éclos\n"
                       "- ICM : A, B, C, D (D : aucune cellule visible ou cellules en dégénérescence)\n"
                       "- TE : A, B, C, D (D : cellules rares ou en dégénérescence)\n"
                       "Blastocyste non viable : grade D. Grades C et blastocystes de J7 : peuvent être viables.",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 1018-1019", "domain": "PMA", "specialty": "PMA",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": ["ISTANBUL-2025-T9-EXPANSION", "ISTANBUL-2025-T9-ICM", "ISTANBUL-2025-T9-TE", "ISTANBUL-2025-BLASTO-GARDNER"],
               "clinical_question": "Score des blastocystes", "language": "fr", "extraction_status": "VERIFIED" if ok_t9 and all(ok_points.values()) else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Tables 1 à 8 (minutages, ovocytes, zygotes, stades de clivage, morula) et recommandations hors blastocyste",
               "source_page": None, "status": "PARTIALLY_VERIFIED", "reason": "Seuls les points de consensus sur le blastocyste et la table 9 sont extraits.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 48, "language": "en", "status": "publié (2025)",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "strength_convention": {"note": "Points de consensus, non gradés."},
             "counts": {"records": len(POINTS) + 3, "not_verified": sum(1 for v in ok_points.values() if not v) + (0 if ok_t9 else 3)},
             "extraction_status": "VERIFIED" if ok_t9 and all(ok_points.values()) else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ─────────────────────────────── RCOG Green-top 5 (2016), syndrome d'hyperstimulation ovarienne ───────────────────────────────
PDF = "rcog_ohss/rcog_gtg5_ohss_2016.pdf"
RAW = text(PDF)
NR = norm(RAW)
LAY = re.sub(r"[ \t]+", " ", text(PDF, "-layout"))
d = dict(id="RCOG-GTG5-2016", soc="RCOG", pid="PM-09", rel=["PM-06"],
         title="The Management of Ovarian Hyperstimulation Syndrome (Green-top Guideline No. 5)",
         ver="RCOG, 3e édition, février 2016", date="2016-02", url=URLS[PDF],
         lic="Document RCOG, téléchargement autorisé et licence déclarée détenue par le porteur du projet le 30/11/2026.")
# Table 3 : chaque catégorie et ses signes, bloc contigu dans pdftotext -raw.
T3 = [
    ("LEGER", "Mild OHSS", ["Abdominal bloating", "Mild abdominal pain", "Ovarian size usually < 8 cma"]),
    ("MODERE", "Moderate OHSS", ["Moderate abdominal pain", "Nausea ± vomiting", "Ultrasound evidence of ascites", "Ovarian size usually 8–12 cma"]),
    ("SEVERE", "Severe OHSS", ["Clinical ascites (± hydrothorax)", "Oliguria (< 300 ml/day or < 30 ml/hour)", "Haematocrit > 0.45", "Hyponatraemia (sodium < 135 mmol/l)",
                               "Hypo-osmolality (osmolality < 282 mOsm/kg)", "Hyperkalaemia (potassium > 5 mmol/l)", "Hypoproteinaemia (serum albumin < 35 g/l)", "Ovarian size usually > 12 cma"]),
    ("CRITIQUE", "Critical OHSS", ["Tense ascites/large hydrothorax", "Haematocrit > 0.55", "White cell count > 25 000/ml", "Oliguria/anuria", "Thromboembolism", "Acute respiratory distress syndrome"]),
]
NOTE_T3 = ("Ovarian size may not correlate with severity of OHSS in cases of assisted reproduction because of the effect of follicular aspiration. "
           "Women demonstrating any feature of severe or critical OHSS should be classified in that category.")
ok_t3 = {}
for code, cat, signes in T3:
    bloc = "\n".join([f"{cat} {signes[0]}"] + signes[1:])
    ok_t3[code] = bloc in RAW
    if not ok_t3[code]:
        print("NON RETROUVÉ : RCOG table 3", code)
ok_note = norm(NOTE_T3) in NR
neg.append("Haematocrit > 0.50" not in RAW)
for code, cat, signes in T3:
    t = f"RCOG Green-top 5 (2016), Table 3, {cat}: " + "; ".join(s.replace(" cma", " cm (a)") for s in signes) + ". Note (a): " + NOTE_T3
    rec(d, f"RCOG-GTG5-2016-T3-{code}", f"Table 3, {cat}", "6.1 Classification of severity (Table 3)", f"SHO : critères de la catégorie {cat}", t,
        "classification", "Grade D (RCOG)", "p. 8 (table 3)", "VERIFIED" if ok_t3[code] and ok_note else "PARTIALLY_VERIFIED",
        "Bloc de la table relu dans pdftotext -raw (catégorie et signes contigus) ; note (a) retrouvée hors ponctuation.",
        remark="Classification proposée par le RCOG ; recommandation associée de grade D (6.1).")
# Recommandations : texte (pdftotext -raw) et grade lu en fin de ligne dans le texte mis en page.
RECOS = [
    ("6.1", "The severity of OHSS should be graded according to a standardised classification scheme.", "The severity of OHSS should be graded according to a standardised classification scheme. D", "D"),
    ("8.1", "Outpatient management is appropriate for women with mild or moderate OHSS and in selected cases with severe OHSS.", "Outpatient management is appropriate for women with mild or moderate OHSS and in selected cases D", "D"),
    ("8.2-AINS", "Nonsteroidal anti-inflammatory agents should be avoided, as they may compromise renal function.", "Nonsteroidal anti-inflammatory agents should be avoided, as they may compromise renal function. D", "D"),
    ("8.2-HBPM", "Women with severe OHSS being managed on an outpatient basis should receive thromboprophylaxis with low molecular weight heparin (LMWH). The duration of treatment should be individualised, taking into account risk factors and whether or not conception occurs.",
     "Women with severe OHSS being managed on an outpatient basis should receive thromboprophylaxis D", "D"),
    ("9.2-MULTI", "Multidisciplinary assistance should be sought for the care of women with critical OHSS and severe OHSS who have persistent haemoconcentration and dehydration.",
     "Multidisciplinary assistance should be sought for the care of women with critical OHSS and severe D", "D"),
    ("9.2-REA", "Features of critical OHSS should prompt consideration of the need for intensive care.", "Features of critical OHSS should prompt consideration of the need for intensive care. D", "D"),
    ("9.7-HBPM", "Women with severe or critical OHSS and those admitted with OHSS should receive LMWH prophylaxis.", "Women with severe or critical OHSS and those admitted with OHSS should receive LMWH prophylaxis. C", "C"),
    ("9.7-MODERE", "Women with moderate OHSS should be evaluated for predisposing risk factors for thrombosis and prescribed either antiembolism stockings or LMWH if indicated.",
     "Women with moderate OHSS should be evaluated for predisposing risk factors for thrombosis and P", "P"),
]
ok_recos = {}
for code, t, ligne, g in RECOS:
    ok_recos[code] = norm(t) in NR and ligne in LAY
    if not ok_recos[code]:
        print("NON RETROUVÉ : RCOG", code)
    grade = "Point de bonne pratique (RCOG)" if g == "P" else f"Grade {g} (RCOG)"
    rec(d, f"RCOG-GTG5-2016-R{code}", code, "Executive summary of recommendations", "SHO : prise en charge", t, "recommendation", grade,
        "p. 2-5", "VERIFIED" if ok_recos[code] else "PARTIALLY_VERIFIED",
        "Énoncé retrouvé dans pdftotext -raw ; grade lu en fin de ligne dans pdftotext -layout.")
neg.append("receive LMWH prophylaxis. A" not in LAY)
chunks.append({"chunk_id": "RCOG-GTG5-2016-T-T3", "chunk_type": "classification_table",
               "text": "RCOG Green-top 5 (2016) - gradation du SHO (table 3) :\n"
                       "- Léger : ballonnement, douleur abdominale légère, ovaires habituellement < 8 cm\n"
                       "- Modéré : douleur modérée, nausées ± vomissements, ascite à l'échographie, ovaires habituellement 8 à 12 cm\n"
                       "- Sévère : ascite clinique (± épanchement pleural), oligurie (< 300 ml/j ou < 30 ml/h), hématocrite > 0,45, natrémie < 135 mmol/l, osmolalité < 282 mOsm/kg, kaliémie > 5 mmol/l, albumine < 35 g/l, ovaires habituellement > 12 cm\n"
                       "- Critique : ascite sous tension ou épanchement pleural abondant, hématocrite > 0,55, leucocytes > 25 000/ml, oligo-anurie, thrombose, SDRA\n"
                       "Un seul signe de forme sévère ou critique suffit à classer dans cette catégorie ; la taille des ovaires peut ne pas refléter la sévérité après ponction.",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 8", "domain": "PMA", "specialty": "PMA",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": [f"RCOG-GTG5-2016-T3-{c}" for c, *_ in T3], "clinical_question": "Gradation du SHO", "language": "fr",
               "extraction_status": "VERIFIED" if all(ok_t3.values()) and ok_note else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Autres recommandations (diagnostic, organisation, liquides, ascite) et tables 1-2", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Extraction limitée à la gradation et aux conduites utilisées par l'application.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": 22, "language": "en", "status": "publié (2016), 3e édition",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "strength_convention": {"note": "Grades RCOG (A à D) et points de bonne pratique."},
             "counts": {"records": len(T3) + len(RECOS), "not_verified": sum(1 for v in ok_t3.values() if not v) + sum(1 for v in ok_recos.values() if not v) + int(not ok_note)},
             "extraction_status": "VERIFIED" if all(ok_t3.values()) and all(ok_recos.values()) and ok_note else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ──────────────────────── Bologne (revue Younis 2015) ────────────────────────
# Source secondaire acceptée par le médecin le 30/11/2026 : la revue cite les critères de l'ESHRE (Ferraretti 2011, non
# disponible). Les symboles (≤, ≥, >) disparaissent à l'extraction pdftotext : ils sont vérifiés sur le texte PDFium.
import pypdfium2
PDF = "bologna/younis_bologna_review_2015.pdf"
NR = norm(text(PDF))
_doc = pypdfium2.PdfDocument(os.path.join(batch, PDF))
PAGES = [_doc[i].get_textpage().get_text_range().replace("\r\n", "\n").replace("￾", "") for i in range(len(_doc))]
NPAGES = len(PAGES)
_doc.close()
PN = [re.sub(r"\s+", " ", p.replace("-\n", "")) for p in PAGES]


def page_de(extrait):
    for i, p in enumerate(PN):
        if extrait in p:
            return i + 1
    return None


d = dict(id="BOLOGNA-YOUNIS-2015", soc="Younis, Ben-Ami, Ben-Shlomo (revue citant le consensus ESHRE de Bologne, Ferraretti 2011)", pid="PM-06", rel=["PM-02"],
         title="The Bologna criteria for poor ovarian response: a contemporary critical appraisal",
         ver="J Ovarian Res 2015;8:76 (doi:10.1186/s13048-015-0204-9)", date="2015-11", url=URLS[PDF],
         lic="Licence Creative Commons Attribution 4.0 (CC BY 4.0) ; PDF fourni par le médecin le 30/11/2026. Source secondaire des critères de Bologne (ESHRE, Ferraretti 2011), acceptée comme telle par le médecin le 30/11/2026.")
GRADE = "Consensus ESHRE (Bologne, 2011) rapporté par une revue ; non gradé"
ENONCES = [
    ("CRITERES", "Background", "Bologne : définition de la mauvaise réponse ovarienne",
     "At least two of the following three criteria had to be present to establish the definition: (1) Advanced maternal age (>40 years) or any other risk factor for POR. (2) A previous POR (≤3 oocytes with a conventional stimulation protocol). (3) An abnormal ovarian reserve test [i.e. antral follicle count (AFC) less than 5–7 follicles or anti-Müllerian hormone (AMH) below 0.5–1.1 ng/ml].",
     "definition", GRADE, ["(>40 years)", "(≤3 oocytes", "5–7 follicles", "0.5–1.1 ng/ml"],
     "Écart interne de la revue : « >40 years » ici, « ≥40 years » plus loin. Décision du médecin du 30/11/2026 : ≥ 40 ans."),
    ("AGE", "Risk factors of poor ovarian response", "Bologne : âge, réponse antérieure, test de réserve ; facteurs de risque non définis",
     "Whereas maternal age (≥40 years), previous POR (≤3 three oocytes with conventional stimulation) and abnormal ORT (AFC < 5–7 or AMH < 0.5–1.1 ng/ml) were all fittingly defined in the Bologna criteria, the risk factors were not [4]. Specific risk factors unequivocally associated with POR were not defined.",
     "definition", GRADE, ["(≥40 years)", "(≤3 three oocytes", "AFC < 5–7", "AMH < 0.5–1.1"], ""),
    ("SEUILS", "AFC and AMH", "Bologne : seuils de CFA et d'AMH (fourchettes)",
     "Nevertheless, both biomarkers still lack total consistency, thus flexible cut-off levels of AFC and AMH to predict POR were included in the Bologna criteria. For AFC, the cut-off values chosen ranged from less than 5 to less than 7, whereas for AMH the values were in the range from less than 0.5 to less than 1.1 ng/mL.",
     "definition", GRADE, [],
     "Décision du médecin du 30/11/2026 : bornes hautes appliquées (CFA < 7, AMH < 1,1 ng/mL)."),
    ("FACTEURS", "Risk factors of poor ovarian response", "Facteurs de risque de mauvaise réponse avant 40 ans (liste proposée, hors critères de Bologne)",
     "The recommended list of risk factors for POR in young women below the age of 40 years was produced following a comprehensive search of the literature [43]. The list includes medical risk factors as short menstrual cycle length, single ovary, previous ovarian cystectomy, chronic smoking, unexplained infertility, previous chemotherapy and/or radiotherapy treatment. It also includes genetic risk factors such as family history of premature menopause, X chromosome derangements and fragile X mental retardation 1 (FMR1) pre-mutation.",
     "liste proposée par les auteurs de la revue (hors consensus de 2011)", "Liste de la revue (référence 43), non gradée", [],
     "Décision du médecin du 30/11/2026 : le facteur de risque du critère 1 est coché par le médecin ; cette liste est un rappel, sans déduction automatique."),
]
ok_bol = {}
for code, part, q, t, stype, grade, glyphes, remarque in ENONCES:
    ok_txt = norm(t) in NR
    ok_gly = all(any(g in p for p in PN) for g in glyphes)
    pg = page_de(" ".join(t.split()[:6]))
    ok_bol[code] = ok_txt and ok_gly and pg is not None
    if not ok_bol[code]:
        print("NON RETROUVÉ : Bologne", code, ok_txt, ok_gly, pg)
    rec(d, f"BOLOGNA-YOUNIS-2015-{code}", "Text", part, q, t, stype, grade, f"p. {pg}", "VERIFIED" if ok_bol[code] else "PARTIALLY_VERIFIED",
        "Texte vérifié sur pdftotext -raw (normalisé) ; symboles ≤, ≥, > et tirets des fourchettes vérifiés sur le texte PDFium.", remarque)
neg.append(not any("(≤4 oocytes" in p for p in PN))
neg.append(norm("AMH below 0.5–1.2 ng/ml") not in NR)
neg.append(norm("single ovary, endometriosis, previous ovarian cystectomy") not in NR)
neg.append(not any("(≥45 years)" in p for p in PN))
chunks.append({"chunk_id": "BOLOGNA-YOUNIS-2015-T-CRITERES", "chunk_type": "classification_table",
               "text": "Critères de Bologne (ESHRE 2011), rapportés par Younis et al. 2015 - mauvaise réponse ovarienne si au moins 2 des 3 critères :\n"
                       "1. Âge maternel avancé (≥ 40 ans ; « >40 » au début de la revue) ou tout autre facteur de risque de mauvaise réponse\n"
                       "2. Mauvaise réponse antérieure : ≤ 3 ovocytes avec un protocole de stimulation conventionnel\n"
                       "3. Test de réserve anormal : CFA < 5 à 7 follicules ou AMH < 0,5 à 1,1 ng/mL (seuils volontairement en fourchette)\n"
                       "Facteurs de risque non définis dans le consensus. Liste proposée par les auteurs (avant 40 ans) : cycles courts, ovaire unique, kystectomie ovarienne, tabagisme chronique, infertilité inexpliquée, chimiothérapie et/ou radiothérapie, antécédent familial de ménopause précoce, anomalies du chromosome X, prémutation FMR1.",
               "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
               "publication_date": d["date"], "source_url": d["url"], "source_page": "p. 1 à 4", "domain": "PMA", "specialty": "PMA",
               "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
               "recommendation_ids": [f"BOLOGNA-YOUNIS-2015-{c[0]}" for c in ENONCES], "clinical_question": "Critères de Bologne", "language": "fr",
               "extraction_status": "VERIFIED" if all(ok_bol.values()) else "PARTIALLY_VERIFIED"})
failed.append({"source_document_id": d["id"], "element": "Revue détaillée de chaque facteur de risque et discussion", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Extraction limitée aux critères et à la liste des facteurs de risque ; consensus original (Ferraretti 2011) non disponible.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha(PDF), "pages_total": NPAGES, "language": "en", "status": "publié (2015), revue ; source secondaire du consensus de 2011",
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "strength_convention": {"note": "Définition de consensus rapportée, non gradée."},
             "counts": {"records": len(ENONCES), "not_verified": sum(1 for v in ok_bol.values() if not v)},
             "extraction_status": "VERIFIED" if all(ok_bol.values()) else "PARTIALLY_VERIFIED"})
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
