# -*- coding: utf-8 -*-
"""Validateur « vérification des sources » : le contenu extrait doit être cohérent avec ce que le
document déclare lui-même, et retrouvable dans une seconde extraction indépendante du PDF."""
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from typing import Dict, List

from .schema import PATHOLOGY_SCHEMA, SOCIETY_SCHEMA, check
from .textnorm import clean_spaces, fold, tokens

PREFIX_TO_PART = {"OB": "1", "GY": "2", "ON": "3", "PM": "4", "EC": "5"}
COLUMN_HEADER_WORDS = "ID Pathologie / thème Sociétés sources Documents de référence à intégrer Prio."
XREF_RE = re.compile(r"\b(?:OB|GY|ON|PM|EC)-\d{2}\b")


class Report:
    def __init__(self):
        self.checks: List[dict] = []

    def add(self, name: str, ok: bool, detail: str = "", severity: str = "error"):
        self.checks.append({"name": name, "ok": bool(ok), "severity": severity, "detail": detail})

    @property
    def ok(self) -> bool:
        return all(c["ok"] for c in self.checks if c["severity"] == "error")

    def as_dict(self) -> dict:
        errs = [c for c in self.checks if not c["ok"] and c["severity"] == "error"]
        warns = [c for c in self.checks if not c["ok"] and c["severity"] == "warning"]
        return {"ok": self.ok, "checks_total": len(self.checks), "errors": len(errs), "warnings": len(warns),
                "checks": self.checks}


def independent_page_texts(pdf_path: str) -> Dict[int, str]:
    """Seconde extraction du texte, indépendante de pdfplumber (poppler `pdftotext -raw`, sinon pypdf)."""
    texts: Dict[int, str] = {}
    exe = shutil.which("pdftotext")
    if exe:
        out = subprocess.run([exe, "-raw", "-enc", "UTF-8", pdf_path, "-"], capture_output=True, check=True).stdout
        for i, chunk in enumerate(out.decode("utf-8").split("\f"), start=1):
            if chunk.strip():
                texts[i] = chunk
        return texts
    from pypdf import PdfReader  # repli
    for i, p in enumerate(PdfReader(pdf_path).pages, start=1):
        texts[i] = p.extract_text() or ""
    return texts


def _norm(s: str) -> str:
    return clean_spaces(s).replace("\u2019", "'")


def validate(parsed: dict, pdf_path: str = None, deep: bool = True) -> dict:
    R = Report()
    P = parsed["pathologies"]
    soc = {s["acronym"]: s for s in parsed["societies"]}
    toc = parsed["toc"]
    declared = parsed["declared"]
    ids = [e["id"] for e in P]

    # ---- 1. effectifs déclarés par le document lui-même
    R.add("effectif_pathologies = déclaré (sommaire)", len(P) == declared.get("entries"),
          "%d extraites / %s déclarées" % (len(P), declared.get("entries")))
    R.add("effectif_pathologies = déclaré (couverture)", len(P) == declared.get("cover_pathologies"),
          "%d / %s" % (len(P), declared.get("cover_pathologies")))
    R.add("effectif_sociétés = déclaré (glossaire)", len(soc) == declared.get("societies") == declared.get("cover_societies"),
          "%d / %s / %s" % (len(soc), declared.get("societies"), declared.get("cover_societies")))
    R.add("identifiants uniques", len(ids) == len(set(ids)), "%d ids, %d distincts" % (len(ids), len(set(ids))))
    R.add("sociétés uniques", len(soc) == len(parsed["societies"]))

    # ---- 2. parties et sections vs sommaire
    by_prefix = defaultdict(list)
    for i in ids:
        by_prefix[i[:2]].append(int(i[3:]))
    for part in toc["parts"]:
        pref = next(k for k, v in PREFIX_TO_PART.items() if v == part["num"])
        nums = sorted(by_prefix[pref])
        R.add("partie %s : effectif et continuité des identifiants" % part["num"],
              len(nums) == part["count"] and nums == list(range(1, part["count"] + 1)),
              "%d extraits / %d au sommaire" % (len(nums), part["count"]))
    toc_sec = {s["code"]: s for s in toc["sections"]}
    per_section = Counter(e["section_code"] for e in P)
    first_page = {}
    for b in parsed["section_banners"]:
        first_page.setdefault(b["code"], b["page"])
    R.add("sections : 22 au sommaire, toutes retrouvées", set(toc_sec) == set(per_section),
          "écart : %s" % sorted(set(toc_sec) ^ set(per_section)))
    for code, s in toc_sec.items():
        R.add("section %s : effectif et page de début" % code,
              per_section.get(code) == s["count"] and first_page.get(code) == s["page"],
              "%s extraites/%d au sommaire ; page %s/%d" % (per_section.get(code), s["count"], first_page.get(code), s["page"]))
    bad_prefix = [e["id"] for e in P if not e["section_code"].startswith(e["id"][:2]) and e["section_code"] not in ("PM", "EC")]
    R.add("préfixe d'identifiant cohérent avec la section", not bad_prefix, str(bad_prefix))
    bad_pivots = {}
    for code, s in toc_sec.items():
        banners = [b for b in parsed["section_banners"] if b["code"] == code]
        if any(b["pivots"] != s["pivots"] or b["title"] != s["title"] for b in banners):
            bad_pivots[code] = "bandeau ≠ sommaire"
    R.add("bandeaux de section = lignes du sommaire (titre, pivots)", not bad_pivots, str(bad_pivots))

    # ---- 3. légende chiffrée
    prio = Counter(e["priority"] for e in P)
    for k in (1, 2, 3):
        R.add("priorité P%d = légende" % k, prio.get(k) == declared.get("priority_P%d" % k),
              "%s extraites / %s déclarées" % (prio.get(k), declared.get("priority_P%d" % k)))
    verified = sum(1 for e in P for d in e["documents"] if d["verified_2024_2026"])
    R.add("documents ▲ = légende", verified == declared.get("verified_documents"),
          "%d extraits / %s déclarés" % (verified, declared.get("verified_documents")))

    # ---- 3 bis. conformité au schéma JSON normalisé
    bad_schema = [(e["id"], err) for e in P for err in check(PATHOLOGY_SCHEMA, e)][:5]
    bad_schema += [(sc["id"], err) for sc in parsed["societies"] for err in check(SOCIETY_SCHEMA, sc)][:5]
    R.add("schéma JSON normalisé respecté par toutes les fiches et toutes les sociétés", not bad_schema, str(bad_schema))

    # ---- 4. complétude des champs
    incomplete = [e["id"] for e in P if not (e["title"] and e["scope"] and e["primary_sources"] and e["documents"]
                                             and e["priority"] in (1, 2, 3) and e["page"])]
    R.add("champs obligatoires renseignés (titre, périmètre, source principale, documents, priorité)", not incomplete, str(incomplete))
    R.add("chaque document a un texte non vide", all(d["text"] for e in P for d in e["documents"]))

    # ---- 5. fermeture des acronymes
    used = set()
    unknown = defaultdict(list)
    for e in P:
        for a in e["primary_sources"] + e["complementary_sources"]:
            used.add(a)
            if a not in soc:
                unknown[a].append(e["id"])
    R.add("toute société citée est définie dans le glossaire", not unknown, str(dict(unknown)))
    R.add("toute société du glossaire est citée au moins une fois", set(soc) == used,
          "non citées : %s" % sorted(set(soc) - used))
    piv_unknown = set()
    for b in parsed["section_banners"]:
        for p in b["pivots"]:
            for tok in re.split(r"[/]", p):
                if tok not in soc:
                    piv_unknown.add(tok)
    R.add("pivots des sections : acronymes définis dans le glossaire", not piv_unknown,
          "non définis dans le glossaire (incohérence du document) : %s" % sorted(piv_unknown), severity="warning")
    # références croisées
    xref_bad = []
    for e in P:
        for txt in [d["text"] for d in e["documents"]] + [e["scope"]]:
            for ref in XREF_RE.findall(txt):
                if ref not in set(ids):
                    xref_bad.append((e["id"], ref))
    R.add("références croisées entre fiches (ex. « voir ON-09 ») valides", not xref_bad, str(xref_bad))

    # ---- 6. anomalies de mise en forme détectées à l'extraction
    carets = [a for a in parsed["anomalies"] if a["kind"] == "residual_caret"]
    other = [a for a in parsed["anomalies"] if a["kind"] != "residual_caret"]
    R.add("aucune ligne illisible à l'extraction", not other, str(other[:5]))
    R.add("marqueurs résiduels « ^ » dans le texte du document", not carets,
          "%d occurrences : %s" % (len(carets), sorted({(a["id"], a["page"]) for a in carets})), severity="warning")
    R.add("aucune page sans contenu dans le document", not parsed.get("blank_pages"),
          "pages vides : %s" % parsed.get("blank_pages"), severity="warning")

    # ---- 7. glossaire, annexes
    R.add("glossaire : portée de chaque ligne = bandeau de portée",
          not any(a["kind"] == "glossary_scope_mismatch" for a in parsed["anomalies"]))
    R.add("annexe A : 25 règles de version", len(parsed["versions"]) == 25, str(len(parsed["versions"])), "warning")
    R.add("annexe A : statut lisible pour chaque règle",
          all(v["status"] in ("Vérifié", "À reconfirmer") for v in parsed["versions"]),
          str(Counter(v["status"] for v in parsed["versions"])))

    # ---- 8. traçabilité : seconde extraction indépendante (poppler)
    if deep and pdf_path:
        raw = independent_page_texts(pdf_path)
        norm_pages = {p: _norm(t) for p, t in raw.items()}
        misses = []
        for e in P:
            page = norm_pages.get(e["page"], "")
            fields = [e["id"], e["title"], e["scope"], " · ".join(e["primary_sources"])]
            fields += [d["text_raw"] for d in e["documents"]]
            for f in fields:
                if _norm(f) not in page:
                    misses.append((e["id"], f[:70]))
        R.add("traçabilité : chaque champ d'une pathologie est retrouvé tel quel dans la page du PDF (extraction indépendante)",
              not misses, "%d écarts : %s" % (len(misses), misses[:5]))
        miss_s = [s["acronym"] for s in parsed["societies"]
                  if _norm(s["name"]) not in norm_pages.get(s["page"], "") or _norm(s["usage"]) not in norm_pages.get(s["page"], "")]
        R.add("traçabilité : chaque ligne du glossaire est retrouvée dans la page du PDF", not miss_s, str(miss_s[:5]))
        miss_a = []
        for rec, fields in ([(v, ("theme", "old_reference", "preferred_reference")) for v in parsed["versions"]]
                            + [(m, ("field", "content", "example")) for m in parsed["metafields"]]
                            + [(t, ("category", "source", "usage")) for t in parsed["transversal"]]):
            for f in fields:
                if rec[f] and _norm(rec[f]) not in norm_pages.get(rec["page"], ""):
                    miss_a.append((rec["id"], f))
        R.add("traçabilité : lignes d'annexes retrouvées dans la page du PDF", not miss_a, str(miss_a[:5]))
        miss_n = [n["id"] for n in parsed["notes"] if _norm(n["text"]) not in norm_pages.get(n["page"], "")]
        R.add("traçabilité : notes et encadrés retrouvés dans la page du PDF", not miss_n, str(miss_n[:5]))
        # complétude inverse : aucun mot du PDF (pages de pathologies) n'est perdu à l'extraction
        left = _leftover_tokens(parsed, norm_pages)
        R.add("complétude : aucun mot des tableaux de pathologies n'est omis ou mal affecté", not left,
              "écarts : %s" % dict(list(left.items())[:8]))
    return R.as_dict()


def _leftover_tokens(parsed: dict, norm_pages: Dict[int, str]) -> Dict[str, int]:
    """Mots présents dans la 2e extraction mais absents des enregistrements (hors en-têtes/pieds de page)."""
    P_by_page = defaultdict(list)
    for e in parsed["pathologies"]:
        P_by_page[e["page"]].append(e)
    banners_by_page = defaultdict(list)
    for b in parsed["section_banners"]:
        banners_by_page[b["page"]].append(b)
    parts_by_page = {p["page"]: p for p in parsed["parts"]}
    total: Counter = Counter()
    for page, ents in P_by_page.items():
        raw = Counter(tokens(norm_pages.get(page, "")))
        acc: Counter = Counter()
        for e in ents:
            acc.update(tokens(" ".join([e["id"], e["title"], e["scope"], "Compl.", " ".join(e["primary_sources"]),
                                        " ".join(e["complementary_sources"]), "P%d" % e["priority"]]
                                       + [d["text_raw"] for d in e["documents"]])))
        for b in banners_by_page[page]:
            acc.update(tokens(" ".join([b["code"], b["title"], "Pivots", " ".join(b["pivots"]), COLUMN_HEADER_WORDS])))
        if page in parts_by_page:
            p = parts_by_page[page]
            acc.update(tokens("PARTIE %s %s %s %s entrées" % (p["num"], p["title"], p["subtitle"], p["count"])))
        # en-tête et pied de page constants (identiques sur toutes les pages)
        acc.update(tokens("HawaeMD Référentiel des pathologies et des sociétés savantes sources du RAG Version 1.0 "
                          "27 octobre 2026 Document de travail titres et versions à vérifier sur les sites officiels "
                          "avant ingestion Ne constitue pas une recommandation clinique %d %d" % (page, parsed["source"]["pages"])))
        for t, n in (raw - acc).items():
            total[t] += n
    return dict(total)
