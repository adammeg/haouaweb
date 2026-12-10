"""Extract the CNGOF-SFD formal expert consensus 'Diabète antérieur à la grossesse' (GOFS 2026;54:132-164,
online 7 Dec 2025) into the clinical KB.

Usage:
  python -I build_cngof_diabete_2025.py <raw_txt> <layout_txt> <pdf> <out_dir>

- Proposition texts come from 'Tableau 1 - Synthèse des propositions' (clean text). In the body,
  the PDF fonts break accents ('diabO`te'), so the body is used only for the Delphi results
  (label, median, % agreement) and the page of each proposition.
- Table 1 numbering (1.1 ... 5.2) and body numbering (Proposition 1 ... 25) are matched by order,
  and the match is checked by word overlap (accent-insensitive).
- The PDF hosted by cngof.fr carries a publisher watermark naming the downloader: it is never copied.
Records are written idempotently per source_document_id; other documents are kept.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter

raw_path, lay_path, pdf_path, out_dir = sys.argv[1:5]
DOC_ID = "CNGOF-SFD-DIAB-PREEXIST-2025"
DOC = {"source_society": "CNGOF / SFD",
       "document_title": "Diabète antérieur à la grossesse : consensus formalisé d'experts du CNGOF et de la Société francophone du diabète (SFD)",
       "document_version": "Consensus formalisé d'experts (CFE), Gynécol Obstét Fertil Sénol 2026;54:132-164, doi:10.1016/j.gofs.2025.12.001 (en ligne le 7 décembre 2025)",
       "publication_date": "2025-12-07", "specialty": "Obstétrique / diabétologie"}
SOURCE_URL = "https://doi.org/10.1016/j.gofs.2025.12.001"
PDF_URL = "https://cngof.fr/app/uploads/2026/05/CFE-diabete-anterieur-2026.pdf"
LICENCE = "Article en accès libre, licence CC BY 4.0 (Elsevier Masson) : réutilisation permise avec citation."
PATHO = {"OB-22": "Diabète prégestationnel (type 1 et type 2)", "OB-01": "Consultation préconceptionnelle et prévention primaire",
         "OB-78": "Allaitement maternel", "OB-82": "Nouveau-né à risque en suites de naissance", "GY-27": "Contraception d'urgence et situations particulières",
         "OB-21": "Diabète gestationnel"}
FIELD_FR = {"1": "Champ 1 - Prise en soins préconceptionnelle", "2": "Champ 2 - Prise en soins en cours de grossesse",
            "3": "Champ 3 - Gestion de la naissance", "4": "Champ 4 - Gestion du post-partum", "5": "Champ 5 - Prise en soins du nouveau-né"}
PRINTED_OFFSET = 131  # printed page = PDF page + 131 (page 1 = p. 132)

# Structured fields: restated from the proposition text only.
S = {
    "1.1": {"biological_thresholds": "Préconception : HbA1c < 6,5 % ; si mesure continue du glucose : ≥ 70 % du temps dans la plage 0,70-1,80 g/L (3,9-10 mmol/L)."},
    "1.2": {"diagnostic_criteria": "Bilan préconceptionnel : HbA1c ; microangiopathie (fond d'œil, créatinine plasmatique, rapport microalbuminurie/créatininurie) ; macroangiopathie (examen cardiovasculaire, ECG de repos) ; facteurs de risque CV (dyslipidémie, HTA, tabac) ; TSH si DT1 ; recherche de SAOS à l'interrogatoire si DT2, ou DT1 avec obésité."},
    "1.3.1": {"treatment_indications": "DT1 : mesure continue du glucose pour toutes ; discuter la délivrance automatisée d'insuline en prévision de la grossesse (décision partagée).", "medication": ["insuline (délivrance automatisée)"]},
    "1.3.2": {"medication": ["metformine", "insuline"], "treatment_indications": "DT2 : metformine et/ou insuline si nécessaire.", "contraindications": "Arrêter les autres antidiabétiques en préconceptionnel."},
    "1.3.3": {"contraindications": "Arrêter les statines et les antihypertenseurs potentiellement tératogènes (IEC, ARA II).",
              "medication": ["alpha-méthyldopa", "nicardipine", "nifédipine", "labétalol", "acide folique"],
              "dosage": "Acide folique 0,4 mg par jour en préconceptionnel.",
              "treatment_indications": "Remplacer par des antihypertenseurs compatibles avec la grossesse ; conseil d'arrêt du tabac avec accompagnement par un soignant formé en tabacologie."},
    "1.4": {"treatment_indications": "Programmation de la grossesse abordée régulièrement ; prise en soins diététique (perte de poids dans certains cas) ; activité physique."},
    "2.1": {"biological_thresholds": "Grossesse : glycémie à jeun < 0,95 g/L (< 5,3 mmol/L) ; postprandiale à 2 h < 1,20 g/L (< 6,7 mmol/L) ; temps dans la cible 0,63-1,40 g/L (3,5-7,8 mmol/L) > 70 % (DT1) et > 90 % (DT2) ; HbA1c < 6 % en limitant les hypoglycémies."},
    "2.2": {"monitoring": "DT1 : mesure continue du glucose ; DT2 : mesure continue ou autosurveillance glycémique capillaire pluriquotidienne (individualisée)."},
    "2.3": {"treatment_indications": "DT1 : délivrance automatisée d'insuline pendant la grossesse ; DT2 : insulinothérapie, metformine ajoutée/maintenue au cas par cas.", "medication": ["insuline", "metformine"]},
    "2.4": {"follow_up": "Suivi régulier par un diabétologue et suivi mensuel par un gynécologue-obstétricien en lien avec une maternité dès le 1er trimestre, renforcé au 3e trimestre selon le contexte.",
            "imaging_criteria": "Échographie de croissance entre 36 et 37 SA pour guider les modalités et le terme de naissance.",
            "monitoring": "Enregistrement du RCF : données insuffisantes pour une proposition sur la prédiction de la mort fœtale."},
    "2.6": {"treatment_indications": "Corticothérapie anténatale dans les mêmes indications que chez les femmes non diabétiques.",
            "monitoring": "Surveillance glycémique étroite en hospitalisation et majoration des doses habituelles d'insuline dans les jours suivant les corticoïdes."},
    "2.7.1": {"emergency_management": "Hypoglycémies : repérer les femmes qui ne les perçoivent pas ; informer les femmes DT1 du risque accru au 1er trimestre. Acidocétose : cétonémie capillaire si signes évocateurs (nausées, vomissements, douleurs abdominales) et systématiquement si glycémie ≥ 2 g/L (11 mmol/L).",
              "biological_thresholds": "Cétonémie capillaire systématique si glycémie ≥ 2 g/L (11 mmol/L)."},
    "2.7.2": {"monitoring": "Rétinopathie : fond d'œil trimestriel (mensuel si facteurs de progression). Néphropathie : créatinine, DFG estimé, micro/macroalbuminurie avant la grossesse ou au 1er trimestre, puis suivi mensuel si néphropathie.",
              "biological_thresholds": "HTA chez une femme diabétique : objectif de pression artérielle < 140/90 mmHg."},
    "3.1": {"treatment_indications": "Césarienne si poids fœtal estimé > 4500 g (réduction du risque de paralysie du plexus brachial et des traumatismes néonataux)."},
    "3.2": {"treatment_indications": "Naissance à envisager entre 37 SA et 38+6 SA ; terme selon comorbidités, équilibre glycémique et estimation du poids fœtal."},
    "3.3": {"treatment_indications": "Gynécologue-obstétricien, anesthésiste et pédiatre présents dans la maternité lors de l'accouchement."},
    "3.4": {"biological_thresholds": "Travail et accouchement : glycémie entre 0,8 et 1,4 g/L (4,4-7,8 mmol/L).",
            "medication": ["insuline rapide"], "administration_route": "Pompe, délivrance automatisée, IV continue ou multi-injections selon protocole ; relais IV continu en cas de déséquilibre.",
            "monitoring": "Glycémies capillaires ou mesure continue du glucose."},
    "4.1.1": {"dosage": "DT1 : diminuer les doses d'insuline dans le post-partum immédiat.", "medication": ["insuline"]},
    "4.1.2": {"treatment_indications": "DT2 : réintroduire les antidiabétiques oraux ou injectables.", "contraindications": "Allaitement : seule la metformine comme antidiabétique oral.", "medication": ["metformine"]},
    "4.2": {"treatment_indications": "Informer des bénéfices de l'allaitement et le soutenir ; mise au sein en salle de naissance si possible."},
    "4.3": {"treatment_indications": "Post-partum immédiat : contraception réversible de longue durée (DIU cuivre ou hormonal, implant) ou pilule microprogestative."},
    "4.4": {"follow_up": "Première consultation de diabétologie dans les 6 mois suivant la naissance."},
    "5.1": {"treatment_indications": "Prévention de l'hypoglycémie néonatale : thermorégulation (peau à peau précoce, séchage, bonnet), alimentation dans la 1re heure, allaitement si souhaité.",
            "monitoring": "Glycémie du nouveau-né avant la 2e alimentation et avant 4 h de vie (plus tôt si symptômes), puis avant chaque alimentation toutes les 3 h pendant au moins 24 h ; protocole d'équipe."},
    "5.2": {"follow_up": "Mentionner dans le carnet de santé de l'enfant le diabète préexistant et son type."},
}
PID = {"1": ("OB-22", ["OB-01"]), "2": ("OB-22", []), "3": ("OB-22", []), "4.2": ("OB-22", ["OB-78"]),
       "4.3": ("OB-22", ["GY-27"]), "4": ("OB-22", []), "5": ("OB-22", ["OB-82"])}

raw_pages = open(raw_path, encoding="utf-8").read().split("\f")
lay_pages = open(lay_path, encoding="utf-8").read().split("\f")
WM = re.compile(r"\s*(?:©\s*\d{4}\s*Elsevier Masson SAS\.?\s*Tous droits r[ée]serv[ée]s\.?\s*-?\s*)?Document t[ée]l[ée]charg[ée].*$" r"|\s*©\s*\d{4}\s*Elsevier Masson SAS\.?\s*Tous droits r[ée]serv[ée]s\.?\s*-?\s*$", re.M)  # publisher copyright line + download watermark (personal data): never kept


def strip_acc(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


# 1) Table 1 (synthesis) - locate the pages and cut the table segments
t1_pages = [i for i, p in enumerate(raw_pages) if "synthese des propositions" in strip_acc(p)][:1]
assert t1_pages, "Tableau 1 not found"
p0 = t1_pages[0]
seg = []
a = raw_pages[p0]
seg.append((p0 + 1, a[a.find("Tableau 1"): a.find("C. Garabedian", a.find("Tableau 1"))]))
b = raw_pages[p0 + 1]
st = b.find("Champ 3")
seg.append((p0 + 2, b[st: b.find("C. Garabedian", st)]))
table_text = []
for pno, s in seg:
    s = WM.sub("", s)
    for line in s.splitlines():
        table_text.append((pno, line.strip()))
props, field = [], None
cur = None
for pno, line in table_text:
    if not line or line == "Tableau 1" or strip_acc(line).startswith("synthese des propositions"):
        continue
    m_f = re.match(r"^Champ (\d)\s*[:–-]", line)
    if m_f:
        field = m_f.group(1)
        continue
    m = re.match(r"^Proposition (\d+(?:\.\s?\d+)*)\.?\s*[–-]?\s*(.*)$", line)
    if m:
        cur = {"num": re.sub(r"\s", "", m.group(1)), "field": field, "table_page": pno, "lines": [m.group(2)]}
        props.append(cur)
        continue
    if cur:
        cur["lines"].append(line)
for p in props:
    p["text"] = re.sub(r"\s+", " ", " ".join(p.pop("lines"))).strip()

# 2) Body propositions: Delphi label/median/agreement and page (a proposition may cross a page break)
body = []
full = "\f".join(raw_pages)
for m in re.finditer(r"\nProposition (\d+)\n(.*?)\n([A-ZÉÈ’' ]{6,})\n\(Delphi : m\W?\s*ediane ([\d,]+), Accord ([\d,]+) ?%\)", full, re.S):
    p_start = full[: m.start()].count("\f") + 1
    p_end = full[: m.end()].count("\f") + 1
    body.append({"n": int(m.group(1)), "page": p_start, "page_end": p_end, "label": m.group(3).strip(), "median": m.group(4),
                 "accord": m.group(5), "text": " ".join(WM.sub("", m.group(2)).split())})
body.sort(key=lambda x: x["n"])
assert len(props) == len(body) == 25, (len(props), len(body))


def overlap(a, b):
    """Character-level similarity on letters/digits only (body text has words split by broken accents)."""
    import difflib
    la = re.sub(r"[^a-z0-9]", "", strip_acc(a))
    lb = re.sub(r"[^a-z0-9]", "", strip_acc(b.replace("O`", "e").replace("O ` ", "e").replace("O `", "e")))
    sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
    return sum(blk.size for blk in sm.get_matching_blocks()) / max(1, len(lb))


recs, qc = [], []
for p, bdy in zip(props, body):
    ov = overlap(p["text"], bdy["text"])
    if ov < 0.5:
        qc.append(f"Proposition {p['num']} : recouvrement faible ({ov:.2f}) avec la proposition {bdy['n']} du corps du texte, à vérifier.")
    num, f = p["num"], p["field"]
    pid, related = PID.get(num, PID.get(num.split(".")[0] + "." + num.split(".")[1], None) if "." in num else None) or PID[f]
    if num.startswith(("4.2", "4.3")):
        pid, related = PID[num[:3]]
    st = S.get(num, {})
    is_none = "donnees sont insuffisantes" in strip_acc(p["text"]) and "il est propose" not in strip_acc(p["text"])
    rec = {
        "recommendation_id": f"{DOC_ID}-P{num}",
        "pathology_id": pid, "pathology_name": PATHO[pid], "related_pathology_ids": related or None,
        "specialty": DOC["specialty"], "source_society": DOC["source_society"], "source_document_id": DOC_ID,
        "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
        "recommendation_number": f"Proposition {num} (Tableau 1) = proposition {bdy['n']} du texte",
        "clinical_question": FIELD_FR[f],
        "recommendation_text": p["text"], "recommendation_text_language": "fr",
        "population_concerned": "Femmes vivant avec un diabète de type 1 ou 2 antérieur à la grossesse" + (" et leurs nouveau-nés" if f == "5" else ""),
        "inclusion_criteria": None, "exclusion_criteria": "Diabète gestationnel (hors champ de ce consensus)",
        "diagnostic_criteria": st.get("diagnostic_criteria"), "biological_thresholds": st.get("biological_thresholds"),
        "imaging_criteria": st.get("imaging_criteria"), "treatment_indications": st.get("treatment_indications"),
        "medication": st.get("medication"), "dosage": st.get("dosage"), "administration_route": st.get("administration_route"),
        "treatment_duration": st.get("treatment_duration"), "contraindications": st.get("contraindications"),
        "monitoring": st.get("monitoring"), "follow_up": st.get("follow_up"), "emergency_management": st.get("emergency_management"),
        "pregnancy_postpartum_specifics": {"1": "Préconception", "2": "Grossesse", "3": "Accouchement", "4": "Post-partum", "5": "Nouveau-né"}[f],
        "evidence_level": f"{bdy['label'].replace('’', chr(39)).title()} - consensus formalisé d'experts (CFE, méthode GRADE non applicable selon les auteurs) ; Delphi : médiane {bdy['median']}, accord {bdy['accord']} %",
        "recommendation_grade": "Proposition de consensus formalisé d'experts (non gradée GRADE)" + (" - absence de proposition (données insuffisantes)" if is_none else ""),
        "version_tag": "CFE 2025", "supersedes": "Met à jour la partie diabète antérieur à la grossesse des RPC CNGOF « Diabète » de 2010 (diabète gestationnel non couvert).",
        "divergences": {"2.7.2": "Concordant : ESC 2025 CVD et grossesse, Recommendation Table 13 (I B) - objectif PA systolique < 140 et diastolique < 90 mmHg chez la femme enceinte.",
                        "1.3.3": "Concordant : ESC 2025 CVD et grossesse, Recommendation Table 13 - méthyldopa (I B), labétalol, métoprolol, inhibiteurs calciques dihydropyridiniques (I C) pour l'HTA de la grossesse."}.get(num),
        "source_url": SOURCE_URL,
        "source_page": f"PDF p. {p['table_page']} (p. {p['table_page'] + PRINTED_OFFSET}, Tableau 1) ; PDF p. {bdy['page']}" + (f"-{bdy['page_end']}" if bdy["page_end"] != bdy["page"] else "") + f" (p. {bdy['page'] + PRINTED_OFFSET}, proposition {bdy['n']})",
        "source_excerpt": " ".join(p["text"].split()[:25]) + (" ..." if len(p["text"].split()) > 25 else ""),
        "extraction_status": "VERIFIED" if ov >= 0.5 else "PARTIALLY_VERIFIED",
        "verification_method": f"Texte du Tableau 1 (synthèse) ; correspondance avec la proposition {bdy['n']} du corps du texte (recouvrement lexical {ov:.2f}) ; cotation Delphi relevée dans le corps.",
        "licence_note": LICENCE,
    }
    recs.append(rec)

# 3) Tableau 2 (preconception work-up) - left column reconstructed from the layout text, checked against the page
t2 = {"title": "Tableau 2 - Bilan préconceptionnel chez les femmes vivant avec un diabète.",
      "rows": ["Objectifs métaboliques (diabète de type 1 et de type 2) : HbA1c < 6,5 % ; temps dans la cible > 70 %",
               "Bilan de retentissement microangiopathique : fond d'œil ; créatinine plasmatique ; rapport microalbuminurie sur créatininurie",
               "Bilan de retentissement macroangiopathique : examen clinique cardiovasculaire ; ECG de repos",
               "Facteurs de risque cardiovasculaire associés : exploration d'une anomalie lipidique ; pression artérielle ; recherche de tabagisme",
               "Diabète de type 1 : TSH ; recherche de SAOS à l'interrogatoire si obésité associée",
               "Diabète de type 2 : recherche de SAOS à l'interrogatoire",
               "ECG : électrocardiogramme ; SAOS : syndrome d'apnées obstructives du sommeil."]}
t2_page = [i + 1 for i, p in enumerate(raw_pages) if "bilan preconceptionnel chez les femmes vivant avec un diabete" in strip_acc(p)][0]
lay_t2 = strip_acc(lay_pages[t2_page - 1])
missing = [w for w in ("hba1c < 6,5", "temps dans la cible > 70", "fond d", "creatinine plasmatique", "microalbuminurie sur creatininurie",
                       "examen clinique cardiovasculaire", "ecg de repos", "anomalie lipidique", "pression arterielle", "recherche de tabagisme",
                       "tsh", "recherche de saos", "si obesite") if w not in lay_t2]
if missing:
    qc.append(f"Tableau 2 : éléments non retrouvés sur la page : {missing}")

# 4) Chunks: one per field (propositions + Delphi), + Table 2 intact
def chunk(cid, text, pages, rids, q, ctype, pid="OB-22"):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": DOC["source_society"], "source_document_id": DOC_ID,
            "document_title": DOC["document_title"], "document_version": DOC["document_version"], "publication_date": DOC["publication_date"],
            "source_url": SOURCE_URL, "source_page": pages, "domain": "Obstétrique", "specialty": DOC["specialty"], "pathology_id": pid,
            "pathology_name": PATHO[pid], "recommendation_ids": rids, "clinical_question": q, "language": "fr", "extraction_status": "VERIFIED"}


chunks = []
for f in "12345":
    rs = [r for r in recs if r["clinical_question"] == FIELD_FR[f]]
    lines = [f"CNGOF/SFD - Diabète antérieur à la grossesse (CFE 2025) - {FIELD_FR[f]}."]
    for r in rs:
        dl = r["evidence_level"].split("Delphi : ")[1]
        lines.append(f"- {r['recommendation_number'].split(' (')[0]} [avis d'experts ; Delphi {dl}] : {r['recommendation_text']}")
    parts, cur, size = [], [], 0
    for l in lines[1:]:
        if cur and size + len(l) > 2800:
            parts.append(cur); cur, size = [], 0
        cur.append(l); size += len(l)
    parts.append(cur)
    for j, part in enumerate(parts, 1):
        rids = [r["recommendation_id"] for r in rs if any(l.startswith(f"- {r['recommendation_number'].split(' (')[0]} ") for l in part)]
        pgs = sorted({x.strip() for r in rs if r["recommendation_id"] in rids for x in r["source_page"].split(";")})
        head = lines[0] if len(parts) == 1 else f"{lines[0][:-1]} - partie {j}/{len(parts)}."
        chunks.append(chunk(f"{DOC_ID}-K{f}" + ("" if len(parts) == 1 else chr(96 + j)), "\n".join([head] + part), " ; ".join(pgs), rids, FIELD_FR[f], "recommendation_group"))
chunks.append(chunk(f"{DOC_ID}-T2", "CNGOF/SFD - Diabète antérieur à la grossesse (CFE 2025) - " + t2["title"] + "\n" + "\n".join("- " + r for r in t2["rows"]),
                    f"PDF p. {t2_page} (p. {t2_page + PRINTED_OFFSET})", [f"{DOC_ID}-P1.1", f"{DOC_ID}-P1.2"], FIELD_FR["1"], "table"))
chunks.append(chunk(f"{DOC_ID}-K-method",
    "CNGOF/SFD - Diabète antérieur à la grossesse (2025) - méthode : littérature jugée trop limitée pour appliquer GRADE et produire des RPC ; "
    "consensus formalisé d'experts (CFE). Propositions cotées par 65 relecteurs (échelle 1 à 9) ; validation si ≥ 75 % des réponses dans la même section "
    "avec une médiane ≥ 7 ; les 25 propositions ont été validées au premier tour. Toutes sont des avis d'experts. "
    "Hors champ : diabète gestationnel (RPC CNGOF de 2010 toujours en ligne sur cngof.fr).",
    f"PDF p. {[i + 1 for i, p in enumerate(raw_pages) if 'methode delphi' in strip_acc(p)][0]}", None, "Méthode et niveau de preuve", "methodology"))

# 5) Source document + NOT_FOUND entry for the gestational-diabetes part announced in the referential
sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
src = {"source_document_id": DOC_ID, **{k: DOC[k] for k in ("source_society", "document_title", "document_version", "publication_date")},
       "source_url": SOURCE_URL, "pdf_url": PDF_URL, "landing_url": "https://cngof.fr/rpc/", "access_date": "2026-11-14", "sha256": sha,
       "pages_total": 33, "journal_pages": "132-164", "language": "fr", "status": "en vigueur",
       "supersedes": "RPC CNGOF « Diabète » 2010, pour le diabète antérieur à la grossesse uniquement",
       "referential_annex_a_entry": "Diabète gestationnel (France) - « CNGOF - RPC Diabète et grossesse (2025) » (Vérifié) : le document réellement publié est un CFE CNGOF-SFD limité au diabète antérieur à la grossesse.",
       "pathology_ids": ["OB-22"],
       "counts": {"propositions": len(recs), "by_field": dict(Counter(r["clinical_question"] for r in recs)),
                  "delphi_median_9": sum(1 for r in recs if "médiane 9," in r["evidence_level"]),
                  "no_proposition_insufficient_data": sum(1 for r in recs if "absence de proposition" in r["recommendation_grade"]), "chunks": len(chunks)},
       "qc_notes": qc + ["Accents du corps du texte corrompus par la police du PDF : texte des propositions repris du Tableau 1 (propre).",
                         "Le PDF diffusé par cngof.fr porte un filigrane nominatif de l'éditeur : non recopié ; référence = DOI (article CC BY 4.0)."],
       "licence_note": LICENCE, "extraction_status": "VERIFIED"}
failed = [{"source_document_id": DOC_ID, "element": "CNGOF - RPC Diabète gestationnel 2025 (référentiel : OB-21, annexe A « Diabète gestationnel (France) »)",
           "status": "NOT_FOUND", "pathology_id": "OB-21",
           "reason": "La page RPC du CNGOF (cngof.fr/rpc, consultée le 2026-11-14) ne liste que « 2026 - Diabète antérieur à la grossesse » (CFE CNGOF-SFD, diabète préexistant) et « 2010 - Diabète ». Aucun document CNGOF 2025 sur le diabète gestationnel n'a été trouvé ; rien n'a été extrait pour OB-21. Nouvelle vérification le 2026-11-16 : le PDF déposé sur cngof.fr en novembre 2025 (uploads/2025/11/DIABETE20201020RPC.pdf) est la RPC CNGOF-SFD « Le diabète gestationnel » de 2010 (Mises à jour en Gynécologie et Obstétrique, 10 décembre 2010) ; la présentation « PSF 2025 - RPC du CNGOF » (réseau périnatal de Normandie, janvier 2026) ne porte que sur le diabète antérieur à la grossesse ; aucune recommandation HAS 2025 sur le diabète gestationnel n'a été trouvée (la page HAS renvoie au rapport de 2005).",
           "source_url": "https://cngof.fr/rpc/"}]

os.makedirs(out_dir, exist_ok=True)


def upsert(name, rows):
    path = os.path.join(out_dir, name)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") != DOC_ID] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for l in keep:
            fh.write(l + "\n")
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


for r in recs + chunks:
    for k, v in r.items():
        if isinstance(v, str) and WM.search(v):
            raise SystemExit(f"watermark found in {k}")
upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", [src])
upsert("failed_extractions.jsonl", failed)
print(json.dumps(src["counts"], ensure_ascii=False, indent=1))
print("status:", Counter(r["extraction_status"] for r in recs), "| chunk max:", max(len(c["text"]) for c in chunks))
for q in src["qc_notes"]:
    print("QC:", q)
