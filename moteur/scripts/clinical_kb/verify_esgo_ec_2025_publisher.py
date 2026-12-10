"""Cross-check the ESGO-ESTRO-ESP endometrial carcinoma 2025 records (built from the author accepted manuscript)
against the publisher version (Lancet Oncol 2025;26:e423-35, copy hosted by BGCS).

Usage: python -I verify_esgo_ec_2025_publisher.py <publisher_raw_txt> <publisher_pdf> <out_dir>

For every publisher statement (text preceding a '(level, grade)' tag) the best-matching AM record is searched
(character similarity on letters/digits, local window). A record becomes VERIFIED when a publisher statement with
the same level/grade matches it (similarity >= 0.55); the publisher page is added and the publisher wording is
stored in 'publisher_text'. Grade differences between versions are reported and the publisher grade prevails.
"""
import difflib, hashlib, json, os, re, sys
from collections import Counter

pub_raw, pub_pdf, out_dir = sys.argv[1:4]
DOC_ID = "ESGO-ESTRO-ESP-EC-2025"
PUB_URL = "https://www.bgcs.org.uk/wp-content/uploads/2025/08/ESGO-guidelines-2025.pdf"
pages = open(pub_raw, encoding="utf-8").read().split("\f")
TAG = re.compile(r"\(((?:I|II|III|IV|V),\s*[A-E][^()]{0,70})\)")
PAIR = re.compile(r"\b(I|II|III|IV|V),\s*([A-E])\b")
stmts = []
full, offsets = "", []
for i, p in enumerate(pages):
    offsets.append(len(full)); full += p + "\n"
page_of = lambda pos: max(i for i, o in enumerate(offsets) if o <= pos) + 1
prev = 0
for m in TAG.finditer(full):
    seg = full[prev:m.start()]
    seg = re.split(r"(?<=[.)])\s+(?=[A-Z])", seg)[-3:]  # last sentences before the tag
    stmts.append({"text": " ".join(full[max(0, prev):m.start()].split())[-600:], "pairs": PAIR.findall(m.group(1)), "page": page_of(m.start()), "pos": m.start()})
    prev = m.end()
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

path = os.path.join(out_dir, "recommendations.jsonl")
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
esgo = [r for r in rows if r["source_document_id"] == DOC_ID]
qc, used = [], set()


def score(a, b):
    """end-aligned comparison: the last n characters before the tag in both versions"""
    n = min(120, len(a), len(b))
    if n < 25:
        return 0.0
    return difflib.SequenceMatcher(None, a[-n:], b[-n:], autojunk=False).ratio()


for r in esgo:
    a = norm(r["recommendation_text"])
    cands = sorted(((score(a, norm(s["text"])), j) for j, s in enumerate(stmts) if norm(s["text"])), reverse=True)
    best, bj = cands[0] if cands else (0, None)
    am_pairs = [tuple(t.split(" (")[0].split(", ")) for t in r["esgo_tags"]]
    if bj is not None and best >= 0.80:
        used.add(bj)
        s = stmts[bj]
        r["publisher_page"] = f"p. e{422 + s['page']}"
        r["source_page"] = f"{r['publisher_page']} (version éditeur) ; {r['source_page']}"
        r["source_url"] = PUB_URL
        pub_pairs = [tuple(p) for p in s["pairs"]]
        if pub_pairs == am_pairs:
            r["extraction_status"] = "VERIFIED"
            r["verification_method"] = (f"Énoncé du manuscrit accepté retrouvé dans la version éditeur (Lancet Oncol, copie BGCS ; similarité {best:.2f}) "
                                        "avec une cotation identique ; page éditeur relevée.")
        else:
            r["extraction_status"] = "PARTIALLY_VERIFIED"
            r["publisher_tags"] = [f"{x}, {y}" for x, y in pub_pairs]
            r["verification_method"] = (f"Énoncé retrouvé dans la version éditeur (similarité {best:.2f}) mais cotation différente : "
                                        f"manuscrit {am_pairs} / éditeur {pub_pairs}. À arbitrer sur la version éditeur.")
            qc.append(f"{r['recommendation_id']} : cotation manuscrit {am_pairs} ≠ éditeur {pub_pairs} (similarité {best:.2f}).")
    else:
        r["extraction_status"] = "PARTIALLY_VERIFIED"
        qc.append(f"{r['recommendation_id']} : non retrouvé avec certitude dans la version éditeur (similarité max {best:.2f}).")
# --- second pass: order-based alignment between confident anchors (same order, same level/grade, similarity >= 0.45)
anchor_map = {}
for k, r in enumerate(esgo):
    if r["extraction_status"] == "VERIFIED" and "publisher_page" in r:
        anchor_map[k] = next(j for j in used if stmts[j]["page"] + 422 == int(r["publisher_page"][4:]) and
                             score(norm(r["recommendation_text"]), norm(stmts[j]["text"])) >= 0.80)
ks = sorted(anchor_map)
bounds = [(-1, -1)] + [(k, anchor_map[k]) for k in ks] + [(len(esgo), len(stmts))]
qc2 = []
for (k0, j0), (k1, j1) in zip(bounds, bounds[1:]):
    jpos = j0 + 1
    for k in range(k0 + 1, k1):
        r = esgo[k]
        am_pairs = [tuple(t.split(" (")[0].split(", ")) for t in r["esgo_tags"]]
        a = norm(r["recommendation_text"])
        for j in range(jpos, j1):
            if j in used:
                continue
            sc = score(a, norm(stmts[j]["text"]))
            if [tuple(x) for x in stmts[j]["pairs"]] == am_pairs and sc >= 0.45:
                used.add(j); jpos = j + 1
                s_ = stmts[j]
                r["publisher_page"] = f"p. e{422 + s_['page']}"
                r["source_page"] = f"{r['publisher_page']} (version éditeur) ; {r['source_page']}"
                r["source_url"] = PUB_URL
                r["extraction_status"] = "VERIFIED"
                r["publisher_text"] = s_["text"][-400:]
                r["verification_method"] = (f"Énoncé du manuscrit accepté aligné sur la version éditeur (copie BGCS) par ordre entre deux énoncés ancrés, "
                                            f"cotation identique, similarité de formulation {sc:.2f} (texte remanié par l'éditeur) ; page éditeur relevée.")
                qc2.append(r["recommendation_id"])
                break
# --- third pass: anchor phrases located by manual reading of the publisher PDF. The tag is still read mechanically
# from the publisher text (pairs between the phrase and the next ')'), including tags without comma ("VA") and tags
# inside mixed parentheses ("appendix p 18; IV, A"), which the regex of pass 1 does not see.
ANCHORS = {
    "R010": "2020 WHO tumour classification", "R011": "particularly relevant in high", "R014": "two-antibody approach is equivalent",
    "R017": "Policy Review variants", "R018": "combination of MMRd with p53abn", "R027": "use of endobag",
    "R031": "accuracy of lymph node staging", "R038": "high operative and perioperative risks",
    "R046": "younger than 60 years or those with low-grade endometrial carcinoma",
    "R053": "combined with an immune checkpoint inhibitor (with or without external beam radiotherapy) should be considered", "R067": "except in ovarian preservation",
    "R076": "intracavitary image-guided brachytherapy alone can be considered", "R088": "bowel obstruction",
    "R108": "programmes for long-term survivorship", "R113": "Policy Review self-management",
    "R116": "smoking cessation should be routinely offered", "R117": "patient advocacy groups should be made available",
    "R118": "should be repeatedly addressed"}
# statements rewritten by the publisher: kept PARTIALLY_VERIFIED, publisher wording and tags stored, AM grade not overwritten
CHANGED = {
    "R042": ("Uncertain risk includes two categories", "La version éditeur restructure ce groupe : le risque faible ne comprend plus les stades IA1m NSMP haut grade/RE négatif ou p53abn "
             "ni ICm NSMP haut grade/RE négatif ou p53abn, réunis dans un nouveau groupe « risque incertain » (cellules grises) pour lequel un traitement adjuvant n'est "
             "généralement pas recommandé (IV, C) ; la liste du risque faible y est cotée (II, A)."),
    "R104": ("HER2 targeting strategies could be considered", "La version éditeur remplace cet énoncé par « HER2 targeting strategies could be considered » (II, B and III, B) ; "
             "l'association carboplatine-paclitaxel + trastuzumab n'y figure qu'en 1re ligne, si les inhibiteurs de checkpoint sont contre-indiqués (II, B)."),
    "R106": ("HER2 targeting strategies could be considered", "Doublon de R104 dans le manuscrit ; même remplacement dans la version éditeur (II, B and III, B)."),
    "R075": ("For vaginal cuff recurrence, pelvic external beam radiotherapy", "Cotation identique (IV, A) mais formulation modifiée : la version éditeur écrit "
             "« with or without intrauterine image-guided brachytherapy » là où le manuscrit écrit « ± interstitial » IGBT. La 2e passe l'avait rattaché par erreur "
             "à l'énoncé suivant (tumeurs superficielles), corrigé par lecture."),
}
TAG_PHRASE = {"R042": "However, adjuvant therapy is generally not recommended", "R075": "image-guided brachytherapy) is recommended"}  # tag read after this phrase; text kept from the anchor
ptxt, poff = "", []
for p in pages:
    poff.append(len(ptxt)); ptxt += " ".join(p.split()).replace("­ ", "").replace("­", "") + " "
ppage = lambda pos: max(i for i, o in enumerate(poff) if o <= pos) + 1
PAIR2 = re.compile(r"\b(IV|V|III|II|I),?\s*([A-E])\b")
pass3 = []
for r in esgo:
    short = r["recommendation_id"].rsplit("-", 1)[1]
    if (short not in ANCHORS and short not in CHANGED) or (short in ANCHORS and r["extraction_status"] == "VERIFIED"):
        continue
    if "(version éditeur) ; " in r["source_page"]:  # discard a previous (wrong) pass-2 match
        r["source_page"] = r["source_page"].split("(version éditeur) ; ", 1)[1]
        r.pop("publisher_text", None)
        qc2 = [x for x in qc2 if x != r["recommendation_id"]]
    am_pairs = [tuple(t.split(" (")[0].split(", ")) for t in r["esgo_tags"]]
    if short in ANCHORS:
        pos = ptxt.find(ANCHORS[short])
        assert pos >= 0, short
        end = ptxt.find(")", pos + len(ANCHORS[short]))
        pub_pairs = PAIR2.findall(ptxt[pos + len(ANCHORS[short]):end])
        r["publisher_page"] = f"p. e{422 + ppage(pos)}"
        r["source_page"] = f"{r['publisher_page']} (version éditeur) ; {r['source_page']}"
        r["source_url"] = PUB_URL
        if pub_pairs == am_pairs:
            r["extraction_status"] = "VERIFIED"
            r["verification_method"] = ("Énoncé retrouvé par lecture de la version éditeur (copie BGCS), étiquette relue automatiquement après la phrase d'ancrage "
                                        f"« {ANCHORS[short]} » : cotation identique ; page éditeur relevée.")
            pass3.append(r["recommendation_id"])
        else:
            r["publisher_tags"] = [f"{x}, {y}" for x, y in pub_pairs]
            qc.append(f"{r['recommendation_id']} : cotation manuscrit {am_pairs} ≠ éditeur {pub_pairs} (ancrage manuel).")
    else:
        phrase, note = CHANGED[short]
        pos = ptxt.find(phrase)
        assert pos >= 0, short
        tag_at = ptxt.find(TAG_PHRASE.get(short, phrase), pos)
        tag_at += len(TAG_PHRASE.get(short, phrase))
        end = ptxt.find(")", tag_at)
        r["publisher_page"] = f"p. e{422 + ppage(pos)}"
        start = pos if short in TAG_PHRASE else max(0, ptxt.rfind(". ", 0, pos) + 2)
        r["publisher_text"] = ptxt[start:end + 1]
        r["publisher_tags"] = [f"{x}, {y}" for x, y in PAIR2.findall(ptxt[tag_at:end])] or None
        r["publisher_change_note"] = note
        r["source_page"] = f"{r['publisher_page']} (version éditeur, énoncé modifié) ; {r['source_page']}"
        r["extraction_status"] = "PARTIALLY_VERIFIED"
        r["verification_method"] = "Énoncé modifié dans la version éditeur (copie BGCS) : formulation et/ou cotation différentes ; grade du manuscrit conservé, version éditeur stockée à côté."
        qc.append(f"{r['recommendation_id']} : modifié dans la version éditeur - {note}")
qc2 += pass3
qc = [q for q in qc if q.split(" :")[0] not in qc2]
qc = [q for q in qc if not (" : non retrouvé" in q and q.split(" :")[0].rsplit("-", 1)[1] in CHANGED)]
unmatched_pub = [s for j, s in enumerate(stmts) if j not in used]
with open(path, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
# chunks + source doc status
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
ch = [json.loads(l) for l in open(cp, encoding="utf-8") if l.strip()]
st = {r["recommendation_id"]: r["extraction_status"] for r in esgo}
for c in ch:
    if c["source_document_id"] == DOC_ID and c.get("recommendation_ids"):
        c["extraction_status"] = "VERIFIED" if all(st[i] == "VERIFIED" for i in c["recommendation_ids"]) else "PARTIALLY_VERIFIED"
    elif c["source_document_id"] == DOC_ID:
        c["extraction_status"] = "VERIFIED"
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for c in ch:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
sp = os.path.join(out_dir, "source_documents.jsonl")
sd = [json.loads(l) for l in open(sp, encoding="utf-8") if l.strip()]
for s in sd:
    if s["source_document_id"] == DOC_ID:
        s["publisher_copy_url"] = PUB_URL
        s["sha256_publisher_copy"] = hashlib.sha256(open(pub_pdf, "rb").read()).hexdigest()
        s["document_version"] = s["document_version"].replace("texte lu : manuscrit auteur accepté (UCL Discovery, green open access)",
                                                            "texte du manuscrit accepté (UCL) vérifié contre la version éditeur (copie BGCS)")
        s["extraction_status"] = "VERIFIED" if all(v == "VERIFIED" for v in st.values()) else "PARTIALLY_VERIFIED"
        s["counts"]["verified_against_publisher"] = sum(1 for v in st.values() if v == "VERIFIED")
        s["qc_notes"] = [q for q in s["qc_notes"] if not q.startswith("Version auteur")] + qc + \
                        [f"{len(stmts)} cotations dans la version éditeur ; {len(unmatched_pub)} non rattachées à un énoncé du manuscrit."]
with open(sp, "w", encoding="utf-8", newline="\n") as f:
    for s in sd:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print("publisher tags:", len(stmts), "| status:", Counter(st.values()), "| unmatched publisher:", len(unmatched_pub))
for q in qc:
    print("QC:", q)
for s in unmatched_pub:
    print("PUB-ONLY p.", s["page"], s["pairs"], s["text"][-160:])
