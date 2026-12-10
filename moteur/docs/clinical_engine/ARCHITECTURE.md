# Moteur clinique HawaeMD — architecture et spécification technique

Version du moteur : 0.1.0 (05/12/2026). Code : `src/hawaemd_rag/engine/`. Données : `data/clinical_engine/`.
Architecture visée et contrats d'interface : `ARCHITECTURE_CIBLE.md`, `schemas/` (JSON Schema du cas, de la règle et de l'évaluation).
Bibliothèque standard Python uniquement (comme le moteur RAG) ; aucune nouvelle dépendance.

## 1. Quatre responsabilités séparées

```mermaid
flowchart LR
    subgraph Connaissance
      KB[(Base clinique<br/>8 746 recommandations<br/>VERIFIED, versionnées)]
    end
    U[Médecin / dossier] -->|observations datées JSON| CTX[Contexte patient temporel<br/>engine/context.py]
    KB --> RAG[A. RAG extractif<br/>service.py, clinical.py]
    KB -->|textes des sources| RULES[(Règles ancrées<br/>data/clinical_engine/rules)]
    RULES --> ENG[C. Moteur déterministe<br/>urgences → règles → scores]
    CTX --> ENG
    ENG --> VAL[D. Validateur indépendant<br/>recalcul depuis le texte des sources]
    KB --> VAL
    VAL --> OUT[Évaluation structurée<br/>16 rubriques + empreinte SHA-256]
    LLM[B. LLM facultatif<br/>reformulation] -.texte proposé.-> VAL
    RAG -->|citations| U
    OUT --> U
    OUT --> AUD[(Journal d'audit<br/>pseudonymisé)]
```

| Bloc | Fait | Ne fait jamais |
|---|---|---|
| A. RAG (`service.py`, `clinical.py`) | retrouve et cite les recommandations, versions, pages | exécuter une décision |
| B. LLM (`llm.py`) | reformuler un contexte fourni | publier sans contrôle ; contredire une règle (le validateur rejette tout nombre, identifiant ou « urgence » absents de l'évaluation : `validate_narrative`) |
| C. Moteur (`engine/`) | appliquer des règles et scores ancrés, signaler critères, risques, manques, contradictions | poser un diagnostic, compléter une donnée, inventer un seuil ou une dose, calculer ou adapter une posologie (les posologies imprimées dans les sources sont citées mot pour mot : registre `dosing/`, depuis le 09/12/2026) |
| D. Validateur (`engine/validator.py`) | relire les tables dans le texte des chunks, refaire les calculs, vérifier sources, ancienneté, applicabilité, contre-indications | réutiliser les tables codées du moteur |

## 2. Modules

| Module (cahier des charges) | Fichier | Contenu |
|---|---|---|
| 1. Contexte patient | `context.py`, `variables.json` | statuts `recorded / unknown / not_documented / not_performed / not_applicable / outdated / conflicting / invalid` ; absent = `not_documented`, jamais négatif ; AG vieilli à la date de référence ; datation retenue (`dating_reference`) ; durée de validité par variable ; bornes techniques de saisie ; variables dérivées tracées (âge, IMC, AG, multiparité) |
| 2. Règles | `rules.py`, `rules/*.json` | schéma, ancrage des seuils, statut, empreinte, signature, logique de Kleene, activation dynamique (`trigger_variables`) |
| 9. Scores | `scores.py` | RCOG MTEV 2026 (intervalle min-max), OMS IMC, miniPIERS, O-RADS (libellé) ; contrôle des tables contre les sources au démarrage |
| 12. Urgences | `engine.py`, `rules/urgences.json` | règles `emergency` évaluées en premier, puis `alert` (triées par gravité) ; `met` → alerte ; critères atteints mais grossesse inconnue → alerte `possible` avec la liste à confirmer ; une urgence rejetée par le validateur reste affichée ; accusé de réception journalisé |
| 11. Risque | `scores.py` | aucune probabilité inventée ; miniPIERS = probabilité du modèle publié, avec ses limites |
| 10. Différentiel | `differential.py`, `presentations/*.json` | présentations déclenchées ; hypothèses « à ne pas manquer » d'abord, puis éléments en faveur établis ; éléments absents, inconnus, contraires ; citation de garde ; examens cités |
| 13. Contradictions | `contradictions.py` | conflits de valeurs, datations discordantes, grossesse/AG, grossesse/post-partum, parité/gestité, AG > 45 SA, HGPO postérieure au terme ; statut `unresolved` |
| 14. Données manquantes | `engine._missing` | obligatoire / recommandée, statut de la donnée, règle ou score concerné ; contre-indications obligatoires |
| 15. Décision | `engine.py` | évaluation structurée, citations verbatim, divergences, limites, abstentions, avertissement « décision du médecin » |
| D. Validateur | `validator.py` | voir § 1 |
| Audit / observabilité | `audit.py` | JSONL ajout seul, HMAC du patient, aucune valeur clinique ; `metrics` (règles déclenchées, alertes, manques, contradictions, rejets, abstentions, usages de règles non signées, durées) |
| Réévaluation | `engine.diff_assessments` | changements de résultats de règles et de scores, alertes nouvelles/résolues, données utilisées |

Modules 3 à 8 et 10 (domaines cliniques, différentiel) : voir `VALIDATION_ET_FEUILLE_DE_ROUTE.md` et `COUVERTURE.md`.

## 3. Modèle de données d'une règle

Champs obligatoires (contrôlés au chargement) : `rule_id`, `version`, `title`, `domain`, `subdomain`, `pathology_ids`
(taxonomie du référentiel : 169 fiches OB/GY/ON/PM/EC), `kind` (emergency, alert, diagnostic_criterion, risk,
recommendation, information), `severity`, `priority`, `applicability` (inclusion), `criteria`, `required_variables`,
`action` (`message` fixe + `quote_refs` cités mot pour mot), `evidence` (identifiants de la base clinique),
`status`, `limitations`, `effective_date`, `tests`. Facultatifs : `trigger_variables`, `exclusions`, `optional_variables`,
`contraindication_checks`, `divergences`, `interpretation_notes`, `conflicts_with`, `depends_on`, `supersedes`,
`reviewer`, `reviewed_at`, `validated_sha256`, `review_note`.

Conditions : `{"all": […]}`, `{"any": […]}`, `{"not": …}`, `{"always": true}`, feuilles `{"var", "op"}` avec
`op` ∈ `>= > <= < == !=`, `between`, `is_true`, `is_false`, `in`, `known`, et opérateurs temporels sur l'historique :
`observed_within` (`days` ancré dans la source), `rising` / `falling` (deux dernières dates comparables, sans seuil).
Liens entre règles : `depends_on` (règles qui doivent être `met` ; ordre d'exécution topologique, cycles refusés),
`conflicts_with` (deux règles atteintes = contradiction `rule_conflict`, jamais résolue automatiquement),
`supersedes` (la règle remplacée passe `superseded`, inactive et tracée dans `rules_inactive`), statut `deprecated`
(désactivation). Branches d'action : `action_branches` (`when`, `message`, `quote_refs`) ; première branche vraie,
branche indéterminée si une condition précédente est inconnue (action générale conservée). Affichage (décision du relecteur, 10/12/2026) : message général de la règle puis message de la branche (« général — branche »), citations de la branche en tête puis celles du message général ; champs `general_message` et `branch_message` dans la sortie. Seuil numérique ⇒ `anchor` obligatoire (chaîne présente dans une
source citée et contenant le nombre). Plusieurs unités : `by_unit` (valeur et ancrage imprimés par la source pour chaque
unité ; aucune conversion).

Résultats d'une règle : `not_triggered`, `not_applicable`, `excluded`, `not_met`, `met`, `possible` (urgence seulement),
`indeterminate`. Logique trivalente : une donnée inconnue ne rend jamais une condition fausse.

## 4. Cycle de vie et versionnement

```
draft → pending_validation → (signature du relecteur) validated → deprecated / superseded
```

* `python -m hawaemd_rag.engine sign-rule <ID> --reviewer "…"` écrit `status`, `reviewer`, `reviewed_at` et
  `validated_sha256` = empreinte du contenu clinique. Toute modification ultérieure du contenu fait retomber la règle
  en `pending_validation` au chargement (pas d'activation silencieuse). Retour arrière : `git revert` du fichier de règles
  (les fichiers sont versionnés ; l'empreinte du jeu actif `ruleset_sha256` figure dans chaque évaluation et dans l'audit).
* Historique et retour arrière : `history <ID>` (versions successives tirées de git, statut, relecteur, empreinte) ;
  `assess cas.json --rules-rev <commit>` réévalue avec les règles et présentations de cette révision (dictionnaire de
  variables, code des scores et base clinique actuels, signalé dans `engine.rules_source`).
* Non-régression : `regression` compare 12 cas de référence (`tests/engine_regression.json`) au résumé clinique
  attendu ; `regression --update` après un changement voulu, avec relecture du diff.
* Activation dynamique des scores (`scores.SCORE_TRIGGERS`) et du différentiel : rien n'est calculé ni réclamé
  sans donnée déclenchante (pas d'AMH demandée à une patiente hors PMA).
* Mode `strict` (`--strict`, `include_pending=False`) : seules les règles signées sont actives (production). Mode
  développement (défaut) : les règles non signées sont évaluées et étiquetées « en attente de validation ».
* Mise à jour d'une recommandation : une règle citant un identifiant disparu ou devenu non VERIFIED est refusée au
  chargement (`python -m hawaemd_rag.engine check`), ce qui liste les règles touchées. Une source de plus de 10 ans
  est signalée par le validateur.

## 5. Interfaces

CLI (`PYTHONPATH=src python -m hawaemd_rag.engine …`) : `check`, `test-rules`, `assess cas.json [--strict] [--previous
ancien.json] [--audit f.jsonl]`, `sign-rule`, `metrics f.jsonl`, `coverage --out docs/clinical_engine/COUVERTURE.md`,
`serve [--port 8766] [--strict] [--role physician]`.

HTTP (`server.py`, si un moteur est fourni) :

| Route | Corps | Réponse |
|---|---|---|
| `GET /engine/status` | — | règles chargées / refusées, écarts des tables de scores, `ruleset_sha256`, mode |
| `POST /engine/assess` | cas JSON (≤ 200 000 octets) | évaluation structurée |
| `POST /engine/acknowledge` | `{"alert_id": "…"}` | accusé de réception journalisé |

Erreurs : 400 (JSON invalide ou cas non conforme à `schemas/case.schema.json`), 403 (rôle), 413 (taille), 500 sans détail interne. Les routes RAG existantes sont
inchangées.

Format d'entrée : voir `examples/clinical_engine/cas_prééclampsie_sévère.json` (cas fictif).

## 6. Décisions d'architecture

1. **Ancrage textuel des seuils** plutôt que saisie libre : même principe que le contrôle d'ancrage des réponses RAG.
2. **Pas de conversion d'unités** : le seuil est celui que la source imprime pour l'unité saisie (0,92 g/l ≠ 5,1 mmol/l
   exactement).
3. **Intervalle min-max pour les scores additifs** : on conclut seulement si tout l'intervalle est du même côté du seuil.
4. **Recommandation médicamenteuse suspendue, pas masquée**, tant qu'une contre-indication obligatoire n'est pas
   documentée ; la posologie citée par la source (registre `dosing/`) n'est affichée qu'une fois les contre-indications
   documentées, jamais calculée ni adaptée, et recontrôlée dans le texte de la source par le validateur indépendant.
5. **Validateur fondé sur le texte des sources**, pour qu'une erreur de transcription dans le code ne soit pas
   reproduite par le contrôle.
6. **Aucune donnée patiente stockée** par le moteur ; l'audit ne contient que des pseudonymes et des identifiants.
7. **Empreinte déterministe** (`assessment_sha256`) de chaque évaluation : rejouabilité et non-régression.

## 7. Interopérabilité (préparée, non implémentée)

Variables avec code LOINC certain : PAS 8480-6, PAD 8462-4, poids 29463-7, taille 8302-2, IMC 39156-5. Un adaptateur
FHIR R4 (`Observation` → observation du moteur ; `RiskAssessment` / `DetectedIssue` ← alertes et scores) peut être
ajouté sans toucher au noyau : le contexte n'accepte que le format JSON documenté. HL7 v2, DICOM et imagerie : non
traités ; le moteur n'interprète aucune image (O-RADS = catégorie saisie par l'échographiste).

## 8. Déploiement

* Prérequis : Python ≥ 3.9 (testé avec 3.15), aucune dépendance supplémentaire.
* Vérification avant mise en service : `python -m hawaemd_rag.engine check` (code retour 0), `test-rules`,
  `python -W ignore -m unittest discover -s tests`.
* Production : `serve --strict` derrière un mandataire inverse authentifiant (TLS, identité, rôle) ; définir
  `HAWAEMD_AUDIT_KEY` (secret) pour des pseudonymes stables ; sauvegarder `reports/engine_audit.jsonl`.
