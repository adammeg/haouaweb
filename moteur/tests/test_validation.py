# -*- coding: utf-8 -*-
"""Le validateur doit passer sur le vrai PDF et détecter chaque type d'altération."""
import unittest

from common import PDF, parsed_copy
from hawaemd_rag.validate import validate


def failed(rep):
    return {c["name"] for c in rep["checks"] if not c["ok"] and c["severity"] == "error"}


class TestValidation(unittest.TestCase):
    def test_pdf_reel_valide(self):
        rep = validate(parsed_copy(), PDF)
        self.assertTrue(rep["ok"], failed(rep))
        self.assertEqual(rep["errors"], 0)
        self.assertGreaterEqual(rep["checks_total"], 50)
        warns = {c["name"] for c in rep["checks"] if not c["ok"]}
        self.assertEqual(len(warns), 3)       # défauts du document lui-même : « ACR » non défini, marqueurs « ^ », page 23 vide

    def test_suppression_d_un_document_detectee(self):
        p = parsed_copy()
        next(e for e in p["pathologies"] if e["id"] == "OB-20")["documents"].pop()
        f = failed(validate(p, PDF))
        self.assertTrue(any("documents ▲" in n or "complétude" in n for n in f), f)

    def test_priorite_modifiee_detectee(self):
        p = parsed_copy()
        next(e for e in p["pathologies"] if e["id"] == "GY-11")["priority"] = 3
        self.assertTrue(any("priorité" in n for n in failed(validate(p, PDF, deep=False))))

    def test_societe_inconnue_detectee(self):
        p = parsed_copy()
        next(e for e in p["pathologies"] if e["id"] == "OB-20")["complementary_sources"].append("XYZ")
        f = failed(validate(p, PDF, deep=False))
        self.assertTrue(any("glossaire" in n for n in f), f)

    def test_titre_altere_detecte_par_seconde_extraction(self):
        p = parsed_copy()
        next(e for e in p["pathologies"] if e["id"] == "OB-21")["title"] += " (inventé)"
        f = failed(validate(p, PDF))
        self.assertTrue(any("traçabilité" in n for n in f), f)

    def test_document_invente_detecte(self):
        p = parsed_copy()
        d = next(e for e in p["pathologies"] if e["id"] == "OB-21")["documents"][0]
        d["text"] = d["text_raw"] = "CNGOF – RPC Inventée (2030)"
        f = failed(validate(p, PDF))
        self.assertTrue(any("traçabilité" in n for n in f), f)

    def test_fiche_supprimee_detectee(self):
        p = parsed_copy()
        p["pathologies"] = [e for e in p["pathologies"] if e["id"] != "PM-10"]
        f = failed(validate(p, PDF, deep=False))
        self.assertTrue(any("effectif" in n or "continuité" in n for n in f), f)

    def test_societe_du_glossaire_supprimee_detectee(self):
        p = parsed_copy()
        p["societies"] = [s for s in p["societies"] if s["acronym"] != "ESHRE"]
        f = failed(validate(p, PDF, deep=False))
        self.assertTrue(any("glossaire" in n for n in f), f)

    def test_schema_viole_detecte(self):
        p = parsed_copy()
        next(e for e in p["pathologies"] if e["id"] == "EC-01")["priority"] = 7
        f = failed(validate(p, PDF, deep=False))
        self.assertTrue(any("schéma" in n or "priorité" in n for n in f), f)


if __name__ == "__main__":
    unittest.main()
