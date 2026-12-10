# -*- coding: utf-8 -*-
"""Test de robustesse : 600 questions aléatoires construites à partir du vocabulaire du document et de mots
étrangers. Aucune ne doit lever d'exception, et aucune réponse ne doit contenir un mot hors du document."""
import random
import unittest

from common import service
from hawaemd_rag.textnorm import tokens

GABARITS = ["{}", "Quelle société pour {} ?", "Documents de référence pour {}", "Priorité de {}", "{} et {}",
            "Que signifie {} ?", "Quelle version privilégier pour {} ?", "Traitement de {}", "Dose de {}",
            "Liste des pathologies de priorité {} en obstétrique", "Combien de {} ?", "Sources {} {} {}"]
ETRANGERS = ["football", "ordinateur", "météo", "bitcoin", "voiture", "pizza", "XYZ", "qwerty", "hôtel", "volcan"]


class TestFuzz(unittest.TestCase):
    def test_robustesse_et_ancrage(self):
        svc = service()
        vocab = sorted({t for c in svc.kb.chunks for text, _ in c["fields"] for t in tokens(text) if len(t) > 3})
        rnd = random.Random(20261031)
        stats = {"ok": 0, "abstain": 0, "out_of_scope": 0}
        for _ in range(600):
            gab = rnd.choice(GABARITS)
            args = [rnd.choice(vocab if rnd.random() < 0.8 else ETRANGERS) for _ in range(gab.count("{}"))]
            q = gab.format(*args)
            r = svc.ask(q)
            self.assertTrue(r["guardrails"]["grounded"], (q, r["guardrails"]["ungrounded_tokens"]))
            self.assertIn(r["status"], stats, q)
            stats[r["status"]] += 1
            self.assertIsInstance(r["text"], str)
        self.assertGreater(stats["ok"], 100)
        self.assertGreater(stats["abstain"] + stats["out_of_scope"], 50)

    def test_mots_etrangers_seuls_ne_donnent_jamais_de_reponse(self):
        svc = service()
        for mot in ETRANGERS:
            for q in (mot, "Quelle société pour %s ?" % mot, "Documents pour %s" % mot):
                self.assertNotEqual(svc.ask(q)["status"], "ok", q)


if __name__ == "__main__":
    unittest.main()
