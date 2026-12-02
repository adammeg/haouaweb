# Refonte du workflow, phase 2 : gynécologie (proposition)

Branche `refonte/workflow-episodes`, après la phase 1B validée le 29/11/2026. Aucun code tant que cette proposition
n'est pas validée (contraintes 4 et 8).

## 1. Ce que demande le cahier des charges (§ 7)

Épisode = **motif**, choisi en un tap ; questions communes (cycles, PBAC, dysménorrhée, dyspareunie, saignements
post-coïtaux ou post-ménopausiques, ménopause et THS, contraception, IST, frottis/HPV, antécédents familiaux de cancer) ;
parcours par motif (saignements PALM-COEIN, masse annexielle IOTA/ADNEX/O-RADS/ROMA, endométriose, prolapsus et
incontinence POP-Q/PFDI-20, sein BI-RADS, col, contraception, ménopause, infections, oncologie) ; **boucles ouvertes** :
écran « À traiter » trié par urgence.

## 2. Existant (audit, § 7)

| Sujet | État |
|---|---|
| Motif | liste de motifs, un seul épisode « gynécologie » par patiente (`ep-<id>-gynecologie`), pas de parcours par motif |
| Cycle actuel, écho pelvienne datée (endomètre, myomes, ovaires, masse, O-RADS), clichés | fait (refonte du dossier, étape 2) |
| Scores dans Assist : `ROMA`, `ADNEX_Simplified`, `POP_Q`, `PFDI_20_Scorer` | **sans source** (« aucune ») ; ROMA et ADNEX existent aussi en calculateurs séparés (`components/scores`) : doublons (décision 3 : `lib/assist` seul moteur) |
| rASRM, stadification FIGO des cancers, score mammaire, scores ménopause | calculateurs, sources non confrontées |
| PBAC, PALM-COEIN, myomes FIGO, adénomyose, biopsie d'endomètre, AFP/hCG/LDH, #Enzian, test de toux, résidu post-mictionnel, BI-RADS, génotype HPV et prochaine échéance, critères d'éligibilité de la contraception, contre-indications au THS, RCP, suivi, boucles ouvertes | absents |

## 3. Confrontation au RAG (29/11/2026)

| Sujet | Dans le RAG | Manque |
|---|---|---|
| Dépistage du col, conduite selon le résultat | **oui** : CNGOF 2025 (arbres, 26 unités), OMS 2021, OMS génotypage 2026 | — |
| Biopsie d'endomètre, hystéroscopie | oui : RCOG GTG 67, NICE NG88, ESGO 2025 | — |
| Ménopause, contre-indications au THS | oui : IMS 2025, CNGOF-GEMVi 2021, NICE NG23 | — |
| POP-Q (usage) | oui : NICE NG123 (prolapsus, incontinence, résidu post-mictionnel) | la définition des points et stades (Bump 1996, ICS/IUGA) |
| Masse annexielle (orientation) | oui : RCOG GTG 62 et 34, IOTA cité | **ADNEX** (modèle), **ROMA** (seuils), **O-RADS US** (catégories) |
| Endométriose | oui : ESHRE 2022, HAS-CNGOF imagerie 2025 | **#Enzian 2021** |
| Saignements | — | **PALM-COEIN et myomes FIGO** (Munro 2018), **PBAC** (Higham 1990) |
| Prolapsus, incontinence | NICE NG123 | **PFDI-20** (Barber 2005, version française de Tayrac 2007) |
| Sein | — | **BI-RADS** (ACR) |
| Contraception | CNGOF 2018 | **critères d'éligibilité OMS (MEC 2015)** |
| Infections | CDC 2021, CNGOF-SPILF 2018 | — |

## 4. Sources à ajouter au RAG (téléchargements à autoriser un par un)

| Document | Accès probable | Pour |
|---|---|---|
| OMS, Medical eligibility criteria for contraceptive use, 5e éd. 2015 (et mises à jour) | libre (OMS) | contraception |
| Munro et al., FIGO PALM-COEIN et systèmes FIGO 2018 (IJGO) | à vérifier | saignements, myomes FIGO |
| Van Calster et al., modèle ADNEX (BMJ 2014) | libre | masse annexielle |
| Andreotti et al., O-RADS US (Radiology 2020) et ACR O-RADS US v2022 | à vérifier | masse annexielle |
| Keckstein et al., #Enzian 2021 (AOGS) | libre | endométriose |
| Moore et al., ROMA (2009) ; Barber 2005 et de Tayrac 2007 (PFDI-20) ; Bump 1996 (POP-Q) ; Higham 1990 (PBAC) ; ACR BI-RADS | payant probable | PDF à fournir par le médecin |

## 5. Découpage proposé (un incrément = un rapport, comme en phase 1B)

1. **Épisode par motif** : un épisode gynécologique par motif (`ep-<id>-gyn-<motif>`), ouvert à la consultation et clos
   à la résolution ; questions communes dans l'anamnèse commune (ajouts additifs) ; PBAC si source.
2. **Moteur unique** : ROMA, ADNEX, POP-Q, PFDI-20 et rASRM sur `lib/assist` après test de parité avec les calculateurs ;
   sources affichées (pas de source, pas d'affichage).
3. **Col** : génotype HPV, colposcopie, biopsie, conduite et **prochaine échéance** selon les arbres CNGOF 2025.
4. **Saignements** (PALM-COEIN, myomes FIGO, biopsie d'endomètre selon RCOG/NICE) et **masse annexielle** (IOTA,
   ADNEX, O-RADS, marqueurs, AFP/hCG/LDH, décision).
5. **Contraception** (critères OMS) et **ménopause** (contre-indications au THS, IMS 2025).
6. **Endométriose** (#Enzian), **prolapsus et incontinence** (test de toux, résidu), **sein** (BI-RADS), **infections**
   (contrôle, partenaire), **oncologie** (RCP, suivi).
7. **Boucles ouvertes** : écran « À traiter » (examen prescrit sans résultat, contrôle prévu non fait, frottis en
   retard, patiente perdue de vue), trié par urgence.

## 6. Décisions attendues

1. Valider le découpage et l'ordre.
2. Épisode par motif (`ep-<id>-gyn-<motif>`) au lieu d'un épisode gynécologique unique : évolution du modèle, additive
   (les épisodes existants restent lisibles).
3. Sources à télécharger (section 4), et PDF payants à fournir.

## 7. Décisions du médecin (29/11/2026)

1. Découpage validé, **dans cet ordre** (incrément 1 : épisode par motif).
2. **Un épisode gynécologique par motif** (`ep-<id>-gyn-<motif>`).
3. Sources à chercher : OMS MEC (contraception), FIGO PALM-COEIN 2018, ADNEX et O-RADS, #Enzian 2021 ; chaque
   téléchargement sera demandé avec son nom, sa source et sa taille.

## 8. Recherche des sources (en cours, 29/11/2026)

| Document | Lien trouvé | État |
|---|---|---|
| OMS MEC contraception | 6e édition 2025 publiée (remplace la 5e de 2015) ; lien PDF à trouver sur iris.who.int | à chercher |
| Munro 2018, FIGO PALM-COEIN | dépôt de l'Université d'Édimbourg (pure.ed.ac.uk), PDF servi | taille et licence à confirmer |
| Van Calster 2014, ADNEX (BMJ, CC BY-NC) | dépôt unicatt.it : accès refusé (403) | autre copie à chercher |
| Keckstein 2021, #Enzian (accès ouvert) | dépôt BORIS (Berne) : renvoie une page web | lien PDF direct à trouver |
| Andreotti 2020, O-RADS US | copie hébergée par Dartmouth (9,0 Mo) ; licence de la copie inconnue | à confirmer, ou PDF à fournir |



### Téléchargements faits (29/11/2026, autorisés, licences déclarées détenues)

`hawaemd_rag/data/clinical_kb/sources/_gyn_batch/` (provenance et SHA-256 dans `README.txt`, `sha256.txt`) :
OMS MEC 6e édition 2025 (3,6 Mo), Munro 2018 FIGO PALM-COEIN (1,4 Mo), Van Calster 2014 ADNEX (2,0 Mo ; coefficients du
modèle dans l'annexe supplémentaire, absente), Andreotti 2020 O-RADS US (9,0 Mo). Une copie « ADNEX 2014 » d'Oxford
était un autre article (Barreñada, BMJ Open 2025) : supprimée. #Enzian : reporté. **Extraction dans le RAG : à faire
dans l'incrément qui utilise chaque document** (MEC → 5 ; PALM-COEIN, O-RADS, ADNEX → 2 et 4).

## Incrément 1 (29/11/2026) : un épisode par motif

| Fichier | Rôle |
|---|---|
| `src/types/domain.ts` | Champs additifs `g_motif_code` (motif structuré de la consultation) et `g_episodes` (épisodes par motif : ouverture, clôture, résolution) |
| `src/lib/workflow/gyn-episodes.ts` | Les 12 motifs du § 7.1 ; reprise : chaque motif de l'ancienne liste est rattaché à un code ; ouvrir (une seule fois par motif), clore |
| `src/lib/workflow/derive-core.ts` | Double écriture : `ep-<id>-gyn-<motif>` (sinon `ep-<id>-gynecologie` comme avant) ; épisode clos avec sa résolution, rouvert si un nouvel épisode du même motif est ouvert ; consultations historiques rattachées à leur motif |
| `src/components/dossier/gyn-motif-episodes.tsx`, `anamnese-gyn.tsx` | Motif en un tap (12 boutons), motif déduit de l'ancien texte signalé, liste des épisodes avec « Clore l'épisode » ; « Infertilité » propose de passer en Infertilité / AMP |
| `src/lib/patient-utils.ts` | Nouvelle consultation : le motif structuré est remis à zéro, les épisodes sont conservés |
| `tests/workflow-gyn-episodes.test.mjs` | Motifs, reprise de l'ancienne liste, ouverture unique, clôture, identifiants d'épisode, double écriture |

Le motif libre (`motif`) n'est jamais écrasé : il n'est rempli que s'il est vide.

### Vérifié (incrément 1)

- 272 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : 12 motifs ; motif
  déduit de « Métrorragies / Ménorragies » signalé ; épisode ouvert en un tap puis clos avec sa résolution.
- Non vérifié : base MongoDB réelle (un nouvel identifiant d'épisode crée un nouvel épisode ; l'ancien
  `ep-<id>-gynecologie` reste lisible), mobile, mode sombre.

## Incrément 2 (29/11/2026) : moteur unique et sources des scores gynécologiques

### Fait

| Fichier | Rôle |
|---|---|
| `hawaemd_rag/scripts/clinical_kb/build_gyn_batch.py` | O-RADS US 2020 (Andreotti) : catégories et risque de malignité dans le RAG, VERIFIED (« < » et « ≥ » relus sur le rendu de la page 2) ; figure 2 (conduite) non transcrite |
| `src/lib/workflow/orads.ts` | Catégories O-RADS 0 à 5 sourcées (ACR-ORADS-US-2020-CAT), dernière catégorie d'une écho datée |
| `src/lib/dossier/examens.ts` | Menu O-RADS de l'écho pelvienne : libellés et risques sourcés, « 0 » (évaluation incomplète) ajouté |
| `src/lib/assist/scores-gyn.ts`, `run.ts`, `profile.ts` | Score `ORADS_US` : restitue la catégorie de l'échographiste et son risque, **sans conduite** |
| `src/lib/workflow/sources.ts` | États de source de ROMA, ADNEX, POP-Q et PFDI-20 précisés (écarts ci-dessous) |
| `tests/workflow-gyn-scores.test.mjs` | O-RADS confronté au RAG ; audit de parité des calculs en double |

### Audit des calculs en double et des sources

| Score | Constat |
|---|---|
| ROMA | Même équation (Moore 2009) dans Assist et dans le calculateur. **Seuils différents** : Assist mêle 11,4 % (Roche, avant la ménopause) et 25,3 % (Abbott, après) ; le calculateur applique les seuils de la technique choisie (Roche : 11,4 / 29,9). Moore 2009 absent du RAG. |
| ADNEX | Les deux implémentations sont **la même équation binaire locale**, qui n'est pas le modèle IOTA ADNEX (multinomial, 9 variables, 5 catégories). Les coefficients du vrai modèle sont dans l'annexe de Van Calster 2014, non téléchargée. |
| POP-Q | Stades de Bump 1996 absents du RAG (NICE NG123 le cite sans le définir) ; le stade 0 est approché (il exige tous les points à -3 et C ≤ -(LVT - 2)). |
| PFDI-20 | Sous-scores (moyenne × 25) et total 0-300 conformes à l'usage ; Barber 2005 absent du RAG ; le seuil « ≥ 150 = élevé » n'a pas de source. |
| rASRM | Tranches 1-5 / 6-15 / 16-40 / > 40 du calculateur conformes à l'usage, mais la grille ASRM 1997 n'est pas dans le RAG. |
| O-RADS (calculateur masse annexielle) | Attribution de la catégorie par un algorithme local simplifié (les règles de la figure 2 ne sont pas transcrites) ; O-RADS 1 y est présenté « < 1 % » alors que la source ne donne pas de risque pour cette catégorie physiologique. |

Aucun seuil ni calcul modifié : décisions attendues. Le moteur unique (calculateurs branchés sur `lib/assist`) attend ces
décisions, puisque les deux versions de ROMA ne donnent pas la même conclusion.

### Vérifié (incrément 2)

- RAG : 83 tests, évaluation 237/237, 154 documents. haouaweb : 275 tests, types, lint (3 avertissements antérieurs),
  build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : menu O-RADS sourcé,
  résumé de l'écho « O-RADS 4 : Risque intermédiaire (10 % à < 50 %) », score O-RADS dans Assist avec sa source.

### Décisions attendues

1. ROMA : seuils de quelle technique (Roche, Abbott, Fujirebio, au choix du médecin comme dans le calculateur) ? et PDF
   de Moore 2009 pour le sourcer.
2. ADNEX : retirer l'équation locale au profit d'un renvoi au calculateur IOTA officiel (comme pour la FMF), ou fournir
   l'annexe de Van Calster 2014 pour coder le vrai modèle.
3. POP-Q, PFDI-20, rASRM : PDF à fournir (Bump 1996, Barber 2005 / de Tayrac 2007, ASRM 1997) ; d'ici là, affichés
   « sans source ».

### Décision et réalisation : ADNEX (29/11/2026)

Décision du médecin : « Oui, renvoi IOTA ». **Fonction retirée, avec justification** (contrainte 3) : l'équation binaire
du prototype présentée comme ADNEX n'était pas le modèle IOTA publié et n'avait aucune source.

| Fichier | Changement |
|---|---|
| `src/lib/scores/adnex.ts` | Plus de calcul : rappel des données saisies et lien vers le calculateur officiel IOTA (https://www.iotagroup.org/adnexmodel/) |
| `src/components/scores/adnex-score.tsx` | Titre et description du renvoi IOTA (composant non affiché aujourd'hui) |
| `src/lib/scores/annexe.ts`, `src/components/scores/annexe-score.tsx` | ADNEX ne pèse plus dans le verdict du calculateur « Masse annexielle » (verdict sur IOTA, ROMA et O-RADS) ; lien IOTA affiché |
| `src/lib/assist/scores-gyn.ts`, `helpers.ts`, `src/lib/workflow/sources.ts` | Score `ADNEX_IOTA` sans valeur ni pourcentage, comme la FMF ; état « hors RAG » |
| `tests/workflow-gyn-scores.test.mjs` | Aucune valeur ni pourcentage ADNEX, lien officiel |

Vérifié : 275 tests, types, lint, build ; navigateur (dossier fictif) : calculateur « Masse annexielle » avec le lien IOTA,
carte « ADNEX IOTA » dans Assist sans pourcentage. Un test de flux (« streamed patient answers… revision ») a échoué une
fois puis réussi sur deux exécutions complètes : sensible au temps, sans lien avec ADNEX.



### Décision et réalisation : ROMA (29/11/2026)

Décision du médecin : seuils « selon la technique ».

- `src/lib/dossier/examens.ts` : « Technique de dosage (ROMA) » (Roche Elecsys, Abbott Architect, Fujirebio EIA) dans le
  bilan « Marqueurs tumoraux », gardée dans l'examen daté (pas de champ de dossier).
- `src/lib/assist/scores-gyn.ts`, `profile.ts`, `questions.ts` : ROMA d'Assist applique les seuils de la technique du
  dernier examen qui la renseigne, **la même table que le calculateur** (`ROMA_THRESHOLDS`) ; sans technique, le score est
  « incomplet » et Assist demande la technique (aucun seuil choisi à la place du médecin).
- Écart corrigé : Assist appliquait 25,3 % (Abbott) après la ménopause quelle que soit la technique.
- Test : pour les 3 techniques, avant et après la ménopause, Assist et le calculateur donnent la même probabilité, le même
  seuil et la même conclusion.
- Vérifié : 275 tests, types, lint, build ; navigateur (dossier fictif ménopausée, Roche) : « ROMA ÉLEVÉ 45,0 % ≥ seuil
  29,9 % (post-ménopause, Roche Elecsys) » ; la technique apparaît dans l'examen daté. Un test de l'assistant vocal
  (`voice-island`) a échoué une fois en suite complète puis réussi 3 fois seul et en suite complète : sensible à la charge.
- Toujours sans source dans le RAG : équation de Moore 2009 et seuils par technique (PDF à fournir).

Restent en attente : PDF POP-Q, PFDI-20, rASRM, Moore 2009.

## Incrément 3 (29/11/2026) : dépistage du col, conduite et prochaine échéance (CNGOF 2025)

| Fichier | Rôle |
|---|---|
| `scripts/gen-col-arbres.mjs` → `src/lib/workflow/col-arbres.ts` | Les 17 arbres du CNGOF 2025 (cytologie anormale), 66 branches, générés depuis le bundle du RAG (à relancer après chaque réexport) |
| `src/lib/dossier/examens.ts` | Bilan daté « Dépistage du col » : examen (cytologie, test HPV, cotest), cytologie initiale ou réflexe, HPV et génotype (16, 18, autres), résultat cytologique (Bethesda), colposcopie (jonction vue ou non), histologie, grossesse ; valeurs gardées dans l'examen (aucun champ de dossier) |
| `src/lib/workflow/col.ts` | Choix de l'arbre (résultat, âge < ou ≥ 30 ans, initiale ou réflexe, grossesse, histologie) ; échéance = date de l'examen + repère [Mxx] de l'étape choisie |
| `src/components/dossier/gyn-col-card.tsx`, `anamnese-gyn.tsx` | Sous-onglet « 🔬 Col » : examens datés, arbre correspondant (toutes les branches avec leur source), bouton « Programmer » par étape datée, prochaine échéance (dépassée signalée) |
| `tests/workflow-col.test.mjs` | Arbres générés identiques au RAG ; choix de l'arbre pour les 17 situations ; calcul et retard de l'échéance |

**Limite** : l'intervalle du dépistage de routine (résultat normal : cytologie tous les 3 ans de 25 à 29 ans, test HPV tous
les 5 ans de 30 à 65 ans) n'est pas dans le RAG (HAS 2019 absente) : aucune échéance n'est proposée après un résultat
normal. Les champs historiques `g_fcv` / `g_fcv_res` de l'anamnèse commune sont inchangés.

### Vérifié (incrément 3)

- 278 tests, types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif, 28 ans, ASC-US initiale ; session de démonstration locale, contrôle d'accès restauré
  ensuite) : arbre 1 affiché, « Programmer : Test HPV à 5 ans (2031-11-10) », prochaine échéance avec sa source.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.


### HAS 2019 : échéance après un résultat normal (29/11/2026)

Téléchargements autorisés : synthèse (147 Ko) et rapport (3,5 Mo) de la recommandation HAS de juillet 2019. RAG : 10 énoncés
VERIFIED (`HAS-HPV-DEPISTAGE-2019`, fiche ON-01), commit RAG `cb5db98`, 155 documents, 83 tests, évaluation 237/237.

- `src/lib/workflow/col.ts` : `echeanceRoutineCol` (femmes de 25 à 65 ans) : 25-29 ans, cytologie normale → 1 an, puis 3 ans
  après la deuxième normale consécutive ; dès 30 ans, cytologie normale → test HPV à 3 ans ; test HPV négatif → 5 ans ;
  test HPV positif et cytologie réflexe négative → test HPV à 1 an ; résultat anormal → arbres CNGOF.
- Carte du col : le dernier examen fait foi (étape CNGOF programmée sur cet examen, sinon intervalle HAS) ; la source de
  l'échéance est affichée (CNGOF 2025 ou HAS 2019).
- Tests : énoncés HAS confrontés au RAG, 7 situations d'échéance. 279 tests, types, lint, build. Navigateur (dossier fictif,
  42 ans, test HPV négatif) : « Prochaine échéance : 2031-11-10 — Test HPV négatif : nouveau test HPV à 5 ans. Source : HAS
  2019 ». Un test sans rapport a échoué une fois sous charge puis réussi sur deux exécutions complètes.

## Incrément 4 (29/11/2026) : saignements (PALM-COEIN, myomes FIGO) et marqueurs d'une masse annexielle

RAG : Munro 2018 (FIGO, manuscrit accepté) extrait, 9 énoncés VERIFIED (`FIGO-AUB-2018`, fiche GY-01), deux témoins
négatifs rejetés, commit RAG `1112ea9`, 156 documents, 83 tests, évaluation 237/237. Non transcrits : figure 1 (bornes de
fréquence du System 1), table 1 (colonnes mélangées par l'extraction : la durée normale « ≤ 8 jours » n'est donc pas
affichée), figures 5 à 7, table 3.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/saignements.ts` | PALM-COEIN (9 catégories, PALM structurelles) ; types FIGO 0 à 8 des myomes (0 à 3 au contact de l'endomètre : LSM) ; écart normal du cycle selon l'âge (18-25 ans ≤ 9 j, 26-41 ans ≤ 7 j, 42-45 ans ≤ 9 j) ; cycles de 24 à 38 jours habituellement ovulatoires ; orientation PALM déduite des examens datés ; 7 repères NICE NG88 (NFS, coagulation, pas de dosage hormonal, hystéroscopie, biopsie lors de l'hystéroscopie, pas de biopsie à l'aveugle, écho endovaginale) avec leur force publiée ; rappel RCOG GTG 62 R002 (grade C) : LDH, AFP, hCG avant 40 ans si masse ovarienne complexe |
| `src/lib/dossier/examens.ts` | Écho pelvienne : type FIGO du myome principal et nombre de myomes (jeu minimal FIGO) ; nouvel examen daté « Hystéroscopie et biopsie d'endomètre » (constat, histologie) ; AFP et LDH dans les marqueurs tumoraux (hCG y est ajoutée). Valeurs gardées dans l'examen daté (aucun champ de dossier nouveau) |
| `src/components/dossier/gyn-sua-card.tsx`, `anamnese-gyn.tsx` | Sous-onglet « 🩸 Saignements » : orientation PALM-COEIN avec l'examen d'origine et la source, régularité selon l'âge, examens d'hystéroscopie, repères NICE (un élément concordant du dossier est mis en gras : saignements intermenstruels, dysménorrhée modérée ou sévère) ; sous l'écho pelvienne, rappel des marqueurs germinaux avec la date du dernier dosage de chacun |
| `src/components/dossier/exams-card.tsx` | Propriété facultative `addLabel` (« + Hystéroscopie ») ; libellés inchangés ailleurs |
| `tests/workflow-saignements.test.mjs`, `tests/examens.test.mjs` | Libellés et forces confrontés au RAG ; orientation sur les examens les plus récents ; bornes d'âge ; rappel des marqueurs ; AFP et LDH déclarées « examen seulement » |

**Choix à valider** : l'orientation ne couvre que les causes structurelles visibles aux examens (P, L, M) ; l'adénomyose
(critères MUSA, figure 3 en image) et les catégories non structurelles (C, O, E, I, N) restent à la conclusion du médecin,
sans champ dédié. Un champ « catégories PALM-COEIN retenues » dans l'épisode « saignements » serait une évolution de
données : proposée, non faite. Le caractère « complexe » de la masse (RCOG GTG 62) est laissé au médecin : aucune
correspondance avec une catégorie O-RADS n'est inventée.

### Vérifié (incrément 4)

- 285 tests, types, lint, build de production.
- Navigateur (dossier fictif, 32 ans, myome type 2, polype et hyperplasie atypique à l'hystéroscopie, masse de 45 mm ;
  session de démonstration locale, contrôle d'accès restauré ensuite) : AUB-LSM, AUB-P et AUB-M avec l'examen d'origine ;
  « ≤ 7 jours » à 32 ans ; repères NICE avec leur force ; bouton « + Hystéroscopie » et formulaire ; rappel LDH, AFP, hCG
  sous l'écho (AFP du 2026-10-08, LDH et hCG : aucun). Erreurs 503 de la console dues à la base volontairement absente.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

## Incrément 5 (29/11/2026) : contraception (OMS MEC 2025) et ménopause (IMS 2025)

RAG : OMS MEC 2025 (6e édition) extrait, commit RAG `b0f78e0`, 157 documents, 83 tests, évaluation 237/237.
- Catégories 1 à 4 (Box 3.1), usage pratique (section 3.2), notes a et b : 7 énoncés VERIFIED.
- Tableau récapitulatif (section 5.12) : 129 lignes transcrites (`scripts/clinical_kb/mec_2025_summary.py`). Chaque cellule
  est relue dans son rectangle par deux moteurs indépendants (pdfplumber/pdfminer et PDFium) et doit être identique à la
  transcription ; contrôle d'exhaustivité (aucune valeur du tableau hors d'une ligne transcrite) ; témoin négatif rejeté.
  129/129 lignes confirmées. Non transcrits : antirétroviraux et PrEP, tables détaillées par méthode, méthodes hors tableau.
- Particularités conservées telles que publiées : case DMPA/NET-EN vide sur la ligne « Grossesse » ; « 3† » (COC,
  anticonvulsivants inducteurs) sans note dans le tableau récapitulatif (la table COC précise : efficacité réduite).

| Fichier | Rôle |
|---|---|
| `scripts/gen-mec.mjs` → `src/lib/workflow/mec-tableau.ts` | Tableau MEC généré depuis le bundle du RAG (à relancer après chaque réexport) |
| `src/lib/workflow/contraception.ts` | 7 méthodes ; catégorie liée à l'âge calculée depuis la cellule publiée ; catégorie la plus restrictive par méthode (initiation ou poursuite) avec la ou les situations déterminantes ; sous-lignes du post-partum héritant de leur ligne parente ; suggestions d'après le dossier : IMC ≥ 30, tabac selon l'âge, pression artérielle mesurée (bornes 140-159/90-99 et ≥ 160/≥ 100 de la MEC elle-même) |
| `src/lib/workflow/menopause.ts` | 12 repères IMS 2025 (indication, fenêtre avant 60 ans ou dans les 10 ans, schéma selon l'utérus, choix du progestatif, risque thromboembolique et voie transdermique, risque cardiovasculaire, os, fézolinétant et élinzanétant, cancer du sein) avec leur force publiée ; contexte du dossier (âge, hystérectomie mentionnée, IMC affiché sans classement, statut ménopausique) |
| `src/components/dossier/gyn-contraception-card.tsx`, `gyn-menopause-card.tsx`, `anamnese-gyn.tsx`, `src/styles/ux.css` | Sous-onglets « 💊 Contraception » (tableau des méthodes, bascule initiation/poursuite, légende des catégories, suggestions décochables, recherche et liste des 129 situations par groupe) et « 🌸 Ménopause » |
| `tests/workflow-contraception.test.mjs`, `tests/workflow-menopause.test.mjs` | Table générée identique au RAG cellule par cellule ; définitions ; tranches d'âge ; initiation et poursuite ; suggestions ; repères IMS et forces confrontés au RAG |

**Choix à valider** : les situations cochées restent à l'écran (aucune donnée du dossier n'est créée) ; les enregistrer
serait une évolution de données (proposée, non faite). L'IMS ne chiffre pas l'obésité : l'IMC est seulement affiché dans
le repère thromboembolique. L'ancienneté de la ménopause n'a pas de champ : le critère « dans les 10 ans » reste à vérifier
par le médecin au-delà de 60 ans.

### Vérifié (incrément 5)

- 292 tests, types, lint, build de production (3 avertissements antérieurs, fichiers non modifiés).
- Navigateur (dossier fictif, 38 ans, tabac, IMC 31, PA 150/92, hystérectomie ; session de démonstration locale, contrôle
  d'accès restauré ensuite) : suggestions pré-cochées ; COC 3, CIC 3, DMPA 2, autres 1 ; avec migraine avec aura : COC et
  CIC 4, progestatifs 2 à l'initiation et 3 en poursuite, DIU au cuivre 1, DIU au LNG 2 ; onglet Ménopause : « 38 ans :
  critère d'âge rempli », « Hystérectomie mentionnée », « IMC du dossier : 31 ».
- Constat en passant : en développement, le service worker (`public/sw.js`, cache d'abord pour `/_next/static/`) sert
  l'ancien JavaScript tant qu'il n'est pas désinscrit ; en production les noms de fichiers sont hachés, donc sans effet.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

## Incrément 6 (30/11/2026) : endométriose, prolapsus et incontinence, sein, infections, suspicion de cancer

Aucun document nouveau : les énoncés utilisés étaient déjà dans le RAG.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/reperes-motifs.ts` | Repères par motif, force publiée recopiée telle quelle : **endométriose** (ESHRE 2022 : signes d'appel, imagerie même si examen normal, pas de biomarqueur, cœlioscopie si imagerie négative ; HAS-CNGOF 2025 : échographie endovaginale en première intention, IRM en seconde intention et en préopératoire) ; **prolapsus et incontinence** (NICE NG123 : bandelette, résidu post-mictionnel, pas d'imagerie de routine, rééducation 3 mois ou 16 semaines, POP-Q à l'examen, pessaire, critères d'avis spécialisé) ; **sein** (ACR, mastodynie : pas d'imagerie si douleur diffuse ou cyclique ; douleur focale non cyclique : échographie avant 30 ans, mammographie ou tomosynthèse et échographie à partir de 30 ans) ; **infections** (CDC 2021 : abstinence, partenaires des 60 jours, pas de test de guérison hors grossesse ; CNGOF-SPILF 2018 : traitement des partenaires, imagerie si pas de réponse à 72 h, dépistage avant DIU) ; **suspicion de cancer** (RCOG GTG 34, ESGO : concertation pluridisciplinaire) |
| `src/components/dossier/gyn-reperes-motif-card.tsx`, `anamnese-gyn.tsx` | Carte sous le motif en cours (sous-onglet « 💬 Motif ») ; élément du dossier concordant en gras (âge pour le sein, dysménorrhée pour l'endométriose) ; mention des sources absentes |
| `src/lib/dossier/examens.ts` | Mesure datée « Résidu post-mictionnel » (mL), sans seuil (NICE n'en donne pas dans ces énoncés) |
| `tests/workflow-reperes-motifs.test.mjs` | Chaque repère existe dans le RAG avec sa force exacte (ou « Non gradé dans la source ») ; énoncés clés confrontés ; contexte du dossier |

**Sources absentes, rien n'est affiché à leur place** : BI-RADS (ACR), #Enzian (reporté), stades POP-Q (Bump 1996),
PFDI-20, test à la toux. Les énoncés CDC 2021 du RAG ne portent pas de force : affichés « Non gradé dans la source ».

### Vérifié (incrément 6)

- 296 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (dossiers fictifs ; session de démonstration locale, contrôle d'accès restauré ensuite) : prolapsus, 5 thèmes
  NICE, mention des sources absentes, résidu daté 120 mL ; sein à 35 ans : tranche 30-39 ans mise en avant, mention BI-RADS
  absente ; aucune erreur de console hors 503 attendus.
- Non vérifié : base MongoDB réelle, mobile, mode sombre ; motifs endométriose, infections et cancer vérifiés par les tests
  seulement.

## Incrément 7 (30/11/2026) : écran « À traiter » (boucles ouvertes)

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/a-traiter.ts` | Boucles ouvertes à la date du jour, toutes patientes : biologie de grossesse en retard (terme recalculé au jour depuis l'origine retenue, règles HAS 2016 / ANAES 2001 / CNGOF-SFD 2010 déjà en place ; grossesse clôturée ou accouchement validé exclus) ; dépistage du col en retard (même règle que la carte du col, CNGOF 2025 ou HAS 2019) ; examen daté passé sans aucune valeur, conclusion, document ni cliché ; rappel manuel non fait et dépassé. Signal « Aucun contact depuis l'échéance » : ni consultation ni examen daté après la date due (aucun délai arbitraire). RDV à venir au même nom affiché pour information (l'agenda ne relie les RDV que par le nom) |
| `src/lib/workflow/col.ts` | `echeanceCol` : règle « le dernier examen fait foi » partagée par la carte du col et l'écran |
| `src/components/a-traiter/a-traiter-client.tsx`, `src/app/(app)/a-traiter/page.tsx` | Écran trié par urgence puis par retard, filtres par type avec effectifs, source et identifiant RAG sur chaque ligne, clic sur la patiente : ouverture du dossier |
| `app-chrome.tsx`, `command-palette.tsx` | Entrée « À traiter » dans la navigation et la palette (non proposée au rôle secrétaire) |
| `src/middleware.ts` | `/a-traiter` ajouté au `matcher` : sans cela, la restriction du rôle secrétaire ne s'appliquait pas à cette page (le contrôle de session du layout, lui, s'appliquait) |
| `tests/workflow-a-traiter.test.mjs` | Biologie en retard et clôture ; col CNGOF et HAS ; examen sans résultat ; absence de contact ; tri, rappels, RDV |

**Choix à valider** :
- Niveau d'urgence (classement d'organisation, pas un seuil clinique) : examen obligatoire de grossesse en retard et étape
  CNGOF du col (cytologie anormale) = haute ; examen de grossesse « à proposer » et examen sans résultat = moyenne ;
  dépistage de routine du col (HAS) = basse ; rappel manuel = son urgence saisie.
- « Examen prescrit sans résultat » : l'ordonnance ne contient que des médicaments ; l'écran repère donc un examen daté
  resté vide. Une vraie prescription d'examens serait une évolution de données (proposée, non faite).
- Une grossesse sans aucune biologie produit une ligne par examen (10 dans le test navigateur) ; un regroupement par
  patiente est possible si vous le préférez.

### Vérifié (incrément 7)

- 302 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (dossiers fictifs ; session de démonstration locale, contrôle d'accès restauré ensuite) : 12 boucles (10
  biologies de grossesse, 1 col HAS en retard de 547 jours, 1 écho sans résultat), tri haute → basse, filtres, mention
  « Aucun contact depuis l'échéance », clic sur la patiente → dossier ouvert.
- Non vérifié : rappels manuels dans le navigateur (testés unitairement), base MongoDB réelle, mobile, mode sombre.

## Rapport de fin de phase 2 (30/11/2026)

**Livré** (haouaweb, branche `refonte/workflow-episodes`, commits locaux non poussés depuis `1b633d3`) :
1. Un épisode gynécologique par motif (12 motifs, ouverture et clôture tracées) — `8337060`.
2. O-RADS US sourcé ; ADNEX remplacé par le renvoi au calculateur IOTA ; ROMA selon la technique de dosage — `8075d37`,
   `f3c400e`, `58b02d5`.
3. Dépistage du col : 17 arbres CNGOF 2025 et échéance de routine HAS 2019 — `8cf8b99`, `b8fea63`.
4. Saignements : PALM-COEIN, types FIGO des myomes, hystéroscopie et biopsie datées, repères NICE NG88 ; marqueurs
   germinaux (RCOG GTG 62) — `43edb00`.
5. Recevabilité contraceptive (OMS MEC 2025, 129 situations × 7 méthodes) et repères ménopause (IMS 2025) — `d847829`.
6. Repères par motif : endométriose, prolapsus et incontinence, sein, infections, suspicion de cancer ; résidu
   post-mictionnel daté — `515d4aa`.
7. Écran « À traiter » — ce commit.

**RAG** (sans dépôt distant) : O-RADS 2020, HAS 2019 col, FIGO 2018, OMS MEC 2025 ajoutés — `1062011`, `cb5db98`,
`1112ea9`, `b0f78e0` ; 157 documents, 83 tests, évaluation 237/237. Validation clinique des nouveaux documents : non
encore donnée.

**Aucune donnée supprimée ; évolutions de données additives seulement** : `g_motif_code`, `g_episodes` (incrément 1) ;
nouvelles analyses gardées dans les examens datés (col, myome, hystéroscopie, AFP, LDH, résidu).

**Écarts et sources manquantes signalés, non tranchés** : POP-Q stade 0 approché, seuil PFDI ≥ 150 et tranches rASRM
sans source, attribution O-RADS du calculateur « Masse annexielle » locale et « < 1 % » pour O-RADS 1 non sourcé ;
BI-RADS, #Enzian, Bump 1996, PFDI-20, Moore 2009, ASRM 1997, Higham 1990 (PBAC) absents du RAG.

**Propositions d'évolution de données, en attente de votre accord** : catégories PALM-COEIN retenues par épisode ;
situations MEC cochées ; prescription d'examens structurée (pour une vraie boucle « prescrit sans résultat »).

**Constat** : en développement, le service worker sert l'ancien JavaScript (sans effet en production, fichiers hachés).

**Validation** : phase 2 validée par le médecin le 30/11/2026 (« Oui, pousse et valide ») ; branche poussée jusqu'à `93ecb19`.

## Après validation (30/11/2026) : évolutions de données approuvées et validation clinique

**Validation clinique** des 4 documents du lot gynécologie (O-RADS 2020, HAS 2019 col, FIGO 2018, OMS MEC 2025) donnée
par le médecin le 30/11/2026 et consignée dans `clinical_review.json` (commit RAG `3b11e2c`) ; bundle réexporté.

**Évolutions de données approuvées le 30/11/2026, toutes additives (rien n'est supprimé ni renommé)** :

| Champ | Rôle |
|---|---|
| `EpisodeGynMotif.palmCoein?: string[]` | Catégories PALM-COEIN retenues par le médecin sur l'épisode « saignements » ouvert (P, A, LSM, LO, M, C, O, E, I, N) ; cases à cocher dans le sous-onglet Saignements, catégories suggérées par les examens signalées ; recopiées dans les données de l'épisode dérivé (`g_palm_coein`) |
| `g_mec?: { situations, ecartees, le }` | Situations OMS MEC 2025 retenues et suggestions écartées, conservées d'une consultation à l'autre (avant : à l'écran seulement) |
| `examensPrescrits?: ExamenPrescrit[]` | Examen prescrit (biologie ou imagerie, bilan, date de prescription, date de résultat attendue facultative, annulation datée sans effacement). Fermé automatiquement par un examen daté du même bilan, avec un résultat, à partir de la date de prescription. Bloc « Prescrire » sur chaque carte d'examens ; type « Examen prescrit sans résultat » dans « À traiter » après la date attendue (aucun délai imposé par l'application) |

Fichiers : `src/types/domain.ts`, `src/lib/workflow/saignements.ts`, `contraception.ts`, `prescriptions.ts`, `a-traiter.ts`,
`derive-core.ts` (`examensPrescrits` traité comme `examens`), `gyn-sua-card.tsx`, `gyn-contraception-card.tsx`,
`exam-prescriptions.tsx`, `exams-card.tsx`, `tests/workflow-donnees-phase2.test.mjs`.

### Vérifié

- 305 tests, types, lint, build de production (3 avertissements antérieurs) ; RAG : 83 tests (une erreur passagère au
  premier passage, non reproduite), évaluation 237/237.
- Navigateur (dossiers fictifs ; session de démonstration locale, contrôle d'accès restauré ensuite) : catégories P et O
  cochées et enregistrées sur l'épisode ; situation MEC cochée et suggestion écartée enregistrées (COC passe à 4) ;
  prescription créée par le formulaire, « En attente » ; prescription dépassée affichée dans « À traiter » (5 j de retard).
- Non vérifié : base MongoDB réelle, mobile, mode sombre.
