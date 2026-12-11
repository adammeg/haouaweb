# Moteur de règles cliniques : architecture, gouvernance, API, exploitation (04/12/2026)

> **Depuis le 10/12/2026, ce moteur TypeScript est le moteur de SECOURS.** La source des règles affichées est le moteur
> clinique Python (`moteur/`, `src/lib/moteur/`) dès qu'il est configuré ; ce moteur-ci ne sert que s'il n'est pas
> configuré, s'il ne répond pas, ou avec `HAWAEMD_ENGINE_DISPLAY=off`. Voir `02-plan-branchement-moteur-python.md`
> (phase 5). Le tiroir Hawae décrit plus bas n'existe plus : sa section s'affiche dans l'onglet Hawae du dossier.
>
> **Ce document décrit le moteur de secours tel qu'il a été livré le 04/12/2026** (modèle, gouvernance, sécurité,
> tests). Ses 12 règles ont toutes un équivalent signé dans le moteur Python (tableau du § 3 du plan). Il sera retiré
> après le mode fantôme sur des dossiers réels : conditions et liste des fichiers dans le plan, phase 5 ; état global et
> étapes restantes dans l'encadré en tête du plan.

Audit préalable : `00-audit.md`. Code : `src/lib/rules/`. Tests : `tests/rules-*.test.mjs`.

## 1. Vue d'ensemble

```
Dossier (PatientSnapshot, examens datés, consultations)
   │  facts.ts : faits normalisés, statut explicite, valeur d'origine, date, terme à la mesure
   │  units.ts : conversions exactes ; unité ambiguë = écartée + anomalie (jamais convertie en silence)
   │  validation.ts : dates, terme, statut de grossesse, antécédents, imports non validés
   ▼
FactSnapshot (snapshotId = empreinte, asOf, issues)
   │  engine.ts : ordre des dépendances, logique à 3 valeurs (conditions.ts), seuils (thresholds.ts)
   │  registry.ts : versions, retour arrière, index des faits (réévaluation incrémentale)
   │  governance.ts + governance-decisions.ts : statut effectif de chaque version
   ▼
EvaluationResult : findings (ACTIVE) · underReview · safety (safety.ts) · conflicts (conflicts.ts)
                   · dataIssues · missingData · trace complète · journal des suppressions · métriques
   │  rag-link.ts : preuves (RAG vérifié), divergences entre sociétés ; assist-bridge.ts : désaccords avec Assist
   │  explain.ts : mode clinique / mode académique (gabarits fixes, aucun texte généré)
   ▼
API (server.ts, /api/rules/*) · panneau « Règles cliniques » (tiroir Hawae) · console admin (lecture seule)
```

## 2. Modèle de données d'une règle (`types.ts`, `Rule`)

| Champ | Contenu |
|---|---|
| `id`, `version` | `DOM-SUJET-000`, version sémantique ; une version publiée est gelée (nouvelle version obligatoire) |
| `name`, `domain`, `subdomain`, `topic`, `objective`, `description` | Description clinique ; `topic` sert à la détection des divergences |
| `requiredFacts`, `optionalFacts` | Faits du catalogue `FACT_CATALOG` |
| `applicability` (inclusion), `exclusion`, `trigger` | Conditions : `all` / `any` / `not`, comparaison à un seuil du registre, `in`, statut d'un fait, fenêtre de terme (à la date d'évaluation ou de la mesure), résultat d'une autre règle, tendance d'une série |
| `thresholds` | Identifiants du registre `thresholds.ts` (chaque seuil : valeur, unité, opérateur, unité du RAG, extrait verbatim) |
| `exceptions`, `limitations` | Traitement documenté des cas particuliers ; limites cliniques |
| `output` | Titre, résumé fidèle à la source, code d'action (pour les conflits) |
| `severity`, `priority`, `urgency` | CRITICAL / HIGH / MODERATE / LOW / INFORMATIONAL ; 0-100 ; immediate → none |
| `references[]` | `ragId`, organisation, document, date de publication, version, numéro, **force et niveau de preuve tels que publiés** (null si absents), extrait verbatim, date de vérification |
| `authoredStatus` + journal | Statut effectif = statut d'écriture + décisions consignées |
| `effectiveDate`, `lastReviewDate` | Dates |
| `tests[]` | Cas déclarés ; au moins un déclenchant, un non déclenchant, un « donnée manquante » |
| `dependsOn`, `subsumedBy`, `contraindications` | Dépendances (ordre, cycles refusés), subsomption justifiée, contre-indications (conflit signalé) |
| `requiresPhysicianConfirmation` | Le résultat demande une confirmation explicite |

Statuts des données : `confirmed`, `suspected` (import non validé, dérivation non validée), `excluded`, `unknown` (illisible, unité ambiguë), `not_assessed`, `not_applicable`.

### Sémantique d'exécution

| Applicabilité | Exclusion | Déclencheur | Résultat |
|---|---|---|---|
| FAUX | — | — | `not_applicable` |
| — | VRAI | — | `not_applicable` |
| VRAI | FAUX | VRAI | `triggered` |
| INCONNU | non VRAI | VRAI | `indeterminate` + `triggerMet` (population à confirmer) |
| — | — | FAUX | `not_triggered` |
| — | — | INCONNU | `indeterminate` (données manquantes listées) |
| erreur de définition (unité, opérateur) | | | `error` (jamais « non déclenché ») |

Actionnable = règle `ACTIVE` + `triggered` + données toutes validées + aucune contre-indication + non suspendue.

## 3. Catalogue (12 règles)

### 3.1 Lot obstétrique 1.0.0 : ACTIF (validé et activé le 04/12/2026)

| Règle | Source vérifiée (RAG) | Sévérité proposée |
|---|---|---|
| OBS-HTA-001 Urgence hypertensive (≥ 160/110) | ESC 2025, RT13-02 (classe I, niveau C) | CRITICAL, immédiate |
| OBS-HTA-002 Traitement de l'HTA gravidique (≥ 140/90) | ESC 2025, RT13-04 (classe I, niveau B) | MODERATE, subsumée par 001 |
| OBS-ANE-001 Anémie sévère (< 70 g/L) | OMS 2024, tableau 3 | HIGH |
| OBS-ANE-002 Anémie par trimestre (< 110 / < 105 / < 110 g/L) | OMS 2024, tableau 2 | MODERATE, subsumée par 001 |
| OBS-DG-002 Diabète avéré (à jeun ≥ 7,0 ; 2 h ≥ 11,1 mmol/L) | OMS 2013, recommandation 2 | HIGH |
| OBS-DG-001 Diabète gestationnel (5,1 / 10,0 / 8,5 mmol/L) | OMS 2013, recommandation 3 (seuils de `seuils.ts`) | MODERATE, exclue si diabète avéré |
| OBS-COL-001 Col ≤ 25 mm entre 16+0 et 24+0 SA | NICE NG25 1.2.2 (conditionnelle) | MODERATE |
| OBS-URG-001 Instabilité hémodynamique | NICE NG126 1.4.1 | CRITICAL, immédiate |
| OBS-BCF-001 BCF non perçus pendant le travail | NICE NG229 1.2.9 (forte) | CRITICAL, immédiate |

Conventions sans source dans le RAG, validées par le relecteur le 04/12/2026 (et toujours signalées comme sans source) :
bornes des trimestres (14+0 et 28+0 SA) ; dossier obstétrical ouvert = grossesse confirmée.

### 3.2 Lot « début de grossesse » 1.0.0 : ACTIF (validé et activé le 04/12/2026)

| Règle | Source vérifiée (RAG) | Sévérité proposée |
|---|---|---|
| EP-PUL-001 hCG en hausse de plus de 63 % à 48 h | NICE NG126 1.8.7 (forte, « offer ») | MODERATE |
| EP-PUL-002 hCG en baisse de plus de 50 % à 48 h | NICE NG126 1.8.8 | LOW, suivi courant |
| EP-PUL-003 ni hausse > 63 %, ni baisse > 50 % | NICE NG126 1.8.9 | HIGH, dans les 24 h |

La variation est dérivée des deux derniers dosages d'hCG datés, seulement s'ils sont espacés de 2 jours (NICE NG126
1.8.5 : 48 h, jamais moins ; l'heure n'est pas recueillie). Autre intervalle : variation non calculée, signalée. Valeur
exactement à +63 % ou −50 % : non couverte par la source, anomalie de données à arbitrer.

Données non recueillies par le dossier (saisissables au poste via l'API) : travail établi, diagnostic d'HTA gravidique,
grossesse de localisation indéterminée. L'instabilité hémodynamique est recueillie depuis le 10/12/2026 par la carte
« Signes d'urgence » (`ec_signes_urgence`), prise en compte seulement si elle a été saisie le jour de l'évaluation ;
la saisie au poste reste prioritaire.

## 4. Gouvernance clinique

Cycle : `DRAFT → UNDER_REVIEW → APPROVED → ACTIVE`, `ACTIVE ↔ SUSPENDED`, `UNDER_REVIEW → DRAFT` (révision ou rejet),
tout statut → `DEPRECATED` (définitif). Contrôles (`governance.ts`) :

- approbation : rôle `clinical_reviewer`, références vérifiées et tests passés déclarés, jamais par l'auteur ;
- activation : rôle `rule_admin`, seulement une version approuvée ;
- toute décision : décideur identifié, justification d'au moins 10 caractères ; journal en ajout seul ; une transition
  interdite dans le journal fait échouer le chargement (et les tests).

**Décisions consignées** : 04/12/2026, approbation puis activation des 9 règles du lot obstétrique 1.0.0, sur la
validation globale donnée par le relecteur clinique dans l'échange de développement ; puis, le même jour, celles des
3 règles du lot « début de grossesse » 1.0.0 (justifications datées dans `governance-decisions.ts`). Pour suspendre une règle : ajouter une ligne `to: "SUSPENDED"`.

**Procédure d'activation** : (1) le relecteur relit la règle, ses sources et ses cas de test ; (2) il ajoute ses
décisions dans `src/lib/rules/governance-decisions.ts` ; (3) `node --import
./scripts/register-ts.mjs --test tests/rules-*.test.mjs` (mettre à jour le test de gouvernance du catalogue) ;
(4) revue de code et déploiement. Une modification d'une règle active = nouvelle version, qui repart en revue ; le
retour arrière (`registry.rollback`) est tracé et justifié.

## 5. Sécurité clinique (`safety.ts`)

- Sévérité globale = maximum des alertes : jamais rétrogradée par une règle moins sévère (testé).
- Remontent comme alertes : règles CRITICAL/HIGH déclenchées ; règles dont le seuil est atteint mais la population
  non confirmée (« à confirmer ») ; règle CRITICAL en erreur (« situation non exclue ») ; anomalies de données HIGH ou
  CRITICAL (PA en cmHg compatible avec 160/110).
- Alerte CRITICAL : accusé de lecture obligatoire (`/api/rules/acknowledge`), escalade tant qu'il manque.
- Suppression : refusée pour une règle CRITICAL ; justification obligatoire sinon ; toujours journalisée ; la
  constatation reste dans la trace.
- Alertes de règles non actives : affichées avec la mention « règle non validée ».
- Accusé de lecture depuis le tiroir Hawae : le serveur réévalue le dossier enregistré et n'accepte l'accusé que si la
  même alerte y figure (un brouillon non enregistré ne peut pas être acquitté).
- Une règle seulement indéterminée faute de données ne fait pas de carte : elle reste dans la trace et alimente la liste
  des « données manquantes pour conclure ».

## 6. Conflits (`conflicts.ts`, `rag-link.ts`, `assist-bridge.ts`)

| Type | Résolution |
|---|---|
| Subsomption (même mesure, situation plus grave) | résolue, justification clinique écrite dans la règle ; les deux restent visibles |
| Urgence contre suivi courant | résolue par le principe de sécurité (rien n'est rétrogradé), escaladée |
| Même sujet, organisations différentes, actions différentes | **non résolue**, relecture médicale |
| Divergence entre sociétés enregistrée dans le RAG pour une unité citée | **non résolue** |
| Contre-indication | **non résolue**, recommandation non actionnable |
| Constatation qui disparaît : nouvelle donnée normale | résolue (nouvel instantané) ; donnée devenue manquante : **non résolue**, escaladée |
| Désaccord moteur de règles / Assist | **non résolu** |

Aucune résolution par simple priorité numérique.

## 7. API

| Route | Accès | Corps / réponse |
|---|---|---|
| `POST /api/rules/evaluate` | médecin connecté (secrétaire refusée) | `{ patientId, mode?: "production"\|"review", detail?: "standard"\|"academic", poste?: { haemodynamic_instability?, in_labour?, gestational_hypertension? } }` → `{ ok, journalised, result, explanations, evidence }`. Le dossier est relu côté serveur dans l'espace du médecin ; jamais pris du corps. Trace complète en mode `review` seulement. |
| `POST /api/rules/acknowledge` | médecin connecté | `{ evaluationId, alertKey, note? }` → accusé (écriture unique), seulement pour une évaluation journalisée du même médecin et une alerte qui l'exige |
| `GET /api/admin/rules` | `app_admin` | catalogue, statuts et historique, contrôle des références, tests, sujets multi-organisations, performances du processus, usage sur 30 jours. **Lecture seule.** |

Fonctions : `buildFactSnapshot`, `snapshotFromInputs`, `evaluateRules`, `runRuleTests`, `explain`, `acknowledge`,
`unacknowledged`, `verifyRuleReferences`, `evidenceFor`, `crossCheckAssist` (voir `src/lib/rules/index.ts`).

## 8. Interface

Depuis le 10/12/2026, ces vues ne s'affichent qu'en secours (moteur Python non configuré, injoignable ou
`HAWAEMD_ENGINE_DISPLAY=off`) ; la panne du moteur Python est toujours annoncée.

- Onglet Hawae du dossier (ancien tiroir) : section « Règles cliniques (moteur de secours) » (évaluée en direct) :
  alertes de sécurité, recommandations validées, règles en revue (repliées, marquées non validées), données à vérifier,
  conflits à arbitrer, mode académique (extraits, force, niveau, seuils, limites).
- Bande d'alertes du dossier (`ml-alerts.ts`, unifiée le 04/12/2026 à la demande du relecteur) : les alertes de tension,
  d'hémoglobine, de glycémie et de BCF ne sont plus codées en dur ; en secours, elles viennent de ce moteur (`alertesDesRegles`), avec
  leur source. Alerte critique ou élevée → « danger », modérée → « avertissement », faible → « information » ; anomalies
  de données comprises (PA en cmHg signalée, plus convertie). Moteur indisponible → alerte « danger » explicite, jamais
  de silence. Les alertes sans règle équivalente (motif, Rh négatif sans RAI, MAF, FCV, PMA, allergies) sont inchangées.
- Administration : onglet « Règles cliniques » (recherche, filtre par spécialité, détail, versions, sources, tests,
  gouvernance, usage). Aucune action de modification.

## 9. Sécurité et confidentialité

- Authentification et rôles existants ; dossier lu dans l'espace du médecin ; liste fermée des données du poste.
- Aucune donnée d'identité dans l'instantané (testé) ; journaux serveur sans donnée de patiente.
- `rules_evaluations` garde les valeurs des faits ayant servi à une constatation (traçabilité) : même base et même
  cloisonnement que le dossier ; **durée de conservation à définir**.
- Aucune route ne modifie une règle ; aucune règle n'est lue depuis la base.
- Fixtures de test synthétiques.

## 10. Déploiement

- Aucune migration. Collections créées à la première écriture : `rules_evaluations`, `rules_acknowledgments`.
  Index recommandés : `rules_evaluations {doctorId: 1, evaluatedAt: -1}`, `{evaluatedAt: 1}` ;
  `rules_acknowledgments {doctorId: 1, evaluationId: 1}`.
- Retour arrière : retirer la section du tiroir et l'onglet admin (ou revenir au commit précédent) ; supprimer les
  deux collections. Le reste de l'application ne dépend pas du moteur.
- Mettre à jour la base clinique : `export_web_bundle.py` puis `tests/rules-catalog.test.mjs` (une unité citée qui
  change ou disparaît fait échouer le test).

## 11. Tests et performances (04/12/2026)

| Fichier | Couverture |
|---|---|
| `rules-catalog.test.mjs` (7) | schéma ; 51 cas de test déclarés ; références et seuils confrontés mot pour mot au RAG ; témoin négatif ; journal de gouvernance (12 règles actives) |
| `rules-engine.test.mjs` (10) | logique à trois valeurs ; erreurs d'unité/opérateur ; dépendances et cycles ; versions et retour arrière ; gouvernance ; suppressions ; incrémental ; subsomption ; traçabilité |
| `rules-safety.test.mjs` (16) | hCG à 48 h (intervalle, valeur limite) ; cartes réservées aux résultats utiles ; conflit urgence / suivi ; unités ; PA en cmHg ; HTA sévère ; dossier non obstétrical ; BCF ; import non validé ; terme qui avance ; terme à la mesure ; validation des données ; accusé de lecture ; non-rétrogradation ; pont Assist ; absence d'identité |
| `rules-scenarios.test.mjs` (9) | 7 scénarios synthétiques ; mesures de performance |

Suite complète : **488/488** (440 existants + 48, dont 6 pour la bande d'alertes unifiée), dont la parité du RAG TypeScript avec la base exportée au commit
`dc11ed4` (04/12/2026). Type-check, lint et build de production : propres.
Performance (Node 26, poste de développement) : **0,26 ms** par évaluation complète (12 règles), 0,22 ms pour construire
les faits, 0,13 ms en réévaluation sans changement ; 50 Mo de tas pour le processus de test. Le moteur est synchrone et
sans entrée/sortie : le coût par patiente reste négligeable devant la lecture du dossier en base.

**Les tests vérifient le logiciel, pas la justesse clinique** : les scénarios et les sévérités n'ont pas encore été
relus par un médecin (`revue_medicale: null`).

## 12. Suite (mise à jour le 11/12/2026)

La feuille de route de ce moteur est remplacée par celle du moteur Python : encadré en tête de
`02-plan-branchement-moteur-python.md` et § 5 (risques). Ce qui concerne encore ce moteur-ci :

| # | Point | Suite |
|---|---|---|
| 1 | Retrait du moteur de secours | Après 1 à 2 semaines de mode fantôme sur des dossiers réels sans désaccord inexpliqué sur les règles CRITICAL / HIGH ; fichiers à supprimer listés dans le plan, phase 5 |
| 2 | Écart connu avec le moteur Python sur l'hCG aux valeurs limites (+63 % / −50 %) | Attendu, arbitré côté Python le 10/12/2026 (« ≤ ») : ne pas aligner ce moteur, qui sera retiré |
| 3 | Durée de conservation de `rules_evaluations` (et `rules_shadow`) | À fixer avant la production (RGPD/HDS) |
| 4 | Scénarios du moteur de secours non relus (`revue_medicale: null`) | Sans objet après le retrait ; la relecture porte désormais sur les cas de validation du moteur Python |

Points de l'ancienne liste réglés ou transférés : visibilité des règles en revue (sans objet, 12 règles actives) ;
champs non recueillis, couverture, scores et sécurité médicamenteuse (traités dans le moteur Python et son adaptateur) ;
affichage du moteur Python vérifié dans le navigateur (phase 6 du plan). La vue de secours, elle, n'a pas été vérifiée
dans un navigateur.
