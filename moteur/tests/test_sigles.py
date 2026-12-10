# -*- coding: utf-8 -*-
"""Sigles que le document emploie sans jamais les définir (GEU, HPP, RCIU, THM…) : le moteur ne doit ni en deviner le
sens ni présenter une fiche voisine comme « la » réponse ; il indique où le document les emploie."""
import re
import unittest

from common import service
from hawaemd_rag.textnorm import GENERIC_QUERY_WORDS, STOPWORDS, fold

ABBR = re.compile(r"(?<![\w-])[A-ZÉ][A-ZÉ]{1,5}(?![\w-])")


class TestSigles(unittest.TestCase):
    def test_geu_n_est_pas_devine(self):
        r = service().ask("Quelle société pour la GEU ?")
        self.assertEqual(r["intent"], "abbreviation")
        self.assertIn("n'est défini ni dans le glossaire ni dans un titre de fiche", r["text"])
        self.assertNotIn("Sources principales", r["text"])          # aucune fiche présentée comme la réponse
        self.assertNotIn("grossesse extra-utérine", r["text"].split("Source :")[0].split("passages")[0])
        self.assertTrue(r["guardrails"]["grounded"])

    def test_chaque_sigle_non_defini_est_signale_et_ancre(self):
        svc = service()
        resp = svc.responder
        corpus = set()
        for e in svc.kb.pathologies:
            corpus |= set(ABBR.findall(e["scope"]))
            for d in e["documents"]:
                corpus |= set(ABBR.findall(d["text"]))
        undefined = sorted(t for t in corpus if t not in resp.defined_abbrevs and fold(t) not in GENERIC_QUERY_WORDS
                           and fold(t) not in STOPWORDS)
        self.assertGreater(len(undefined), 30)
        signales = 0
        for t in undefined:
            r = svc.ask(t)
            self.assertTrue(r["guardrails"]["grounded"], (t, r["guardrails"]["ungrounded_tokens"]))
            if r["intent"] == "abbreviation":
                signales += 1
                self.assertTrue(r["citations"], t)
                for c in r["citations"]:                           # chaque citation contient bien le sigle
                    self.assertRegex(c["quote"], r"(?<![\w-])%s(?![\w-])" % re.escape(t), (t, c))
        self.assertGreater(signales, 30)

    def test_sigle_defini_par_un_titre_reste_une_recherche_normale(self):
        for q, i in [("Quelle société pour le SOPK ?", "GY-05"), ("Sources pour l'IVG", "GY-29")]:
            r = service().ask(q)
            self.assertNotEqual(r["intent"], "abbreviation", q)
            self.assertIn(i, r["text"], q)


if __name__ == "__main__":
    unittest.main()
