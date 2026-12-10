# -*- coding: utf-8 -*-
"""Adaptateur LLM facultatif (serveur compatible OpenAI : Ollama, llama.cpp, vLLM…). Désactivé par défaut.

Le LLM ne peut jamais publier sa réponse sans passer par `grounding.verify_llm_answer` ; en cas de rejet, la
réponse extractive (déjà ancrée) est renvoyée.
"""
import json
import urllib.request
from typing import List

SYSTEM_PROMPT = (
    "Tu es un assistant de recherche documentaire médical. Tu réponds EXCLUSIVEMENT à partir du CONTEXTE fourni, "
    "composé d'extraits du « Référentiel des pathologies et des sociétés savantes sources du RAG ». "
    "Règles : (1) n'utilise aucune connaissance extérieure ; (2) si le contexte ne permet pas de répondre, réponds "
    "exactement « Information absente du document. » ; (3) ne donne aucune recommandation clinique, dose ou "
    "conduite à tenir ; (4) cite les identifiants entre crochets, par exemple [OB-20] ; (5) toute citation textuelle "
    "est reproduite à l'identique entre guillemets « » ; (6) réponds en français, de façon brève."
)


class OpenAICompatLLM:
    def __init__(self, base_url: str = "http://localhost:11434/v1", model: str = "llama3.1:8b", api_key: str = None,
                 timeout: float = 60.0):
        self.base_url, self.model, self.api_key, self.timeout = base_url.rstrip("/"), model, api_key, timeout

    def generate(self, system: str, user: str, temperature: float = 0.0) -> str:
        body = json.dumps({"model": self.model, "temperature": temperature,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode("utf-8")
        req = urllib.request.Request(self.base_url + "/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        if self.api_key:
            req.add_header("Authorization", "Bearer " + self.api_key)
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def build_user_prompt(question: str, evidence: List[dict]) -> str:
    ctx = "\n".join("- " + json.dumps(e, ensure_ascii=False, sort_keys=True) for e in evidence)
    return "CONTEXTE :\n%s\n\nQUESTION : %s" % (ctx, question)
