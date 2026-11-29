# Refonte du workflow, phase 1B : obstétrique (en cours)

Branche `refonte/workflow-episodes`. Phase 1A commitée (`df2a62e`).

## Incrément 1 (29/11/2026) : terme tracé et consultation prénatale

### Fait

| Fichier | Rôle |
|---|---|
| `src/components/dossier/obst-terme-card.tsx` | Carte « Terme de la grossesse » (sous-onglet Grossesse) : DDR et sa certitude, conception (transfert et âge de l'embryon, ou ponction), datation par écho (LCC + terme échographique saisi), tableau des bases avec terme du jour et début, écart DDR / LCC affiché, choix de la base retenue avec **motif obligatoire**, historique |
| `src/lib/workflow/terme-dossier.ts` | Pont terme tracé ↔ champs historiques : `o_ddr` reçoit la date d'origine **retenue** (la DDR réelle reste dans le terme tracé), `o_terme` et `o_dpa` sont recalculés. Reprend la DDR d'un dossier existant |
| `src/stores/hawae-store.ts` | À l'ouverture d'un dossier, le terme et les champs qui en dépendent sont recalculés pour le jour : le terme ne vieillit plus (Assist, bandeau, documents, Hawae lisent `o_terme`) |
| `src/components/dossier/obst-consultation-card.tsx`, `src/lib/workflow/consultation-obst.ts` | Sous-onglet « Consultation » (ex-Surveillance) : **aucune pastille préremplie** (avant : BCF « positif » et MAF « bien perçus » s'affichaient sans saisie), bouton « Examen normal » (constatations seulement, jamais TA, poids, HU ni bandelette), contrôle de la TA et des mesures avec correction en un tap (« 13/8 » → « 130/80 »), « Non fait » explicite pour TA, poids, HU, bandelette |
| `src/lib/workflow/champs.ts` | Registre aligné sur les vraies valeurs (BCF et MAF qualitatifs, bandelette, contractions, œdèmes, deux signes de miniPIERS) |
| `src/lib/workflow/derive.ts`, `src/lib/db/workflow-repository.ts` | Double écriture : le terme tracé du dossier fait foi ; « non fait » arrive dans l'épisode comme état explicite |
| `src/lib/dossier/examens.ts` | Écho de datation : champ « Terme échographique (SA + j) » (saisi, aucune formule codée) |
| `src/types/domain.ts` | Champs additifs `o_terme_obst` et `etatsChamps` |
| `tests/workflow-obst.test.mjs` | 9 tests |

### Vérifié

- 230 tests, contrôle des types, lint, build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : ancien dossier avec
  `o_terme` figé à « 20 SA » → bandeau à jour ; certitude de la DDR ; datation écho (écart +4 j affiché) ; changement de
  base bloqué sans motif puis appliqué (terme, DPA et bandeau suivent) ; historique ; consultation (aucune valeur par
  défaut, examen normal, correction de la TA, non fait) ; mobile sans débordement.
- Non vérifié : base MongoDB réelle (double écriture testée sur base simulée), dark mode.

### Choix à valider

- `o_ddr` contient désormais la date d'origine **retenue** (équivalent DDR) pour que tous les calculs existants suivent
  une redatation. La DDR réelle est conservée dans le terme tracé et affichée dans la carte.

## Reste à faire dans la phase 1B

1. Premier entretien structuré (§ 6.2) : ATCD obstétricaux à risque, signes, dépistage des violences, facteurs
   aspirine.
2. Biologie par trimestre (§ 6.4) : rappels selon le terme, anti-D, streptocoque B ; VHC.
3. Écho T1 datée (§ 6.5) : chorionicité, FC, régurgitation tricuspide, anomalies précoces ; risque combiné.
4. Module accreta (§ 6.8).
5. Stratification sourcée (§ 6.9) : sources de miniPIERS, FMF, RCIU, thrombose, prématurité, HPP vérifiées dans le RAG ;
   la porte « pas de source, pas d'affichage » appliquée score par score. **Plusieurs de ces sources ne sont pas dans le
   RAG** (voir l'audit) : décision attendue score par score.
6. Accouchement (§ 6.10) et post-partum (§ 6.11), clôture de l'épisode et bascule vers la gynécologie.
7. `contexte_clinique` transmis à Hawae.

Toujours en attente : règle de redatation par la LCC (le terme ne se redate jamais seul), texte du consentement.

## Incrément 2 (29/11/2026) : sources des scores

### Fait

- `src/lib/workflow/sources.ts` : état de source de chaque score d'Assist, établi par recherche dans le RAG.
- `src/components/assist/assist-panel.tsx` : sous chaque score et chaque alerte, la source vérifiée (société, année,
  section, niveau de preuve), l'écart avec la source, ou « source non vérifiée dans le RAG ». **Rien n'est masqué** tant
  que la décision n'est pas prise.
- `tests/workflow-sources.test.mjs` : chaque score émis par Assist doit avoir un état de source documenté.
- Vérifié dans le navigateur (session de démonstration locale, contrôle d'accès restauré ensuite).

### État des scores obstétricaux et transversaux

| Score | État | Constat |
|---|---|---|
| Diabète gestationnel (`GDM_IADPSG`) | Source vérifiée | OMS 2013, recommandations 2 et 3 ; facteurs de risque de dépistage non sourcés ; diabète avéré à 2 h non distingué |
| Col court (`Preterm_CL_Risk`) | **Écart** | NICE NG25 2022 : ≤ 25 mm entre 16+0 et 24+0 SA ; le score : < 25 mm, 16-28 SA, seuils 15 et 35 mm et dose de progestérone non sourcés |
| miniPIERS | Hors RAG | Payne et al., PLOS Medicine 2014 (étude), absente du RAG |
| FMF trisomie 21 et prééclampsie | Hors RAG | Aucun calcul local : renvoi au calculateur FMF |
| Rapport cérébro-placentaire (`CPR`) | Aucune | Centiles codés sans source (l'ISUOG Doppler 2021 du RAG ne décrit que la technique) |
| Stades RCIU (`FGR_Staging`) | Aucune | FIGO 2021 absent du RAG ; NICE NG229 et ISUOG 2025 : PFE < 3e et < 10e percentile |
| Thrombose (`VTE_RCOG`) | Aucune | RCOG GTG 37a absent du RAG |
| IMC (`BMI_Classification`) | Aucune | Classes non sourcées dans le RAG |

### Décision attendue

Pour chaque score sans source : ajouter le document au RAG (dépôt `hawaemd_rag`), valider une exception écrite, ou
masquer le score jusqu'à ce qu'une source existe. Pour le col court : aligner le score sur NICE NG25 ou fournir la
source des autres seuils.

## Incrément 2 bis (29/11/2026) : sources ajoutées au RAG

Décision du médecin : « Ajouter les sources ». Téléchargements autorisés, licences RCOG et OMS déclarées détenues.

### Ajouté au RAG (`hawaemd_rag`, branche `feat/kb-sources-scores-obstetrique`, non commitée)

| Document | Contenu extrait | Vérification |
|---|---|---|
| RCOG GTG 37a (2015, fichier amendé 2023) | 79 recommandations, 28 chunks | Lecture géométrique + pdftotext, témoin négatif |
| Position statement RCOG GTG 37a (2026) | Annexe I amendée (28 facteurs, seuils), doses d'HBPM, IMC ≥ 50, hyperemesis | Scores lus sur la ligne de chaque intitulé |
| FIGO 2021, RCIU | Encadré 1 (définitions), tableau 1 | Texte intégral XML |
| Payne 2014, miniPIERS | Équation et seuil ≥ 25 % | Texte intégral XML |
| OMS TRS 894 (2000) | Tableau 2.1, classes d'IMC | Rendu de la page (OCR non fiable) |

RAG : 83 tests, évaluation clinique 237/237. Bundle réexporté (149 documents).

### État des scores après ajout

| Score | État | Constat |
|---|---|---|
| miniPIERS | **Source vérifiée** | Coefficients et seuil identiques (test automatique code ↔ RAG) |
| Thrombose (`VTE_RCOG`) | **Source vérifiée** (aligné, voir incrément 3) | Annexe I amendée appliquée |
| IMC (`BMI_Classification`) | **Écart** | Bornes conformes ; niveau de risque du surpoids et conduites non sourcés |
| Stades RCIU (`FGR_Staging`) | Aucune | FIGO 2021 ne définit pas de stades I à IV |
| Rapport cérébro-placentaire (`CPR`) | Aucune | En attente du PDF Ciobanu 2019 |

Aucun seuil ni aucune cotation n'a été modifié à ce stade (le score de thrombose a été aligné ensuite, sur décision du médecin).

## Incrément 3 (29/11/2026) : score de thrombose aligné sur l'annexe I amendée du RCOG

Décision du médecin : « Oui, aligne-le ».

### Fait

- `src/lib/workflow/cotation-vte.ts` : les 28 facteurs de l'annexe I amendée (points tels qu'imprimés), les seuils
  antenatal (≥ 4 dès le T1, 3 dès 28 SA) et postnatal (≥ 2), les bornes d'IMC, le tableau des doses d'HBPM et les notes
  (facteurs transitoires, IMC ≥ 50, hospitalisation, risque hémorragique). Chaque élément pointe vers son unité du RAG.
- `src/lib/assist/scores-cross.ts` : `scoreVTE` lit cette configuration. Âge > 35, IMC ≥ 50 (4), antécédent familial,
  AMP (FIV / ICSI) ajoutés ; infection, immobilisation et chirurgie à 4 ; anticorps antiphospholipides sans MTEV cotés
  en thrombophilie à bas risque (GTG 37a 2015, R052) ; HTA chronique, néphropathie, antécédent de césarienne et
  antécédent de SHO retirés (hors annexe) ; « bas de contention » retiré (non sourcé) ; dose d'HBPM selon le poids.
- Profil Assist : `family_vte` lu depuis `fam_thrombose` (anamnèse commune, champ existant). Aucun champ de dossier ajouté.
- `VTE_RCOG` n'est plus marqué « heuristique » ; il passe la porte « pas de source, pas d'affichage ».
- `tests/workflow-vte.test.mjs` : chaque facteur confronté au libellé et au score imprimés dans le RAG, seuils, doses,
  cotation, données manquantes.

### Vérifié

239 tests, contrôle des types, lint, build de production. Non vérifié dans le navigateur.

### Points à trancher par le médecin

1. **Antécédent de MTEV** : coté 4. Le dossier ne distingue pas l'épisode unique provoqué par une chirurgie majeure (3).
2. **Lupus** : coté 3 (comorbidité) ; la source vise un lupus **actif**, non précisé dans le dossier.
3. **Antécédent familial** : le champ « Thrombose » de l'anamnèse commune ne précise ni le degré de parenté ni le
   caractère non provoqué ou lié aux estrogènes.
4. **AMP** : seules FIV / ICSI sont cotées ; IAC / IAD et clomifène ne le sont pas (« assisted reproduction » à
   préciser).
5. **Facteurs non recueillis** (score minimal affiché) : varices importantes, prééclampsie de la grossesse en cours,
   hyperemesis, SHO actuel, autres comorbidités ; facteurs de l'accouchement pour le score postnatal. Proposition de
   champs additifs (à valider, rien n'est créé) : `o_vte_atcd_type` (provoquée par chirurgie / autre),
   `o_vte_varices`, `o_hyperemese`, `o_sho_actuel`, `o_vte_comorbidites` (liste), et les facteurs de l'accouchement dans
   le module accouchement (§ 6.10).

## Incrément 4 (29/11/2026) : facteurs thromboemboliques recueillis dans le dossier

Décision du médecin : « Oui, ajoute-les » (champs additifs, aucune donnée existante modifiée).

### Champs ajoutés (`src/types/domain.ts`)

| Champ | Où | Valeurs | Cotation |
|---|---|---|---|
| `o_vte_atcd_type` | Anamnèse commune, après « Thrombose » | `chirurgie` (épisode unique après chirurgie majeure) / `autre` | 3 au lieu de 4 si `chirurgie` |
| `o_vte_varices` | Anamnèse commune | oui / non | 1 |
| `o_vte_comorbidites` | Anamnèse commune | oui / non (liste de l'annexe dans le libellé, dont le lupus actif) | 3 |
| `o_hyperemese` | Grossesse → carte « Risque thromboembolique » | oui / non | 3 |
| `o_sho_actuel` | Grossesse → même carte | oui / non | 4 |

La même carte donne enfin une saisie aux trois facteurs transitoires qui existaient sans écran : infection systémique
(`o_vte_inf`), immobilisation (`o_vte_immob`), chirurgie pendant la grossesse (`o_vte_chir`).

Écart avec la proposition : `o_vte_comorbidites` est un oui / non et non une liste ; l'annexe cote la comorbidité une
seule fois (3 points), quelle qu'elle soit.

### Comportement

- La comorbidité saisie fait foi ; si elle n'est pas renseignée, un lupus connu est coté avec une réserve (lupus actif).
- Antécédent de MTEV sans circonstances renseignées : coté 4, circonstances demandées dans les données manquantes.
- Les huit champs sont inscrits au registre (`champs.ts`, pathologie OB-26, score `VTE_RCOG`) : les trois préexistants
  vont dans le socle de la patiente, les cinq de la grossesse dans l'épisode (double écriture).
- Reste non recueilli : prééclampsie de la grossesse en cours (non proposée) ; facteurs de l'accouchement (score
  postnatal, module accouchement).

### Vérifié

- 240 tests, contrôle des types, lint (3 avertissements antérieurs, hors fichiers modifiés), build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré et configuration de
  démonstration supprimée ensuite) : champs de l'anamnèse commune et carte de la grossesse affichés ; dossier fictif
  (38 ans, IMC 30,1, MTEV unique après chirurgie, varices, hyperemesis) → score 9 (3 + 1 + 1 + 1 + 3), thromboprophylaxie
  dès le T1, énoxaparine 40 mg/j pour 82 kg, source RCOG affichée.
- Non vérifié : base MongoDB réelle, mode sombre, mobile.
