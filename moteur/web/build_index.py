"""Génère `web/index.html` : injecte la base `data/kb` dans le gabarit `web/template.html`.

Usage :
    python web/build_index.py

Écrit uniquement `web/index.html`. Idempotent : deux exécutions donnent le même fichier.
La page est autonome (aucune requête réseau hors polices) : `file://` suffit à l'ouvrir.
"""

import io
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent
KB = RACINE / "data" / "kb"


def lire_jsonl(chemin):
    with io.open(chemin, encoding="utf-8") as flux:
        return [json.loads(ligne) for ligne in flux if ligne.strip()]


def construire():
    pathologies = lire_jsonl(KB / "pathologies.jsonl")
    societes = lire_jsonl(KB / "societes.jsonl")
    with io.open(KB / "manifest.json", encoding="utf-8") as flux:
        manifeste = json.load(flux)

    entrees = []
    for e in pathologies:  # ordre du document : OB, GY, ON, PM, EC
        entrees.append({
            "id": e["id"],
            "title": e["title"],
            "part": e["part_title"],
            "section": e["section_code"],
            "section_title": e.get("section_title"),
            "page": e["page"],
            "priority": e["priority"],
            "scope": e.get("scope"),
            "primary": e.get("primary_sources") or [],
            "complementary": e.get("complementary_sources") or [],
            "documents": [
                {"n": d.get("n"), "text": d["text"], "verified": bool(d.get("verified_2024_2026"))}
                for d in (e.get("documents") or [])
            ],
        })

    annuaire = {}
    for s in societes:
        annuaire[s["acronym"]] = {
            "name": s["name"],
            "scope": s.get("scope_label"),
            "usage": s.get("usage"),
        }

    comptes = manifeste.get("counts") or {}
    source = manifeste.get("source") or {}
    meta = {
        "entries": comptes.get("pathologies") or len(entrees),
        "societies": comptes.get("societes") or len(annuaire),
        "pages": source.get("pages") or 42,
        "version": source.get("version") or "1.0",
        "date": source.get("date") or "27 octobre 2026",
    }

    donnees = {"meta": meta, "entries": entrees, "societies": annuaire}
    # `</` échappé : la charge utile reste dans un seul <script>, même si un texte en contient.
    charge = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    gabarit = (ICI / "template.html").read_text(encoding="utf-8")
    if "/*__KB_DATA__*/" not in gabarit:
        raise SystemExit("marqueur /*__KB_DATA__*/ absent de template.html")

    page = gabarit.replace("/*__KB_DATA__*/", charge)
    page = page.replace("__VERSION__", meta["version"]).replace("__DATE__", meta["date"])
    page = page.replace(">169 entrées<", ">%d entrées<" % meta["entries"])

    (ICI / "index.html").write_text(page, encoding="utf-8")
    return meta, len(entrees), len(annuaire), len(page)


def main():
    meta, n_entrees, n_societes, taille = construire()
    print("web/index.html écrit : %d entrées, %d sociétés, %d octets" % (n_entrees, n_societes, taille))
    print("référentiel : version %s, %s, %s pages" % (meta["version"], meta["date"], meta["pages"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
