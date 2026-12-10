# -*- coding: utf-8 -*-
import json
import unittest

from common import GOLDEN, HELDOUT, service
from hawaemd_rag.evalrun import run_golden

# Cas du jeu hors réglage qui exigent un vocabulaire ABSENT du document (abréviation ou synonyme non défini
# dans le PDF) : le moteur s'abstient volontairement. Le jeu d'alias facultatif les résout (voir test_answers).
LIMITES_CONNUES = {"Quelle société pour les kystes de l'ovaire ?", "Quelle société pour la lactation et le sein douloureux ?",
                   "Posologie du méthotrexate dans la GEU"}


class TestRetrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svc = service()

    def test_jeu_de_reference_complet(self):
        rep = run_golden(self.svc, GOLDEN)
        self.assertEqual(rep["failures"], [], rep["failures"])
        self.assertGreaterEqual(rep["total"], 100)

    def test_jeu_hors_reglage(self):
        rep = run_golden(self.svc, HELDOUT)
        echecs = {f["q"] for f in rep["failures"]}
        self.assertEqual(echecs, LIMITES_CONNUES)                  # ni plus, ni moins : une amélioration doit être actée
        self.assertGreaterEqual(rep["passed"] / rep["total"], 0.94)

    def test_limites_connues_sont_des_abstentions_sures(self):
        for q in LIMITES_CONNUES:
            r = self.svc.ask(q)
            self.assertIn(r["status"], ("abstain", "out_of_scope"), q)
            self.assertTrue(r["guardrails"]["grounded"], q)

    def test_classement_de_base(self):
        for q, ref in [("prééclampsie", "OB-20"), ("diabète gestationnel", "OB-21"), ("endométriose", "GY-16"),
                       ("insémination intra-utérine", "PM-05"), ("laboratoire de FIV", "PM-07"), ("Doppler", "EC-04"),
                       ("allaitement", "OB-78"), ("contraception d'urgence", "GY-27")]:
            self.assertEqual(self.svc.index.search(q, kinds={"pathology"})[0].ref_id, ref, q)

    def test_prefixe_a_sens_contraire_non_confondu(self):
        # « gestationnel » ne doit jamais ramener « prégestationnel » (et inversement)
        r = self.svc.ask("Quelle société pour le diabète gestationnel ?")
        self.assertIn("OB-21", r["text"])
        self.assertNotIn("OB-22", r["text"])
        r = self.svc.ask("Quelle société pour le diabète prégestationnel ?")
        self.assertIn("OB-22", r["text"])
        self.assertNotIn("OB-21", r["text"])

    def test_reproductibilite(self):
        a = json.dumps(self.svc.ask("Sources pour l'endométriose"), sort_keys=True)
        b = json.dumps(self.svc.ask("Sources pour l'endométriose"), sort_keys=True)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()


class TestPlongementDenseFacultatif(unittest.TestCase):
    """Le point d'extension `dense_embedder` accepte un plongement externe (ici, un plongement factice déterministe)."""

    def test_branchement(self):
        import hashlib
        from hawaemd_rag.index import HybridIndex
        from hawaemd_rag.textnorm import tokens

        def toy(texts):
            out = []
            for t in texts:
                v = [0.0] * 64
                for tok in tokens(t):
                    v[int(hashlib.md5(tok.encode()).hexdigest(), 16) % 64] += 1.0
                n = sum(x * x for x in v) ** 0.5 or 1.0
                out.append([x / n for x in v])
            return out

        idx = HybridIndex(service().kb.chunks, dense_embedder=toy, dense_weight=0.2)
        hits = idx.search("diabète gestationnel", kinds={"pathology"})
        self.assertEqual(hits[0].ref_id, "OB-21")
        self.assertGreater(hits[0].dense, 0.0)
