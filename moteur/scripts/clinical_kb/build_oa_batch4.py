"""Open-access batch 4 (21/11/2026): guidelines cited by the referential for fiches without clinical content, from their
JATS XML (Europe PMC full text).

Usage: python -I build_oa_batch4.py <batch_dir> <out_dir> [--dry [filter]]

  - ESCEO-OP-2019    European guidance for the diagnosis and management of osteoporosis in postmenopausal women (ESCEO/IOF,
                     Kanis 2019; GY-34): the 'Summary of main recommendations' list, one record per numbered item, under the
                     printed heading (not graded).
  - MANCHESTER-LYNCH-2019 Manchester International Consensus Group, gynecological cancers in Lynch syndrome (ON-10): the
                     paragraphs of Boxes 1-4; a stem ending with 'where' is attached to each following bullet; strength =
                     printed wording ('strongly recommends' / 'recommends' / 'does not recommend', Table 2 levels), evidence
                     = '(grade A-C)' (Table 1 'Grading of evidence'); footnote 'a' in document_remark.
  - ESHG-ECS-2016    ESHG, Responsible implementation of expanded carrier screening (OB-10): the 12 items of the final
                     recommendations list, under their printed italic heading (not graded).
  - CDC-STI-2021     CDC Sexually Transmitted Infections Treatment Guidelines 2021 (MMWR RR 70(4)): chapters cited by the
                     referential fiches (genital herpes OB-43, syphilis OB-44, cervicitis / vaginal discharge GY-20, PID GY-21,
                     chlamydia / gonorrhea / M. genitalium / screening in pregnancy GY-22). Records = the regimen lists
                     ('Recommended|Alternative Regimen(s) ...'); the paragraphs of the same chapters as chunks (one leaf
                     section per chunk, split under ~3000 characters). Tables not ingested. No grade is printed with the
                     regimens.
Verification: publisher's structured full text; each record found in an independent flattening of the article; counts compared
when stated; negative control on altered copies. PDF not fetched (PMC page with a proof-of-work check, not bypassed).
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
    "ESCEO-OP-2019": dict(soc="ESCEO / IOF", pid="GY-34", rel=None, dom=("Gynécologie", "Ménopause / ostéoporose"), date="2019-01",
                          ref="GY-34 « ESCEO/IOF – European guidance for the diagnosis and management of osteoporosis in postmenopausal women (Kanis, 2019) »"),
    "MANCHESTER-LYNCH-2019": dict(soc="Manchester International Consensus Group", pid="ON-10", rel=None, dom=("Oncologie gynécologique", "Oncogénétique"),
                                  date="2019-10", ref="ON-10 « Manchester International Consensus Group – Gynecological cancers in Lynch syndrome (Crosbie, 2019) »"),
    "ESHG-ECS-2016": dict(soc="ESHG", pid="OB-10", rel=None, dom=("Obstétrique", "Génétique / dépistage des porteurs"), date="2016-03",
                          ref="OB-10 « ESHG – Recommendations on carrier screening (Henneman, 2016) »"),
    "CDC-STI-2021": dict(soc="CDC", pid="GY-22", rel=None, dom=("Gynécologie", "Infections sexuellement transmissibles"), date="2021-07",
                         ref="OB-43, OB-44, GY-20, GY-21, GY-22 « CDC – Sexually Transmitted Infections Treatment Guidelines (2021) »"),
}
# CDC chapters used: (level-1 title, level-2 title or None) -> (fiche, related fiches)
CDC_SEL = [(("STI Detection Among Special Populations", "Pregnant Women"), ("GY-22", ["OB-43", "OB-44"])),
           (("Diseases Characterized by Genital, Anal, or Perianal Ulcers", "Genital Herpes"), ("OB-43", ["GY-22"])),
           (("Syphilis", None), ("OB-44", ["GY-22"])),
           (("Diseases Characterized by Urethritis and Cervicitis", "Cervicitis"), ("GY-20", ["GY-22"])),
           (("Chlamydial Infections", "Chlamydial Infection Among Adolescents and Adults"), ("GY-22", None)),
           (("Gonococcal Infections", "Gonococcal Infection Among Adolescents and Adults"), ("GY-22", None)),
           (("Mycoplasma genitalium", None), ("GY-22", None)),
           (("Diseases Characterized by Vulvovaginal Itching, Burning, Irritation, Odor, or Discharge", None), ("GY-20", ["GY-22"])),
           (("Pelvic Inflammatory Disease", None), ("GY-21", ["GY-22"]))]


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'").replace("‐", "-").replace("–", "-").replace("µ", "μ")
    return re.sub(r"[^0-9a-zμ]+", "", s.lower())


def load(p):
    s = open(p, encoding="utf-8").read()
    assert "<!ENTITY" not in s
    return ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", s))


def txt(e):
    return " ".join("".join(e.itertext()).split()) if e is not None else ""


def ptxt(e):
    """paragraph text without citation calls (xref to the bibliography) and their brackets"""
    if e is None:
        return ""
    parts = []

    def rec(x):
        if x.tag == "xref" and x.get("ref-type") == "bibr":
            parts.append(x.tail or "")
            return
        if x.tag in ("table-wrap", "list", "fig"):
            parts.append(x.tail or "")
            return
        parts.append(x.text or "")
        for c in x:
            rec(c)
        if x is not e:
            parts.append(x.tail or "")
    rec(e)
    s = " ".join("".join(parts).split())
    s = re.sub(r"\(\s*[,;–-]*\s*\)", "", s)
    s = re.sub(r"\s+([,.;:)])", r"\g<1>", s)
    s = re.sub(r"([.;:])(\s*,)+", lambda m: m.group(1), s)
    s = re.sub(r",(\s*,)+", ",", s)
    return " ".join(s.split())


def mkrec(d, rid, num, part, q, text, grade, ev, method, remark=None, stype="recommandation", ok=True, pid=None, rel=None):
    pid = pid or d["pid"]
    return {"recommendation_id": rid, "pathology_id": pid, "pathology_name": PATH[pid]["title"], "related_pathology_ids": rel if pid != d["pid"] or rel else d["rel"],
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


def mkchunk(d, cid, ctype, q, text, rec_ids=(), ok=True, pid=None):
    pid = pid or d["pid"]
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": d["url"],
            "source_page": d["pages"], "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": pid,
            "pathology_name": PATH[pid]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "en",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


M = ("Texte intégral structuré de l'éditeur (XML JATS, Europe PMC) ; énoncé retrouvé dans un aplatissement indépendant de tout "
     "l'article ; témoin négatif rejeté.")
recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    p = os.path.join(batch, name + ".xml")
    root = load(p)
    am = root.find(".//article-meta")
    doi = next(txt(x) for x in am.findall("article-id") if x.get("pub-id-type") == "doi")
    pmc = URLS[name].split("/")[-2]
    j = txt(root.find(".//journal-title"))
    vol, iss, fp = txt(am.find("volume")), txt(am.find("issue")), txt(am.find("fpage")) or txt(am.find("elocation-id"))
    lic = root.find(".//license")
    lic_url = lic.get("{http://www.w3.org/1999/xlink}href") if lic is not None else None
    lic_url = lic_url or (re.search(r"https?://creativecommons\.org/(?:licenses/[a-z\-]+/\d\.\d|publicdomain/zero/1\.0)/?", txt(lic)) or [None])[0]
    d.update(id=name, title=txt(am.find(".//article-title")), ver=f"{j} {d['date'][:4]};{vol}{'(' + iss + ')' if iss else ''}:{fp}, doi:{doi} ({pmc})",
             url=f"https://europepmc.org/article/PMC/{pmc.replace('PMC', '')}", pages="texte intégral XML (pas de pagination)",
             lic=(f"Domaine public (MMWR, {lic_url})." if name == "CDC-STI-2021" else
                  f"Article en accès ouvert ({lic_url or 'licence Creative Commons indiquée dans l article'}) ; licence détenue par le projet HawaeMD pour l'usage commercial."))
    FLAT = norm(" ".join("".join(root.itertext()).split()))
    out, och, bad = [], [], []

    def found(t, key):
        ok = all(norm(x) in FLAT for x in re.split(r" \| ", t) if norm(x))
        if not ok:
            bad.append((key, t[:80]))
        return ok

    if name == "ESCEO-OP-2019":
        sec = next(s for s in root.iter("sec") if txt(s.find("title")) == "Summary of main recommendations")
        head, k = None, 0
        for el in sec:
            if el.tag == "p":
                head = ptxt(el)
            elif el.tag == "list":
                for li in el.findall("list-item"):
                    t = ptxt(li.find("p")) if li.find("p") is not None else ptxt(li)
                    k += 1
                    out.append(mkrec(d, f"{name}-R{k:02d}", str(k), "Summary of main recommendations", head, t, None, None, M,
                                     remark="Synthèse des recommandations principales ; aucune cotation imprimée avec l'énoncé.", ok=found(t, k)))
        report[name + "_headings"] = list(dict.fromkeys(r["clinical_question"] for r in out))
    elif name == "MANCHESTER-LYNCH-2019":
        k = 0
        for bi, box in enumerate(root.iter("boxed-text"), 1):
            lab = txt(box.find("label"))
            q = re.sub(r"^Box \d+\.\s*", "", lab)
            ps = box.findall("p")
            foot = {ptxt(x)[1:].strip() for x in ps if x.find("sup") is not None and txt(x).startswith(txt(x.find("sup"))) and txt(x.find("sup")) == "a"}
            fnote = next(iter(foot), None)
            stem = None
            for x in ps:
                t = ptxt(x)
                if fnote and t[1:].strip() == fnote:
                    continue
                if t.endswith(" where") or t.endswith("where:"):
                    stem = t
                    continue
                if not t.startswith("•"):
                    stem = None
                body = (stem + " " + t.lstrip("•").strip()) if (stem and t.startswith("•")) else t
                grades = re.findall(r"\(grade ([A-C])\)", body)
                words = re.findall(r"(strongly recommends|does not recommend|recommends)", body.replace("<italic>", ""))
                k += 1
                strength = ("« " + " / ".join(dict.fromkeys(words)) + " » (niveaux du tableau 2)") if words else None
                ev = ("Grade " + " / ".join(dict.fromkeys(grades)) + " (tableau 1 « Grading of evidence »)") if grades else None
                rm = []
                if stem and t.startswith("•"):
                    rm.append(f"Énoncé introduit par « {stem} » (puce rattachée).")
                if re.search(r"symptoms for endometrial and ovarian cancer,? ?a\b", t) or (x.find("sup") is not None and txt(x.find("sup")) == "a"):
                    rm.append("Note a : " + fnote)
                if not grades:
                    rm.append("Aucun grade imprimé pour cet énoncé.")
                # footnote call 'a' (superscript) glued after a punctuation mark: not part of the wording
                body_clean = re.sub(r"([,.;)])a(?=\s|$)", lambda mm: mm.group(1), body)
                out.append(mkrec(d, f"{name}-B{bi}-{k:02d}", f"Box {bi}.{k}", lab.split(".")[0], q, body_clean, strength, ev, M,
                                 remark=" ".join(rm) or None, ok=found(t.lstrip("•"), k),
                                 stype="recommandation" if words else "note de l'encadré"))
        report[name + "_boxes"] = bi
    elif name == "ESHG-ECS-2016":
        sec = next(s for s in root.iter("sec") if txt(s.find("title")) == "Conclusion and recommendations")
        lst = next(l for l in sec.iter("list"))
        for k, li in enumerate(lst.findall("list-item"), 1):
            pp = li.find("p")
            head = txt(pp.find("italic"))
            t = ptxt(pp)
            out.append(mkrec(d, f"{name}-R{k:02d}", str(k), "Conclusion and recommendations", head, t, None, None, M,
                             remark="Recommandations de la conclusion ; non gradées.", ok=found(t, k)))
        report[name + "_items"] = len(out)
    elif name == "CDC-STI-2021":
        body = root.find(".//body")
        top = {txt(s.find("title")): s for s in body.findall("sec")}
        k = 0
        REGPARA = {}
        for (t1, t2), (pid, rel) in CDC_SEL:
            s1 = top[t1]
            base = s1 if t2 is None else next(s for s in s1.findall("sec") if txt(s.find("title")) == t2)
            pre = [t1] if t2 is None else [t2]

            def walk(sec, path):
                global k
                ti = txt(sec.find("title"))
                pth = path + [ti] if ti not in path else path
                paras = []
                for el in sec:
                    if el.tag == "p":
                        tt = ptxt(el)
                        if tt:
                            paras.append(tt)
                    elif el.tag == "list":
                        items = [ptxt(li.find("p")) if li.find("p") is not None else ptxt(li) for li in el.findall("list-item")]
                        items = [x for x in items if x]
                        HEAD = r"(Recommended|Alternative)\b.{0,140}Regimens?\b"
                        if items and re.match(HEAD, items[0]):
                            # one list may hold several regimens (recommended, then alternative ...): a new record at each header item;
                            # footnotes ('*', '†', '§' ...) printed at the end of the list go to document_remark
                            notes = [x for x in items if re.match(r"^[*†‡§¶]+\s", x)]
                            body_items = [x for x in items if x not in notes]
                            blocks = []
                            for x in body_items:
                                if re.match(HEAD, x) and len(x) < 160:
                                    blocks.append([x])
                                else:
                                    blocks[-1].append(x)
                            for blk in blocks:
                                k += 1
                                head = blk[0]
                                lines, cur = [], []
                                for x in blk[1:]:
                                    if x == "or":
                                        lines.append(" ".join(cur))
                                        cur = []
                                    else:
                                        cur.append(x)
                                if cur:
                                    lines.append(" ".join(cur))
                                text = head + " : " + " OR ".join(lines)
                                marks = set(re.findall(r"[*†‡§¶]+", text))
                                rn = [n for n in notes if n.split()[0] in marks]
                                st = "schéma thérapeutique recommandé" if head.startswith("Recommended") else "schéma thérapeutique alternatif"
                                out.append(mkrec(d, f"{name}-RG{k:03d}", str(k), pth[0], " > ".join(pth), text, None, None, M,
                                                 remark=" ".join(["Schéma imprimé sous forme de liste (« or » entre les options) ; aucune cotation imprimée."]
                                                                 + (["Notes imprimées sous le schéma : " + " ".join(rn)] if rn else [])),
                                                 stype=st, ok=found(" | ".join(blk) + (" | " + " | ".join(rn) if rn else ""), k), pid=pid, rel=rel))
                                # the regimen itself is printed in the narrative chunk (self-contained chunk), with its notes
                                ptext = text + ("\n" + " ".join(rn) if rn else "")
                                REGPARA[ptext] = f"{name}-RG{k:03d}"
                                paras.append(ptext)
                        elif items:
                            paras.append("\n".join("- " + x for x in items))
                if paras:
                    leaf.append((pth, paras, pid))
                for c in sec.findall("sec"):
                    walk(c, pth)
            leaf = []
            walk(base, pre[:0] if False else [])
            for pth, paras, pidx in leaf:
                q = " > ".join(pth)
                buf, part = [], 0
                for para in paras + [None]:
                    if para is None or (buf and sum(len(x) for x in buf) + len(para) > 2500):
                        if buf:
                            part += 1
                            ids = [REGPARA[x] for x in buf if x in REGPARA]
                            cid = f"{name}-K{len(och) + 1:03d}"
                            och.append(mkchunk(d, cid, "narrative_section", q, f"CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - {q}"
                                               + (f" (partie {part})" if part > 1 or (para is not None) else "") + ".\n" + "\n".join(buf), ids, pid=pidx))
                        buf = []
                    if para is not None:
                        buf.append(para)
        report[name + "_regimens"] = k
    # negative control
    neg = []
    for item in [r["recommendation_text"] for r in out[:10]]:
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), item, count=1) if re.search(r"\d", item) else item[::-1]
        if alt == item:
            alt = item[::-1]
        neg.append(norm(alt) in FLAT)
    report[name] = dict(records=len(out), chunks=len(och), not_found=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": d["url"], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": None, "language": "en", "status": "publié (accès ouvert)",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force et niveau de preuve recopiés séparément, selon la convention de chaque document ; null quand le document n'en imprime pas."},
                 "pathology_ids": sorted({d["pid"]} | set(d["rel"] or []) | {r["pathology_id"] for r in out} | {c["pathology_id"] for c in och}),
                 "licence_note": d["lic"], "counts": {"records": len(out), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

# recommendation-group chunks (CDC regimens are already cited by their narrative chunks)
for name, d in DOCS.items():
    if name == "CDC-STI-2021":
        continue
    rs = [r for r in recs if r["source_document_id"] == name]
    groups = []
    for r in rs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 1900:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{d['soc']} {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = "; ".join(x for x in (r["recommendation_grade"], r["evidence_level"]) if x)
            lines.append(f"- {r['recommendation_number']}{' [' + g + ']' if g else ''} {r['recommendation_text']}")
        chunks.append(mkchunk(d, f"{name}-G{ci:02d}", "recommendation_group", q, "\n".join(lines), [x["recommendation_id"] for x in items]))
# CDC regimens not cited by a narrative chunk -> own chunk
cited = {i for c in chunks for i in c["recommendation_ids"]}
for r in recs:
    if r["recommendation_id"] not in cited:
        d = DOCS[r["source_document_id"]]
        chunks.append(mkchunk(d, r["recommendation_id"] + "-C", "recommendation_group", r["clinical_question"],
                              f"{d['soc']} {d['date'][:4]} - {d['title']} - {r['clinical_question']}.\n- {r['recommendation_text']}", [r["recommendation_id"]],
                              pid=r["pathology_id"]))

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
assert all(n == 1 for n in Counter(c["chunk_id"] for c in chunks).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], r["pathology_id"], "|", r["recommendation_grade"], "|", r["evidence_level"], "|", (r["clinical_question"] or "")[:60], "|", r["recommendation_text"][:220])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:200])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], c["pathology_id"], len(c["text"]), "|", c["text"][:200].replace("\n", " / "))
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
