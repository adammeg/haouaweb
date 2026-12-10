# Phase 1 — Audit de l'existant (05/12/2026)

Périmètre inspecté : `hawaemd_rag/` (branche `feat/kb-sources-scores-obstetrique`, 19 commits), dossier parent `hawaemd/`
(PDF déposés, logos, `audit hawaemd.txt` vide). Aucun autre dépôt HawaeMD sur ce poste ; « Hawae Assist », cité dans le
rapport d'extraction comme consommateur des scores, n'est **pas** présent ici (son code n'a pas pu être audité).

État de départ : 83 tests unitaires OK (175 s), évaluation clinique 254/254 (selon CLAUDE.md, non relancée ici).
Modifications non commitées de l'utilisateur trouvées et **laissées intactes** : `src/hawaemd_rag/cli.py` (commande `app`),
`src/hawaemd_rag/webapp.py`, `web/app/`, `HawaeMD.cmd`.

## Inventaire des composants

| Composant demandé | Ce qui existe | Classement |
|---|---|---|
| A. Moteur RAG | `index.py` (BM25 + flou, point d'extension dense), `answer.py`, `intents.py`, `clinical.py` (8 746 recommandations, 3 367 chunks, 178 documents, statuts VERIFIED / PARTIALLY_VERIFIED, divergences, licences), `grounding.py` (contrôle d'ancrage) | COMPLETE pour la recherche documentaire extractive |
| Gestion des preuves (§ 6) | Par recommandation : société, document, version, date, page, URL, SHA-256 du document, force et niveau de preuve séparés, divergences, `clinical_review.json` | COMPLETE (traçabilité) ; politique de résolution des divergences : MISSING (divergences conservées, non arbitrées) |
| B. Orchestration LLM | `llm.py` : adaptateur OpenAI-compatible, désactivé par défaut ; réponse LLM publiée seulement si `verify_llm_answer` l'accepte | PARTIALLY IMPLEMENTED (reformulation seulement ; aucune extraction structurée de données patientes) |
| C. Moteur clinique déterministe | aucun | MISSING → créé (`src/hawaemd_rag/engine/`) |
| D. Validateur indépendant | `validate.py` valide l'**ingestion** du PDF ; `grounding.py` valide le **texte** des réponses ; rien ne recontrôle une conclusion clinique | MISSING pour les conclusions cliniques → créé (`engine/validator.py`) |
| Règles cliniques | aucune règle exécutable ; recommandations textuelles uniquement | MISSING → dépôt de règles créé |
| Scores | sources des scores (RCOG GTG 37a 2026, miniPIERS, OMS IMC, O-RADS) extraites et VERIFIED ; aucun calcul | PARTIALLY IMPLEMENTED (sources seules) → calculs créés |
| Dossier patient / consultation | aucune structure | MISSING → contexte patient temporel créé (entrée JSON ; pas de persistance) |
| Base de données | fichiers JSONL versionnés en git ; pas de SGBD | COMPLETE pour la base de connaissances ; MISSING pour des données patientes (choix volontaire : aucune donnée patiente stockée) |
| API | `server.py` (bibliothèque standard : /ask, /stats…), `api_fastapi.py` (facultatif) | COMPLETE pour le RAG → routes `/engine/*` ajoutées |
| Interface | `web/index.html` (référentiel hors ligne), `web/app/` (en cours, non commité) | hors périmètre de cette tâche |
| Tests | 83 tests (ingestion, ancrage, réponses, serveur, fuzz…), jeux golden / held-out / clinique | COMPLETE pour le RAG |
| Sécurité | lecture des fichiers téléchargés en `python -I`, refus de contourner les anti-robots, serveur sur 127.0.0.1, CORS `*` | PARTIALLY IMPLEMENTED (pas d'authentification ni de RBAC, pas de journal d'audit) |

Doublons ou implémentations obsolètes : aucun doublon fonctionnel trouvé. `web/index.html` et `web/template.html` sont
identiques (724 lignes) : gabarit + rendu, voulu par `web/build_index.py`.

Éléments **CLINICALLY UNVALIDATED** : les tables de scores et leurs sources (« validation clinique de ces documents : non
encore donnée », rapport du 29/11/2026). Élément **TECHNICALLY UNSAFE** : aucun dans le moteur RAG ; à noter, `server.py`
répond avec `Access-Control-Allow-Origin: *` (acceptable en local, à restreindre si exposé).

## Contrainte structurante relevée

Le cahier des charges du projet (CLAUDE.md § 2) interdit de compléter une recommandation avec des connaissances
générales. Le moteur clinique applique la même règle aux seuils : **un seuil n'est accepté que s'il figure mot pour mot
dans une recommandation ou un chunk VERIFIED cité par la règle** (contrôle d'ancrage au chargement, témoins négatifs
testés). Conséquence assumée : la couverture clinique du moteur se construit règle par règle, à partir de la base, et
chaque règle reste `pending_validation` jusqu'à la signature du relecteur clinique (première validation globale : 05/12/2026).

## Plan priorisé exécuté (phases 2 à 9)

1. Noyau : contexte temporel, dictionnaire de variables, DSL de règles à logique trivalente, dépôt versionné et ancré.
2. Urgences en premier (hypertension sévère de la grossesse), puis règles et scores dont la source est VERIFIED.
3. Validateur indépendant (recalcul à partir du texte des sources), contradictions, données manquantes, abstention.
4. Audit pseudonymisé, métriques, RBAC, API HTTP, CLI, tests, documentation et carte de couverture.
