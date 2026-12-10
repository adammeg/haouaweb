# -*- coding: utf-8 -*-
"""Génère examples/exemples_questions_reponses.md : de vraies réponses du moteur (aucun texte écrit à la main)."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from hawaemd_rag.service import RagService  # noqa: E402

QUESTIONS = [
    ("Source d'une pathologie", "Quelle société savante pour le diabète gestationnel ?"),
    ("Documents à consulter", "Quels documents pour la prééclampsie ?"),
    ("Fiche par identifiant", "OB-20"),
    ("Priorité", "Quelle est la priorité de l'endométriose ?"),
    ("Définition d'une société", "Que signifie ESHRE ?"),
    ("Couverture d'une société", "Pour quelles pathologies la HAS est-elle source principale ?"),
    ("Sociétés par portée", "Quelles sociétés tunisiennes sont citées ?"),
    ("Portée et sujet", "Quelles sociétés françaises pour la ménopause ?"),
    ("Sigle que le document ne définit pas", "Quelle société pour la GEU ?"),
    ("Version à privilégier", "Quelle version privilégier pour NICE fertilité ?"),
    ("Légende", "Que signifie ▲ ?"),
    ("Licence", "Quelles sont les règles de licence pour l'OMS ?"),
    ("Dénombrement", "Combien de pathologies et de sociétés savantes contient le document ?"),
    ("Liste filtrée", "Liste des pathologies de priorité 1 en oncologie gynécologique"),
    ("Question clinique (le document n'a pas de contenu clinique)", "Quelle est la dose d'aspirine pour prévenir la prééclampsie ?"),
    ("Sujet absent du document", "Sources pour la fibrose pulmonaire idiopathique"),
    ("Hors périmètre", "Quelle est la capitale de la France ?"),
]


def main() -> str:
    svc = RagService.from_dir(os.path.join(ROOT, "data", "kb"))
    out = ["# Exemples de questions et de réponses réelles\n",
           "Généré par `scripts/make_examples.py` à partir de la base `data/kb`. Chaque réponse est produite par le moteur, "
           "sans retouche. Le champ « ancrage » indique que le contrôle automatique a vérifié que chaque mot de la réponse "
           "provient du document.\n"]
    for title, q in QUESTIONS:
        r = svc.ask(q)
        g = r["guardrails"]
        out.append("## %s\n" % title)
        out.append("**Question :** %s\n" % q)
        out.append("*statut : %s · intention : %s · ancrage : %s*\n" % (r["status"], r["intent"], "vérifié" if g["grounded"] else "BLOQUÉ"))
        out.append("```text\n%s\n```\n" % r["text"])
    path = os.path.join(ROOT, "examples", "exemples_questions_reponses.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return path


if __name__ == "__main__":
    print("écrit :", main())
