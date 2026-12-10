# -*- coding: utf-8 -*-
import unittest

from common import kb_dir, service
from hawaemd_rag.grounding import ungrounded_tokens, verify_llm_answer
from hawaemd_rag.kb import KnowledgeBase
from hawaemd_rag.service import RagService

Q = "Quelle société savante pour le diabète gestationnel ?"


class FakeLLM:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.calls = reply, error, []

    def generate(self, system, user, temperature=0.0):
        self.calls.append((system, user))
        if self.error:
            raise self.error
        return self.reply


def with_llm(llm, mode="strict"):
    return RagService(KnowledgeBase.load(kb_dir()), llm=llm, llm_mode=mode)


class TestVerifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ans = service().responder.answer(Q)
        cls.ev, cls.der = cls.ans.evidence, cls.ans.derived

    def test_reponse_extractive_sans_mot_hors_source(self):
        self.assertEqual(ungrounded_tokens(self.ans.text, self.ev, self.der,
                                           extra_text=[service().kb.doc_label]), [])

    def test_accepte_une_reformulation_fidele(self):
        v = verify_llm_answer("Pour [OB-21], les sources principales sont CNGOF · SFD · IADPSG · ADA.", self.ev, self.der)
        self.assertTrue(v.ok, v.reasons)

    def test_rejette_identifiant_invente(self):
        v = verify_llm_answer("Pour [OB-99], les sources principales sont CNGOF.", self.ev, self.der)
        self.assertFalse(v.ok)
        self.assertTrue(any("OB-99" in r for r in v.reasons))

    def test_rejette_nombre_invente(self):
        v = verify_llm_answer("Pour [OB-21], la dose est de 75 mg par jour.", self.ev, self.der)
        self.assertFalse(v.ok)
        self.assertTrue(any("75" in r for r in v.reasons))

    def test_rejette_sigle_invente(self):
        v = verify_llm_answer("Pour [OB-21], la source principale est la WHO-XYZ.", self.ev, self.der)
        self.assertFalse(v.ok)

    def test_rejette_citation_inexacte(self):
        v = verify_llm_answer("Le document indique « CNGOF – RPC Diabète et grossesse (2031) ».", self.ev, self.der)
        self.assertFalse(v.ok)
        self.assertTrue(any("citation" in r for r in v.reasons))

    def test_accepte_citation_exacte(self):
        v = verify_llm_answer("Le document indique « CNGOF – RPC Diabète et grossesse (2025) » [OB-21].", self.ev, self.der)
        self.assertTrue(v.ok, v.reasons)

    def test_rejette_mots_de_contenu_hors_source(self):
        v = verify_llm_answer("Pour [OB-21], l'insulinothérapie intensive est recommandée.", self.ev, self.der)
        self.assertFalse(v.ok)


class TestServiceAvecLLM(unittest.TestCase):
    def test_hallucination_remplacee_par_la_reponse_extractive(self):
        llm = FakeLLM("Pour [OB-21], le CNGOF recommande 10 mg d'insuline et l'ESHRE [OB-99].")
        r = with_llm(llm).ask(Q, use_llm=True)
        self.assertEqual(r["guardrails"]["mode"], "extractive_fallback")
        self.assertTrue(r["guardrails"]["llm_rejected"])
        self.assertNotIn("insuline", r["text"])
        self.assertIn("CNGOF · SFD · IADPSG · ADA", r["text"])
        self.assertEqual(len(llm.calls), 1)

    def test_reponse_fidele_acceptee(self):
        llm = FakeLLM("Pour [OB-21], les sources principales sont CNGOF · SFD · IADPSG · ADA.")
        r = with_llm(llm).ask(Q, use_llm=True)
        self.assertEqual(r["guardrails"]["mode"], "llm_verified")
        self.assertTrue(r["text"].startswith("Pour [OB-21]"))
        self.assertIn("contexte", llm.calls[0][1].lower())
        self.assertIn("OB-21", llm.calls[0][1])

    def test_le_llm_declare_ne_pas_savoir(self):
        r = with_llm(FakeLLM("Information absente du document.")).ask(Q, use_llm=True)
        self.assertEqual(r["guardrails"]["mode"], "llm_declined")
        self.assertIn("OB-21", r["text"])

    def test_llm_en_panne_repli_extractif(self):
        r = with_llm(FakeLLM(error=ConnectionError("hors ligne"))).ask(Q, use_llm=True)
        self.assertEqual(r["guardrails"]["mode"], "extractive_fallback")
        self.assertEqual(r["guardrails"]["llm_error"], "ConnectionError")
        self.assertIn("OB-21", r["text"])

    def test_pas_d_appel_au_llm_sans_preuve(self):
        llm = FakeLLM("n'importe quoi")
        r = with_llm(llm).ask("Quel est le prix du Doliprane ?", use_llm=True)
        self.assertEqual(llm.calls, [])
        self.assertEqual(r["status"], "abstain")

    def test_llm_jamais_appele_par_defaut(self):
        llm = FakeLLM("x")
        with_llm(llm).ask(Q)
        self.assertEqual(llm.calls, [])


if __name__ == "__main__":
    unittest.main()
