"""French batch 2 (21/11/2026): two HAS « fiches mémo » (not graded), read by pdfplumber geometry.

Usage: python -P -E build_fr_batch2.py <batch_dir> <out_dir> [--dry [filter]]

  - HAS-OBESITE-FEMME-2025  HAS « Surpoids et obésité chez la femme : dépistage et accompagnement », fiche validée le 20/02/2025
                            (OB-36). Sections 1-10 (pages 1-10; annexes from p. 11 left out). Records = each first-level item
                            (arrow « ➔ », Wingdings U+F0E8, x ≈ 72) with its continuation lines and its second-level items
                            (« • », U+F0B7, x ≈ 91), and each bold-led statement printed in the left column (x ≈ 57) that is not
                            a sub-heading. Context: numbered heading (14 pt) > bold sub-heading. Introductory paragraphs (x ≈ 96)
                            are context, not recommendations: kept as chunks. Glyphs read on the render of pp. 1 and 11.
  - HAS-STERILISATION-2013  HAS fiche mémo « Stérilisation à visée contraceptive chez l'homme et chez la femme » (validée le
                            24/04/2013, mise à jour en juillet 2019) (GY-28): one record per paragraph under the bold headings
                            (paragraph = new line after a vertical gap or a heading); the preamble kept as a chunk.
Footnotes (< 9 pt), superscript calls and running footers are left out. Verification: each line found in the pdftotext text of
its page; negative control. These fiches carry no grades: grade and level fields are null.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")}
DOCS = {
    "HAS-OBESITE-FEMME-2025": dict(soc="HAS", pid="OB-36", rel=None, dom=("Obstétrique", "Obésité / nutrition"), date="2025-02", bold={"F2"}, last_page=10,
                                   title="Surpoids et obésité chez la femme : dépistage et accompagnement",
                                   ver="Fiche HAS « Recommander les bonnes pratiques », validée par le Collège le 20 février 2025",
                                   ref="OB-36 « HAS – Recommandations sur le surpoids et l'obésité chez la femme (grossesse, chirurgie bariatrique) »"),
    "HAS-STERILISATION-2013": dict(soc="HAS", pid="GY-28", rel=None, dom=("Gynécologie", "Contraception / stérilisation"), date="2013-04", bold=set(), last_page=99,
                                   title="Stérilisation à visée contraceptive chez l'homme et chez la femme",
                                   ver="Fiche mémo HAS validée par le Collège le 24 avril 2013, mise à jour en juillet 2019",
                                   ref="GY-28 « HAS – Information et consentement (stérilisation à visée contraceptive) »"),
}
GLYPH = {0xF0E8: "➔", 0xF0B7: "•", 0xF02D: "–"}  # read on the renders (Wingdings / Symbol private-use codes)


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‐", "-").replace("–", "-")
    s = "".join(c for c in s if not (0xF000 <= ord(c) <= 0xF0FF) and c not in "➔•")
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]+", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def mkrec(d, rid, num, part, q, text, method, pages, remark=None, ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "related_pathology_ids": d["rel"],
            "specialty": d["dom"][1], "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
            "document_version": d["ver"], "publication_date": d["date"], "recommendation_number": num, "guideline_part": part,
            "clinical_question": q, "recommendation_text": text, "recommendation_text_language": "fr", "statement_type": "recommandation (fiche mémo, non gradée)",
            "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": None, "recommendation_grade": None, "version_tag": d["date"][:4], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": d["lic"]}


def mkchunk(d, cid, ctype, q, text, pages, rec_ids=(), ok=True):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": d["soc"], "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[d["id"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "domain": d["dom"][0], "specialty": d["dom"][1],
            "pathology_id": d["pid"], "pathology_name": PATH[d["pid"]]["title"], "recommendation_ids": list(rec_ids), "clinical_question": q,
            "language": "fr", "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


def join(lines, vocab):
    out = ""
    for l in lines:
        l = l.strip()
        if not out:
            out = l
            continue
        if l[:1] in "•–":
            out += "\n" + l
            continue
        m = re.search(r"([A-Za-zÀ-ÿœ]+)-$", out)
        n = re.match(r"([a-zà-ÿœ]+)", l)
        if m and n:
            j = (m.group(1) + n.group(1)).lower()
            out = (out[:-1] + l) if vocab.get(j, 0) > 0 or vocab.get("H:" + (m.group(1) + "-" + n.group(1)).lower(), 0) == 0 else (out + l)
            continue
        out += " " + l
    return re.sub(r" +([.,;:)])", lambda mm: mm.group(1), out)


M = ("Fiche mémo HAS lue par la géométrie pdfplumber (niveaux de puce par retrait, intertitres par corps et graisse) ; chaque ligne "
     "retrouvée dans le texte pdftotext de sa page ; témoin négatif rejeté.")
recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    d["id"] = name
    d["lic"] = "Document public de la HAS ; licence détenue par le projet HawaeMD."
    p = os.path.join(batch, name + ".pdf")
    pdf = pdfplumber.open(p)
    RAW = open(os.path.join(batch, name + ".raw.txt"), encoding="utf-8").read()
    PAGES = [norm(x) for x in RAW.split("\f")]
    t0 = unicodedata.normalize("NFKC", RAW)
    vocab = Counter(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿœ]+", t0))
    vocab.update("H:" + w.lower() for w in re.findall(r"[A-Za-zÀ-ÿœ]+-[A-Za-zÀ-ÿœ]+(?=[^\n]*\S)", t0))
    LINES = []
    started = False
    for pn, page in enumerate(pdf.pages, 1):
        if pn > d["last_page"]:
            break
        ws = [w for w in page.extract_words(extra_attrs=["fontname", "size"]) if 40 < w["top"] < 790]
        cur, lines = None, []
        for w in sorted(ws, key=lambda w: w["top"]):
            if cur is None or w["top"] - cur > 3:
                cur = w["top"]
                lines.append([])
            lines[-1].append(w)
        for lw in lines:
            lw.sort(key=lambda w: w["x0"])
            if sum(w["size"] for w in lw) / len(lw) < 9:
                continue  # footnotes and running footer (small print)
            if pn == 1 and not started:
                if lw[0]["text"] == "Préambule":
                    started = True
                else:
                    continue  # cover block before « Préambule »
            # superscripts: letters (« 1re ») glued; « 2 » after « /m » = square (kg/m²); other small digits = footnote calls (dropped)
            t = ""
            for wi, w in enumerate(lw):
                if w["size"] < 9 and wi > 0:
                    if w["text"].isdigit():
                        if w["text"] == "2" and t.endswith("/m"):
                            t += "²"
                        continue
                    t += w["text"]
                    continue
                t += ("" if wi == 0 else " ") + w["text"]
            t = "".join(GLYPH.get(ord(ch), ch) for ch in t)
            fonts = [w["fontname"].split("+")[-1] for w in lw if w["size"] >= 9]
            bold = [("Bold" in f) or (f in d["bold"]) for f in fonts]
            LINES.append(dict(pn=pn, x=lw[0]["x0"], top=lw[0]["top"], size=max(w["size"] for w in lw), t=t, allb=all(bold), firstb=bold[0]))
    # paragraphs: a vertical gap larger than the line spacing (≈ 15 pt), a bullet, or a change of type size
    paras, prev = [], None
    for L in LINES:
        big = L["size"] >= 13 and prev is not None and prev["size"] >= 13 and L["pn"] == prev["pn"] and L["top"] - prev["top"] < 30
        newp = not big and (prev is None or L["pn"] != prev["pn"] and L["t"][:1] in "➔•‒" or (L["pn"] == prev["pn"] and L["top"] - prev["top"] > 16.5)
                            or L["t"][:1] in "➔•‒" or (L["size"] >= 13) != (prev["size"] >= 13) or (L["allb"] and not prev["allb"]))
        if newp:
            paras.append(dict(lines=[L]))
        else:
            paras[-1]["lines"].append(L)
        prev = L
    out, och, ctx_chunks = [], [], []
    sec, sub, k, intro = None, None, 0, []
    for P in paras:
        L0 = P["lines"][0]
        text = join([x["t"] for x in P["lines"]], vocab)
        pages = sorted({x["pn"] for x in P["lines"]})
        if L0["size"] >= 13:
            sec, sub = text, None
            continue
        if all(x["allb"] for x in P["lines"]) and len(text) < 200:
            sub = text
            continue
        if len(P["lines"]) == 1 and not text.endswith((".", ":", ";")) and len(text) < 90 and not text.startswith(("➔", "•")):
            sub = (sub.split(" > ")[0] + " > " + text) if sub else text  # one-line heading in roman type (« Stérilisation chez l'homme : … »)
            continue
        if sec and sec.startswith(("Ressources Internet", "Pour en savoir plus")):
            continue  # lists of web links, not recommendations
        if (text.startswith("•") and out and out[-1]["_kind"] == "item") or (text.startswith("‒") and out and out[-1]["text"].rstrip().endswith((":", ";"))):
            # second-level items (« • ») and dash lists after a stem ending with « : » are attached to the preceding statement
            out[-1]["text"] += "\n" + text
            out[-1]["lines"] += [x["t"] for x in P["lines"]]
            out[-1]["pages"] = sorted(set(out[-1]["pages"]) | set(pages))
            continue
        q = " > ".join(x for x in (sec, sub) if x) or "Préambule"
        if name == "HAS-OBESITE-FEMME-2025" and L0["x"] > 90 and not text.startswith(("➔", "•")):
            intro.append((q, text, pages, [x["t"] for x in P["lines"]]))  # introductory paragraph of a section (context)
            continue
        if q.startswith("Préambule"):
            intro.append((q, text, pages, [x["t"] for x in P["lines"]]))  # preamble: context, not recommendations
            continue
        out.append(dict(_kind="item" if text.startswith("➔") else "para", q=q, text=text, pages=pages, lines=[x["t"] for x in P["lines"]]))
    recs_doc, bad = [], []
    for o in out:
        k += 1
        ok = all(norm(x) in "".join(PAGES[q2 - 1] for q2 in o["pages"]) for x in o["lines"] if norm(x))
        if not ok:  # footnote calls glued to a word in pdftotext (« HAS1. », « psychologue2 ») are tolerated
            PT = "".join(norm(re.sub(r"(?<!/m)(?<=[A-Za-zéèàû).])\d{1,2}(?=[\s,.;:)])", "", RAW.split(chr(12))[q2 - 1])) for q2 in o["pages"])
            ok = all(norm(x) in PT for x in o["lines"] if norm(x))
        if not ok:
            bad.append((k, [x for x in o["lines"] if norm(x) and norm(x) not in "".join(PAGES[q2 - 1] for q2 in o["pages"])][:2]))
        recs_doc.append(mkrec(d, f"{name}-R{k:03d}", str(k), "Fiche", o["q"], o["text"].lstrip("➔ ").strip(), M, o["pages"],
                             remark="Fiche mémo HAS : énoncé non gradé." + (" Sous-éléments imprimés en puces de second niveau." if "\n•" in o["text"] else ""), ok=ok))
    for ii, (q, text, pages, lines) in enumerate(intro, 1):
        ok = all(norm(x) in "".join(PAGES[q2 - 1] for q2 in pages) for x in lines if norm(x))
        och.append(mkchunk(d, f"{name}-I{ii:02d}", "context_paragraph", q, f"HAS {d['date'][:4]} - {d['title']} - {q} (texte d'introduction).\n{text}", pages, ok=ok))
    neg = []
    for r in recs_doc[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\d+", lambda mm: str(int(mm.group(0)) + 7), t, count=1)
        alt = alt if alt != t else " ".join(reversed(t.split()))
        pg = [int(x) for x in re.findall(r"p\. (\d+)", r["source_page"])]
        neg.append(norm(alt) in "".join(PAGES[q2 - 1] for q2 in pg))
    report[name] = dict(records=len(recs_doc), context_chunks=len(och), not_verified=bad[:4], neg_rejected=not any(neg),
                        sections=list(dict.fromkeys(r["clinical_question"].split(" > ")[0] for r in recs_doc)))
    recs += recs_doc
    chunks += och
    srcs.append({"source_document_id": name, "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-21",
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "pages_total": len(pdf.pages), "language": "fr", "status": "publié",
                 "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Fiche mémo HAS : recommandations non gradées (force et niveau de preuve à null)."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": d["lic"],
                 "counts": {"records": len(recs_doc), "chunks": len(och), "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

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
        lines = [f"HAS {d['date'][:4]} - {d['title']} - {q}."] + [f"- {r['recommendation_text']}" for r in items]
        pages = sorted({int(x) for r in items for x in re.findall(r"p\. (\d+)", r["source_page"])})
        chunks.append(mkchunk(d, f"{name}-G{ci:02d}", "recommendation_group", q, "\n".join(lines), pages, [x["recommendation_id"] for x in items],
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
        print("R", r["recommendation_id"], r["source_page"], "|", r["clinical_question"][-80:], "|", r["recommendation_text"][:230].replace("\n", " / "))
    for c in chunks:
        if (sel and sel not in c["chunk_id"]) or "-G" in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], len(c["text"]), "|", c["text"][:200].replace("\n", " / "))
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
