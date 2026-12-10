"""Open-access batch 1 (21/11/2026): six guidelines cited by the referential for fiches without clinical content, from their
JATS XML (Europe PMC full text).

Usage: python -I build_oa_batch1.py <batch_dir> <out_dir> [--dry [filter]]

  - ISUOG-MRI-2023   ISUOG Practice Guidelines (updated): performance of fetal MRI (EC-06): paragraphs ending with
                     '(GOOD PRACTICE POINT)' or '(GRADE OF RECOMMENDATION: x)'; identical repeats kept once.
  - EULAR-WH-2017    EULAR recommendations for women's health ... in SLE and/or APS (OB-27): Table 1, one record per
                     numbered sub-statement (1.1, 1.2 ...) or per topic when not subdivided; LoE/GoR printed in parentheses
                     inside the text are kept in the text and copied to evidence_level / recommendation_grade when a
                     statement carries a single '(LoE/GoR)'; level of agreement (LoA) of the row in document_remark.
  - WPATH-SOC8-2022  Standards of Care for the Health of Transgender and Gender Diverse People, version 8 (GY-44):
                     statements '<chapter>.<n>- We recommend|suggest ...'; SOC-8 statements are not graded, the wording is
                     stated; repeated statements kept once (other occurrence compared).
  - TURNER-2024      Clinical practice guidelines for the care of girls and women with Turner syndrome (GY-08):
                     'R x.y' statements of the boxed texts, compared with the 'Summary of recommendations' list; strength
                     from the document's printed convention (recommend = strong, suggest = weak); quality ⨁/○ as printed.
  - MUSA-2022        Consensus on revised MUSA definitions of adenomyosis (GY-12): Table 2 (general consensus statements)
                     and Table 3 (definitions) as table chunks (consensus definitions, no graded recommendation).
  - SAGES-LAP-PREG-2024 SAGES guidelines for the use of laparoscopy during pregnancy (OB-35): 'The panel suggests/recommends
                     ... (conditional|strong recommendation, <certainty>)' statements under each key question.
Verification: text is the publisher's structured full text (no layout extraction). Each record's text is found in an
independent flattening of the whole article (itertext, normalised); counts compared with the counts stated in the article
when stated; statements printed twice compared; negative control on altered copies. PDF not fetched (PMC page with a
proof-of-work check, not bypassed).
"""
import hashlib, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
DOCS = {
    "ISUOG-MRI-2023": dict(soc="ISUOG", pid="EC-06", rel=["OB-11"], dom=("Échographie / imagerie", "Imagerie fœtale"), date="2023-02",
                           ref="EC-06 « ISUOG – Practice Guidelines : performance of fetal magnetic resonance imaging »"),
    "EULAR-WH-2017": dict(soc="EULAR", pid="OB-27", rel=None, dom=("Obstétrique", "Obstétrique / maladies auto-immunes"), date="2017-03",
                          ref="OB-27 « EULAR – Recommendations for women's health, family planning, ART, pregnancy and menopause in SLE and/or APS »"),
    "WPATH-SOC8-2022": dict(soc="WPATH", pid="GY-44", rel=None, dom=("Gynécologie", "Gynécologie / santé des personnes transgenres"), date="2022-09",
                            ref="GY-44 « WPATH – Standards of Care for the Health of Transgender and Gender Diverse People, version 8 »"),
    "TURNER-2024": dict(soc="International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires)", pid="GY-08", rel=None,
                        dom=("Gynécologie", "Gynécologie / endocrinologie"), date="2024-05",
                        ref="GY-08 « International Turner Syndrome Consensus Group – Clinical practice guidelines »"),
    "MUSA-2022": dict(soc="MUSA group (IOTA/IDEA)", pid="GY-12", rel=["EC-07"], dom=("Gynécologie", "Gynécologie / adénomyose"), date="2022-07",
                      ref="GY-12 « MUSA – Morphological Uterus Sonographic Assessment : révision du consensus (2022) »"),
    "SAGES-LAP-PREG-2024": dict(soc="SAGES", pid="OB-35", rel=["OB-07"], dom=("Obstétrique", "Obstétrique / chirurgie non obstétricale"), date="2024-05",
                                ref="OB-35 « SAGES – Guidelines for the use of laparoscopy during pregnancy »"),
}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("‐", "-").replace("–", "-").replace("µ", "μ")
    return re.sub(r"[^0-9a-zμ⊕⨁○◯]+", "", s.lower())


def load(p):
    s = open(p, encoding="utf-8").read()
    assert "<!ENTITY" not in s
    s = re.sub(r"<!DOCTYPE[^>]*>", "", s)
    return ET.fromstring(s)


def txt(e):
    return " ".join("".join(e.itertext()).split()) if e is not None else ""


def mkrec(d, rid, num, part, q, text, grade, ev, method, remark=None, stype="recommandation", ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
            "specialty": d["dom"][1], "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
            "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": part,
            "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "en", "statement_type": stype,
            "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": ev, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": d["url"],
            "source_page": d["pages"], "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": d["lic"]}


def mkchunk(d, cid, ctype, q, text, rec_ids=(), ok=True):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": d["url"],
            "source_page": d["pages"], "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"],
            "pathology_name": PATH[d["pid"]]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "en",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


M = ("Texte intégral structuré de l'éditeur (XML JATS, Europe PMC) ; énoncé retrouvé dans un aplatissement indépendant de tout "
     "l'article ; témoin négatif rejeté.")
recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    p = os.path.join(batch, name + ".xml")
    root = load(p)
    am = root.find(".//article-meta")
    doi = next(txt(x) for x in am.findall("article-id") if x.get("pub-id-type") == "doi")
    pmc = next((txt(x) for x in am.findall("article-id") if x.get("pub-id-type") in ("pmcid", "pmc")), None) or URLS[name].split("/")[-2]
    j = txt(root.find(".//journal-title"))
    vol, fp = txt(am.find("volume")), txt(am.find("fpage")) or txt(am.find("elocation-id"))
    lic = root.find(".//license")
    lic_url = lic.get("{http://www.w3.org/1999/xlink}href") if lic is not None else None
    lic_url = lic_url or (re.search(r"https?://creativecommons\.org/licenses/[a-z\-]+/\d\.\d/?", txt(lic)) or [None])[0]
    d.update(id=name, title=txt(am.find(".//article-title")), ver=f"{j} {d['date'][:4]};{vol}:{fp}, doi:{doi} ({pmc})",
             url=f"https://europepmc.org/article/PMC/{pmc.replace('PMC', '')}", pages="texte intégral XML (pas de pagination)",
             lic=f"Article en accès ouvert ({lic_url or 'licence Creative Commons indiquée dans l article'}) ; licence détenue par le projet HawaeMD pour l'usage commercial.")
    FLAT = norm(" ".join("".join(root.itertext()).split()))
    out, och, bad, notes_doc = [], [], [], []

    def found(t, key):
        ok = norm(t) in FLAT
        if not ok:
            bad.append((key, t[:80]))
        return ok

    if name == "ISUOG-MRI-2023":
        seen = {}
        k = 0
        sec_title = None
        for sec in root.iter("sec"):
            st = sec.find("title")
            for par in sec.findall("p"):
                t = txt(par)
                m = re.search(r"\((GOOD PRACTICE POINT|GRADE OF RECOMMENDATION: ?[A-D])\)\.?$", t)
                if not m:
                    continue
                body = t[:m.start()].rstrip()
                key = norm(body)
                if key in seen:
                    seen[key]["n"] += 1
                    continue
                k += 1
                g = m.group(1)
                grade = "Good practice point (ISUOG)" if g.startswith("GOOD") else f"Grade de recommandation {g.split(':')[-1].strip()} (ISUOG)"
                r = mkrec(d, f"{name}-R{k:02d}", str(k), "ISUOG Practice Guidelines", txt(st) or "Fetal MRI", body + f" ({g})", grade, None,
                          M, stype="bonne pratique" if g.startswith("GOOD") else "recommandation", ok=found(t, k))
                seen[key] = {"r": r, "n": 1}
                out.append(r)
        for v in seen.values():
            if v["n"] > 1:
                v["r"]["document_remark"] = f"Énoncé imprimé {v['n']} fois à l'identique dans l'article (gardé une fois)."
        # tables 2-4 as information tables
        for ti, tw in enumerate(root.findall(".//table-wrap"), 1):
            cap = txt(tw.find("caption"))
            rows = [" | ".join(txt(c) for c in tr) for tr in tw.findall(".//tr")]
            if not cap or not rows:
                continue
            och.append(mkchunk(d, f"{name}-T{ti}", "information_table", cap, f"ISUOG 2023 - {d['title']} - {txt(tw.find('label'))} {cap}\n" + "\n".join(rows)))
    elif name == "EULAR-WH-2017":
        tw = root.findall(".//table-wrap")[0]
        foot = txt(tw.find(".//table-wrap-foot"))
        for tr in tw.findall(".//tr")[2:]:
            cells = tr.findall("td") or list(tr)
            if len(cells) < 3:
                continue
            loa_mean, loa_med = txt(cells[1]), txt(cells[2])
            head = " ".join((cells[0].text or "").split())  # topic title = cell text before the list
            mt = re.match(r"^(\d+)\. (.+)$", head)
            topic_n, topic = mt.group(1), mt.group(2)
            items = [txt(li) for li in cells[0].iter("list-item")]
            for x in items:
                m2 = re.match(r"^(\d+(?:\.\d+)+) (.*)$", x, re.S)
                num, t = (m2.group(1), m2.group(2)) if m2 else (topic_n, x)
                grades = re.findall(r"\((?:all )?([\d–-])/([A-D])\)", t)
                if len(set(grades)) == 1:
                    ev, grade = f"LoE {grades[0][0]} (niveau de preuve 1-3 ; « – » = non coté)", f"GoR {grades[0][1]} (grade de recommandation A-D)"
                elif grades:
                    ev, grade = "plusieurs mentions (LoE/GoR) dans le texte", "plusieurs mentions (LoE/GoR) dans le texte, par élément"
                else:
                    ev, grade = None, "Non indiqué dans l'énoncé (voir les mentions LoE/GoR du thème)"
                out.append(mkrec(d, f"{name}-{num}", num, f"Table 1 - {topic_n}. {topic}", topic, t, grade, ev,
                                 M + " Tableau 1 : titre du thème = texte de la cellule avant la liste ; un enregistrement par élément de liste.",
                                 remark=f"Accord des experts (LoA, 0-10) pour le thème {topic_n} : moyenne (ET) {loa_mean}, médiane (EIQ) {loa_med}.",
                                 ok=found(t, num)))
        och.append(mkchunk(d, f"{name}-T1-NOTE", "methodology", "Legend of Table 1 (LoE, GoR, LoA)", f"EULAR 2017 - {d['title']} - légende du tableau 1.\n" + foot))
        b = root.findall(".//boxed-text")
        if b:
            och.append(mkchunk(d, f"{name}-BOX1", "information_table", "Ultrasonographic fetal surveillance in pregnant women with SLE and/or APS (Box 1)",
                               f"EULAR 2017 - {d['title']} - Box 1.\n" + txt(b[0])))
        report[name + "_stated"] = "12 thèmes (tableau 1)"
    elif name == "WPATH-SOC8-2022":
        seen = {}
        cur = None
        for sec in root.iter("sec"):
            st = txt(sec.find("title"))
            for par in sec.iter("p"):
                t = txt(par)
                ms = re.match(r"^(\d+\.\d+)\.([a-z])[\-–.]\s?(.+)$", t)  # lettered criterion of the previous statement (5.1.a- ...)
                if ms:
                    parent = seen.get(ms.group(1))
                    if parent and ms.group(2) not in parent["letters"] and parent["r"]["recommendation_text"].rstrip().endswith((":", ";")) or (
                            parent and parent["letters"] and ms.group(2) not in parent["letters"]):
                        parent["letters"].append(ms.group(2))
                        parent["r"]["recommendation_text"] += f"\n{ms.group(2)}. {ms.group(3)}"
                        if not found(ms.group(3), ms.group(1) + ms.group(2)):
                            parent["r"]["extraction_status"] = "PARTIALLY_VERIFIED"
                    continue
                m = re.match(r"^(\d+\.(?!0\b)\d+)(?:[\-–]|\.(?=\s))\s?([A-Z].*)$", t)
                if not m:
                    continue
                num, body = m.group(1), m.group(2)
                if num in seen:
                    seen[num]["occ"].append(norm(body))
                    continue
                wording = "« We recommend »" if re.match(r"We recommend", body) else ("« We suggest »" if re.match(r"We suggest", body) else "formulation sans « recommend/suggest »")
                r = mkrec(d, f"{name}-{num}", num, f"SOC-8, statement {num}", st, body,
                          f"Non gradé : énoncé de consensus SOC-8 ; formulation {wording}", None, M, stype="énoncé de consensus", ok=found(body, num))
                seen[num] = {"r": r, "occ": [norm(body)], "letters": []}
                out.append(r)
        diff = [n for n, v in seen.items() if len(set(v["occ"])) > 1]
        for n, v in seen.items():
            if len(v["occ"]) > 1:
                v["r"]["document_remark"] = ("Énoncé imprimé deux fois (liste et texte du chapitre), formulations identiques." if n not in diff
                                             else "Énoncé imprimé deux fois avec des formulations différentes ; la première est retenue.")
        report[name + "_reprinted_different"] = diff[:10]
    elif name == "TURNER-2024":
        conv = None
        summ = {}
        for sec in root.iter("sec"):
            if txt(sec.find("title")) == "Summary of recommendations":
                items = [txt(x) for x in sec.iter("p")]
                conv = items[0]
                for it in items:
                    for mm in re.finditer(r"R (\d+\.\d+) (.*?)(?= R \d+\.\d+ |$)", it):
                        summ[mm.group(1)] = mm.group(2)
                break
        assert "recommend (strong recommendation) and suggest (weak recommendation)" in conv
        chapter = None
        k = 0
        for sec in root.iter("sec"):
            st = txt(sec.find("title"))
            for b in sec.findall("boxed-text"):
                bt = txt(b)
                for mm in re.finditer(r"R (\d+\.\d+) (.*?)(?= R \d+\.\d+ |$)", bt):
                    num, body = mm.group(1), mm.group(2).strip()
                    if any(r["recommendation_number"] == num for r in out):
                        continue
                    q = re.search(r"\(([⨁○]{4})\)\.?\s*$", body)
                    ev = f"{q.group(1)} (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁)" if q else None
                    wr, ws = re.search(r"\bwe (?:strongly |do not )?recommend", body, re.I), re.search(r"\bwe suggest", body, re.I)
                    if wr and ws:
                        grade = "mixte : l'énoncé contient « recommend » et « suggest » (convention : recommend = strong, suggest = weak)"
                    elif wr:
                        grade = "forte (« recommend » = strong recommendation, convention imprimée dans le résumé)"
                    elif ws:
                        grade = "faible (« suggest » = weak recommendation, convention imprimée dans le résumé)"
                    else:
                        grade = "Formulation sans « recommend / suggest »"
                    same = num in summ and norm(summ[num]) == norm(body)
                    rem = []
                    if not q:
                        rem.append("Sans symbole de qualité : le résumé précise que seules les recommandations sur les choix thérapeutiques ont été gradées.")
                    rem.append("Identique dans le « Summary of recommendations »." if same else
                               ("Absente du « Summary of recommendations »." if num not in summ else f"Formulation du « Summary of recommendations » : « {summ[num]} »"))
                    out.append(mkrec(d, f"{name}-R{num}", f"R {num}", st, st, body, grade, ev, M + " Comparée au « Summary of recommendations ».",
                                     remark=" ".join(rem), ok=found(body, num)))
        report[name + "_box_vs_summary"] = dict(boxes=len(out), summary=len(summ), identical=sum(1 for r in out if "Identique" in (r["document_remark"] or "")))
        och.append(mkchunk(d, f"{name}-CONVENTION", "methodology", "Grading convention of the Turner syndrome guideline", f"Turner 2024 - convention de gradation.\n" + conv))
    elif name == "MUSA-2022":
        for ti, tw in enumerate(root.findall(".//table-wrap"), 1):
            if ti == 1:
                continue  # Delphi round results (not statements)
            cap = txt(tw.find("caption"))
            rows = [" | ".join(txt(c) for c in tr) for tr in tw.findall(".//tr")]
            for r_ in rows:
                found(r_.replace(" | ", " "), f"T{ti}")
            foot = txt(tw.find(".//table-wrap-foot"))
            body = "\n".join(rows) + (("\n" + foot) if foot else "")
            parts = [body] if len(body) < 3200 else None
            if parts is None:
                parts, acc = [], [rows[0]]
                for r_ in rows[1:]:
                    if sum(len(x) for x in acc) + len(r_) > 3000:
                        parts.append("\n".join(acc))
                        acc = [rows[0]]
                    acc.append(r_)
                parts.append("\n".join(acc) + (("\n" + foot) if foot else ""))
            for pi, part in enumerate(parts, 1):
                suf = f" (partie {pi}/{len(parts)})" if len(parts) > 1 else ""
                och.append(mkchunk(d, f"{name}-T{ti}" + (f"-{pi}" if len(parts) > 1 else ""), "information_table", cap,
                                   f"MUSA 2022 - {d['title']} - {txt(tw.find('label'))} {cap}{suf} (définitions consensuelles, procédure Delphi modifiée).\n" + part))
    elif name == "SAGES-LAP-PREG-2024":
        rsec = next(s for s in root.iter("sec") if txt(s.find("title")) == "Recommendations")
        k = 0
        for kq in rsec.findall("sec"):
            q = txt(kq.find("title"))
            stem = None
            # the recommendation statements are the paragraphs printed directly under the key question, before its
            # 'Summary of the evidence' / justification subsections (statements are repeated there in other words)
            for par in kq.findall("p"):
                t = txt(par)
                if t.endswith(":"):
                    stem = t
                    continue
                ital = par.findall(".//italic")
                g = txt(ital[-1]) if ital and t.rstrip(".").endswith(")") else None
                text = (stem + " " + t) if stem else t
                k += 1
                gm = re.search(r"(strong|conditional) recommendation", g or "", re.I)
                grade = ((("forte" if gm.group(1).lower() == "strong" else "conditionnelle") + f" (« {g} »)") if gm
                         else (f"« {g} »" if g else "Aucune mention imprimée avec l'énoncé"))
                evm = re.search(r"((?:very low|low|moderate|high) certainty(?: of)?(?: evidence)?|expert opinion[^,;]*)", g or "", re.I)
                out.append(mkrec(d, f"{name}-R{k}", str(k), q.split(" ")[0], q, text, grade, evm.group(1) if evm else None, M,
                                 remark=("Énoncé introduit par « " + stem + " »") if stem else None, ok=found(t, k)))
        report[name + "_stated"] = 10
        ab = txt(root.find(".//abstract"))
        report[name + "_abstract"] = re.findall(r"[^.]*recommendation[^.]*\.", ab)[:3]
    # negative control
    neg = []
    for item in [r["recommendation_text"] for r in out[:10]] + [c["text"].split("\n", 1)[-1][:400] for c in och[:3]]:
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), item, count=1) if re.search(r"\d", item) else item[::-1]
        if alt == item:
            alt = item[::-1]
        neg.append(norm(alt) in FLAT)
    report[name] = dict(records=len(out), chunks=len(och), grades=dict(Counter(r["recommendation_grade"].split(" (")[0][:40] for r in out)),
                        not_found=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": d["url"], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": None, "language": "en", "status": "publié (accès ouvert)",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et niveau de preuve recopiés séparément, selon la convention de chaque document."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

# recommendation-group chunks
for name, d in DOCS.items():
    rs = [r for r in recs if r["source_document_id"] == name]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 2600:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{d['soc']} {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0] + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] else "")
            lines.append(f"- {r['recommendation_number']} [{g}] {r['recommendation_text']}")
        chunks.append(mkchunk(d, f"{name}-K{ci:02d}", "recommendation_group", q, "\n".join(lines), [x["recommendation_id"] for x in items]))

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values()), [k for k, n in Counter(r["recommendation_id"] for r in recs).items() if n > 1]
assert all(n == 1 for n in Counter(c["chunk_id"] for c in chunks).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], "|", r["recommendation_grade"][:40], "|", r["evidence_level"], "|", r["clinical_question"][:50], "|", r["recommendation_text"][:220])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:200])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], len(c["text"]), "|", c["text"][:300].replace("\n", " / "))
    sys.exit(0)
ids = {s["source_document_id"] for s in srcs}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", recs)
upsert("clinical_chunks.jsonl", chunks)
upsert("source_documents.jsonl", srcs)
print("écrit")
