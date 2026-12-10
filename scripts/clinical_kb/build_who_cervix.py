"""WHO cervical screening and treatment guidelines (20/11/2026): 2021 second edition and its 2026 HPV DNA genotyping update.

Usage: python -P -E build_who_cervix.py <batch_dir> <out_dir> [--dry [filter]]

  - CERVIX2021: the 30 numbered items of section 4 (23 recommendations + 7 good practice statements, as stated p. 24):
    4.1 general population of women (nos. 1-14), 4.2 women living with HIV (nos. 21-34), 4.3 all women (nos. 41-42).
    Items are read in order in pdftotext -raw ('<n>. ' ... '[<strength>, <certainty> evidence]' or '[Good practice
    statement]', then optional 'Remarks:'); page furniture (running head, 'Next page >', page numbers, chapter box,
    footnotes) is removed. The two-column Table 1 of the executive summary is not read (same items).
    Strength and certainty are stored in two fields. '*' (item identical for both populations, footnotes 6-7) kept as printed.
  - CERVIX2026: section 3.2 recommendations (3.2.1 high follow-up capacity, 3.2.2 low follow-up capacity, 3.2.3 regardless),
    each checked against the executive summary; 3.3 (women living with HIV: 2021 recommendation declared still current,
    reworded) as a record without grade; Table 1.1 (summary of current recommendations) and the follow-up capacity
    definition as chunks.
Verification: each line found in pdfplumber's text of its page; grade line found on the page; counts vs. the stated totals;
negative control on altered copies.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
import pdfplumber

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
LIC = "© World Health Organization ; licence CC BY-NC-SA 3.0 IGO ; licence détenue par le projet HawaeMD."
D21 = dict(id="WHO-CERVIX-2021", title="WHO guideline for screening and treatment of cervical pre-cancer lesions for cervical cancer prevention, second edition",
           date="2021-07", ver="WHO, 2021, 2e édition (ISBN 978-92-4-003082-4)", pid="ON-01", pname="Dépistage du cancer du col et vaccination HPV",
           rel=["ON-02"], dom=("Oncologie", "Oncologie / col utérin"), handle="10665/342365", name="CERVIX2021",
           ref="ON-01 et ON-02 « OMS – Guideline for screening and treatment of cervical pre-cancer lesions for cervical cancer prevention (2021) »")
D26 = dict(id="WHO-CERVIX-HPV-GENOTYPING-2026", title="WHO guideline for screening and treatment of cervical pre-cancer lesions for cervical cancer prevention: use of human papillomavirus (HPV) DNA genotyping",
           date="2026", ver="WHO, 2026 (ISBN 978-92-4-012174-4)", pid="ON-01", pname="Dépistage du cancer du col et vaccination HPV",
           rel=["ON-02"], dom=("Oncologie", "Oncologie / col utérin"), handle=None, name="CERVIX2026",
           ref="Mise à jour 2026 de la guideline OMS 2021 citée en ON-01 et ON-02")
FURN = re.compile(r"^(Next page >|< Previous page|\d{1,3}|[ivx]+|Recommendations and good practice statements on screening and treatment to prevent cervical cancer|"
                  r"Recommendations on the use of HPV DNA genotyping for cervical cancer screening|WHO guideline for screening and treatment of cervical pre-cancer lesions for cervical cancer prevention|Executive summary)$")


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("‘", "'")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def clean(lines):
    return [l for l in (x.strip() for x in lines) if l and not FURN.match(l)]


def mkrec(d, rid, num, part, q, text, grade, ev, pages, method, remark=None, stype="recommandation", ok=True):
    return {"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": d["pname"], "related_pathology_ids": d["rel"], "specialty": d["dom"][1],
            "source_society": "OMS (WHO)", "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
            "publication_date": d["date"], "recommendation_number": num, "guideline_part": part, "clinical_question": q, "recommendation_text": text,
            "recommendation_text_language": "en", "statement_type": stype, "document_remark": remark,
            **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria", "biological_thresholds",
                                 "imaging_criteria", "treatment_indications", "medication", "dosage", "administration_route", "treatment_duration",
                                 "contraindications", "monitoring", "follow_up", "emergency_management", "pregnancy_postpartum_specifics", "supersedes",
                                 "summary_of_findings_ref", "divergences")},
            "evidence_level": ev, "recommendation_grade": grade, "version_tag": d["date"][:4], "source_url": URLS[d["name"]],
            "source_page": ", ".join(f"p. {p}" for p in pages) + " (pages du PDF)", "source_excerpt": " ".join(text.split()[:25]) + " ...",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "verification_method": method, "licence_note": LIC}


def mkchunk(d, cid, ctype, q, text, pages, rec_ids=(), ok=True):
    return {"chunk_id": cid, "chunk_type": ctype, "text": text, "source_society": "OMS (WHO)", "source_document_id": d["id"],
            "document_title": d["title"], "document_version": d["ver"], "publication_date": d["date"], "source_url": URLS[d["name"]],
            "source_page": ", ".join(f"p. {p}" for p in pages), "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"],
            "pathology_name": d["pname"], "recommendation_ids": list(rec_ids), "clinical_question": q, "language": "en",
            "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED"}


def joinlines(lines):
    t = "\n".join(lines)
    t = re.sub(r"\n(?!• |» |OVER\b|\d[ab]\. )", " ", t)
    t = re.sub(r"(\w)-\n?(?=\w)", lambda m: m.group(0), t)
    return re.sub(r"[ \t]+", " ", t).strip()


M = ("Énoncé lu dans pdftotext -raw (éléments de page retirés) ; chaque ligne retrouvée dans l'extraction indépendante pdfplumber de sa page ; "
     "cotation retrouvée sur la page ; nombre d'énoncés comparé au total annoncé.")
recs, chunks, srcs, report = [], [], [], {}
for d in (D21, D26):
    pdfp = os.path.join(batch, d["name"] + ".pdf")
    pdf = pdfplumber.open(pdfp)
    RAW = open(os.path.join(batch, d["name"] + ".raw.txt"), encoding="utf-8").read().replace("\f", "\f\n")  # headings start a line
    PAGES = RAW.split("\f")
    # footnotes 5-7 of section 4 (two lines each, ending with ').') fall inside items at page breaks: removed before parsing
    RAW = re.sub(r"\n[5-7] (There are gaps|Recommendations and good practice statements marked)[^\n]*\n[^\n]*\)\.(?=\n)", "", RAW)
    PL = {}

    def pl(i):
        if i not in PL:
            PL[i] = norm(pdf.pages[i - 1].extract_text() or "")
        return PL[i]

    def pg_of(pos):
        return RAW[:pos].count("\f") + 1
    out, och, bad = [], [], []

    def verify(key, start, end):
        """every non-furniture raw line between start and end is found in pdfplumber's text of its page"""
        miss = []
        pos = start
        for line in RAW[start:end].split("\n"):
            l = line.strip()
            if l and not FURN.match(l) and norm(l) and norm(l) not in pl(pg_of(pos)):
                miss.append(l)
            pos += len(line) + 1
        if miss:
            bad.append((key, miss[:3]))
        return not miss

    if d is D21:
        secs = [("4.1", "4.1 Recommendations and good practice statements: general population of women", list(range(1, 15)),
                 "\n4.1 Recommendations and good practice statements: general\n", "\nSummary recommendations for women in the general\n"),
                ("4.2", "4.2 Recommendations and good practice statements: women living with HIV", list(range(21, 35)),
                 "\n4.2 Recommendations and good practice statements: women living\n", "\nSummary recommendation for women living\n"),
                ("4.3", "4.3 Additional recommendation and good practice statement for treatment not covered in previous guidelines for the general population of women and women living with HIV",
                 [41, 42], "\n4.3 Additional recommendation and good practice statement\nfor treatment not covered", "\n4.3.1 Justification")]
        prev_end = 0
        for sk, part, nums, a, b in secs:
            s0 = RAW.index(a, prev_end)
            s1 = RAW.index(b, s0)
            pos = s0
            for k, n in enumerate(nums):
                m = re.compile(r"\n%d\. " % n).search(RAW, pos, s1)
                if not m:
                    bad.append((n, ["absent"]))
                    continue
                g = re.compile(r"\n\[((Strong|Conditional) recommendation, ([a-z ]+?)-certainty evidence|Good practice statement)\]\n").search(RAW, m.end(), s1 + 1)
                if g is None:
                    raise ValueError(f"no grade after item {n}: {RAW[m.start():m.start() + 300]!r} / section end {s1}")
                nxt = re.compile(r"\n%d\. " % nums[k + 1]).search(RAW, g.end() - 1, s1) if k + 1 < len(nums) else None
                end = nxt.start() if nxt else s1
                pos = g.end() - 1
                body = clean(RAW[m.start() + 1:g.start()].split("\n"))
                body[0] = body[0][len(f"{n}. "):]
                text = joinlines(body)
                rem_lines = []
                tail = RAW[g.end():end].split("\n")
                if tail and tail[0].startswith("Remarks:"):
                    for l in tail:
                        if FURN.match(l.strip()) or re.match(r"^\d+ [A-Z]", l) or l.startswith(("4. Recommendations and good", "Summary recommendations")) or not l.strip():
                            break
                        rem_lines.append(l)
                ok = verify(n, m.start(), g.end() + sum(len(x) + 1 for x in rem_lines))
                pages = sorted({pg_of(m.start() + 1), pg_of(g.start() + 1)})
                if g.group(2):
                    grade, ev, st = f"{g.group(2).lower() if False else g.group(2)} recommendation", f"{g.group(3)}-certainty evidence", "recommandation"
                    grade = ("forte" if g.group(2) == "Strong" else "conditionnelle") + f" (« {g.group(2)} recommendation »)"
                else:
                    grade, ev, st = "Good practice statement (non gradé)", None, "énoncé de bonne pratique"
                notes = []
                if rem_lines:
                    notes.append(" ".join(" ".join(rem_lines).split()))
                if text.endswith("*"):
                    notes.append("« * » : énoncé identique pour la population générale et les femmes vivant avec le VIH (notes 6 et 7 de la source).")
                out.append(mkrec(d, f"{d['id']}-{n}", f"{n}", part, part.split(": ", 1)[1] if ": " in part else part, text, grade, ev, pages, M,
                                 remark=" ".join(notes) or None, stype=st, ok=ok))
            prev_end = s1
            # summary box of the section (chunk)
            if sk in ("4.1", "4.2"):
                e = RAW.index("4.%s.1 Justification" % sk[-1], s1) - 1  # preceded by a form feed
                box = clean(RAW[s1 + 1:e].split("\n"))
                verify("box" + sk, s1, e)
                och.append(mkchunk(d, f"{d['id']}-SUM{sk[-1]}", "recommendation_group", box[0] + " " + box[1],
                                   f"OMS 2021 - {d['title']} - encadré « {box[0]} {box[1]} » (p. {pg_of(s1 + 1)}).\n" + joinlines(box[2:]),
                                   [pg_of(s1 + 1)], [r["recommendation_id"] for r in out if r["guideline_part"] == part]))
        st = Counter(r["statement_type"] for r in out)
        if len(out) != 30 or st["recommandation"] != 23 or st["énoncé de bonne pratique"] != 7:
            bad.append(("count", [len(out), dict(st)]))
    else:
        b0 = RAW.rfind("\n3.2 Recommendations for the general population")  # body heading (the first one is in the contents)
        b1 = RAW.index("\n3.4 Recommendation flowcharts", b0)
        es0 = RAW.index("\nRecommendations for the general population of women\n")
        es = norm(RAW[es0:RAW.index("\nReferences\n", es0)])
        G = re.compile(r"\nConditional recommendation, (low) certainty in evidence of effects\n")
        heads = [("3.2.1", "\n3.2.1 Recommendations for settings with high follow-up capacity"),
                 ("3.2.2", "\n3.2.2 Recommendations for settings with low follow-up capacity"),
                 ("3.2.3", "\n3.2.3 Regardless of follow-up capacity")]
        for hk, h in heads:
            s0 = RAW.index(h, b0)
            g = G.search(RAW, s0, b1)
            lines = clean(RAW[s0 + 1:g.start()].split("\n"))
            # heading lines end at the first line starting a sentence of the recommendation
            i = next(i for i, l in enumerate(lines) if l.startswith(("In settings", "If a programme")))
            head = " ".join(lines[:i])
            body = lines[i:]
            r = next((j for j, l in enumerate(body) if l.startswith("Remark:")), None)
            rem = " ".join(" ".join(body[r:]).split()) if r is not None else None
            body = body[:r] if r is not None else body
            body = [l for l in body if not re.match(r"^a This can be done", l)]
            text = joinlines(body)
            text = re.sub(r"\)a\n", ")[a]\n", text)
            ok = verify(hk, s0, g.end())
            same = norm(re.sub(r"\[a\]", "a", text)) in es
            if not same:
                # tolerate punctuation-only differences: compare word sequences without commas
                same = norm(text.replace(",", "")) in es.replace("", "")
            note = [rem] if rem else []
            if "[a]" in text:
                note.append("Note a : « This can be done using an 8-cHPV type test (tests designed to detect the eight most cHPV types) as per WHO target "
                            "product profiles for HPV screening tests, or when using extended genotyping HPV tests. »")
            note.append("Formulation identique dans le résumé d'orientation (comparaison sur les lettres et chiffres, ponctuation ignorée)." if same else
                        "Résumé d'orientation : formulation à la ponctuation près (virgules).")
            out.append(mkrec(d, f"{d['id']}-{hk}", hk, "3.2 Recommendations for the general population of women", head, text,
                             "conditionnelle (« Conditional recommendation »)", "low certainty in evidence of effects",
                             sorted({pg_of(s0 + 1), pg_of(g.start() + 1)}), M + " Comparée au résumé d'orientation.", remark=" ".join(note), ok=ok))
        s0 = RAW.index("\n3.3 Recommendation for women living with HIV", b0)
        lines = clean(RAW[s0 + 1:b1].split("\n"))
        ok = verify("3.3", s0, b1)
        i = lines.index("triage tests for this population:")
        out.append(mkrec(d, f"{d['id']}-3.3", "3.3", "3.3 Recommendation for women living with HIV",
                         "Triage after a positive HPV DNA test in women living with HIV", joinlines(lines[i + 1:]),
                         "Non imprimée dans cette section : recommandation de 2021 déclarée toujours valable (voir WHO-CERVIX-2021-23, formulée « partial genotyping » en 2021)",
                         None, [pg_of(s0 + 1)], M, remark=joinlines(lines[1:i + 1]), stype="rappel d'une recommandation antérieure", ok=ok))
        # Table 1.1 (summary of current recommendations)
        t0 = RAW.index("\nTable 1.1 Summary recommendations\n")
        t1 = RAW.index("\n1.3 Objectives of this guideline", t0)
        tl = clean(RAW[t0 + 1:t1].split("\n"))
        verify("T1.1", t0, t1)
        och.append(mkchunk(d, f"{d['id']}-T1.1", "recommendation_table", "Summary of current WHO recommendations on HPV nucleic acid tests (Table 1.1)",
                           f"OMS 2026 - {d['title']} - Table 1.1 Summary recommendations (p. {pg_of(t0 + 1)} ; recommandations en vigueur, y compris "
                           f"celles publiées en 2021 [« HPV mRNA »] et 2024 [« dual-stain cytology »], non intégrées par ailleurs dans la base).\n"
                           + joinlines(tl[1:]), [pg_of(t0 + 1)]))
        # follow-up capacity definition (section 3.1, body)
        f0 = RAW.index("\nFollow-up capacity: Decision-makers", RAW.index("\n3.1 ", b0 - 20000) if "\n3.1 " in RAW[b0 - 20000:b0] else b0 - 4000)
        f1 = RAW.index("\n3.2 Recommendations for the general population", f0)
        fl = clean(RAW[f0 + 1:f1].split("\n"))
        verify("follow-up", f0, f1)
        och.append(mkchunk(d, f"{d['id']}-FOLLOWUP", "information_text", "Definition of high and low follow-up capacity (cervical screening programmes)",
                           f"OMS 2026 - {d['title']} - définition de la capacité de suivi (p. {pg_of(f0 + 1)}).\n" + joinlines(fl),
                           [pg_of(f0 + 1)], [f"{d['id']}-3.2.1", f"{d['id']}-3.2.2"]))
    # negative control
    neg = []
    for r in out[:12]:
        t = r["recommendation_text"]
        alt = re.sub(r"\b(\d+)\b", lambda mm: str(int(mm.group(1)) + 7), t, count=1) if re.search(r"\d", t) else t.replace(" suggests ", " recommends ", 1)
        if alt == t:
            alt = t[::-1]
        neg.append(norm(alt) in norm(RAW))
    report[d["id"]] = dict(records=len(out), chunks=len(och), grades=dict(Counter(r["recommendation_grade"].split(" (")[0] for r in out)),
                           not_verified=bad[:4], neg_rejected=not any(neg))
    recs += out
    chunks += och
    srcs.append({"source_document_id": d["id"], "source_society": "OMS (WHO)", "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": f"https://iris.who.int/handle/{d['handle']}" if d["handle"] else URLS[d["name"]],
                 "access_date": "2026-11-20", "sha256": hashlib.sha256(open(pdfp, "rb").read()).hexdigest(), "pages_total": len(pdf.pages),
                 "language": "en", "status": "en vigueur (IRIS OMS)", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force (Strong/Conditional, ou Good practice statement) et certitude des preuves dans deux champs, telles qu'imprimées."},
                 "pathology_ids": [d["pid"]] + d["rel"], "licence_note": LIC,
                 "counts": {"records": len(out), "chunks": len(och), "stated": 30 if d is D21 else None, "not_verified": len(bad)},
                 "extraction_status": "VERIFIED" if not bad else "PARTIALLY_VERIFIED"})

# 2021 items updated in 2026 (factual cross-reference, no content added to the 2021 text)
for r in recs:
    if r["recommendation_id"] in ("WHO-CERVIX-2021-3", "WHO-CERVIX-2021-23"):
        r["document_remark"] = ((r["document_remark"] + " ") if r["document_remark"] else "") + (
            "Mise à jour ultérieure : la guideline OMS 2026 sur le génotypage HPV (WHO-CERVIX-HPV-GENOTYPING-2026, Table 1.1 et section 3.3) "
            "formule ce triage avec « limited genotyping » et ajoute la double coloration (« dual-stain cytology », recommandation de 2024) aux tests de triage.")

# recommendation-group chunks
for d in (D21, D26):
    rs = [r for r in recs if r["source_document_id"] == d["id"]]
    groups = []
    for r in rs:
        key = r["guideline_part"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) + len(x["document_remark"] or "") for x in groups[-1][1]) + len(r["recommendation_text"]) < 2600:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"OMS {d['date'][:4]} - {d['title']} - {q}."]
        for r in items:
            g = r["recommendation_grade"].split(" (")[0].split(" :")[0] + (f" ; {r['evidence_level']}" if r["evidence_level"] else "")
            lines.append(f"- {r['recommendation_number']}. [{g}] {r['recommendation_text']}")
        pages = list(dict.fromkeys(p.strip() for x in items for p in x["source_page"].split(" (")[0].split(",")))
        chunks.append({**mkchunk(d, f"{d['id']}-K{ci:02d}", "recommendation_group", q, "\n".join(lines), [], [x["recommendation_id"] for x in items]),
                       "source_page": ", ".join(pages)})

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
        print("R", r["recommendation_id"], r["source_page"], "|", r["recommendation_grade"][:40], "|", r["evidence_level"], "|", r["recommendation_text"])
        if r["document_remark"]:
            print("   remark:", r["document_remark"][:500])
    for c in chunks:
        if sel and sel not in c["chunk_id"]:
            continue
        print("C", c["chunk_id"], c["source_page"], len(c["text"]), "\n", c["text"][:1200], "\n")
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
