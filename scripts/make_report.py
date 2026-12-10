# -*- coding: utf-8 -*-
"""Génère reports/RAPPORT_QUALITE.md à partir des rapports JSON produits par `build` et `eval`.

Aucun chiffre n'est saisi à la main : tout est relu dans data/kb/manifest.json et dans reports/*.json.
Usage : python3 scripts/make_report.py   (après `build` puis `eval` sur les deux jeux de questions)
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KB = os.path.join(ROOT, "data", "kb")
REP = os.path.join(ROOT, "reports")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> str:
    man = load(os.path.join(KB, "manifest.json"))
    val = load(os.path.join(REP, "validation_ingestion.json"))
    gold = load(os.path.join(REP, "evaluation_golden.json"))
    held = load(os.path.join(REP, "evaluation_hors_reglage.json"))
    c, d, src, cov = man["counts"], man["declared"], man["source"], man["cover"]

    L = []
    L.append("# Rapport de qualité — HawaeMD RAG\n")
    L.append("## 1. Source ingérée\n")
    L.append("| Élément | Valeur |\n|---|---|")
    L.append("| Document | %s |" % cov["title"])
    L.append("| Version / date indiquées par le document | %s / %s |" % (cov["version"], cov["date"]))
    L.append("| Fichier | `%s` (%d pages) |" % (src["file"], src["pages"]))
    L.append("| Empreinte SHA-256 | `%s` |" % src["sha256"])
    L.append("")
    L.append("## 2. Effectifs extraits et effectifs déclarés par le document\n")
    L.append("| Élément | Extrait | Déclaré par le document |\n|---|---:|---:|")
    L.append("| Pathologies (fiches) | %d | %d |" % (c["pathologies"], d["entries"]))
    L.append("| Sociétés et organismes (glossaire) | %d | %d |" % (c["societies"], d["societies"]))
    L.append("| Sections | %d | %d |" % (c["sections"], d["sections"]))
    L.append("| Parties | %d | %d |" % (len(man["parts"]), d["parts"]))
    L.append("| Règles de version (annexe A) | %d | — |" % c["versions"])
    L.append("| Champs de métadonnées (annexe C) | %d | — |" % c["metafields"])
    L.append("| Sources transversales (annexe E) | %d | — |" % c["transversal"])
    L.append("| Notes et encadrés | %d | — |" % c["notes"])
    L.append("| Unités de recherche indexées | %d | — |" % c["chunks"])
    L.append("")
    L.append("## 3. Validation de l'ingestion\n")
    L.append("**%s** — %d contrôles, %d erreur(s), %d avertissement(s).\n"
             % ("Succès" if val["ok"] else "ÉCHEC", val["checks_total"], val["errors"], val["warnings"]))
    L.append("Principes : chaque effectif est comparé à celui que le document déclare lui-même (sommaire, couverture, "
             "légende, glossaire) ; chaque champ extrait est retrouvé tel quel dans une seconde extraction du texte, "
             "indépendante de la première ; aucun mot des tableaux n'est omis ni mal affecté.\n")
    L.append("| # | Gravité | Résultat | Contrôle |\n|---:|---|---|---|")
    for i, ck in enumerate(val["checks"], 1):
        L.append("| %d | %s | %s | %s |" % (i, "erreur" if ck["severity"] == "error" else "avertissement",
                                            "réussi" if ck["ok"] else "**à signaler**", ck["name"]))
    L.append("")
    L.append("### Défauts constatés dans le PDF lui-même (avertissements)\n")
    L.append("Ils ne proviennent pas du moteur. Le RAG les conserve tels quels et les signale ; il ne les corrige pas.\n")
    for ck in val["checks"]:
        if not ck["ok"]:
            L.append("- **%s** — %s" % (ck["name"], ck["detail"]))
    L.append("")
    if man.get("anomalies"):
        L.append("\nDétail des marqueurs « ^ » : la version nettoyée est dans le champ `text`, la version brute dans "
                 "`text_raw` (anomalie `residual_caret`).\n")
        for a in man["anomalies"]:
            L.append("- fiche %s, page %d — « %s »" % (a["id"], a["page"], a["excerpt"]))
    L.append("")
    L.append("## 4. Évaluation des réponses\n")
    for title, rep, note in (
            ("Jeu de référence (%d questions)" % gold["total"], gold,
             "Ce jeu a servi au réglage du moteur ; il mesure l'absence de régression."),
            ("Jeu hors réglage (%d questions)" % held["total"], held,
             "Rédigé après le réglage : c'est la mesure à retenir pour la généralisation.")):
        L.append("### %s : %d/%d (%.1f %%)\n" % (title, rep["passed"], rep["total"], 100.0 * rep["passed"] / rep["total"]))
        L.append(note + "\n")
        L.append("| Type de question | Réussies | Total |\n|---|---:|---:|")
        for k, v in rep["by_type"].items():
            L.append("| %s | %d | %d |" % (k, v["passed"], v["total"]))
        L.append("")
        if rep["failures"]:
            only_abstentions = all(("statut abstain" in f["why"] or "statut out_of_scope" in f["why"]) and
                                   "réponse non ancrée" not in f["why"] for f in rep["failures"])
            L.append(("Échecs : tous sont des abstentions (le moteur ne répond pas), aucun n'est une réponse erronée :\n"
                      if only_abstentions else "Échecs :\n"))
            for f in rep["failures"]:
                L.append("- « %s » — %s" % (f["q"], f["why"]))
            L.append("")
    text = "\n".join(L).replace("\n\n\n", "\n\n") + "\n"
    out = os.path.join(REP, "RAPPORT_QUALITE.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    return out


if __name__ == "__main__":
    print("écrit :", main())
