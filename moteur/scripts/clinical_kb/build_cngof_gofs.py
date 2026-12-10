"""Build verified records for the CNGOF articles in GOFS and the HAS-format RPC of batch 2 (19/11/2026).

Usage: python -I build_cngof_gofs.py <batch_dir> <out_dir> [--dry]

Input per document: <name>.parsed.json (parse_cngof_gofs.py, text from pdf_text_gofs.py = pdfplumber with the accents
re-attached and the symbol-font glyphs mapped after reading them on the rendered pages), <name>.raw.txt (pdftotext -raw,
independent extractor), <name>.gofs.txt.tables.json (ruled tables excluded from the running text), urls.txt.

- boxed documents (GRADE): one record per 'Recommandation N' / 'Proposition N'. The box is kept verbatim (including the
  typos of the source); the strength (forte / faible / absence de recommandation / accord professionnel / avis d'experts)
  and the quality of evidence (GRADE) go to separate fields.
- sentence documents: one record per tagged sentence (grade A/B/C, avis d'expert, accord d'experts = recommendation;
  NP1-NP4 alone = statement of evidence), as for the classic short texts.
- Verification: each text is searched in the pdftotext text of the same PDF, letters and digits only, accents removed on
  both sides (pdftotext prints the accents as separate glyphs) and µ compared as 'm' (pdftotext reads the µ glyph of the
  symbol font as 'm'; the µ itself was read on the rendered pages). A negative control must be rejected.
- Tables (ruled or not) and figures are not transcribed: listed in failed_extractions.jsonl.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter

batch, out_dir = sys.argv[1:3]
DRY = "--dry" in sys.argv
ACCESS = "2026-11-19"
URLS = dict(l.split() for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip())
LICENCE_CNGOF = "© CNGOF / Elsevier Masson ; licence détenue par le projet HawaeMD (clinical_review.json)."
SYMBOL_NOTE = ("Glyphes de polices symboles lus sur le rendu des pages (19/11/2026) : µ, ≥, ≤, ±, −, ©, ®, °, puces ; "
               "le filigrane de téléchargement de l'éditeur n'est pas recopié.")
DOCS = {
    "examenpelvien2023": dict(mode="boxed", id="CNGOF-EXAMEN-PELVIEN-2023", soc="CNGOF",
                              title="Examen pelvien en gynécologie et obstétrique : recommandations pour la pratique clinique",
                              version="RPC CNGOF 2023, Gynécol Obstét Fertil Sénol (article accepté, version GOFS diffusée par le CNGOF)",
                              date="2023", pid="GY-41", rel=[], spec="Gynécologie",
                              ref="GY-41 « CNGOF – RPC Examen pelvien en gynécologie et obstétrique (2023) »"),
    "mfiu2024": dict(mode="boxed", id="CNGOF-MORT-FOETALE-2024", soc="CNGOF",
                     title="Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français",
                     version="CFE CNGOF 2024, Gynécol Obstét Fertil Sénol 2024 (doi 10.1016/j.gofs.2024.07.005, version diffusée par le CNGOF)",
                     date="2024", pid="OB-83", rel=[], spec="Obstétrique",
                     ref="OB-83 « CNGOF – RPC Mort fœtale in utero (2010) » ; le CFE 2024 est la version en vigueur listée sur cngof.fr/rpc"),
    "menopause2021": dict(mode="sentences", id="CNGOF-GEMVI-MENOPAUSE-2021", soc="CNGOF / GEMVi",
                          title="Les femmes ménopausées : recommandations pour la pratique clinique du CNGOF et du GEMVi (texte court)",
                          version="RPC CNGOF-GEMVi 2021, Gynécol Obstét Fertil Sénol 2021;49:305-317 (texte court)", date="2021",
                          pid="GY-32", rel=["GY-33", "GY-07", "ON-15"], spec="Gynécologie",
                          ref="GY-32, GY-33, GY-07 et ON-15 « CNGOF/GEMVi – RPC Les femmes ménopausées (2021) »"),
    "endoimagerie2025": dict(mode="sentences", id="HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025", soc="HAS / CNGOF",
                             title="Actualisation de la place des différents examens d'imagerie pour le diagnostic d'endométriose",
                             version="Recommandation de bonne pratique HAS, validée par le Collège le 15 mai 2025 (fichier diffusé par cngof.fr)",
                             date="2025-05", pid="GY-16", rel=["EC-08"], spec="Gynécologie",
                             ref="GY-16 et EC-08 « CNGOF – RPC Imagerie de l'endométriose (2025) »"),
}
NAMES = {"GY-41": "Consultation gynécologique, examen pelvien et bien-être", "OB-83": "Mort fœtale in utero et deuil périnatal",
         "GY-32": "Ménopause, périménopause et traitement hormonal", "GY-16": "Endométriose"}
ANAPHOR = re.compile(r"^(Elle|Il|Ils|Elles|Cette|Ce|Ces|Cet|Son|Sa|Ses|Leur|Leurs|Cependant|En revanche|De plus|Néanmoins|"
                     r"Toutefois|Dans ce|Dans cette|Dans ces|Par ailleurs|Ainsi|À l’inverse|Inversement|En effet)\b")


def vnorm(s):
    """verification key: letters and digits, accents and accent glyphs removed, ligatures expanded, µ read as m"""
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("œ", "oe").replace("Œ", "oe").replace("µ", "m")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def strength_of(box):
    b = " ".join(box).upper()
    if re.search(r"RECOMM?ANDATI?ON\s*:?\s*FORTE", b):
        return "Recommandation forte (GRADE)"
    if re.search(r"RECOMM?ANDATI?ON\s*:?\s*FAIBLE", b):
        return "Recommandation faible (GRADE)"
    if re.search(r"(ABSENCE|PAS) DE RECOMM?ANDATI?ON", b):
        return "Absence de recommandation (données insuffisantes)"
    if "ACCORD PROFESSIONNEL" in b:
        return "Accord professionnel"
    if re.search(r"AVIS D['’]EXPERTS?", b):
        return "Avis d'experts"
    if re.search(r"ACCORD D['’]EXPERTS?", b):
        return "Accord d'experts"
    return None


def quality_of(box):
    for l in box:
        m = re.match(r"(?i)QUALIT[ÉÈE] (?:DE )?(?:LA )?PREUVE (.+)$", l)
        if m:
            return f"Qualité de la preuve : {m.group(1).strip().lower()} (GRADE)"
    return None


def tag_kind(t):
    t = re.sub(r"\s+", " ", t.strip()).replace("'", "’")
    if re.fullmatch(r"(?i)grade [ABC]", t):
        return "grade", "Grade " + t[-1].upper()
    if re.fullmatch(r"(?i)avis d’experts?", t):
        return "grade", "Avis d'experts"
    if re.fullmatch(r"(?i)accord d’experts?|AE", t):
        return "grade", "Accord d'experts"
    if re.fullmatch(r"(?i)accord professionnel|AP", t):
        return "grade", "Accord professionnel"
    return "np", t.upper().replace(" ", "")


# what pdftotext prints for the symbol glyphs (measured by alignment on the three GOFS articles, 19/11/2026)
SYM_RAW = {"−": "a?", "≤": "a?", "•": "a?", "®": "1?", "©": "c?", "°": "8?", "▪": "b?", "○": "", "≥": "", "±": ""}


# a gap of the pdftotext text accepted inside a sentence = page furniture only (full match): residue of the author
# running head, journal line, 'xxx' placeholders, page numbers, publisher copyright / download watermark (used for the
# comparison only, never stored); or a table printed in the middle ('Tableau N' ... up to that furniture)
_J = r"(?:ftre)?cologieobstetriquefertilitesenologie[0-9x]*(?:elseviermassonsas|\d{4}elseviermassonsas)?(?:tousdroitsreserves)?(?:documenttelecharge\w{0,60}?ilestinterditetillegaldediffusercedocument)?"
GAP_OK = re.compile(r"^(?:" + _J + r"|tableau\d+\w*?" + _J + r")$")


def found_pieces(text, RAW, max_segments=3, min_len=25, max_gap=3500):
    """fallback when page furniture (journal line, running head) or a table caption is printed in the middle of the
    sentence in pdftotext's reading order: the whole sentence must be found as at most 3 contiguous segments of 25
    characters or more, in order, and every gap of the pdftotext text between two segments must be made only of page furniture
    (GAP_OK, full match). A deleted or changed word next to the gap breaks the full match and is rejected
    (negative control in the extraction report)."""
    t = vnorm(text)
    pos, segs = 0, 0
    while t:
        window = RAW if segs == 0 else RAW[pos:pos + max_gap + len(t)]
        if len(t) < min_len:
            k = window.find(t)
            return segs > 0 and k >= 0 and (k == 0 or bool(GAP_OK.match(window[:k])))
        if t[:min_len] not in window:
            return False
        lo, hi, best = min_len, len(t), min_len
        while lo <= hi:  # longest prefix of t found in the window
            mid = (lo + hi) // 2
            if t[:mid] in window:
                best, lo = mid, mid + 1
            else:
                hi = mid - 1
        k = window.find(t[:best])
        if segs and k > 0 and not GAP_OK.match(window[:k]):
            return False
        pos = (0 if segs == 0 else pos) + k + best
        t = t[best:]
        segs += 1
        if segs > max_segments:
            return False
    return segs > 1


def found(text, RAW):
    """the text is in the pdftotext text; at each symbol only its pdftotext form (or nothing) is accepted"""
    parts = re.split("([" + "".join(SYM_RAW) + "])", text)
    pat = "".join(re.escape(vnorm(p)) if p not in SYM_RAW else (f"(?:{SYM_RAW[p][0]})?" if SYM_RAW[p] else "") for p in parts)
    return re.search(pat, RAW) is not None


def question_for(it):
    """the question printed before the unit when its number is a prefix of the unit number (Q6.1 -> 6.1.3,
    Question 3 -> Recommandation 3); otherwise the section heading in force"""
    q = it.get("question")
    m = re.match(r"Q(?:uestion\s*)?(\d+(?:\.\d+)*)", q or "")
    n = it.get("number") or ""
    if m and (n == m.group(1) or n.startswith(m.group(1) + ".")):
        return q
    return it["heading"] or q


BLANK = {f: None for f in ("population_concerned", "inclusion_criteria", "exclusion_criteria", "diagnostic_criteria",
                           "biological_thresholds", "imaging_criteria", "treatment_indications", "medication", "dosage",
                           "administration_route", "treatment_duration", "contraindications", "monitoring", "follow_up",
                           "emergency_management", "pregnancy_postpartum_specifics")}
all_recs, all_chunks, all_src, all_failed, report = [], [], [], [], {}
neg_ok = None
for name, M in DOCS.items():
    doc_id = M["id"]
    pdfp = os.path.join(batch, f"{name}.pdf")
    sha = hashlib.sha256(open(pdfp, "rb").read()).hexdigest()
    P = json.load(open(os.path.join(batch, f"{name}.parsed.json"), encoding="utf-8"))
    raw_lines = open(os.path.join(batch, f"{name}.raw.txt"), encoding="utf-8").read().replace(chr(12), chr(10)).splitlines()
    # running heads and page numbers are also removed from the pdftotext side (they fall in the middle of sentences)
    RAW = vnorm(" ".join(l for l in raw_lines if not re.search(r"et al\.\s*Gyn|^HAS •|^G Model|^GOFS-\d|Gyn\S*cologie Obst\S*trique Fertilit|^\s*\d{1,3}\s*$", l)))
    # running heads of the article (author line, journal line, HAS head) removed from the normalised pdftotext text too:
    # pdftotext splits them over several lines (detached accents), so they are removed after normalisation
    gofs = open(os.path.join(batch, f"{name}.gofs.txt"), encoding="utf-8").read()
    heads = {l.strip() for l in gofs.splitlines() if re.search(r" et al\.$|^Gynécologie Obstétrique Fertilité & Sénologie|^HAS • ", l.strip())}
    heads |= set(P.get("furniture", []))
    for h in sorted(heads, key=len, reverse=True):
        k = vnorm(re.sub(r"\s*\d{1,3}$", "", h)) if h.startswith("HAS • ") else vnorm(h)
        if len(k) >= 12:
            RAW = re.sub(re.escape(k) + (r"\d{0,3}" if h.startswith("HAS • ") else ""), "", RAW)
    licence = LICENCE_CNGOF if M["soc"] != "HAS / CNGOF" else "© HAS ; document public diffusé par la HAS et le CNGOF."
    recs, n_fail = [], 0
    for k, it in enumerate(P["items"], 1):
        text = it["text"]
        ok = found(text, RAW)
        pieces = False
        if not ok and found_pieces(text, RAW):
            ok = pieces = True
        n_fail += not ok
        common = {"pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "related_pathology_ids": M["rel"] or None,
                  "specialty": M["spec"], "source_society": M["soc"], "source_document_id": doc_id, "document_title": M["title"],
                  "document_version": M["version"], "publication_date": M["date"], "recommendation_text_language": "fr", **BLANK,
                  "version_tag": M["date"], "supersedes": None, "summary_of_findings_ref": None, "divergences": None,
                  "source_url": URLS[name], "source_page": ", ".join(f"p. {p}" for p in it["pages"]) + " (pages du PDF)",
                  "source_excerpt": " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else ""),
                  "extraction_status": "VERIFIED" if ok else "PARTIALLY_VERIFIED", "licence_note": licence}
        if M["mode"] == "boxed":
            st = strength_of(it["box"])
            rid = f"{doc_id}-{'R' if it['kind'] == 'Recommandation' else 'P'}{it['number'] or k}"
            if any(r["recommendation_id"] == rid for r in recs):
                rid += f"-{k}"  # the source prints the same number twice (Mort fœtale 5.1.3.1)
            recs.append({"recommendation_id": rid, **common,
                         "recommendation_number": f"{it['kind']} {it['number']}" if it["number"] else it["kind"],
                         "guideline_part": it["heading"], "clinical_question": question_for(it),
                         "recommendation_text": text,
                         "statement_type": "absence de recommandation" if st and st.startswith("Absence") else "recommandation",
                         "document_remark": "Encadré du document : « " + " / ".join(it["box"]) + " »" if it["box"] else "Pas d'encadré de gradation imprimé.",
                         "evidence_level": quality_of(it["box"]),
                         "recommendation_grade": st or "Non précisé dans le document",
                         "verification_method": ("Unité « " + it["kind"] + " » du corps du texte (pdfplumber, accents rattachés) ; encadré de gradation copié tel quel ; "
                                                 "texte retrouvé dans l'extraction indépendante pdftotext (accents ignorés)" + (", par morceaux contigus dans l'ordre (tableau ou légende imprimé au milieu)" if pieces else "") + ". " + SYMBOL_NOTE)
                                                if ok else "Texte non retrouvé dans pdftotext : à relire sur le PDF."})
        else:
            note = re.search(r"\)\.?\s+(Voir (?:Fiche|Annexe|Algorithme|le tableau)[^()]*)$", text)
            if note:
                text = text[:note.start(1)].rstrip()
                ok = found(text, RAW) or found_pieces(text, RAW)
                n_fail -= (common["extraction_status"] != "VERIFIED") and ok
                common["extraction_status"] = "VERIFIED" if ok else "PARTIALLY_VERIFIED"
                common["source_excerpt"] = " ".join(text.split()[:25]) + (" ..." if len(text.split()) > 25 else "")
            kinds = [tag_kind(t) for t in it["tags"]]
            grades = list(dict.fromkeys(v for kd, v in kinds if kd == "grade"))
            nps = list(dict.fromkeys(v for kd, v in kinds if kd == "np"))
            remark = []
            if it.get("previous_sentence") and ANAPHOR.match(text):
                remark.append(f"Contexte (phrase précédente du document) : « {it['previous_sentence']} »")
            if note:
                remark.append(f"Renvoi imprimé après la recommandation : « {note.group(1).strip()} »")
            if len(it["tags"]) > 1:
                remark.append("Plusieurs mentions dans la phrase : chacune s'applique à la proposition qu'elle suit (voir le texte).")
            recs.append({"recommendation_id": f"{doc_id}-S{k:03d}", **common,
                         "recommendation_number": f"S{k:03d} (numéro d'ordre attribué à l'extraction)",
                         "guideline_part": it["heading"], "clinical_question": it["heading"], "recommendation_text": text,
                         "statement_type": "recommandation" if grades else "énoncé de niveau de preuve",
                         "document_remark": " ".join(remark) or None,
                         "evidence_level": (" ; ".join(nps) + " (niveau de preuve des données citées dans la phrase)") if nps else None,
                         "recommendation_grade": " ; ".join(grades) if grades else "Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation",
                         "verification_method": ("Phrase du corps du texte (pdfplumber, accents rattachés) ; mention de grade ou de NP lue telle qu'imprimée ; "
                                                 "phrase retrouvée dans l'extraction indépendante pdftotext (accents ignorés)" + (", par morceaux contigus dans l'ordre (tableau ou légende imprimé au milieu)" if pieces else "") + ". " + SYMBOL_NOTE)
                                                if ok else "Phrase non retrouvée dans pdftotext : à relire sur le PDF."})
    if neg_ok is None:
        probe = next(r["recommendation_text"] for r in recs if re.search(r"\d", r["recommendation_text"]))
        negs = [re.sub(r"\d+", lambda m: str(int(m.group(0)) + 3), probe, count=1), probe.replace("recommandé", "déconseillé", 1),
                probe.replace(" est ", " n'est pas ", 1)]
        neg_ok = all(not found(x, RAW) for x in negs if x != probe)
    failed = []
    for t in json.load(open(os.path.join(batch, f"{name}.gofs.txt.tables.json"), encoding="utf-8")) + P.get("unruled_tables", []):
        failed.append({"source_document_id": doc_id, "element": "Tableau : " + (t.get("caption") or "(légende non lue)"),
                       "source_page": f"p. {t['page']}", "status": "PARTIALLY_VERIFIED",
                       "reason": "Tableau non transcrit (retiré du texte courant pour ne pas le couper).", "source_url": URLS[name]})
    # chunks: consecutive records of the same question / section
    chunks, groups = [], []
    for r in recs:
        key = r["clinical_question"]
        if groups and groups[-1][0] == key and sum(len(x["recommendation_text"]) for x in groups[-1][1]) < 2200:
            groups[-1][1].append(r)
        else:
            groups.append((key, [r]))
    for ci, (q, items) in enumerate(groups, 1):
        lines = [f"{M['soc']} {M['date'][:4]} - {M['title'].split(' :')[0]} - {q or 'Texte'}."]
        for r in items:
            if M["mode"] == "boxed":
                lab = r["recommendation_grade"].replace(" (GRADE)", "") + (" ; " + r["evidence_level"].replace(" (GRADE)", "") if r["evidence_level"] else "")
                lines.append(f"- {r['recommendation_number']} [{lab}] : {r['recommendation_text']}")
            else:
                lab = r["recommendation_grade"] if r["statement_type"] == "recommandation" else "Énoncé de preuve"
                lines.append(f"- [{lab}] {r['recommendation_text']}")
        pages = sorted({int(x) for r in items for x in re.findall(r"p\. (\d+)", r["source_page"])})
        chunks.append({"chunk_id": f"{doc_id}-K{ci:02d}", "chunk_type": "recommendation_group", "text": "\n".join(lines),
                       "source_society": M["soc"], "source_document_id": doc_id, "document_title": M["title"],
                       "document_version": M["version"], "publication_date": M["date"], "source_url": URLS[name],
                       "source_page": ", ".join(f"p. {p}" for p in pages), "domain": M["spec"], "specialty": M["spec"],
                       "pathology_id": M["pid"], "pathology_name": NAMES[M["pid"]], "recommendation_ids": [r["recommendation_id"] for r in items],
                       "clinical_question": q, "language": "fr",
                       "extraction_status": "VERIFIED" if all(r["extraction_status"] == "VERIFIED" for r in items) else "PARTIALLY_VERIFIED"})
    conv = ({"note": ("Méthode GRADE : la force de la recommandation (forte, faible) et la qualité de la preuve (élevée, modérée, "
                      "basse ou faible, très basse ou très faible) sont imprimées séparément dans l'encadré de chaque recommandation ; "
                      "« Avis d'experts » / « Accord professionnel » = proposition sans gradation GRADE. Libellés recopiés tels qu'imprimés.")}
            if M["mode"] == "boxed" else
            {"note": ("Grades A, B, C et avis/accord d'experts pour la force des recommandations ; niveaux de preuve NP1 à NP4 pour les "
                      "données (gradation HAS). Les définitions ne sont pas reproduites ici. Un grade n'est pas un niveau de preuve.")})
    src = {"source_document_id": doc_id, "source_society": M["soc"], "document_title": M["title"], "document_version": M["version"],
           "publication_date": M["date"], "source_url": URLS[name], "landing_url": "https://cngof.fr/rpc/", "access_date": ACCESS,
           "sha256": sha, "language": "fr", "status": "listé sur cngof.fr/rpc au 19/11/2026", "supersedes": None,
           "referential_annex_a_entry": f"Document cité par le référentiel HawaeMD : {M['ref']}", "strength_convention": conv,
           "pathology_ids": sorted({M["pid"], *M["rel"]}),
           "counts": {"records": len(recs), "by_grade": dict(Counter(r["recommendation_grade"] for r in recs)),
                      "tables_not_transcribed": len(failed), "not_verified": n_fail, "chunks": len(chunks)},
           "scope_note": "Corps du texte seulement (le résumé en tête reprend les mêmes recommandations). " + SYMBOL_NOTE,
           "licence_note": licence, "extraction_status": "VERIFIED" if n_fail == 0 else "PARTIALLY_VERIFIED"}
    report[doc_id] = src["counts"]
    all_recs += recs; all_chunks += chunks; all_src.append(src); all_failed += failed

# the CFE on abnormal cervical cytology (17 decision trees, figures) is built by build_cngof_col_trees_2025.py

print(json.dumps(report, ensure_ascii=False, indent=1))
print("témoin négatif rejeté :", neg_ok, "| total", len(all_recs), "enregistrements,", len(all_chunks), "chunks")
for r in all_recs:
    if r["extraction_status"] != "VERIFIED":
        print("NON VÉRIFIÉ", r["recommendation_id"], r["source_page"], "|", r["recommendation_text"][:160])
if DRY:
    sys.exit(0)
ids = {s["source_document_id"] for s in all_src}


def upsert(fname, rows):
    path = os.path.join(out_dir, fname)
    keep = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and json.loads(l).get("source_document_id") not in ids] \
        if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for l in keep:
            f.write(l + "\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


upsert("recommendations.jsonl", all_recs)
upsert("clinical_chunks.jsonl", all_chunks)
upsert("source_documents.jsonl", all_src)
upsert("failed_extractions.jsonl", all_failed)
print("écrit")
