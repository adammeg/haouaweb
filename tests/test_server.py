# -*- coding: utf-8 -*-
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer

from common import service
from hawaemd_rag.server import MAX_BODY, make_handler


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service()))
        cls.port = cls.httpd.server_address[1]
        cls.t = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def call(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request(method, path, body=body, headers=headers or {})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, (json.loads(data.decode("utf-8")) if data else None), dict(r.getheaders())

    def post_json(self, obj):
        return self.call("POST", "/ask", json.dumps(obj).encode("utf-8"), {"Content-Type": "application/json"})

    def test_health_et_stats(self):
        st, d, _ = self.call("GET", "/health")
        self.assertEqual((st, d["status"]), (200, "ok"))
        st, d, _ = self.call("GET", "/stats")
        self.assertEqual(d["counts"]["pathologies"], 169)
        self.assertEqual(d["counts"]["societies"], 162)

    def test_entree_et_societe(self):
        st, d, _ = self.call("GET", "/entries/ob-20")
        self.assertEqual((st, d["id"], d["priority"]), (200, "OB-20", 1))
        self.assertEqual(self.call("GET", "/entries/XX-99")[0], 404)
        st, d, _ = self.call("GET", "/societies/ESHRE")
        self.assertEqual((st, d["scope"]), (200, "EU"))
        self.assertEqual(self.call("GET", "/societies/INCONNUE")[0], 404)

    def test_ask(self):
        st, d, h = self.post_json({"question": "Quelle société savante pour le diabète gestationnel ?"})
        self.assertEqual(st, 200)
        self.assertEqual(d["status"], "ok")
        self.assertIn("CNGOF · SFD · IADPSG · ADA", d["text"])
        self.assertTrue(d["guardrails"]["grounded"])
        self.assertIn("application/json", h["Content-Type"])
        self.assertIn("utf-8", h["Content-Type"])

    def test_requetes_invalides(self):
        self.assertEqual(self.post_json({"q": "x"})[0], 400)
        self.assertEqual(self.post_json({"question": ""})[0], 400)
        self.assertEqual(self.post_json({"question": 12})[0], 400)
        self.assertEqual(self.post_json({"question": "a" * 2001})[0], 400)
        self.assertEqual(self.call("POST", "/ask", b"pas du json", {"Content-Type": "application/json"})[0], 400)
        self.assertEqual(self.call("POST", "/ask", b"", {})[0], 400)
        self.assertEqual(self.call("POST", "/ask", b"x" * (MAX_BODY + 1), {})[0], 413)
        self.assertEqual(self.call("POST", "/autre", b"{}", {})[0], 404)
        self.assertEqual(self.call("GET", "/inconnu")[0], 404)

    def test_cors_et_options(self):
        st, _, h = self.call("OPTIONS", "/ask")
        self.assertEqual(st, 204)
        self.assertEqual(h["Access-Control-Allow-Origin"], "*")

    def test_abstention_via_http(self):
        st, d, _ = self.post_json({"question": "Quel est le prix du Doliprane ?"})
        self.assertEqual((st, d["status"]), (200, "abstain"))


if __name__ == "__main__":
    unittest.main()
