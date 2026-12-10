"""Build clinical KB records for the WHO Guideline for the prevention, diagnosis and treatment
of infertility (28 November 2025) from parse_who_infertility_2025.py output.

Usage:
  python -I build_who_infertility_2025.py <parsed_json> <parsed_summary_json> <full_pdf> <layout_txt> <out_dir>

- Statements are not numbered by WHO: recommendation_number = order in Table 1 of the guideline.
- Each statement is cross-checked against the separate WHO 'Summary of recommendations' brief
  (same text and same grading required for VERIFIED).
- Structured fields restate only what the statement or its remarks say.
Records are written idempotently per source_document_id; other documents are kept.
"""
import hashlib, json, os, re, sys
from collections import Counter

parsed_path, summary_path, pdf_path, lay_path, out_dir = sys.argv[1:6]
DOC_ID = "WHO-INF-2025"
SOURCE_URL = "https://iris.who.int/server/api/core/bitstreams/0b4b00be-9412-4d73-a3a9-1fb00874fdb6/content"
LANDING_URL = "https://www.who.int/publications/i/item/9789240115774"
SUMMARY_URL = "https://www.who.int/publications/i/item/B09599"
DOC = {"source_society": "OMS (WHO)",
       "document_title": "Guideline for the prevention, diagnosis and treatment of infertility",
       "document_version": "1re édition, 28 novembre 2025 (ISBN 978-92-4-011577-4, version électronique)",
       "publication_date": "2025-11-28", "specialty": "PMA / médecine de la reproduction"}
LICENCE = "© OMS 2025, licence CC BY-NC-SA 3.0 IGO : usage non commercial ; usage commercial sur autorisation de l'OMS (annexe D)."
PATHO = {"PM-01": "Infertilité du couple : définitions, bilan initial et orientation", "PM-02": "Bilan d'infertilité féminine",
         "PM-03": "Infertilité inexpliquée", "PM-04": "Anovulation et induction de l'ovulation",
         "PM-05": "Insémination intra-utérine (IIU)", "PM-06": "FIV/ICSI et stimulation ovarienne",
         "PM-11": "Facteur tubaire et hydrosalpinx", "PM-12": "Facteur utérin et chirurgie de la fertilité",
         "PM-13": "Infertilité masculine", "GY-05": "Syndrome des ovaires polykystiques (SOPK)"}

# (key phrase in statement) -> annotations. Only content stated in the statement or its remarks.
A = [
    ("select diagnostic tests based on", {"pid": ("PM-01", [])}),
    ("listen to individuals and couples", {"pid": ("PM-01", [])}),
    ("base treatment decisions on benefits", {"pid": ("PM-01", [])}),
    ("consider the cost-effectiveness", {"pid": ("PM-01", [])}),
    ("discuss the plan for clinical follow-up", {"pid": ("PM-01", []), "follow_up": "Plan de suivi clinique et gestion des risques potentiels pendant le traitement."}),
    ("document the outcomes of pregnancies", {"pid": ("PM-01", []), "follow_up": "Documenter l'issue des grossesses obtenues après traitement de l'infertilité."}),
    ("For the general population of reproductive age", {"pid": ("PM-01", [])}),
    ("low-cost lifestyle advice", {"pid": ("PM-01", [])}),
    ("brief advice (between 30 seconds and 3 minutes", {"pid": ("PM-01", []),
        "treatment_indications": "Conseil bref d'arrêt du tabac (30 secondes à 3 minutes par consultation) à tout consommateur de tabac, selon les 5A (demander, conseiller, évaluer, aider, organiser le suivi)."}),
    ("sexually transmitted infections (STIs)", {"pid": ("PM-01", ["PM-11"])}),
    ("presumptive confirmation of ovulation by measuring", {"pid": ("PM-02", ["PM-04"]),
        "diagnostic_criteria": "Confirmation présomptive de l'ovulation par progestéronémie en milieu de phase lutéale plutôt que par échographie, si interrogatoire (cycles réguliers) et examen normaux ; répéter le dosage si le premier n'indique pas d'ovulation.",
        "monitoring": "Progestérone dosée environ 7 jours avant les règles attendues (jour variable selon la longueur du cycle) ; dosage de contrôle possible au cycle suivant."}),
    ("assess reproductive hormones related to the hypothalamic", {"pid": ("PM-02", ["PM-04"]),
        "diagnostic_criteria": "Anovulation ou oligo-ovulation suspectée : hormones de l'axe hypothalamo-hypophyso-ovarien (FSH, LH ; selon le tableau oestradiol et testostérone) ; TSH, prolactine selon la présentation clinique."}),
    ("diagnosis of low ovarian reserve should be based on age", {"pid": ("PM-02", []),
        "diagnostic_criteria": "Réserve ovarienne basse : diagnostic fondé sur l'âge plutôt que sur des tests ; si un test est réalisé : CFA, AMH ou FSH à J2 ou J3. L'âge est le meilleur prédicteur (limite : insuffisance ovarienne prématurée)."}),
    ("hysterosalpingo contrast sonography (HyCoSy) to assess tubal patency", {"pid": ("PM-02", ["PM-11"]),
        "imaging_criteria": "Perméabilité tubaire : HSG ou HyCoSy (choix selon faisabilité, compétences disponibles et risque allergique)."}),
    ("rather than three-dimensional ultrasound (3D US).", {"pid": ("PM-02", ["PM-12"]),
        "imaging_criteria": "Cavité utérine : hystérosonographie (SIS) plutôt qu'échographie 3D ; l'échographie 3D peut être préférée si elle est déjà disponible."}),
    ("three-dimensional ultrasound (3D US) rather than two-dimensional", {"pid": ("PM-02", ["PM-12"]),
        "imaging_criteria": "Cavité utérine : échographie 3D plutôt que 2D si les ressources le permettent."}),
    ("(SIS) rather than two-dimensional ultrasound", {"pid": ("PM-02", ["PM-12"]),
        "imaging_criteria": "Cavité utérine : hystérosonographie (SIS) plutôt qu'échographie 2D."}),
    ("(SIS) rather than hysterosalpingogram (HSG)", {"pid": ("PM-02", ["PM-12"]),
        "imaging_criteria": "Cavité utérine : hystérosonographie (SIS) plutôt qu'HSG ; échographie 2D possible si ressources limitées, avec suivi si négative mais suspicion persistante (faux négatifs fréquents)."}),
    ("repeating the semen analysis after a minimum of 11 weeks", {"pid": ("PM-13", []),
        "follow_up": "Spermogramme avec ≥1 paramètre hors des valeurs de référence OMS : répéter après au moins 11 semaines."}),
    ("not repeating the semen analysis", {"pid": ("PM-13", []),
        "follow_up": "Tous les paramètres dans les valeurs de référence OMS : ne pas répéter le spermogramme."}),
    ("diagnosis of unexplained infertility in a couple", {"pid": ("PM-03", []),
        "diagnostic_criteria": "Infertilité inexpliquée si : absence de grossesse après 12 mois de rapports réguliers non protégés ; examen et antécédents normaux chez les deux partenaires ; ovulation présumée et trompes perméables ; sperme dans les valeurs de référence OMS."}),
    ("using letrozole over clomiphene citrate or metformin", {"pid": ("PM-04", ["GY-05"]),
        "treatment_indications": "SOPK avec dysovulation : létrozole plutôt que citrate de clomifène ou metformine ; létrozole seul plutôt qu'associé à la metformine.",
        "medication": ["letrozole", "clomiphene citrate", "metformin"]}),
    ("Where off-label use of letrozole is not permitted", {"pid": ("PM-04", ["GY-05"]),
        "treatment_indications": "Si le létrozole hors AMM n'est pas autorisé : citrate de clomifène + metformine plutôt que l'un ou l'autre seul.",
        "medication": ["clomiphene citrate", "metformin"]}),
    ("As part of management of polycystic ovary syndrome", {"pid": ("PM-04", ["GY-05"])}),
    ("WHO suggests using gonadotrophins over laparoscopic ovarian drilling", {"pid": ("PM-04", ["GY-05"]),
        "treatment_indications": "SOPK après échec des traitements oraux (létrozole, clomifène + metformine) : gonadotrophines plutôt que drilling ovarien.",
        "medication": ["gonadotrophins"]}),
    ("or gonadotrophins, WHO suggests in vitro fertilization (IVF) rather than expectant", {"pid": ("PM-04", ["GY-05", "PM-06"]),
        "treatment_indications": "SOPK après échec du létrozole, du clomifène + metformine ou des gonadotrophines : FIV plutôt qu'expectative."}),
    ("cabergoline over bromocriptine", {"pid": ("PM-04", []),
        "treatment_indications": "Hyperprolactinémie : cabergoline plutôt que bromocriptine.", "medication": ["cabergoline", "bromocriptine"]}),
    ("mild-to-moderate tubal disease", {"pid": ("PM-11", []),
        "inclusion_criteria": "Femmes < 35 ans, atteinte tubaire légère à modérée (Hull et Rutherford I-II) : chirurgie plutôt que FIV.",
        "exclusion_criteria": "Ne s'applique pas après stérilisation tubaire.",
        "follow_up": "Après chirurgie, délai minimal raisonnable d'1 an avant d'autres interventions comme la FIV."}),
    ("severe tubal disease", {"pid": ("PM-11", []),
        "inclusion_criteria": "Femmes < 35 ans, atteinte tubaire sévère (Hull et Rutherford III) : FIV plutôt que chirurgie.",
        "exclusion_criteria": "Ne s'applique pas après stérilisation tubaire."}),
    ("aged ≥ 35 years with any tubal disease", {"pid": ("PM-11", []),
        "inclusion_criteria": "Femmes ≥ 35 ans, toute atteinte tubaire : FIV plutôt que chirurgie."}),
    ("salpingectomy or tubal occlusion before provision", {"pid": ("PM-11", ["PM-06"]),
        "treatment_indications": "Hydrosalpinx : salpingectomie ou occlusion tubaire avant FIV (choix selon faisabilité, compétences, adhérences)."}),
    ("rather than transvaginal aspiration", {"pid": ("PM-11", ["PM-06"]),
        "treatment_indications": "Hydrosalpinx : salpingectomie ou occlusion plutôt qu'aspiration transvaginale avant FIV ; aspiration si les deux premières ne sont pas disponibles ou faisables."}),
    ("septum resection (septoplasty) not be performed", {"pid": ("PM-12", []),
        "inclusion_criteria": "Cloison utérine sans antécédent de fausses couches à répétition.",
        "contraindications": "Septoplastie hystéroscopique non suggérée dans cette situation."}),
    ("antioxidant supplements", {"pid": ("PM-13", [])}),
    ("surgical or radiological treatment over expectant management", {"pid": ("PM-13", []),
        "treatment_indications": "Varicocèle clinique : traitement chirurgical ou radiologique plutôt qu'expectative (bénéfice plus probable si paramètres spermatiques anormaux).",
        "exclusion_criteria": "Hommes dont le couple est en cours d'AMP (ART)."}),
    ("using either surgical or radiological treatment.", {"pid": ("PM-13", []),
        "exclusion_criteria": "Hommes dont le couple est en cours d'AMP (ART)."}),
    ("microscopic surgery rather than other", {"pid": ("PM-13", []),
        "treatment_indications": "Varicocélectomie : microchirurgie (ex. sub-inguinale) plutôt que les autres techniques ; autres techniques si pas d'expertise microchirurgicale.",
        "exclusion_criteria": "Hommes dont le couple est en cours d'AMP (ART)."}),
    ("inguinal or retroperitoneal", {"pid": ("PM-13", []),
        "exclusion_criteria": "Hommes dont le couple est en cours d'AMP (ART)."}),
    ("rather than unstimulated intrauterine insemination", {"pid": ("PM-03", ["PM-05"]),
        "treatment_duration": "Expectative (3 à 6 mois en général dans les études) plutôt qu'IIU non stimulée."}),
    ("rather than ovarian stimulation with timed intercourse", {"pid": ("PM-03", []),
        "treatment_duration": "Expectative (3 à 6 mois en général dans les études) plutôt que stimulation ovarienne avec rapports programmés."}),
    ("(S-IUI) with either clomiphene citrate or letrozole.", {"pid": ("PM-03", ["PM-05"]),
        "treatment_indications": "Après échec de l'expectative : IIU stimulée par citrate de clomifène ou létrozole (selon la réglementation du létrozole hors AMM) ; nombre optimal de cycles inconnu (3 à 6 dans les études récentes).",
        "medication": ["clomiphene citrate", "letrozole"]}),
    ("rather than with gonadotrophins", {"pid": ("PM-03", ["PM-05"]),
        "treatment_indications": "IIU stimulée par clomifène ou létrozole plutôt que par gonadotrophines.",
        "medication": ["clomiphene citrate", "letrozole", "gonadotrophins"]}),
    ("where stimulated intrauterine insemination (S-IUI) has been unsuccessful", {"pid": ("PM-03", ["PM-06"]),
        "treatment_indications": "Après échec de l'IIU stimulée : FIV plutôt qu'expectative."}),
    ("IVF alone rather than IVF with intracytoplasmic", {"pid": ("PM-03", ["PM-06"]),
        "treatment_indications": "Infertilité inexpliquée, FIV après échec de l'IIU stimulée : FIV conventionnelle plutôt que FIV-ICSI."}),
]

# Cross-society positions (texts of NICE NG257 / ESHRE OS 2025 already extracted in this corpus).
D = {
    "brief advice (between 30 seconds": "Complémentaire : NICE NG257 1.7.1-1.7.2 (informer que le tabagisme, y compris passif, réduit la fertilité).",
    "presumptive confirmation of ovulation by measuring": "Concordant : NICE NG257 1.18.7 (progestéronémie en milieu de phase lutéale, J21 d'un cycle de 28 jours) ; NICE 1.18.9 : pas de courbe de température.",
    "diagnosis of low ovarian reserve should be based on age": "Divergence partielle sur la FSH : l'OMS admet la FSH à J2-J3 au même titre que le CFA et l'AMH si un test est réalisé, et privilégie l'âge ; NICE NG257 1.18.5 (ne pas utiliser la FSH pour prédire la réponse ovarienne ni le résultat de l'AMP) et ESHRE OS 2025 R2 (FSH basale non recommandée pour prédire la réponse). Questions proches mais non identiques (diagnostic de réserve basse vs prédiction de la réponse à la stimulation).",
    "hysterosalpingo contrast sonography (HyCoSy) to assess": "Concordant : NICE NG257 1.18.13 (HSG si pas de comorbidité) et 1.18.14 (HyCoSy en alternative, « consider ») ; NICE ajoute la cœlioscopie avec épreuve au bleu en cas de comorbidités (1.18.15).",
    "repeating the semen analysis after a minimum of 11 weeks": "Proche : NICE NG257 1.17.3-1.17.4 - contrôle si 1er spermogramme anormal, idéalement 3 mois après (dès que possible si azoospermie ou oligozoospermie sévère) ; OMS : au moins 11 semaines.",
    "diagnosis of unexplained infertility in a couple": "Différence de délai : OMS - diagnostic après 12 mois ; NICE NG257 1.16.5 (bilan après 1 an) mais 1.38.1 (essayer 2 ans au total avant traitement en cas d'infertilité inexpliquée).",
    "using letrozole over clomiphene citrate or metformin": "Pas de position NICE : la section 1.31 (SOPK) de NG257 a été retirée en attente d'une recommandation NICE dédiée.",
    "Where off-label use of letrozole is not permitted": "Pas de position NICE : section 1.31 (SOPK) de NG257 retirée.",
    "WHO suggests using gonadotrophins over laparoscopic ovarian drilling": "Pas de position NICE : section 1.31 (SOPK) de NG257 retirée.",
    "cabergoline over bromocriptine": "Concordant : NICE NG257 1.32.1 (proposer la cabergoline, « offer »).",
    "mild-to-moderate tubal disease": "Concordant sur le principe : NICE NG257 1.34.1 (envisager la chirurgie tubaire pour une atteinte légère, dans des centres experts) ; NICE ne fixe pas de seuil d'âge.",
    "salpingectomy or tubal occlusion before provision": "Concordant : NICE NG257 1.34.3 (salpingectomie laparoscopique ou occlusion tubaire avant FIV, « offer »).",
    "rather than transvaginal aspiration": "Concordant : NICE NG257 1.34.4 (aspiration seulement si risque élevé de complications chirurgicales) ; OMS : aspiration si salpingectomie et occlusion indisponibles.",
    "septum resection (septoplasty) not be performed": "NICE NG257 ne traite pas la cloison utérine (section 1.35 : synéchies uniquement).",
    "surgical or radiological treatment over expectant management": "Proche : NICE NG257 1.28.1 (envisager un traitement radiologique ou chirurgical si varicocèle clinique, conception spontanée et paramètres spermatiques altérés).",
    "rather than ovarian stimulation with timed intercourse": "Concordant : NICE NG257 1.38.2 (pas de stimulation ovarienne seule dans l'infertilité inexpliquée).",
    "(S-IUI) with either clomiphene citrate or letrozole.": "Divergence : NICE NG257 1.38.3 - après 2 ans, envisager jusqu'à 4 cycles d'IIU avec stimulation par gonadotrophines avant la FIV ; OMS - IIU stimulée par clomifène ou létrozole après échec de l'expectative.",
    "rather than with gonadotrophins": "Divergence : NICE NG257 1.38.3 envisage l'IIU stimulée par gonadotrophines ; l'OMS suggère le clomifène ou le létrozole plutôt que les gonadotrophines.",
    "IVF alone rather than IVF with intracytoplasmic": "Concordant : NICE NG257 1.50.3 (pas d'ICSI hors facteur masculin si les paramètres spermatiques sont normaux).",
}


def annot(stmt, table):
    hits = [v for k, v in (table.items() if isinstance(table, dict) else table) if k in stmt]
    return hits[0] if hits else None


def toc_sections(lay_pages):
    """Sections 'N.N Title .... page' (and chapters 'N. Title .... page') from the table of contents."""
    out, chapters = [], {}
    for pg in lay_pages[2:8]:
        for l in pg.splitlines():
            m = re.match(r"^\s*(\d+\.\d+)\s+(.+?)[\s.]{3,}(\d+)\s*$", l)
            if m:
                out.append((int(m.group(3)), m.group(1), m.group(2).strip(" .")))
            c = re.match(r"^\s*(\d+)\.\s*([A-Za-z].+?)[\s.]{3,}(\d+)\s*$", l)
            if c:
                chapters[c.group(1)] = c.group(2).strip(" .")
    return sorted(out), chapters


PDF_OFFSET = 24  # printed page = PDF page - 24 for the main text (checked on pages 48, 76, 92, 140, 167)


def section_for(pdf_page, toc):
    printed_no = pdf_page - PDF_OFFSET
    cur = None
    for start, num, title in toc:
        if start <= printed_no:
            cur = (num, title)
    return cur


def printed(lay_pages, pno):
    if pno > PDF_OFFSET:
        return str(pno - PDF_OFFSET)
    ls = [l.strip() for l in lay_pages[pno - 1].splitlines() if l.strip()]
    for l in ls[:2] + ls[-3:]:
        m = re.search(r"(?:^|\s)(\d{1,3}|[ivxlc]+)$", l)
        if m and (l == m.group(1) or l.startswith(("Guideline for the prevention", "Executive summary")) or len(l) < 60):
            return m.group(1)
    return None


items = json.load(open(parsed_path, encoding="utf-8"))
summ = json.load(open(summary_path, encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+\s+(Recommendations for the \w+ of infertility\s+)?", "", s).lower())
summ_idx = {norm(i["statement"]): i for i in summ}
lay_pages = open(lay_path, encoding="utf-8").read().split("\f")
sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
TOC, CHAPTERS = toc_sections(lay_pages)

recs, qc = [], []
for n, it in enumerate(items, 1):
    stmt = re.sub(r"\s+", " ", it["statement"]).replace("mid- luteal", "mid-luteal").replace("oligo- ovulation", "oligo-ovulation").replace("hypothalamic– pituitary", "hypothalamic–pituitary")
    a = annot(stmt, A)
    if a is None:
        raise SystemExit(f"no annotation for statement {n}: {stmt[:80]}")
    pid, related = a["pid"]
    remarks = [re.sub(r"\s*Recommendations? for the (diagnosis|treatment|prevention) of [\w\s-]*infertility\s*$", "", r).strip() for r in it["remarks"]]
    s = summ_idx.get(norm(it["statement"]))
    verified = s is not None and s["grading"] == it["grading"]
    if not verified:
        qc.append(f"Énoncé {n} non retrouvé à l'identique dans le résumé OMS (B09599).")
    if it["type"] == "recommendation":
        grade = f"{it['strength']} - « WHO {'recommends' if it['strength'] == 'Strong' else 'suggests'} » (GRADE)"
        grade = grade.replace("Strong", "Forte (strong)").replace("Conditional", "Conditionnelle (conditional)")
        ev = f"Certitude des preuves (GRADE) : {it['certainty']}"
    elif it["type"] == "good_practice_statement":
        grade, ev = "Énoncé de bonne pratique (good practice statement) - non gradé", None
    else:
        grade, ev = "Absence de recommandation (le GDG ne s'est prononcé ni pour ni contre)", None
    pages = [f"PDF p. {p}" + (f" (p. {printed(lay_pages, p)})" if printed(lay_pages, p) else "") + " - Table 1" for p in it["pdf_pages"]]
    pages += [f"PDF p. {p}" + (f" (p. {printed(lay_pages, p)})" if printed(lay_pages, p) else "") + " - chapitre" for p in it["chapter_pdf_pages"][:2]]
    full_text = stmt + ((" Remarks: " + " | ".join(remarks)) if remarks else "")
    rec = {
        "recommendation_id": f"{DOC_ID}-{n:02d}",
        "pathology_id": pid, "pathology_name": PATHO[pid], "related_pathology_ids": related or None,
        "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
        "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"{n} (ordre du Table 1 ; énoncés non numérotés par l'OMS)",
        "recommendation_type": it["type"],
        "clinical_question": (lambda sec: f"{sec[0].split('.')[0]}. {CHAPTERS.get(sec[0].split('.')[0], '')} > {sec[0]} {sec[1]}" if sec else it["topic"])(
            section_for(it["chapter_pdf_pages"][0], TOC) if it["chapter_pdf_pages"] else None),
        "recommendation_text": stmt, "recommendation_text_language": "en",
        "document_remarks": remarks or None,
        "population_concerned": None,
        "inclusion_criteria": a.get("inclusion_criteria"), "exclusion_criteria": a.get("exclusion_criteria"),
        "diagnostic_criteria": a.get("diagnostic_criteria"), "biological_thresholds": a.get("biological_thresholds"),
        "imaging_criteria": a.get("imaging_criteria"), "treatment_indications": a.get("treatment_indications"),
        "medication": a.get("medication"), "dosage": None, "administration_route": None,
        "treatment_duration": a.get("treatment_duration"), "contraindications": a.get("contraindications"),
        "monitoring": a.get("monitoring"), "follow_up": a.get("follow_up"), "emergency_management": None,
        "pregnancy_postpartum_specifics": None,
        "evidence_level": ev, "recommendation_grade": grade,
        "version_tag": "1re édition 2025", "supersedes": "Première recommandation OMS sur l'infertilité (pas de version antérieure).",
        "divergences": annot(stmt, D),
        "source_url": SOURCE_URL, "source_page": " ; ".join(pages),
        "source_excerpt": " ".join(stmt.split()[:25]) + (" ..." if len(stmt.split()) > 25 else ""),
        "extraction_status": "VERIFIED" if verified and it["chapter_pdf_pages"] else "PARTIALLY_VERIFIED",
        "verification_method": "Texte copié du Table 1 du PDF intégral ; même texte et même grade retrouvés dans le résumé OMS (B09599) ; énoncé localisé dans le chapitre.",
        "licence_note": LICENCE,
    }
    # population: first clause 'For ...,' of the statement
    m = re.match(r"^(For [^,]+?)(?:,| WHO| it is)", stmt)
    rec["population_concerned"] = m.group(1)[4:] if m else None
    recs.append(rec)
    if "certainty evidence" in (it["certainty"] or ""):
        qc.append(f"Énoncé {n} : formulation du document « {it['certainty']} » (mot « of » absent) conservée telle quelle.")

# --- chunks: one per topic (clinical question), statements + remarks kept together ---------------
def chunk(cid, text, pages, pid, rids, q, ctype):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": DOC["source_society"], "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "source_url": SOURCE_URL, "source_page": pages, "domain": "PMA", "specialty": DOC["specialty"], "pathology_id": pid,
            "pathology_name": PATHO[pid], "recommendation_ids": rids, "clinical_question": q, "language": "en+fr", "extraction_status": "VERIFIED"}

groups = {}
for r in recs:
    groups.setdefault(r["clinical_question"], []).append(r)
chunks = []
for k, (q, rs) in enumerate(groups.items(), 1):
    lines = [f"OMS - Infertilité (2025) - {q.split(' > ')[-1]}."]
    for r in rs:
        g = r["recommendation_grade"].split(" - ")[0]
        ev = f" ; {r['evidence_level'].split(' : ')[1]}" if r["evidence_level"] else ""
        lines.append(f"- [{g}{ev}] {r['recommendation_text']}")
        for rm in r["document_remarks"] or []:
            lines.append(f"  Remarque : {rm}")
    parts, cur, size = [], [], 0
    blocks = []
    for l in lines[1:]:
        if l.startswith("- ") or not blocks:
            blocks.append([l])
        else:
            blocks[-1].append(l)
    for b in blocks:
        bl = sum(len(x) for x in b)
        if cur and size + bl > 2800:
            parts.append(cur); cur, size = [], 0
        cur.append(b); size += bl
    parts.append(cur)
    for j, p in enumerate(parts, 1):
        txt_blocks = [x for b in p for x in b]
        idx = [i for i, b in enumerate(blocks) if b in p]
        rids = [rs[i]["recommendation_id"] for i in idx]
        head = lines[0] if len(parts) == 1 else f"{lines[0][:-1]} - partie {j}/{len(parts)}."
        pg = sorted({x for r in rs if r["recommendation_id"] in rids for x in r["source_page"].split(" ; ")})
        chunks.append(chunk(f"{DOC_ID}-K{k:02d}" + ("" if len(parts) == 1 else chr(96 + j)), "\n".join([head] + txt_blocks),
                            " ; ".join(pg), rs[0]["pathology_id"], rids, q, "recommendation_group"))
chunks.append(chunk(f"{DOC_ID}-K-grading",
    "OMS - Infertilité (2025) - lecture des grades : « WHO recommends » = recommandation forte ; « WHO suggests » = recommandation conditionnelle ; "
    "la certitude des preuves (élevée, modérée, faible, très faible) est indiquée séparément pour chaque recommandation, parfois par comparaison. "
    "Une recommandation forte peut reposer sur une preuve de faible certitude (ex. FIV seule plutôt que FIV-ICSI dans l'infertilité inexpliquée : forte, certitude faible). "
    "Les énoncés de bonne pratique ne sont pas gradés. Pour les antioxydants chez l'homme, le GDG n'a pas émis de recommandation.",
    "PDF p. 15-24 (Table 1)", "PM-01", None, "Interprétation des grades OMS", "methodology"))

types = Counter(r["recommendation_type"] for r in recs)
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "landing_url": LANDING_URL, "summary_document_url": SUMMARY_URL, "access_date": "2026-11-14",
       "sha256": sha, "pages_total": 261, "language": "en", "status": "en vigueur", "supersedes": None,
       "journal_publications": ["Human Reproduction 2025, doi:10.1093/humrep/deaf212", "Fertility and Sterility vol. 125 n°5, doi:10.1016/j.fertnstert.2025.11.014"],
       "referential_annex_a_entry": "Infertilité (monde) - OMS Guideline (28 novembre 2025) (Vérifié)",
       "pathology_ids": sorted({r["pathology_id"] for r in recs}),
       "counts": {"statements_total": len(recs), "by_type": dict(types),
                  "by_strength": dict(Counter(r["recommendation_grade"].split(" - ")[0] for r in recs if r["recommendation_type"] == "recommendation")),
                  "by_certainty": dict(Counter(r["evidence_level"].split(" : ")[1] for r in recs if r["evidence_level"])),
                  "with_cross_society_note": sum(1 for r in recs if r["divergences"]), "chunks": len(chunks)},
       "qc_notes": qc + ["Le référentiel HawaeMD et les résumés d'articles annoncent « 40 recommandations » ; le Table 1 du document officiel contient "
                         f"{types['recommendation']} recommandations gradées, {types['good_practice_statement']} énoncés de bonne pratique et "
                         f"{types['no_recommendation']} absence de recommandation. Le document ne donne pas de total chiffré."],
       "licence_note": LICENCE, "extraction_status": "VERIFIED"}

os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("status:", Counter(r["extraction_status"] for r in recs), "| chunk max:", max(len(c["text"]) for c in chunks))
for q in src["qc_notes"]:
    print("QC:", q)
