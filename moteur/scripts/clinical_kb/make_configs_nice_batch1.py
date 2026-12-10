"""Write config_nice_<code>.json for the 1st batch of NICE guidelines cited by the HawaeMD referential for pathologies
that had no clinical content yet (2026-11-19).

Usage: python -I make_configs_nice_batch1.py <batch_dir> <pathologies_jsonl> <out_dir_for_configs>

Title, publication / last-update dates and page count are read from the PDF text (page 1); the section -> referential
pathology mapping (primary id, related ids) is the only editorial choice and is written below.
"""
import json, os, re, sys
from collections import Counter

batch, patho, out = sys.argv[1:4]
PN = {json.loads(l)["id"]: json.loads(l)["title"] for l in open(patho, encoding="utf-8")}
REF = {json.loads(l)["id"]: json.loads(l) for l in open(patho, encoding="utf-8")}
OB, GY = ("Obstétrique", "Obstétrique"), ("Gynécologie", "Gynécologie")
M = {  # code: (domain/specialty, default (primary, related), {section: (primary, related)})
    "NG126": (OB, ("OB-14", ["OB-16"]), {"1.5": ("OB-16", ["OB-14"]), "1.6": ("OB-14", []), "1.7": ("OB-16", []), "1.8": ("OB-16", ["OB-14"]),
                                         **{s: ("OB-14", []) for s in ("1.9", "1.10", "1.11", "1.12")},
                                         **{s: ("OB-16", []) for s in ("1.13", "1.14", "1.15", "1.16", "1.17")},
                                         "1.18": ("OB-14", ["OB-16", "OB-56"])}),
    "NG25": (OB, ("OB-57", []), {"1.1": ("OB-57", ["OB-59"]), "1.2": ("OB-58", []), "1.3": ("OB-59", []), "1.4": ("OB-59", []), "1.5": ("OB-59", ["OB-47"]),
                                 "1.6": ("OB-58", ["OB-57"]), "1.9": ("OB-60", ["OB-57"]), "1.10": ("OB-60", ["OB-57"]), "1.11": ("OB-57", ["OB-47"]),
                                 "1.12": ("OB-57", ["OB-64"])}),
    "NG235": (OB, ("OB-61", []), {"1.6": ("OB-72", ["OB-61"]), "1.7": ("OB-61", ["OB-59"]), "1.8": ("OB-61", ["OB-62"]),
                                  "1.9": ("OB-61", ["OB-62", "OB-67", "OB-70"]), "1.10": ("OB-73", ["OB-61", "OB-74"]), "1.12": ("OB-77", ["OB-61", "OB-70"])}),
    "NG207": (OB, ("OB-63", []), {"1.2": ("OB-63", ["OB-54"])}),
    "NG229": (OB, ("OB-64", ["OB-61"]), {}),
    "NG192": (OB, ("OB-68", []), {"1.8": ("OB-69", ["OB-68"])}),
    "NG88": (GY, ("GY-01", ["GY-11"]), {}),
    "NG123": (GY, ("GY-36", ["GY-37"]), {s: ("GY-36", []) for s in ("1.3", "1.4", "1.5")} | {s: ("GY-37", []) for s in ("1.6", "1.7", "1.8")}),
    "NG73": (GY, ("GY-16", []), {}),
    "NG201": (OB, ("OB-02", []), {}),
    "CG192": (OB, ("OB-37", []), {}),
    "NG194": (OB, ("OB-77", []), {"1.1": ("OB-77", ["OB-79"]), "1.2": ("OB-77", ["OB-79"]), "1.5": ("OB-78", ["OB-77"])}),
}
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September",
                                      "October", "November", "December"], 1)}
iso = lambda d: "%s-%02d-%02d" % (d.split()[2], MONTHS[d.split()[1]], int(d.split()[0]))
urls = dict(l.split() for l in open(os.path.join(batch, "urls.txt"), encoding="utf-8") if l.strip())
for code, ((domain, specialty), default, special) in M.items():
    c = code.lower()
    pages = open(os.path.join(batch, c + ".raw.txt"), encoding="utf-8").read().split("\f")
    p1 = pages[0]
    title = re.split(r"\n(?:NICE guideline|Clinical guideline)", p1)[0].replace("\n", " ").strip()
    pub = re.search(r"Published:? ?(\d{1,2} \w+ \d{4})", p1).group(1)
    upd = re.search(r"Last updated:? ?(\d{1,2} \w+ \d{4})", p1)
    upd = upd.group(1) if upd else None
    parsed = json.load(open(os.path.join(batch, c + ".parsed.json"), encoding="utf-8"))
    tags = Counter(r.get("tag") for r in parsed["recommendations"])
    years = sorted({y for t in tags if t for y in re.findall(r"\d{4}", t)})
    ver_year = (upd or pub).split()[2]
    doc_id = "NICE-%s-%s" % (code, ver_year)
    cited = [(p["id"], d["text"]) for p in REF.values() for d in p["documents"] if re.search(r"\b%s\b" % code, d["text"])]
    secs = parsed["toc_sections"]
    sp = {s: list(special.get(s, default)) for s in secs}
    ids = sorted({x for v in sp.values() for x in [v[0]] + v[1]})
    cfg = {
        "doc_id": doc_id, "code": code, "short_name": "NICE %s (%s%s)" % (code, pub.split()[2], ", mise à jour %s" % ver_year if upd else ""),
        "source_society": "NICE", "document_title": "%s (NICE guideline %s)" % (title, code) if code.startswith("NG") else "%s (NICE clinical guideline %s)" % (title, code),
        "document_version": "%s, publiée le %s%s (PDF NICE, %d p.)" % (code, pub, ", dernière mise à jour le %s" % upd if upd else "", len([p for p in pages if p.strip()])),
        "publication_date": iso(upd or pub), "pages_total": len([p for p in pages if p.strip()]), "access_date": "2026-11-16",
        "current_year": ver_year, "review_tags": [y for y in years if int(y) >= int(pub.split()[2])],
        "specialty": specialty, "domain": domain, "source_url": urls[c],
        "landing_url": "https://www.nice.org.uk/guidance/%s/chapter/Recommendations" % c,
        "supersedes": None,
        "referential_annex_a_entry": "Document cité par le référentiel HawaeMD : " + " ; ".join("%s « %s »" % x for x in cited) if cited else None,
        "licence_note": "© NICE %s ; licence détenue par le projet HawaeMD (clinical_review.json)." % ver_year,
        "pathology_names": {i: PN[i] for i in ids}, "section_pathology": sp,
        "struct": {}, "divergences": {}, "cross_reference_sections": {}, "removed_sections": {},
    }
    json.dump(cfg, open(os.path.join(out, "config_nice_%s.json" % c), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(doc_id, "|", title[:60], "|", pub, "->", upd, "| years", cfg["review_tags"], "| cited by", [x[0] for x in cited])
