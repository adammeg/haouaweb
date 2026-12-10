"""ESGO-ESTRO-ESP 2025 endometrial carcinoma: prognostic risk groups (publisher version, Lancet Oncol 2025;26:e423-35).

Usage: python -I build_esgo_risk_groups_2025.py <publisher_raw_txt> <measured_colours_txt> <out_dir>

Figure 3 ('Definition of risk groups based on FIGO 2023 staging and molecular classification', p. e427-e428) encodes the
risk group by cell colour only. The allocation is therefore taken from the publisher's own prose ('Low risk includes
four categories ...', p. e430-e431), written below as ALLOC, and checked two ways:
  1. every prose passage used is found verbatim in the publisher text;
  2. every cell's colour, measured on the rendered PDF pages (esgo_fig3/: sampling script, points, measurements), must
     match the colour of the group given by the prose (green low, yellow intermediate, orange high-intermediate,
     red high, grey uncertain, white = not applicable / no colour).
Writes 2 self-contained chunks (figure grid, definitions + thresholds); run after build_esgo_ec_2025.py and
verify_esgo_ec_2025_publisher.py. Figure 4 (same groups by anatomical extent and LVSI) is not structured separately.
"""
import json, os, re, sys
from collections import Counter

pub_raw, colours_path, out_dir = sys.argv[1:4]
DOC_ID = "ESGO-ESTRO-ESP-EC-2025"
PUB_URL = "https://www.bgcs.org.uk/wp-content/uploads/2025/08/ESGO-guidelines-2025.pdf"
text = " ".join(open(pub_raw, encoding="utf-8").read().replace("­ ", "").replace("­", "").split())
norm = lambda s: re.sub(r"[^a-z0-9%<≥]", "", s.lower())
NT = norm(text)

SUB = ["POLEmut", "MMRd", "NSMP_LG", "NSMP_HG", "p53abn"]
SUB_LABEL = {"POLEmut": "POLEmut", "MMRd": "MMRd", "NSMP_LG": "NSMP bas grade et RE positif",
             "NSMP_HG": "NSMP haut grade et/ou RE négatif", "p53abn": "p53abn"}
# stage rows exactly as printed in figure 3 (description column copied from the figure)
ROWS = [
    ("IA1", "Low-grade endometrioid, confined to polyp or endometrium (no myoinvasion)"),
    ("IA2", "Low-grade endometrioid, myoinvasion <50%, no or focal lymphovascular space invasion"),
    ("IA3", "Low-grade endometrioid carcinoma of the endometrium and ovary"),
    ("IB", "Low-grade endometrioid, myoinvasion ≥50%, no or focal lymphovascular space invasion"),
    ("IC", "High-grade histologies, limited to polyp or endometrium"),
    ("IIA", "Low-grade endometrioid, invasion of the cervical stroma"),
    ("IIB", "Low-grade endometrioid, substantial lymphovascular space invasion"),
    ("IIC_a", "High-grade histologies, myoinvasion - MMRd: myoinvasion <50%, no or focal lymphovascular space invasion"),
    ("IIC_b", "High-grade histologies, myoinvasion - MMRd: myoinvasion ≥50%, no or focal lymphovascular space invasion"),
    ("IIC_c", "High-grade histologies, myoinvasion - MMRd: cervical stromal invasion, no or focal lymphovascular space invasion"),
    ("IIC_d", "High-grade histologies, myoinvasion - MMRd: substantial lymphovascular space invasion"),
    ("IIIA1", "Spread to ovary or fallopian tube (except when meeting stage IA3 criteria)"),
    ("IIIA2", "Involvement of uterine subserosa or spread through the uterine serosa"),
    ("IIIB1", "Metastasis or direct spread to the vagina, parametria, or both"),
    ("IIIB2", "Metastasis to the pelvic peritoneum"),
    ("IIIC1i", "Pelvic lymph node metastasis - micrometastasis"),
    ("IIIC1ii", "Pelvic lymph node metastasis - macrometastasis"),
    ("IIIC2i", "Para-aortic lymph node metastasis (up to renal vessels) - micrometastasis"),
    ("IIIC2ii", "Para-aortic lymph node metastasis (up to renal vessels) - 'Micrometastasis' [sic, libellé imprimé]"),
    ("IVA", "Invasion of the mucosa and/or the intestinal mucosa"),
]
# allocation from the publisher prose (quoted passages are checked verbatim below)
PROSE = {
    "low": "Low risk includes four categories (figures 3, 4; green cells). First, stages IA molecular (m; IA1, IA2, or IA3) POLEmut, MMRd, or NSMP low-grade and oestrogen receptor-positive endometrial carcinoma. Second, stage IBm POLEmut endometrial carcinoma. Third, stage ICm POLEmut or MMRd endometrial carcinoma. Fourth, stages IIm (IIA, IIB, or IIC) POLEmut endometrial carcinoma.",
    "intermediate": "Intermediate risk includes three categories (figures 3, 4; yellow cells). First, stage IBm MMRd or NSMP low-grade and oestrogen receptor-positive endometrial carcinoma. Second, stage IIAm NSMP low-grade and oestrogen receptor-positive endometrial carcinoma. Third, stage IICm MMRd endometrial carcinoma with myoinvasion (regardless of depth of myometrial invasion), without cervical stromal invasion and without substantial lymphovascular space invasion.",
    "high_intermediate": "High–intermediate risk includes three categories (figures 3, 4; orange cells). First, stage IIAm MMRd endometrial carcinoma. Second, stage IIBm MMRd, or NSMP low-grade and oestrogen receptor-positive endometrial carcinoma. Third, stage IICm MMRd endometrial carcinoma with cervical invasion (independent of lymphovascular space invasion) or with substantial lymphovascular space invasion.",
    "high": "High-risk includes four categories (figures 3, 4; red cells). First, stages IA2m, IA3m, or IBm NSMP high- grade or oestrogen receptor-negative (or both), or stages IA2m, IA3m, or IBm p53abn endometrial carcinomas. Second, stages IIm (IIA, IIB, or IIC) NSMP high-grade or oestrogen receptor-negative (or both), or p53abn endometrial carcinoma. Third, stages IIIm (IIIA, IIIB, or IIIC) MMRd, NSMP low-grade and oestrogen receptor-positive, NSMP high-grade or oestrogen",
    "high_cont": "receptor-negative (or both), or p53abn endometrial carcinomas. Fourth, stages IVAm MMRd, NSMP low-grade and oestrogen receptor-positive, NSMP high- grade or oestrogen receptor-negative (or both), or p53abn endometrial carcinomas.",
    "uncertain": "Uncertain risk includes two categories in early-stage disease (stages I and II) and two categories in advanced disease (stages III and IV; figures 3, 4; grey cells). In early- stage disease, uncertain risk categories consist of first, stage IA1m NSMP high-grade or oestrogen receptor- negative (or both), or p53abn endometrial carcinoma, and second, stage ICm NSMP high-grade or oestrogen receptor-negative (or both), or p53abn endometrial carcinoma.",
    "uncertain_adv": "In advanced stage disease, uncertain risk categories consist of first, stage IIIm POLEmut endometrial carcinoma and second, stage IVA POLEmut endometrial carcinoma.",
    "fn_stages": "There are two specific, molecularly defined FIGO stages: IAm POLEmut (stages I and II disease with a pathogenic POLE mutation) and stage IICm p53abn (stages I and II disease with a p53 abnormality and myometrial invasion).",
    "fn_nsmp": "Thus, in FIGO stages referring to low-grade endometrioid carcinomas (ie, IA1, IA2, IA3, IB, IIA, and IIB) only the oestrogen receptor-negative cases apply in the molecular subgroup NSMP high-grade or oestrogen receptor-negative (or both).",
    "thresholds": "Prognostic risks are defined as estimated overall 5-year risk of recurrence in the low-risk group (<8%), intermediate-risk group (8–14%), high–intermediate-risk group (15–24%), and high-risk group (≥25%).",
}
III = ["IIIA1", "IIIA2", "IIIB1", "IIIB2", "IIIC1i", "IIIC1ii", "IIIC2i", "IIIC2ii"]
IIC = ["IIC_a", "IIC_b", "IIC_c", "IIC_d"]
A = {}
def put(rows, subs, g):
    for r in rows:
        for s in subs:
            assert (r, s) not in A, (r, s); A[(r, s)] = g
put(["IA1", "IA2", "IA3"], ["POLEmut", "MMRd", "NSMP_LG"], "low"); put(["IB"], ["POLEmut"], "low")
put(["IC"], ["POLEmut", "MMRd"], "low"); put(["IIA", "IIB"] + IIC, ["POLEmut"], "low")
put(["IB"], ["MMRd", "NSMP_LG"], "intermediate"); put(["IIA"], ["NSMP_LG"], "intermediate"); put(["IIC_a", "IIC_b"], ["MMRd"], "intermediate")
put(["IIA"], ["MMRd"], "high_intermediate"); put(["IIB"], ["MMRd", "NSMP_LG"], "high_intermediate"); put(["IIC_c", "IIC_d"], ["MMRd"], "high_intermediate")
put(["IA2", "IA3", "IB", "IIA", "IIB"] + IIC, ["NSMP_HG", "p53abn"], "high"); put(III + ["IVA"], ["MMRd", "NSMP_LG", "NSMP_HG", "p53abn"], "high")
put(["IA1", "IC"], ["NSMP_HG", "p53abn"], "uncertain"); put(III + ["IVA"], ["POLEmut"], "uncertain")
put(["IC"] + IIC, ["NSMP_LG"], "na")  # printed 'NA' (low-grade NSMP cannot be a high-grade histology stage)
assert len(A) == len(ROWS) * len(SUB), len(A)
GROUP_FR = {"low": "faible", "intermediate": "intermédiaire", "high_intermediate": "intermédiaire-élevé", "high": "élevé",
            "uncertain": "incertain (données insuffisantes)", "na": "non applicable (NA)"}
COLOUR = {"low": "208,224,168", "intermediate": "256,232,144", "high_intermediate": "248,176,144", "high": "224,160,152",
          "uncertain": "184,184,184", "na": "256,256,256"}

# 1) prose check
prose_ok = {k: norm(v) in NT for k, v in PROSE.items()}
# 2) colour check
measured = {}
for line in open(colours_path, encoding="utf-8-sig"):
    if "|" in line:
        k, c = line.strip().split("|"); r, s = k.split(":"); measured[(r, s)] = c
colour_ok = {cell: measured.get(cell) == COLOUR[g] for cell, g in A.items()}
bad = [(c, A[c], measured.get(c)) for c, ok in colour_ok.items() if not ok]
verified = all(prose_ok.values()) and not bad

CODE = {"POLEmut": "POLEmut", "MMRd": "MMRd", "NSMP_LG": "NSMP-BG/RE+", "NSMP_HG": "NSMP-HG/RE-", "p53abn": "p53abn"}
SHORT = {"low": "faible", "intermediate": "interm.", "high_intermediate": "interm.-élevé", "high": "élevé", "uncertain": "incertain", "na": "NA"}
lines, i = [], 0
while i < len(ROWS):  # consecutive rows with identical allocation are grouped (all sub-stages and descriptions kept)
    j = i
    while j + 1 < len(ROWS) and all(A[(ROWS[j + 1][0], s_)] == A[(ROWS[i][0], s_)] for s_ in SUB):
        j += 1
    grp = ROWS[i:j + 1]
    head = " ; ".join(f"{r.split('_')[0]} ({d})" for r, d in grp)
    cells = " | ".join(f"{CODE[s_]} {SHORT[A[(ROWS[i][0], s_)]]}" for s_ in SUB)
    lines.append(f"- {head} → {cells}")
    i = j + 1
grid = ("ESGO-ESTRO-ESP 2025 (cancer de l'endomètre) - Figure 3 : groupes de risque pronostique selon le stade FIGO 2023 et la classification moléculaire "
        "(version éditeur, Lancet Oncol 2025, p. e427-e428). Couleur des cases : vert = risque faible, jaune = intermédiaire, orange = intermédiaire-élevé, "
        "rouge = élevé, gris = incertain (données insuffisantes) ; interm. = intermédiaire ; NSMP-BG/RE+ = NSMP bas grade et RE positif ; "
        "NSMP-HG/RE- = NSMP haut grade et/ou RE négatif.\n" + "\n".join(lines) +
        "\nNon classés dans la figure (cases sans couleur) : stades III ou IVA avec maladie résiduelle, IVB (métastases péritonéales hors pelvis), IVC (métastases à distance). "
        "Notes de la figure (texte éditeur) : " + PROSE["fn_stages"] + " " + PROSE["fn_nsmp"])
defs = ("ESGO-ESTRO-ESP 2025 (cancer de l'endomètre) - définition des groupes de risque pronostique (version éditeur, p. e428, e430-e431). "
        "Seuils (risque global de récidive à 5 ans) : faible < 8 %, intermédiaire 8-14 %, intermédiaire-élevé 15-24 %, élevé ≥ 25 % "
        "(le manuscrit accepté indiquait 8-15 %, 15-25 % et > 25 %). Texte de l'éditeur :\n" +
        "\n".join(f"- {PROSE[k]}" for k in ("thresholds", "low", "intermediate", "high_intermediate")) +
        f"\n- {PROSE['high']} {PROSE['high_cont']}\n- {PROSE['uncertain']} {PROSE['uncertain_adv']}")
ids = [f"{DOC_ID}-R{n:03d}" for n in range(42, 55)]
base = next(json.loads(l) for l in open(os.path.join(out_dir, "clinical_chunks.jsonl"), encoding="utf-8") if json.loads(l)["source_document_id"] == DOC_ID)
common = {k: base[k] for k in ("source_society", "source_document_id", "document_title", "document_version", "publication_date", "domain", "specialty",
                                "pathology_id", "pathology_name")}
status = "VERIFIED" if verified else "PARTIALLY_VERIFIED"
chunks = [
    {**common, "chunk_id": f"{DOC_ID}-RG-FIG3", "chunk_type": "risk_group_table", "text": grid, "source_url": PUB_URL,
     "source_page": "p. e427-e428 (Figure 3, version éditeur)", "recommendation_ids": ids, "clinical_question": "Groupes de risque pronostique (Figure 3)",
     "language": "fr+en", "cell_count": len(A), "verification": {"prose_verbatim": prose_ok, "cells_colour_match": f"{sum(colour_ok.values())}/{len(A)}"},
     "extraction_status": status},
    {**common, "chunk_id": f"{DOC_ID}-RG-DEF", "chunk_type": "risk_group_definition", "text": defs, "source_url": PUB_URL,
     "source_page": "p. e428, p. e430-e431 (version éditeur)", "recommendation_ids": ids, "clinical_question": "Définition des groupes de risque pronostique",
     "language": "fr+en", "extraction_status": "VERIFIED" if all(prose_ok.values()) else "PARTIALLY_VERIFIED"},
]
assert all(len(c["text"]) < 3700 for c in chunks), [len(c["text"]) for c in chunks]
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
keep = [l.rstrip("\n") for l in open(cp, encoding="utf-8") if l.strip() and not json.loads(l)["chunk_id"].startswith(f"{DOC_ID}-RG-")]
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for l in keep:
        f.write(l + "\n")
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["counts"]["risk_group_chunks"] = len(chunks)
        s["qc_notes"] = [q for q in s["qc_notes"] if not q.startswith("Groupes de risque")] + [
            f"Groupes de risque (Figure 3) : {len(A)} cases, texte éditeur retrouvé mot pour mot {sum(prose_ok.values())}/{len(prose_ok)}, "
            f"couleurs mesurées conformes {sum(colour_ok.values())}/{len(A)}. Seuils éditeur 8-14 / 15-24 / ≥ 25 % (manuscrit : 8-15 / 15-25 / > 25 %)."]
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print("cells", len(A), dict(Counter(A.values())), "| prose", prose_ok, "| colour mismatches", bad, "| lengths", [len(c["text"]) for c in chunks])
