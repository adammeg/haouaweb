# -*- coding: utf-8 -*-
"""Adaptateur LLM : testé contre un faux serveur compatible OpenAI (aucun modèle réel, aucun réseau externe)."""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from common import kb_dir
from hawaemd_rag.kb import KnowledgeBase
from hawaemd_rag.llm import OpenAICompatLLM, SYSTEM_PROMPT
from hawaemd_rag.service import RagService

Q = "Quelle société savante pour le diabète gestationnel ?"


def fake_server(reply, seen):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            n = int(self.headers["Content-Length"])
            seen.append((self.path, json.loads(self.rfile.read(n)), self.headers.get("Authorization")))
            body = json.dumps({"choices": [{"message": {"role": "assistant", "content": reply}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


class TestLLMHttp(unittest.TestCase):
    def test_adaptateur_et_requete(self):
        seen = []
        httpd = fake_server("réponse de test", seen)
        try:
            llm = OpenAICompatLLM("http://127.0.0.1:%d/v1" % httpd.server_address[1], "modele-x", api_key="cle")
            self.assertEqual(llm.generate("sys", "usr"), "réponse de test")
            path, body, auth = seen[0]
            self.assertEqual(path, "/v1/chat/completions")
            self.assertEqual((body["model"], body["temperature"]), ("modele-x", 0.0))
            self.assertEqual([m["role"] for m in body["messages"]], ["system", "user"])
            self.assertEqual(auth, "Bearer cle")
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_invite_systeme_impose_les_regles(self):
        for mot in ("EXCLUSIVEMENT", "Information absente du document", "aucune recommandation clinique", "CONTEXTE"):
            self.assertIn(mot.lower(), SYSTEM_PROMPT.lower())

    def test_integration_reponse_fidele_acceptee_puis_hallucination_rejetee(self):
        for reply, mode in [("Pour [OB-21], les sources principales sont CNGOF · SFD · IADPSG · ADA.", "llm_verified"),
                            ("Pour [OB-21], prescrire 5 mg de metformine [OB-77].", "extractive_fallback")]:
            seen = []
            httpd = fake_server(reply, seen)
            try:
                llm = OpenAICompatLLM("http://127.0.0.1:%d/v1" % httpd.server_address[1])
                r = RagService(KnowledgeBase.load(kb_dir()), llm=llm).ask(Q, use_llm=True)
                self.assertEqual(r["guardrails"]["mode"], mode)
                user_msg = seen[0][1]["messages"][1]["content"]
                self.assertIn("CONTEXTE", user_msg)
                self.assertIn("OB-21", user_msg)
                if mode == "extractive_fallback":
                    self.assertNotIn("metformine [OB-77]", r["text"])
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_serveur_injoignable_repli_extractif(self):
        llm = OpenAICompatLLM("http://127.0.0.1:9/v1", timeout=1.0)
        r = RagService(KnowledgeBase.load(kb_dir()), llm=llm).ask(Q, use_llm=True)
        self.assertEqual(r["guardrails"]["mode"], "extractive_fallback")
        self.assertIn("OB-21", r["text"])


if __name__ == "__main__":
    unittest.main()
