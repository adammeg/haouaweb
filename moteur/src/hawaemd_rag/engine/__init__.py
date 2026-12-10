# -*- coding: utf-8 -*-
"""Moteur clinique déterministe HawaeMD (indépendant du LLM et du RAG).

Responsabilités séparées : le RAG retrouve et cite (hawaemd_rag.service), le LLM facultatif reformule sous contrôle
d'ancrage (hawaemd_rag.llm / grounding), ce moteur exécute des règles et des scores ancrés dans des recommandations
VERIFIED, et le validateur indépendant (engine.validator) recontrôle ses conclusions. Voir docs/clinical_engine/.
"""
from .engine import ClinicalEngine, PermissionDenied, diff_assessments  # noqa: F401
