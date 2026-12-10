# -*- coding: utf-8 -*-
import json
import os
import tempfile
import unittest

from common import PDF, kb_dir, parsed
from hawaemd_rag.ingest import sha256_file
from hawaemd_rag.kb import KnowledgeBase
from hawaemd_rag.schema import PATHOLOGY_SCHEMA, SOCIETY_SCHEMA, check


class TestKB(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = KnowledgeBase.load(kb_dir())

    def test_manifest_empreinte_de_la_source(self):
        with open(os.path.join(kb_dir(), "manifest.json"), encoding="utf-8") as f:
            m = json.load(f)
        self.assertEqual(m["source"]["sha256"], sha256_file(PDF))
        self.assertEqual(m["source"]["pages"], 42)
        self.assertEqual(m["counts"]["pathologies"], 169)
        self.assertEqual(m["counts"]["chunks"], 450)
        self.assertTrue(m["validation"]["ok"])

    def test_aller_retour_sans_perte(self):
        fresh = KnowledgeBase.from_pdf(PDF, validate_kb=False)
        self.assertEqual(fresh.pathologies, self.kb.pathologies)
        self.assertEqual(fresh.societies, self.kb.societies)
        self.assertEqual(fresh.notes, self.kb.notes)
        self.assertEqual(fresh.chunks, self.kb.chunks)

    def test_ecriture_deterministe(self):
        d = tempfile.mkdtemp()
        self.kb.save(d)
        with open(os.path.join(d, "pathologies.jsonl"), "rb") as a, open(os.path.join(kb_dir(), "pathologies.jsonl"), "rb") as b:
            self.assertEqual(a.read(), b.read())

    def test_schema_de_chaque_enregistrement(self):
        for e in self.kb.pathologies:
            self.assertEqual(check(PATHOLOGY_SCHEMA, e), [], e["id"])
        for s in self.kb.societies:
            self.assertEqual(check(SOCIETY_SCHEMA, s), [], s["id"])
        self.assertTrue(os.path.exists(os.path.join(kb_dir(), "schema_pathologie.json")))

    def test_schema_refuse_un_enregistrement_invalide(self):
        bad = dict(self.kb.pathologies[0], priority=9, id="XX-1")
        self.assertGreaterEqual(len(check(PATHOLOGY_SCHEMA, bad)), 2)
        self.assertTrue(check(PATHOLOGY_SCHEMA, {"id": "OB-01"}))

    def test_chunks_uniques_et_references_valides(self):
        ids = [c["chunk_id"] for c in self.kb.chunks]
        self.assertEqual(len(ids), len(set(ids)))
        kinds = {c["kind"] for c in self.kb.chunks}
        self.assertEqual(kinds, {"pathology", "society", "section", "version_rule", "metadata_field", "transversal_source", "note"})

    def test_pas_de_texte_hors_pdf_dans_les_chunks(self):
        # chaque champ de recherche d'une fiche vient d'un enregistrement extrait ; on vérifie les titres
        titles = {e["title"] for e in parsed()["pathologies"]}
        self.assertEqual({c["title"] for c in self.kb.chunks if c["kind"] == "pathology"}, titles)


if __name__ == "__main__":
    unittest.main()
