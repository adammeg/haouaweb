# Phase 2 — Architecture cible du moteur clinique HawaeMD

Date : 05/12/2026. Ce document décrit l'architecture **complète visée** et ses interfaces. `ARCHITECTURE.md` décrit ce
qui est **construit** ; chaque composant ci-dessous porte son statut : EXISTANT, PARTIEL ou À CONSTRUIRE.
Les contrats d'interface sont implémentés et testés dans `src/hawaemd_rag/engine/contracts.py` et exportés en JSON
Schema dans `docs/clinical_engine/schemas/`.

## 1. Invariants (non négociables, déjà appliqués)

1. Aucune connaissance clinique hors de la base vérifiée : tout seuil, critère, citation provient d'une recommandation
   ou d'un chunk VERIFIED (ou relu), avec ancrage textuel contrôlé.
2. Le moteur est déterministe : même cas + même jeu de règles = même empreinte `assessment_sha256`.
3. Donnée absente ≠ négative ; inconnu ≠ faux (logique trivalente) ; aucune valeur complétée.
4. Aucune règle active en production sans signature du relecteur liée à l'empreinte de son contenu.
5. Une urgence n'est jamais masquée ni retardée par une donnée de routine manquante.
6. Le LLM ne décide pas : il propose des données (à confirmer par le médecin) et rédige des textes (à valider).
7. Le moteur ne pose pas de diagnostic et ne prescrit pas ; la décision appartient au médecin. Il ne calcule ni n'adapte
   aucune dose ; depuis le 09/12/2026 (décision du relecteur), il affiche les posologies imprimées dans les sources de la
   base, citées mot pour mot avec leur source (registre `data/clinical_engine/dosing/`, `engine/dosing.py`).

## 2. Vue d'ensemble

```mermaid
flowchart TB
  subgraph ACQ[1. Acquisition des données]
    UI[Saisie structurée<br/>interface médecin]:::todo
    FHIR[Adaptateur FHIR R4 / DPI]:::todo
    EXT[Extraction LLM<br/>texte libre → observations]:::todo
    CONF{Confirmation<br/>par le médecin}:::done
  end
  subgraph CTXL[2. Contexte patient]
    CTX[Contexte temporel<br/>context.py]:::done
    STORE[(Historique des évaluations<br/>pseudonymisé)]:::todo
  end
  subgraph KNOW[3. Connaissance]
    KB[(Base clinique vérifiée)]:::done
    RULES[(Règles par domaine<br/>rules/*.json)]:::part
    SCORES[(Registre des scores)]:::part
    DDX[(Présentations cliniques<br/>diagnostic différentiel)]:::part
    POL[(Politique de preuves<br/>et de divergences)]:::part
  end
  subgraph EXE[4. Exécution déterministe]
    ORCH[Orchestrateur<br/>engine.py]:::done
    EMG[Urgences]:::part
    DOM[Règles de domaine]:::part
    SC[Scores / risque]:::part
    DIF[Différentiel]:::part
    CON[Contradictions]:::done
    MIS[Données manquantes]:::done
  end
  subgraph CTRL[5. Contrôle]
    VAL[Validateur indépendant]:::done
    NARR[Contrôle des textes LLM]:::done
  end
  subgraph OUT[6. Restitution]
    ASS[Évaluation structurée]:::done
    SUM[Résumé rédigé par LLM]:::todo
    RAG[Recherche documentaire RAG]:::done
  end
  subgraph GOV[7. Gouvernance]
    AUTH[Rédaction et revue des règles]:::part
    WATCH[Veille des recommandations]:::todo
    AUD[(Audit + métriques)]:::done
  end
  UI & FHIR --> CTX
  EXT --> CONF --> CTX
  CTX --> ORCH
  KB --> RULES & SCORES & DDX
  RULES & SCORES & DDX & POL --> ORCH
  ORCH --> EMG --> DOM --> SC --> DIF --> CON --> MIS --> VAL --> ASS
  ASS --> SUM --> NARR
  ASS --> STORE
  ORCH --> AUD
  WATCH --> RULES
  AUTH --> RULES
  classDef done fill:#d9f2d9,stroke:#2e7d32
  classDef part fill:#fff4cc,stroke:#b38f00
  classDef todo fill:#f2f2f2,stroke:#777,stroke-dasharray: 4 3
```

Légende : vert = EXISTANT, jaune = PARTIEL, gris pointillé = À CONSTRUIRE.

## 3. Composants, responsabilités et interfaces

| Composant | Responsabilité | Interface (contrat) | Statut |
|---|---|---|---|
| Saisie structurée | formulaire médecin → cas | `CASE_SCHEMA` | À CONSTRUIRE (`web/app` en cours côté utilisateur) |
| Adaptateur FHIR | `Observation`, `Condition` → observations ; alertes → `DetectedIssue`, scores → `RiskAssessment` | `ObservationSource` → `CASE_SCHEMA` | À CONSTRUIRE |
| Extraction LLM | texte libre → observations **proposées** | `ClinicalExtractor` ; provenance `llm_extraction`, refusée par le moteur sans `confirmed_by_clinician: true` | contrat EXISTANT, extracteur À CONSTRUIRE |
| Contexte patient | statuts, temporalité, conflits, dérivées | `PatientContext`, `variables.json` | EXISTANT |
| Historique | évaluations précédentes pour la réévaluation | `AssessmentStore` (pseudonymisé, sans valeurs dans l'audit) | À CONSTRUIRE (aujourd'hui : fichier passé à `--previous`) |
| Base clinique | recommandations, chunks, versions, statuts | `KnowledgeSource` (`get`, `citation`) | EXISTANT |
| Règles | critères exécutables ancrés | `RULE_SCHEMA` + contrôle d'ancrage | EXISTANT (15 règles) |
| Scores | calculs et classifications | registre `scores.REGISTRY` + contrôle contre la source | EXISTANT (6 scores) |
| Différentiel | hypothèses classées par éléments explicites | `PRESENTATION_SCHEMA`, `engine/differential.py` (§ 6) | PARTIEL (cadre fait, 1 présentation) |
| Politique de preuves | ordre de priorité des sociétés, règles de divergence | `evidence_policy.json`, `engine/evidence.py` | EXISTANT (tous les rangs décidés par le relecteur, 05/12/2026) |
| Orchestrateur | ordre d'exécution, abstention, empreinte | `ClinicalEngine.assess(case, role) → ASSESSMENT_SCHEMA` | EXISTANT |
| Validateur | recalculs, sources, contre-indications, textes LLM | `IndependentValidator` | EXISTANT |
| Résumé LLM | texte lisible de l'évaluation | `NarrativeWriter` ; publié seulement si `validate_narrative` ≠ `rejected` | contrat EXISTANT, rédacteur À CONSTRUIRE |
| Authentification | identité et rôle | `Authenticator` (jeton → rôle) ; aujourd'hui rôle fixé au démarrage | À CONSTRUIRE |
| Revue des règles | relecture, signature, retour arrière | CLI `sign-rule`, git, empreintes | PARTIEL (pas d'interface de revue) |
| Veille | une recommandation change → règles touchées | `check` refuse les règles dont la source a disparu ou n'est plus VERIFIED | PARTIEL (pas de détection des nouvelles éditions) |
| Audit / métriques | traçabilité dé-identifiée | `audit.py`, `metrics` | EXISTANT |

## 4. Flux

**a. Évaluation.** Cas (`CASE_SCHEMA`) → contrôle du schéma (rejet 400 si la structure est invalide) → contexte →
urgences → règles par priorité → scores → validateur → contradictions → données manquantes → évaluation
(`ASSESSMENT_SCHEMA`) → audit.

**b. Réévaluation.** Nouveau cas + évaluation précédente → `diff_assessments` (règles et scores changés, alertes
nouvelles ou résolues, données utilisées). Cible : l'évaluation précédente est lue dans `AssessmentStore`.

**c. Urgence.** Les règles `emergency` passent en premier ; résultat `met` ou `possible` → alerte avec `alert_id`
déterministe ; accusé de réception par `POST /engine/acknowledge` (journalisé).

**d. Rédaction d'une règle.** Le rédacteur choisit des recommandations VERIFIED → écrit la règle (JSON) avec ancrages et
cas de test → `check` + `test-rules` → relecture clinique → `sign-rule` → commit. Toute modification ultérieure du
contenu annule la signature.

**e. Nouvelle édition d'une recommandation.** Ré-extraction dans la base (scripts existants, ancienne édition retirée
par `skip`) → `check` signale les règles dont une source a disparu → réécriture et nouvelle signature. Cible : rapport
automatique des règles, scores et tests touchés par document.

**f. Extraction par LLM.** Texte libre → `ClinicalExtractor.extract` → observations avec `provenance:
"llm_extraction"` et `confirmed_by_clinician: false` → affichage au médecin → confirmation champ par champ → le moteur
n'accepte que les observations confirmées (contrôle implémenté).

**g. Résumé par LLM.** Évaluation → `NarrativeWriter.write` → `validate_narrative` (nombres, identifiants, urgence,
diagnostic) → publié seulement si non rejeté ; l'évaluation structurée reste la référence.

## 5. Taxonomie clinique et modules de domaine

Les modules 3 à 8 du cahier des charges ne sont pas du code séparé : ce sont des **fichiers de règles et de scores par
domaine**, exécutés par le même noyau. La taxonomie est celle du référentiel (169 fiches, 22 sections), déjà portée par
`pathology_ids` dans chaque règle.

| Module du cahier des charges | Sections du référentiel | Fichier(s) de règles cible | Statut |
|---|---|---|---|
| 3. Obstétrique | OB-A à OB-J | `obstetrique.json`, `urgences.json` | PARTIEL |
| 4. Gynécologie | GY-A à GY-G | `gynecologie.json` | PARTIEL (torsion) |
| 5. Onco-gynécologie | ON-A, ON-C | `oncologie.json` + score FIGO GTN | PARTIEL |
| 6. PMA | PM | `pma.json` | PARTIEL (SHO) |
| 7. Sénologie | ON-B | `senologie.json` | À CONSTRUIRE |
| 8. Échographie / imagerie | EC | `imagerie.json` + scores (O-RADS…) | PARTIEL |

Règles propres à chaque domaine, imposées par le cahier des charges et à appliquer à la rédaction :
- obstétrique : seuils dépendant du terme exprimés avec une condition sur `ga_days` / semaines révolues ;
- oncologie : jamais de stade sans toutes les variables de stadification ; « suspicion » et « confirmation
  histologique » sont deux variables distinctes ;
- PMA : aucun protocole ni dose ; contre-indications obligatoires (`contraindication_checks`) ;
- sénologie : dépistage et diagnostic sont deux contextes d'applicabilité distincts ;
- imagerie : mesures structurées, compte rendu et interprétation d'image sont trois provenances distinctes ; le moteur
  n'interprète aucune image.

## 6. Diagnostic différentiel (module 10) — implémenté le 05/12/2026

Fichier `data/clinical_engine/presentations/*.json`, un objet par présentation clinique (ex. douleur pelvienne aiguë
avec test de grossesse positif) :

```json
{"presentation_id": "...", "trigger": {"all": [...]}, "evidence": [{"ref": "<id VERIFIED>"}],
 "hypotheses": [{"label": "...", "must_not_miss": true,
                 "supporting": [{"var": "...", "op": "is_true", "evidence_ref": "..."}],
                 "against": [{"var": "...", "op": "is_true", "evidence_ref": "..."}],
                 "required_investigations_refs": ["<id VERIFIED>"]}]}
```

Classement : d'abord les hypothèses « à ne pas manquer », puis par nombre d'éléments en faveur établis, sans
probabilité ; un élément contre n'élimine jamais une hypothèse « à ne pas manquer » (pas de fausse réassurance) ;
éléments inconnus listés comme données manquantes. Chaque hypothèse et chaque élément cite sa source.

Implémentation : `engine/differential.py`, fichiers `data/clinical_engine/presentations/*.json`. Au chargement, chaque
libellé d'élément (`anchor`) doit figurer mot pour mot dans le texte de sa source, chaque seuil dans son libellé, et
toute hypothèse « à ne pas manquer » doit avoir une citation de garde (`reassurance_guard_ref`). Signature :
`sign-rule DDX-…`. L'évaluation porte une rubrique `differential` ; les examens cités par les hypothèses alimentent
`recommended_investigations`.

Première présentation, `DDX-DOUL-PELV-HCG-001` (douleur abdominale ou pelvienne avec test de grossesse positif) :
grossesse extra-utérine (22 éléments, NICE NG126 1.4.3 et 1.4.4 ; garde 1.4.8) et torsion d'annexe (3 éléments,
ACOG CO 783 ; garde R03) ; examens NICE NG126 1.5.1 et ACR (variante 1). Déclarée non exhaustive : la fausse couche et
les causes non gynécologiques n'ont pas d'éléments sourcés dans la base.

## 7. Politique de preuves et de divergences (implémentée le 05/12/2026)

Fichier `data/clinical_engine/evidence_policy.json` (à valider par le relecteur) : juridiction de déploiement,
ordre de priorité des organismes par domaine (ex. France : HAS / CNGOF, puis sociétés européennes, puis NICE / RCOG /
ACOG / OMS), ancienneté maximale avant signalement (10 ans aujourd'hui), conduite en cas de divergence non résolue
(afficher les deux positions et demander le jugement du médecin : comportement actuel). Le moteur ne choisit jamais
silencieusement une source : la politique appliquée est citée dans l'évaluation.

Décision du relecteur (05/12/2026) : **HAS et CNGOF en premier**. Implémentation : `data/clinical_engine/evidence_policy.json`
(rang 1 HAS, CNGOF ; rang 2 autres organismes français ; rang 3 Europe ; rang 4 international ; rang 5 Royaume-Uni,
États-Unis, Canada, Tunisie ; rang 6 non classé), portées lues dans le glossaire du référentiel (`data/kb/societes.jsonl`).
Chaque alerte ou recommandation porte `evidence_policy` : rangs cités, source désignée quand les rangs diffèrent,
signalement « aucune source HAS / CNGOF citée ». Les citations sont ordonnées par rang ; aucune n'est retirée.

## 8. Modèle de données cible (§ 7 du cahier des charges)

| Entité | Aujourd'hui | Cible |
|---|---|---|
| Domaines, conditions | taxonomie du référentiel (`data/kb/`) | inchangé |
| Règles, conditions, actions | `rules/*.json` (git) | inchangé ; interface de revue au-dessus |
| Scores, variables | `scores.py`, `variables.json` | tables des scores en JSON quand leur nombre augmentera |
| Sources, versions | base clinique (JSONL, SHA-256) | inchangé |
| Contre-indications | `contraindication_checks` par règle | inchangé |
| Alertes, accusés | évaluation + audit | `AssessmentStore` |
| Évaluations | renvoyées, non stockées | `AssessmentStore` pseudonymisé (hébergement HDS si données identifiantes) |
| Résultats de validation | dans l'évaluation | idem |
| Cas de test | `tests` dans chaque règle + `tests/test_engine.py` | + jeux de validation clinique écrits par le relecteur |
| Événements d'audit | `reports/engine_audit.jsonl` | stockage protégé (chiffré, en ajout seul) |

Choix : pas de base de données pour la connaissance (fichiers versionnés, relisibles, déjà en place). Le dossier
patient reste la source de vérité des données patientes ; le moteur est sans état.

## 9. Sécurité (cible)

Mandataire inverse TLS + OIDC → `Authenticator` donne le rôle ; CORS limité à l'origine de l'interface ; audit chiffré ;
aucune donnée patiente dans les journaux ; extraction LLM exécutée localement (pas d'envoi de texte clinique à un
service externe sans accord explicite). Détail et qualification réglementaire : `SECURITE.md`.

## 10. Exigences non fonctionnelles

| Exigence | Cible | Mesure actuelle |
|---|---|---|
| Temps d'une évaluation | < 100 ms (sans LLM) | ≈ 4 ms (cas de démonstration) |
| Déterminisme | empreinte identique sur rejeu | testé |
| Démarrage (chargement + contrôles d'ancrage) | < 5 s | ≈ 1 s |
| Dépendances | bibliothèque standard | respecté |

## 11. Décisions d'architecture (ADR)

| N° | Décision | Raison |
|---|---|---|
| 1 | Seuils ancrés mot pour mot dans la base | aucune valeur clinique inventée ; même principe que le RAG |
| 2 | Domaines = données, pas code | ajouter un domaine sans toucher au noyau |
| 3 | Validateur relisant le texte des sources | une erreur de codage n'est pas reproduite par le contrôle |
| 4 | Logique trivalente et intervalles | jamais de conclusion à partir d'une absence |
| 5 | Signature liée à l'empreinte du contenu | pas d'activation silencieuse |
| 6 | Extraction LLM soumise à confirmation | le LLM ne fait jamais entrer une donnée seul |
| 7 | Moteur sans état, DPI source de vérité | minimisation des données de santé |
| 8 | Contrats en JSON Schema validés au runtime | intégrations (interface, FHIR, LLM) testables séparément |

## 12. Suite (phases 3 à 9 du cahier des charges)

Phase 3 (noyau) : faite. Phases 4-6 (modules, scores, sécurité clinique) : partielles, voir
`VALIDATION_ET_FEUILLE_DE_ROUTE.md`. Prochaines étapes proposées, dans l'ordre :
1. politique de preuves : faite et entièrement validée ;
2. cadre du diagnostic différentiel : fait, première présentation `DDX-DOUL-PELV-HCG-001` ; présentations suivantes à écrire ;
3. scores Bologne et POSEIDON : faits ;
4. adaptateur FHIR et `AssessmentStore` ; 5. extracteur LLM local derrière le contrat de confirmation.
