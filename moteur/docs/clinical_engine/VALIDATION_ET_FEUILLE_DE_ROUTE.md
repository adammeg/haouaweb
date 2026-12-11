# Statut d'implémentation, de test et de validation clinique — feuille de route

État au 05/12/2026. « Testé » = tests logiciels automatisés ; cela ne vaut **pas** validation clinique, qui exige la
relecture et la signature du relecteur clinique, puis une validation sur des jeux de cas conçus pour cela.

## 1. Statut par module

| Module | Implémentation | Tests logiciels | Validation clinique |
|---|---|---|---|
| 1. Contexte patient temporel | fait (statuts, vieillissement de l'AG, datation retenue, validité, conflits, dérivées) | 8 tests | paramètres à valider : durées de validité de `variables.json` (PA et symptômes 1 j, poids 30 j…) |
| 2. Règles (dépôt, ancrage, versions, signature, mode strict) | fait | 10 tests + cas embarqués | 318 règles signées par le relecteur (05-10/12/2026) |
| 3. Obstétrique | partiel : 12 règles (HTA sévère, HGPO, IMC ≥ 50, hospitalisation anténatale, réhospitalisation du post-partum ; urgences du 05/12 : instabilité en début de grossesse, suspicion de GEU, procidence, hémorragie anténatale avec retentissement, HPP, sepsis maternel, éclampsie) + 2 scores | oui | **validé** (05/12/2026) ; endométrite du post-partum et antibioprophylaxie de la césarienne (CNGOF/SPILF 2018) validées le 06/12/2026 ; diabète antérieur à la grossesse (CNGOF/SFD 2025, 11 règles) validé le 06/12/2026 ; PAG/RCIU (CNGOF 2013, 10 règles) validé le 09/12/2026 ; infections urinaires de la grossesse (SPILF 2018, HAS 2016, 5 règles) validé le 09/12/2026 ; syphilis et hépatite B pendant la grossesse (OMS 2016/2020, CDC 2021, HAS 2016, 8 règles) validé le 09/12/2026 ; menace d'accouchement prématuré et RPM (NICE NG25 2022, 12 règles, `prematurite.json`) validé le 09/12/2026 ; thyroïde et grossesse (ATA 2026, 9 règles, `thyroide.json`) validé le 09/12/2026 ; déclenchement du travail (NICE NG207, OMS 2022, 6 règles, `declenchement.json`) validé le 09/12/2026 ; mort fœtale (CNGOF 2024, 7 règles, `mort_foetale.json`) validé le 09/12/2026 ; lésions périnéales (CNGOF 2018, RCOG GTG 29, NICE NG235, 9 règles, `perinee.json`) validé le 09/12/2026 ; allo-immunisation et anti-D (HAS, CNGOF 2024, NICE, RCOG, 6 règles, `allo_immunisation.json`) validé le 09/12/2026 ; grossesse gémellaire (ISUOG 2025, 6 règles, `gemellaire.json`) validé le 09/12/2026 ; contraception (CNGOF 2018, 6 règles, `contraception.json`) validé le 09/12/2026 ; IVG et avortement (OMS 2022, 7 règles, `avortement.json`) validé le 09/12/2026 ; saignements utérins anormaux (NICE NG88, FIGO 2018, 4 règles, `saignements_uterins.json`) validé le 09/12/2026 ; syndrome génito-urinaire de la ménopause (CNGOF 2021, NICE, IMS, EAU, 3 règles, `sgum.json`) validé le 09/12/2026 ; lots 27 à 30 (incontinence et prolapsus, suites de couches, santé mentale périnatale, hyperprolactinémie ; 23 règles) validés le 09/12/2026 ; lots 31 à 34 (cholestase, pertes de grossesse répétées, CMV et varicelle, herpès ; 12 règles) validés le 09/12/2026 ; lots 35 à 38 (RCF pendant le travail, infertilité, cardiopathies et grossesse, nausées et hyperemesis ; 12 règles) validés le 09/12/2026 ; lots 39 à 42 (dystocie des épaules, toxoplasmose, VIH et grossesse, deuxième stade et extraction instrumentale ; 9 règles) validés le 09/12/2026 ; lots 43 à 45 (saignements sous THM et syndrome de Lynch, maladie de Willebrand, grossesse après césarienne ; 5 règles) validés le 10/12/2026 ; lots 46 à 49 (âge maternel, délivrance, ostéoporose, thalassémie ; 4 règles et 5 posologies) validés le 10/12/2026 ; lots 50 à 52 (cystites hors grossesse, stérilisation, analgésie du travail ; 4 règles et 4 posologies) validés le 10/12/2026 ; lots 53 à 57 (tabac, opioïdes, syndrome prémenstruel, douleur pelvienne chronique, chirurgie pendant la grossesse ; 5 règles) validés le 10/12/2026 ; lots 58 à 60 (lichen scléreux, violences et agression sexuelle, vaccination HPV ; 4 règles et 4 posologies) validés le 10/12/2026 ; lots 61 à 64 (préservation de la fertilité, nutrition, phéochromocytome, échographie du premier trimestre ; 4 règles et 2 posologies) validés le 10/12/2026 ; lots 65 à 68 (SOPK et induction de l'ovulation, hyperplasie de l'endomètre, examen pelvien, infertilité inexpliquée ; 5 règles et 2 posologies) validés le 10/12/2026 ; lots 69 à 71 (cancer du col, AMP et infections virales, prévention périnéale prénatale ; 4 règles) validés le 10/12/2026 ; lots 72 à 75 (syndrome de Turner, échecs d'implantation et add-ons, hystéroscopie opératoire, endométriose et infertilité ; 6 règles) validés le 10/12/2026 ; lots 76 à 79 (antibioprophylaxie chirurgicale, dysfonctions sexuelles, vulvodynie, sarcomes utérins ; 4 règles et 2 posologies) validés le 10/12/2026 ; lots 80 à 82 (imagerie et chirurgie non obstétricale, dépistage des porteurs, paludisme ; 4 règles) validés le 10/12/2026 ; lots 83 à 85 (échographie du 3e trimestre et placenta prævia, interruption pour anomalie fœtale, adolescente ; 4 règles) validés le 10/12/2026 ; lots 86 à 88 (suivi de la grossesse normale, premier stade du travail, cancer et grossesse ; 4 règles) validés le 10/12/2026 ; lots 89 à 91 (tumeurs ovariennes rares de l'AJA, don de gamètes, mosaïque en PGT-A ; 3 règles) validés le 10/12/2026 ; lots 92 à 95 (facteur tubaire, arrêt cardiaque maternel, THM après cancer de l'ovaire, échographie 20 + 2 plans ; 4 règles) validés le 10/12/2026 ; lots 96 à 98 (imagerie de l'endométriose, cœur fœtal, système nerveux central fœtal ; 3 règles) validés le 10/12/2026 ; lots 99 à 101 (santé des personnes trans, accompagnement psychosocial en PMA, fistule obstétricale ; 3 règles) validés le 10/12/2026 |
| 4. Gynécologie | partiel : torsion d'annexe ; contraception (OMS MEC 2025) ; ménopause et THM (NICE NG23, 9 règles) ; SOPK (5 règles) et endométriose (3 règles de diagnostic, 7 de traitement) ; infections génitales hautes et antibioprophylaxie (CNGOF/SPILF 2018, 10 règles) ; IST basses (OMS 2021, 7 règles) et dépistage des IST avant DIU (CNGOF 2018) | oui | **validé** (torsion 05/12 ; MEC, ménopause, SOPK, endométriose, infections génitales hautes, IST basses et traitement de l'endométriose 06/12/2026) |
| 5. Onco-gynécologie | partiel (05/12/2026) : score de risque FIGO 2026 de la GTN ; dépistage du col HAS 2019 (4 règles, dont 2 dépendantes) ; jamais de stade déduit | 5 tests + cas embarqués | **validé** (05/12/2026) |
| 6. PMA | partiel : 2 règles (SHO sévère, SHO critique ; RCOG GTG 5 tableau 3) + critères de Bologne et groupes POSEIDON (sources et seuils validés le 30/11/2026) ; aucun protocole ni dose ne sera généré | oui | **validé** (05/12/2026) : règles SHO, Bologne, POSEIDON |
| 7. Sénologie | partiel : douleur mammaire (ACR, validée) ; dépistage du cancer du sein HAS 2014 (10 règles : dépistage organisé, examen clinique, haut risque, densité, THM) ; BI-RADS sans source | 7 tests | **validé** (06/12/2026) |
| 8. Échographie / imagerie | partiel : O-RADS = restitution du libellé de la catégorie saisie ; pas d'interprétation d'image | 1 test | **validé** (05/12/2026) |
| 9. Scores | 6 : RCOG MTEV 2026, OMS IMC, miniPIERS, O-RADS, Bologne, POSEIDON ; tables contrôlées contre les sources, recalcul indépendant | 20 tests | **6 scores validés** (05/12/2026) |
| 10. Diagnostic différentiel | partiel : cadre complet (ancrage des éléments, classement explicite, garde contre la fausse réassurance) ; 1 présentation (douleur pelvienne + test positif : GEU, torsion) | 6 tests + 3 cas embarqués | **validé** (05/12/2026) |
| 11. Risque | partiel (MTEV en intervalle, miniPIERS) ; pas de probabilité inventée | oui | **validé** (05/12/2026) |
| 12. Urgences | partiel : 9 urgences + 2 alertes ; alerte `possible`, tri par gravité, accusé de réception, audit | 11 tests + cas embarqués | **validé** (05/12/2026) |
| 13. Contradictions | fait (contrôles logiques listés dans ARCHITECTURE.md) | 1 test + contexte | sans objet (contrôles logiques) |
| 14. Données manquantes | fait | via les cas | sans objet |
| 15. Décision structurée | fait (16 rubriques, citations verbatim) | 3 tests | **validé** (05/12/2026) |
| Validateur indépendant | fait (recalcul depuis le texte des sources, sources, ancienneté, contre-indications, texte LLM) | 2 tests + recalculs vérifiés dans les tests de scores | — |
| Audit, métriques, RBAC | fait (voir SECURITE.md pour les limites) | 2 tests | — |
| Intégration RAG / LLM | partielle : le validateur contrôle un texte LLM ; extraction LLM de données patientes non construite | 1 test | — |
| Performance | ≈ 3-4 ms par évaluation complète (cas de démonstration) | 1 test (< 100 ms) | — |

## Validation globale du 05/12/2026

Le relecteur clinique (gynécologue-obstétricien responsable du projet) a validé le 05/12/2026 **les 15 règles, les
6 scores et la présentation `DDX-DOUL-PELV-HCG-001`**. Règles et présentation : signature liée à l'empreinte de leur
contenu (`sign-rule`) ; scores : empreinte du code et des tables (`scores.score_sha256`). Toute modification ultérieure
les fait retomber en attente.

Les points encore ouverts à cette date ont été **validés tels qu'implémentés** :
- une seule mesure actuelle ≥ 160/110 déclenche l'alerte d'HTA sévère ; pas de règle équivalente pour le post-partum ;
- règle torsion appliquée à toutes les patientes (source ACOG consacrée aux adolescentes) ;
- leucocytose du SHO critique laissée à l'appréciation du médecin (unité imprimée « /ml » douteuse) ;
- HPP saisie par le médecin (pas de seuil chiffré vérifié dans la base) ;
- durées de validité de `variables.json` (constantes, symptômes et biologie du SHO : 1 jour) ;
- différentiel : « less than 100/60 mmHg » lu PAS < 100 ou PAD < 60 ; fausse couche non classée faute de source ;
- miniPIERS : logarithme népérien, terme en semaines, seuil ≥ 25 %.

Mise à jour du même jour : libellés affichés alignés sur ces décisions (OB-HTA-SEV-001 et GY-TORSION-001 en 1.0.1,
`DDX-DOUL-PELV-HCG-001` en 1.0.1, notes des scores MTEV et miniPIERS) puis **revalidés** par le relecteur ; 6 contrôles
de cohérence ajoutés (événement et phase obstétricale, test de grossesse et statut, terme après la naissance). Lacunes
sans source dans la base, non comblées : seuil d'HTA sévère du post-partum, seconde mesure de PA, définition chiffrée de
l'HPP, éléments diagnostiques de la fausse couche (recommandations à déposer : NICE NG133, RCOG GTG 52, RPC CNGOF HPP…).

## 2. Historique des points tranchés

Réponses reçues le 05/12/2026 :

* « 24 à 28 SA » = 24+0 à 28+6 : **confirmé** (consigné dans OB-DG-HGPO-001, version 1.0.1).
* miniPIERS : **conservé** (voir la question 2 ci-dessous).
* Divergences entre sociétés : **HAS / CNGOF en premier** (`evidence_policy.json`). L'ordre des rangs suivants : autres organismes français, puis européens, internationaux, puis nationaux étrangers
  (Royaume-Uni, États-Unis, Canada **et Tunisie** au même rang). Sources tunisiennes (MSP-TN, ONFP, STGO) : **maintenues
  au rang 5** (décision du 05/12/2026). Ordre des rangs 2 à 4 **confirmé** le même jour : la politique est entièrement décidée. Quatre sources de la base ne sont rattachées à aucun organisme du glossaire (miniPIERS, lichen scléreux,
  consensus de Manchester, Pituitary Society) : rang « non classé ».
* IMC entre 39 et 40 pour le score MTEV (« trouve ce qui est juste ») : décision prise à partir de la GTG 37a de 2015, que
  l'annexe amendée de 2026 remplace : annexe I, note b, « BMI ≥ 30 = 1; BMI ≥ 40 = 2 », et « BMI based on booking
  weight » (PDF archivé `_scores_obst_batch/gtg37a.pdf`, p. 37). Les bandes 30–39 / 40–49 / ≥ 50 sont donc lues
  [30 ; 40[, [40 ; 50[, ≥ 50, sur l'**IMC de déclaration** (et non l'IMC actuel). Limite : ces deux passages de 2015 ne
  sont pas des chunks de la base (annexe non transcrite) ; à confirmer.

Questions encore ouvertes :

1. **OB-HTA-SEV-001** : une seule mesure ≥ 160/110 suffit-elle pour l'alerte (la recommandation ESC citée ne précise pas
   le nombre de mesures) ? Pas de réponse à ce jour : le moteur alerte dès une mesure actuelle (choix le plus prudent).
   Faut-il une règle équivalente pour le post-partum ? Durée de validité d'une mesure de PA : 1 jour.
2. **miniPIERS** : réponse du 05/12/2026, **conserver le score** dans HawaeMD (modèle de recherche, affiché avec ses limites : population à ressources limitées, pas une recommandation). Le calcul (logarithme népérien, terme en semaines) et le seuil ≥ 25 % restent à valider avant de passer le score en `validated`.
3. **Torsion d'annexe** (GY-TORSION-001) : la source est l'ACOG CO 783, consacrée aux adolescentes ; l'appliquer à
   toutes les patientes ?
4. **SHO critique** : la source imprime « White cell count > 25 000/ml » ; l'unité semble erronée (25 000/mm³ attendu).
   Le critère est laissé à l'appréciation du médecin (case à cocher), sans seuil numérique. D'accord ?
5. **HPP** : la base ne contient pas de définition chiffrée vérifiée de l'HPP ; le diagnostic est saisi par le médecin.
   Une source de définition (ex. OMS 2023, RCOG GTG 52) est à déposer si un seuil automatique est souhaité.
6. **Différentiel `DDX-DOUL-PELV-HCG-001`** : « hypotension (less than 100/60 mmHg) » (NICE NG126 1.4.4) lue comme PAS < 100
   **ou** PAD < 60 ; torsion : la source ACOG ne traite pas de la grossesse ; aucune source vérifiée ne décrit les éléments
   de la fausse couche (hypothèse non classée, liste déclarée non exhaustive). Valider ou corriger avant signature.
7. **POSEIDON** : réponse du 05/12/2026, **classification exacte** de la figure 1 (libellés relus sur le rendu de la
   page 3 du PDF) : réserve adéquate « (AFC≥5; AMH≥1.2 ng/ml) », basse « (AFC<5; AMH<1.2 ng/ml) » ; une patiente aux
   marqueurs discordants n'appartient à aucun des quatre groupes (affiché comme tel). Également validés le 05/12/2026 :
   âge actuel utilisé (la figure ne précise pas le moment) ; même variable pour « conventionnelle » (Bologne) et
   « standard » (POSEIDON). Calculs **validés par le relecteur le 05/12/2026** ; validation liée à l'empreinte du code et
   des tables (`scores.score_sha256`) : toute modification la fait retomber en attente.
8. **Durées de validité** (`variables.json`) : constantes, symptômes et biologie du SHO considérés comme actuels 1 jour.
9. Après décision : `python -m hawaemd_rag.engine sign-rule <ID> --reviewer "<nom>"` pour chaque règle acceptée.
   Les scores ont leur statut dans `scores.REGISTRY` (`validation_status`).

## 3. Lacunes documentées (rien n'a été inventé pour les combler)

* **Urgences encore sans règle** : hématome rétroplacentaire en tant que tel (la règle couvre l'hémorragie anténatale
  avec retentissement), rupture utérine (OB-69, OB-74), embolie amniotique et arrêt cardiaque (OB-75), HELLP (aucun
  critère biologique chiffré vérifié dans la base), prééclampsie sévère hors seuil tensionnel. Sepsis : seulement la
  définition OMS (RPC CNGOF urgences vitales 2025 NOT_FOUND).
* **Scores demandés absents de la base** : ADNEX (coefficients dans l'annexe supplémentaire, non téléchargée), IOTA
  Simple Rules, BI-RADS, POP-Q, Bishop, FMF (algorithmes propriétaires). Bologne et POSEIDON : encodés le 05/12/2026.
* **Dose d'HBPM** : depuis le 09/12/2026, le tableau RCOG 2026 est cité en entier (posologies citées) ; le moteur ne
  choisit pas la ligne de poids (sélection par le poids actuel : évolution possible, à décider par le relecteur).
* **Fiches sans aucune source** : OB-17 (môle et NTG), GY-06 (hyperandrogénie), EC-07 (échographie gynécologique),
  selon les rattachements déclarés par les documents (`COUVERTURE.md`).
* **Politique de résolution des divergences** : en place (HAS / CNGOF en premier) ; plusieurs règles d'urgence ne citent
  encore aucune source HAS / CNGOF (signalé dans chaque évaluation) : chercher les recommandations françaises équivalentes.

## 4. Feuille de route priorisée

| Priorité | Travail | Prérequis |
|---|---|---|
| P0 | Relecture et signature des 5 règles et 4 scores ; réponse aux questions du § 2 | relecteur clinique |
| P0 | Authentification, TLS, CORS restreint, chiffrement de l'audit (SECURITE.md) | infrastructure |
| P1 | Règles d'urgence restantes : rupture utérine, embolie amniotique / arrêt cardiaque, HELLP ; définition chiffrée de l'HPP | sources à déposer ou à extraire ; relecture |
| P1 | Jeu de cas cliniques de validation (positif, négatif, limite, incomplet, contradictoire, urgence, hors champ) par voie, écrit par le relecteur | relecteur clinique |
| P2 | Scores : IOTA Simple Rules, Bishop, BI-RADS (libellés), POP-Q | sources à extraire |
| P2 | Adaptateur FHIR R4 (Observation ↔ contexte ; RiskAssessment / DetectedIssue) | — |
| P2 | Extraction LLM de données patientes vers le format du contexte, avec validation champ par champ par le médecin | LLM local ; protocole de test |
| P3 | Interface de relecture des règles (diff, signature) et tableau de bord des métriques | — |
| P3 | Couverture des autres domaines (gynécologie, onco, PMA, sénologie) fiche par fiche, en suivant `COUVERTURE.md` | sources ; relecture |

Le moteur n'est **pas complet** : voir `COUVERTURE.md` pour le nombre de fiches ayant une logique exécutable. Tout ce qui est encodé au 05/12/2026 est validé ; ce qui sera ajouté ensuite repartira en attente de validation.

## 5. Phase 3 (noyau du moteur) — exigences du module 2 et statut au 05/12/2026

| Exigence | Implémentation | Test |
|---|---|---|
| Identifiant, domaine, sous-domaine, déclencheur, inclusion, exclusion, variables requises / facultatives, seuils, gravité, priorité, action, contre-indications, sources, versions, dates, statut, relecteur, cas de test, limites | champs de `RULE_SCHEMA`, contrôlés au chargement | `TestContracts`, `TestLoadingAndAnchoring` |
| IF/THEN, ET/OU/NON, conditions imbriquées, seuils multiples | DSL trivalent (`rules.Evaluator`) | cas embarqués (49) |
| Exceptions | `exclusions` (résultat `excluded`) | cas embarqués |
| Conditions temporelles | `observed_within`, `rising`, `falling`, validité, AG vieilli | `test_temporal_operators`, `TestContext` |
| Branches conditionnelles | `action_branches` | `test_conditional_action_branches` |
| Règles séquentielles, dépendances | `depends_on`, ordre topologique | `test_dependencies_and_order` |
| Cycles, dépendance inconnue | refus au chargement | `test_cycle_and_unknown_dependency_rejected` |
| Priorités | urgences puis `priority` décroissante, tri des alertes par gravité | `test_multiple_alerts_ordered_by_severity` |
| Conflits entre règles | `conflicts_with` → contradiction `rule_conflict` | `test_rule_conflict_reported_not_resolved` |
| Supersession, désactivation | `supersedes`, `deprecated` → `rules_inactive` | `test_supersession_and_deprecation` |
| Versionnement, signature, retour arrière | empreinte de contenu, `sign-rule`, `history`, `--rules-rev` | `test_change_after_signature…`, `test_history_and_rollback` |
| Déterminisme | `assessment_sha256` | `test_determinism` |
| Activation dynamique | `trigger_variables` (règles), `SCORE_TRIGGERS` (scores), déclencheur partiel (différentiel) | `test_art_scores_not_triggered_outside_art_context` |
| Non-régression | `tests/engine_regression.json`, commande `regression` | `test_regression_suite` |
| Aucune règle non validée active en production | mode `strict` | `test_strict_mode_uses_only_signed_rules` |

Rien n'est laissé ouvert dans la phase 3.

## 6. Lacunes cliniques comblées le 05/12/2026 (sources téléchargées avec l'accord du relecteur)

| Lacune | Source ajoutée à la base | Logique |
|---|---|---|
| HTA sévère du post-partum | NICE NG133 (définition « over 160 / over 110 », 1.5.14, 1.5.15) | `OB-HTA-SEV-PP-001` (alerte), `OB-HTA-PP-TTT-001` (PA ≥ 150/100 après prééclampsie, sans traitement) |
| Seconde mesure de PA | NICE NG133 1.5.2 (« sustained ») | divergence ajoutée à `OB-HTA-SEV-001` (1.1.0) ; mesure unique conservée (choix validé) |
| Définition chiffrée de l'HPP | CNGOF 2014 (≥ 500 ml ; sévère ≥ 1000 ml) | `OB-HPP-001` 1.1.0 : perte mesurée ≥ 500 ml ou diagnostic ; branche « HPP sévère » ≥ 1000 ml |
| Éléments de la fausse couche | CNGOF pertes de grossesse 2014 | hypothèse « fausse couche » du différentiel (1.1.0) ; `OB-GIU-INCERT-001` (délais 14 / 11 / 7 jours avant d'affirmer l'arrêt) |

Ces 5 règles et la présentation ont été **validées par le relecteur clinique le 05/12/2026** (signature liée au contenu).
Toutes les règles (18), les 6 scores et la présentation sont validés à cette date.

## 7. Phase 4 (modules cliniques) — premier lot du 05/12/2026

| Élément | Source (base vérifiée) | Statut |
|---|---|---|
| Score FIGO 2026 (OMS modifié) de la néoplasie trophoblastique : 7 facteurs, intervalle min-max si facteur manquant, groupes 0-6 / 7-12 / ≥ 13 | FIGO GTN staging 2026, tableaux 5 et 6 | **validé** (05/12/2026) |
| `ON-CCU-DEP-001` : test de dépistage du col selon l'âge (25-29 ans cytologie ; ≥ 30 ans test HPV) | HAS 2019 RC, R1-R4 | **validé** |
| `ON-CCU-HPVPOS-001` : test HPV positif → cytologie réflexe | HAS 2019 R6 | **validé** |
| `ON-CCU-COLPO-001` : cytologie réflexe ASC-US ou plus → colposcopie (dépend de HPV positif) | HAS 2019 R7 | **validé** |
| `ON-CCU-TRIAGE-001` : cytologie réflexe négative → test HPV à un an (dépend de HPV positif) | HAS 2019 R8 | **validé** |

Points validés tels qu'implémentés le 05/12/2026 : GTN — plusieurs sites métastatiques (le médecin saisit le site retenu, la source ne décrit pas le
calcul), absence de métastase cotée 0 (déduction logique), hCG en mIU/mL seulement ; dépistage — 30 ans révolus
relève du test HPV, bornes 25 et 65 incluses. Suite proposée : groupes de risque ESGO 2025 du cancer de l'endomètre
(figure 3), O-RADS (conduite), sénologie (sources à identifier dans la base), anémie (seuils OMS 2024).

### Phase 4, deuxième lot : groupes de risque ESGO 2025 du cancer de l'endomètre

| Élément | Source | Statut |
|---|---|---|
| `esgo_ec_risk_2025` : groupe de risque pronostique (stade FIGO 2023 × classe moléculaire), figure 3 | ESGO-ESTRO-ESP 2025 (`ESGO-ESTRO-ESP-EC-2025-RG-FIG3`, VERIFIED, couleurs mesurées sur le rendu) | **validé** (05/12/2026) |

Garanties : diagnostic histologique confirmé exigé (aucune classification sur une suspicion) ; stade et classe saisis,
jamais déduits ; stade IIC avec MMRd : élément définissant le stade exigé (sinon abstention, groupes possibles affichés) ;
stades III-IVA : maladie résiduelle exigée ; IVB, IVC et III-IVA avec maladie résiduelle : « non classé par la figure » ;
case « NA » : combinaison signalée comme sans objet. Table codée contrôlée contre le texte de la figure (témoin négatif),
validateur reconstruisant la table depuis le texte ; test exhaustif des 100 combinaisons. Points à valider : les classes
saisies suivent les libellés de la figure (NSMP-BG/RE+ = bas grade et RE positif ; NSMP-HG/RE- = haut grade et/ou RE négatif) ;
la conduite adjuvante par groupe n'est pas encore encodée. Points validés tels qu'implémentés le 05/12/2026.

### Phase 4, troisième lot : sénologie

| Élément | Source | Statut |
|---|---|---|
| `SE-DOUL-IMG-001` : douleur mammaire, imagerie initiale (variante 1 : aucune imagerie cotée appropriée ; variantes 2 à 4 selon l'âge < 30, 30-39, ≥ 40) | ACR Appropriateness Criteria « Breast Pain » (tableaux T1-T4, VERIFIED) | **validé** (06/12/2026) |

Lacune documentée : la base ne contient ni recommandation de dépistage du cancer du sein (HAS, INCa), ni classification
BI-RADS (atlas ACR sous licence), ni recommandation sur les masses, la mastite ou l'abcès. Le module de sénologie restera
partiel sans dépôt de ces documents. Points validés tels qu'implémentés le 06/12/2026 : âge en années révolues (39 ans → variante 3, 40 → variante 4) ;
douleur non focale avec signe suspect : hors des 4 variantes (affiché comme tel).

### Phase 4, quatrième lot : dépistage du cancer du sein (HAS 2014)

Sources ajoutées à la base (06/12/2026, téléchargées avec l'accord du relecteur) : HAS 2014, synthèse « Dépistage du cancer
du sein en France : identification des femmes à haut risque et modalités de dépistage » (19 énoncés) ; HAS, note de cadrage
de février 2026 sur l'élargissement des bornes d'âge (objet de l'évaluation). 20 énoncés VERIFIED, 3 témoins négatifs.

| Règle | Contenu |
|---|---|
| `SE-DEP-EXCLIN-001` | examen clinique mammaire annuel dès 25 ans |
| `SE-DEP-DO-001` | sans facteur de risque spécifique : dépistage organisé de 50 à 74 ans ; hors de cette tranche, pas d'imagerie de dépistage |
| `SE-HR-ATCDK-001` | antécédent de cancer du sein ou de CCIS : examen clinique tous les 6 mois pendant 2 ans puis annuel, mammographie annuelle |
| `SE-HR-IRRAD-001` | irradiation thoracique à haute dose : IRM annuelle ≥ 8 ans après et ≥ 30 ans, mammographie, examen clinique (≥ 20 ans) |
| `SE-HR-FAM-001` | Eisinger ≥ 3 et recherche BRCA non informative ou non réalisée : risque très élevé (surveillance type BRCA) ou élevé (selon l'âge) |
| `SE-FAM-INF3-001`, `SE-BRCA-NEG-001` | Eisinger < 3 ; mutation familiale non retrouvée chez la patiente : dépistage organisé |
| `SE-HR-ATYP-001` | hyperplasie atypique ou CLIS : mammographie annuelle pendant 10 ans |
| `SE-DENS-001`, `SE-THM-001` | densité > 75 % après la ménopause ; THM : pas de surveillance spécifique |

Règles et documents validés par le relecteur le 06/12/2026. Toutes déclenchées seulement en contexte de consultation de dépistage ; le niveau de risque oncogénétique n'est jamais déduit ;
facteurs de risque non documentés = règle du dépistage organisé indéterminée (données demandées). Limites : recommandation
2014 fondée sur l'avis d'experts ; révision des bornes d'âge en cours à la HAS (recommandation prévue au T4 2026, non publiée
à la date d'intégration) ; femmes porteuses d'une mutation BRCA hors champ (INCa) ; licences d'usage à confirmer.

### Phase 4, cinquième lot : anémie (OMS 2024)

| Élément | Source | Statut |
|---|---|---|
| `who_anaemia_2024` : seuil d'anémie et sévérité pour les filles de 12-14 ans, les femmes de 15-65 ans et la grossesse (par trimestre), avec ajustements d'altitude et de tabac | OMS 2024, tableaux 2 à 5 (`WHO-HB-CUTOFFS-2024-T2…T5`, VERIFIED) | **validé** (06/12/2026) |

Choix validés le 06/12/2026 : trimestre saisi par le médecin (aucune définition des trimestres en semaines dans la base) ; sévérité classée
par bornes inférieures du tableau 3 ; hémoglobine en g/dL convertie exactement (× 10) ; tabagisme inconnu → intervalle
(ajustement 0 à 6 g/L) et classement indéterminé s'il change la classe ; altitude non documentée → aucun ajustement appliqué,
signalé et demandé ; 0 m ou moins → ajustement nul (formule de la note b) ; ≥ 5000 m → abstention ; 20 cigarettes/j (absent des
catégories « 10–19 » et « >20 ») → formule de la note b, que la source autorise. Hors champ : enfants de moins de 12 ans,
femmes de plus de 65 ans, hommes ; pas d'ajustement pour l'inflammation ni l'origine (OMS NS2.b, NS2.c).

### Phase 4, sixième lot : contraception (OMS MEC 2025)

| Élément | Source | Statut |
|---|---|---|
| `who_mec_2025` : catégories de recevabilité (1 à 4) des 7 méthodes pour chaque situation retenue, catégorie la plus restrictive par méthode avec ses situations d'origine | OMS MEC 2025, tableau de synthèse (129 lignes VERIFIED), catégories 1-4, notes de lecture | **validé** (06/12/2026) |

Fonctionnement : les catégories sont lues dans le texte des énoncés vérifiés (aucune recopie manuelle) ; le validateur relit
chaque ligne avec un analyseur indépendant (comparaison exhaustive des 128 lignes analysables à chaque test ; un défaut de
découpage des libellés contenant « : » a été trouvé et corrigé ainsi). Situations cochées par le médecin (`mec_conditions`) ou
déduites des données, avec leur origine : grossesse ; tabac selon l'âge (< 35 / ≥ 35 ans) et les cigarettes/j (< 15 / ≥ 15) ;
IMC ≥ 30 (adolescente < 18 ans à part) ; PA 140-159/90-99 ou ≥ 160/≥ 100 (mesure unique). Renvois « a » et « † » signalés
(lecture de la section 5 requise). Points validés tels qu'implémentés le 06/12/2026 : « plus restrictive » = repère d'affichage (la source ne décrit pas
d'agrégation) ; ligne « Age » affichée sans calcul (cellules collées par l'extraction) ; une seule mesure de PA suffit pour
retenir une situation tensionnelle ; l'âge et les cellules I/C sont affichés tels qu'imprimés.

### Phase 4, septième lot : ménopause et traitement hormonal (NICE NG23 2026)

| Règle | Contenu (source) |
|---|---|
| `GY-MENO-DIAG-001` | dès 45 ans, en bonne santé, symptômes : ménopause (≥ 12 mois sans règles hors contraception hormonale, ou après hystérectomie) ou périménopause, sans examen biologique (1.3.1, 1.3.4) |
| `GY-MENO-FSH-001` | avant 45 ans : FSH envisageable entre 40 et 44 ans avec modification du cycle ou avant 40 ans ; pas sous contraception œstroprogestative ou progestatif à forte dose (1.3.5, 1.3.6) |
| `GY-POI-DIAG-001` | avant 40 ans : symptômes, règles absentes ou espacées et FSH élevée sur 2 prélèvements à 4-6 semaines ; jamais sur un seul dosage (1.7.2-1.7.4) |
| `GY-POI-TTT-001` | IOP : THM ou contraception hormonale combinée sauf contre-indication (cancer hormono-dépendant à vérifier) (1.7.6, 1.7.7) |
| `GY-THM-TYPE-001` | THM combiné si utérus, œstrogène seul après hystérectomie totale ; antécédent ou risque de cancer du sein à vérifier (1.8.1) |
| `GY-THM-SEIN-001`, `GY-THM-CV-001` | antécédent ou risque de cancer du sein ; coronaropathie ou AVC : avis d'un expert de la ménopause (1.5.30, 1.5.31, 1.6.4) |
| `GY-THM-VTE-001` | risque thromboembolique augmenté ou IMC > 30 : voie transdermale (1.5.28) |
| `GY-THM-SAIGN-001` | alerte : saignement non programmé après 6 mois de THM et plus de 3 mois après un changement (1.8.4) |

Points validés tels qu'implémentés le 06/12/2026 : bornes (45 ans inclus ; 12 mois inclus ; IMC > 30 strict ; saignement au-delà de 6 et 3 mois, bornes
exclues) ; « élévation » de la FSH appréciée par le laboratoire et le médecin (non chiffrée par la source) ; « en bonne santé »
et « risque thromboembolique augmenté » appréciés par le médecin ; aucune molécule ni dose proposée ; antécédent
d'hystérectomie non documenté = branche « ménopause / périménopause » non choisie (donnée demandée).

### Phase 4, huitième lot : SOPK (guideline internationale 2023) et endométriose (ESHRE 2022)

Base : 3 énoncés ajoutés (`PCOS-INTL-2023-DISC-DX-CRITERIA`, `-DX-SIMPLIFIED`, `-DX-ADOLESCENTS`), section Discussion de l'article
JCEM 2023 (la combinaison « two of the following » n'est pas dans le tableau des recommandations) ; script
`build_pcos_addendum.py` (vérification ElementTree + texte brut, témoins négatifs). La note de la figure 1 (causes à exclure : TSH,
prolactine, 17-OH progestérone, FSH…) n'est **pas** reprise : la légende indique que ce contenu n'est pas couvert par la licence
Creative Commons de l'article.

| Règle | Contenu (source) |
|---|---|
| `GY-SOPK-CYCLE-001` | cycles irréguliers : > 90 j (dès 1 an après la ménarche) ; 1 à < 3 ans : < 21 ou > 45 j ; ≥ 3 ans : < 21 ou > 35 j ou < 8 cycles/an ; aménorrhée primaire à 15 ans ou > 3 ans après la thélarche (1.1.1) |
| `GY-SOPK-PCOM-001` | adulte : FNPO ≥ 20 dans un ovaire ; si décompte complet impossible, volume ≥ 10 mL ou FNPS ≥ 10 ; non applicable chez l'adolescente (1.4.4-1.4.6) |
| `GY-SOPK-DIAG-001` | autres étiologies exclues ET (hyperandrogénie + dysfonction ovulatoire, à tout âge ; ou, chez l'adulte, l'un des deux + morphologie polykystique à l'échographie ou par l'AMH) ; AMH jamais test isolé (Discussion, 1.4.9, 1.5.2-1.5.4) |
| `GY-SOPK-ADO-001` | information : échographie et AMH non recommandées chez l'adolescente (Discussion, 1.4.6, 1.5.4) |
| `GY-SOPK-BILAN-001` | SOPK diagnostiqué : profil lipidique et statut glycémique au diagnostic (HGPO 75 g), réévaluation tous les 1 à 3 ans, PA annuelle (1.8.3, 1.8.4, 1.9.2, 1.9.3, 1.9.9) |
| `GY-ENDO-SUSP-001` | un signe ou symptôme de la liste ESHRE (dysménorrhée, dyspareunie profonde, dysurie, dyschésie, rectorragies douloureuses ou hématurie, scapulalgie, pneumothorax cataménial, symptômes thoraciques cycliques, cicatrice douloureuse cyclique, fatigue, infertilité) : envisager le diagnostic (T1.1) |
| `GY-ENDO-BILAN-001` | endométriose suspectée : imagerie même si l'examen est normal ; imagerie négative n'exclut pas ; pas de biomarqueurs ; adolescente : acceptabilité de l'examen, échographie endovaginale si appropriée, pas de CA-125 (T2.1, T2.2, T3.1, T3.2, T24.1-T24.3) |
| `GY-ENDO-LAP-001` | cœlioscopie à envisager : adulte si imagerie négative ou traitement empirique sans succès ou inapproprié ; adolescente si imagerie négative ET échec du traitement médical ; confirmation histologique (T3.3, T3.4, T24.4, T25.1) |

Points validés tels qu'implémentés le 06/12/2026 (règles signées, addendum de la base validé) : (1) le moteur ne déduit pas les critères du SOPK des règles de définition (cycles, seuils
échographiques) : chaque critère est une conclusion saisie par le médecin ; (2) « adolescente » est une donnée saisie par le
médecin (aucune borne d'âge sourcée dans la base) ; (3) « by age 15 » lu comme 15 ans révolus ou plus ; bornes « < 21 », « > 45 »,
« > 35 », « < 8 » et « > 90 » exclues, « ≥ 20 » et « ≥ 10 » incluses ; (4) un seul symptôme de la liste ESHRE, y compris la
fatigue ou l'infertilité isolées, fait envisager l'endométriose (lecture littérale de T1.1) ; (5) la scapulalgie a une variable
propre, distincte de celle du tableau de GEU ; (6) traitement de l'endométriose (T26.1, molécules) non codé dans ce lot ;
(7) incohérence signalée : ménarche notée absente avec une durée depuis la ménarche.

### Phase 4, neuvième lot : infections génitales hautes, endométrite du post-partum, antibioprophylaxie (CNGOF/SPILF 2018)

Source principale : RPC CNGOF/SPILF 2018 (texte court, 65 énoncés VERIFIED, rang 1 de la politique de preuves). OMS 2021 (IST
symptomatiques) citée en divergence. CDC 2021 non utilisé (schémas de traitement avec doses uniquement). Fichier :
`data/clinical_engine/rules/infections.json`.

| Règle | Contenu (source) |
|---|---|
| `GY-IGH-DIAG-001` | douleur pelvienne + douleur annexielle provoquée ou douleur à la mobilisation utérine, grossesse écartée : signe du diagnostic positif ; fièvre, leucorrhées, métrorragies renforcent (S003-S006) ; divergence OMS (S3-13, S3-14) |
| `GY-IGH-BILAN-001` | examen pelvien, NFS + CRP, prélèvements de l'endocol, échographie (complications, diagnostic différentiel), TDM si difficulté ; normalité biologique ou microbiologie négative n'éliminent pas ; pas de sérologie Chlamydia ni de cœlioscopie diagnostique seule (S006-S017) |
| `GY-IGH-COMPL-001` | alerte : hyperleucocytose + CRP élevée, syndrome rectal ou collection : forme compliquée ou diagnostic différentiel (S002, S007, S015, S016) |
| `GY-IGH-ATB-001` | antibiothérapie indiquée dès que le diagnostic est probable, après prélèvements ; en externe pour les formes simples ; aucune molécule ni dose ; suspendue tant que l'allergie aux antibiotiques n'est pas documentée (S018-S028) |
| `GY-IGH-GRAV-001` | alerte : signes de gravité : chirurgie à envisager rapidement après antibiothérapie probabiliste ; cœlioscopie ; drainage plutôt qu'exérèse (S036-S038) |
| `GY-ATO-DRAIN-001` | abcès tubo-ovarien > 4 cm : drainage ; entre 3 (exclu) et 4 cm : fourchette de la source, décision du médecin ; ponction transvaginale à préférer, sans retarder l'antibiothérapie (S032-S035) |
| `GY-IGH-SUIVI-001` | traitement externe : revoir entre 3 et 5 jours (S026, S027) ; divergence OMS (3 jours) |
| `GY-IGH-DIU-001` | DIU : retrait non systématique ; à discuter si forme compliquée ou mauvaise évolution à 3-5 jours (S029, S030) |
| `GY-IGH-IST-001` | IGH associée à une IST : partenaires, suivi, TAAN à 3-6 mois, préservatifs ; DIU non contre-indiqué ensuite chez la femme asymptomatique (S031, S059-S064) |
| `OB-ENDOM-PP-001` | post-partum, signes d'appel + douleur utérine provoquée et température ≥ 38 °C : confirmation clinique de l'endométrite (S041, S042) |
| `OB-ENDOM-PP-IMG-001` | alerte : endométrite sans réponse après 72 h d'antibiothérapie adaptée ou fièvre persistante : TDM ou IRM injectée (thrombophlébite, abcès profond) (S043, S046, S047) |
| `GY-ATBP-GESTE-001` | information : pas d'antibioprophylaxie pour hystérosalpingographie, hystéroscopie, pose de DIU, délivrance artificielle ou révision utérine, IVG médicamenteuse (S051-S058) |
| `GY-DIU-IST-001` | pose de DIU chez une femme à risque d'IST : proposer un dépistage (S056) |
| `OB-ATBP-CES-001` | césarienne : antibioprophylaxie systématique, si possible 30 minutes avant l'incision ; aucune molécule ni dose ; suspendue tant que l'allergie n'est pas documentée (S048-S050) |

Points validés tels qu'implémentés le 06/12/2026 (14 règles signées) : (1) la règle diagnostique ne s'applique qu'une fois la grossesse écartée (grossesse « non » ou test
négatif) : le tableau douleur pelvienne + test positif reste au diagnostic différentiel validé (GEU jamais écartée) ; grossesse
non renseignée = règle indéterminée (donnée demandée) ; (2) « douleur à la mobilisation utérine » saisie avec la variable
existante de douleur à la mobilisation cervicale ; (3) abcès tubo-ovarien : la source dit « plus de 3 à 4 cm » ; drainage
retenu au-delà de 4 cm, zone 3-4 cm signalée et laissée au médecin, 3 cm ou moins non retenu ; (4) « après 72 heures » lu
72 heures incluses ; « ≥ 38°C » 38 °C inclus ; (5) « signes de gravité », « femme à risque d'IST », « mauvaise évolution »,
hyperleucocytose et CRP élevée : appréciation du médecin ou du laboratoire (non chiffrés par les énoncés) ; (6) l'allergie aux
antibiotiques est la vérification obligatoire des deux recommandations d'antibiothérapie (une allergie notée affiche une
précaution, elle ne retire pas l'indication) ; (7) aucun schéma antibiotique ni héparinothérapie codé (doses dans la source).

### Phase 4, dixième lot : IST basses symptomatiques (OMS 2021) et dépistage des IST avant DIU (CNGOF 2018)

Aucune source française sur les IST basses dans la base : OMS 2021 (rang 4) ; facteurs de risque avant DIU : RPC CNGOF
contraception 2018 (rang 1). CDC 2021 non utilisé (schémas avec doses). Fichier : `rules/infections.json`.

| Règle | Contenu (source) |
|---|---|
| `GY-IST-LEUCO-001` | leucorrhées : interrogatoire et risque d'IST, examen abdominal et pelvien (IGH, urgence chirurgicale, grossesse), toucher vaginal, tests VIH et syphilis (S2-07, S2-08) |
| `GY-IST-LEUCO-TTT-001` | traitement de N. gonorrhoeae, C. trachomatis et/ou T. vaginalis guidé par TAAN le jour même, sinon test rapide, spéculum (cervicite) ou syndromique ; vaginose et candidose selon l'aspect ; suspendue sans allergie documentée (S2-06, S2-08, S2-09) |
| `GY-IST-LEUCO-PERSIST-001` | leucorrhées récidivantes ou persistantes : centre doté d'un laboratoire ou avis spécialisé (S2-10) |
| `GY-IST-DAB-ORIENT-001` | alerte : douleur abdominale basse avec retard de règles, accouchement/avortement/fausse couche récents, défense, saignement au-delà de spottings, masse ou lésion cervicale : évaluation chirurgicale ou gynécologique (S3-11, S3-12, S3-14) |
| `GY-IST-ULC-001` | ulcération anogénitale : examen, TAAN (HSV, syphilis), sérologie syphilitique, test VIH, antalgiques (S4-15 à S4-17, S4-19) |
| `GY-IST-ULC-TTT-001` | traitement de la syphilis et/ou de l'herpès selon les résultats ou syndromique ; herpès si récidivante ou vésiculeuse ; syphilis sans traitement dans les 3 derniers mois ; suspendue sans allergie documentée (S4-17, S4-18) |
| `GY-IST-ANORECT-001` | écoulement anorectal après rapports anaux réceptifs : examen, TAAN, traitement des infections détectées ; herpès si douleur ; suspendue sans allergie documentée (S5-20 à S5-24) |
| `GY-DIU-IST-RF-001` | avant DIU : dépistage CT/NG si âge < 25 ans, nouveau partenaire < 3 mois, partenaires multiples dans l'année, antécédent d'IST ou rapports non protégés ; pas de dépistage systématique sinon (CNGOF 2018 S074-S076, S107) |

Points validés tels qu'implémentés le 06/12/2026 (8 règles signées) : (1) source de rang 4 (OMS) faute de source française dans la base ; (2) « leucorrhées » saisies
avec la variable existante (déjà signe associé de l'IGH) ; (3) les trois recommandations thérapeutiques sont suspendues tant
que l'allergie aux antibiotiques n'est pas documentée ; aucune molécule ni dose ; (4) « tenacious or thin » traduit « tenaces
ou fluides », « curd-like with vaginal itching » « grumeleuses avec prurit » ; (5) moins de 25 ans : 25 ans exclu ; « moins de
trois mois » saisi comme donnée oui/non ; (6) épidémiologie locale (chancre mou, lymphogranulomatose) non codée ; (7) la règle
CNGOF 2018 définit les facteurs de risque et complète la règle validée GY-DIU-IST-001 (risque apprécié par le médecin) sans la modifier.

### Phase 4, onzième lot : traitement de l'endométriose (ESHRE 2022)

Seule source de la base sur le traitement : ESHRE 2022 (rang 3) ; la RPC HAS/CNGOF présente ne porte que sur l'imagerie.
Classes thérapeutiques seulement (aucune molécule ni dose).

| Règle | Contenu (source) |
|---|---|
| `GY-ENDO-TTT-001` | adulte, douleurs : AINS/antalgiques ; traitement hormonal (contraceptif combiné, dont pilule continue pour la dysménorrhée ; progestatifs ; DIU-LNG ou implant) ; chirurgie parmi les options ; décision partagée ; suspendue sans contre-indication documentée (T5.1, T6.1-T6.7, T7.1, T11.1) |
| `GY-ENDO-TTT-L2-001` | échec des contraceptifs hormonaux ou progestatifs : agonistes (avec add-back) ou antagonistes de la GnRH ; douleurs réfractaires : inhibiteurs de l'aromatase (T6.8-T6.13) |
| `GY-ENDO-CHIR-001` | chirurgie : exérèse plutôt qu'ablation ; endométriome : kystectomie, préservation ovarienne ; pas de traitement hormonal préopératoire, postopératoire possible sans désir de grossesse immédiat (T7.2, T8.1-T8.3, T8.6, T10.1, T10.2) |
| `GY-ENDO-PROF-001` | endométriose profonde : centre expert, exérèse envisageable, information (T8.4-T8.6) |
| `GY-ENDO-HYST-001` | plus de désir de grossesse et échec des traitements conservateurs : hystérectomie totale envisageable, ne guérit pas nécessairement ; ovariectomie : ménopause précoce et THS (T9.1-T9.3) |
| `GY-ENDO-ADO-TTT-001` | adolescente, dysménorrhée sévère ou douleurs : contraceptifs hormonaux ou progestatifs (dont DIU-LNG) en première intention, densité osseuse ; AINS (T26.1, T26.2) |
| `GY-ENDO-ADO-L2-001` | adolescente, endométriose confirmée : après échec, agonistes de la GnRH jusqu'à 1 an avec add-back après discussion en secteur spécialisé ; chirurgie cœlioscopique par un chirurgien expérimenté, traitement postopératoire ; information sur la fertilité (T26.3-T26.7, T27.1, T27.2) |

Points validés tels qu'implémentés le 06/12/2026 (7 règles signées) : (1) vérification obligatoire avant les 4 recommandations médicamenteuses : « contre-indication au
traitement hormonal » documentée par le médecin (p. ex. OMS MEC) ; une contre-indication notée affiche une précaution sans
retirer les autres options ; (2) traitement possible sur endométriose suspectée (traitement empirique, T3.3) ; (3) adulte et
adolescente séparées (donnée « adolescente » saisie) ; (4) « jusqu'à 1 an » cité, non utilisé comme seuil ; (5) seule
source : ESHRE 2022 (pas de RPC française sur le traitement dans la base).

### Phase 4, douzième lot : diabète antérieur à la grossesse (CNGOF/SFD 2025)

Source : consensus formalisé d'experts CNGOF/SFD 2025 (25 propositions VERIFIED, rang 1). Fichier : `rules/diabete.json`.
Les règles exigent le type de diabète (1 ou 2) saisi : sans lui elles sont non applicables, jamais indéterminées.

| Règle | Contenu (source) |
|---|---|
| `OB-DPG-PRECONC-OBJ-001` | préconception : HbA1c ≥ 6,5 % ou temps dans la cible 0,70-1,80 g/L < 70 % : objectif non atteint (P1.1, P1.4, P1.3.1) |
| `OB-DPG-PRECONC-BILAN-001` | bilan préconceptionnel (HbA1c, micro- et macroangiopathie, FRCV ; TSH en type 1 ; SAOS) ; tabac ; acide folique sans dose (P1.2, P1.3.x, P1.4, tableau 2) |
| `OB-DPG-PRECONC-TERATO-001` | alerte : statine, IEC/ARA II, antidiabétique autre que metformine/insuline (type 2) à interrompre et remplacer (P1.3.2, P1.3.3) |
| `OB-DPG-GROSS-OBJ-001` | grossesse : à jeun ≥ 0,95 g/L (5,3 mmol/L), 2 h ≥ 1,20 g/L (6,7), temps dans la cible ≤ 70 % (type 1) ou ≤ 90 % (type 2), HbA1c ≥ 6 % : objectif non atteint (P2.1) |
| `OB-DPG-SUIVI-001` | diabétologue, obstétricien mensuel, MCG, fond d'œil trimestriel, fonction rénale, hypoglycémies ; aspirine : données insuffisantes (P2.2-P2.5, P2.7.x) |
| `OB-DPG-CETO-001` | alerte : glycémie ≥ 2 g/L (11 mmol/L) ou signes évocateurs : cétonémie capillaire (P2.7.1) |
| `OB-DPG-PA-001` | diabétique hypertendue : PA ≥ 140 ou ≥ 90 mmHg : objectif < 140/90 non atteint (P2.7.2) |
| `OB-DPG-CORTICO-001` | alerte : corticothérapie anténatale : surveillance glycémique hospitalière, majoration de l'insuline (P2.6) |
| `OB-DPG-NAISS-001` | dès 36 SA : échographie 36-37 SA ; dès 37 SA : naissance à envisager entre 37 et 38+6 SA ; équipe ; glycémie 0,8-1,4 g/L pendant le travail (P2.4, P3.2-P3.4) |
| `OB-DPG-MACRO-001` | poids fœtal estimé > 4500 g : césarienne proposée (P3.1) |
| `OB-DPG-PP-001` | post-partum : insuline (type 1), antidiabétiques et allaitement (type 2), contraception, diabétologie à 6 mois ; nouveau-né : hypoglycémie, carnet de santé (P4.x, P5.x) |

Points validés tels qu'implémentés le 06/12/2026 (11 règles signées) : (1) bornes : HbA1c 6,5 % et 6 %, glycémies 0,95 et 1,20 g/L = objectif non atteint ; temps dans la
cible 70 % (préconception) atteint, 70 % (type 1) et 90 % (type 2) pendant la grossesse non atteints ; 2 g/L inclus ; 140/90
non atteint ; 4500 g exclu ; (2) le dépassement de 38+6 SA n'est pas signalé (borne non exprimable en semaines décimales
ancrées) ; (3) aucune dose (acide folique, insuline) ; molécules citées seulement quand la source les nomme (antihypertenseurs
compatibles, metformine) ; (4) l'alerte d'arrêt des traitements tératogènes est limitée à la période préconceptionnelle, champ
de la source ; (5) contraception du post-partum : contre-indications selon les critères OMS MEC du moteur ; (6) incohérence
signalée : consultation préconceptionnelle et grossesse en cours.

### Phase 4, treizième lot : petit poids pour l'âge gestationnel et RCIU (CNGOF 2013)

Source : RPC CNGOF 2013 (124 énoncés VERIFIED, rang 1 ; seule source française ; FIGO 2021 inaccessible). Fichier :
`rules/croissance_foetale.json`. Le contrôle d'ancrage reconnaît désormais les milliers à la française (« 1 500 ») ; témoin
négatif fait (1 600 rejeté).

| Règle | Contenu (source) |
|---|---|
| `OB-RCIU-PAG-001` | EPF < 10e percentile : PAG ; < 3e : PAG sévère ; défaut de croissance ou signe d'altération du bien-être fœtal : évoquer un RCIU (S001-S005, S042) |
| `OB-RCIU-CROISS-001` | fœtus non PAG avec croissance insuffisante : avis référent (S004, S050, S051) |
| `OB-RCIU-BILAN-001` | EPF < 10e (à défaut PA < 10e) ou RCIU : bilan selon le contexte, Doppler ombilical et RCF, Doppler cérébral, CPDPN, maternité adaptée (S053-S058, S060, S065, S066, S090) |
| `OB-RCIU-URG-001` | alerte : symptomatologie vasculaire maternelle ou diastole nulle/reverse : urgence ; < 1 500 g, Doppler veineux anormal, pathologie associée : maternité IIb/III (S057, S091) |
| `OB-RCIU-NAISS-001` | < 32 SA : conservateur, accouchement si Doppler fœtaux ou RCF anormaux persistants ; ≥ 34 SA avec diastole nulle/reverse permanents : accouchement à envisager ; ≥ 32 SA : naissance ou expectative (S076-S081) |
| `OB-RCIU-CORT-001` | extraction envisagée avant 34 SA : corticoïdes ; sulfate de magnésium avant 32-33 SA ; suspendue sans contre-indication documentée (S069-S071) |
| `OB-RCIU-SURV-001` | croissance à au moins 15 jours (idéalement 3 semaines), RCF quotidien, ambulatoire ; pas de césarienne systématique, RCF continu en travail (S059, S072-S075, S092-S099) |
| `OB-RCIU-NN-001` | EPF < 3e : appel pédiatrique anténatal ; poids de naissance ≤ 3e : examen du placenta (S106, S107, S109) |
| `OB-RCIU-ATCD-001` | antécédent de RCIU < 3e avec naissance < 34 SA : antiphospholipides, pas d'autre thrombophilie (S120, S121) |
| `OB-RCIU-ASP-001` | antécédent de prééclampsie < 34 SA et/ou RCIU < 5e vasculaire : aspirine le soir avant 16 SA (sans dose) ; suspendue sans contre-indication documentée (S122-S124) |

Points validés tels qu'implémentés le 09/12/2026 (10 règles signées) : (1) bornes : < 10e et < 3e percentile exclus ; poids de naissance ≤ 3e inclus ; < 1 500 g exclu ;
« Avant 32 SA » < 32 ; « Après 32 SA » ≥ 32 ; « après 34 SA » lu ≥ 34 ; « avant 16 SA » < 16 ; (2) percentiles saisis par le
médecin sur courbe ajustée (le moteur ne calcule pas le percentile) ; (3) RCIU = conclusion du médecin (`fgr_diagnosed`) ;
les antécédents (RCIU < 3e avec naissance < 34 SA ; prééclampsie < 34 SA ou RCIU < 5e vasculaire) sont saisis oui/non ;
(4) l'alerte d'urgence se déclenche sur le Doppler ou un RCIU retenu et reste indéterminée tant que la symptomatologie
vasculaire maternelle et le Doppler veineux ne sont pas renseignés ; (5) corticoïdes, sulfate de magnésium et aspirine :
suspendus tant que la contre-indication n'est pas documentée, sans dose ; (6) source de 2013 : à confronter à une version
plus récente si vous en déposez une (FIGO 2021).

### Posologies citées (décision du relecteur du 09/12/2026)

Décision : « met les doses si elles sont citées, et affiche la source ». Les 20 entrées ont été validées et signées par le
relecteur le 09/12/2026. Mise en œuvre sans modifier les 100 règles signées :
registre séparé `data/clinical_engine/dosing/posologies.json` (module `engine/dosing.py`), une entrée par posologie,
rattachée à une ou plusieurs règles, signée par le relecteur (`sign-rule DOSE-…`).

Garde-fous : citation recopiée mot pour mot d'une source VERIFIED (chiffres et unités compris ; une dose altérée est
rejetée, témoins négatifs faits) ; au moins un chiffre ; mises en garde de la source jointes (poids < 80 kg et fonction
rénale normale pour le tableau 1 CNGOF/SPILF, gentamicine si gravité, moxifloxacine et ECG, métronidazole au premier
trimestre) ; aucune dose calculée, adaptée ni choisie par le moteur ; condition d'affichage qualitative seulement (jamais
de seuil) ; vérifications obligatoires propres à chaque posologie (allergie aux antibiotiques, contre-indication à l'aspirine,
risque hémorragique pour l'HBPM), appliquées même sous une règle non médicamenteuse ; affichage seulement si la recommandation
n'est pas suspendue (contre-indications documentées), sinon « posologie
retenue » avec le nombre d'entrées ; recontrôle de chaque citation par le validateur indépendant à chaque évaluation ; en
mode strict, seules les entrées signées sont affichées.

| Entrée | Règle(s) | Source |
|---|---|---|
| `DOSE-IGH-EXT-001`, `-HOSP-001`, `-COMPL-001` | IGH externe, hospitalisée, compliquée (première intention) | CNGOF/SPILF 2018 S023, S024, S039 |
| `DOSE-IGH-ALT-EXT-001`, `-ALT-HOSP-001`, `-ALT-COMPL-001` | alternatives (affichées en cas d'allergie) | tableaux 1 et 2 |
| `DOSE-CES-ATBP-001` | antibioprophylaxie de la césarienne | S050 |
| `DOSE-RCIU-ASP-001` | aspirine (antécédent vasculaire) | CNGOF 2013 S123 |
| `DOSE-DPG-FOL-001` | acide folique préconceptionnel (diabète) | CNGOF/SFD 2025 P1.3.3 |
| `DOSE-IST-VB-001`, `-TV-001`, `-CAND-001`, `-NG-CERV-001`, `-CT-CERV-001` | leucorrhées, cervicite | OMS 2021 tableaux 4 et 5 |
| `DOSE-IST-HSV-001`, `-SYPH-001` | ulcération anogénitale | OMS 2021 tableau 7 |
| `DOSE-IST-NG-ANO-001`, `-CT-ANO-001`, `-HSV-ANO-001` | écoulement anorectal | OMS 2021 tableau 8 |
| `DOSE-MTEV-HBPM-001` | HBPM (IMC ≥ 50, hospitalisation, réhospitalisation) | RCOG 2026 tableau 1 |

Non repris : ligne M. genitalium du tableau 5 OMS (« Azithromycin 500 gram », coquille de la source) ; règles sans posologie
dans leurs sources (ESHRE endométriose, NICE NG23, corticothérapie et sulfate de magnésium de la RPC RCIU) ; endométrite du
post-partum : règle de traitement créée le 09/12/2026 (ci-dessous).

### Endométrite du post-partum : traitement (CNGOF/SPILF 2018), 09/12/2026

| Élément | Contenu (source) |
|---|---|
| `OB-ENDOM-PP-TTT-001` | post-partum, endométrite diagnostiquée : amoxicilline-acide clavulanique en première intention ; allergie grave aux pénicillines : clindamycine et gentamicine IV ; sans réponse après 72 h : imagerie ; suspendue tant que l'allergie aux antibiotiques n'est pas documentée (S043-S045) |
| `DOSE-ENDOM-PP-001` | « 3 à 6 g/jour selon le poids, IV ou PO » (S044), affichée sans allergie grave aux pénicillines |
| `DOSE-ENDOM-PP-ALL-001` | « clindamycine (600 mg x 4/j) et gentamicine (5 mg/kg x 1/j) par voie IV » (S045), affichée en cas d'allergie grave |

Points validés tels qu'implémentés le 09/12/2026 (règle et 2 posologies signées) : (1) « allergie grave aux pénicillines » est une donnée saisie par le médecin, distincte de
l'antécédent d'allergie aux antibiotiques (vérification obligatoire) ; (2) la dose « selon le poids » est citée sans choix de
valeur par le moteur ; (3) le traitement d'une thrombophlébite pelvienne associée (S047, héparinothérapie hypocoagulante) est
cité par la règle d'imagerie, sans posologie (aucune dans la source).

### Phase 4, quatorzième lot : infections urinaires de la grossesse (SPILF 2018, HAS 2016)

Sources : SPILF 2018, section « infections urinaires gravidiques » (énoncés et encadrés VERIFIED, rang 2) ; HAS 2016, suivi de
grossesse (rang 1). Fichier : `rules/infections.json`.

| Élément | Contenu (source) |
|---|---|
| `OB-IU-DEP-001` | dépistage : bandelette chaque mois du 4e au 8e mois ; ECBU d'emblée si uropathie, diabète (dont diabète antérieur saisi) ou cystite récidivante, ou bandelette positive (R039, HAS E8-09, E8-10) |
| `OB-IU-COLO-001` | colonisation (bactériurie significative sans signe urinaire) : traitement systématique guidé par l'antibiogramme selon la hiérarchie amoxicilline, pivmécillinam, fosfomycine, TMP… ; ECBU 8-10 j après puis mensuel (R040-R042, R048) |
| `OB-IU-SGB-001` | streptocoque B à l'ECBU : prophylaxie per partum quel que soit le titre ; traitement si titre significatif (R043) |
| `OB-IU-CYST-001` | cystite gravidique : ECBU puis fosfomycine trométamol dose unique, pivmécillinam en 2e intention ; TMP et cotrimoxazole à éviter les deux premiers mois ; ECBU de contrôle (R044-R048) |
| `OB-IU-PNA-001` | pyélonéphrite gravidique : avis obstétrical, ECBU, C3G parentérale ; ciprofloxacine si allergie aux bêtalactamines ; gravité (qSOFA ≥ 2 ou choc septique) : comme en population générale (R049, R050, R018, R020, R031-R037) |
| `DOSE-IU-COLO-001`, `DOSE-IU-CYST-001` | durées citées : « dose unique pour fosfomycine trométamol » et « 7 j pour les autres schémas » (R042, R047) |

Points validés tels qu'implémentés le 09/12/2026 : (1) la source ne donne pas les doses en mg pour la grossesse : seules les durées sont citées ;
(2) seuil de bactériurie imprimé « ≥ 105 UFC/mL » (exposant aplati, 10^5) : saisi oui/non, libellé citant le seuil ;
(3) « à partir du 4e mois » non converti en semaines ; (4) qSOFA ≥ 2 inclus ; critères de gravité de la population générale
appliqués à la grossesse comme le dit R050 ; (5) colonisation et cystite exclues si une pyélonéphrite est suspectée ;
(6) recommandations d'antibiothérapie suspendues tant que l'allergie aux antibiotiques n'est pas documentée.

### Phase 4, quinzième lot : syphilis et hépatite B pendant la grossesse (OMS 2016, OMS 2020, CDC 2021, HAS 2016)

Sources : OMS 2016, traitement de la syphilis (recommandations 3, 4, 7 à 10, VERIFIED) ; OMS 2020, prévention de la
transmission mère-enfant du VHB (recommandations 1 à 4) ; CDC 2021, IST, chapitre « Syphilis During Pregnancy » (sections
VERIFIED) ; HAS 2016, suivi de grossesse (encadré 4). Fichier : `rules/infections.json`.

| Élément | Contenu (source) |
|---|---|
| `OB-SYPH-VHB-DEP-001` | sérologie syphilitique et AgHBs à la première consultation, le plus tôt possible ; affiché tant qu'un des deux résultats manque (HAS E4-1, OMS VHB R2, CDC K094, K003) |
| `OB-SYPH-REDEP-001` | risque d'acquisition pendant la grossesse : nouvelle sérologie à 28 SA et à l'accouchement (CDC K094, K003, K104) |
| `OB-SYPH-MFIU-001` | mort fœtale : sérologie syphilitique (CDC K094, K003) |
| `OB-SYPH-TTT-001` | sérologie positive sans traitement antérieur adéquat documenté : pénicilline G selon le stade ; précoce : 1 injection de benzathine pénicilline G (2e possible à 1 semaine, CDC) ; tardive ou stade inconnu : 3 injections hebdomadaires ; allergie : désensibilisation (CDC) ou alternatives de l'OMS avec prudence ; divergence OMS / CDC consignée (OMS R3, R4, R4b, R7, R8, R8b ; CDC K095, K097, K098, K101) |
| `OB-SYPH-SUIVI-001` | test VIH, partenaires, réaction de Jarisch-Herxheimer, échographie fœtale si diagnostic dans la seconde moitié, suivi des titres (CDC K098, K099, K003, K046) |
| `OB-SYPH-ECHO-001` | alerte : signes échographiques de syphilis fœtale ou placentaire, avis obstétrical spécialisé (CDC K098) |
| `OB-SYPH-NN-001` | post-partum : nouveau-né traité si syphilis congénitale ou traitement maternel non adéquat, sinon surveillance rapprochée (OMS R9, R10) |
| `OB-VHB-PROPH-001` | AgHBs positif : ténofovir de la 28e semaine jusqu'au moins la naissance si ADN du VHB ≥ 5,3 log10 UI/mL (ancrage « HBV DNA ≥ 5.3 log10 IU/mL »), ou AgHBe positif si l'ADN n'est pas disponible ; vaccination du nouveau-né dans les 24 heures (OMS R1, R3, R4) |
| `DOSE-SYPH-GR-PRECOCE-001`, `-PRECOCE-2-001`, `-TARDIVE-001` | benzathine pénicilline G 2,4 millions d'unités : OMS R3 et R7 cités en entier, deuxième dose CDC (K098) ; mises en garde citées pour l'intervalle (OMS : 14 jours ; CDC : 9 jours, reprendre le traitement) |
| `DOSE-SYPH-GR-ALT-PRECOCE-001`, `-ALT-TARDIVE-001` | alternatives de l'OMS si la pénicilline est impossible (R4b, R8b), avec la mise en garde du CDC citée (K101) ; affichées seulement si l'allergie est notée |
| `DOSE-SYPH-NN-001` | nouveau-né normal, mère correctement traitée : « benzathine penicillin G 50 000 U/kg/day single dose » (remarque de l'OMS R10) |

Points validés tels qu'implémentés le 09/12/2026 : (1) divergence sur l'allergie à la pénicilline : le CDC impose la désensibilisation, l'OMS admet
érythromycine, ceftriaxone ou azithromycine « with caution » si la désensibilisation est impossible ; les deux sont affichés, et
la dose de pénicilline reste affichée avec une précaution en cas d'allergie (traitement après désensibilisation) ;
(2) recommandations du CDC (États-Unis) utilisées pour le dépistage répété, le suivi et l'échographie, faute d'équivalent français
dans la base ; (3) pas de dose de ténofovir dans la source : aucune posologie ; aucune contre-indication du ténofovir dans la
source, donc pas de blocage ; (4) seuil d'ADN ≥ 5,3 log10 UI/mL inclus ; ADN saisi en log10 ; (5) doses néonatales du CDC (par kg,
scénarios différents de ceux de l'OMS) non reprises ; (6) le rappel de dépistage apparaît dans toute grossesse dont le terme est
saisi tant que les deux résultats ne sont pas renseignés.

### Phase 4, seizième lot : menace d'accouchement prématuré et rupture prématurée des membranes (NICE NG25 2022)

Source : NICE NG25 (2022), recommandations 1.2 à 1.14 (VERIFIED ; rang « international / autres nationaux » de la politique
de preuves) ; aucune RPC française sur ce thème dans la base (CNGOF MAP 2016 et RPM 2018 absents). Fichier :
`rules/prematurite.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `OB-MAP-PREV-001` | 16+0 à 24+0 SA : antécédent (accouchement prématuré spontané ou perte ≥ 16 SA) et/ou col ≤ 25 mm : choix progestérone vaginale / cerclage, cerclage si antécédent de RPM ou de traumatisme cervical, sinon progestérone (1.2.1-1.2.5) |
| `OB-MAP-CERCL-URG-001` | 16+0 à 27+6 SA, col dilaté et membranes exposées : cerclage en urgence à envisager ; jamais si infection, saignement actif ou contractions (1.6.1-1.6.4) |
| `OB-RPM-DIAG-001` | symptômes de RPM : spéculum ; liquide visible : pas de test ; sinon IGFBP-1 ou PAMG-1 ; pas de nitrazine ; pas de test si travail établi (1.3.1-1.3.5) |
| `OB-RPM-ATB-001` | RPM : érythromycine orale 10 jours au plus, pénicilline orale si érythromycine impossible, pas d'amoxicilline-acide clavulanique (1.4.1-1.4.3) |
| `OB-RPM-INF-001` | RPM : infection intra-utérine diagnostiquée par l'association clinique, CRP, leucocytes, RCF, jamais un seul élément (1.5.1-1.5.3) |
| `OB-MAP-DIAG-001` | travail suspecté, membranes intactes : jusqu'à 29+6 SA traitement d'emblée ; dès 30+0 SA longueur cervicale (≤ 15 mm : diagnostiqué ; > 15 mm : peu probable) ou à défaut fibronectine (> 50 ng/mL / ≤ 50 ng/mL) ; sans test, traiter (1.7.2-1.7.7) |
| `OB-MAP-TOCO-001` | nifédipine à envisager 24+0-25+6 SA (travail suspecté), à proposer 26+0-33+6 SA ; antagoniste de l'ocytocine si contre-indication ; pas de bêtamimétiques (1.8.1-1.8.5) |
| `OB-MAP-CORT-001` | corticoïdes : discuter 22+0-23+6, proposer 24+0-33+6, envisager 34+0-35+6 SA (travail, naissance programmée ou RPM) (1.9.1-1.9.3, 1.9.6, 1.9.7) |
| `OB-MAP-CORT-REP-001` | une cure de rattrapage avant 34+0 SA si la première date de plus de 7 jours et naissance très probable dans les 48 h ; jamais plus de 2 cures (1.9.4, 1.9.5) |
| `OB-MAP-MGSO4-001` | sulfate de magnésium (travail établi ou naissance programmée dans les 24 h) : discuter 23+0-23+6, proposer 24+0-29+6, envisager 30+0-33+6 SA ; surveillance de la toxicité (1.10.1-1.10.6) |
| `OB-MAP-RCF-001` | travail établi : choix enregistrement externe / auscultation intermittente ; avant 34+0 SA pas de prélèvement au scalp, électrode seulement si toutes les conditions ; clampage du cordon après 60 s au moins (1.12.2-1.12.10, 1.14.1-1.14.2) |
| `OB-MAP-SIEGE-001` | travail prématuré en siège de 26+0 à 36+6 SA : césarienne à envisager (1.13.2, 1.13.4) |
| `DOSE-RPM-ERY-001` | « oral erythromycin 250 mg 4 times a day for a maximum of 10 days » (1.4.1), masquée si l'érythromycine est contre-indiquée |
| `DOSE-MAP-MGSO4-001` | « 4 g intravenous bolus of magnesium sulfate over 15 minutes, followed by an intravenous infusion of 1 g per hour » (1.10.4), avec les mises en garde 1.10.5 et 1.10.6 citées |

Points validés tels qu'implémentés le 09/12/2026 : (1) source britannique seule (pas de RPC CNGOF dans la base) ; (2) aucune dose de corticoïdes, de
nifédipine ni d'atosiban dans la source : aucune posologie affichée pour eux ; (3) fenêtres de terme en semaines révolues (24+0 à
33+6 = 24 à 33 semaines révolues) ; fenêtre de prévention 16+0 à 24+0 SA en semaines décimales (24+1 exclu), le terme courant
servant de repère pour la date de la mesure du col ; (4) seuils : col ≤ 15 mm et ≤ 25 mm inclus, fibronectine > 50 ng/mL,
délai de rattrapage > 7 jours (7 exclu) ; (5) la tocolyse de 24+0 à 25+6 SA ne s'applique qu'au travail « suspecté », comme
dans la source ; (6) tocolyse suspendue tant que la contre-indication à la nifédipine n'est pas documentée ; corticoïdes et
sulfate de magnésium suspendus tant que la contre-indication (variable existante `antenatal_treatment_contraindication`)
n'est pas documentée ; (7) statut du travail (aucun, suspecté, diagnostiqué, établi) saisi par le médecin selon la
terminologie NICE.

### Phase 4, dix-septième lot : thyroïde et grossesse (ATA 2026)

Source : ATA 2026 (thyroïde, préconception, grossesse et post-partum ; 96 énoncés VERIFIED, tableaux et encadrés) ; aucune
source française sur ce thème dans la base. Fichier : `rules/thyroide.json` (nouveau). Le statut thyroïdien est saisi par le
médecin selon l'encadré 1 (le moteur ne dispose pas des intervalles de référence par trimestre).

| Élément | Contenu (source) |
|---|---|
| `OB-THY-DEP-001` | facteur de risque sans pathologie connue : TSH dès le test positif ; intervalle propre au laboratoire et au trimestre, à défaut 0,1-4,0 mU/L aux 1er et 2e trimestres (RT02-01, RT02-02, RT01-02, RT01-03, RT01-06) |
| `OB-THY-LT4-SUIVI-001` | sous lévothyroxine : TSH à la confirmation, toutes les 4 semaines jusqu'à mi-grossesse, au 3e trimestre, 4-6 semaines après adaptation ; cible < 2,5 mU/L (0,5-2,5 si infertilité ou FCS à répétition) ; post-partum : bilan vers 6 semaines, essai d'arrêt possible (RT02-03, RT02-04, RT09-03, RT10-05, RT04-03, RT25-05) |
| `OB-THY-HYPO-001` | franche : TSH ≥ 6 traiter, < 6 contrôle sous 3 semaines ; infraclinique : TSH > 10 traiter, ≤ 10 à envisager au 1er trimestre, ne pas traiter après ; hypothyroxinémie isolée : pas de lévothyroxine (RT09, RT10, RT12) |
| `OB-THY-AC-001` | euthyroïdie avec anticorps : ni lévothyroxine, ni sélénium, ni corticoïdes, ni IgIV ; information sur la thyroïdite du post-partum (RT11, RT24-01) |
| `OB-THY-HYPER-001` | infraclinique (TSH < 0,1 : surveillance toutes les 2-4 semaines) ou thyrotoxicose gestationnelle : pas d'antithyroïdien ; franche par Basedow ou nodule : antithyroïdien, FT4 au tiers supérieur, PTU avant 16 SA ; scintigraphie contre-indiquée (RT13, RT15, RT17, RT20-03) |
| `OB-THY-BASEDOW-001` | antécédent de Basedow : TSH, FT4, TRAb au 1er trimestre ; sans antithyroïdien, TRAb > 3 × LSN : contrôle à 18-22 et 30-34 SA et surveillance fœtale, < 3 × LSN : arrêt du suivi ; sous antithyroïdien : bilan toutes les 2-4 semaines, échographie thyroïdienne fœtale (RT16, RT17) |
| `OB-THY-HEG-001` | hyperemesis sans signe clinique d'hyperthyroïdie : pas de bilan thyroïdien (RT13-01) |
| `OB-THY-PPT-001` | thyroïdite du post-partum : bêtabloquant en phase thyrotoxique symptomatique, lévothyroxine à envisager en phase hypothyroïdienne, contrôle à un an (RT24-02 à RT24-04) |
| `OB-THY-IODE-001` | risque de carence iodée : supplémentation ; mêmes règles sous traitement ; éviter l'excès (RT03) |
| `DOSE-THY-IODE-001` | « 150 mcg per day iodine supplementation », avec les mises en garde citées (apport visé 250 µg/j ; > 500 µg/j à éviter) |
| `DOSE-THY-PTU-001` | rapport méthimazole / PTU « approximately 1:20 (e.g., MMI 5mg once daily = PTU 50mg twice daily) », affiché sous méthimazole, avec RT17-06 |

Points validés tels qu'implémentés le 09/12/2026 : (1) source américaine seule ; (2) statut thyroïdien saisi par le médecin (pas de calcul à partir
de la FT4) ; (3) seuils : TSH ≥ 6 et > 10 mU/L, < 0,1 mU/L, cible < 2,5 mU/L, TRAb > 3 et < 3 × LSN (TRAb = 3 : aucune
branche) ; PTU « before 16 weeks » : < 16 SA (16+0 = branche « à partir de 16 SA ») ; (4) « premier trimestre » saisi par le
médecin, la source admettant d'ajuster la limite de quelques semaines ; (5) facteurs de risque de dysthyroïdie : liste non
transcrite dans la base, appréciation du médecin ; (6) aucune dose de lévothyroxine ni d'antithyroïdien pour la grossesse dans
la source (seulement le rapport de conversion) ; pas de vérification de contre-indication ; (7) validité technique de la TSH
fixée à 28 jours (rythme « toutes les 4 semaines » de la source) ; (8) volets préconception, infertilité et cancers thyroïdiens
non encodés dans ce lot.

### Phase 4, dix-huitième lot : déclenchement du travail et grossesse prolongée (NICE NG207 2021, OMS 2022)

Sources : NICE NG207 (2021, 69 énoncés VERIFIED) et OMS 2022 (déclenchement à terme ou au-delà, 2 énoncés) ; aucune RPC
française sur ce thème dans la base. Fichier : `rules/declenchement.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `OB-DECL-TERME-001` | grossesse sans complication dès 39+0 SA : décollement des membranes ; avant 41 SA pas de déclenchement systématique (OMS R2) ; 41+0 à 41+6 SA : informer des risques et discuter le déclenchement (OMS R1, NICE 1.2.3-1.2.4) ; dès 42 SA sans déclenchement : surveillance renforcée (1.2.7) |
| `OB-DECL-RPM-TERME-001` | RPM avant travail à partir de 37+0 SA : expectative jusqu'à 24 h ou déclenchement ; streptocoque B positif pendant la grossesse : déclenchement immédiat ou césarienne (1.2.13-1.2.16) |
| `OB-DECL-RPM-PRET-001` | RPM avant 37+0 SA : pas de déclenchement avant 34+0 SA sauf indication ; 34+0-37+0 : streptocoque B positif → déclenchement immédiat ou césarienne, sinon discussion (1.2.10-1.2.12) |
| `OB-DECL-METH-001` | évaluation avant déclenchement ; Bishop ≤ 6 : dinoprostone ou misoprostol oral faible dose, méthode mécanique si besoin ; Bishop > 6 : amniotomie et ocytocine ; utérus cicatriciel : prostaglandines contre-indiquées par l'AMM ; hyperstimulation, rupture utérine (1.3, 1.5, 1.7, 1.2.17-1.2.18) |
| `OB-DECL-CI-001` | alerte : RCIU avec retentissement fœtal confirmé (pas de déclenchement, césarienne) ; siège (déclenchement non recommandé en général) (1.2.21-1.2.23) |
| `OB-DECL-MFIU-001` | mort fœtale in utero : soutien ; membranes rompues, infection ou saignement : déclenchement immédiat ou césarienne ; sinon options discutées ; utérus cicatriciel : discussion des méthodes (1.2.27-1.2.32) |
| `DOSE-DECL-MISO-001` | « low dose (25 microgram) oral misoprostol tablets » (1.3.7), avec 1.3.6 (notices des fabricants) ; jamais affichée en cas d'utérus cicatriciel |
| `DOSE-DECL-MFIU-001` | « oral mifepristone 200 mg followed by vaginal dinoprostone or oral or vaginal misoprostol » (1.2.31) ; jamais affichée en cas d'utérus cicatriciel |

Points validés tels qu'implémentés le 09/12/2026 : (1) sources britannique et internationale seules ; (2) aucune dose de dinoprostone ni
d'ocytocine dans la source (renvoi aux notices et protocoles nationaux) ; (3) seuils : 39+0, 41+0 inclus, 42 SA, 37+0 et 34+0
SA en semaines décimales ; Bishop ≤ 6 / > 6 ; (4) le déclenchement est suspendu tant que l'antécédent de césarienne n'est pas
documenté (contre-indication des prostaglandines selon l'AMM citée par NICE) ; (5) streptocoque B : une seule variable « test
positif pendant la grossesse (prélèvement vaginal ou ECBU) » ; (6) « grossesse sans complication » saisie par le médecin.

### Phase 4, dix-neuvième lot : mort fœtale (CNGOF 2024)

Source : CNGOF 2024, RPC « mort fœtale » (87 énoncés VERIFIED, rang 1 de la politique de preuves). Fichier :
`rules/mort_foetale.json` (nouveau). Nouvelle incohérence signalée : mort d'un seul jumeau notée en même temps qu'une mort
fœtale de la grossesse (`twin_fetal_death_vs_stillbirth`, sévérité haute).

| Élément | Contenu (source) |
|---|---|
| `OB-MFIU-DMAF-001` | diminution des mouvements actifs fœtaux : activité cardiaque, évaluation (RCF et/ou échographie, sans score de Manning) ; normale : ni Kleihauer, ni surveillance spécifique, ni déclenchement systématique ; pas de compte systématique (P3.2.1, P3.2.2, R3.1) |
| `OB-MFIU-BILAN-001` | bilan étiologique : examen, échographie, Kleihauer et RAI, anticorps antiphospholipides, puce à ADN (face fœtale du placenta), examen externe, fœtopathologie, placenta ; hémostase si HRP, pathologie hypertensive ou sepsis (P4.1, P4.2.x, R4.x) |
| `OB-MFIU-ACC-001` | naissance sans délai si risque de CIVD ou risque vital ; sinon délai selon la patiente, retour à domicile possible ; voie basse, déclenchement préférable à la césarienne même en cas d'utérus cicatriciel ; mifépristone 24 h avant ; pas de dilatateurs osmotiques ; péridurale ; divergence NICE consignée (P5.1.1, P5.1.2, R5.1.3.1-2, P5.1.6) |
| `OB-MFIU-ACCOMP-001` | annonce, entretiens, traces mémorielles, psychologue systématiquement proposé, associations (P6.1-P6.6) |
| `OB-MFIU-PP-001` | post-partum : cabergoline immédiate (dose non précisée), hospitalisation courte, suivi précoce et consultation de synthèse, congés à partir de 22 SA ou 500 g (P5.2.1, P5.2.2, P6.3.3, P6.2.6) |
| `OB-MFIU-ATCD-001` | grossesse suivante : suivi par un gynécologue-obstétricien, pas de RCF du seul fait de l'antécédent ; SAPL : aspirine + héparine ; vasculaire : aspirine seule ; inexpliquée : ni HBPM ajoutée, ni déclenchement systématique (R7.1.x, P7.2.x) |
| `OB-MFIU-GEM-001` | alerte, mort d'un jumeau : évaluation du survivant ; monochoriale biamniotique : centre de compétence, anémie fœtale aiguë, échographie hebdomadaire, imagerie cérébrale à 4 semaines, pas de naissance immédiate ; bichoriale : échographie mensuelle, pas de prématurité induite (P8.x) |
| `DOSE-MFIU-MIFE-001` | « mifépristone 200 mg au moins 24 heures avant de débuter la prise de prostaglandine » (R5.1.3.2) |
| `DOSE-MFIU-MISO-001` | utérus non cicatriciel : « misoprostol 400 µg toutes les 4 h » de 14 à 31 SA ; à partir de 32 SA, « 200 µg toutes les 4 h » au maximum (P5.1.6) |
| `DOSE-MFIU-MISO-CIC-001` | utérus cicatriciel : « misoprostol 200 µg toutes les 4 h […] sans dépasser la dose de 600 µg/24 h » de 14 à 31 SA (P5.1.6) |

Points validés tels qu'implémentés le 09/12/2026 : (1) divergence avec la règle NICE validée `OB-DECL-MFIU-001` : NICE rappelle que l'AMM
contre-indique les prostaglandines sur utérus cicatriciel et n'affiche pas de dose dans ce cas, le CNGOF propose un protocole de
misoprostol à dose réduite ; les deux règles s'affichent, la divergence est consignée, et la source française est rangée
avant NICE par la politique de preuves ; (2) les doses de misoprostol dépendent du terme (14-31 / ≥ 32 SA) : la citation
complète est affichée, le moteur ne choisit pas la ligne ; (3) aucune dose de cabergoline ni d'aspirine dans la source ;
(4) déclenchement suspendu tant que l'antécédent de césarienne n'est pas documenté ; (5) risque de CIVD = HRP, pathologie
hypertensive ou sepsis (variable existante `hdp_diagnosis` réutilisée) ; (6) mort d'un seul jumeau : variable distincte, avec
signalement d'incohérence si « mort fœtale » est aussi cochée ; (7) cause de l'antécédent saisie par le médecin.

### Phase 4, vingtième lot : lésions périnéales obstétricales (CNGOF 2018, RCOG GTG 29, NICE NG235)

Sources : CNGOF 2018 (prévention et protection périnéale, 99 énoncés VERIFIED), RCOG GTG 29 (2015, lésions du sphincter anal,
38 énoncés) et NICE NG235 (2026, deuxième stade et réparation périnéale). Fichier : `rules/perinee.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `OB-PER-ATCD-LOSA-001` | antécédent de LOSA : examen prénatal, récidive 5-8 %, voie discutée, pas de césarienne ni d'épisiotomie systématiques ; séquelles : option de césarienne programmée (RCOG) ; divergence RCOG/CNGOF consignée (C S005, S088-S092 ; R R033-R035 ; N 1.9.18-1.9.19) |
| `OB-PER-MSF-001` | infibulation : désinfibulation avant l'accouchement (grade C), examen prénatal, information (C S004-S005, N 1.9.20) |
| `OB-PER-PERIANAL-001` | lésions périanales symptomatiques : césarienne programmée ; guéries : voie discutée ; Crohn sans atteinte périanale : pas de césarienne (C S002-S003, S096-S099) |
| `OB-PER-INSTR-001` | naissance instrumentale : ventouse de préférence, retrait du forceps avant la déflexion, épisiotomie médio-latérale à 60° à envisager, amoxicilline-acide clavulanique IV dose unique dans les 6 h (alternative locale si allergie) ; divergence d'angle NICE (45-60°) consignée (C S056-S058, S067 ; R R007-R008 ; N 1.9.23, 1.9.43) |
| `OB-PER-EXAM-001` | après accouchement vaginal : examen systématique avec toucher rectal, second avis si doute, degré supérieur si doute ; affiché tant que le degré n'est pas saisi (C S015-S016 ; R R003, R011 ; N 1.12.5-1.12.11) |
| `OB-PER-SUTURE-001` | 1er degré : suture sauf berges affrontées sans saignement ; 2e degré ou épisiotomie : surjet continu, fil résorbable ; AINS rectaux sauf contre-indication (C S070-S073 ; N 1.12.13-1.12.23) |
| `OB-PER-LOSA-REP-001` | alerte LOSA : opérateur formé, bloc, anesthésie ; 3a bout-à-bout ; 3b paletot ou bout-à-bout ; 3c-4 muqueuse et sphincter interne séparément ; toucher rectal, compte rendu (R R012-R022, R037 ; C S012, S074, S077, S079) |
| `OB-PER-LOSA-SUITES-001` | après LOSA : antibiotiques à large spectre, laxatifs sans lest, kinésithérapie, revue à 6-12 semaines, avis spécialisé si symptômes (R R025-R032, R038) |
| `OB-PER-CS-PREV-001` | césarienne programmée non recommandée pour protéger le périnée (incontinence, prolapsus, sexualité) (C S082, S084, S087, S095) |
| `DOSE-PER-LIDO-001` | « infiltration with up to 20 ml of 1% lidocaine or equivalent » (N 1.12.14) |

Points validés tels qu'implémentés le 09/12/2026 : (1) aucune dose d'amoxicilline-acide clavulanique, d'antibiotique après LOSA, de laxatif ni
d'AINS dans les sources ; (2) antibioprophylaxie instrumentale suspendue tant que l'allergie à la pénicilline n'est pas
documentée, antibiotiques après LOSA tant que l'allergie aux antibiotiques ne l'est pas ; la contre-indication des AINS est
laissée au médecin ; (3) deux divergences consignées : angle de l'épisiotomie (60° CNGOF/RCOG, 45-60° NICE) et césarienne après
LOSA symptomatique (option RCOG ; CNGOF : pas de césarienne systématique) ; (4) le degré de la lésion est saisi par le médecin
(classification NICE/RCOG ; épisiotomie suturée comme un 2e degré) ; (5) les recommandations sur la conduite du deuxième stade
(durées, poussées) ne sont pas encodées dans ce lot.

### Phase 4, vingt et unième lot : allo-immunisation et prévention anti-D (HAS 2016, CNGOF 2024, NICE, RCOG)

Sources : HAS 2016 (suivi de grossesse : groupe, RAI), CNGOF 2024 (anti-RH1 avant 12 SA, 3 énoncés), NICE NG126 (2026,
premier trimestre) et NG201 (2021, 28 SA, saignements après 13 SA), RCOG GTG 63 (2011, hémorragie anténatale), OMS 2016 et 2022
(divergences). La RPC complète du CNGOF sur la prévention de l'allo-immunisation RH1 n'est pas dans la base. Fichier :
`rules/allo_immunisation.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `OB-RH-SURV-001` | rhésus D négatif non immunisée : deux déterminations du groupe, RAI au 6e et au 8e mois (8e mois non nécessaire si anti-D à 28 SA), prophylaxie anti-D à 28 SA ; divergence OMS consignée (HAS E4-1, E8-02, E8-03 ; NICE NG201 1.2.16 ; OMS ANC C.3) |
| `OB-RH-T1-001` | avant 12 SA (fausse couche, IVG, grossesse arrêtée, métrorragies) : pas d'anti-D ; GEU : données insuffisantes (CNGOF) / pas d'anti-D jusqu'à 11+6 SA (NICE) (CNGOF R1-R3, NICE 1.18.1, OMS R8) |
| `OB-RH-12SA-001` | 12+0-12+6 SA : anti-D en cas de traitement médical ou chirurgical d'une fausse couche ou d'une GEU, à envisager si menace avec saignement abondant ou récidivant (NICE 1.18.2-1.18.4) |
| `OB-RH-SAIGN-T2-001` | 13+0 à 19+6 SA, saignement vaginal : anti-D, prophylaxie de routine faite ou non (NICE NG201 1.4.16, RCOG R043) |
| `OB-RH-SAIGN-20-001` | à partir de 20+0 SA : au moins 500 UI d'anti-D, Kleihauer (HFM > 4 mL), doses supplémentaires ; récidive : au moins toutes les 6 semaines (RCOG R013, R043-R045) |
| `OB-RH-ALLO-001` | RAI positive ou immunisation anti-D : identification et titrage obligatoires, pas de prophylaxie (HAS, NICE) |
| `DOSE-RH-250-001`, `DOSE-RH-250-MENACE-001` | « anti-D immunoglobulin prophylaxis at a dose of at least 250 IU (50 micrograms) » à 12+0-12+6 SA (NICE 1.18.2, 1.18.3) |
| `DOSE-RH-500-001` | « at least 500 iu anti-D Ig should be given followed by a test to identify FMH greater than 4 ml » (RCOG R045), avec R044 en mise en garde |

Points validés tels qu'implémentés le 09/12/2026 : (1) la dose de la prophylaxie de 28 SA et celle de 13 à 19+6 SA ne sont pas dans les sources de
la base (RPC CNGOF complète à déposer) ; (2) sources surtout britanniques pour l'anti-D (seul le premier trimestre est couvert
par le CNGOF 2024) ; (3) fenêtres : < 12 SA (semaines décimales), 12 semaines révolues (12+0-12+6), 13+0 à < 20+0, ≥ 20+0 ;
(4) les situations à risque autres que les saignements (amniocentèse, version, traumatisme, accouchement) ne sont pas encodées,
faute de source ; le génotypage RHD fœtal non plus ; (5) le Kleihauer : déconseillé par NICE en début de grossesse, recommandé
par le RCOG après 20 SA (contextes différents) ; (6) la surveillance de l'anémie fœtale en cas d'immunisation n'a pas de source
dans la base.

### Phase 4, vingt-deuxième lot : grossesse gémellaire (ISUOG 2025)

Source : ISUOG 2025 (rôle de l'échographie dans la grossesse gémellaire, 54 énoncés VERIFIED, tableaux de Quintero et du TAPS).
Fichier : `rules/gemellaire.json` (nouveau). La variable existante `twin_chorionicity` reçoit la valeur
« monochoriale_monoamniotique » (sans effet sur la règle signée OB-MFIU-GEM-001).

| Élément | Contenu (source) |
|---|---|
| `OB-GEM-SUIVI-001` | datation (plus grande LCC avant 13+6 SA, PC après 14 SA, FIV), chorionicité avant 13+6 SA, étiquetage, dépistage T21 (ADN libre dès 10 SA), morphologie 18-22 SA ; bichoriale : échographie toutes les 4 semaines ; MCDA : toutes les 2 semaines dès 16 SA, cœur fœtal ; MCMA : centre de référence, césarienne à 32-34 SA (S01-S05, S08, S19, S25) |
| `OB-GEM-COL-001` | avant 24 SA : col ≤ 15 mm, cerclage à envisager ; ≤ 25 mm, progestérone vaginale à envisager ; > 25 mm, pas de progestérone systématique (S11-01 à S11-06) ; divergence avec la règle NICE pour grossesse unique consignée |
| `OB-GEM-RCIUS-001` | discordance ≥ 25 % ou jumeau < 10e percentile : centre de médecine fœtale ; bichoriale : comme un RCIU unique ; monochoriale : Doppler au moins hebdomadaire, interruption sélective à discuter avant 26 SA (S12-S16) |
| `OB-GEM-STT-001` | alerte STT : laser aux stades II-IV (amnioréduction après 26 SA à défaut), stade I : surveillance si asymptomatique et col > 15 mm, stade V : centre de niveau 3 et imagerie cérébrale ; discordance de liquide sans STT : contrôle hebdomadaire (S17-S22, tableau 1) |
| `OB-GEM-TAPS-001` | TAPS : Doppler de l'artère cérébrale moyenne discordant, stadification (tableau 2), prise en charge individualisée (S23) |
| `OB-GEM-DISC-001` | anomalie discordante : centre régional, choriocentèse (bichoriale) ou double amniocentèse (MCDA), fœticide sélectif selon la chorionicité ; discordance de LCC ≥ 10 % ou de clarté nucale ≥ 20 % : avis d'expert (S06, S07, S09, S10) |

Points validés tels qu'implémentés le 09/12/2026 : (1) source internationale seule ; aucune dose (progestérone, chlorure de potassium) dans la
source ; (2) seuils : col ≤ 15 et ≤ 25 mm, < 24 SA ; discordance de poids ≥ 25 % et < 10e percentile (le seuil de 20 % est
seulement cité) ; LCC ≥ 10 %, clarté nucale ≥ 20 % ; (3) la règle NICE OB-MAP-PREV-001 (grossesse unique) peut aussi
s'afficher pour des jumeaux avec col ≤ 25 mm : divergence consignée ; (4) chorionicité, stade de Quintero et suspicion de TAPS
saisis par le médecin ; les seuils du tableau 2 (MoM) ne sont pas évalués par le moteur ; (5) l'interruption sélective et le
fœticide sont cités comme options, jamais proposés automatiquement.

### Phase 4, vingt-troisième lot : contraception (CNGOF 2018)

Source : CNGOF 2018, RPC « contraception » (254 énoncés VERIFIED, rang 1 de la politique de preuves). Fichier :
`rules/contraception.json` (nouveau). Les contre-indications restent celles du score OMS MEC déjà validé.

| Élément | Contenu (source) |
|---|---|
| `GY-CU-001` | contraception d'urgence jusqu'à 120 h : DIU au cuivre en première intention ; sous contraception hormonale : pas d'ulipristal ; IMC > 30 : DIU au cuivre ou ulipristal ; ≤ 72 h : ulipristal ou lévonorgestrel ; > 72 h : ulipristal ; test de grossesse si retard de règles (S042-S064) |
| `GY-DIU-POSE-001` | pose de DIU : examen bimanuel et inspection du col, tout moment du cycle si grossesse exclue, pas d'antibioprophylaxie sauf valvulopathie sévère, fils à 2-3 cm, suivi et contrôle des fils, pas d'échographie systématique, populations sans contre-indication (S065-S099, S107) |
| `GY-DIU-COMPL-001` | sous DIU : perforation (échographie, ASP, cœlioscopie), grossesse (éliminer une GEU, retrait si fils accessibles), métrorragies persistantes (explorations), Actinomyces asymptomatique (rien) (S089-S103) |
| `GY-CONTRA-INIT-001` | consultation structurée, aide à la décision, œstroprogestatif oral au LNG ou au norgestimate en 1re intention, schémas continus possibles, LARC, « quickstart » avec précautions, préservatif (S031-S040, S174-S179, S197) |
| `GY-CONTRA-40-001` | après 40 ans : réévaluation, microprogestatif en 1re intention, DIU au cuivre jusqu'à la ménopause ; à partir de 50 ans : arrêt de l'œstroprogestatif, contraception jusqu'à 1 an d'aménorrhée (S206-S216) |
| `GY-CONTRA-MIGR-001` | migraine nouvelle ou aggravée sous œstroprogestatif : arrêt définitif ; migraine menstruelle de l'intervalle libre : schéma continu ou œstrogènes percutanés (S188-S190) |
| `DOSE-CONTRA-MIGR-001` | « œstrogènes percutanés assez fortement dosés (minimum 1,5 mg de gel/jour ou patchs dosés à 100 µg/24 h) » (S190), jamais affichée si la migraine est apparue ou s'est aggravée sous œstroprogestatif |

Points validés tels qu'implémentés le 09/12/2026 : (1) les doses du lévonorgestrel et de l'ulipristal en contraception d'urgence ne sont pas dans la
source : aucune posologie ; (2) seuils : 120 h, 72 h inclus (au-delà : > 72 h), IMC > 30, 40 et 50 ans ; (3) la branche
« contraception hormonale en cours » passe en premier, pour ne jamais proposer l'ulipristal dans ce cas ; si l'IMC n'est pas
connu, elle n'est pas évaluée (rappel dans le message) ; (4) dépistage des IST avant DIU et infection sur DIU : règles
existantes, non dupliquées ; (5) l'âge de 40 ans s'applique à toute consultation de contraception notée.

### Phase 4, vingt-quatrième lot : IVG et soins liés à l'avortement (OMS 2022)

Source : OMS 2022, abortion care guideline (49 énoncés VERIFIED) ; aucune recommandation HAS ou CNGOF sur l'IVG dans la base ;
les recommandations de politique et d'organisation (dépénalisation, délais légaux, professionnels habilités) ne sont pas
encodées. Fichier : `rules/avortement.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `GY-IVG-MED-T1-001` | IVG médicamenteuse < 12 semaines : mifépristone puis misoprostol (ou misoprostol seul, ou létrozole puis misoprostol), AINS, pas d'antibioprophylaxie, pas de visite systématique, contraception immédiate (R27, R15-16, R9, R34, R43, R50, R8) |
| `GY-IVG-MED-T2-001` | IVG médicamenteuse ≥ 12 semaines : mifépristone puis misoprostol répété toutes les 3 h, antalgie renforcée, prudence si utérus cicatriciel, dose réduite après 24 semaines (R29, R30) |
| `GY-IVG-CHIR-T1-001` | IVG chirurgicale < 12 semaines : aspiration, pas de curetage, préparation du col médicamenteuse facultative sans dilatateur osmotique, antibioprophylaxie, bloc paracervical (R9, R11-14, R17, R23) |
| `GY-IVG-CHIR-T2-001` | IVG chirurgicale ≥ 12 semaines : préparation du col ; 12-13 semaines aspiration, 14-18 dilatation-évacuation, ≥ 19 dilatateur osmotique et médicament (R18, R23, R25) |
| `GY-IVG-INCOMP-001` | avortement incomplet : aspiration ou misoprostol (< 14 semaines de taille utérine), misoprostol répété au-delà, expectative possible (R35-R38) |
| `GY-IVG-RETENTION-001` | grossesse arrêtée < 14 semaines : mifépristone et misoprostol plutôt que misoprostol seul (R31) |
| `GY-IVG-POST-001` | après un avortement : contraception immédiate, DIU non posé après avortement septique (R41-R43, R34) |
| `DOSE-IVG-MED-T1-001`, `-MED-T2-001` | schémas R27 (200 mg de mifépristone puis 800 μg de misoprostol ; létrozole 10 mg 3 jours) et R29 (400 μg toutes les 3 h), avec mises en garde (doses répétées, utérus cicatriciel, > 24 semaines) |
| `DOSE-IVG-COL-001` | préparation du col avant aspiration < 12 semaines (R17) |
| `DOSE-IVG-INCOMP-001`, `-INCOMP-14-001` | 600 μg oral ou 400 μg sublingual (< 14 semaines) ; 400 μg toutes les 3 h (≥ 14) (R36a, R36b) |
| `DOSE-IVG-RETENTION-001` | 200 mg de mifépristone puis 800 μg de misoprostol, ou misoprostol seul (R31) |

Points validés tels qu'implémentés le 09/12/2026 : (1) source internationale seule ; le cadre légal français (délais, procédure) n'est pas évalué ;
(2) chaque dose n'est affichée que dans sa fenêtre de terme (règles séparées < 12 / ≥ 12 semaines) ; seuils < 12, < 14, ≥ 19
semaines en semaines décimales ; (3) la taille utérine de l'avortement incomplet est saisie oui/non par le médecin ;
(4) aucune vérification de contre-indication de la mifépristone ou du misoprostol : la source n'en donne pas ; (5) la mort
fœtale de 14 à 28 semaines (OMS R32) n'est pas encodée, la RPC CNGOF 2024 étant déjà en place ; (6) la règle commune
« après un avortement » s'applique aussi aux fausses couches (variable existante).

### Phase 4, vingt-cinquième lot : saignements utérins anormaux et règles abondantes (NICE NG88 2026, FIGO 2018)

Sources : NICE NG88 (2026, 62 énoncés VERIFIED) et classification FIGO 2018 (PALM-COEIN) ; aucune RPC française sur ce thème
dans la base. Fichier : `rules/saignements_uterins.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `GY-SUA-BILAN-001` | règles abondantes : qualité de vie, interrogatoire, numération pour toutes, coagulation si règles abondantes depuis la ménarche avec antécédents évocateurs, pas de dosages hormonaux, thyroïde seulement si signes ; symptômes associés : examen, hystéroscopie ambulatoire, échographie selon l'orientation, biopsie seulement lors de l'hystéroscopie ; sinon traitement possible sans exploration (1.1-1.3 ; FIGO PALM-COEIN) |
| `GY-SUA-TTT-001` | DIU au lévonorgestrel en 1re intention (pas de pathologie, myome < 3 cm, adénomyose), sinon acide tranexamique, AINS, contraception combinée, progestatifs cycliques ; myome sous-muqueux : résection hystéroscopique ; myome ≥ 3 cm : avis spécialisé et options ; échec : avis spécialisé ; pas de curetage thérapeutique (1.4.2-1.4.3, 1.5.1-1.5.17, 1.5.23) |
| `GY-SUA-UPA-001` | myome ≥ 3 cm, chirurgie et embolisation non adaptées, en échec ou refusées, sans atteinte hépatique : ulipristal intermittent, surveillance hépatique ; Hb ≤ 102 g/L : situation privilégiée (1.5.13-1.5.14) |
| `GY-SUA-CHIR-001` | hystérectomie (discussion complète, complications accrues avec myomes, fonction ovarienne, ovaires conservés sauf demande expresse, voie et type), ablation de l'endomètre (contraception ensuite), myomectomie ou embolisation (fertilité, imagerie préalable, analogue de la GnRH si utérus déformé) (1.4.4-1.4.9, 1.5.16-1.5.24) |
| `DOSE-SUA-UPA-001` | « consider ulipristal acetate 5 mg (up to 4 courses) […] particularly if the haemoglobin level is 102 g per litre or below », avec les mises en garde hépatiques citées |

Points validés tels qu'implémentés le 09/12/2026 : (1) source britannique seule ; (2) aucune dose d'acide tranexamique, d'AINS ni de progestatifs
dans la source ; (3) l'ulipristal exige que l'absence d'atteinte hépatique soit documentée (sinon règle indéterminée) ; le
statut non ménopausé n'est rappelé que dans le message ; (4) le bilan (absence de pathologie, myome < ou ≥ 3 cm, myome
sous-muqueux, adénomyose) est saisi par le médecin ; (5) seuil Hb ≤ 102 g/L (inclus) ; (6) la suspicion de cancer renvoie à
des critères d'orientation non intégrés ; les saignements post-ménopausiques (fiche GY-35) ne sont pas couverts par ce lot.

### Phase 4, vingt-sixième lot : syndrome génito-urinaire de la ménopause (CNGOF/GEMVi 2021, NICE NG23, IMS 2025, EAU)

Sources : CNGOF/GEMVi 2021 (section 3.5, rang 1), NICE NG23 (2026, section 1.5), IMS 2025 (section 5 et 12), EAU 2026
(infections urinaires) et NICE NG123 (hyperactivité vésicale). Fichier : `rules/sgum.json` (nouveau).

| Élément | Contenu (source) |
|---|---|
| `GY-SGUM-001` | sans antécédent de cancer du sein : diagnostic clinique sans examen ; traitement local vaginal en 1re intention (lubrifiants, hydratants, œstrogène vaginal à faible dose), y compris sous traitement systémique ; prastérone ou ospémifène en alternative ; ni laser en 1re intention ni phytothérapie ; divergence CNGOF / NICE-IMS sur l'ordre lubrifiants puis œstrogène consignée (C S060-S076 ; N 1.5.5-1.5.11 ; I S5-11) |
| `GY-SGUM-SEIN-001` | antécédent de cancer du sein : non hormonal d'abord ; œstrogène vaginal à envisager si persistance ; sous inhibiteur de l'aromatase : avis du spécialiste ; RE négatifs : probablement sans danger ; RE positifs : effet inconnu, sans danger apparent sous tamoxifène (N 1.5.9, 1.5.15-1.5.19 ; I S5-53, S5-54, S12-23 ; C S071) |
| `GY-SGUM-URO-001` | femme ménopausée avec cystites récidivantes ou symptômes urinaires : œstrogène vaginal ; hyperactivité vésicale : antimuscarinique associé (E R015 ; I S5-28 à S5-33 ; U 1.4.37) |

Points validés tels qu'implémentés le 09/12/2026 : (1) aucune dose dans les sources (œstrogène vaginal, prastérone, ospémifène) ; (2) divergence sur
la première ligne : CNGOF (lubrifiants et hydratants, puis hormonal à faible dose) / NICE et IMS (œstrogène vaginal d'emblée) ;
les deux sont affichées ; (3) l'antécédent de cancer du sein doit être documenté pour orienter vers l'une des deux règles ;
(4) prolapsus et pessaire (NICE NG123 1.7) laissés au futur lot « prolapsus ».

### Phase 4, lots 27 à 30 (09/12/2026), codés à la suite à la demande du relecteur

#### Lot 27 : incontinence urinaire et prolapsus (NICE NG123 2019) — `rules/urogynecologie.json`

| Élément | Contenu (source) |
|---|---|
| `GY-IU-BILAN-001` | type d'incontinence, bandelette, catalogue mictionnel ≥ 3 jours, résidu si dysurie, pas de pad-test ni d'imagerie ni de cystoscopie, critères d'avis spécialisé (1.3) |
| `GY-IU-TTT-001` | effort ou mixte : rééducation périnéale supervisée ≥ 3 mois ; urgenturie : rééducation vésicale ≥ 6 semaines ; mesures associées ; pas de traitement hormonal systémique (1.4.1-1.4.24, 1.4.35-1.4.36) |
| `GY-IU-HAV-001` | anticholinergique au moindre coût selon la charge anticholinergique et le risque cognitif, molécules à éviter, réévaluation à 4 semaines, œstrogène vaginal si SGUM (1.4.25-1.4.42) |
| `GY-IU-BOTOX-001` | hyperactivité détrusorienne réfractaire : toxine botulique A après avis pluridisciplinaire si autosondage accepté, sinon neuromodulation sacrée (1.4.44-1.4.52) |
| `GY-IU-CHIR-001` | chirurgie de l'incontinence d'effort : options, interventions à ne pas proposer, urodynamique selon les critères, suivi à 6 mois (1.3.15-1.3.16, 1.5) |
| `GY-PROLAPSUS-001` | examen POP-Q sans imagerie, options, rééducation ≥ 16 semaines (stades 1-2), pessaire et précautions (1.6, 1.7) |
| `GY-PROLAPSUS-CHIR-001` | chirurgie selon le compartiment et la conservation de l'utérus, sans prothèse vaginale hors recherche (1.8, 1.9) |
| `GY-MESH-001` | complication de prothèse : avis spécialisé, petite exposition isolée : crème œstrogénique et revue à 3 mois (1.10, 1.11) |
| `DOSE-IU-BOTOX-001` | « Use 100 units as the initial dose of botulinum toxin type A », avec 1.4.50 (200 unités) ; seulement si autosondage accepté |

#### Lot 28 : suites de couches (NICE NG194 2026) — `rules/post_partum.json`

| Élément | Contenu (source) |
|---|---|
| `OB-PP-SORTIE-001` | avant la sortie : mère (dont première miction), bébé (méconium), alimentation, informations, première visite dans les 36 h (1.1.10-1.1.14, 1.2.3-1.2.4) |
| `OB-PP-ALERTE-001` | alerte : saignement, infection, thrombose, douleur thoracique, céphalée, mastite (1.2.4, 1.2.13-1.2.14, 1.2.8-1.2.9) |
| `OB-PP-PERINEE-001` | désunion périnéale : avis spécialisé le jour même ; hygiène, douleur persistante (1.2.15-1.2.22) |
| `OB-PP-6SEM-001` | consultation de 6 à 8 semaines (1.2.1-1.2.12) |
| `OB-PP-NN-001` | alerte nouveau-né : signes de gravité (urgence), méconium non émis à 24 h (1.3.2, 1.4.1-1.4.10) |
| `OB-PP-LACT-001` | inhibition de la lactation : mesures, médicaments, don de lait (1.5.21) |

#### Lot 29 : santé mentale périnatale (NICE CG192) — `rules/sante_mentale_perinatale.json`

| Élément | Contenu (source) |
|---|---|
| `OB-PSY-REPERAGE-001` | questions de Whooley et GAD-2 ; EPDS ou PHQ-9 ; GAD-2 ≥ 3 : GAD-7 (1.5.3-1.5.8) |
| `OB-PSY-SEVERE-001` | antécédent personnel ou familial sévère : psychiatrie périnatale, plan écrit, vigilance psychose 2 semaines (1.4.2, 1.5.9-1.5.11, 1.6.6, 1.9.1, 1.10.1) |
| `OB-PSY-URGENCE-001` | alerte : psychose du post-partum (évaluation dans les 4 h), risque suicidaire (1.5.12, 1.6.3-1.6.5) |
| `OB-PSY-MED-001` | psychotropes : principes, valproate, carbamazépine, lithium (lithiémie), lamotrigine, benzodiazépines, antipsychotiques, antidépresseurs (1.2.3, 1.4.10-1.4.37, 1.9.8-1.9.11) |
| `OB-PSY-TTT-001` | traitement selon le diagnostic : dépression, anxiété, TSPT, troubles alimentaires, addictions, trouble bipolaire ou psychose (1.6-1.9) |

#### Lot 30 : hyperprolactinémie (Pituitary Society 2023, Endocrine Society 2011) — `rules/prolactine.json`

| Élément | Contenu (source) |
|---|---|
| `GY-PRL-BILAN-001` | mesure unique, causes à éliminer (grossesse, médicaments, hypothyroïdie, insuffisance rénale ou hépatique), macroprolactine, effet crochet, IRM, IGF1 ; médicament : arrêt 3 jours ou substitution, antipsychotique avec le psychiatre |
| `GY-PRL-ADENOME-001` | microprolactinome asymptomatique non traité ; symptomatique : cabergoline ou chirurgie experte ; macro : cabergoline (Knosp ≥ 2) ; contraception mécanique ; arrêt après 2 ans |
| `GY-PRL-ECHO-001` | échographie cardiaque : > 2,0 mg par semaine initiale puis tous les 2-3 ans ; ≤ 2,0 mg après 5-6 ans |
| `GY-PRL-GROSSESSE-001` | avant la conception et pendant la grossesse : arrêt de l'agoniste dès la grossesse confirmée, pas de dosage, suivi selon micro ou macro ; divergence bromocriptine (Endocrine Society) / cabergoline (Pituitary Society) consignée |

Points validés tels qu'implémentés le 09/12/2026 (lots 27 à 30) : (1) sources britanniques ou internationales, aucune RPC française sur ces thèmes dans
la base ; organisation britannique (équipes pluridisciplinaires, sage-femme, visiteuse de santé) adaptée au contexte local ;
(2) seule dose citée : toxine botulique A (100 puis 200 unités), affichée seulement si l'autosondage est accepté ; aucune dose
d'anticholinergique, de psychotrope ni de cabergoline thérapeutique ; (3) seuils : GAD-2 ≥ 3 (inclus), cabergoline > 2,0 / ≤ 2,0
mg par semaine ; les seuils écrits en toutes lettres (cinq ou dix fois la normale pour la prolactine) et les seuils des
messages (IMC > 30, 36 h, 4 h) ne sont pas évalués ; (4) diagnostic, type, stade et situations saisis par le médecin ; (5) les
recommandations OMS post-partum 2022 de la base ne sont pas encodées dans le lot 28.

### Phase 4, lots 31 à 34 (09/12/2026), codés à la suite à la demande du relecteur

#### Lot 31 : cholestase intrahépatique gravidique (RCOG GTG 43 2022) — `rules/cholestase.json`

| Élément | Contenu (source) |
|---|---|
| `OB-PIG-DIAG-001` | prurit sur peau normale : acides biliaires ≥ 19 µmol/L, cholestase à évoquer ; < 19 et prurit persistant : contrôle ; autres causes à éliminer (R001-R007) |
| `OB-PIG-PEC-001` | selon le pic : ≥ 100 µmol/L naissance à 35-36 SA et monitorage continu ; 40-99 à 38-39 SA ; 19-39 à 40 SA ou suivi habituel ; pas d'acide ursodésoxycholique en routine ; surveillance, comorbidités (R009-R032) |
| `OB-PIG-PP-001` | contrôle ≥ 4 semaines après l'accouchement ; contraception si cholestase sous œstroprogestatif ; récidive (R034-R038) |
| `OB-PIG-ATCD-001` | grossesse suivante : bilan de référence au premier bilan (R038, R039) |

#### Lot 32 : pertes de grossesse répétées (ESHRE 2022) — `rules/pertes_grossesse_repetees.json`

| Élément | Contenu (source) |
|---|---|
| `OB-FCSR-BILAN-001` | au moins deux pertes : anticorps antiphospholipides, TSH et anti-TPO, anatomie utérine (échographie 3D), caryotype parental selon le risque ; examens non recommandés listés ; mode de vie |
| `OB-FCSR-TTT-001` | SAPL et ≥ 3 pertes : aspirine et héparine préventive ; SAPL et 2 pertes : recherche ; thrombophilie héréditaire : pas d'antithrombotique ; thyroïde ; malformations ; insuffisance cervicale ; pertes inexpliquées : ni héparine, ni aspirine, ni corticoïdes, progestérone si ≥ 3 pertes et saignements |
| `DOSE-FCSR-SAPL-001` | « low-dose aspirin (75 to 100 mg/day) starting before conception, and a prophylactic dose heparin » (R45), seulement si SAPL et au moins trois pertes |

#### Lot 33 : CMV (HAS 2025) et varicelle (RCOG GTG 13 2024) — `rules/infections_virales_grossesse.json`

| Élément | Contenu (source) |
|---|---|
| `OB-CMV-001` | dépistage au premier trimestre (IgM, IgG, avidité) si séronégative ou statut inconnu ; primo-infection : logigramme du CNR, précautions du valaciclovir ; hygiène (HAS R01, R09-R12, R15, R22) |
| `OB-VZV-IMMUNITE-001` | non immune : éviter les contacts, signaler l'exposition, vaccination après l'accouchement (R001-R005) |
| `OB-VZV-EXPO-001` | contact : sérologie si incertain ; non immune : aciclovir ou valaciclovir oral J7-J14, immunoglobulines si antiviraux impossibles (jusqu'à J10) ; contagiosité (R006-R013) |
| `OB-VZV-VARICELLE-001` | varicelle : aciclovir oral si ≤ 24 h de l'éruption à partir de 20+0 SA (à envisager avant) ; forme sévère : aciclovir IV et hospitalisation ; médecine fœtale ; naissance différée de 7 jours en fin de grossesse (R014-R034) |

#### Lot 34 : herpès génital pendant la grossesse (ACOG PB 220 2020) — `rules/herpes_grossesse.json`

| Élément | Contenu (source) |
|---|---|
| `OB-HSV-001` | confirmation par test spécifique ; antécédent : traitement suppressif à partir de 36 SA ; primo-infection au 3e trimestre : césarienne possible ; forme sévère : aciclovir IV ; pas de dépistage systématique (R01-R03, R05, R06, R08) |
| `OB-HSV-ACC-001` | lésions ou prodromes au travail : césarienne ; lésions non génitales : voie vaginale avec pansement ; antécédent seul : pas de césarienne (R04, R06, R07) |
| `DOSE-HSV-GR-PRIMO-001`, `-RECUR-001`, `-SUPPR-001`, `-SEVERE-001` | lignes du tableau 1 (aciclovir, valaciclovir) citées mot pour mot, chacune affichée pour sa situation ; la mention d'extraction « cellule vide » de la ligne sévère n'est pas reprise |

Points validés tels qu'implémentés le 09/12/2026 (lots 31 à 34) : (1) sources britanniques, européennes et américaines, sauf le CMV (HAS 2025) ;
(2) cholestase : seuils d'acides biliaires 19, 40 et 100 µmol/L inclus ; le RCOG ne recommande pas l'acide ursodésoxycholique
en routine (aucune source française dans la base pour comparer) ; (3) pertes répétées : nombre de pertes saisi en catégorie
(« deux », « trois ou plus ») car la source l'écrit en toutes lettres ; (4) varicelle : 24 h et 20+0 SA inclus ; aucune dose
d'aciclovir dans la source RCOG ; (5) CMV : la conduite détaillée renvoie au logigramme du CNR, absent de la base ; aucune dose
de valaciclovir ; (6) herpès : doses du tableau ACOG (reprises des recommandations CDC 2015).

### Phase 4, lots 35 à 38 (09/12/2026), codés à la suite à la demande du relecteur

#### Lot 35 : rythme cardiaque fœtal pendant le travail (NICE NG229 2022) — `rules/rythme_cardiaque_foetal.json`

| Élément | Contenu (source) |
|---|---|
| `OB-RCF-CTG-001` | classification NICE : pathologique (un critère rouge ou au moins deux critères ambre), suspect (un critère ambre), normal (quatre critères blancs) ; rythme de base < 100 ou > 160 bpm, ou hausse de 20 bpm au deuxième stade : rouge ; 100 à 109 bpm ou hausse de 20 bpm : ambre ; 110 à 160 : blanc ; contractions ≥ 5 par 10 minutes ou hypertonie : ambre ; variabilité et décélérations saisies par le médecin en catégorie (blanc, ambre, rouge) selon les tableaux NICE (1.4.x) |
| `OB-RCF-BRADY-001` | bradycardie aiguë ou décélération prolongée ≥ 3 minutes : revue urgente, naissance accélérée si événement aigu, préparation d'une naissance urgente |
| `OB-RCF-AI-001` | inquiétude à l'auscultation intermittente : auscultation plus fréquente, revue, enregistrement continu si l'inquiétude se confirme |

#### Lot 36 : infertilité du couple (NICE NG257 2026, OMS 2025, référence OMS 2021 du sperme) — `rules/infertilite.json`

| Élément | Contenu (source) |
|---|---|
| `PM-INF-ORIENT-001` | 36 ans ou plus, ou cause connue ou suspectée : avis spécialisé d'emblée ; pas de grossesse après 1 an : bilan des deux partenaires ; moins d'un an : conseils (NICE 1.4.1, 1.16.5, 1.16.8) |
| `PM-INF-FEMME-001` | progestérone en milieu de phase lutéale ; cycles irréguliers : FSH et LH ; comorbidité pelvienne : cœlioscopie ; sinon hystérosalpingographie ou HyCoSy ; ni prolactine, ni TSH, ni hystéroscopie systématiques (NICE 1.18.x, OMS 11-17) |
| `PM-INF-SPERME-001` | comparaison aux valeurs de référence (NICE 1.17.1 = OMS 2021 : volume 1,4 mL, concentration 16 M/mL, mobilité progressive 30 %, formes typiques 4 %) ; azoospermie ou < 1 M/mL : génétique ; < 5 M/mL : caryotype à envisager ; anomalie : contrôle (3 mois NICE, 11 semaines OMS) |
| `PM-INF-FIV-001` | infertilité inexpliquée : FIV après 2 ans ; indications de l'ICSI (NICE 1.39.x, 1.50.x) |

#### Lot 37 : cardiopathies et grossesse (ESC 2025) — `rules/cardiopathies_grossesse.json`

| Élément | Contenu (source) |
|---|---|
| `OB-CARDIO-MWHO-001` | classe mWHO 2.0 : IV, discussion de l'interruption ; II-III et III, équipe « cœur et grossesse » ; II, contraception individualisée ; médicaments contre-indiqués (RT01, RT02, RT03, RT20-06) |
| `OB-CARDIO-VALVE-001` | valve mécanique : plan écrit, INR chaque semaine ou toutes les 2 semaines sous AVK, anti-Xa sous HBPM, relais à 36 SA, césarienne si travail sous AVK, délais d'arrêt avant la naissance (RT03, RT19) |
| `OB-CARDIO-AORTE-001` | aorte < 40 mm : voie vaginale ; 40 à 45 mm : péridurale et deuxième stade raccourci ; ≥ 45 mm ou dissection : césarienne ; pas d'ergométrine (RT08) |
| `OB-CARDIO-IC-001` | FEVG < 35 % ou thrombus : HBPM curative ; cardiomyopathie du péripartum : récidive, contraception, génétique, bromocriptine possible avec HBPM (RT07, RT20) |

#### Lot 38 : nausées, vomissements et hyperemesis gravidarum (ACOG PB 189 2018) — `rules/nausees_grossesse.json`

| Élément | Contenu (source) |
|---|---|
| `OB-NVG-001` | traitement précoce ; pyridoxine seule ou avec doxylamine en première ligne ; gingembre ; hyperemesis avec intolérance orale ou déshydratation : réhydratation IV, thiamine avant le glucose, nutrition entérale si échec, pas de cathéter central en routine, méthylprednisolone en dernier recours (R01-R09) |

Points validés tels qu'implémentés le 09/12/2026 (lots 35 à 38) : (1) RCF : la variabilité et les décélérations sont saisies en catégorie NICE (blanc, ambre,
rouge) plutôt que recalculées, les tableaux NICE comportant des durées et des descriptions qualitatives ; référentiel britannique,
pas de RPC française du RCF dans la base ; (2) infertilité : seuils d'âge (36 ans), de durée (1 an, 2 ans) et du sperme inclus
(« or more ») ; nombre total, mobilité totale et vitalité cités dans le message mais non évalués ; seuils d'âge et de nombre de
cycles de FIV propres au financement britannique, cités sans être évalués ; (3) cardiopathies : la source écrit « 40–45 mm » et
« ≥45 mm » ; une aorte de 45 mm est classée dans la branche « césarienne à envisager » ; aucune dose dans les énoncés ESC
(HBPM, bromocriptine) ; (4) nausées : la source ne donne aucune dose de pyridoxine, de doxylamine ni de méthylprednisolone ;
aucune dose n'est affichée.

### Phase 4, lots 39 à 42 (09/12/2026), codés à la suite à la demande du relecteur

#### Lot 39 : dystocie des épaules (CNGOF 2015) — `rules/dystocie_epaules.json`

| Élément | Contenu (source) |
|---|---|
| `OB-DE-MACRO-001` | suspicion de macrosomie : césarienne si estimation > 4 500 g avec diabète ou > 5 000 g sans diabète (S025) ; sinon voie basse, déclenchement encouragé à partir de 39 SA si conditions favorables ; pas de radiopelvimétrie ni de McRoberts prophylactique ; non-progression selon le niveau d'engagement (S022-S032) |
| `OB-DE-ACC-001` | alerte : obstétricien et pédiatre prévenus, McRoberts ± pression sus-pubienne, puis Wood inversée (épaule postérieure engagée) ou Jacquemier ; manœuvres interdites ; gazométrie, sphincter anal, compte rendu, débriefing (S035-S057, S075, S076) |
| `OB-DE-ATCD-001` | antécédent avec complications sévères : césarienne envisageable ; sinon voie basse possible (S033, S034) |

#### Lot 40 : toxoplasmose (HAS 2016, ACOG PB 151) — `rules/toxoplasmose.json`

| Élément | Contenu (source) |
|---|---|
| `OB-TOXO-001` | sérologie obligatoire au premier bilan ; non immunisée : sérologie mensuelle (HAS E4-1, E8-04) ; séroconversion : spiramycine ; infection fœtale : pyriméthamine, sulfadiazine, acide folinique (ACOG R04, R05) ; divergence ACOG R10 (pas de dépistage systématique) documentée |

#### Lot 41 : VIH et grossesse (OMS 2021) — `rules/vih_grossesse.json`

| Élément | Contenu (source) |
|---|---|
| `OB-VIH-DEP-001` | dépistage VIH, syphilis, AgHBs au moins une fois et le plus tôt possible (S006, S023 ; HAS E4-2) |
| `OB-VIH-TTT-001` | traitement antirétroviral en urgence, dolutégravir de préférence, charge virale ; cotrimoxazole si CD4 ≤ 350/mm3 ; VHB : ténofovir ; prévention de la tuberculose (S010-S018, G012-G025, TB R1) |
| `OB-VIH-NN-001` | nouveau-né : AZT + NVP six semaines si haut risque, NVP sinon ; cotrimoxazole ; dépistage ; position OMS sur l'allaitement signalée comme divergence possible (S011-S013, S017, S027) |

#### Lot 42 : deuxième stade du travail et extraction instrumentale (NICE NG235 2026) — `rules/deuxieme_stade.json`

| Élément | Contenu (source) |
|---|---|
| `OB-T2-DUREE-001` | avis senior si la naissance n'est pas imminente après 2 h d'efforts (nullipare) ou 1 h (multipare) ; réévaluation après 1 h ou 30 min ; toucher vaginal horaire ; phase passive sous péridurale (1.9.1, 1.9.3, 1.9.25-1.9.28) |
| `OB-EXTR-001` | indications de l'extraction instrumentale, évaluation, information, heure de la décision, choix de l'instrument, analgésie, refus, césarienne si échec ; épisiotomie et antibioprophylaxie laissées à `OB-PER-INSTR-001` (1.9.34-1.9.44) |

Points validés tels qu'implémentés le 09/12/2026 (lots 39 à 42) : (1) macrosomie : seuils stricts (« supérieure à ») ; diabète de tout type, y compris gestationnel ;
(2) dystocie des épaules : alerte sans seuil, choix de la 2e manœuvre laissé dans le message (pas de saisie de l'engagement de
l'épaule postérieure en urgence) ; (3) toxoplasmose : le moteur suit la HAS pour le dépistage ; traitement selon l'ACOG faute de
source française de traitement ; aucune dose ; (4) VIH : source OMS uniquement ; aucune dose dans les messages (la dose d'éfavirenz
de l'énoncé G019 n'est pas reprise) ; allaitement : position OMS citée, décision avec le service référent ; CD4 ≤ 350 inclus ;
(5) deuxième stade : nullipare = parité 0 ; seuils d'avis senior inclus (2 h et 1 h d'efforts) ; les délais de réévaluation
(1 h, 30 min) ne sont cités que dans le message, la source ne les écrivant pas dans la même unité que les seuils évalués.

### Phase 4, lots 43 à 45 (09/12/2026), codés à la suite à la demande du relecteur

#### Lot 43 : saignements sous THM (IMS 2025) et syndrome de Lynch (ESGO-ESTRO-ESP 2025) — `rules/endometre.json`

| Élément | Contenu (source) |
|---|---|
| `GY-THM-ECHO-001` | saignement non programmé sous THM : facteurs de risque, examen, échographie endovaginale ; facteur majeur ou deux mineurs : explorations immédiates ; endomètre > 4 mm (continu combiné) ou > 7 mm (séquentiel) : biopsie ou hystéroscopie ; normal : ajustements du THM, exploration si saignement au-delà de 6 mois (IMS section 13) ; complète `GY-THM-SAIGN-001` |
| `GY-LYNCH-001` | conseil génétique ; surveillance de l'endomètre vers 30 ans ; hystérectomie et annexectomie avant 40 ans (MLH1, MSH2, MSH6) ou à la ménopause (PMS2) (R006-R009) |

#### Lot 44 : maladie de Willebrand (ASH 2021) — `rules/willebrand.json`

| Élément | Contenu (source) |
|---|---|
| `OB-VWD-001` | cible d'activité 0,50 à 1,50 UI/mL pour l'anesthésie neuraxiale ; acide tranexamique dans le post-partum (R7, R8) |
| `GY-VWD-HMB-001` | règles abondantes : contraception hormonale ou acide tranexamique ; projet de grossesse : acide tranexamique ; pas de desmopressine en premier (R6a, R6b ; NICE NG88 1.2.7) |

#### Lot 45 : grossesse après césarienne (NICE NG192 2025) — `rules/uterus_cicatriciel.json`

| Élément | Contenu (source) |
|---|---|
| `OB-AVAC-001` | décision partagée ; jusqu'à 4 césariennes : seul le risque de rupture utérine diffère selon la voie ; voie basse : monitorage électronique, accès immédiat à la césarienne et à la transfusion ; déclenchement sous surveillance (1.8.1-1.8.5) ; non applicable en cas de mort fœtale (règles dédiées) |

Points validés tels qu'implémentés le 10/12/2026 (lots 43 à 45) : (1) THM : seuils d'épaisseur stricts (> 4 mm, > 7 mm) ; « un facteur majeur ou deux mineurs » saisi
par le médecin (la liste des facteurs n'est pas dans l'énoncé) ; aucune dose de progestatif ; (2) Lynch : âges de 30 et 40 ans
cités, non évalués ; (3) Willebrand : cible 0,50 incluse ; recommandations conditionnelles à très faible niveau de preuve ;
aucune dose d'acide tranexamique ; (4) utérus cicatriciel : aucune source française dans la base ; seuil de 4 césariennes inclus ;
(5) fibromes (GY-11) : pas de nouvelle règle, les règles NICE NG88 déjà validées des saignements utérins les couvrent.

### Phase 4, lots 46 à 49 (10/12/2026), codés à la suite à la demande du relecteur

#### Lot 46 : âge maternel avancé (ACOG/SMFM OCC 11, 2022) — `rules/age_maternel.json`

| Élément | Contenu (source) |
|---|---|
| `OB-AGE-001` | ≥ 35 ans : facteur de risque, échographie du premier trimestre et morphologique détaillée, aspirine si un autre facteur modéré, dépistage prénatal pour toutes, pas de césarienne pour l'âge seul ; ≥ 40 ans : croissance au 3e trimestre, surveillance anténatale, naissance à 39+0-39+6 SA (R01-R09) |

#### Lot 47 : délivrance et rétention placentaire (NICE NG235 2026) — `rules/delivrance.json`

| Élément | Contenu (source) |
|---|---|
| `OB-DELIV-001` | délivrance dirigée ou physiologique ; prolongée si non terminée à 30 min (dirigée) ou 60 min (physiologique) : voie veineuse, pas d'ocytocique IV en routine, examen sous analgésie, délivrance artificielle sous anesthésie ; saignement abondant : ocytociques IV et conduite de l'HPP (1.10.3-1.10.33) |
| `DOSE-DELIV-UTERO-001` | « 10 units of oxytocin (by intramuscular injection), 5 units of oxytocin (by intravenous injection…) or 5 units of oxytocin plus 500 micrograms of ergometrine » (1.10.11), avec la contre-indication de l'ergométrine (1.10.9) et l'injection IV lente (1.10.12), seulement en délivrance dirigée |

#### Lot 48 : ostéoporose post-ménopausique (ESCEO 2019) — `rules/osteoporose.json`

| Élément | Contenu (source) |
|---|---|
| `GY-OP-001` | facteurs de risque, FRAX, densitométrie ; plus de 65 ans avec fracture de fragilité : traitement sans autre bilan ; ostéoporose (T-score ≤ -2,5) ; ostéopénie descriptive ; bisphosphonates oraux en première intention ; relais du dénosumab (R01-R25) |
| `DOSE-OP-CALC-001`, `DOSE-OP-VITD-001` | « daily calcium intake of between 800 and 1200 mg » (R12, avec R14) ; « A daily dose of 800 IU cholecalciferol » (R13) |

#### Lot 49 : thalassémie dépendante des transfusions et grossesse (TIF 2025) — `rules/thalassemie.json`

| Élément | Contenu (source) |
|---|---|
| `OB-THAL-001` | préparation à la grossesse, suivi multidisciplinaire, Hb prétransfusionnelle > 10 g/dL, cœur, diabète, croissance, HBPM, accouchement, post-partum ; splénectomie : pénicilline et HBPM de 28 SA à 6 semaines du post-partum (R019-R047) |
| `DOSE-THAL-FOL-001`, `DOSE-THAL-ASP-001` | « high-dose folic acid (5 mg daily) » (R022) ; « low-dose aspirin (150-160 mg daily) from 12-16 weeks until 36 weeks » (R025, affichée pendant la grossesse) |

Points validés tels qu'implémentés le 10/12/2026 (lots 46 à 49) : (1) âge : seuils de 35 et 40 ans inclus, âge saisi (la source parle de l'âge prévu à
l'accouchement) ; pas de source française ; (2) délivrance : seuils de 30 et 60 minutes inclus ; posologie NICE des utérotoniques
(la RPC CNGOF 2014 de la base ne la donne pas) ; l'HPP reste traitée par `OB-HPP-001` ; (3) ostéoporose : catégorie DXA saisie
(le T-score négatif ne peut pas être ancré tel quel) ; seuil de 65 ans strict ; (4) thalassémie : la dose d'aspirine TIF
(150-160 mg) est plus étroite que celle du CNGOF (RCIU, 100 à 160 mg/jour, `DOSE-RCIU-ASP-001`) ; l'énoncé R040 (« less than 10 g/L ») n'est pas repris
car l'unité semble erronée dans la source.

### Phase 4, lots 50 à 52 (10/12/2026), codés à la suite à la demande du relecteur

#### Lot 50 : cystites de la femme hors grossesse (SPILF 2018, EAU 2026) — `rules/cystites.json`

| Élément | Contenu (source) |
|---|---|
| `GY-CYST-001` | cystite simple : fosfomycine-trométamol dose unique puis pivmécillinam 5 jours, ni fluoroquinolone ni nitrofurantoïne ; à risque de complication : ECBU, traitement différé selon l'antibiogramme (SPILF R001-R008 ; EAU R001, R005, R025) |
| `GY-CYST-REC-001` | récidivantes : ECBU, bilan selon le statut ménopausique, mesures non antibiotiques, œstrogènes vaginaux après la ménopause, auto-traitement, antibioprophylaxie après échec sans nitrofurantoïne (SPILF R010-R017 ; EAU R012-R023) |
| `DOSE-CYST-CANN-001`, `DOSE-CYST-FOSFO-PROPH-001` | « une dose de 36 mg/jour de proanthocyanidine » (R013) ; « un sachet de 3 g tous les 7 j » (R017, avec la mise en garde de R013, affichée seulement après échec des mesures non antibiotiques) |

#### Lot 51 : stérilisation à visée contraceptive (HAS 2013) — `rules/sterilisation.json`

| Élément | Contenu (source) |
|---|---|
| `GY-STERIL-001` | information, consentement de la seule personne, livret et attestation ; délai de réflexion de 4 mois, confirmation écrite ; vasectomie efficace après 8 à 16 semaines (spermogramme) ; stérilisation féminine immédiatement efficace (R001-R028) |

#### Lot 52 : analgésie pendant le travail (NICE NG235 2026) — `rules/analgesie_travail.json`

| Élément | Contenu (source) |
|---|---|
| `OB-ANALG-001` | moyens non médicamenteux, bain, protoxyde d'azote ; péridurale (information, voie veineuse, surveillance, faible concentration) ; PCA de rémifentanil en unité obstétricale ; opioïdes avec antiémétique (1.6.1-1.6.43) |
| `DOSE-ANALG-PERI-001`, `DOSE-ANALG-REMI-001` | « 0.0625% to 0.1% bupivacaine or equivalent combined with 2.0 micrograms per ml fentanyl » (1.6.41, avec 1.6.43) ; « 40 micrograms per bolus with a 2‑minute lockout period » (1.6.21, hors AMM selon NICE, avec 1.6.22) |

Points validés tels qu'implémentés le 10/12/2026 (lots 50 à 52) : (1) cystites : hors grossesse seulement ; antibiotiques nommés sans dose (la SPILF ne les imprime
pas dans ces énoncés) ; la définition chiffrée des cystites récidivantes n'est pas dans la base, le diagnostic est saisi ;
l'EAU propose la nitrofurantoïne en première ligne, la SPILF ne la recommande pas en France pour la cystite simple : le moteur
suit la SPILF ; (2) stérilisation : délai de 4 mois inclus ; (3) analgésie : posologies NICE d'anesthésie (péridurale,
rémifentanil hors AMM) affichées seulement pour la technique choisie ; décision avec l'anesthésiste.

### Phase 4, lots 53 à 57 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 53. Tabac, grossesse et allaitement (HAS 2014, ACOG CO 807) — `rules/addictions_grossesse.json` | `OB-TABAC-001` | repérage sans culpabiliser, aide au sevrage tout au long de la grossesse, substituts nicotiniques (formes orales), varénicline et bupropion contre-indiqués, CO expiré, rechute du post-partum ; allaitement maintenu malgré le tabac (HAS R068-R084) |
| 54. Opioïdes et grossesse (ACOG CO 711) — même fichier | `OB-OPIOID-001` | traitement agoniste opioïde plutôt que sevrage ; surveillance du syndrome de sevrage néonatal (R05, R06, R08, R10) |
| 55. Syndrome prémenstruel (RCOG GTG 48) — `rules/syndrome_premenstruel.json` | `GY-SPM-001` | calendrier sur deux cycles ; COC à la drospirénone, ISRS, TCC ; formes sévères : œstradiol percutané avec progestatif, analogues de la GnRH avec add-back, chirurgie en dernier recours (R001-R046) |
| 56. Douleur pelvienne chronique (RCOG GTG 41) — `rules/douleur_pelvienne.json` | `GY-DPC-001` | évaluation multifactorielle, IST, échographie, cœlioscopie en deuxième intention ; douleur cyclique : traitement hormonal d'épreuve de 3 à 6 mois (R001-R027) |
| 57. Chirurgie digestive pendant la grossesse (SAGES 2024) — `rules/chirurgie_grossesse.json` | `OB-CHIR-001` | appendicectomie (cœlioscopie si fond utérin sous l'ombilic) ; cholécystectomie cœlioscopique ; CPRE pour la voie biliaire principale (R1-R7) |

Points validés tels qu'implémentés le 10/12/2026 (lots 53 à 57) : (1) aucune dose : les énoncés de dosage des substituts nicotiniques sont tronqués dans la base,
la dose de danazol (RCOG R021) n'est pas reprise ; (2) opioïdes : plusieurs énoncés ACOG CO 711 sont mal extraits (colonnes
mêlées) et ne sont pas cités ; (3) sources britanniques ou américaines pour le syndrome prémenstruel, la douleur pelvienne et
la chirurgie pendant la grossesse ; les MICI pendant la grossesse (SAGES R8-R10) ne sont pas encodées.

### Phase 4, lots 58 à 60 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Élément | Contenu (source) |
|---|---|---|
| 58. Lichen scléreux génital (recommandation européenne 2026) — `rules/lichen_sclereux.json` | `GY-LS-001` | dermocorticoïdes puissants ou très puissants en pommade, émollients, pas d'hormones locales ; fille : pas de traitements invasifs, suivi spécialisé ; adulte résistante : deuxième ligne et avis spécialisé ; sténose : chirurgie (R001-R079) |
| 59. Violences (OMS 2013) — `rules/violences.json` | `GY-VIOL-001` | alerte : soutien de première ligne, confidentialité, pas de dépistage universel, accompagnement pendant la grossesse, pas de signalement obligatoire à la police (R01-R09, R37, R38) |
| | `GY-AGRSEX-001` | alerte : examen complet, contraception d'urgence jusqu'à 5 jours, prophylaxie VIH si ≤ 72 h, IST, hépatite B, suivi psychologique (R10-R29) |
| | `DOSE-AGRSEX-LNG-001` | « A single dose of 1.5 mg is recommended, since it is as effective as two doses of 0.75 mg given 12–24 hours apart » (R13, avec R12) |
| 60. Vaccination HPV (OMS 2022) — `rules/vaccination_hpv.json` | `GY-HPV-VAC-001` | 9-14 ans cible prioritaire ; ≥ 15 ans population secondaire ; immunodéprimées prioritaires ; pas pendant la grossesse (P01-P18) |
| | `DOSE-HPV-2D-001`, `DOSE-HPV-1D-001`, `DOSE-HPV-IMMUNO-001` | schémas à deux doses (6 mois minimum), à une dose hors AMM (9-20 ans), et des immunodéprimés (au moins deux, si possible trois) |

Points validés tels qu'implémentés le 10/12/2026 (lots 58 à 60) : (1) lichen scléreux : aucune dose ; la puissance des dermocorticoïdes est citée sans posologie ;
(2) violences : source OMS ; le cadre légal français du signalement n'est pas encodé ; le délai depuis l'agression utilise la
même variable que la contraception d'urgence (heures), seuil de 72 h inclus ; (3) HPV : le calendrier vaccinal français (âges,
rattrapage) n'est pas dans la base et prévaut ; la règle suit l'OMS (9-14 ans, puis ≥ 15 ans) ; schémas vaccinaux placés dans
le registre des posologies.

### Phase 4, lots 61 à 64 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Élément | Contenu (source) |
|---|---|---|
| 61. Préservation de la fertilité (ESHRE 2020, NICE NG257) — `rules/preservation_fertilite.json` | `ON-FP-001` | traitement gonadotoxique : information, aide à la décision, évaluation du risque et de la réserve ; IOP avérée : pas de préservation ; AMH < 0,5 ng/mL : conseil individualisé ; sinon vitrification ovocytaire ou embryonnaire, tissu ovarien si non faisable (T1-T14) |
| 62. Nutrition et activité physique (OMS 2016, ACOG CO 804) — `rules/nutrition_grossesse.json` | `OB-NUTR-001` | alimentation, activité physique, fer et acide folique, pas de multivitamines ni de vitamines B6, C, D ou E systématiques ; caféine > 300 mg/jour : réduire ; apport calcique faible : calcium (A.1-A.10) |
| | `DOSE-NUTR-FERFOL-001`, `DOSE-NUTR-CALC-001` | « 30 mg to 60 mg of elemental iron and 400 µg (0.4 mg) folic acid » (A.2.1, avec le schéma hebdomadaire A.2.2) ; « 1.5–2.0 g oral elemental calcium » (A.3, si apport faible) |
| 63. Phéochromocytome et paragangliome (Endocrine Society 2014) — `rules/pheochromocytome.json` | `OB-PPGL-001` | alerte : métanéphrines, imagerie après preuve biologique, blocage alpha 7 à 14 jours, centre expert en cas de grossesse (R001-R024) |
| 64. Échographie du premier trimestre (ISUOG 2023) — `rules/echographie_t1.json` | `EC-T1-001` | 11+0 à 14+0 SA : vitalité, localisation, chorionicité, anatomie, placenta (pas de prævia à ce terme) (R1-R10) |

Points validés tels qu'implémentés le 10/12/2026 (lots 61 à 64) : (1) préservation : seuil d'AMH 0,5 ng/mL strict ; cadre français de l'AMP non encodé ;
(2) nutrition : l'OMS recommande le fer systématique et ne recommande pas la vitamine D, ce qui peut différer des pratiques
françaises (absentes de la base) : divergence documentée ; règle déclenchée par une demande de conseil, la caféine ou un apport
calcique faible (et non à chaque grossesse) ; seuil de caféine strict ; (3) phéochromocytome : source non obstétricale, la grossesse
n'y est citée que pour l'orientation vers un centre expert ; (4) échographie : bornes 11+0 et 14+0 incluses ; le dépistage
combiné de la trisomie 21 n'est pas encodé (pas de source nationale dans la base).

### Phase 4, lots 65 à 68 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Élément | Contenu (source) |
|---|---|---|
| 65. SOPK, traitement et induction de l'ovulation (SOPK 2023) — `rules/sopk_traitement.json` | `GY-SOPK-TTT-001` | mode de vie, COC, metformine si IMC ≥ 25, anti-androgènes après 6 mois, dépistage psychique et apnée du sommeil (3.x, 4.x) ; complète les règles diagnostiques `GY-SOPK-*` déjà validées |
| | `PM-SOPK-OVU-001` | létrozole en première intention ; gonadotrophines à faible dose (annulation si plus de 2 follicules > 14 mm) ou chirurgie ovarienne en deuxième ; FIV si échec (5.x) |
| | `DOSE-SOPK-AA-001` | 4.6.5 cité en entier (« Spironolactone at 25-100 mg/day… Cyproterone acetate at doses ≥ 10 mg is not advised… »), avec 4.6.1, si hirsutisme |
| 66. Hyperplasie de l'endomètre (RCOG GTG 67) — `rules/hyperplasie_endometre.json` | `GY-HYPER-001` | sans atypie : DIU au lévonorgestrel, progestatifs continus, 6 mois, biopsies ; atypique : hystérectomie totale, ou traitement conservateur encadré si désir de grossesse (R001-R054) |
| | `DOSE-HYPER-PROG-001` | « medroxyprogesterone 10–20 mg/day or norethisterone 10–15 mg/day » (R014, avec R016), si hyperplasie sans atypie |
| 67. Examen pelvien (CNGOF 2023) — `rules/examen_pelvien.json` | `GY-EXAMEN-001` | indication selon le motif : symptômes et pose de DIU oui ; contraception hormonale et dépistage de l'ovaire chez l'asymptomatique non ; grossesse : pas de toucher systématique, spéculum selon la situation (R1-R40) |
| 68. Infertilité inexpliquée (ESHRE 2023) — `rules/infertilite_inexpliquee.json` | `PM-INF-INEXP-001` | examens inutiles listés ; IIU avec stimulation en première intention ; FIV individualisée ; pas d'ICSI ni de grattage ; divergence avec NICE (FIV après 2 ans) documentée (T1-T15) |

Points validés tels qu'implémentés le 10/12/2026 (lots 65 à 68) : (1) SOPK : seuil d'IMC 25 inclus ; médicaments hors AMM ; la posologie des anti-androgènes
est l'énoncé 4.6.5 en entier (avec ses mises en garde) ; (2) hyperplasie : posologie RCOG des progestatifs ; aucune RPC
française dans la base ; (3) examen pelvien : motif de consultation saisi par le médecin (16 motifs) ; (4) infertilité
inexpliquée : divergence ESHRE (IIU d'abord) / NICE (FIV après 2 ans), les deux règles restent affichées.

### Phase 4, lots 69 à 71 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 69. Cancer du col de l'utérus (CNGOF/FRANCOGYN 2025) — `rules/cancer_col.json` | `ON-COL-001` | alerte : traitement dans les 3 mois, IRM, TEP-TDM à partir de IB1 ; IA : hystérectomie simple ; IB1 bas risque : hystérectomie simple ; IB1 non bas risque et IB2 : chirurgie élargie par laparotomie ; IB3-IIB : radio-chimiothérapie et curiethérapie ; IIIA-IVA : avec pembrolizumab ; stadification ganglionnaire (PICO 002-068) |
| | `ON-COL-FERT-001` | préservation de la fertilité : conisation (IA1, IA2 sans emboles), trachélectomie simple (IB1 sans emboles) ; pas de chimiothérapie néoadjuvante dans ce but (PICO 084-091) |
| 70. AMP et infections virales (ESHRE 2021) — `rules/amp_virus.json` | `PM-VIRAL-001` | VHB, VHC, VIH, HPV, HTLV : avis spécialisé, préparation du sperme, voie d'accouchement et allaitement selon le virus ; divergence VIH-allaitement avec l'OMS documentée (T1-T19) |
| 71. Prévention périnéale prénatale (CNGOF 2018) — `rules/prevention_perineale.json` | `OB-PER-PRENAT-001` | massage périnéal encouragé si souhaité ; pas d'exercices du plancher pelvien pour prévenir les LOSA ; pas de mesures du bassin ; pas de césarienne préventive (S009-S082) |

Points validés tels qu'implémentés le 10/12/2026 (lots 69 à 71) : (1) col : stade FIGO 2018, emboles et bas risque IB1 saisis par le médecin ; IB1 sans
précision du risque : aucune branche n'est choisie (pas de classement par défaut) ; IVB hors du champ des énoncés encodés ;
aucune dose ; (2) AMP et virus : cadre réglementaire français non encodé ; VIH et allaitement : ESHRE (éviter si alternative
sûre) diffère de l'OMS (règle OB-VIH-NN-001) ; (3) périnée : règle déclenchée par une demande d'information prénatale ; la
rééducation périnéale du post-partum n'est pas couverte par les énoncés de la base.

### Phase 4, lots 72 à 75 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 72. Syndrome de Turner (guideline 2024) — `rules/turner.json` | `GY-TURNER-PREG-001` | alerte : bilan cardiovasculaire avant grossesse ou AMP ; ASI > 2,5 cm/m2 : grossesse à éviter ; ASI > 2,0 ou facteur de risque : centre expert ; sinon échographie cardiaque vers 20 SA ; PA < 130/80 (R1.13, R4.12, R4.32-R4.36, R6.5) |
| | `GY-TURNER-FERT-001` | information, spécialiste de la fertilité, AMH ; après les premières règles : vitrification ovocytaire ; avant : pas de stimulation ; tissu ovarien seulement en recherche (R3.1, R3.9, R6.1-R6.9) |
| 73. Échecs d'implantation et add-ons (ESHRE 2023) — `rules/echecs_implantation.json` | `PM-RIF-001` | bilan utile et examens ou traitements non recommandés ; divergence PGT-A entre les deux guidelines ESHRE documentée (T1-T30) |
| | `PM-ADDONS-001` | add-ons non recommandés en routine ; activation ovocytaire dans ses indications ; acide hyaluronique au transfert (T6-T42) |
| 74. Hystéroscopie opératoire (BSGE/ESGE 2016) — `rules/hysteroscopie.json` | `GY-HYSTERO-FLUID-001` | alerte : arrêt si déficit ≥ 1 000 mL (hypotonique) ou ≥ 2 500 mL (isotonique), 750 et 1 500 mL si patiente à risque ; 500-1 000 mL hypotonique : surveillance ; embolie gazeuse (R09-R34) |
| 75. Endométriose et infertilité (ESHRE 2022) — `rules/endometriose_fertilite.json` | `PM-ENDO-FERT-001` | pas de suppression ovarienne ; stade I-II : cœlioscopie ou IIU avec stimulation ; III-IV : IIU possible, FIV ; pas de chirurgie systématique avant FIV (T13-T21) |

Points validés tels qu'implémentés le 10/12/2026 (lots 72 à 75) : (1) Turner : seuils d'ASI stricts (> 2,0 ; > 2,5) ; une valeur exactement égale à 2,0 n'est
classée par la source ni à risque ni à faible risque : elle est rangée avec le faible risque ; ASI seulement (pas l'AHI ni le
Z-score) ; (2) PGT-A : « can be considered » (RIF) contre « not recommended for routine » (add-ons) ; (3) hystéroscopie : seuils
inclus (« on reaching this limit ») ; patiente à risque saisie par le médecin ; (4) endométriose : complète les règles GY-ENDO-*
validées ; aucune dose dans ce groupe.

### Phase 4, lots 76 à 79 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Élément | Contenu (source) |
|---|---|---|
| 76. Antibioprophylaxie chirurgicale (SFAR-SPILF 2024) — `rules/antibioprophylaxie.json` | `GY-ABP-001` | délai d'injection, vancomycine, réinjections, pas de prolongation, obésité, E-BLSE (R1.1-R1.7.1) |
| | `DOSE-ABP-REINJ-001`, `DOSE-ABP-ALLERGIE-OBESE-001` | R1.3.2 en entier (réinjections : « toutes les 2 heures pour la céfoxitine (1 g)… ») avec R1.4 ; R1.6 en entier (clindamycine, gentamicine, vancomycine chez l'obèse), si allergie aux bêtalactamines |
| 77. Dysfonctions sexuelles féminines (ACOG PB 213) — `rules/sexologie.json` | `GY-SEXDYS-001` | aborder la sexualité, examen, pas de bilan systématique, psychothérapies ; SGUM : œstrogènes vaginaux ; désir : testostérone transdermique après la ménopause ; douleur : rééducation (R01-R19) |
| 78. Vulvodynie (ACOG CO 673) — `rules/vulvodynie.json` | `GY-VULVO-001` | diagnostic d'élimination, coton-tige, approche pluridisciplinaire, traitements, vestibulectomie si réfractaire (R01-R13) |
| 79. Sarcomes utérins (ESGO 2024) — `rules/sarcomes.json` | `ON-SARC-001` | alerte : myome atypique : IRM experte, pas de morcellement, voie ouverte, centre de référence ; découverte après myomectomie : hystérectomie (R001-R051) |

Points validés tels qu'implémentés le 10/12/2026 (lots 76 à 79) : (1) antibioprophylaxie : les tableaux SFAR par intervention gynécologique et obstétricale
(molécule et dose initiale) sont « partiellement vérifiés » dans la base (colonnes du PDF à revérifier) et ne sont pas encodés ;
seules les recommandations générales et leurs posologies textuelles sont affichées ; (2) sexologie et vulvodynie : sources
américaines, aucune dose ; (3) sarcomes : aucune dose de chimiothérapie.

### Phase 4, lots 80 à 82 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 80. Imagerie et chirurgie non obstétricale pendant la grossesse (ACOG CO 723, 775) — `rules/imagerie_chirurgie_grossesse.json` | `OB-IMAG-001` | échographie et IRM en première intention ; examens irradiants à ne pas refuser si nécessaires ; gadolinium limité ; allaitement poursuivi (R01-R04) |
| | `OB-CHIRNO-001` | chirurgie nécessaire jamais retardée ; convenance après l'accouchement ; thromboprophylaxie ; néonatologie ; RCF selon la viabilité ; corticothérapie si viable (R01-R10) |
| 81. Dépistage des porteurs (ACOG CO 690, ESHG 2016) — `rules/depistage_porteurs.json` | `OB-PORTEURS-001` | préconceptionnel, volontaire ; mucoviscidose, amyotrophie spinale, hémoglobinopathies ; conjoint si porteuse ; conseil génétique si couple porteur ou consanguin (R01-R11) |
| 82. Paludisme et grossesse (OMS 2026) — `rules/paludisme.json` | `OB-PALU-001` | alerte : grave, artésunate IV ou IM ; falciparum non compliqué, artéméther-luméfantrine au T1 puis CTA ; vivax ou ovale, pas de primaquine, chloroquine en prophylaxie ; prévention en zone d'endémie (B008-B055) |

Points validés tels qu'implémentés le 10/12/2026 (lots 80 à 82) : (1) sources américaines ou internationales, aucune RPC française dans la base ; (2) dépistage des
porteurs : le cadre légal français des examens génétiques prévaut (le dépistage élargi n'est pas de routine en France) ;
(3) paludisme : aucune dose dans les messages (les doses de primaquine de la source concernent les situations hors grossesse) ;
la viabilité fœtale est appréciée par le médecin ; aucune dose dans ce groupe.

### Phase 4, lots 83 à 85 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 83. Échographie du 3e trimestre (ISUOG 2024) — `rules/echographie_t3.json` | `EC-T3-001` | 32-36 SA selon le risque ; placenta, anatomie ciblée, présentation ; PAG et macrosomie mieux dépistés à 36 SA ; plus grande citerne ; hydramnios à explorer (R01-R17) |
| | `EC-PRAEVIA-001` | alerte : prævia et cicatrice ou chirurgie utérine : spectre accreta, centre expert, IRM si besoin ; prævia majeur : 28 SA ; postérieur : voie vaginale ; vasa prævia : examen ciblé (R03-R11) |
| 84. Interruption pour anomalie fœtale (RCOG 2010) — `rules/img_anomalie_foetale.json` | `OB-IMG-001` | médecine fœtale, attitude non directive, soutien du refus ; à partir de 22 SA : fœticide proposé (sauf choix pour anomalie létale) ; avant : naissance vivante rare mais possible (R02-R10) |
| 85. Adolescente (ACOG CO 811, 651) — `rules/adolescente.json` | `GY-ADO-001` | première consultation 13-15 ans, entretien seule, confidentialité, pas d'examen pelvien sans symptôme, cycle menstruel à chaque consultation |

Points validés tels qu'implémentés le 10/12/2026 (lots 83 à 85) : (1) sources britanniques, internationales ou américaines ; (2) IMG : la source britannique
fixe le fœticide après 21+6 SA ; le moteur utilise « 22 SA révolues » (ancrage sur « after 22 weeks ») ; en France, l'IMG
relève d'un CPDPN et du cadre légal, non encodés ; (3) prævia : type et antécédents saisis par le médecin ; (4) adolescente : le
cadre français de la confidentialité des mineures n'est pas encodé ; aucune dose dans ce groupe.

### Phase 4, lots 86 à 88 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 86. Suivi de la grossesse normale (HAS 2016, NICE NG201) — `rules/suivi_grossesse.json` | `OB-SUIVI-HAS-001` | examens par consultation (1re avant 10 SA, 2e, 4e au 8e mois, 9e mois) selon les encadrés 4, 6, 8 et 10 de la HAS |
| | `OB-SUIVI-NICE-001` | à chaque consultation : TA, protéinurie, risques ; avant 24 SA : échographies ; ≥ 24 SA : hauteur utérine, mouvements ; ≥ 28 SA : sommeil, pas d'échographie systématique ; ≥ 36 SA : présentation (1.2.x, 1.3.x) |
| 87. Premier stade du travail (NICE NG235) — `rules/travail_premier_stade.json` | `OB-T1-001` | latence < 4 cm ; stagnation suspectée si < 2 cm en 4 h : toucher à 2 h, amniotomie, avis, ocytocine ; progression ≥ 2 cm : pas d'intervention (1.8.1-1.8.58) |
| 88. Cancer gynécologique et grossesse (ESGO/INCIP 2025) — `rules/cancer_grossesse.json` | `ON-PREG-001` | RCP, standard de soins ; pas de chimiothérapie avant 12 SA ni après 35 SA (3 semaines) ou 36 SA (hebdomadaire) ; délai de naissance après la dernière cure ; voie d'accouchement ; allaitement, enfant exposé (R001-R094) |

Points validés tels qu'implémentés le 10/12/2026 (lots 86 à 88) : (1) suivi : calendrier HAS par consultation saisie par le médecin ; les fenêtres
échographiques de la HAS (11-13+6, 20-25, 30-35 SA) et du NICE (11+2-14+1, 18+0-20+6 SA) diffèrent : les deux sont affichées ;
seuils de terme NICE inclus ; (2) travail : seuils de 4 cm (phase active) et de 2 cm en 4 h (stagnation si strictement
inférieure) ; aucune dose d'ocytocine ; (3) cancer et grossesse : seuils de terme stricts (« before 12th », « after 35/36 ») ;
aucune dose ; aucune dose dans ce groupe.

### Phase 4, lots 89 à 91 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 89. Tumeurs ovariennes rares de l'adolescente et de la jeune adulte (ESGO-SIOPE) — `rules/tumeurs_ovariennes_aja.json` | `ON-AJA-001` | alerte : centre spécialisé, IRM, marqueurs, pas de ponction, pas de rupture, ovariectomie plutôt que kystectomie, chirurgie conservatrice, oncofertilité ; bilatérale : préserver un ovaire, génétique (R001-R044) |
| 90. Don de gamètes et d'embryons (ESHRE 2022) — `rules/don_gametes.json` | `PM-DON-001` | information et accompagnement des donneurs (cadre légal, limites, conservation, retrait, risques de la stimulation) et des receveurs (parentalité, origines, risques obstétricaux, révélation à l'enfant) |
| 91. Mosaïque en PGT-A (ESHRE 2022) — `rules/pgt_mosaique.json` | `PM-PGT-MOSA-001` | mosaïque ≠ aneuploïde ; bas niveau : ne pas détruire, transfert possible ; haut niveau : conseil génétique ; pas de rebiopsie ; diagnostic prénatal discuté (R05-R29) |

Points validés tels qu'implémentés le 10/12/2026 (lots 89 à 91) : (1) don et PGT : le cadre légal français (anonymat, accès aux origines, DPI ; le PGT-A n'est
pas pratiqué en routine en France) n'est pas dans la base et prévaut ; (2) tumeurs ovariennes rares : aucune dose de
chimiothérapie ; (3) incontinence anale (GY-40) : pas de nouvelle règle, les énoncés RCOG GTG 29 correspondants sont déjà encodés
dans les règles périnéales validées (OB-PER-*) ; aucune dose dans ce groupe.

### Phase 4, lots 92 à 95 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 92. Facteur tubaire (OMS 2025, NICE NG257) — `rules/facteur_tubaire.json` | `PM-TUBE-001` | hydrosalpinx : salpingectomie ou occlusion avant FIV ; obstruction proximale : cathétérisme ; ≥ 35 ans : FIV ; < 35 ans : chirurgie (I-II) ou FIV (III) (OMS 14, 28-32 ; NICE 1.34) |
| 93. Arrêt cardiaque maternel (ESC 2025) — `rules/arret_cardiaque_maternel.json` | `OB-ACR-001` | alerte : réanimation standard, déplacement utérin à partir de 20 SA, voie veineuse sus-diaphragmatique, aucun médicament refusé, césarienne sur place après 4 minutes sans RACS si fœtus viable (RT16) |
| 94. THM après cancer de l'ovaire (IMS 2025) — `rules/cancer_ovaire_thm.json` | `ON-OV-THM-001` | THM non contre-indiqué en général, options non hormonales d'abord hors ménopause précoce (S14) |
| 95. Échographie morphologique « 20 + 2 plans » (ISUOG 2025) — `rules/echographie_t2.json` | `EC-T2-001` | deux balayages et vingt plans, 65 anomalies structurelles identifiables ou exclues |

Points validés tels qu'implémentés le 10/12/2026 (lots 92 à 95) : (1) facteur tubaire : seuil de 35 ans (« < 35 », « ≥ 35 ») ; grade de Hull et Rutherford saisi ;
(2) arrêt cardiaque : 20 SA inclus ; délai de 4 minutes cité dans le message ; (3) cancer de l'ovaire : la fiche ON-06 n'a dans la
base que des énoncés IMS et la classification O-RADS (déjà encodée comme score) ; (4) échographie : règle descriptive ; aucune
dose dans ce groupe.

### Phase 4, lots 96 à 98 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 96. Imagerie de l'endométriose (HAS-CNGOF 2025) — `rules/endometriose_imagerie.json` | `GY-ENDO-IMG-001` | échographie endovaginale d'abord ; IRM en deuxième intention et en préopératoire ; écho-endoscopie rectale en troisième ; entéro-IRM ; consentement et dignité (S001-S072) |
| 97. Dépistage cardiaque fœtal (ISUOG 2023) — `rules/coeur_foetal.json` | `EC-COEUR-001` | 18-22 SA, situs, quatre cavités, voies d'éjection, gros vaisseaux ; échocardiographie fœtale si anomalie suspectée ou risque élevé (R01-R08) |
| 98. Système nerveux central fœtal (ISUOG 2020, 2021, 2023) — `rules/snc_foetal.json` | `EC-SNC-001` | coupes et mesures de dépistage ; atrium < 10 mm normal ; ≥ 10 mm ou suspicion : neurosonographie ciblée, IRM selon l'expert |

Points validés tels qu'implémentés le 10/12/2026 (lots 96 à 98) : (1) endométriose : complète GY-ENDO-BILAN-001 (ESHRE) ; source française ; (2) SNC : seuil de
10 mm (normal si strictement inférieur) ; la conduite d'une ventriculomégalie n'est pas dans les énoncés de la base ; (3) cœur
fœtal : la fenêtre de 18 à 22 SA est citée sans être évaluée ; aucune dose dans ce groupe.

### Phase 4, lots 99 à 101 (10/12/2026), codés à la suite à la demande du relecteur

| Lot et fichier | Règle | Contenu (source) |
|---|---|---|
| 99. Santé gynécologique des personnes trans et de genre divers (WPATH SOC8) — `rules/sante_trans.json` | `GY-TRANS-001` | dépistages selon les organes présents, contraception, fertilité, grossesse, IVG ; sous testostérone : hématocrite, pas de chirurgie préventive ; sous œstrogènes : estradiol, voie transdermique si risque thrombotique |
| 100. Accompagnement psychosocial en PMA (ESHRE 2015) — `rules/pma_psychosocial.json` | `PM-PSY-001` | soins centrés sur le couple, information préparatoire, évaluation des besoins, SCREENIVF, orientation si risque (R011-R060) |
| 101. Fistule obstétricale (OMS 2018) — `rules/fistule.json` | `GY-FISTULE-001` | sondage vésical de 7 à 10 jours après réparation d'une fistule urinaire simple |

Points validés tels qu'implémentés le 10/12/2026 (lots 99 à 101) : (1) personnes trans : aucune dose ; les traitements d'affirmation de genre relèvent d'équipes
spécialisées ; (2) fistule : une seule recommandation dans la base ; (3) aucune dose dans ce groupe.

#### État des fiches restantes après le lot 101 (aucune règle propre)

- Fiches sans énoncé de recommandation vérifié dans la base (seulement des extraits ou aucune source) : OB-17 (môle), OB-33
  (neurologie), OB-76 (réanimation maternelle), OB-84 (organisation des soins), GY-06 (hyperandrogénie), GY-10 (malformations
  müllériennes), ON-08 (cancers de la vulve et du vagin), EC-07 (échographie gynécologique) : nouvelles sources à déposer.
- Fiches dont les énoncés sont déjà encodés dans des règles validées rattachées à d'autres fiches : OB-08 (ISUOG premier
  trimestre : EC-T1-001), OB-12 (ISUOG jumeaux : règles OB-GEM), OB-39 (RCOG GTG 43 : règles OB-PIG), GY-12 (FIGO : règles
  GY-SUA), GY-14 (ESHRE add-ons : PM-ADDONS-001, PM-RIF-001), GY-40 (RCOG GTG 29 : règles OB-PER), EC-04 (Doppler : énoncés
  techniques d'acquisition).
- Fiches dont les énoncés ne relèvent pas d'une aide à la décision clinique individuelle : PM-07 (laboratoire de FIV,
  ESHRE 2026), OB-34 (tuberculose : aucun énoncé spécifique de la grossesse en dehors de la prévention chez les personnes
  vivant avec le VIH, déjà dans OB-VIH-TTT-001).

### Batterie de cas cliniques et correction de l'affichage des branches (10/12/2026)

Batterie de 30 dossiers complets (`tests/vignettes/batterie_cas_cliniques.json`, `scripts/batterie_cas_cliniques.py`,
rapport `BATTERIE_CAS_CLINIQUES.md`, analyse `BATTERIE_ANALYSE.md`). Défaut majeur trouvé : le message général d'une règle
n'était pas affiché quand une branche était retenue (42 éléments sur 94). Corrigé sur décision du relecteur : affichage
« message général — branche », citations des deux. Défauts restants à traiter : hypertension gravidique non sévère,
prééclampsie sévère et HPP limitées à l'alerte, rappels systématiques en situation urgente, variables proches qui ne se
relaient pas (voir l'analyse).

### Lot 102 — hypertension non sévère, prééclampsie sévère, prévention par l'aspirine

Défaut D2/D3 de la batterie. Fichier `hta_preeclampsie.json` ; 5 variables (`preeclampsia_severe`,
`preeclampsia_adverse_markers`, `pulmonary_oedema`, `hellp_syndrome`, `preeclampsia_risk_high`) ; 2 posologies citées.

- `OB-HTA-001` (alerte) : PA ≥ 140/90 mmHg (définition NICE NG133) sans critère de sévérité (PAS < 160 et PAD < 110,
  ESC 2025) et hors prééclampsie sévère. Message : cible < 140/90, molécules ESC (méthyldopa, labétalol, métoprolol,
  inhibiteur calcique), automesure ou MAPA, pas de repos strict ni de restriction sodée (OMS), poursuite après
  l'accouchement. Branches : prééclampsie avec marqueurs défavorables (naissance à accélérer, ESC RT13-10) ;
  prééclampsie sans signe de sévérité (NICE 1.5.2, naissance à 37 SA) ; ≥ 20 SA (adressage sous 24 h NG201 1.2.26,
  traitement dès 140/90 et naissance à 39 SA ESC, déclenchement à terme OMS) ; < 20 SA (HTA chronique, NG201 1.2.25).
  PAD inconnue avec PAS entre 140 et 159 : règle indéterminée (la sévérité ne peut être exclue).
- `OB-PE-SEV-001` (alerte, URGENCE) : prééclampsie sévère saisie par le médecin. Sulfate de magnésium (OMS R06, R08,
  R09), antihypertenseur (OMS R04, R05 ; ESC RT13-07), pas de corticoïdes pour le HELLP (R23), trinitrine si OAP
  (RT13-08), poursuite post-partum (R15). Branches : OAP ; fœtus non viable (déclenchement, R10) ; < 34 SA (expectative
  sous conditions, R11) ; 34 à 36+6 SA (expectative possible, R12) ; à terme (naissance rapide, R13). Aucune dose de
  sulfate de magnésium : la base n'en imprime pas.
- `OB-PE-ASP-001` (envisager un traitement) : risque élevé saisi par le médecin. Évaluation (NG201 1.2.23), aspirine
  (OMS R02, ESC RT13-03), calcium si apports faibles (R01), pas de vitamines C, D, E, de diurétiques, de repos ni de
  restriction sodée. Branches : < 20 SA (débuter) ; ≥ 20 SA (OMS : avant 20 SA, décision du médecin). Contre-indication
  vérifiée : `aspirin_contraindication`. Posologies citées : `DOSE-PE-ASP-OMS-001` (75 mg) et `DOSE-PE-ASP-ESC-001`
  (75–150 mg de 12 à 36/37 SA) ; divergence avec le CNGOF RCIU (100 à 160 mg) signalée.

Points validés tels qu'implémentés le 10/12/2026 (3 règles et 2 posologies signées) : seuils (140/90 inclus ; sévérité à 160/110 inclus, selon l'ESC) ; saisie par le médecin de la
prééclampsie sévère et du risque élevé (les facteurs de risque ne sont pas listés dans les énoncés de la base) ; terme
de naissance selon l'ESC (37 et 39 SA) à côté de l'OMS ; pas de dose de sulfate de magnésium. Batterie : V03 couvert ;
V04 complété par le diagnostic de prééclampsie sévère (saisie du médecin).

Correctif du validateur de récit (même lot) : un nombre du texte n'est plus considéré comme ancré quand il n'apparaît qu'à l'intérieur d'une empreinte ou d'un identifiant de l'évaluation (« 180 » trouvé dans un sha256).

### Posologie citée d'acide tranexamique dans l'HPP (10/12/2026)

Défaut D3 de la batterie (cas V11). Entrée `DOSE-HPP-TXA-NICE-001` rattachée à `OB-HPP-001` : citation mot pour mot de
NICE NG235 1.10.35 (« 1 g by intravenous injection over 10 minutes », à répéter si besoin après au moins 30 minutes).
Règle `OB-HPP-001` inchangée (signature conservée) ; son message « aucune dose proposée par le moteur » reste exact (la
dose est citée, pas proposée), comme pour `OB-MTEV-IMC50-001`. Seule source de la base imprimant cette dose (OMS 2023 :
paquet de soins sans dose dans l'énoncé ; CNGOF 2014 : pas de dose dans les énoncés extraits).

Point validé tel qu'implémenté le 10/12/2026 (posologie signée) : affichage de la dose dans toute HPP (≥ 500 mL ou HPP déclarée), sans condition supplémentaire.

### Rappels de suivi et relations entre variables (10/12/2026)

Défauts D4 et D5 de la batterie. Aucune règle modifiée (signatures conservées).

- **Rappels de suivi (D4)** : `data/clinical_engine/display_policy.json` liste 4 rappels de suivi systématique
  (`OB-IU-DEP-001`, `OB-SYPH-VHB-DEP-001`, `OB-SUIVI-HAS-001`, `OB-SUIVI-NICE-001`). Ils portent `display_group: "rappel"`,
  sont affichés après les autres recommandations et, si une urgence ou une alerte critique est présente, portent la mention
  « rappel de suivi systématique à reprendre une fois l'urgence prise en charge » (`deferred`). Jamais masqués. Identifiant
  inconnu : signalé au chargement (`display_policy_rejected_at_load`).
- **Implications sûres (D5)** : `data/clinical_engine/implications.json`, du plus précis vers le plus général :
  douleur et sensibilité abdominale ⇒ douleur abdominale ou pelvienne et sensibilité abdominale ; saignement avec douleur
  abdominale ⇒ saignement vaginal et douleur ; douleur de début brutal ⇒ douleur ; défense ⇒ sensibilité abdominale ;
  sensibilité annexielle, douleur à la mobilisation cervicale, douleur utérine provoquée ⇒ sensibilité pelvienne. Appliquées
  seulement si la donnée générale n'est pas saisie, tracées (`derived_from`, source « dérivé (implication : …) ») ; une
  donnée générale saisie « non » est conservée et signalée (`implication_contradicted`). Variables booléennes et absence de
  cycle contrôlées au chargement (fichier non conforme : aucune implication appliquée).
- **Questions liées (D5)** : sans rien déduire, la donnée de départ vraie ajoute des données à compléter : agression
  sexuelle ⇒ rapport non protégé et délai (contraception d'urgence, `GY-CU-001`) ; sensibilité pelvienne ou abdominale ⇒
  douleur spontanée. L'agression sexuelle n'implique pas un rapport non protégé (implication non certaine).

Effets : batterie, 31 → 4 déclenchements non attendus (rappels exclus), 2 rappels marqués « à reprendre » (V04, prééclampsie sévère) ;
V28 propose la question « rapport non protégé » ; non-régression : `OB-GEU-SUSP-001` devient indéterminée (non affichée,
test de grossesse à documenter) dans l'IGH et l'endométrite du post-partum, du fait de la sensibilité pelvienne déduite.

Diagnostic différentiel : un élément établi seulement par une donnée déduite d'une autre donnée déjà comptée pour la même hypothèse n'est pas compté deux fois (champ `supporting_deduced`) ; ex. douleur à la mobilisation cervicale et sensibilité pelvienne déduite, GEU : 3 éléments, comme avant.

Points validés tels qu'implémentés le 10/12/2026 : la liste des 4 rappels ; les 7 implications ; les 3 questions liées.

### Portage des règles du moteur TypeScript de l'application (10/12/2026) — SIGNÉES (version 1.1.0)

Quatre règles que l'application évaluait seule (moteur TypeScript de `haouaweb`), écrites ici avant le retrait de ce
moteur (`docs/moteur-regles/02-plan-branchement-moteur-python.md` du dépôt de l'application). Statut
`pending_validation` : inactives en mode `--strict` tant que le relecteur ne les a pas signées (`sign-rule <ID>`).

| Règle | Source | Équivalent TypeScript |
|---|---|---|
| `OB-PLI-HCG-001` hausse de l'hCG > 63 % à 48 h | NICE NG126 1.8.7 (+ 1.8.5 pour l'intervalle) | EP-PUL-001 |
| `OB-PLI-HCG-002` baisse de l'hCG > 50 % à 48 h | NICE NG126 1.8.8 | EP-PUL-002 |
| `OB-PLI-HCG-003` baisse < 50 % ou hausse < 63 % : revue sous 24 h (alerte) | NICE NG126 1.8.9 | EP-PUL-003 |
| `OB-DG-AVERE-001` diabète pendant la grossesse (à jeun ≥ 7,0 mmol/l, 2 h ≥ 11,1 mmol/l) | OMS 2013 R2 (critères OMS 2006) | OBS-DG-002 |

Nouveautés du noyau : variables `pregnancy_unknown_location` (saisie du médecin), `serum_hcg` (dosages datés) et deux
variables dérivées, `serum_hcg_change_48h_direction` (hausse / baisse / inchangée) et
`serum_hcg_change_48h_magnitude_pct` (amplitude absolue), calculées entre les deux derniers dosages seulement s'ils sont
espacés d'exactement 2 jours (dates sans heure ; 1.8.5 « no earlier ») ; sinon inconnues, avec la raison. Sens et
amplitude séparés pour que les seuils s'écrivent tels qu'imprimés (« 63% », « 50% »). Unité `mg/dL` ajoutée aux bornes
des glycémies (la source imprime mmol/l et mg/dl). Tests : 21 cas embarqués, 4 tests du calcul (`TestHcgChange`) ;
non-régression mise à jour après relecture du diff (seuls ajouts : la nouvelle règle, indéterminée sur deux cas saisis en g/l).

Questions pour le relecteur avant signature :
1. **Plateau (0 %)** : rangé avec « une hausse de moins de 63 % » (`OB-PLI-HCG-003`, revue sous 24 h). La source ne cite pas le plateau.
2. **Valeurs exactement à +63 % ou −50 %** : aucune règle ne conclut (inégalités strictes de la source). L'application les signalait comme anomalie à arbitrer.
3. **Glycémies en g/l (D9)** : la source imprime mmol/l et mg/dl ; le dossier de l'application saisit en g/l, donc
   `OB-DG-AVERE-001` reste indéterminée pour ses patientes. Option : autoriser le passage exact g/l → mg/dl (× 100,
   changement d'échelle décimale, comme g/dl → g/l pour l'hémoglobine), ou retenir une source française imprimant le g/l.
4. **Durée de validité** de `serum_hcg`, `pregnancy_unknown_location` et des variations : 7 jours (paramètre, non sourcé).
5. Le 3e critère de l'OMS (glycémie au hasard ≥ 11,1 mmol/l avec symptômes) n'est pas évalué (pas de variable).

Arbitrage (version 1.1.0 des 4 règles, 10/12/2026), proposé à la demande du relecteur et signé par lui le 10/12/2026 :
1. **Plateau** : maintenu dans `OB-PLI-HCG-003` (revue sous 24 h), car le plateau est le profil le plus évocateur de GEU ;
   mention « à valider » remplacée par la justification.
2. **Valeurs au seuil** : `OB-PLI-HCG-003` passe de « < » à « ≤ » (baisse ≤ 50 %, hausse ≤ 63 %) : aucune variation ne
   reste sans conduite, et le doute va vers la revue la plus rapide. Ancres inchangées (texte de la source) ; écart consigné
   dans les limites de la règle. Cas embarqués : +63 % et −50 % → `met`.
3. **g/l** : pas de conversion par le moteur. Nouvel énoncé extrait et vérifié, `CNGOF-SFD-DG-2010-R08` : « En début de
   grossesse, il est admis de porter le diagnostic de DT2 sur une glycémie à jeun ≥ 1,26 g/l (7 mmol/l) » (accord
   professionnel ; `build_bio_grossesse_batch.py`, témoin négatif « 1,25 » rejeté). `OB-DG-AVERE-001` compare la glycémie à
   jeun (hors HGPO et à jeun de l'HGPO) à 1,26 g/l. Le seuil de 2 heures reste sans valeur en g/l (aucune source de la base) :
   critère indéterminé en g/l, le diabète gestationnel (1,53 g/l) restant évalué par sa propre règle.
4. **Validité de 7 jours** maintenue : un couple de dosages plus ancien sans nouveau dosage rend les règles indéterminées
   et fait demander un nouveau dosage, ce qui est la conduite attendue.
5. **3e critère OMS** : non ajouté (le dossier n'a ni glycémie au hasard ni symptômes) ; limite conservée.

### GY-ENDO-SUSP-001 version 1.1.0 : dysurie et cystite suspectée (10/12/2026, signée)

Défaut D6 de la batterie (cas V21), décision du relecteur « Exclure si cystite » : la dysurie ne compte plus parmi les signes
de l'ESHRE 2022 (T1.1) quand une cystite est suspectée (`cystitis_suspected`, cause alternative notée par le médecin) ; tout
autre signe de la liste suffit toujours. Choix clinique non tiré de la source, consigné dans les notes d'interprétation.
Cystite suspectée avec dysurie seule : règle « indéterminée » (non affichée) tant que les autres signes ne sont pas
renseignés, « non remplie » s'ils sont tous absents. Cystite non renseignée : comportement inchangé. Signature précédente
annulée par la modification ; nouvelle version signée par le relecteur le 10/12/2026.

### Décisions D4, D6, D7 et D8 du plan de branchement de l'application (10/12/2026, décidées par le relecteur)

- **D4, source du diabète gestationnel** : CNGOF/SFD 2010 (R07, g/l) retenu dans `OB-DG-HGPO-001` ; seuils identiques à ceux de
  l'OMS 2013 (0,92 / 1,80 / 1,53 g/l = 5,1 / 10,0 / 8,5 mmol/l). Limite : règle applicable entre 24 et 28 SA ; une HGPO faite
  plus tard (dépistage tardif admis par R04) n'est pas interprétée, la source n'imprimant pas de seuil pour cette période.
- **D6, trimestre** : déduit du terme quand il n'est pas saisi (`context.py`, grossesse en cours seulement), convention
  validée le 04/12/2026 (1er trimestre jusqu'à 13+6 SA, 2e de 14+0 à 27+6, 3e à partir de 28+0), sans définition sourcée ;
  un trimestre saisi reste prioritaire ; valeur marquée « dérivé du terme ». Le score d'anémie OMS 2024 ne s'abstient plus
  (Hb 8,9 g/dl à 19 SA → anémie modérée) ; sa limite « trimestre saisi » est remplacée hors du code signé (`engine.py`),
  signature du score inchangée. Tests : `TestTrimesterFromGa`.
- **D7, durée du post-partum** : 42 jours, désormais sourcée : OMS 2022, soins postnatals, résumé d'orientation p. 8
  (« extending up to six weeks (42 days) »), chunk `WHO-POSTNATAL-2022-DEF01` (`build_who_mca_recs.py`, contrôle pdftotext +
  pdfplumber, témoin négatif « 40 days » rejeté). Après un avortement : même durée, par convention.
- **D8, date des mesures de consultation** : la date de sauvegarde du dossier reste utilisée, mais l'observation porte
  `date_approximate: true` (schéma d'observation) ; le moteur la signale dans le contexte patient et dans les limites de
  l'évaluation, sans rien corriger. À terme : dater la consultation dans le formulaire. Tests : `TestApproximateDate`.

### Corrections issues de la relecture des règles critiques et élevées (10/12/2026) — SIGNÉES le 10/12/2026

Dossier : `RELECTURE_REGLES_CRITIQUES_ELEVEES.md` (généré par `scripts/relecture_regles.py`, avis dans
`relecture_avis_expert.json`). Corrections décidées par le relecteur (« Oui, applique les 5 ») :

- `OB-HTA-SEV-PP-001` 1.1.0 : seuils ≥ 160 / ≥ 110 (la source écrit « over ») et gravité critique ; une PA d'exactement
  160/110 en post-partum ne déclenchait aucune alerte.
- `OB-PE-SEV-001` 1.1.0 : branche « œdème aigu du poumon » retirée (trinitrine IV déjà dans le message général ; placée en
  tête, elle masquait la conduite selon le terme) ; type « urgence ».
- `GY-HYSTERO-FLUID-001` 1.1.0 : alerte critique au seuil seulement ; nouvelle règle `GY-HYSTERO-FLUID-SURV-001` 1.0.0
  (information, gravité modérée) pour la surveillance et le déficit de 500 à 1 000 mL en milieu hypotonique.
- `GY-TURNER-PREG-001` 1.1.0 : ASI exactement 2,0 rangée dans le groupe « suivi péripartum en centre expert ».
- `OB-HPP-001` : règle inchangée (le message identique de la branche n'est pas affiché deux fois : avis initial rectifié) ;
  l'adaptateur de l'application transmet désormais la perte sanguine de l'accouchement validé (mesurée ou estimée).

Lacune relevée, non corrigée faute de source : instabilité hémodynamique hors début de grossesse sans hémorragie déclarée
(source à déposer, par exemple RCOG GTG 56, collapse maternel).

### Relecture des règles critiques et élevées validée ; alerte d'anémie (11/12/2026)

- **Relecture** : les 100 règles critiques et élevées du dossier `RELECTURE_REGLES_CRITIQUES_ELEVEES.md` sont validées par
  le relecteur (« je valide »), telles que signées ; les corrections issues de la relecture avaient été signées le 10/12/2026.
- **Alerte d'anémie** (décision du relecteur : « il faut avoir une alerte ») : quand le score `who_anaemia_2024` établit une
  anémie (toute la fourchette d'hémoglobine ajustée sous le seuil OMS 2024 de la population), le moteur émet une alerte
  `who_anaemia_2024` : gravité élevée si anémie sévère, modérée si modérée ou de sévérité incertaine (tabac non renseigné),
  faible si légère ; aucune alerte si la fourchette est à cheval sur le seuil (anémie seulement possible : le tabagisme est
  demandé). Message sans conduite ni dose (« recherche de la cause et conduite : décision du médecin »), citations des
  tableaux OMS 2024. Code hors du score signé (`engine.py`, `_anaemia_alert`) : la signature du score reste valable.
  Tests : `TestAnaemiaAlert`.
