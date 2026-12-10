"""Build clinical KB records for ESHRE 'Ovarian stimulation for IVF/ICSI' update 2025.

Usage:
  python -I build_eshre_os_2025.py <parsed_json> <source_pdf> <out_dir>

- <parsed_json> comes from parse_eshre_os_2025.py (text extracted from the PDF itself).
- Quality-of-evidence symbols are graphical glyphs in the PDF (not extractable as text):
  QUALITY below was transcribed from the rendered pages 15-23 of the PDF.
- Records of this document are (re)written idempotently: lines with the same
  source_document_id are replaced, lines from other documents are kept.
Nothing here is written from general knowledge: every structured field is derived
from the recommendation text or from the pages cited.
"""
import hashlib, json, os, re, sys

parsed_path, pdf_path, out_dir = sys.argv[1:4]
DOC_ID = "ESHRE-OS-2025"
SOURCE_URL = "https://www.eshre.eu/-/media/sitecore-files/Guidelines/COS/2025/ESHRE-OS-guideline-updateSept-2026v23.pdf"
LANDING_URL = "https://www.eshre.eu/Guidelines-and-Legal/Guidelines/Ovarian-Stimulation-in-IVF-ICSI"
DOC = {
    "source_society": "ESHRE",
    "document_title": "Ovarian stimulation for IVF/ICSI - Guideline of the European Society of Human Reproduction and Embryology (update 2025)",
    "document_version": "Update 2025 (fichier web ESHRE 'ESHRE-OS-guideline-updateSept-2026v23.pdf', version web définitive)",
    "publication_date": "2025",
    "specialty": "PMA / médecine de la reproduction",
}

# Transcribed from rendered PDF pages 15-23 (number of filled circles out of 4).
Q = {1:1,2:1,3:1,4:1,5:2,6:2,8:2,10:1,12:1,13:1,14:1,15:1,16:1,17:1,18:1,20:1,21:2,22:3,23:2,24:1,25:3,
     26:2,27:2,28:2,29:2,30:2,31:2,32:1,33:1,34:2,35:1,36:1,37:1,38:1,39:2,40:2,41:3,42:2,43:1,45:2,46:1,
     47:1,48:2,49:3,50:2,51:2,52:3,53:1,54:1,55:2,56:2,58:1,59:1,61:2,62:1,63:1,66:1,67:1,69:1,73:2,75:1,
     77:2,78:2,79:2,80:1,81:1,83:2,87:1,89:1,90:1,91:1,92:1,94:1,96:2,97:1,98:1,99:2,101:2,102:2,103:1,
     108:3,109:2,110:2,111:2,112:1,114:1,116:1,117:1,119:2,120:2}
GRADE_LABEL = {1: "très faible (very low)", 2: "faible (low)", 3: "modérée (moderate)", 4: "élevée (high)"}

# Symbols lost by text extraction (checked on the rendered page images).
TEXT_FIX = {
    30: ("(35 year)", "(≥35 year)"),
    94: ("response of 19 follicles of 11 mm", "response of ≥19 follicles of ≥11 mm"),
}

SECTION_FR = {
    "Ovarian response prediction": "Prédiction de la réponse ovarienne",
    "Pregnancy prediction": "Prédiction de la grossesse / naissance vivante",
    "Pre-treatment therapies": "Prétraitements avant stimulation",
    "Stimulation protocols": "Protocoles de stimulation selon la réponse prédite",
    "Pituitary suppression regimens": "Protocoles de freinage hypophysaire",
    "Types of gonadotropins and other ovarian stimulation drugs": "Types de gonadotrophines et autres médicaments de stimulation",
    "Adjustment of gonadotropin dose": "Ajustement de la dose de gonadotrophines",
    "Adjunct therapies": "Traitements adjuvants",
    "Non-conventional start of ovarian stimulation": "Démarrage non conventionnel de la stimulation",
    "Fertility preservation for patients facing gonadotoxic treatment": "Préservation de la fertilité avant traitement gonadotoxique",
    "Elective oocyte cryopreservation": "Autoconservation ovocytaire (non médicale)",
    "Oocyte donation": "Don d'ovocytes",
    "Hormonal assessment during ovarian stimulation": "Surveillance hormonale pendant la stimulation",
    "Endometrial thickness": "Épaisseur endométriale",
    "Criteria for triggering": "Critères de déclenchement",
    "Hormonal assessment on the day of final oocyte maturation": "Dosages hormonaux le jour du déclenchement",
    "Criteria for cycle cancellation": "Critères d'annulation de cycle",
    "Triggering of final oocyte maturation": "Déclenchement de la maturation ovocytaire finale",
    "Luteal phase support": "Soutien de la phase lutéale",
    "Prevention of OHSS": "Prévention du syndrome d'hyperstimulation ovarienne (SHO)",
}
PATHO = {"PM-06": "FIV/ICSI et stimulation ovarienne", "PM-08": "Transfert embryonnaire, préparation endométriale et soutien lutéal",
         "PM-09": "Complications de l'AMP", "ON-14": "Préservation de la fertilité en oncologie (onco-fertilité)",
         "PM-14": "Préservation de la fertilité non oncologique et autoconservation ovocytaire",
         "PM-15": "Don de gamètes et d'embryons", "PM-02": "Bilan d'infertilité féminine"}
SECTION_PATHO = {
    "Ovarian response prediction": ("PM-06", ["PM-02"]), "Pregnancy prediction": ("PM-06", ["PM-02"]),
    "Fertility preservation for patients facing gonadotoxic treatment": ("ON-14", ["PM-06"]),
    "Elective oocyte cryopreservation": ("PM-14", ["PM-06"]), "Oocyte donation": ("PM-15", ["PM-06"]),
    "Triggering of final oocyte maturation": ("PM-06", ["PM-08"]), "Luteal phase support": ("PM-08", ["PM-06"]),
    "Prevention of OHSS": ("PM-09", ["PM-06"]), "Criteria for cycle cancellation": ("PM-06", ["PM-09"]),
}

POPULATION_PATTERNS = [
    (r"predicted high responders?|high responders?|extremely high ovarian response", "Répondeuses fortes (prédites ou observées)"),
    (r"predicted normal responders?|normal responders?", "Répondeuses normales"),
    (r"predicted low responders?|low responders?|unexpected low responder", "Répondeuses faibles"),
    (r"women with PCOS|non-PCOS", "Femmes avec ou sans SOPK (selon la recommandation)"),
    (r"oocyte donors?|oocyte donation", "Donneuses d'ovocytes"),
    (r"gonadotoxic|fertility preservation", "Patientes candidates à une préservation de la fertilité (traitement gonadotoxique / raison médicale)"),
    (r"elective oocyte", "Autoconservation ovocytaire élective"),
    (r"advanced age", "Femmes d'âge avancé (≥35 ans)"),
    (r"at risk of OHSS", "Patientes à risque de SHO"),
    (r"general IVF/ICSI population|general IVF population", "Population générale FIV/ICSI"),
]
DRUGS = ["COCP", "oestrogen", "oestradiol", "progesterone", "progestin", "dydrogesterone", "GnRH antagonist", "GnRH agonist",
         "triptorelin", "hCG", "r-hFSH", "hMG", "p-FSH", "hp-FSH", "purified FSH", "r-hLH", "recombinant human LH", "LH",
         "follitropin delta", "follitropin alpha/beta", "long-acting", "letrozole", "tamoxifen", "Clomiphene Citrate",
         "metformin", "growth hormone", "testosterone", "DHEA", "aspirin", "sildenafil", "myo-inositol", "Dopamine agonists"]

# Explicit numeric content of individual recommendations (copied from the recommendation text).
STRUCT = {
    1: {"diagnostic_criteria": "Prédiction de réponse haute et basse : CFA (AFC) ou AMH, l'un ou l'autre."},
    2: {"diagnostic_criteria": "Âge, IMC, FSH basale, inhibine B, oestradiol basal, progestérone basale et LH basale non recommandés pour prédire la réponse ovarienne."},
    3: {"diagnostic_criteria": "CFA, AMH, FSH, LH, oestradiol, progestérone basaux et inhibine B non recommandés pour prédire grossesse et naissance vivante."},
    4: {"diagnostic_criteria": "Âge féminin et IMC = facteurs prédictifs de grossesse et de naissance vivante."},
    9: {"treatment_duration": "Fenêtre (wash-out) minimale de 5 jours après COCP, si COCP utilisée pour programmer un cycle avec transfert frais."},
    13: {"dosage": "Dose réduite de gonadotrophines : 100 à <150 IU (pour réduire le risque de SHO chez les fortes répondeuses prédites)."},
    16: {"dosage": "Dose conventionnelle de gonadotrophines équivalente à 150-225 IU (répondeuses normales prédites)."},
    20: {"dosage": "Dose de gonadotrophines >300 IU non recommandée (faibles répondeuses prédites)."},
    84: {"imaging_criteria": "Le plus souvent, déclenchement quand plusieurs follicules dominants mesurent 16-22 mm (décision multifactorielle)."},
    85: {"biological_thresholds": "Ne pas baser le moment du déclenchement sur le seul taux d'oestradiol."},
    86: {"biological_thresholds": "Ne pas baser le moment du déclenchement sur le seul rapport oestradiol/follicule."},
    87: {"monitoring": "Dosage de la progestérone sérique le jour du déclenchement si transfert frais prévu."},
    94: {"imaging_criteria": "Cycles agoniste GnRH : ≥19 follicules de ≥11 mm = risque accru de SHO ; mesures préventives, en priorité annulation du déclenchement.",
         "emergency_management": "Prévention du SHO : annulation du déclenchement de la maturation ovocytaire finale en premier lieu."},
    97: {"dosage": "hCG urinaire 5000 IU (plutôt que 10 000 IU) dans les protocoles agonistes, pour la sécurité."},
    100: {"dosage": "Triptoréline (déclenchement par agoniste GnRH) : 0,1 à 0,4 mg."},
    105: {"dosage": "Progestérone naturelle (doses empiriques) : IM 50 mg 1x/j ; SC 25 mg 1x/j ; gel vaginal 90 mg 1x/j ; capsules vaginales micronisées (huile) 200 mg 3x/j ; suppositoires vaginaux micronisés (amidon) 100 mg 2 ou 3x/j ; pessaire vaginal 400 mg 2x/j.",
          "administration_route": "Intramusculaire, sous-cutanée, vaginale (gel, capsules, suppositoires, pessaire)."},
    104: {"administration_route": "Toute voie non orale de progestérone naturelle."},
    106: {"treatment_duration": "Début de la progestérone entre le soir du jour de la ponction et J3 post-ponction."},
    107: {"treatment_duration": "Progestérone au moins jusqu'au jour du test de grossesse."},
    108: {"contraindications": "Remarque du document : des associations entre exposition à la dydrogestérone et malformations congénitales ont été rapportées, sans conclusion de causalité (associations potentielles)."},
    110: {"dosage": "hCG 1500 IU en soutien lutéal non recommandée (cycles déclenchés par hCG)."},
    119: {"treatment_indications": "Agonistes dopaminergiques pour réduire le risque de SHO précoce, en particulier si hCG utilisée pour le déclenchement."},
}

# Cross-society positions, written only from texts actually extracted (NICE NG257, document 2).
DIVERGENCES = {
    1: "Concordant : NICE NG257 1.18.4 (2026) - AMH ou CFA comme prédicteurs de la réponse ovarienne.",
    2: "Concordant pour la FSH : NICE NG257 1.18.5 (2026) - ne pas utiliser la FSH pour prédire la réponse ovarienne ni le résultat de l'AMP. NICE ne se prononce pas sur les autres marqueurs listés. Divergence partielle avec l'OMS Infertilité 2025 (n° 13) : diagnostic de réserve ovarienne basse fondé d'abord sur l'âge ; si un test est fait, CFA, AMH ou FSH à J2-J3 (question proche mais distincte : diagnostic de réserve basse vs prédiction de la réponse à la stimulation).",
    3: "Nuance : NICE NG257 1.18.4 (2026) utilise l'AMH ou le CFA, prédicteurs de la réponse ovarienne, pour informer la décision et le conseil sur la probabilité de naissance vivante après AMP ; l'ESHRE ne recommande pas ces marqueurs pour prédire la grossesse et la naissance vivante. Concordance sur la FSH (NICE 1.18.5).",
}
NICE_ADOPTION = [((5, 11), "1.40", "B"), ((12, 61), "1.43", "C"), ((79, 95), "1.44", "E"), ((96, 113), "1.45", "F"), ((114, 121), "1.46", "G"),
                 ((62, 78), "1.53.6", "D")]


def divergence(n):
    if n is None:
        return None
    out = [DIVERGENCES[n]] if n in DIVERGENCES else []
    for (a, b), sec, part in NICE_ADOPTION:
        if a <= n <= b:
            out.append(f"Adoption : NICE NG257 {sec} (2026) renvoie à la partie {part} de ce guideline ESHRE pour ce sujet.")
    return " ".join(out) or None


def evidence(n, strength):
    q = Q.get(n)
    if strength in ("GPP", "Research only"):
        return None
    if q is None:
        return None
    sym = "⊕" * q + "○" * (4 - q)
    return f"{sym} - qualité {GRADE_LABEL[q]} (échelle GRADE à 4 niveaux)"


def grade(strength):
    return {"Strong": "Forte (strong) - GRADE", "Conditional": "Conditionnelle (conditional) - GRADE",
            "GPP": "Good Practice Point (GPP) - avis d'experts, non gradé",
            "Research only": "Research only - uniquement dans le cadre d'un essai clinique",
            "Conclusion": "Conclusion du GDG (non gradée, pas une recommandation)"}[strength]


def population(text):
    found = [lab for pat, lab in POPULATION_PATTERNS if re.search(pat, text, re.I)]
    out = []
    for f in found:
        if f not in out:
            out.append(f)
    return " ; ".join(out) or "Femmes bénéficiant d'une stimulation ovarienne pour FIV/ICSI"


def meds(text):
    out = []
    for d in DRUGS:
        if re.search(r"(?<![A-Za-z-])" + re.escape(d) + r"(?![A-Za-z])", text, re.I) and d not in out:
            if d == "LH" and any(x in out for x in ("r-hLH", "recombinant human LH")):
                continue
            out.append(d)
    return out or None


parsed = json.load(open(parsed_path, encoding="utf-8"))
sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()

recs, chunks, qc = [], [], []
conc_i = 0
for p in parsed:
    n = p["number"]
    text = p["text"]
    remark = None
    if n == 108:
        text, _, remark = text.partition("[2019]")
        text = text.strip() + " [2019]"
        remark = remark.strip()
    if n in TEXT_FIX:
        old, new = TEXT_FIX[n]
        if new in text:
            qc.append(f"R{n}: symboles ≥ présents dans l'extraction UTF-8 et contrôlés sur le rendu de la page ({new}).")
        else:
            assert old in text, (n, text)
            text = text.replace(old, new)
            qc.append(f"R{n}: symbole(s) perdu(s) à l'extraction texte, restitué(s) d'après le rendu de la page ({new}).")
    tagm = re.search(r"\[(updated|reworded|2019|2025)\]", text, re.I)
    tag = tagm.group(1).lower() if tagm else None
    clean = re.sub(r"\s*\[(updated|reworded|2019|2025)\]\s*", " ", text, flags=re.I).strip()
    clean = re.sub(r"(\s*/)+\s*$", "", clean).strip()  # residual '/ /' table cells of conclusions
    section = p["section"]
    pid, related = SECTION_PATHO.get(section, ("PM-06", []))
    strength = p["strength"]
    if n is None:
        conc_i += 1
        rid = f"{DOC_ID}-C{conc_i}"
        rnum = f"Conclusion {conc_i} (non numérotée)"
    else:
        rid = f"{DOC_ID}-R{n:03d}"
        rnum = str(n)
    pages = (p["list_pages"] or []) + [x for x in p["body_pages"] if x not in (p["list_pages"] or [])]
    if n == 98:
        pages = [21, 151]
        qc.append("R98: libellé du tableau p.21 « recombinant human LH » vs chapitre p.151 « recombinant LH » (même contenu).")
    if n == 108:
        qc.append("R108: balise de version placée avant la remarque en italique ; balise [2019] retenue.")
    status = "VERIFIED" if (p["list_pages"] and pages and (n is None or strength in ("GPP", "Research only") or n in Q)) else "PARTIALLY_VERIFIED"
    s = STRUCT.get(n, {})
    supersedes = None
    if tag == "updated":
        supersedes = "Remplace la recommandation correspondante de la version 2019 (Hum Reprod Open 2020;hoaa009), mise à jour sur nouvelles preuves."
    elif tag == "reworded":
        supersedes = "Reformulation d'une recommandation 2019 sans nouvelle preuve."
    elif tag == "2019":
        supersedes = "Recommandation 2019 inchangée, reconduite dans la mise à jour 2025."
    elif tag == "2025":
        supersedes = "Nouvelle recommandation 2025."
    rec = {
        "recommendation_id": rid,
        "pathology_id": pid,
        "pathology_name": PATHO[pid],
        "related_pathology_ids": related or None,
        "specialty": DOC["specialty"],
        "source_society": DOC["source_society"],
        "source_document_id": DOC_ID,
        "document_title": DOC["document_title"],
        "document_version": DOC["document_version"],
        "publication_date": DOC["publication_date"],
        "recommendation_number": rnum,
        "guideline_part": p["part"],
        "clinical_question": f"{SECTION_FR.get(section, section)} ({section})",
        "recommendation_text": clean,
        "recommendation_text_language": "en",
        "document_remark": remark or None,
        "population_concerned": population(clean),
        "inclusion_criteria": None,
        "exclusion_criteria": None,
        "diagnostic_criteria": s.get("diagnostic_criteria"),
        "biological_thresholds": s.get("biological_thresholds"),
        "imaging_criteria": s.get("imaging_criteria"),
        "treatment_indications": s.get("treatment_indications"),
        "medication": meds(clean),
        "dosage": s.get("dosage"),
        "administration_route": s.get("administration_route"),
        "treatment_duration": s.get("treatment_duration"),
        "contraindications": s.get("contraindications"),
        "monitoring": s.get("monitoring"),
        "follow_up": None,
        "emergency_management": s.get("emergency_management"),
        "pregnancy_postpartum_specifics": None,
        "evidence_level": evidence(n, strength) if n else None,
        "recommendation_grade": grade(strength),
        "version_tag": tag,
        "supersedes": supersedes,
        "summary_of_findings_ref": p["sof"],
        "divergences": divergence(n),
        "source_url": SOURCE_URL,
        "source_page": ", ".join(f"p. {x}" for x in pages),
        "source_excerpt": " ".join(clean.split()[:25]) + (" ..." if len(clean.split()) > 25 else ""),
        "extraction_status": status,
        "verification_method": "Texte extrait du PDF officiel (pdftotext) ; recherche du même énoncé dans le chapitre ; force et qualité contrôlées sur le rendu image des pages 15-23.",
        "licence_note": "ESHRE - droits réservés ; réutilisation commerciale à autoriser (annexe D du référentiel).",
    }
    recs.append(rec)

# --- Chunks -----------------------------------------------------------------
def chunk_base(cid, text, pages, pid, rids, question, ctype):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": "ESHRE",
            "source_document_id": DOC_ID, "document_title": DOC["document_title"], "document_version": DOC["document_version"],
            "publication_date": DOC["publication_date"], "source_url": SOURCE_URL, "source_page": pages,
            "domain": "PMA", "specialty": DOC["specialty"], "pathology_id": pid, "pathology_name": PATHO[pid],
            "recommendation_ids": rids, "clinical_question": question, "language": "en+fr",
            "extraction_status": "VERIFIED"}

chunks.append(chunk_base(
    f"{DOC_ID}-K-terminology",
    "ESHRE OS 2025 - Terminologie (définitions proposées par le GDG pour la pratique et la recherche).\n"
    "- Stimulation conventionnelle : 150-225 IU de FSH.\n"
    "- Réponse ovarienne forte (high response) : réponse exagérée à une stimulation conventionnelle ; en général plus de 18 follicules ≥11 mm le jour du déclenchement et/ou 18 ovocytes recueillis ; définie par une augmentation du risque de SHO.\n"
    "- Réponse ovarienne faible (low response) : en général ≤3 follicules le jour du déclenchement et/ou ≤3 ovocytes recueillis ; définition identique à celle de la mauvaise répondeuse de Bologne / ICMART.\n"
    "- Le GDG propose les termes low / normal / high response (réponse observée ou prédite).\n"
    "- Critères de jugement critiques : taux cumulé de naissance vivante (CLBR) et taux de naissance vivante par cycle débuté ; sécurité : risque de SHO modéré et/ou sévère.\n"
    "- Hors champ : patientes avec pathologies médicales spécifiques (sauf SOPK) et traitement du SHO.",
    "p. 8, p. 9", "PM-06", None, "Définitions de la réponse ovarienne faible/normale/forte", "definition"))

chunks.append(chunk_base(
    f"{DOC_ID}-K-grading",
    "ESHRE OS 2025 - Lecture des niveaux : force de recommandation GRADE « strong » (formulée « we recommend ») ou « conditional » (« we probably recommend ») ; "
    "GPP = Good Practice Point (avis d'experts) ; « Research only » = uniquement dans le cadre d'un essai clinique. "
    "La qualité des preuves est notée séparément par des symboles ⊕ (1 à 4). Une recommandation forte peut reposer sur des preuves de très faible qualité "
    "(ex. R1, R14, R20, R114 : Strong avec ⊕○○○). Balises : [2025] nouvelle, [updated] mise à jour sur nouvelles preuves, [reworded] reformulée, [2019] inchangée.",
    "p. 8, p. 15, p. 185", "PM-06", None, "Interprétation des grades et niveaux de preuve", "methodology"))

by_section = {}
for r, p in zip(recs, parsed):
    by_section.setdefault(p["section"], []).append(r)
for i, (section, items) in enumerate(by_section.items(), 1):
    lines = [f"ESHRE OS 2025 - {SECTION_FR.get(section, section)} ({section})."]
    for r in items:
        lab = f"R{r['recommendation_number']}" if r["recommendation_number"].isdigit() else "Conclusion"
        g = r["recommendation_grade"].split(" - ")[0]
        ev = (" ; preuve " + r["evidence_level"].split(" - ")[0]) if r["evidence_level"] else ""
        tag = f" [{r['version_tag']}]" if r["version_tag"] else ""
        extra = f" (Remarque : {r['document_remark']})" if r["document_remark"] else ""
        lines.append(f"- {lab} [{g}{ev}]{tag} : {r['recommendation_text']}{extra}")
    pid = items[0]["pathology_id"]
    # Split long sections into self-contained parts: header repeated, a recommendation is never cut.
    parts, cur, size = [], [], 0
    for line, r in zip(lines[1:], items):
        if cur and size + len(line) > 2800:
            parts.append(cur)
            cur, size = [], 0
        cur.append((line, r))
        size += len(line)
    parts.append(cur)
    for j, part_items in enumerate(parts, 1):
        head = lines[0] if len(parts) == 1 else f"{lines[0][:-1]} - partie {j}/{len(parts)}."
        its = [r for _, r in part_items]
        pages = sorted({int(x) for r in its for x in re.findall(r"\d+", r["source_page"])})
        cid = f"{DOC_ID}-K{i:02d}" + ("" if len(parts) == 1 else chr(96 + j))
        chunks.append(chunk_base(cid, "\n".join([head] + [l for l, _ in part_items]), ", ".join(f"p. {x}" for x in pages), pid,
                                 [r["recommendation_id"] for r in its], SECTION_FR.get(section, section), "recommendation_group"))

r105 = next(r for r in recs if r["recommendation_number"] == "105")
chunks.append(chunk_base(
    f"{DOC_ID}-K-luteal-dosing",
    "ESHRE OS 2025 - Posologies de la progestérone naturelle pour le soutien lutéal après FIV/ICSI (R105, GPP ; doses empiriques usuelles) :\n"
    "- IM : 50 mg une fois par jour\n- SC : 25 mg une fois par jour\n- Gel vaginal : 90 mg une fois par jour\n"
    "- Capsules vaginales de progestérone micronisée (dans l'huile) : 200 mg trois fois par jour\n"
    "- Suppositoires vaginaux de progestérone micronisée (amidon) : 100 mg deux ou trois fois par jour\n"
    "- Pessaire vaginal : 400 mg deux fois par jour\n"
    "Contexte : la progestérone est recommandée pour le soutien lutéal (R103, Strong, ⊕○○○) ; toute voie non orale peut être utilisée (R104, GPP) ; "
    "début entre le soir de la ponction et J3 post-ponction (R106, GPP) ; poursuite au moins jusqu'au test de grossesse (R107, GPP).",
    "p. 22, p. 159", "PM-08", [f"{DOC_ID}-R103", f"{DOC_ID}-R104", r105["recommendation_id"], f"{DOC_ID}-R106", f"{DOC_ID}-R107"],
    "Posologie du soutien lutéal par progestérone", "dosage_table"))

# --- Source document --------------------------------------------------------
from collections import Counter
cnt_tag = Counter(r["version_tag"] for r in recs if r["recommendation_number"].isdigit())
cnt_grade = Counter(r["recommendation_grade"].split(" - ")[0] for r in recs)
srcdoc = {
    "source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
    "journal_publication": "Hum Reprod 2026;41(4):498-514, doi:10.1093/humrep/deag018 (référence citée sur la page ESHRE ; version revue non téléchargée)",
    "source_url": SOURCE_URL, "landing_url": LANDING_URL, "access_date": "2026-11-14", "sha256": sha,
    "pages_total": 196, "language": "en", "status": "en vigueur",
    "supersedes": "ESHRE guideline: ovarian stimulation for IVF/ICSI (2019) - Hum Reprod Open 2020;hoaa009",
    "next_revision": "Révision envisagée en 2029 (p. 186)",
    "pathology_ids": sorted({r["pathology_id"] for r in recs}),
    "referential_annex_a_entry": "Stimulation ovarienne FIV/ICSI - ESHRE update 2025 (Vérifié)",
    "counts": {"recommendations_numbered": sum(1 for r in recs if r["recommendation_number"].isdigit()),
               "conclusions": sum(1 for r in recs if not r["recommendation_number"].isdigit()),
               "by_grade": dict(cnt_grade), "by_version_tag": dict(cnt_tag), "chunks": len(chunks)},
    "qc_notes": qc + ["Page web ESHRE : 46 nouvelles, 29 mises à jour, 4 reformulées ; tableau du PDF : "
                      f"{cnt_tag.get('2025')} [2025], {cnt_tag.get('updated')} [updated], {cnt_tag.get('reworded')} [reworded] - écart à signaler à l'ESHRE / vérifier.",
                      "Qualité de preuve : glyphes non extractibles en texte, transcrits depuis le rendu image des pages 15-23."],
    "licence_note": "ESHRE - droits réservés ; version revue sous licence CC BY-NC selon la notice éditeur ; usage commercial à autoriser (annexe D).",
    "extraction_status": "VERIFIED",
}

# --- Write (idempotent per document) --------------------------------------------
os.makedirs(out_dir, exist_ok=True)

def upsert(name, rows, key="source_document_id"):
    path = os.path.join(out_dir, name)
    keep = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.strip() and json.loads(line).get(key) != DOC_ID:
                keep.append(line.rstrip("\n"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in keep:
            f.write(line + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [srcdoc])
fe = os.path.join(out_dir, "failed_extractions.jsonl")
if not os.path.exists(fe):
    open(fe, "w", encoding="utf-8").close()
print(json.dumps(srcdoc["counts"], ensure_ascii=False))
print("status:", Counter(r["extraction_status"] for r in recs))
for q in srcdoc["qc_notes"]:
    print("QC:", q)
