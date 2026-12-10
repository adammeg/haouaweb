"""Batterie de cas cliniques complets : passe le moteur clinique sur des dossiers réalistes multi-variables et écrit un
rapport de relecture (docs/clinical_engine/BATTERIE_CAS_CLINIQUES.md).

Les « attendus » sont des attentes de déclenchement formulées par l'équipe (préfixes d'identifiants de règles) : ils servent
à repérer les manques et le bruit, pas à définir un contenu clinique. Le rapport est destiné à la relecture par le médecin.

Usage : PYTHONPATH=src python scripts/batterie_cas_cliniques.py
"""
import json
import os
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from hawaemd_rag.clinical import ClinicalKB  # noqa: E402
from hawaemd_rag.engine import ClinicalEngine  # noqa: E402

CASES_FILE = os.path.join(ROOT, "tests", "vignettes", "batterie_cas_cliniques.json")
REPORT = os.path.join(ROOT, "docs", "clinical_engine", "BATTERIE_CAS_CLINIQUES.md")
CLINICAL = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")
REF = "2026-12-10"
UNITS = {"sbp": "mmHg", "dbp": "mmHg", "bmi": "kg/m2", "bmi_booking": "kg/m2", "age_years": "years", "weight_kg": "kg",
         "height_cm": "cm"}


def to_case(c):
    obs = []
    for k, v in c["observations"].items():
        if isinstance(v, list) and len(v) == 2 and isinstance(v[1], str) and isinstance(v[0], (int, float)):
            o = {"var": k, "value": v[0], "unit": v[1]}
        else:
            o = {"var": k, "value": v}
            if k in UNITS and isinstance(v, (int, float)) and not isinstance(v, bool):
                o["unit"] = UNITS[k]
        o["observed_at"] = REF
        obs.append(o)
    return {"patient_ref": c["id"], "reference_date": REF, "observations": obs}


def fired(a):
    out = []
    for blk, kind in ((a["alerts"], "alerte"), (a["recommendations"], "reco"), (a["diagnostic_criteria_met"], "critère")):
        for r in blk:
            out.append((kind, r))
    return out


def matches(rule_id, prefixes):
    return any(rule_id.startswith(p) for p in prefixes)


def main():
    cases = json.load(open(CASES_FILE, encoding="utf-8"))["cases"]
    eng = ClinicalEngine(ClinicalKB.load(CLINICAL))
    lines = ["# Batterie de cas cliniques complets — rapport de relecture", "",
             f"Date de référence des cas : {REF}. Moteur en mode `{'développement'}` ; toutes les règles chargées sont signées.",
             "Chaque cas liste les alertes et recommandations produites, les posologies citées, les contradictions, les "
             "règles indéterminées et les écarts avec les attendus (préfixes de règles attendues).", "",
             "Ce rapport est un outil de relecture : les attendus sont des hypothèses de l'équipe, pas un contenu clinique.", ""]
    summary = []
    noise = Counter()
    hidden = [0]
    for c in cases:
        a = eng.assess(to_case(c))
        f = fired(a)
        ids = [r["rule_id"] for _, r in f]
        exp = c.get("attendus", [])
        missing = [p for p in exp if not any(i.startswith(p) for i in ids)]
        reminders = {r["rule_id"] for _, r in f if r.get("display_group") == "rappel"}
        unexpected = [i for i in ids if not matches(i, exp) and i not in reminders]
        indeterminate = sorted({r["rule_id"] for r in a["rules"] if r["outcome"] == "indeterminate"})
        undetermined_branch = [r["rule_id"] for _, r in f if isinstance(r.get("branch"), str)
                               and r["branch"].startswith("indéterminée")]
        doses = [(r["rule_id"], d["dose_id"]) for _, r in f for d in r.get("cited_dosing", [])]
        withheld = [r["rule_id"] for _, r in f if r.get("cited_dosing_withheld")]
        mand = [m["var"] for m in a["missing_information"] if m.get("level") == "mandatory"]
        asked = sorted({m["var"] for m in a["missing_information"]
                        if any(n.startswith("question liée") for n in m["needed_for"])})
        derived = sorted(v["var"] for v in a["patient_context"] if str(v.get("source") or "").startswith("dérivé (implication"))
        for i in unexpected:
            noise[i] += 1
        summary.append((c, len([1 for k, _ in f if k == "alerte"]), len(f), missing, unexpected, indeterminate,
                        a["input_errors"], a["contradictions"]))
        lines += [f"## {c['id']} — {c['titre']}", "", f"**Situation.** {c['resume']}", ""]
        if a["input_errors"]:
            lines += ["**Erreurs de saisie** : " + json.dumps(a["input_errors"], ensure_ascii=False), ""]
        lines += [f"**Phase** : {a['clinical_situation']['phase']} ; **{len(f)} élément(s) affiché(s)**.", ""]
        for kind, r in f:
            br = r.get("branch")
            brs = "" if br is None else (f" (branche {br})" if isinstance(br, int) else " (branche indéterminée)")
            tag = ("rappel, à reprendre après l'urgence" if r.get("deferred") else "rappel") \
                if r.get("display_group") == "rappel" else kind
            lines.append(f"- [{tag}] `{r['rule_id']}`{brs} : {r['message']}")
            general = eng.repo.by_id[r["rule_id"]]["action"]["message"] if r["rule_id"] in eng.repo.by_id else None
            if isinstance(br, int) and general and general not in r["message"]:
                hidden[0] += 1
                lines.append(f"  - message général de la règle, **non affiché** par le moteur quand une branche est retenue : "
                             f"{general}")
            for d in r.get("cited_dosing", []):
                lines.append(f"  - posologie `{d['dose_id']}` : « {d['quote']} »")
            if r.get("divergences"):
                lines.append(f"  - divergence : {r['divergences']}")
        if a["contradictions"]:
            lines += ["", "**Contradictions** : " + "; ".join(f"{x.get('type')} — {x.get('detail')}" for x in a["contradictions"])]
        lines += ["", "**Contrôle**", "",
                  f"- Attendus non déclenchés : {', '.join(missing) if missing else 'aucun'}",
                  f"- Déclenchements non attendus : {', '.join(unexpected) if unexpected else 'aucun'}",
                  f"- Règles indéterminées (données manquantes) : {', '.join(indeterminate) if indeterminate else 'aucune'}",
                  f"- Règles affichées avec branche indéterminée : {', '.join(undetermined_branch) if undetermined_branch else 'aucune'}",
                  f"- Posologies affichées : {', '.join(d for _, d in doses) if doses else 'aucune'}"
                  + (f" ; retenues : {', '.join(withheld)}" if withheld else ""),
                  f"- Informations obligatoires manquantes : {', '.join(sorted(set(mand))) if mand else 'aucune'}",
                  f"- Données déduites par implication : {', '.join(derived) if derived else 'aucune'}",
                  f"- Questions liées proposées : {', '.join(asked) if asked else 'aucune'}", ""]
    head = ["## Synthèse", "", "| Cas | Alertes | Éléments affichés | Attendus manquants | Non attendus | Indéterminées |",
            "|---|---|---|---|---|---|"]
    for c, na, nf, mi, un, ind, err, con in summary:
        head.append(f"| {c['id']} | {na} | {nf} | {len(mi)} | {len(un)} | {len(ind)} |")
    tot_missing = sum(len(s[3]) for s in summary)
    head += ["", f"Total : {len(summary)} cas, {sum(s[2] for s in summary)} éléments affichés, {tot_missing} attendus non "
             f"déclenchés, {sum(len(s[4]) for s in summary)} déclenchements non attendus (rappels de suivi exclus), "
             f"{sum(1 for s in summary if s[6])} cas avec erreur de saisie.", "",
             f"Éléments affichés avec une branche dont le message général de la règle n'est pas affiché : {hidden[0]}.", "",
             "Règles les plus souvent déclenchées hors attendus : " +
             (", ".join(f"`{k}` ({v})" for k, v in noise.most_common(10)) or "aucune") + ".", ""]
    text = "\n".join(lines[:7] + head + lines[7:]) + "\n"
    with open(REPORT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"{len(summary)} cas ; {tot_missing} attendus manquants ; rapport : {REPORT}")
    for c, na, nf, mi, un, ind, err, con in summary:
        print(f"{c['id']:<34} affichés={nf:<3} manquants={mi} non_attendus={un} indét={ind} erreurs={err}")


if __name__ == "__main__":
    main()
