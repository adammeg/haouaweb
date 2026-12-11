# Plan : brancher le moteur clinique Python sur l'application (10/12/2026, état mis à jour le 11/12/2026)

> **État au 11/12/2026.** Phases 1, 2, 4, 5 et 6 faites. Toutes les décisions D1 à D9 sont prises. Les 323 règles du
> moteur sont signées, dont les 4 règles portées depuis le TypeScript (hCG à 48 h, diabète avéré, version 1.1.0, signées
> le 10/12/2026). **Relecture des 100 règles critiques et élevées validée le 11/12/2026** (hawaemd_rag `dbef140`), avec
> l'alerte d'anémie issue du score OMS 2024. Guide de mise en production : `04-deploiement.md`.
> **Reste pour conclure** : (1) déployer le service Python sur l'hôte HDS (D1, guide 04) et faire tourner le mode
> fantôme 1 à 2 semaines sur des dossiers réels ; (2) expliquer chaque désaccord sur une règle CRITICAL ou HIGH ;
> (3) retirer le moteur TypeScript (§ 4, phase 5) ; (4) sécurité de production : TLS, durée de conservation de
> `rules_evaluations` et `rules_shadow` ; (5) fusionner la branche. Côté relecteur : cas de validation clinique, sources
> manquantes (§ 5), démarche de conformité dispositif médical (guide 04, § 7).

Contexte : audit du 10/12/2026. L'application évalue 12 règles TypeScript (`src/lib/rules/`) ; le moteur Python intégré
dans `moteur/` (318 règles signées, 79 posologies, scores, différentiel, validateur indépendant) n'est appelé par
aucune route. Objectif : **un seul moteur de règles, le moteur Python**, sans période où une alerte disparaît.

## 1. Cible

```
Dossier (MongoDB) ──► Next.js, côté serveur uniquement
                        │ src/lib/moteur/adaptateur.ts : dossier → cas (observations datées, unité saisie, statut)
                        │ src/lib/moteur/client.ts     : POST /engine/assess (délai court, secret partagé)
                        ▼
                 Service Python  moteur/ : serve --strict (127.0.0.1:8766, jamais exposé)
                        │ évaluation structurée : alerts, rules, scores, recommendations,
                        │ missing_information, contradictions, differential, assessment_sha256
                        ▼
  Tiroir Hawae · bande d'alertes · contexte du chat IA · accusés de lecture (/engine/acknowledge)
```

Ce qui ne change pas : le RAG TypeScript (recherche, parité testée), Assist pendant la transition, le contrôle d'accès
au dossier (`requireDoctor`, lecture dans l'espace du médecin). Le navigateur n'appelle jamais le service Python.

## 2. Décisions à prendre avant de coder

| # | Décision | Options | Proposition |
|---|---|---|---|
| D1 | Où tourne le service Python en production | (a) même machine que Next.js, processus à côté ; (b) conteneur séparé sur le même réseau privé ; (c) hébergement serverless (Vercel) : **impossible tel quel**, il faut alors un hôte à part | **Décidé le 10/12/2026 : (a), même serveur que Next.js**, écoute sur 127.0.0.1, sur l'hébergement HDS du dossier |
| D2 | Authentification Next → Python | aujourd'hui aucune (rôle fixé au démarrage, écoute sur 127.0.0.1) | **Fait (phase 1)** : jeton de service `HAWAEMD_ENGINE_TOKEN` exigé sur `/engine/*`, aucun en-tête CORS |
| D3 | Sort des 12 règles TypeScript | supprimer d'emblée ; garder en filet de sécurité ; garder pour toujours | les garder en **mode fantôme** pendant la phase 3, puis les retirer règle par règle quand l'équivalent Python est signé |
| D4 | Diabète gestationnel : quelle source | TS : OMS 2013 (mmol/L) ; Python : CNGOF-SFD 2010 R07 (g/L, fenêtre 24-28 SA) | **Décidé le 10/12/2026 : CNGOF-SFD 2010** (mêmes seuils que l'OMS, en g/L) ; limite : fenêtre 24-28 SA |
| D5 | Règles en attente affichées ? | `--strict` (signées seulement) ou mode développement | `--strict` en production ; les 323 règles sont signées au 11/12/2026 |
| D6 | Trimestre de grossesse (`pregnancy_trimester`) | le moteur exige qu'il soit **saisi** (la base ne définit pas les trimestres en semaines) ; le moteur TypeScript le déduit du terme (14+0 / 28+0 SA, convention validée le 04/12/2026) | **Décidé le 10/12/2026 : déduit du terme par le moteur** (convention 14+0 / 28+0 SA), un trimestre saisi restant prioritaire ; Hb 8,9 g/dL à 19 SA → anémie modérée |
| D7 | Durée du post-partum et de l'après-avortement | aucune donnée du dossier ; l'adaptateur retient 42 jours (`POSTPARTUM_JOURS`) | **Décidé le 10/12/2026 : 42 jours, sourcés** (OMS 2022, période postnatale, chunk `WHO-POSTNATAL-2022-DEF01`) ; après avortement : même durée, par convention |
| D8 | Date d'une mesure saisie dans un champ de consultation (PA, poids, symptômes) | la date de mesure n'est pas recueillie ; l'adaptateur prend la date de dernière sauvegarde du dossier | **Décidé le 10/12/2026 : date de sauvegarde conservée, observation marquée `date_approximate`** (signalée par le moteur) ; à terme, dater la consultation |
| D9 | Glycémies saisies en g/L, sources en mmol/L et mg/dL (OMS 2013 R2) | conversion par l'adaptateur, ou source française en g/L | **Décidé le 10/12/2026 : pas de conversion ; source française en g/L.** `OB-DG-AVERE-001` compare la glycémie à jeun (hors HGPO) à 1,26 g/L (CNGOF-SFD 2010 R08, accord professionnel). Le critère à 2 h ≥ 11,1 mmol/L reste indéterminé en g/L, faute de source en g/L dans la base ; le diabète gestationnel à 1,53 g/L reste évalué par sa propre règle |

## 3. Écarts de couverture entre les deux moteurs (mesurés le 10/12/2026)

| Règle TypeScript | Source | Équivalent Python |
|---|---|---|
| OBS-HTA-001 urgence ≥ 160/110 | ESC 2025 RT13-02 | OB-HTA-001, OB-HTA-SEV-001 |
| OBS-HTA-002 traitement ≥ 140/90 | ESC 2025 RT13-04 | OB-HTA-001 |
| OBS-URG-001 instabilité hémodynamique | NICE NG126 1.4.1 | OB-GDG-HEMO-001 |
| OBS-BCF-001 BCF non perçus en travail | NICE NG229 1.2.9 | OB-RCF-AI-001 |
| OBS-COL-001 col ≤ 25 mm | NICE NG25 1.2.2 | OB-MAP-PREV-001 |
| OBS-ANE-001 / 002 anémie | OMS 2024 T2/T3 | score `who_anaemia_2024` (pas une règle : vérifier qu'il produit une alerte) |
| OBS-DG-001 diabète gestationnel | OMS 2013 R3 | OB-DG-HGPO-001, **autre source** (CNGOF 2010) : D4 |
| OBS-DG-002 diabète avéré | OMS 2013 R2 | **OB-DG-AVERE-001** 1.1.0, signée le 10/12/2026 (OMS 2013 R2 + CNGOF-SFD 2010 R08 en g/L, D9) |
| EP-PUL-001 / 002 / 003 hCG à 48 h | NICE NG126 1.8.5-1.8.9 | **OB-PLI-HCG-001 / 002 / 003** 1.1.0, signées le 10/12/2026 (arbitrages dans `moteur/docs/clinical_engine/VALIDATION_ET_FEUILLE_DE_ROUTE.md`) |

Les 4 règles portées sont signées depuis le 10/12/2026 : plus d'« écart de population » attendu sur ces sujets en mode
`--strict`. L'adaptateur transmet les dosages d'hCG datés et, depuis le poste, la grossesse de localisation indéterminée
et l'instabilité hémodynamique.

Écarts connus que le mode fantôme montrera, à ne pas prendre pour des désaccords inexpliqués :
- **hCG aux valeurs limites** : `OB-PLI-HCG-003` déclenche la revue sous 24 h à exactement +63 % ou −50 % (« ≤ », arbitrage
  du 10/12/2026) ; `EP-PUL-003` (TypeScript) ne déclenche rien et signale une anomalie de données. Le plateau (0 %) est
  rangé dans la revue sous 24 h des deux côtés.
- **Diabète avéré à 2 h** : indéterminé côté Python pour une HGPO saisie en g/L (D9) ; le TypeScript le compare en mmol/L.
- **Anémie** : depuis D6, le score `who_anaemia_2024` conclut avec le trimestre déduit du terme ; vérifier en mode
  fantôme qu'il produit bien une alerte là où `OBS-ANE-001` / `002` en produisaient une.

Doublons Assist / moteur Python (phase 6) : IMC, MTEV (RCOG), miniPIERS, O-RADS, POSEIDON, Bologne existent des deux côtés.

## 4. Étapes

### Phase 1 : le service — FAITE le 10/12/2026

Réalisé : `server.py` (jeton `Authorization: Bearer`, comparaison à temps constant, 401 sans évaluer ; `allow_origin=None`
= aucun en-tête CORS) ; `serve` refuse de démarrer avec `--strict` ou hors de 127.0.0.1 sans jeton, ou avec un jeton de
moins de 32 caractères ; `src/lib/moteur/client.ts` + `types.ts` (serveur seulement, erreurs typées
`MoteurIndisponible`) ; `npm run moteur` (`scripts/moteur-serve.mjs`, lit le jeton dans `.env.local`), entrée
`moteur` de `.claude/launch.json` ; variables dans `.env.example`. Tests : `moteur/tests/test_engine.py` (TestHttp, 2
nouveaux), `tests/moteur-client.test.mjs` (4). Essai réel : démarrage en 36 s (chargement de la base et contrôles
d'ancrage), 318 règles en mode strict, cas de démonstration évalué en 140 ms, mauvais jeton refusé.

À faire au déploiement : lancer `npm run moteur -- --strict` sous un superviseur (redémarrage automatique) ; Next.js
doit tolérer les 36 s de démarrage (alerte « moteur indisponible » pendant ce temps) ; `reports/engine_audit.jsonl`
sur un volume sauvegardé.

Spécification initiale :
- `server.py` : en-tête `Authorization: Bearer <HAWAEMD_ENGINE_TOKEN>` exigé sur `/engine/*` ; `allow_origin` fermé par
  défaut ; tests dans `moteur/tests/test_server.py`.
- Lancement : `PYTHONPATH=src python -m hawaemd_rag.engine serve --port 8766 --strict` ; `HAWAEMD_AUDIT_KEY` défini ;
  `reports/engine_audit.jsonl` sur un volume sauvegardé. Entrée `.claude/launch.json` pour le développement.
- `src/lib/moteur/client.ts` (serveur seulement) : délai de 2 s, une seule tentative, erreur typée. Moteur injoignable =
  alerte « danger » explicite (« moteur clinique indisponible »), jamais de silence (même principe que `alertesDesRegles`).
- Variables : `HAWAEMD_ENGINE_URL`, `HAWAEMD_ENGINE_TOKEN` dans `.env.example`.

### Phase 2 : l'adaptateur dossier → cas — PREMIÈRE VERSION FAITE le 10/12/2026

Réalisé : `src/lib/moteur/adaptateur.ts` (`casDepuisDossier`, correspondances déclaratives `CORRESPONDANCES`),
`tests/moteur-adaptateur.test.mjs`, matrice générée `docs/moteur-regles/03-couverture-adaptateur.md`
(`scripts/moteur-couverture.mjs`). Couverture au 10/12/2026 : 59 variables sur 636, 26 règles complètes sur 318.
**Couverture au 11/12/2026** (après « champs existants transmis », commit 3bc5ab8) : 97 variables sur 640 alimentées
(89 directement, 8 par dérivation) ; **117 règles complètes sur 323 (36 %), 141 partielles, 65 sans aucune donnée du
dossier** ; urgences : 9 sur 10 complètes. Les chiffres à jour sont toujours ceux de la matrice générée (une règle
partielle peut quand même conclure quand ses critères sont en « ou »). Essai sur le vrai moteur (mode strict, 7 dossiers synthétiques) : aucun cas refusé ; HTA sévère →
OB-HTA-SEV-001 critique ; 150/95 → OB-HTA-001 ; HGPO 0,95 g/L → OB-DG-HGPO-001 ; post-partum 170/105 →
OB-HTA-SEV-PP-001 ; anémie → abstention (D6). Choix de l'adaptateur : âge transmis par une date reconstruite (la
date de naissance ne sort pas du dossier) ; glycémie à jeun isolée ≠ HGPO à jeun (seul l'examen daté « HGPO à jeun »
alimente `ogtt_75g_fasting`) ; examens importés non validés jamais transmis.

Signes d'urgence (10/12/2026) : carte « Signes d'urgence » du dossier (onglet Examen clinique, et Surveillance en
obstétrique), 13 signes selon le contexte (grossesse, post-partum, hors grossesse), réponses Oui / Non horodatées
(`ec_signes_urgence`, `src/lib/workflow/signes-urgence.ts`), transmises au moteur avec leur date (validité de 1 jour, 2
pour la prééclampsie sévère). Les 9 urgences du moteur et 2 alertes critiques (prééclampsie sévère, HPP) se déclenchent
maintenant depuis le dossier (essai sur le vrai moteur, mode strict). Côté TypeScript, l'instabilité du jour alimente
OBS-URG-001 (alerte critique affichée tout de suite). Restent hors dossier : arrêt cardiaque, dystocie des épaules,
hystéroscopie, paludisme, SHO, agression sexuelle. Décisions D4 et D6 à D9 prises le 10/12/2026 (§ 2).

Spécification initiale :
- `src/lib/moteur/adaptateur.ts` : `PatientSnapshot` + consultations + examens datés → `{ reference_date, observations[] }`
  conforme à `moteur/docs/clinical_engine/schemas/case.schema.json`.
- Règles de l'adaptateur, alignées sur les invariants du moteur :
  - un champ vide n'est **pas envoyé** (le moteur le classe `not_documented`) ; jamais de `false` par défaut ;
  - l'unité saisie est transmise telle quelle ; le moteur ne convertit pas (`by_unit`) : une unité ambiguë part avec
    `status: "invalid"` et apparaît dans les données à vérifier ;
  - chaque observation garde sa date et sa source (`consultation`, `examen importé non validé`…) ;
  - aucune donnée d'identité : `patient_ref` = identifiant interne du dossier (le moteur le pseudonymise dans l'audit).
- Premier livrable : **matrice de couverture** générée (variable du moteur → champ du dossier ou « non recueillie »).
  Le dossier a environ 240 champs, le moteur 636 variables : la matrice dit combien des 318 règles sont réellement
  évaluables depuis le dossier, et quels champs ajouter en priorité.
- Tests : cas synthétiques de `moteur/tests/vignettes/batterie_cas_cliniques.json` rejoués depuis des dossiers
  synthétiques ; même `assessment_sha256` à chaque rejeu.

Données du dossier (11/12/2026) : règles entièrement alimentées par le dossier passées de 36 à 73 sur 323 (urgences : 9
sur 10). (1) Champs déjà saisis, désormais transmis : degré de lésion périnéale, accouchement instrumental, HPP et
éclampsie cochées dans les complications de l'accouchement (la carte « Signes d'urgence » fait foi si elle est
renseignée, pour ne jamais créer de conflit qui masquerait l'urgence), infertilité inexpliquée, violences révélées,
leucorrhées anormales (« abondantes » seules : non transmis), estimation du poids fœtal (examen, échographie datée, puis
consultation). (2) Nouvelle carte « Situations cliniques retenues » (`src/lib/workflow/situations-cliniques.ts`, champ
`ec_situations`), à côté des signes d'urgence : 15 situations (RPM avant terme, RCIU retenu, travail prématuré, corticothérapie,
déclenchement, consultation prénatale HAS, signe d'alerte du post-partum, endométrite, nouveau-né, consultation
préconceptionnelle, IVG, geste prévu, IGH suspectée, ulcération anogénitale, agression sexuelle), réponse horodatée retenue
pendant la durée de validité de la variable du moteur. Le registre est contrôlé contre le dictionnaire du moteur (type,
valeurs, durée, règles alimentées) par `tests/situations-cliniques.test.mjs`. Vérification : rendu de la carte (test) et
dossier synthétique évalué par le vrai moteur en mode strict (RPM avant terme → OB-DECL-RPM-PRET-001, OB-RPM-ATB-001,
OB-RPM-INF-001) ; pas d'essai dans le navigateur (MongoDB absent du poste).

Lot 2 (11/12/2026) : 34 situations de plus dans la carte, générées depuis le dictionnaire du moteur, réparties en
« Situation actuelle » et « Antécédents et terrain » (sans limite de durée : valve mécanique, aortopathie, allo-immunisation
anti-D, SOPK, prolactinome, Willebrand…) ; présentation du siège (examen clinique ou consultation) et allaitement (dernier
contact postnatal) lus dans les champs existants. Couverture : 117 règles sur 323 entièrement alimentées par le dossier, alertes 17 sur 39. La grossesse de
localisation indéterminée saisie au poste reste prioritaire sur la carte.

Mise en production : guide `docs/moteur-regles/04-deploiement.md`, services `deploy/systemd/`, vérification
`npm run moteur:verifier` (essayée le 11/12/2026 sur un moteur strict local : 323 règles, aucune refusée, mauvais jeton
refusé, urgence d'HTA sévère produite ; code de sortie 1 si le moteur est absent).

### Phase 3 : mode fantôme — EN PLACE le 10/12/2026 (reste : 1 à 2 semaines d'usage réel)

Réalisé : `/api/rules/evaluate` répond comme avant ; après la réponse (`after()`), si le moteur est configuré,
`src/lib/moteur/fantome-serveur.ts` adapte le dossier, interroge le moteur Python et enregistre un relevé dans
`rules_shadow` (identifiants de règles et résultats normalisés seulement ; aucune identité ni valeur clinique).
Comparaison (`src/lib/moteur/fantome.ts`) sur 7 sujets communs (`PAIRES`, « même » ou « voisin ») : accord,
désaccord (les deux concluent en sens contraire), écart de données, écart de population ; « seuil atteint, population à
confirmer » est le même résultat des deux côtés. Sont aussi comptées les règles TS sans équivalent déclenchées, les
alertes Python hors sujets communs et les données que l'adaptateur n'a pas pu transmettre. Console d'administration :
section « Mode fantôme » (30 jours). Coupure : `HAWAEMD_ENGINE_SHADOW=off`. Tests : `tests/moteur-fantome.test.mjs` (5).

Premier essai sur le vrai moteur (12 dossiers synthétiques) : **aucun désaccord** ; écarts de données seulement :
anémie (trimestre non saisi côté Python, D6), HTA ≥ 140/90 (le TypeScript exige le diagnostic d'HTA gravidique),
col à 35 mm (la règle Python dépend aussi des antécédents). À traiter en phase 4 : la PA notée en cmHg (« 16/11 ») est
une alerte du TypeScript (anomalie de données critique) mais n'arrive pas au moteur Python (valeur non transmise) :
les `anomalies` de l'adaptateur devront être affichées avec l'évaluation Python. Les données saisies au poste
(instabilité, travail, HTA gravidique, localisation indéterminée) ne sont pas encore transmises au moteur Python.

Spécification initiale :
- `/api/rules/evaluate` appelle les deux moteurs ; l'affichage reste celui du TypeScript.
- Journal des désaccords sur les 9 couples du § 3 (identifiants de règles et résultats seulement, aucune valeur
  clinique ni identité), consultable dans la console d'administration.
- Critère de sortie : aucun désaccord inexpliqué sur les règles CRITICAL / HIGH ; les règles manquantes du § 3 écrites
  et signées.

### Phase 4 : l'affichage — FAITE le 10/12/2026 (active par défaut depuis la phase 5)

Réalisé : `POST /api/moteur/evaluate` (brouillon en cours ou dossier enregistré, dans l'espace du médecin) et
`POST /api/moteur/acknowledge` (accusé accepté seulement si l'alerte figure dans le dossier ENREGISTRÉ ; journal
`moteur_acknowledgments` + audit du moteur) ; vue affichable `src/lib/moteur/affichage.ts` ; section « Moteur clinique »
de l'onglet Hawae du dossier (urgences d'abord, citations, mode académique, données à vérifier dont la PA en cmHg,
contradictions, données obligatoires manquantes, différentiel, accusé de lecture) ; bande d'alertes : alertes du
moteur Python à la place de celles du moteur TypeScript (les autres alertes du dossier restent) ; contexte du chat :
bloc du moteur Python sous le même titre (la consigne du prompt s'applique). Moteur injoignable : alerte « Moteur
clinique indisponible » et moteur TypeScript en repli, jamais de silence. Tests : `tests/moteur-affichage.test.mjs` (5).
Vérifié dans le navigateur (base jetable, moteur `--strict`) : alerte d'HTA sévère du moteur Python au bandeau sans
doublon, section affichée, accusé enregistré, accusé refusé (409) pour une alerte absente du dossier enregistré.

Deux constats faits pendant cette phase :
- le tiroir `DossierAssistDrawer` (section « Règles cliniques » du moteur TypeScript) n'est plus monté nulle part depuis
  la refonte de l'interface : la section « Moteur clinique » est donc placée dans l'onglet Hawae du dossier ;
- le mode fantôme n'enregistrait rien en usage réel : il dépendait de `/api/rules/evaluate`, que plus aucun écran
  n'appelle. Corrigé : le dossier envoie `{ patientId, fantome: true }` une fois par version enregistrée de chaque
  dossier ouvert (vérifié : un relevé à l'ouverture).

Limite corrigée le 11/12/2026 : une analyse du chat n'est réaffichée sans nouvel appel que si elle a été produite avec le
même moteur de règles que celui actif (`rulesSource` « python » ou « typescript », renvoyé par `/api/ia` dans l'en-tête
`X-Hawae-Rules-Source` et gardé dans l'historique) ; les analyses antérieures, sans cette information, ne sont plus
réaffichées automatiquement.

Spécification initiale :
- Tiroir Hawae : section « Moteur clinique » (urgences, alertes, recommandations avec citations et posologies citées,
  différentiel, contradictions, données manquantes), en remplacement de « Règles cliniques ».
- Bande d'alertes (`ml-alerts.ts`) : alertes issues de l'évaluation Python.
- Accusé de lecture : route Next `/api/moteur/acknowledge` → `/engine/acknowledge`, en gardant le contrôle actuel
  (seule une alerte présente dans l'évaluation du dossier enregistré peut être acquittée).
- Contexte du chat IA : `buildRulesContextBlock` lit l'évaluation Python (même format de bloc, même consigne au prompt).
- Vérification dans un navigateur, avec une base et une session.

### Phase 5 : moteur Python par défaut, TypeScript en secours — FAITE le 10/12/2026 (retrait complet : plus tard)

Choix de l'utilisateur (10/12/2026) : ne pas supprimer le moteur TypeScript tant que le mode fantôme n'a pas tourné
sur des dossiers réels. Réalisé :
- le moteur Python est la source des règles affichées dès qu'il est configuré (`affichageActif`) ;
  `HAWAEMD_ENGINE_DISPLAY=off` revient au moteur TypeScript ;
- moteur TypeScript = secours : bande d'alertes, onglet Hawae (section « Règles cliniques (moteur de secours) », de
  nouveau visible : elle ne l'était plus depuis la refonte) et contexte du chat, quand le moteur Python n'est pas
  configuré ou ne répond pas ; la panne est toujours annoncée ;
- code mort retiré : `DossierAssistDrawer` et son CSS ; déclenchement du mode fantôme retiré de
  `/api/rules/evaluate` (il passe par `/api/moteur/evaluate`, une fois par version enregistrée).

Retrait complet (à faire après quelques semaines de mode fantôme réel sans désaccord inexpliqué sur les règles
CRITICAL / HIGH) : supprimer `src/lib/rules/catalog/*`, `engine.ts`, `registry.ts`, `governance*.ts`, `facts.ts`
(sauf ce que l'adaptateur réutilise : lecture des mesures), `/api/rules/*`, `regles-cliniques.tsx`,
`alertesDesRegles`, `context-block.ts` et leurs tests ; le secours devient alors la seule alerte « moteur
indisponible ».

Spécification initiale :
- Retirer `src/lib/rules/catalog/*`, `engine.ts`, `registry.ts`, `governance*.ts` et leurs tests, règle par règle,
  une fois l'équivalent Python signé et vérifié en mode fantôme. Garder `rag-link.ts` s'il sert encore à afficher les
  preuves.
- Mettre à jour `docs/moteur-regles/01-architecture.md`.

### Phase 6 : scores en double — FAITE le 10/12/2026

Réalisé : les 5 scores calculés à la fois par Assist et par le moteur Python (`DOUBLONS_ASSIST` dans
`src/lib/moteur/affichage.ts` : IMC, MTEV RCOG, miniPIERS, O-RADS, POSEIDON) ne sont plus affichés deux fois. Quand le
moteur a évalué le score (calculé, indéterminé ou abstention motivée), sa version est affichée dans la section
« Moteur clinique » (résumé tiré des champs publiés par le moteur, aucun calcul refait) et celle d'Assist est retirée
de la vue clinique et du contexte du chat (`src/lib/assist/sans-doublons.ts`, rapport et risque global recalculés).
Si le moteur n'a pas déclenché le score (donnée non transmise) ou ne répond pas, la version d'Assist reste : rien
n'est perdu. Bologne n'existe que dans le moteur (et dans `lib/clinical/bologna.ts` du module PMA, non concerné).
Tests : `tests/moteur-scores-doublons.test.mjs` (4). Vérifié dans le navigateur (moteur `--strict`).

Reste dans Assist, faute d'équivalent dans le moteur : FMF T21 et prééclampsie, CPR, RCIU, col court, aspirine, ROMA,
ADNEX, POP-Q, PFDI-20, SHO, diabète gestationnel (IADPSG), pronostic FIV. À rapatrier dans le moteur quand leur
source est dans la base (même méthode que les 4 règles portées le 10/12/2026). La page autonome `/assist` (sans
dossier) garde Assist entier.

Spécification initiale :
#### Assist
- Scores en double (§ 3) : garder ceux du moteur Python (contrôlés contre le texte des sources au démarrage), retirer
  les versions TypeScript d'Assist ; Assist garde ce que le moteur n'a pas (FMF, ROMA, ADNEX, POP-Q…), à rapatrier
  ensuite dans le moteur quand leur source est dans la base.

## 5. Risques

| Risque | Parade |
|---|---|
| Une alerte disparaît pendant la transition | mode fantôme, retrait règle par règle, moteur injoignable = alerte explicite |
| Adaptateur qui fabrique un négatif (case vide lue comme « non ») | un champ vide n'est jamais envoyé ; test dédié |
| Unités : le dossier saisit en g/dL, mmHg, g/L… | le moteur ne convertit pas : l'adaptateur transmet l'unité saisie ; les règles sans `by_unit` pour cette unité restent indéterminées et le disent |
| Données de santé vers un second service | même hôte HDS, réseau privé, secret partagé, journaux sans valeur clinique |
| Latence | ≈ 4 ms mesurés par évaluation ; un appel local par ouverture du tiroir |
| Une anomalie de données (PA en cmHg) n'atteint pas le moteur Python | afficher les `anomalies` de l'adaptateur avec l'évaluation Python (phase 4) |
| `history` et `--rules-rev` utilisent git | non nécessaires en production ; le déploiement embarque l'empreinte `ruleset_sha256` |
| Validation des règles faite en peu de jours (323 signatures du 05 au 10/12) | relecture règle par règle des 100 règles CRITICAL / HIGH : 5 corrections signées le 10/12/2026, relecture complète validée le 11/12/2026 (`moteur/docs/clinical_engine/RELECTURE_REGLES_CRITIQUES_ELEVEES.md`) ; le mode fantôme reste le contrôle sur dossiers réels |
| Urgences sans règle faute de source dans la base | à déposer : définition chiffrée de l'HPP (RCOG GTG 52, RPC CNGOF), HTA du post-partum (NICE NG133), HELLP, rupture utérine, embolie amniotique et arrêt cardiaque, instabilité hémodynamique hors début de grossesse (RCOG GTG 56) |

## 6. Ordre recommandé

D1 et D2 → phase 1 → matrice de couverture (début de la phase 2) → règles manquantes côté Python → adaptateur →
mode fantôme → affichage → retrait du TypeScript → Assist.
