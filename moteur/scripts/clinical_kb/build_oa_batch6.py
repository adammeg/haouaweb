"""Open-access batch 6 (21/11/2026): JATS XML (Europe PMC) of two guidelines whose recommendations are printed in tables.

Usage: python -I build_oa_batch6.py <batch_dir> <out_dir> [--dry [filter]]

  - LS-GUIDELINE-2026       « Evidence- and consensus-based guideline on lichen sclerosus » (Kirtschig et al., J Dtsch Dermatol
                            Ges 2026, PMC13059072, CC BY) (GY-24): update of the European guideline cited by the referential
                            (EDF/S3 2015). One record per row of the unlabelled recommendation tables: text | strength symbol
                            (↑↑ ↑ ⇔ ↓ ↓↓, meaning and wording read from the printed Table 1) | consensus strength and basis
                            (« 100% consensus consensus-based »); the consensus cell printed once for a block of rows applies to
                            the block (stated in document_remark); table footnotes in document_remark.
  - BSGE-ESGE-HYSTERO-2016  BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (Gynecol
                            Surg 2016, PMC5133285, CC BY) (GY-15): each bold statement of the recommendation boxes (split at
                            line breaks), grade in brackets [A]-[D] or [GPP] as printed (SIGN grades defined in the article).
Verification: publisher's structured text; each record found in an independent flattening of the article; counts of symbols /
grades compared; negative control.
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
    "LS-GUIDELINE-2026": dict(soc="Groupe de développement de la guideline lichen scléreux (Kirtschig et al.)", pid="GY-24", rel=None,
                              dom=("Gynécologie", "Dermatologie vulvaire"), date="2026-03",
                              ref="GY-24 « EDF – Guideline on lichen sclerosus (Kirtschig, 2015) » ; version 2026 actualisée retenue"),
    "BSGE-ESGE-HYSTERO-2016": dict(soc="BSGE / ESGE", pid="GY-15", rel=None, dom=("Gynécologie", "Chirurgie gynécologique / hystéroscopie"),
                                   date="2016-11", ref="GY-15 « ESGE – Recommandations sur l'hystéroscopie »"),
}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‐", "-").replace("–", "-")
    return re.sub(r"[^0-9a-z↑↓⇔]+", "", s.lower())


def load(p):
    s = open(p, encoding="utf-8").read()
    assert "<!ENTITY" not in s
    return ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", s))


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
     "l'article ; cotation lue dans la même ligne du tableau ; témoin négatif rejeté.")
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
    lic_url = lic_url or (re.search(r"https?://creativecommons\.org/licenses/[a-z\-]+/\d\.\d/?", txt(lic)) or [None])[0]
    d.update(id=name, title=txt(am.find(".//article-title")), ver=f"{j} {d['date'][:4]};{vol}{'(' + iss + ')' if iss else ''}:{fp}, doi:{doi} ({pmc})",
             url=f"https://europepmc.org/article/PMC/{pmc.replace('PMC', '')}", pages="texte intégral XML (pas de pagination)",
             lic=f"Article en accès ouvert ({lic_url or 'licence Creative Commons indiquée dans l article'}) ; licence détenue par le projet HawaeMD.")
    FLAT = norm(" ".join("".join(root.itertext()).split()))
    out, bad = [], []
    parent = {c: pp for pp in root.iter() for c in pp}

    def path_of(e):
        ts = []
        while e in parent:
            e = parent[e]
            if e.tag == "sec" and e.find("title") is not None:
                ts.append(txt(e.find("title")))
        return " > ".join(reversed(ts))

    if name == "LS-GUIDELINE-2026":
        # strength symbols: meaning and wording read from the printed Table 1
        t1 = next(tw for tw in root.iter("table-wrap") if txt(tw.find("label")) == "TABLE 1")
        SYM = {}
        for tr in t1.iter("tr"):
            cs = [txt(c) for c in tr if c.tag in ("td", "th")]
            if len(cs) >= 3 and cs[2] in ("↑↑", "↑", "⇔", "↓", "↓↓"):
                SYM[cs[2]] = f"{cs[0]} ({cs[1]})"
        k = 0
        for tw in root.iter("table-wrap"):
            if tw.find("label") is not None:
                continue
            q = path_of(tw)
            foot = []
            rows = []
            for tr in tw.iter("tr"):
                cs = [c for c in tr if c.tag in ("td", "th")]
                if len(cs) == 1 or (cs and cs[0].get("colspan") == "3") or (cs and txt(cs[0]).startswith("*") and not txt(cs[1] if len(cs) > 1 else cs[0]).strip("*").strip() in SYM):
                    foot.append(txt(cs[0]))  # table footnote (« *… »)
                    continue
                if len(cs) >= 2:
                    rows.append([txt(c) for c in cs])
            cons = None
            for r in rows:
                text, sym = r[0], r[1]
                if len(r) > 2 and r[2]:
                    cons, shared = r[2], False
                else:
                    shared = True
                k += 1
                ok = norm(text) in FLAT and sym in SYM
                if not ok:
                    bad.append((k, text[:60]))
                basis = re.search(r"(?:evidence[‐-] and )?consensus[‐-]based|evidence[‐-]based", cons or "")
                rm = [f"Consensus imprimé : « {cons} »" + (" (cellule imprimée une fois pour le bloc de lignes)" if shared else "") + "."] if cons else []
                rm += [f"Note du tableau : « {x} »" for x in foot if "*" in (cons or "") or "*" in text]
                if text.startswith("−") and out:
                    rm.append(f"Élément de liste qui continue la ligne précédente du tableau ({out[-1]['recommendation_id']}), dont il complète l'introduction.")
                out.append(mkrec(d, f"{name}-R{k:03d}", str(k), "Recommendations", q, text, f"{sym} – {SYM.get(sym, '?')}",
                                 ("Base imprimée : " + basis.group(0).replace("‐", "-")) if basis else None, M, remark=" ".join(rm) or None, ok=ok))
        report[name + "_symbols"] = dict(Counter(r["recommendation_grade"].split(" –")[0] for r in out))
        report[name + "_table1"] = SYM
    elif name == "BSGE-ESGE-HYSTERO-2016":
        k = 0
        for tw in root.iter("table-wrap"):
            if tw.find("label") is not None:
                continue
            q = path_of(tw)
            for td in tw.iter("td"):
                for st in td.findall(".//bold"):
                    t = txt(st)
                    m = re.search(r"\[(A|B|C|D|GPP)\]\.?$", t)
                    k += 1
                    ok = bool(m) and norm(t) in FLAT
                    if not ok:
                        bad.append((k, t[:60]))
                    g = m.group(1) if m else None
                    out.append(mkrec(d, f"{name}-R{k:02d}", str(k), "Recommendations", q, t,
                                     ("Good practice point (GPP)" if g == "GPP" else f"Grade {g} (convention SIGN de l'article)") if g else None, None, M,
                                     stype="bonne pratique" if g == "GPP" else "recommandation", ok=ok))
        report[name + "_grades"] = dict(Counter(r["recommendation_grade"] for r in out))
        report[name + "_grades_in_text"] = len(re.findall(r"\[(?:A|B|C|D|GPP)\]", "".join(txt(x) for x in root.iter("table-wrap"))))
    neg = []
    for r in out[:10]:
        it = r["recommendation_text"]
        alt = re.sub(r"\d+", lambda mm: str(int(mm.group(0)) + 7), it, count=1)
        alt = alt if alt != it else it[::-1]
        neg.append(norm(alt) in FLAT)
    report[name] = dict(records=len(out), not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": d["url"], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": None, "language": "en", "status": "publié (accès ouvert)",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force recopiée selon la convention imprimée par le document (symboles du tableau 1 / grades SIGN entre crochets)."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(out), "not_verified": len(bad)}, "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

for name, d in DOCS.items():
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
        chunks.append(mkchunk(d, f"{name}-G{ci:02d}", "recommendation_group", q, "\n".join(lines), [x["recommendation_id"] for x in items],
                              ok=all(x["extraction_status"] == "VERIFIED" for x in items)))

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max", max(len(c["text"]) for c in chunks))
assert all(n == 1 for n in Counter(r["recommendation_id"] for r in recs).values())
if DRY:
    sel = sys.argv[sys.argv.index("--dry") + 1] if len(sys.argv) > sys.argv.index("--dry") + 1 else None
    for r in recs:
        if sel and sel not in r["recommendation_id"]:
            continue
        print("R", r["recommendation_id"], "|", r["recommendation_grade"][:50], "|", r["evidence_level"], "|", (r["clinical_question"] or "")[-60:], "|", r["recommendation_text"][:200])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:200])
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
