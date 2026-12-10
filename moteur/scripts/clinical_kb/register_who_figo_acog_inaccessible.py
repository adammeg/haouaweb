"""Register the FIGO / ACOG documents cited by the referential that could not be obtained in open access (19/11/2026).
Nothing is extracted for them. Usage: python -I register_who_figo_acog_inaccessible.py <out_dir>"""
import json, os, sys
out = sys.argv[1]
ACOG_REASON = ("Sur acog.org, le texte intégral est réservé aux membres (« Full Member Benefit ») ; le PDF est publié dans "
               "Obstetrics & Gynecology (journals.lww.com), dont le site présente une vérification anti-robot (non contournée). Rien n'a été extrait.")
ACOG = [("OB-03", "ACOG/SMFM Obstetric Care Consensus No. 11 – Pregnancy at Age 35 Years or Older (2022)"),
        ("OB-04", "ACOG PB 230 – Obesity in Pregnancy (2021) ; ACOG CO 804 – Physical Activity and Exercise During Pregnancy and the Postpartum Period (2020)"),
        ("OB-06", "ACOG CO 807 – Tobacco and Nicotine Cessation During Pregnancy (2020) ; Clinical Consensus No. 10 – Cannabis ; CO 711 – Opioid Use Disorder"),
        ("OB-07", "ACOG CO 723 – Diagnostic Imaging During Pregnancy and Lactation (2017) ; CO 775 – Nonobstetric Surgery During Pregnancy (2019)"),
        ("OB-08", "ACOG PB 226 – Screening for Fetal Chromosomal Abnormalities (2020)"),
        ("OB-10", "ACOG CO 690 – Carrier Screening in the Age of Genomic Medicine (2017)"),
        ("OB-18", "ACOG PB 189 – Nausea and Vomiting of Pregnancy (2018, réaffirmé 2024)"),
        ("OB-28", "ACOG PB 233 – Anemia in Pregnancy (2021)"),
        ("OB-40", "ACOG PB 151 – CMV, parvovirus B19, varicella zoster and toxoplasmosis in pregnancy (2015)"),
        ("OB-43", "ACOG PB 220 – Management of Genital Herpes in Pregnancy (2020)"),
        ("OB-53", "ACOG PB 216 – Macrosomia (2020)"),
        ("GY-02", "ACOG CO 651 – Menstruation in Girls and Adolescents (2015)"),
        ("GY-03", "ACOG CO 760 – Dysmenorrhea and Endometriosis in the Adolescent (2018)"),
        ("GY-15", "ACOG CO 800 – Hysteroscopy (2020) ; CO 444 – Choosing the Route of Hysterectomy for Benign Disease (2009)"),
        ("GY-18", "ACOG CO 673 – Persistent Vulvar Pain (2016)"),
        ("GY-20", "ACOG PB 215 – Vaginitis in Nonpregnant Patients (2020)"),
        ("GY-28", "ACOG PB 208 – Benefits and Risks of Sterilization (2019)"),
        ("GY-30", "ACOG PB 213 – Female Sexual Dysfunction (2019)"),
        ("GY-42", "ACOG CO 783 – Adnexal Torsion in Adolescents (2019)"),
        ("ON-10", "ACOG PB 182 – Hereditary Breast and Ovarian Cancer Syndrome (2017)"),
        ("EC-04", "ACOG PB 229 – Antepartum Fetal Surveillance (2021)")]
ROWS = [{"source_document_id": f"ACOG-{pid}", "element": doc + f" (référentiel : {pid})", "status": "INACCESSIBLE", "pathology_id": pid,
         "reason": ACOG_REASON, "action_needed": "Déposer le PDF (licence détenue par le projet) dans data/clinical_kb/sources/_who_figo_batch/, puis relancer.",
         "source_url": "https://www.acog.org/clinical/clinical-guidance", "access_date": "2026-11-19"} for pid, doc in ACOG]
ROWS += [
    {"source_document_id": "FIGO-PAS-2018", "element": "FIGO consensus guidelines on placenta accreta spectrum disorders (5 articles, IJGO 2018;140:261-298) (référentiel : OB-50)",
     "status": "INACCESSIBLE", "pathology_id": "OB-50",
     "reason": "Articles non déposés dans PMC ; site de l'éditeur (Wiley) protégé par une vérification anti-robot (non contournée). Rien n'a été extrait.",
     "action_needed": "Déposer les 5 PDF (doi 10.1002/ijgo.12406 à 12410), puis relancer.", "source_url": "https://doi.org/10.1002/ijgo.12406", "access_date": "2026-11-19"},
    {"source_document_id": "FIGO-FGR-2021", "element": "FIGO initiative on fetal growth: best practice advice for screening, diagnosis, and management of FGR (IJGO 2021;152 Suppl 1:3-57) (référentiel : EC-03)",
     "status": "INACCESSIBLE", "pathology_id": "EC-03",
     "reason": ("Texte intégral libre (PMC8252743, CC BY) mais les encadrés « Recommendations » y sont des images ; le PDF PMC est derrière une page à "
                "défi anti-robot (proof-of-work) et les images Europe PMC renvoient 403 : non contournés. Rien n'a été extrait (les recommandations ne "
                "peuvent pas être lues en texte)."),
     "action_needed": "Déposer le PDF de l'article (doi 10.1002/ijgo.13522), puis relancer.", "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8252743/", "access_date": "2026-11-19"},
]
path = os.path.join(out, "failed_extractions.jsonl")
ids = {r["source_document_id"] for r in ROWS}
keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l)["source_document_id"] not in ids]
with open(path, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for r in ROWS:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(ROWS), "entrées ;", len(keep) + len(ROWS), "au total")
