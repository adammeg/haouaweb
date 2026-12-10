# -*- coding: utf-8 -*-
"""Serveur HTTP minimal (bibliothèque standard) : /health, /stats, /entries/<ID>, /societies/<ACR>, POST /ask ;
si un moteur clinique est fourni : POST /engine/assess, POST /engine/acknowledge, GET /engine/status.

Le rôle utilisé par le moteur est fixé au démarrage du serveur (`engine_role`), jamais lu dans la requête : il n'y a
pas d'authentification d'utilisateur ici, le serveur n'écoute que sur 127.0.0.1 par défaut (voir
docs/clinical_engine/SECURITE.md).

Jeton de service (`engine_token`, 10/12/2026) : quand il est fourni, toutes les routes /engine/* exigent l'en-tête
`Authorization: Bearer <jeton>` (comparaison à temps constant) ; sinon 401. C'est l'appelant légitime (le serveur
Next.js sur la même machine) qui le détient ; il n'identifie pas le médecin, dont l'accès est contrôlé par Next.js.
`allow_origin=None` : aucun en-tête CORS (aucun navigateur ne peut appeler le service)."""
import hmac
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

MAX_BODY = 20000
MAX_ENGINE_BODY = 200000
DRAIN_LIMIT = 1000000   # au-delà, la connexion est fermée sans lire le corps


def make_handler(service, allow_origin="*", engine=None, engine_role: str = "physician", engine_token=None):
    class Handler(BaseHTTPRequestHandler):
        server_version = "HawaeMD-RAG/1.0"

        def log_message(self, fmt, *args):  # silencieux par défaut
            pass

        def _send(self, code: int, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if allow_origin:
                self.send_header("Access-Control-Allow-Origin", allow_origin)
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()
            self.wfile.write(body)

        def _engine_authorized(self) -> bool:
            if not engine_token:
                return True
            got = self.headers.get("Authorization", "")
            return got.startswith("Bearer ") and hmac.compare_digest(got[7:].encode("utf-8"), engine_token.encode("utf-8"))

        def do_OPTIONS(self):
            self._send(204, {})

        def do_GET(self):
            path = unquote(urlparse(self.path).path).rstrip("/")
            if path in ("", "/health"):
                return self._send(200, {"status": "ok", "document": service.kb.doc_label})
            if path == "/stats":
                return self._send(200, service.stats())
            if path.startswith("/entries/"):
                e = service.entry(path.split("/", 2)[2].upper())
                return self._send(200, e) if e else self._send(404, {"error": "entrée inconnue"})
            if path.startswith("/engine/") and engine is not None and not self._engine_authorized():
                return self._send(401, {"error": "jeton de service manquant ou invalide"})
            if path == "/engine/status" and engine is not None:
                return self._send(200, {"rules_loaded": len(engine.repo.rules), "rules_rejected": engine.repo.rejected,
                                        "score_source_errors": engine.score_source_errors,
                                        "ruleset_sha256": engine.repo.ruleset_sha256,
                                        "mode": "development" if engine.include_pending else "strict"})
            if path.startswith("/societies/"):
                s = service.society(path.split("/", 2)[2])
                return self._send(200, s) if s else self._send(404, {"error": "société inconnue"})
            return self._send(404, {"error": "route inconnue"})

        def _engine_post(self, route):
            from .engine import PermissionDenied
            from .engine.context import InputError
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if n <= 0 or n > MAX_ENGINE_BODY:
                    self._drain()
                    return self._send(413 if n > MAX_ENGINE_BODY else 400, {"error": "corps de requête invalide"})
                data = json.loads(self.rfile.read(n).decode("utf-8"))
                if route == "/engine/assess":
                    return self._send(200, engine.assess(data, role=engine_role))
                alert_id = data["alert_id"]
                if not isinstance(alert_id, str) or len(alert_id) > 200:
                    raise ValueError("alert_id")
                return self._send(200, engine.acknowledge(alert_id, engine_role))
            except PermissionDenied:
                return self._send(403, {"error": "rôle non autorisé"})
            except (ValueError, KeyError, TypeError, InputError):
                return self._send(400, {"error": "JSON invalide pour le moteur clinique"})
            except Exception:  # pas de détail interne ni de donnée patiente dans la réponse
                return self._send(500, {"error": "erreur interne du moteur clinique"})

        def _drain(self):
            """Lit (et ignore) le corps annoncé avant une réponse d'erreur : sinon Windows peut réinitialiser la
            connexion avant que le client ait lu la réponse (erreur intermittente WinError 10053)."""
            try:
                n = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return
            if 0 < n <= DRAIN_LIMIT:
                self.rfile.read(n)

        def do_POST(self):
            route = urlparse(self.path).path.rstrip("/")
            if engine is not None and route in ("/engine/assess", "/engine/acknowledge"):
                if not self._engine_authorized():
                    self._drain()
                    return self._send(401, {"error": "jeton de service manquant ou invalide"})
                return self._engine_post(route)
            if route != "/ask":
                self._drain()
                return self._send(404, {"error": "route inconnue"})
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if n <= 0 or n > MAX_BODY:
                    self._drain()
                    return self._send(413 if n > MAX_BODY else 400, {"error": "corps de requête invalide"})
                data = json.loads(self.rfile.read(n).decode("utf-8"))
                question = data["question"]
                if not isinstance(question, str) or not question.strip() or len(question) > 2000:
                    raise ValueError("question")
            except (ValueError, KeyError, TypeError):
                return self._send(400, {"error": "JSON attendu : {\"question\": \"…\"} (1 à 2000 caractères)"})
            return self._send(200, service.ask(question, use_llm=bool(data.get("use_llm", False))))

    return Handler


def serve(service, host: str = "127.0.0.1", port: int = 8765, engine=None, engine_role: str = "physician",
          allow_origin="*", engine_token=None):
    httpd = ThreadingHTTPServer((host, port), make_handler(service, allow_origin=allow_origin, engine=engine,
                                                           engine_role=engine_role, engine_token=engine_token))
    print("HawaeMD RAG : http://%s:%d  (POST /ask)" % (host, port))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
