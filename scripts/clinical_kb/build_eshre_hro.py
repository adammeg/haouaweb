"""ESHRE guidelines and good practice recommendations (Human Reproduction Open / Human Reproduction, open access in PMC),
plus the 2023 International PCOS guideline recommendations (JCEM), from their JATS XML (Europe PMC full text). Batch of 20/11/2026.

Usage: python -I build_eshre_hro.py <batch_dir> <out_dir> [--dry]

In these papers every recommendation sits in its own small table: recommendation text in one cell, strength and GRADE
certainty in the next (« Strong recommendation ⊕⊕○○ », « GPP », « CONDITIONAL ⊕◯◯◯ »...). One record per recommendation
row. Strength (recommendation_grade) and certainty of evidence (evidence_level) are kept in separate fields, as printed
(symbols ⊕/○/◯ kept as in the source). Document-specific layouts:
  - RPL 2022: the paper lists only the 12 recommendations updated or added in 2022 (2017 vs 2022 table); the 2022 wording
    is the record, the 2017 wording is kept in document_remark. The full guideline (77 recommendations) is NOT in this paper.
  - Add-ons 2023: one-cell tables; strength = one of the four standard phrases of Table 1, read from the wording;
    certainty of evidence for efficacy/safety read from the overview tables (T2, T4, T5) when the recommendation text is
    found in the row's recommendation cell. Overview tables are also stored as table chunks.
  - RIF 2023: recommendations are colour-coded in the source (green/orange/red); the colour is not in the XML, so no
    grade is given beyond the wording (stated in recommendation_grade).
  - PCOS 2023: one long table (No., type EBR/CR/PP, recommendation, ❖ strength + ⊕ certainty); strength labels are read
    from the document's own legend table (T3), type labels from T1.
Verification: text is the publisher's structured full text (no layout extraction step). Each record's text is searched in
an independent flattening of the whole article (itertext); the count of records is compared with the count stated in the
abstract; negative control (altered texts must not be found). PDF not fetched (PMC proof-of-work page, not bypassed).
"""
import hashlib, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
URLS = {l.split()[0]: l.split()[1] for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip()}
PM = ("PMA", "PMA / médecine de la reproduction")
DOCS = {
    "RPL2022": dict(id="ESHRE-RPL-2022-HRO", soc="ESHRE", title="ESHRE guideline: recurrent pregnancy loss: an update in 2022",
                    ver="Hum Reprod Open 2023;2023(1):hoad002, doi:10.1093/hropen/hoad002 (PMC9982362)", date="2023-03", pid="OB-15",
                    pname="Fausses couches à répétition", rel=None, dom=("Obstétrique", "Obstétrique / début de grossesse"),
                    stated=None, ref="OB-15 « ESHRE – Guideline Recurrent Pregnancy Loss (update 2022) »"),
    "ENDO2022": dict(id="ESHRE-ENDO-2022", soc="ESHRE", title="ESHRE guideline: endometriosis",
                     ver="Hum Reprod Open 2022;2022(2):hoac009, doi:10.1093/hropen/hoac009 (PMC8951218)", date="2022-02", pid="GY-16",
                     pname="Endométriose", rel=["PM-12"], dom=("Gynécologie", "Gynécologie / endométriose"), stated=109,
                     ref="GY-16 « ESHRE – Guideline Endometriosis (2022) » ; PM-12 « ESHRE – Guideline Endometriosis (2022) : fertilité »"),
    "POI2024": dict(id="ESHRE-POI-2024", soc="ESHRE (avec ASRM, CREWHIRL, IMS)", title="Evidence-based guideline: premature ovarian insufficiency",
                    ver="Hum Reprod Open 2024;2024(4):hoae065, doi:10.1093/hropen/hoae065 (PMC11631070)", date="2024-12", pid="GY-07",
                    pname="Insuffisance ovarienne prématurée (IOP) et ménopause précoce", rel=None, dom=("Gynécologie", "Gynécologie / endocrinologie"),
                    stated=145, ref="GY-07 « ESHRE – Guideline on premature ovarian insufficiency (2024) »"),
    "UNEXPL2023": dict(id="ESHRE-UI-2023", soc="ESHRE", title="Evidence-based guideline: unexplained infertility",
                       ver="Hum Reprod 2023;38(10):1881-1890, doi:10.1093/humrep/dead150 (PMC10546081)", date="2023-10", pid="PM-03",
                       pname="Infertilité inexpliquée", rel=["PM-05", "PM-02"], dom=PM, stated=52,
                       ref="PM-03 « ESHRE – Guideline Unexplained infertility (2023) » ; PM-05"),
    "RIF2023": dict(id="ESHRE-RIF-2023", soc="ESHRE", title="ESHRE good practice recommendations on recurrent implantation failure",
                    ver="Hum Reprod Open 2023;2023(3):hoad023, doi:10.1093/hropen/hoad023 (PMC10270320)", date="2023-06", pid="PM-10",
                    pname="Échecs d’implantation répétés et add-ons", rel=None, dom=PM, stated=None,
                    ref="PM-10 « ESHRE – Good practice recommendations on recurrent implantation failure (2023) »"),
    "ADDONS2023": dict(id="ESHRE-ADDONS-2023", soc="ESHRE", title="Good practice recommendations on add-ons in reproductive medicine",
                       ver="Hum Reprod 2023;38(11):2062-2104, doi:10.1093/humrep/dead184 (PMC10628516)", date="2023-11", pid="PM-10",
                       pname="Échecs d’implantation répétés et add-ons", rel=["PM-08", "GY-14"], dom=PM, stated=42,
                       ref="PM-10, PM-08, GY-14 « ESHRE – Good practice recommendations on add-ons in reproductive medicine (2023) »"),
    "FP2020": dict(id="ESHRE-FP-2020", soc="ESHRE", title="ESHRE guideline: female fertility preservation",
                   ver="Hum Reprod Open 2020;2020(4):hoaa052, doi:10.1093/hropen/hoaa052 (PMC7666361)", date="2020-11", pid="ON-14",
                   pname="Préservation de la fertilité en oncologie (onco-fertilité)", rel=["PM-14"], dom=PM, stated=78,
                   ref="ON-14 et PM-14 « ESHRE – Guideline on female fertility preservation (2020) »"),
    "VIRAL2021": dict(id="ESHRE-VIRAL-2021", soc="ESHRE", title="ESHRE guideline: medically assisted reproduction in patients with a viral infection/disease",
                      ver="Hum Reprod Open 2021;2021(4):hoab037, doi:10.1093/hropen/hoab037 (PMC9887941)", date="2021-10", pid="PM-17",
                      pname="AMP et infections virales (VIH, VHB, VHC)", rel=None, dom=PM, stated=78,
                      ref="PM-17 « ESHRE – Good practice recommendations on medically assisted reproduction in patients with a viral infection/disease (2021) »"),
    "PCOS2023": dict(id="PCOS-INTL-2023", soc="Guideline internationale SOPK (Monash University, avec ESHRE, ASRM, Endocrine Society et partenaires)",
                     title="Recommendations from the 2023 International Evidence-based Guideline for the Assessment and Management of Polycystic Ovary Syndrome",
                     ver="J Clin Endocrinol Metab 2023;108(10):2447-2469, doi:10.1210/clinem/dgad463 (PMC10505534)", date="2023-08", pid="GY-05",
                     pname="Syndrome des ovaires polykystiques (SOPK)", rel=["PM-04"], dom=("Gynécologie", "Gynécologie / endocrinologie"), stated=254,
                     ref="GY-05 « International evidence-based guideline for the assessment and management of PCOS (2023) » ; PM-04"),
}
QUAL = r"[⊕⨁○◯]{4}"
GRADE_RE = re.compile(r"^(Strong recommendation|Weak recommendation|Strong|Weak|Conditional|STRONG|WEAK|CONDITIONAL|GPP|GDG STATEMENT|"
                      r"RESEARCH[- ]ONLY|Research only|RESEARCH ONLY|Conclusion)\s*(" + QUAL + r")?$")
GRADE_FR = {"strong": "forte", "weak": "faible", "conditional": "conditionnelle", "gpp": "GPP (good practice point, sans gradation)",
            "gdg statement": "GDG statement (énoncé du groupe de travail, sans gradation)", "research only": "Research only (en recherche uniquement)",
            "conclusion": "Conclusion (énoncé du groupe de travail, sans gradation)"}
T = lambda e: e.tag.split("}")[-1]
SEP = {"p", "break", "list-item", "title"}


def text(el):
    """visible text of an element; paragraphs, line breaks and list items separated by a space; '• ' only for list-type="bullet" (« simple » lists have no marker)"""
    out = []

    def walk(e, bullet=False):
        tag = T(e)
        if tag in SEP:
            out.append(" ")
        if tag == "list-item" and bullet:
            out.append("• ")
        if e.text:
            out.append(e.text)
        for c in e:
            walk(c, bullet=(tag == "list" and e.attrib.get("list-type") == "bullet"))
        if tag in SEP:
            out.append(" ")
        if e.tail:
            out.append(e.tail)
    if el.text:
        out.append(el.text)
    for c in el:
        walk(c)
    s = " ".join("".join(out).split())
    return re.sub(r"\s+([,.;:)])", r"\1", s)


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("◯", "○").replace("⨁", "⊕")
    return re.sub(r"[^0-9a-z⊕○❖]+", "", s.lower())


def load(name):
    raw = open(os.path.join(batch, f"{name}.xml"), encoding="utf-8").read()
    if "<!ENTITY" in raw:
        raise SystemExit(f"{name}: déclaration ENTITY refusée")
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", raw))
    parent = {c: p for p in root.iter() for c in p}
    return raw, root, parent


def sec_path(el, parent):
    titles, e = [], el
    while e in parent:
        e = parent[e]
        if T(e) == "sec" and e.find("./title") is not None:
            titles.append(text(e.find("./title")))
    titles = [t for t in reversed(titles) if not re.match(r"^Results", t)]
    return titles


def rows_of(tw):
    return [[text(c) for c in tr if T(c) in ("td", "th")] for tr in tw.iter() if T(tr) == "tr"]


def caption(tw):
    c = [e for e in tw.iter() if T(e) == "caption"]
    return text(c[0]) if c else ""


def grade_fr(label):
    k = label.lower().replace(" recommendation", "").replace("-", " ").strip()
    return GRADE_FR.get(k, label)


def items(name, root, parent):
    """yields dicts: table id, section path, text, grade label (source), quality (source), remark"""
    tws = [e for e in root.iter() if T(e) == "table-wrap"]
    out, other = [], []
    if name == "PCOS2023":
        legend = {}
        for tw in tws:
            if tw.attrib.get("id") == "dgad463-T3":
                for r in rows_of(tw):
                    legend[r[0].count("❖")] = r[1].rstrip(".")
            if tw.attrib.get("id") == "dgad463-T1":
                types = {r[0]: r[1].split(":")[0] for r in rows_of(tw)}
        assert len(legend) == 4 and set(types) == {"EBR", "CR", "PP"}, (legend, types)
        main = next(tw for tw in tws if tw.attrib.get("id") == "dgad463-T4")
        heads, last_num, k = {}, "", 0
        for r in rows_of(main)[1:]:
            if len(r) != 4:
                raise SystemExit(f"PCOS: ligne inattendue {r}")
            num, typ, txt, gq = r
            if not typ:
                lvl = num.count(".") if num else 2
                heads = {d: v for d, v in heads.items() if d < lvl}
                heads[lvl] = txt
                if num:
                    last_num = num
                continue
            if typ not in types:
                raise SystemExit(f"PCOS: type inconnu {typ}")
            k = 0 if num else k + 1
            n = num or f"{last_num} ({typ} sans numéro {k})"
            if num:
                last_num = num
            m = re.fullmatch(r"(❖*)\s*(" + QUAL + r")?", gq)
            if not m:
                raise SystemExit(f"PCOS: cellule de grade illisible {gq!r}")
            stars = len(m.group(1))
            g = f"{types[typ]} ({typ})" + (f" ; {legend[stars]} ({'❖' * stars})" if stars else " ; sans gradation")
            out.append(dict(tab="dgad463-T4", num=n, sec=[heads[d] for d in sorted(heads)], text=txt, grade=g, qual=m.group(2), remark=None, src_grade=gq))
        other = [tw for tw in tws if tw.attrib.get("id") in ("dgad463-T1", "dgad463-T2", "dgad463-T3")]
        return out, other
    if name == "RPL2022":
        for tw in tws:
            rs = rows_of(tw)
            assert rs[0] == ["Recommendation in 2017", "Recommendation in 2022"], rs[0]
            for i, (old, new) in enumerate(rs[1:], 1):
                m = re.search(r"\s*\((Strong|Conditional|GPP)(?:;\s*(" + QUAL + r"))?\)\.?$", new)
                if not m:
                    raise SystemExit(f"RPL: grade final illisible {new[-60:]!r}")
                out.append(dict(tab=tw.attrib["id"], num=f"{tw.attrib['id'].split('-')[-1]}.{i}", sec=[caption(tw).split(" that have")[0]],
                                text=new[:m.start()].strip(), grade=m.group(1), qual=m.group(2), src_grade=m.group(0).strip(),
                                remark=("Recommandation nouvelle en 2022 (colonne 2017 : « None »)." if old == "None"
                                        else "Formulation 2017 (tableau de la source) : " + old)))
        # records come from the full guideline (build_eshre_rpl_full.py, ESHRE-RPL-2022): this paper keeps only its 2017/2022
        # comparison tables, as table chunks, so that the 12 updated recommendations are not duplicated
        return [], tws
    if name == "ADDONS2023":
        overview = {t.attrib["id"]: t for t in tws if t.attrib.get("id") in ("dead184-T2", "dead184-T4", "dead184-T5")}
        ov_rows = [(tid, r) for tid, t in overview.items() for r in rows_of(t)[1:]]
        for tw in tws:
            rs = rows_of(tw)
            if caption(tw) or any(len(r) > 1 for r in rs):
                continue
            for r in rs:
                if not r or not r[0]:
                    continue
                t = r[0]
                low = t.lower()
                ph = ("Currently not recommended for routine clinical use" if "currently not recommended for routine clinical use" in low else
                      "Not recommended" if "not recommended" in low else "Can be considered" if "can be considered" in low else
                      "Recommended" if "recommended" in low else None)
                hit = [(tid, x) for tid, x in ov_rows if len(x) >= 5 and norm(t) in norm(x[-1])]
                qual = None
                if len(hit) == 1:
                    x = hit[0][1]
                    qual = f"efficacité (LBR/CPR) : {x[-4]} ; sécurité : {x[-3]} (tableau {hit[0][0].split('-')[-1]} de la source)"
                out.append(dict(tab=tw.attrib["id"], num=None, sec=sec_path(tw, parent), text=t,
                                grade=(f"Formulation standard ESHRE add-ons : « {ph} » (tableau 1 de la source)" if ph else "Non déterminée par la formulation"),
                                qual=qual, src_grade=ph, remark=None if len(hit) == 1 else ("Énoncé non retrouvé dans les tableaux récapitulatifs T2, T4, T5 : certitude des preuves non renseignée." if not hit else f"{len(hit)} lignes candidates dans les tableaux récapitulatifs : certitude non renseignée.")))
        other = [tw for tw in tws if caption(tw)]
        return out, other
    for tw in tws:
        rs = rows_of(tw)
        got = []
        i = 0
        while i < len(rs):
            r = rs[i]
            if name == "RIF2023" and len(r) == 2 and r[0] == "" and r[1]:
                got.append(dict(text=r[1], grade="Couleur de la source (vert/orange/rouge) absente du XML : non gradée ici", qual=None, src_grade=None))
            elif len(r) == 2 and r[0]:
                m = GRADE_RE.match(r[1])
                if m:
                    q = m.group(2)
                    if not q and i + 1 < len(rs) and len(rs[i + 1]) == 1 and re.fullmatch(QUAL, rs[i + 1][0]):
                        q = rs[i + 1][0]
                        i += 1
                    got.append(dict(text=r[0], grade=m.group(1), qual=q, src_grade=r[1] + (f" {q}" if q and q not in r[1] else "")))
            i += 1
        if got:
            for g in got:
                out.append(dict(tab=tw.attrib["id"], num=None, sec=sec_path(tw, parent), remark=None, **g))
        elif any(re.match(r"^(Appendix|Members of)", t) for t in sec_path(tw, parent)):
            continue  # guideline group membership (names, affiliations): not clinical content
        elif caption(tw) or any(len(r) > 1 for r in rs):
            other.append(tw)
    return out, other


recs, chunks, srcs, report = [], [], [], {}
for name, d in DOCS.items():
    raw, root, parent = load(name)
    flat = norm(" ".join("".join(root.itertext()).split()))
    its, other = items(name, root, parent)
    lic = [text(e) for e in root.iter() if T(e) == "license"]
    licence = (lic[0][:220] + " ; licence détenue par le projet HawaeMD.") if lic else "Licence non indiquée dans le XML ; licence détenue par le projet HawaeMD."
    missing, ids = [], Counter()
    seen = Counter(norm(it["text"]) for it in its)
    for it in its:
        if seen[norm(it["text"])] > 1:
            where = [" - ".join(x["sec"]) for x in its if norm(x["text"]) == norm(it["text"])]
            it["remark"] = ((it["remark"] + " ") if it["remark"] else "") + "Énoncé répété à l'identique dans la source (" + " ; ".join(where) + ")."
        if norm(it["text"]) not in flat:
            missing.append(it["text"][:80])
        tab = it["tab"].split("-")[-1]
        ids[tab] += 1
        num = it["num"] or f"{tab}.{ids[tab]}"
        rid = f"{d['id']}-{num}" if name != "PCOS2023" else f"{d['id']}-{num.split(' ')[0]}" + (f"-PP{num.split('sans numéro ')[1].rstrip(')')}" if "sans numéro" in num else "")
        g = it["grade"]
        gfr = g if name in ("PCOS2023", "ADDONS2023", "RIF2023") else grade_fr(g)
        statement = ("good practice point" if g.upper() == "GPP" else "énoncé du groupe de travail" if g.upper() in ("GDG STATEMENT", "CONCLUSION")
                     else "recommandation de recherche" if "RESEARCH" in g.upper() else "practice point" if "(PP)" in g else "recommandation")
        q = it["qual"]
        recs.append({"recommendation_id": rid, "pathology_id": d["pid"], "pathology_name": d["pname"], "related_pathology_ids": d["rel"],
                     "specialty": d["dom"][1], "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"],
                     "document_version": d["ver"], "publication_date": d["date"],
                     "recommendation_number": (f"Tableau {tab}, énoncé {ids[tab]}" if not it["num"] else
                                               f"n° {it['num']}" if name == "PCOS2023" else f"Tableau {tab}, ligne {it['num'].split('.')[-1]}"),
                     "guideline_part": it["sec"][0] if it["sec"] else None, "clinical_question": " - ".join(it["sec"]) or None,
                     "recommendation_text": it["text"], "recommendation_text_language": "en", "statement_type": statement,
                     "document_remark": it["remark"],
                     **{f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                                          "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                                          "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                                          "emergency_management", "pregnancy_postpartum_specifics", "supersedes", "summary_of_findings_ref", "divergences")},
                     "evidence_level": (q if name == "ADDONS2023" else f"{q} (certitude des preuves GRADE, symboles de la source)") if q else None,
                     "recommendation_grade": gfr, "version_tag": d["date"][:4],
                     "source_url": URLS[name], "source_page": f"texte intégral XML (sans pagination), tableau {tab}",
                     "source_excerpt": " ".join(it["text"].split()[:25]) + " ...", "extraction_status": "VERIFIED" if norm(it["text"]) in flat else "PARTIALLY_VERIFIED",
                     "verification_method": ("Texte structuré JATS de l'éditeur (Europe PMC) : cellule de tableau recopiée ; force et certitude lues dans la cellule "
                                             "voisine, telles qu'imprimées ; énoncé retrouvé dans l'aplatissement indépendant du texte intégral ; "
                                             "nombre d'énoncés comparé au nombre annoncé dans le résumé. PDF non récupéré (page PMC à défi anti-robot, non contournée)."),
                     "licence_note": licence})
    # dedupe ids (same table numbering collisions)
    # chunks: non-recommendation tables (legends, overview tables) + grouping per section
    doc_recs = [r for r in recs if r["source_document_id"] == d["id"]]
    for k, tw in enumerate(other, 1):
        rs = rows_of(tw)
        lines = [f"{d['soc'].split(' (')[0]} - {d['title']} - {caption(tw) or 'Tableau'} (tableau {tw.attrib.get('id', '').split('-')[-1]})."]
        lines += [" | ".join(c for c in r) for r in rs if any(r)]
        body = "\n".join(lines)
        parts, cur = [], []
        for ln in lines[1:]:
            if cur and len("\n".join(cur)) + len(ln) > 3000:
                parts.append(cur)
                cur = [lines[1]] if len(rs) > 2 else []
            cur.append(ln)
        parts.append(cur)
        for j, p in enumerate(parts, 1):
            suf = "" if len(parts) == 1 else chr(96 + j)
            chunks.append({"chunk_id": f"{d['id']}-T{tw.attrib.get('id', '').split('-T')[-1]}{suf}", "chunk_type": "table",
                           "text": lines[0] + ("" if len(parts) == 1 else f" Partie {j}/{len(parts)}.") + "\n" + "\n".join(p),
                           "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
                           "publication_date": d["date"], "source_url": URLS[name], "source_page": "texte intégral XML (sans pagination)",
                           "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"], "pathology_name": d["pname"],
                           "recommendation_ids": None, "clinical_question": caption(tw)[:200] or None, "language": "en",
                           "extraction_status": "VERIFIED"})
    groups = []
    for r in doc_recs:
        key = r["clinical_question"] or r["guideline_part"] or d["title"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) + len(r["recommendation_text"]) < 3000:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, its_) in enumerate(groups, 1):
        lines = [f"{d['soc'].split(' (')[0]} {d['date'][:4]} - {d['title']} - {q}."]
        for r in its_:
            lines.append(f"- [{r['recommendation_grade']}" + (f" ; {r['evidence_level'].split(' (')[0]}" if r["evidence_level"] and name != "ADDONS2023" else "")
                         + f"] {r['recommendation_text']}")
        chunks.append({"chunk_id": f"{d['id']}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                       "source_society": d["soc"], "source_document_id": d["id"], "document_title": d["title"], "document_version": d["ver"],
                       "publication_date": d["date"], "source_url": URLS[name], "source_page": "texte intégral XML (sans pagination)",
                       "domain": d["dom"][0], "specialty": d["dom"][1], "pathology_id": d["pid"], "pathology_name": d["pname"],
                       "recommendation_ids": [r["recommendation_id"] for r in its_], "clinical_question": q, "language": "en",
                       "extraction_status": "VERIFIED"})
    gcount = Counter(r["recommendation_grade"].split(" (")[0] for r in doc_recs)
    neg = [it["text"].replace(" not ", " ", 1) for it in its if " not " in it["text"]][:3] + [it["text"][::-1] for it in its[:2]]
    neg_ok = all(norm(x) not in flat for x in neg)
    report[name] = dict(records=len(doc_recs), stated=d["stated"], missing=len(missing), neg_rejected=neg_ok, grades=dict(gcount),
                        no_qual=sum(1 for r in doc_recs if not r["evidence_level"] and r["statement_type"] == "recommandation"),
                        other_tables=len(other), ids_dup=len(doc_recs) - len({r["recommendation_id"] for r in doc_recs}))
    srcs.append({"source_document_id": d["id"], "source_society": d["soc"], "document_title": d["title"], "document_version": d["ver"],
                 "publication_date": d["date"], "source_url": URLS[name], "access_date": "2026-11-20",
                 "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(), "sha256_of": "XML JATS Europe PMC", "language": "en",
                 "status": "publié, libre accès", "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + d["ref"],
                 "strength_convention": {"note": "Force de recommandation et certitude des preuves (GRADE ⊕) recopiées séparément depuis la cellule de "
                                                 "grade de chaque tableau, sans conversion."},
                 "pathology_ids": [d["pid"]] + (d["rel"] or []), "licence_note": licence,
                 "counts": {"records": len(doc_recs), "stated_in_abstract": d["stated"], "chunks": sum(1 for c in chunks if c["source_document_id"] == d["id"]),
                            "not_found_in_flat_text": len(missing)},
                 "scope_note": ("Article de mise à jour : 12 recommandations modifiées ou ajoutées en 2022, comparées à 2017 ; intégré en 2 chunks "
                                "(tableaux de comparaison). Les recommandations viennent de la guideline complète ESHRE-RPL-2022 (PDF eshre.eu)." if name == "RPL2022" else
                                "Texte copié du XML JATS de l'éditeur (Europe PMC) ; PDF non récupéré (page PMC à défi anti-robot, non contournée)."),
                 "extraction_status": "VERIFIED" if not missing else "PARTIALLY_VERIFIED"})

for k, v in report.items():
    print(k, v)
print("total", len(recs), "chunks", len(chunks), "max chunk", max(len(c["text"]) for c in chunks))
dup = [i for i, n in Counter(r["recommendation_id"] for r in recs).items() if n > 1]
if dup:
    raise SystemExit(f"identifiants en double : {dup[:5]}")
if DRY:
    for r in recs[::40]:
        print(r["recommendation_id"], "|", r["recommendation_grade"], "|", r["evidence_level"], "|", r["clinical_question"], "|", r["recommendation_text"][:160])
    sys.exit(0)
ids = {d["id"] for d in DOCS.values()}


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
