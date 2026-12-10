"""Lot « sources des scores obstétricaux » (29/11/2026, refonte du workflow HawaeMD).

Usage : python -P -E build_scores_obst_batch.py <batch_dir> <out_dir> [--dry]

Documents (téléchargements autorisés par le porteur du projet le 29/11/2026 ; voir <batch_dir>/README.txt) :
  - RCOG-GTG37A-PS          Position statement RCOG sur la GTG 37a (PDF daté du 10/09/2026) : amendements à appliquer en attendant la
                            mise à jour (IMC ≥ 50, doses d'HBPM, hyperemesis et immobilisation, annexe I de cotation remplacée).
                            Énoncés copiés du PDF ; chaque énoncé retrouvé dans pdftotext ; chaque score du tableau lu dans la
                            géométrie de la page (même ligne que l'intitulé), pas dans le texte linéaire où les colonnes se décalent.
  - FIGO-FGR-2021           FIGO initiative on fetal growth (Melamed et al., IJGO 2021;152 Suppl 1:3-57, PMC8252743, CC BY) :
                            encadré 1 (définitions Delphi du RCIU précoce et tardif) et tableau 1 (surveillance, terme et mode de
                            naissance). Le document ne définit pas de « stades I à IV ».
  - PAYNE-MINIPIERS-2014    Payne et al., PLOS Medicine 2014;11(1):e1001589 (PMC3897359, CC BY) : équation finale du modèle
                            miniPIERS et seuil de probabilité ≥ 25 %. Étude de validation, pas une recommandation.
  - WHO-TRS894-2000         OMS, Obesity: preventing and managing the global epidemic, TRS 894 (2000) : tableau 2.1 (classes d'IMC de
                            l'adulte). PDF numérisé (OCR de l'IRIS défaillant : colonne « risque » décalée) : tableau transcrit depuis le
                            rendu de la page 9 et vérifié visuellement le 29/11/2026.
Écriture idempotente (upsert par source_document_id). Témoin négatif : énoncés altérés rejetés.
"""
import hashlib, json, os, re, subprocess, sys
try:
    import defusedxml.ElementTree as ET  # parseur durci si disponible
except ImportError:  # repli : DTD retirée et entités refusées dans load()
    import xml.etree.ElementTree as ET
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-29"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC_RCOG = "© Royal College of Obstetricians and Gynaecologists ; licence détenue par le projet HawaeMD (porteur du projet, 29/11/2026)."
LIC_WHO = "© Organisation mondiale de la Santé 2000 ; licence détenue par le projet HawaeMD (porteur du projet, 29/11/2026)."
LIC_CCBY = "Article en accès ouvert (CC BY 4.0) ; attribution aux auteurs et à l'éditeur."


def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("·", ".").replace("−", "-").replace("–", "-")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def sha(p):
    return hashlib.sha256(open(os.path.join(batch, p), "rb").read()).hexdigest()


NULLS = ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
         "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
         "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
         "summary_of_findings_ref", "divergences")


def mkrec(d, rid, num, q, text, ok, method, page, grade=None, remark=None, extra=None):
    r = {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
         "specialty": d["dom"][1], "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
         "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": d.get("part"),
         "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en", "statement_type": d["stype"],
         "document_remark": remark, **{f: None for f in NULLS},
         "evidence_level": None, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": d["url"], "source_page": page,
         "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
         "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": d["lic"]}
    r.update(extra or {})
    return r


def mkchunk(d, cid, ctype, q, text, page, ok, rec_ids=(), extra=None):
    c = {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
         "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": d["url"],
         "source_page": page, "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"],
         "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"], "recommendation_ids": list(rec_ids),
         "clinical_question": q, "language": "en", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}
    c.update(extra or {})
    return c


recs, chunks, srcs, failed, report, neg_ok = [], [], [], [], {}, []

# ───────────────────────────────── RCOG position statement ─────────────────────────────────
PS = "gtg37a_position_statement.pdf"
d = dict(id="RCOG-GTG37A-PS", soc="RCOG", pid="OB-26", rel=["OB-36", "OB-79"], dom=("Obstétrique", "Obstétrique"),
         title="Green-top Guideline No. 37a Reducing the Risk of Venous Thromboembolism During Pregnancy and the Puerperium - Position Statement",
         ver="Position statement RCOG (fichier PDF du 10/09/2026), amendements à la GTG 37a (2015) alignés sur le NHS England Maternal Care Bundle",
         date="2026-09", url=URLS["gtg37a_position_statement"], lic=LIC_RCOG, stype="position_statement",
         part="Amendements à la GTG 37a en attendant sa mise à jour")
raw = subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", os.path.join(batch, PS), "-"], capture_output=True, text=True, encoding="utf-8").stdout
NR = norm(raw)
STATEMENTS = [
    ("1", "Women with a BMI of 50 kg/m2 or more", "p. 1",
     "Women with a booking BMI of 50 kg/m2 or more should be offered low molecular weight heparin (LMWH) thromboprophylaxis during pregnancy and for 6 weeks postpartum, in line with the NHS England MCB."),
    ("2", "LMWH dosing during pregnancy", "p. 1",
     "Prior to the first midwife booking appointment: clinicians should use the LMWH dosing recommendations set out in Element 1: Venous thromboembolism of the NHS MCB."),
    ("3", "LMWH dosing during pregnancy", "p. 1",
     "From booking onwards: when risk assessing women, clinicians should refer to the amended Risk assessment for venous thromboembolism (see Appendix I), which reflects recommendations in the NHS MCB. Clinicians should also follow the revised weight-based dosing recommendations in Table 1 below, which replace those in the current edition of RCOG GTG No. 37a."),
    ("4", "Hyperemesis and other causes of prolonged immobility", "p. 2",
     "Women admitted to hospital during pregnancy because of HG or another transient condition associated with immobility should receive LMWH thromboprophylaxis for the duration of the increased risk. Treatment should be continued until the transient risk factor has resolved and for a further week thereafter."),
    ("A1", "Appendix I: Risk assessment for venous thromboembolism", "p. 3", "If total score ≥ 4 antenatally consider thromboprophylaxis from the first trimester."),
    ("A2", "Appendix I: Risk assessment for venous thromboembolism", "p. 3", "If total score 3 antenatally consider thromboprophylaxis from 28 weeks of gestation."),
    ("A3", "Appendix I: Risk assessment for venous thromboembolism", "p. 3", "If total score ≥ 2 postnatally consider thromboprophylaxis for at least 10 days"),
    ("A4", "Appendix I: Risk assessment for venous thromboembolism", "p. 3", "If admitted to hospital antenatally, consider thromboprophylaxis"),
    ("A5", "Appendix I: Risk assessment for venous thromboembolism", "p. 3", "If readmitted to hospital within the puerperium, consider thromboprophylaxis."),
    ("A6", "Appendix I: Risk assessment for venous thromboembolism", "p. 3",
     "For patients with an identified bleeding risk, the balance of risks of bleeding and thrombosis should be discussed in consultation with a haematologist with expertise in thrombosis and bleeding in pregnancy."),
]
METHOD_PS = "Énoncé copié du PDF officiel (pdfplumber) et retrouvé à l'identique dans l'extraction indépendante pdftotext ; position statement non gradée."
ps_recs = []
for num, q, page, text in STATEMENTS:
    ok = norm(text.replace("≥", "")) in NR.replace("", "")
    ps_recs.append(mkrec(d, f"RCOG-GTG37A-PS-R{num}", num, q, text, ok, METHOD_PS if ok else "Énoncé non retrouvé dans pdftotext : à relire.",
                         page, grade="Position statement RCOG (non gradée)"))
neg_ok.append(norm(STATEMENTS[0][3].replace("50", "45")) not in NR and norm(STATEMENTS[3][3].replace("further week", "further month")) not in NR)

# Tableau de cotation : chaque score lu sur la même ligne que l'intitulé (géométrie de la page)
ROWS = [  # (groupe, intitulé tel qu'imprimé, score imprimé)
    ("Pre-existing risk factors", "Previous VTE (except a single event related to major surgery)", "4"),
    ("Pre-existing risk factors", "Previous VTE provoked by major surgery", "3"),
    ("Pre-existing risk factors", "Known high-risk thrombophilia", "3"),
    ("Pre-existing risk factors", "Medical comorbidities, e.g. cancer, heart failure; active systemic lupus erythematosus, inflammatory polyarthropathy or inflammatory bowel disease; nephrotic syndrome; type 1 diabetes mellitus with nephropathy; sickle cell disease; current intravenous drug user", "3"),
    ("Pre-existing risk factors", "Family history of unprovoked or estrogen-related VTE in first-degree relative", "1"),
    ("Pre-existing risk factors", "Known low risk thrombophilia (no VTE)", "1*"),
    ("Pre-existing risk factors", "Age (> 35 years)", "1"),
    ("Pre-existing risk factors", "BMI 30–39 kg/m2†", "1"),
    ("Pre-existing risk factors", "BMI 40–49 kg/m2†", "2"),
    ("Pre-existing risk factors", "BMI ≥ 50 kg/m2†", "4"),
    ("Pre-existing risk factors", "Parity ≥ 3", "1"),
    ("Pre-existing risk factors", "Smoker", "1"),
    ("Pre-existing risk factors", "Gross varicose veins", "1"),
    ("Obstetric risk factors", "Pre-eclampsia in current pregnancy", "1"),
    ("Obstetric risk factors", "Assisted reproduction/In vitro fertilisation (antenatal only)", "1"),
    ("Obstetric risk factors", "Multiple pregnancy", "1"),
    ("Obstetric risk factors", "Caesarean section in labour", "2"),
    ("Obstetric risk factors", "Elective caesarean birth", "1"),
    ("Obstetric risk factors", "Mid-cavity or rotational operative birth", "1"),
    ("Obstetric risk factors", "Prolonged labour (> 24 hours)", "1"),
    ("Obstetric risk factors", "Postpartum haemorrhage (> 1 litre or transfusion)", "1"),
    ("Obstetric risk factors", "Preterm birth < 37+0 weeks of gestation in current pregnancy", "1"),
    ("Obstetric risk factors", "Stillbirth in current pregnancy", "1"),
    ("Transient risk factors", "Any surgical procedure in pregnancy or puerperium, except immediate repair of the perineum, e.g. appendicectomy, postpartum sterilisation", "4‡"),
    ("Transient risk factors", "Hyperemesis", "3"),
    ("Transient risk factors", "Ovarian hyperstimulation syndrome", "4‡"),
    ("Transient risk factors", "Current systemic infection (requiring intravenous antibiotics or admission to hospital)", "4‡"),
    ("Transient risk factors", "Immobility, dehydration", "4‡"),
]
FOOT = [
    "* If the known low-risk thrombophilia is in a woman with a family history of VTE in a first-degree relative postpartum thromboprophylaxis should be continued for 6 weeks.",
    "‡ LMWH should be started and continued as long as the risk factor persists and for 7 days thereafter.",
    "† Fatokun TB et al., Clin Appl Throm/Hemost 2024;30 ; Butwick AJ et al., BJOG 2019;126(5):581–588 (références citées pour les catégories d'IMC).",
]
geo = []
with pdfplumber.open(os.path.join(batch, PS)) as pdf:
    for pi in (2, 3):
        for w in pdf.pages[pi].extract_words():
            geo.append((pi + 1, w["top"], w["x0"], w["text"]))


def score_on_line(label, expected):
    """Repère la ligne qui commence par les premiers mots de l'intitulé (tous sur la même ligne, dans l'ordre), puis
    prend le score imprimé le plus proche verticalement dans la colonne « Score »."""
    first = [w for w in label.split()[:4]]
    for pg, top, x0, t in geo:
        if t != first[0]:
            continue
        line = sorted((w for w in geo if w[0] == pg and abs(w[1] - top) < 2 and w[2] >= x0 and w[2] < 440), key=lambda w: w[2])
        if [w[3] for w in line[:len(first)]] != first:
            continue
        sc = sorted((abs(w[1] - top), w[3]) for w in geo if w[0] == pg and w[2] > 440 and abs(w[1] - top) <= 12 and re.fullmatch(r"\d[*‡]?", w[3]))
        if sc:
            return sc[0][1] == expected, pg
    return False, None


rows_ok, table_lines = [], []
for grp, label, score in ROWS:
    ok_label = norm(label.replace("≥", "").replace("†", "")) in norm(raw.replace("☐", ""))
    ok_score, pg = score_on_line(label, score)
    rows_ok.append(ok_label and ok_score)
    if not (ok_label and ok_score):
        print("LIGNE NON VÉRIFIÉE :", label[:60], ok_label, ok_score)
    table_lines.append(f"- [{grp}] {label} : {score}")
neg_ok.append(not score_on_line("Smoker", "2")[0] and not score_on_line("BMI ≥ 50 kg/m2†", "2")[0])
ok_tab = all(rows_ok)
chunks.append(mkchunk(d, "RCOG-GTG37A-PS-K01", "risk_group_table", "Appendix I (amended): Risk assessment for venous thromboembolism - risk factors and scores",
                      "RCOG GTG 37a, position statement (2026) - Appendix I amendée : facteurs de risque de MTEV et score de chaque facteur "
                      "(remplace l'annexe I de la GTG 37a de 2015).\n" + "\n".join(table_lines) + "\n" + "\n".join(FOOT) + "\nSeuils : "
                      + " ".join(s[3] for s in STATEMENTS if s[0] in ("A1", "A2", "A3", "A4", "A5")),
                      "p. 3, p. 4", ok_tab, [r["recommendation_id"] for r in ps_recs if r["recommendation_number"].startswith("A")],
                      {"table_title": "Appendix I: Risk assessment for venous thromboembolism (amended)", "table_rows_total": len(ROWS),
                       "cell_verification": "Intitulés retrouvés dans pdftotext ; scores lus sur la même ligne dans la géométrie pdfplumber (pages 3-4)."}))
DOSES = [("< 100 kg", "40 mg daily", "5000 units daily", "4500 units daily"),
         ("100–129 kg", "60 mg daily*", "7500 units daily", "7000 units daily*"),
         ("130–169 kg", "80 mg daily*", "10 000 units daily", "9000 units daily*"),
         ("170+ kg", "0.6 mg/kg/day*", "75 u/kg/day", "75 u/kg/day*")]
ok_doses = all(norm(" ".join(r)) in NR for r in DOSES)
chunks.append(mkchunk(d, "RCOG-GTG37A-PS-K02", "dosage_table", "Table 1. Suggested thromboprophylactic doses for antenatal and postnatal LMWH",
                      "RCOG GTG 37a, position statement (2026) - Table 1 (remplace les doses de la GTG 37a de 2015) : doses prophylactiques "
                      "d'HBPM ante- et postnatales selon le poids.\nWeight | Enoxaparin | Dalteparin | Tinzaparin (75 u/kg/day)\n"
                      + "\n".join(" | ".join(r) for r in DOSES) + "\n* May be given in two divided doses",
                      "p. 1, p. 2", ok_doses, [ps_recs[2]["recommendation_id"]],
                      {"table_title": "Suggested thromboprophylactic doses for antenatal and postnatal LMWH", "table_rows_total": len(DOSES)}))
recs += ps_recs
srcs.append({"source_document_id": d["id"], "source_society": "RCOG", "document_title": d["title"], "document_version": d["ver"],
             "publication_date": d["date"], "source_url": d["url"],
             "landing_url": "https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/reducing-the-risk-of-thrombosis-and-embolism-during-pregnancy-and-the-puerperium-green-top-guideline-no-37a/",
             "access_date": ACCESS, "sha256": sha(PS), "pages_total": 4, "language": "en",
             "status": "en vigueur : à appliquer avec la GTG 37a (2015) en attendant la mise à jour (page RCOG consultée le 29/11/2026)",
             "supersedes": "Annexe I et doses d'HBPM de la GTG 37a (2015)", "referential_annex_a_entry": "Complément de la GTG 37a citée pour OB-26",
             "strength_convention": {"note": "Position statement non gradée : énoncés recopiés tels quels, sans force de recommandation ni niveau de preuve."},
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"],
             "counts": {"records": len(ps_recs), "table_rows": len(ROWS), "not_verified": sum(r["extraction_status"] != "VERIFIED" for r in ps_recs) + (not ok_tab) + (not ok_doses)},
             "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in ps_recs) and ok_tab and ok_doses else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]


# ───────────────────────────────── XML (FIGO, Payne) ─────────────────────────────────
def load(p):
    s = open(os.path.join(batch, p), encoding="utf-8").read()
    assert "<!ENTITY" not in s
    return ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", s))


def txt(e):
    return " ".join("".join(e.itertext()).split()) if e is not None else ""


# FIGO 2021
root = load("figo_fgr_2021.xml")
FLAT = norm(" ".join("".join(root.itertext()).split()))
d = dict(id="FIGO-FGR-2021", soc="FIGO", pid="OB-52", rel=["EC-03"], dom=("Obstétrique", "Obstétrique / échographie"),
         title="FIGO (International Federation of Gynecology and Obstetrics) initiative on fetal growth: Best practice advice for screening, diagnosis, and management of fetal growth restriction",
         ver="Int J Gynecol Obstet 2021;152(Suppl 1):3-57, doi:10.1002/ijgo.13522 (PMC8252743)", date="2021-03",
         url="https://europepmc.org/article/PMC/8252743", lic=LIC_CCBY, stype="information")
box = next(b for b in root.iter("boxed-text") if txt(b.find("label")) == "Box 1")
box_text = txt(box.find("caption")) + " : " + " ".join(txt(x) for x in box if x.tag not in ("label", "caption"))
ok_box = norm(box_text) in FLAT and "late" in box_text.lower()
chunks.append(mkchunk(d, "FIGO-FGR-2021-BOX1", "definition", "Consensus-based definitions for early and late fetal growth restriction (Box 1)",
                      "FIGO 2021 - Box 1 (adapté de Gordijn et al., consensus Delphi) : " + box_text, "texte intégral XML (encadré 1)", ok_box))
t1 = next(tw for tw in root.iter("table-wrap") if txt(tw.find("label")) == "TABLE 1")
cap = txt(t1.find("caption"))
rows = [[txt(c) for c in tr if c.tag in ("td", "th")] for tr in t1.iter("tr")]
head, body = rows[0], rows[1:]
foot = txt(t1.find("table-wrap-foot"))
t1_lines = []
for i, r in enumerate(body, 1):
    ok = all(norm(c) in FLAT for c in r)
    line = " | ".join(f"{h} : {c}" for h, c in zip(head, r))
    t1_lines.append(line)
    chunks.append(mkchunk(d, f"FIGO-FGR-2021-T1-R{i}", "information_table_row", r[0], f"FIGO 2021 - Table 1 ({cap}) - {line}",
                          "texte intégral XML (tableau 1)", ok, extra={"table_title": cap, "table_row": i, "table_rows_total": len(body)}))
chunks.append(mkchunk(d, "FIGO-FGR-2021-T1", "information_table", cap, f"FIGO 2021 - Table 1 : {cap}\n" + "\n".join(t1_lines) + (f"\n{foot}" if foot else ""),
                      "texte intégral XML (tableau 1)", all(norm(c) in FLAT for r in body for c in r), extra={"table_title": cap, "table_rows_total": len(body)}))
neg_ok.append(norm(box_text.replace("3rd percentile", "5th percentile", 1)) not in FLAT)
failed.append({"source_document_id": d["id"], "element": "Texte courant, figures 1a/1b et 5 (algorithmes), tableau 2", "source_page": None,
               "status": "PARTIALLY_VERIFIED", "reason": "Seuls l'encadré 1 (définitions) et le tableau 1 (surveillance, terme et mode de naissance) sont extraits pour sourcer les scores RCIU ; le reste n'est pas transcrit.",
               "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": "FIGO", "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha("figo_fgr_2021.xml"), "pages_total": 55, "language": "en",
             "status": "publié (accès ouvert)", "referential_annex_a_entry": "Complément pour OB-52 (RCIU) : définitions et surveillance",
             "strength_convention": {"note": "Le document suit la terminologie GRADE mais l'encadré 1 et le tableau 1 ne portent pas de cotation individuelle."},
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"],
             "counts": {"chunks": 2 + len(body), "not_verified": int(not ok_box) + sum(1 for r in body if not all(norm(c) in FLAT for c in r))},
             "extraction_status": "VERIFIED" if ok_box and all(all(norm(c) in FLAT for c in r) for r in body) else "PARTIALLY_VERIFIED",
             "qc_notes": "Pas de stadification « I à IV » dans ce document (classification de Figueras et Gratacós, non incluse)."})
report[d["id"]] = srcs[-1]["counts"]

# Payne 2014 (miniPIERS)
root = load("payne_minipiers_2014.xml")
flat_txt = " ".join("".join(root.itertext()).split())
FLAT = norm(flat_txt)
d = dict(id="PAYNE-MINIPIERS-2014", soc="Groupe d'étude PIERS (Payne et al.)", pid="OB-20", rel=["OB-19"], dom=("Obstétrique", "Obstétrique"),
         title="A risk prediction model for the assessment and triage of women with hypertensive disorders of pregnancy in low-resourced settings: the miniPIERS (Pre-eclampsia Integrated Estimate of RiSk) multi-country prospective cohort study",
         ver="PLoS Med 2014;11(1):e1001589, doi:10.1371/journal.pmed.1001589 (PMC3897359)", date="2014-01",
         url="https://europepmc.org/article/PMC/3897359", lic=LIC_CCBY, stype="information")
i = flat_txt.find("The final miniPIERS equation was")
eq = flat_txt[i:flat_txt.find("dyspnoea]", i) + len("dyspnoea]")] + "."  # l'équation se termine au dernier crochet
j = flat_txt.find("A predicted probability ≥25%")
thr = flat_txt[j:re.search(r"\.(?=\s+[A-Z])", flat_txt[j:]).end() + j]  # fin de phrase, pas un point décimal
ok_p = i >= 0 and j >= 0 and norm(eq) in FLAT and norm(thr) in FLAT
chunks.append(mkchunk(d, "PAYNE-MINIPIERS-2014-MODEL", "information_text", "miniPIERS: final model equation and positive-test threshold",
                      f"Payne et al., PLOS Medicine 2014 (étude de cohorte de validation, pas une recommandation) - {eq} {thr}",
                      "texte intégral XML (Results et Abstract)", ok_p))
neg_ok.append(norm(eq.replace("−5.77", "−5.17")) not in FLAT)
failed.append({"source_document_id": d["id"], "element": "Reste de l'article (tableaux de cohorte, discussion)", "source_page": None, "status": "PARTIALLY_VERIFIED",
               "reason": "Seuls l'équation du modèle et le seuil de test positif sont extraits.", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "access_date": ACCESS, "sha256": sha("payne_minipiers_2014.xml"), "pages_total": None, "language": "en",
             "status": "publié (accès ouvert) ; étude de validation d'un modèle de prédiction, pas une recommandation de pratique",
             "referential_annex_a_entry": "Source du score miniPIERS d'Hawae Assist (OB-20)", "strength_convention": {"note": "Pas de cotation (article de recherche)."},
             "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"], "counts": {"chunks": 1, "not_verified": int(not ok_p)},
             "extraction_status": "VERIFIED" if ok_p else "PARTIALLY_VERIFIED"})
report[d["id"]] = srcs[-1]["counts"]

# ───────────────────────────────── OMS TRS 894 ─────────────────────────────────
d = dict(id="WHO-TRS894-2000", soc="OMS (WHO)", pid="OB-36", rel=["OB-04"], dom=("Obstétrique", "Nutrition / obésité"),
         title="Obesity: preventing and managing the global epidemic. Report of a WHO consultation (WHO Technical Report Series 894)",
         ver="OMS, 2000 (TRS 894, ISBN 92 4 120894 5), IRIS 10665/42330", date="2000", url=URLS["who_trs894"], lic=LIC_WHO, stype="information")
T21 = [("Underweight", "<18.50", "Low (but risk of other clinical problems increased)"), ("Normal range", "18.50–24.99", "Average"),
       ("Overweight:", "≥25.00", ""), ("Preobese", "25.00–29.99", "Increased"), ("Obese class I", "30.00–34.99", "Moderate"),
       ("Obese class II", "35.00–39.99", "Severe"), ("Obese class III", "≥40.00", "Very severe")]
# Vérification : page 9 du rapport (PDF p. 21) rendue et lue visuellement le 29/11/2026 ; l'OCR fourni par l'IRIS décale la colonne
# « risque » d'une ligne (« Preobese … Moderate ») et lit « ≥ » comme « :2: » : il n'est pas utilisé comme preuve.
chunks.append(mkchunk(d, "WHO-TRS894-2000-T2.1", "information_table", "Table 2.1 Classification of adults according to BMI",
                      "OMS, TRS 894 (2000) - Table 2.1 Classification of adults according to BMI (BMI en kg/m2 ; valeurs indépendantes de l'âge et "
                      "identiques pour les deux sexes ; la relation avec le risque de comorbidité dépend des populations, voir la note du tableau).\n"
                      "Classification | BMI | Risk of comorbidities\n" + "\n".join(" | ".join(r) for r in T21),
                      "p. 9 (PDF p. 21)", True,
                      extra={"table_title": "Classification of adults according to BMI", "table_rows_total": len(T21),
                             "verification": "Transcrit et vérifié sur le rendu de la page 9 (PDF p. 21) le 29/11/2026 ; OCR IRIS non fiable (colonnes décalées)."}))
failed.append({"source_document_id": d["id"], "element": "Reste du rapport (268 pages)", "source_page": None, "status": "PARTIALLY_VERIFIED",
               "reason": "Seul le tableau 2.1 (classes d'IMC) est transcrit, depuis le rendu de la page (PDF numérisé, OCR non fiable).", "source_url": d["url"]})
srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"],
             "source_url": d["url"], "landing_url": "https://iris.who.int/handle/10665/42330", "access_date": ACCESS, "sha256": sha("who_trs894.pdf"),
             "pages_total": 268, "language": "en", "status": "publié", "referential_annex_a_entry": "Source des classes d'IMC (OB-36)",
             "strength_convention": {"note": "Rapport technique : pas de cotation."}, "pathology_ids": [d["pid"]] + d["rel"], "licence_note": d["lic"],
             "counts": {"chunks": 1, "not_verified": 0}, "extraction_status": "VERIFIED",
             "qc_notes": "Tableau vérifié sur le rendu de la page ; l'OCR de l'IRIS décale la colonne des risques."})
report[d["id"]] = srcs[-1]["counts"]

print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoins négatifs rejetés :", all(neg_ok), neg_ok)
bad = [r["recommendation_id"] for r in recs if r["extraction_status"] != "VERIFIED"] + [c["chunk_id"] for c in chunks if c["extraction_status"] != "VERIFIED"]
print("non vérifiés :", bad or "aucun", "| total", len(recs), "recs", len(chunks), "chunks")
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
