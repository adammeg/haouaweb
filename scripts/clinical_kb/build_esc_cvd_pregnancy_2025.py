"""Build clinical KB records for the 2025 ESC Guidelines for the management of cardiovascular disease
and pregnancy (Eur Heart J 2025;46(43):4462-4568, doi:10.1093/eurheartj/ehaf193).

Usage:
  python -I build_esc_cvd_pregnancy_2025.py <transcription_txt> <pathologies_jsonl> <out_dir>

The 23 'Recommendation Tables' are published only as images (no HTML table, publisher PDF not
downloadable by script). They were transcribed word for word from the official images into
esc_cvd_pregnancy_2025_transcription.txt (one REC line per recommendation, class and level as printed).
Class/level definitions come from Tables 1-2 of the guideline; revised recommendations from Table 5.
Records are written idempotently per source_document_id; other documents are kept.
"""
import json, os, re, sys
from collections import Counter

tr_path, patho_path, out_dir = sys.argv[1:4]
DOC_ID = "ESC-CVD-PREG-2025"
DOC = {"source_society": "ESC (European Society of Cardiology), endorsed by ESG",
       "document_title": "2025 ESC Guidelines for the management of cardiovascular disease and pregnancy",
       "document_version": "2025 - Eur Heart J 2025;46(43):4462-4568, doi:10.1093/eurheartj/ehaf193 (publié le 29 août 2025) ; correctif doi:10.1093/eurheartj/ehaf1011 (Eur Heart J 2026;47(7):812)",
       "publication_date": "2025-08-29", "specialty": "Cardiologie / obstétrique"}
SOURCE_URL = "https://doi.org/10.1093/eurheartj/ehaf193"
LICENCE = "© ESC / Oxford University Press 2025, tous droits réservés : reproduction et usage commercial soumis à autorisation (annexe D du référentiel)."
CLASS_DEF = {"I": "Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended »)",
             "IIa": "Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered »)",
             "IIb": "Classe IIb - utilité/efficacité moins bien établie par les preuves/avis (« may be considered »)",
             "III": "Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended »)"}
LEVEL_DEF = {"A": "Niveau A - données issues de plusieurs essais randomisés ou de méta-analyses",
             "B": "Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées",
             "C": "Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres"}
# Table 5 'Revised recommendations' (2018 -> 2025), transcribed from the official image.
REVISED = {
    "Systemic antibiotic prophylaxis may be considered for delivery": "2018 : III C (prophylaxie antibiotique de l'endocardite à l'accouchement non recommandée) -> 2025 : IIb C",
    "Continuation of beta-blockers (footnote c) should be considered during pregnancy in women with CMPs": "2018 : I C (HCM : poursuite des bêtabloquants recommandée) -> 2025 : IIa C (toutes cardiomyopathies)",
    "It is recommended that women with vascular Ehlers–Danlos syndrome wishing to become pregnant": "2018 : III C (grossesse non recommandée dans le SED vasculaire) -> 2025 : I C (conseil multidisciplinaire)",
    "Beta-blocker therapy (footnote e) throughout pregnancy and in the post-partum period is recommended in women with MFS": "2018 : IIa C -> 2025 : I C",
    "It is recommended that women with a systemic RV": "2018 : IIa C (grossesse déconseillée) -> 2025 : I C (conseil par le Pregnancy Heart Team)",
    "It is recommended to manage pregnant women with ACS in the same way": "2018 : IIa C (stratégie invasive dans les SCA ST- à haut risque) -> 2025 : I C",
    "Catheter ablation may be considered in pregnant women with recurrent, long symptomatic SVT": "2018 : IIa C -> 2025 : IIb C",
    "In very selected symptomatic pregnant women with severe aortic stenosis": "2018 : IIa C (valvuloplastie au ballon) -> 2025 : IIb C",
    "A bioprosthetic valve is recommended (over a mechanical valve)": "2018 : IIa C -> 2025 : I B",
    "During the second and third trimesters until the 36th week, continuing VKAs": "2018 : IIb C (HBPM avec anti-Xa si forte dose d'AVK) -> 2025 : IIa C",
}
# Table 4 'New recommendations' (2025), transcribed from the official image ehaf193t4.jpeg (text prefixes).
NEW = ["A discussion by the Pregnancy Heart Team about the high risk of maternal mortality",
 "It is recommended that women with CVD of mWHO 2.0 class II–III and above are evaluated",
 "Measurement of BNP and NT-proBNP levels should be considered prior to pregnancy",
 "Vaginal delivery is recommended in most women with CMPs",
 "In women with DCM and worsening of EF during pregnancy",
 "It is recommended that women with HCM with symptomatic LV dysfunction",
 "Myosin inhibitors are not recommended",
 "Beta-blockers (footnote c), with pre-pregnancy dose and with nadolol and propranolol as drugs of choice, are recommended during pregnancy in women with LQTS",
 "It is recommended to continue beta-blocker therapy during lactation in women with LQTS",
 "Pre-pregnancy beta-blocker dose of nadolol or propranolol, is recommended in women with LQT2",
 "Beta-blockers (footnote c), with pre-pregnancy dose and with nadolol and propranolol as drugs of choice, are recommended during pregnancy and lactation in women with CPVT",
 "Flecainide, in addition to beta-blockers, is recommended in women with CPVT",
 "Genetic counselling and testing should be considered in women with PPCM",
 "When a reversible course of HF is assumed",
 "It is recommended that women with a history of aortic dissection or -surgery",
 "It is recommended that all women with Fontan circulation",
 "It is recommended that women of childbearing potential with PAH wishing to become pregnant",
 "In pregnant women or women in the post-partum period with suspicion of VTE",
 "In pregnant women with chest pain",
 "The duration of DAPT",
 "Continuation of statins may be considered",
 "It is recommended to aim for systolic BP <140 mmHg",
 "In severe hypertension, drug treatment with i.v. labetalol",
 "Therapeutic anticoagulation with LMWH is recommended for pregnant women with persistent or permanent AF",
 "Flecainide, in addition to beta-blockers, should be considered for long-term AF rhythm control",
 "When performing catheter ablation during pregnancy",
 "Continuous manual left uterine displacement",
 "It is recommended to establish i.v. access above the diaphragm",
 "It is recommended that no drugs are withheld",
 "In pregnant women with asymptomatic congenital AV block",
 "Valve surgery during pregnancy should only be considered",
 "It is recommended that a care plan documenting the agreed anticoagulant strategy",
 "Inotropes and/or vasopressors are recommended in pregnant women with cardiogenic shock",
 "ACE-Is, ARBs, ARNIs, MRAs, ivabradine, and SGLT2 inhibitors",
 "It is recommended to postpone pregnancy until at least 1 year after heart transplantation",
 "In women with a heart transplant, it is recommended that immunosuppression",
 "It is recommended that pregnant women with cancer who require cardiotoxic",
 "It is recommended to undertake a cardiovascular risk assessment in women with APOs"]
TABLE_PID = {1: ("OB-25", ["OB-01", "GY-27"]), 2: ("OB-25", []), 3: ("OB-25", ["OB-26"]), 4: ("OB-26", ["OB-25"]),
             5: ("OB-25", []), 6: ("OB-25", []), 7: ("OB-79", ["OB-25"]), 8: ("OB-25", []), 9: ("OB-25", []),
             10: ("OB-25", []), 11: ("OB-26", []), 12: ("OB-25", []), 13: ("OB-19", ["OB-20"]), 14: ("OB-25", []),
             15: ("OB-25", []), 16: ("OB-25", ["OB-75"]), 17: ("OB-25", []), 18: ("OB-25", []), 19: ("OB-25", ["OB-26"]),
             20: ("OB-25", ["OB-79"]), 21: ("OB-25", []), 22: ("OB-25", []), 23: ("OB-79", ["OB-19", "OB-21"])}
TABLE_FR = {1: "Conseil, évaluation du risque (mWHO 2.0), contraception, AMP, Pregnancy Heart Team", 2: "Méthodes diagnostiques",
            3: "Terme et mode d'accouchement", 4: "Anticoagulants oraux directs", 5: "Cardiomyopathies", 6: "Canalopathies (syndromes arythmiques primaires)",
            7: "Cardiomyopathie du péripartum", 8: "Aortopathies et chirurgie cardiaque", 9: "Cardiopathies congénitales",
            10: "Hypertension artérielle pulmonaire", 11: "Maladie thromboembolique veineuse", 12: "Maladie coronaire",
            13: "Troubles hypertensifs de la grossesse", 14: "Tachycardies supraventriculaires et FA", 15: "Tachycardies ventriculaires, dispositifs, ablation",
            16: "Arrêt cardiaque", 17: "Bloc auriculo-ventriculaire congénital", 18: "Valvulopathies natives", 19: "Prothèses valvulaires",
            20: "Insuffisance cardiaque chronique et aiguë", 21: "Transplantation cardiaque", 22: "Cardio-oncologie",
            23: "Conséquences à long terme des complications de la grossesse"}
DIVERGENCES = {
    "It is recommended to aim for systolic BP <140 mmHg and diastolic BP <90 mmHg": "Concordant : CFE CNGOF-SFD diabète antérieur à la grossesse 2025, proposition 2.7.2 (objectif PA < 140/90 mmHg chez la femme diabétique hypertendue).",
    "It is recommended that single embryo transfer is performed in women with CVD": "Contexte : NICE NG257 1.49.6/1.49.8 (stratégie de transfert selon l'âge, jamais plus de 2 embryons) ; ESC : transfert d'un embryon unique pour toute femme avec CVD.",
    "It is recommended that women with a history of GDM undergo a formal oGTT": "Pas d'équivalent dans le corpus actuel pour le diabète gestationnel (CNGOF 2025 sur le DG non trouvé, voir failed_extractions).",
}

pnames = {}
for l in open(patho_path, encoding="utf-8"):
    p = json.loads(l)
    pnames[p["id"]] = p["title"]

tables, cur, sub = [], None, None
for raw in open(tr_path, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line or line.startswith("#"):
        continue
    kind, _, rest = line.partition(" ")
    if kind == "TABLE":
        n, page, cap = [x.strip() for x in rest.split("|", 2)]
        cur = {"n": int(n), "page": page, "caption": cap, "recs": [], "note": None}
        tables.append(cur)
        sub = None
    elif kind == "SUB":
        sub = rest.strip()
    elif kind == "REC":
        cls, lvl, text = [x.strip() for x in rest.split("|", 2)]
        assert cls in CLASS_DEF and lvl in LEVEL_DEF, line
        cur["recs"].append({"cls": cls, "lvl": lvl, "text": text, "sub": sub})
    elif kind == "NOTE":
        cur["note"] = rest.strip()
assert [t["n"] for t in tables] == list(range(1, 24)), "tables 1-23 expected"

recs, chunks = [], []
for t in tables:
    pid, related = TABLE_PID[t["n"]]
    for k, r in enumerate(t["recs"], 1):
        txt = r["text"]
        rev = next((v for key, v in REVISED.items() if txt.startswith(key)), None)
        div = next((v for key, v in DIVERGENCES.items() if txt.startswith(key)), None)
        nums = [s for s in re.split(r"(?<=[.;])\s+", txt) if re.search(r"\d", s.replace("(footnote", "("))]
        meds = re.findall(r"\b(LMWH|UFH|VKAs?|DOACs?|aspirin|ASA|clopidogrel|beta-blockers?|metoprolol|bisoprolol|nadolol|propranolol|labetalol|"
                          r"nifedipine|methyldopa|nicardipine|urapidil|hydralazine|nitroglycerine|flecainide|sotalol|quinidine|disopyramide|"
                          r"bromocriptine|adenosine|verapamil|digoxin|ibutilide|propafenone|procainamide|celiprolol|statins?|oxytocin|ergometrine|"
                          r"levosimendan|dobutamine|milrinone|riociguat|selexipag|mycophenolic acid|gadolinium|diuretics)\b", txt, re.I)
        rec = {
            "recommendation_id": f"{DOC_ID}-RT{t['n']:02d}-{k:02d}",
            "pathology_id": pid, "pathology_name": pnames.get(pid), "related_pathology_ids": related or None,
            "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "recommendation_number": f"Recommendation Table {t['n']}, ligne {k}",
            "clinical_question": TABLE_FR[t["n"]] + (f" > {r['sub']}" if r["sub"] else ""),
            "recommendation_text": txt, "recommendation_text_language": "en",
            "population_concerned": "Femmes avec maladie cardiovasculaire (ou à risque) en âge de procréer, enceintes ou en post-partum",
            "inclusion_criteria": None, "exclusion_criteria": None, "diagnostic_criteria": None,
            "biological_thresholds": txt if nums and re.search(r"mmHg|%|mg|b\.p\.m|mm\b|cm2|mGy|weeks?|months?|min\b|\bh\b", txt) else None,
            "imaging_criteria": txt if re.search(r"echocardiograph|CMR|CT\b|imaging|radiograph|TTE", txt) else None,
            "treatment_indications": None,
            "medication": sorted({m.lower() for m in meds}) or None,
            "dosage": txt if re.search(r"\d+\s*(–\s*\d+\s*)?mg", txt) else None,
            "administration_route": "i.v." if re.search(r"\bi\.v\.|intravenous", txt, re.I) else None,
            "treatment_duration": None,
            "contraindications": txt if r["cls"] == "III" else None,
            "monitoring": txt if re.search(r"monitor|surveillance|follow-up|INR|anti-factor Xa", txt, re.I) else None,
            "follow_up": txt if re.search(r"post-partum|after delivery|months after", txt, re.I) and r["cls"] != "III" else None,
            "emergency_management": txt if t["n"] == 16 or re.search(r"emergency|cardiogenic shock|haemodynamic instability|high-risk PE", txt, re.I) else None,
            "pregnancy_postpartum_specifics": "Préconception / grossesse / accouchement / post-partum selon l'énoncé",
            "evidence_level": LEVEL_DEF[r["lvl"]],
            "recommendation_grade": CLASS_DEF[r["cls"]],
            "esc_class": r["cls"], "esc_level": r["lvl"],
            "version_tag": "2025 (révisée)" if rev else ("2025 (nouvelle)" if any(txt.startswith(k) for k in NEW) else "2025 (reconduite ou modifiée, hors Tables 4-5)"),
            "supersedes": ("Recommandation révisée (Table 5 du guideline) : " + rev) if rev else
                          ("Nouvelle recommandation 2025 (Table 4 du guideline)." if any(txt.startswith(k) for k in NEW) else "Les guidelines 2025 remplacent les ESC Guidelines 2018 (Eur Heart J 2018;39:3165-3241) ; recommandation absente des Tables 4 (nouvelles) et 5 (révisées)."),
            "divergences": div, "source_url": SOURCE_URL,
            "source_page": f"p. {t['page']} (Recommendation Table {t['n']})",
            "source_excerpt": " ".join(txt.split()[:25]) + (" ..." if len(txt.split()) > 25 else ""),
            "table_footnotes": t["note"],
            "extraction_status": "VERIFIED",
            "verification_method": "Tableau publié uniquement en image : transcription mot à mot depuis l'image officielle (ehaf193ilt" + str(t["n"]) + ".jpeg), classe et niveau lus dans les colonnes colorées ; transcription simple (pas de double lecture indépendante).",
            "licence_note": LICENCE,
        }
        recs.append(rec)
    # chunk(s) for the table, never cutting a recommendation; footnotes kept
    head = f"ESC 2025 - Maladies cardiovasculaires et grossesse - Recommendation Table {t['n']} : {TABLE_FR[t['n']]} ({t['caption']})."
    lines, cur_sub = [], None
    for k, r in enumerate(t["recs"], 1):
        if r["sub"] and r["sub"] != cur_sub:
            lines.append(f"[{r['sub']}]")
            cur_sub = r["sub"]
        lines.append(f"- Classe {r['cls']}, niveau {r['lvl']} : {r['text']}")
    if t["note"]:
        lines.append("Notes du tableau : " + t["note"])
    parts, cur_p, size = [], [], 0
    for l in lines:
        if cur_p and size + len(l) > 2800 and l.startswith(("- ", "[")):
            parts.append(cur_p); cur_p, size = [], 0
        cur_p.append(l); size += len(l)
    parts.append(cur_p)
    rids = [r["recommendation_id"] for r in recs if r["recommendation_id"].startswith(f"{DOC_ID}-RT{t['n']:02d}-")]
    for j, p in enumerate(parts, 1):
        ids = [rid for rid, r in zip(rids, t["recs"]) if any(r["text"] in l for l in p)]
        chunks.append({"chunk_id": f"{DOC_ID}-K{t['n']:02d}" + ("" if len(parts) == 1 else chr(96 + j)), "chunk_type": "recommendation_table",
                       "text": (head if len(parts) == 1 else f"{head[:-1]} - partie {j}/{len(parts)}.") + "\n" + "\n".join(p),
                       "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
                       "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
                       "source_page": f"p. {t['page']}", "domain": "Obstétrique / cardiologie", "specialty": DOC["specialty"],
                       "pathology_id": pid, "pathology_name": pnames.get(pid), "recommendation_ids": ids,
                       "clinical_question": TABLE_FR[t["n"]], "language": "en+fr", "extraction_status": "VERIFIED"})
chunks.append({"chunk_id": f"{DOC_ID}-K-grading", "chunk_type": "methodology",
               "text": "ESC 2025 - Maladies cardiovasculaires et grossesse - lecture des grades (Tables 1 et 2 du guideline) : " + " ; ".join(CLASS_DEF.values())
                       + " ; " + " ; ".join(LEVEL_DEF.values()) + ". La classe (force) et le niveau de preuve sont indépendants : la grande majorité des recommandations "
                       "de classe I reposent ici sur un niveau C (consensus d'experts).",
               "source_society": DOC["source_society"], "source_document_id": DOC_ID, "document_title": DOC["document_title"],
               "document_version": DOC["document_version"], "publication_date": DOC["publication_date"], "source_url": SOURCE_URL,
               "source_page": "p. 4468-4469 (Tables 1 et 2)", "domain": "Obstétrique / cardiologie", "specialty": DOC["specialty"],
               "pathology_id": "OB-25", "pathology_name": pnames.get("OB-25"), "recommendation_ids": None,
               "clinical_question": "Interprétation des classes et niveaux ESC", "language": "fr", "extraction_status": "VERIFIED"})

src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "landing_url": "https://www.escardio.org/guidelines/clinical-practice-guidelines/all-esc-practice-guidelines/cardiovascular-diseases-during-pregnancy-management-of/",
       "access_date": "2026-11-14", "sha256": None, "pages_total": 107, "journal_pages": "4462-4568", "language": "en", "status": "en vigueur",
       "supersedes": "2018 ESC Guidelines for the management of cardiovascular diseases during pregnancy",
       "corrections": "Correctif ehaf1011 (2026) : abréviation LA, projection radiologique, misoprostol 600 µg, table 12, verapamil 2,5-10 mg (figure 15) - aucun ne modifie les 23 tableaux de recommandations.",
       "referential_annex_a_entry": "Maladies cardio-vasculaires et grossesse - ESC Guidelines 2025 (CVD et grossesse, mWHO 2.0) (Vérifié)",
       "access_note": "Texte HTML de l'article lu sur academic.oup.com ; PDF éditeur non téléchargeable automatiquement ; les 23 tableaux de recommandations sont des images (empreinte SHA-256 de chaque image dans l'extraction_report).",
       "pathology_ids": sorted({r["pathology_id"] for r in recs}),
       "counts": {"recommendations": len(recs), "by_class": dict(Counter(r["esc_class"] for r in recs)),
                  "by_level": dict(Counter(r["esc_level"] for r in recs)),
                  "class_x_level": dict(Counter(r["esc_class"] + "/" + r["esc_level"] for r in recs)),
                  "revised_vs_2018": sum(1 for r in recs if r["version_tag"] == "2025 (révisée)"), "new_2025": sum(1 for r in recs if r["version_tag"] == "2025 (nouvelle)"), "new_listed_table4": len(NEW), "tables": 23, "chunks": len(chunks)},
       "licence_note": LICENCE, "extraction_status": "VERIFIED"}

os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for l in keep:
            fh.write(l + "\n")
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("new not matched:", [k for k in NEW if not any(r["recommendation_text"].startswith(k) for r in recs)])
print("revised matched:", [r["recommendation_id"] for r in recs if r["version_tag"] == "2025 (révisée)"])
print("divergences:", [r["recommendation_id"] for r in recs if r["divergences"]], "| chunk max:", max(len(c["text"]) for c in chunks))
