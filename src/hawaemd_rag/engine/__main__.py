# -*- coding: utf-8 -*-
"""Ligne de commande du moteur clinique.

  PYTHONPATH=src python -m hawaemd_rag.engine check                       # chargement, ancrage, tables des scores
  PYTHONPATH=src python -m hawaemd_rag.engine test-rules                  # cas de test embarqués dans les règles
  PYTHONPATH=src python -m hawaemd_rag.engine assess cas.json [--strict] [--previous ancienne.json] [--audit audit.jsonl]
  PYTHONPATH=src python -m hawaemd_rag.engine sign-rule OB-HTA-SEV-001 --reviewer "Dr X"   # signature du relecteur
  PYTHONPATH=src python -m hawaemd_rag.engine metrics audit.jsonl
  PYTHONPATH=src python -m hawaemd_rag.engine history OB-HTA-SEV-001          # versions successives (git)
  PYTHONPATH=src python -m hawaemd_rag.engine assess cas.json --rules-rev caaa369   # règles d'une révision passée
  PYTHONPATH=src python -m hawaemd_rag.engine coverage [--out docs/clinical_engine/COUVERTURE.md]
  PYTHONPATH=src python -m hawaemd_rag.engine serve [--port 8766] [--strict]   # API HTTP locale
  PYTHONPATH=src python -m hawaemd_rag.engine schemas [--out dossier]          # contrats JSON Schema
"""
import argparse
import datetime as dt
import json
import os
import sys
from collections import Counter

from .audit import metrics
from .context import DEFAULT_DIR
from .engine import ClinicalEngine, diff_assessments
from .rules import content_sha256

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CLINICAL = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")


def _engine(a, strict=False):
    kw = {}
    if getattr(a, "rules_rev", None):
        from .versioning import materialize
        a._rules_source = materialize(a.rules_rev)
        kw["base_dir"] = a._rules_source["dir"]
    return ClinicalEngine.from_dirs(CLINICAL, include_pending=not strict, audit_path=getattr(a, "audit", None), **kw)


def cmd_check(a):
    e = _engine(a)
    rep = {"rules_loaded": [(r["rule_id"], r["version"], r["_effective_status"]) for r in e.repo.rules],
           "rules_rejected": e.repo.rejected, "score_source_errors": e.score_source_errors,
           "presentations_loaded": [(p["presentation_id"], p["version"], p["_effective_status"]) for p in e.ddx.presentations],
           "presentations_rejected": e.ddx.rejected,
           "dosing_loaded": [(d["dose_id"], d["version"], d["_effective_status"]) for d in e.dosing.entries],
           "dosing_rejected": e.dosing.rejected,
           "ruleset_sha256": e.repo.ruleset_sha256}
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 1 if e.repo.rejected or e.score_source_errors or e.ddx.rejected or e.dosing.rejected else 0


def cmd_test_rules(a):
    e = _engine(a)
    from .differential import run_tests
    res = e.run_rule_tests() + [dict(r, rule_id=r["presentation_id"], expected="voir le fichier", got="conforme" if r["ok"] else "écart")
                                for r in run_tests(e.ddx, e.vd, e.sources)]
    for r in res:
        print("%s  %-22s %-45s attendu=%-14s obtenu=%s" % ("OK  " if r["ok"] else "ÉCHEC", r["rule_id"], r["test"][:45],
                                                          r["expected"], r["got"]))
    bad = [r for r in res if not r["ok"]]
    print("%d/%d cas conformes" % (len(res) - len(bad), len(res)))
    return 1 if bad else 0


def cmd_assess(a):
    with open(a.file, encoding="utf-8") as f:
        data = json.load(f)
    out = _engine(a, a.strict).assess(data, role=a.role)
    if getattr(a, "_rules_source", None):
        import shutil
        out["engine"]["rules_source"] = {k: v for k, v in a._rules_source.items() if k != "dir"}
        shutil.rmtree(a._rules_source["dir"], ignore_errors=True)
    if a.previous:
        with open(a.previous, encoding="utf-8") as f:
            out["reassessment"] = diff_assessments(json.load(f), out)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_sign(a):
    """Signature d'une règle (ou d'une présentation DDX-…) par le relecteur clinique : statut validated lié à
    l'empreinte du contenu actuel."""
    is_ddx = a.rule_id.startswith("DDX-")
    is_dose = a.rule_id.startswith("DOSE-")
    folder, list_key, id_key = (("presentations", "presentations", "presentation_id") if is_ddx else
                                ("dosing", "entries", "dose_id") if is_dose else ("rules", "rules", "rule_id"))
    rules_dir = os.path.join(DEFAULT_DIR, folder)
    for fn in sorted(os.listdir(rules_dir)):
        path = os.path.join(rules_dir, fn)
        if not fn.endswith(".json"):
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for r in data[list_key]:
            if r[id_key] == a.rule_id:
                e = _engine(a)
                loaded = ({p["presentation_id"] for p in e.ddx.presentations} if is_ddx else
                          {d["dose_id"] for d in e.dosing.entries} if is_dose else set(e.repo.by_id))
                if a.rule_id not in loaded:
                    print("Élément refusé au chargement : corriger avant de signer.", file=sys.stderr)
                    return 1
                r.update(status="validated", reviewer=a.reviewer, reviewed_at=dt.date.today().isoformat(),
                         validated_sha256=content_sha256(r), review_note=a.note)
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                    f.write("\n")
                print("Règle %s signée par %s (empreinte %s)." % (a.rule_id, a.reviewer, r["validated_sha256"][:16]))
                return 0
    print("Règle inconnue : %s" % a.rule_id, file=sys.stderr)
    return 1


def cmd_history(a):
    """Historique git d'une règle ou d'une présentation : versions, statuts, relecteur, empreinte du contenu."""
    from .versioning import history
    rows = history(a.rule_id)
    if not rows:
        print("Aucune version trouvée pour %s." % a.rule_id, file=sys.stderr)
        return 1
    for r in rows:
        print("%s  %s  v%-7s %-19s %-12s %s  %s" % (r["commit"], r["date"], r["version"], r["status"],
                                                    r["reviewed_at"] or "-", r["content_sha256"], r["subject"][:60]))
    return 0


def cmd_regression(a):
    """Suite de non-régression : compare les évaluations des cas de référence au résultat attendu enregistré."""
    from .regression import REGRESSION_FILE, run, update
    e = _engine(a)
    if a.update:
        n = update(e)
        print("%d cas de référence enregistrés dans %s (à relire avant commit)." % (n, REGRESSION_FILE))
        return 0
    diffs = run(e)
    for d in diffs:
        print("ÉCART  %s : %s" % (d["case"], json.dumps(d["diff"], ensure_ascii=False)[:400]))
    print("%s" % ("aucun écart" if not diffs else "%d cas en écart" % len(diffs)))
    return 1 if diffs else 0


def cmd_metrics(a):
    print(json.dumps(metrics(a.file), ensure_ascii=False, indent=2))
    return 0


def cmd_coverage(a):
    """Couverture par fiche du référentiel (taxonomie des 169 pathologies) : sources vérifiées vs règles encodées."""
    from .scores import REGISTRY
    e = _engine(a)
    paths = [json.loads(l) for l in open(os.path.join(ROOT, "data", "kb", "pathologies.jsonl"), encoding="utf-8")]
    recs, chunks = Counter(), Counter()
    for r in e.sources.ckb.recs:
        if r["extraction_status"] == "VERIFIED":
            recs.update({r["pathology_id"], *(r.get("related_pathology_ids") or [])})
    for c in e.sources.ckb.chunks:
        chunks.update({c.get("pathology_id"), *(c.get("related_pathology_ids") or [])})
    rules = Counter(pid for r in e.repo.rules for pid in r["pathology_ids"])
    score_p = Counter(e.sources.get(s["source_ref"])["pathology_id"] for s in REGISTRY)
    from .scores import effective_status
    pending = Counter(pid for r in e.repo.rules if r["_effective_status"] != "validated" for pid in r["pathology_ids"])
    pending.update(e.sources.get(s["source_ref"])["pathology_id"] for s in REGISTRY if effective_status(s) != "validated")
    lines = ["# Couverture du moteur clinique par fiche du référentiel", "",
             "Généré par `python -m hawaemd_rag.engine coverage` le %s. Recommandations = recommandations VERIFIED de la "
             "base clinique rattachées à la fiche (principale ou liée) ; chunks = passages de la base ; règles / scores = "
             "logique exécutable encodée dans le moteur." % dt.date.today(),
             "", "| Fiche | Intitulé | Partie | Recommandations vérifiées | Chunks | Règles | Scores | Statut moteur |",
             "|---|---|---|---|---|---|---|---|"]
    tot = Counter()
    for p in paths:
        n_rules, n_scores = rules[p["id"]], score_p[p["id"]]
        status = ("règles/scores en attente de validation" if pending[p["id"]] else "règles/scores validés") if (n_rules or n_scores) else (
            "MISSING (sources disponibles, aucune règle)" if (recs[p["id"]] or chunks[p["id"]]) else "MISSING (aucune source)")
        tot[status] += 1
        lines.append("| %s | %s | %s | %d | %d | %d | %d | %s |" % (p["id"], p["title"], p["part_title"], recs[p["id"]],
                                                                  chunks[p["id"]], n_rules, n_scores, status))
    lines += ["", "Synthèse : " + " ; ".join("%s : %d" % kv for kv in sorted(tot.items()))]
    text = "\n".join(lines) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("écrit : %s (%s)" % (a.out, dict(tot)))
    else:
        print(text)
    return 0


def cmd_schemas(a):
    """Exporte les contrats JSON Schema (intégrateurs : interface, FHIR, LLM)."""
    from . import contracts as C
    out = a.out or os.path.join(ROOT, "docs", "clinical_engine", "schemas")
    os.makedirs(out, exist_ok=True)
    for name, sch in (("case", C.CASE_SCHEMA), ("observation", C.OBSERVATION_SCHEMA), ("rule", C.RULE_SCHEMA),
                      ("assessment", C.ASSESSMENT_SCHEMA), ("presentation", C.PRESENTATION_SCHEMA)):
        doc = dict({"$schema": "http://json-schema.org/draft-07/schema#", "$id": "hawaemd/engine/%s.schema.json" % name},
                   **{k: v for k, v in sch.items() if k != "allowUnderscoreKeys"})
        with open(os.path.join(out, "%s.schema.json" % name), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print("schémas écrits dans %s" % out)
    return 0


def cmd_serve(a):
    from ..server import serve
    from ..service import RagService
    token = os.environ.get("HAWAEMD_ENGINE_TOKEN", "").strip() or None
    if token is not None and len(token) < 32:
        print("HAWAEMD_ENGINE_TOKEN trop court (32 caractères au moins).", file=sys.stderr)
        return 2
    if token is None and (a.strict or a.host not in ("127.0.0.1", "localhost", "::1")):
        # Production (--strict) ou écoute hors de la machine : jamais sans jeton de service.
        print("HAWAEMD_ENGINE_TOKEN requis avec --strict ou une écoute hors de 127.0.0.1.", file=sys.stderr)
        return 2
    svc = RagService.from_dir(os.path.join(ROOT, "data", "kb"), clinical_dir=CLINICAL)
    eng = ClinicalEngine(svc.clinical, include_pending=not a.strict, audit_path=a.audit)
    # Aucun en-tête CORS : seul le serveur Next.js appelle le moteur, jamais un navigateur.
    serve(svc, a.host, a.port, engine=eng, engine_role=a.role, allow_origin=None, engine_token=token)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m hawaemd_rag.engine", description="Moteur clinique déterministe HawaeMD")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("test-rules").set_defaults(fn=cmd_test_rules)
    s = sub.add_parser("assess")
    s.add_argument("file"); s.add_argument("--strict", action="store_true", help="seules les règles signées sont actives")
    s.add_argument("--previous", help="évaluation précédente (JSON) pour la réévaluation")
    s.add_argument("--audit", help="journal d'audit JSONL"); s.add_argument("--role", default="physician")
    s.add_argument("--rules-rev", help="évaluer avec les règles d'une révision git (retour arrière reproductible)")
    s.set_defaults(fn=cmd_assess)
    g = sub.add_parser("sign-rule")
    g.add_argument("rule_id"); g.add_argument("--reviewer", required=True); g.add_argument("--note")
    g.set_defaults(fn=cmd_sign)
    m = sub.add_parser("metrics"); m.add_argument("file"); m.set_defaults(fn=cmd_metrics)
    rg = sub.add_parser("regression", help="suite de non-régression des cas de référence")
    rg.add_argument("--update", action="store_true", help="réenregistrer les résultats attendus"); rg.set_defaults(fn=cmd_regression)
    hi = sub.add_parser("history", help="historique des versions d'une règle ou d'une présentation")
    hi.add_argument("rule_id"); hi.set_defaults(fn=cmd_history)
    c = sub.add_parser("coverage"); c.add_argument("--out"); c.set_defaults(fn=cmd_coverage)
    sc = sub.add_parser("schemas", help="exporte les contrats JSON Schema"); sc.add_argument("--out"); sc.set_defaults(fn=cmd_schemas)
    v = sub.add_parser("serve", help="API HTTP : /ask (RAG) + /engine/assess (moteur clinique)")
    v.add_argument("--host", default="127.0.0.1"); v.add_argument("--port", type=int, default=8766)
    v.add_argument("--strict", action="store_true"); v.add_argument("--audit", default=os.path.join(ROOT, "reports", "engine_audit.jsonl"))
    v.add_argument("--role", default="physician", help="rôle fixé côté serveur (physician, reviewer)")
    v.set_defaults(fn=cmd_serve)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
