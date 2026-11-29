# Refonte du workflow, phase 1B : obstétrique (validée le 29/11/2026)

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

## Incrément 5 (29/11/2026) : premier entretien structuré (§ 6.2)

Schéma validé par le médecin (« Oui, schéma validé »), référentiel ESC 2025 retenu pour l'aspirine.

### Sources trouvées dans le RAG

| Thème | Source | Unité |
|---|---|---|
| Contenu de l'entretien de début de grossesse | NICE NG201 (2021) | 1.2.1, 1.3.9, 1.3.10 |
| Violences conjugales | NICE NG201 1.2.5 ; OMS ANC 2016 B.1.3 | |
| Alcool et toxiques | OMS ANC 2016 B.1.6 ; NICE NG201 1.3.10 | |
| Facteurs de risque de prééclampsie | ESC 2025, tableau 15 | `ESC-CVD-PREG-2025-T15` |
| Règle de l'aspirine | ESC 2025 : 75-150 mg/j de 12 à 36-37 SA si ≥ 1 facteur élevé ou ≥ 2 modérés | `ESC-CVD-PREG-2025-RT13-03` |

### Champs proposés (tous additifs)

**Anamnèse commune** (reprise à chaque grossesse)

| Champ | Section | Valeurs |
|---|---|---|
| `o_atcd_hta_gross` | Histoire obstétricale | HTA gravidique antérieure : non / oui (la prééclampsie existe déjà : `o_atcd_pe`) |
| `o_atcd_rciu`, `o_atcd_mfiu`, `o_atcd_hpp`, `o_atcd_dg` | Histoire obstétricale | non / oui |
| `o_date_dernier_acc` | Histoire obstétricale | date du dernier accouchement (intervalle > 10 ans ; intervalle depuis la césarienne) |
| `fam_pe` | Antécédents familiaux | prééclampsie chez la mère ou une sœur : non / oui |
| `alcool` | Antécédents médicaux et mode de vie | non / occasionnel / régulier |

**Grossesse en cours** (nouvelle carte « Premier entretien », sous-onglet Grossesse)

| Champ | Valeurs |
|---|---|
| `o_desir` | désirée / non désirée / ambivalente |
| `o_planifiee` | oui / non |
| `o_signes_sympa` | absents / modérés / importants |
| `o_saignements_debut`, `o_douleurs_debut`, `o_sympt_urinaires` | non / oui |
| `o_vaccins` | texte (vaccinations faites ou proposées) |
| `o_soutien_social` | entourée / isolée / précarité |
| `o_violences` | question non posée / non / oui / refus de répondre |

`o_violences` : jamais affiché dans le bandeau, le résumé imprimable ni le contexte envoyé à l'IA (donnée sensible).

### Facteurs de l'aspirine (calculés, pas saisis)

Configuration sourcée `workflow/facteurs-aspirine.ts` (ESC 2025, tableau 15), alimentée par les champs existants et
proposés :

- élevés : HTA gravidique ou prééclampsie antérieure, HTA chronique, maladie rénale chronique (non recueillie :
  champ à ajouter ?), diabète de type 1 ou 2, lupus ou SAPL, AMP pour cette grossesse ;
- modérés : nulliparité, âge ≥ 40 ans, intervalle > 10 ans, IMC ≥ 35 en début de grossesse, antécédent familial de
  prééclampsie, grossesse multiple.

Affichage : « Aspirine indiquée selon l'ESC 2025 » avec les facteurs retenus, ou les facteurs manquants.

### Divergences à trancher

1. **Référentiel** : ESC 2025 (tableau et règle dans le RAG). L'ACOG (OCC 11, 2022) compte l'âge ≥ 35 ans comme facteur
   modéré ; l'OMS 2011 recommande 75 mg chez la femme « à haut risque » sans liste. NICE NG133, auquel renvoie
   NG201, n'est pas dans le RAG.
2. **AMP** : facteur élevé pour l'ESC 2025, pas pour d'autres référentiels.
3. **Maladie rénale chronique** : non recueillie dans le dossier.

### Fait (incrément 5)

| Fichier | Rôle |
|---|---|
| `src/types/domain.ts` | 17 champs additifs (voir le tableau du schéma) |
| `src/lib/dossier/socle.ts` | Anamnèse commune : HTA gravidique, RCIU, MFIU, HPP, diabète gestationnel, date du dernier accouchement, prééclampsie familiale, alcool |
| `src/components/dossier/anamnese-obst.tsx` | Carte « Premier entretien » (sous-onglet Grossesse) ; question des violences isolée et signalée confidentielle |
| `src/lib/workflow/facteurs-aspirine.ts` | 12 facteurs de l'ESC 2025 (6 élevés, 6 modérés), seuils et règle, sourcés |
| `src/lib/assist/scores-obst.ts` | Score `Aspirin_PE_ESC` : indication si ≥ 1 facteur élevé ou ≥ 2 modérés ; « à débuter à 12 SA » avant 12 SA ; non calculé à partir de 37 SA |
| `src/lib/assist/profile.ts` | Antécédent hypertensif (prééclampsie ou HTA gravidique), IMC de début de grossesse, intervalle depuis le dernier accouchement |
| `src/lib/ia/clinical-revision.ts`, `src/lib/training/pii-fields.ts` | `o_violences` exclu du contexte et du cache de l'IA et du jeu d'entraînement |
| `src/lib/ia/build-dossier-context.ts` | Nouveaux antécédents et réponses de l'entretien transmis à Hawae (sauf les violences) |
| `src/lib/workflow/champs.ts` | 17 champs inscrits au registre (8 au socle, 9 à l'épisode) |
| `tests/workflow-aspirine.test.mjs` | Facteurs et règle confrontés au RAG, seuils, profil, confidentialité des violences |

### Vérifié (incrément 5)

- 245 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : carte « Premier
  entretien » ; patiente nullipare, IMC 36, 11 SA + 3 j → « Aspirine indiquée selon l'ESC 2025 », 2 facteurs modérés,
  « 75-150 mg/j à débuter à 12 SA », source ESC affichée.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

### Reste ouvert

- Maladie rénale chronique : facteur élevé non recueilli (le score le signale).
- AMP : seules FIV / ICSI sont comptées (comme pour la thrombose).

## Incrément 6 (29/11/2026) : biologie par trimestre (§ 6.4)

### Existant

- Bilans datés : « prénatal T1 » (groupe, RAI, toxo, rubéole, AgHBs, VIH, syphilis, Hb, plaquettes, glycémie, ECBU),
  HGPO, « T2-T3 » (Hb, plaquettes, RAI, toxo, strepto B), prééclampsie. **VHC absent** ; ferritine et TSH existent
  mais hors des bilans de grossesse.
- Calendrier (`lib/obst/obst-calendar-config.ts`, repris de la v50) : examens et vaccins par terme, **sans aucune
  source** ; il contient des affirmations à vérifier (« HGPO obligatoire si IMC > 25, ATCD, âge > 35 », « prélèvement
  SGB obligatoire », « immunoglobulines anti-D 300 µg si Rh− » à 26-28 SA, CMV au 1er trimestre).

### Confrontation au RAG

| Examen | Cahier des charges | RAG |
|---|---|---|
| Strepto B | PV à 35-37 SA | NICE NG201 / NG235 : pas de dépistage systématique (conduite si portage connu) ; CDC : pas d'unité de dépistage universel dans le RAG |
| Toxoplasmose | sérologie T1, puis si non immunisée | ACOG PB 151 (niveau B) : dépistage systématique **non recommandé** ; NICE NG201 : idem (information) |
| Anti-D | « selon protocole du RAG » | NICE NG201 1.2.16 : prophylaxie à 28 SA (Rh−, non immunisée) ; NICE NG201 1.4.16 : saignement après 13 SA ; OMS ANC 2016 C.3 : prophylaxie systématique **seulement en recherche** |
| VHC | ± au T1 | CDC 2021 : dépistage à chaque grossesse |
| NFS, groupe, RAI à 28 SA | T3 | NICE NG201 1.2.16 |
| ECBU | T1 | OMS ANC 2016 B.1.2 : uroculture pour la bactériurie asymptomatique |
| TSH | si facteurs de risque | ATA 2026 (44 unités) |
| HGPO 24-28 SA | oui | OMS 2013 (seuils déjà sourcés) ; facteurs de risque de dépistage non sourcés |

La pratique française (toxoplasmose mensuelle, dépistage universel du strepto B, calendrier réglementaire HAS) n'a
**aucune source dans le RAG** : HAS « Suivi et orientation des femmes enceintes » (2016) et recommandations CNGOF
correspondantes absentes.

### Ce qui peut se faire sans trancher

1. Ajouter l'analyse **VHC** au bilan du 1er trimestre, la **ferritine** et la **TSH** aux bilans de grossesse
   (valeurs stockées dans les examens datés : aucun nouveau champ de dossier).
2. Carte « Biologie attendue » pilotée par le terme : chaque examen du calendrier → fait (date) / à prévoir / en retard,
   avec sa source ; un examen sans source s'affiche « convention locale, non sourcée ».
3. Calendrier : chaque ligne reçoit sa source ou la mention « non sourcée » ; les affirmations contredites par le RAG
   sont signalées, pas supprimées.

### Décision attendue

Référentiel du calendrier biologique : ajouter les sources françaises au RAG (HAS 2016 et CNGOF, téléchargements à
autoriser), suivre NICE NG201, ou garder le calendrier actuel en « convention locale » affichée comme telle.

### Décision et réalisation (incrément 6)

Décision du médecin : « Ajouter HAS et CNGOF ». Téléchargements autorisés, licences déclarées détenues.

**RAG** (`hawaemd_rag`, lot `_bio_grossesse_batch`, script `build_bio_grossesse_batch.py`) : HAS 2016 (encadrés 4, 6, 8,
10 ; 17 énoncés), ANAES 2001 streptocoque B (2), CNGOF-SFD 2010 diabète gestationnel (7), CNGOF 2024 anti-RH1 au
1er trimestre (3). Tout VERIFIED ; encadré 8 lu sur le rendu de la page (le texte linéaire décale les croix) ; « ≥ » de la
police Symbol vérifié sur le rendu. RAG : 83 tests, évaluation 237/237 ; base de 153 documents.

**haouaweb**

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/calendrier-bio.ts` | 26 examens attendus (fenêtre en SA, condition, niveau obligatoire / à proposer / éventuel, unité du RAG) ; état de chaque examen : fait, à faire, en retard, à vérifier, éventuel non fait, à venir, non concerné |
| `src/components/dossier/obst-biologie-card.tsx` | Carte « Biologie attendue » (sous-onglet Consultation) |
| `src/lib/dossier/examens.ts` | Analyse VHC (gardée dans l'examen daté seulement, `examOnly`) ; VHC et TSH au bilan du 1er trimestre ; ferritine, rubéole et groupe au bilan des 2e-3e trimestres |
| `src/components/dossier/obst-calendrier-panel.tsx` | Mention : calendrier hérité non sourcé, renvoi vers la carte sourcée |
| `src/lib/workflow/sources.ts` | Diabète gestationnel : écart signalé avec les facteurs du CNGOF-SFD 2010 |
| `tests/workflow-calendrier-bio.test.mjs` | Chaque examen confronté à son unité du RAG ; fenêtres ; états |

### Vérifié (incrément 6)

- 249 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif O−, toxoplasmose non immune, 26 SA, bilan du 1er trimestre daté ; session de démonstration
  locale, contrôle d'accès restauré ensuite) : toxoplasmose des 4e et 5e mois en retard, hémogramme et RAI du 6e mois à
  faire, anti-D à vérifier, bilan du 1er trimestre fait avec sa date.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

### Constats à trancher

1. **Diabète gestationnel** : le score `GDM_IADPSG` propose l'HGPO sur IMC ≥ 30 et ATCD de césarienne ; le CNGOF-SFD 2010
   (grade A) retient âge ≥ 35 ans, IMC ≥ 25, diabète d'un apparenté au 1er degré, ATCD de DG ou d'enfant macrosome. La
   carte « Biologie attendue » suit le CNGOF ; le score n'est pas modifié.
2. **Strepto B** : 35-38 SA (HAS 2016, retenu) contre 34-38 SA (ANAES 2001).
3. **Anti-D à 28 SA** : sourcée par NICE NG201 seulement ; RPC CNGOF 2005 et 2017 à télécharger si besoin.
4. **Calendrier hérité** (`obst-calendar-config.ts`) : NFS et ECBU systématiques au 1er trimestre (HAS : éventuels),
   CMV et TSH (absents de HAS 2016), « SGB obligatoire » (HAS : à proposer). Non modifié, signalé.
5. **Toxoplasmose** : synthèse HAS 2009 attendue dans `data/clinical_kb/a_deposer/`.
6. Le terme affiché par la carte « Consultation prénatale » vient du terme tracé ; un dossier sans terme tracé affiche
   « Terme non renseigné » alors que le bandeau calcule le terme depuis la DDR (comportement antérieur, à harmoniser).

## Incrément 7 (29/11/2026) : échographie du 1er trimestre datée (§ 6.5)

Aucun nouveau champ de dossier : les mesures de l'écho datée alimentent les champs déjà lus par les calculs FMF.

| Fichier | Rôle |
|---|---|
| `src/lib/dossier/examens.ts` | Type d'écho « Échographie du 1er trimestre (11-13 SA + 6 j) » : localisation, nombre d'embryons, chorionicité / amnionicité, activité cardiaque et FC, LCC (`o_lcc`), terme écho, clarté nucale (`o_nt`), os nasal (`o_os_nasal`), ductus venosus (`o_dv_flux`), régurgitation tricuspide, crâne, paroi, membres (normal / anormal / **non vu**), IP des artères utérines (`o_uta_ip_g/d`), col (`o_col`), placenta, annexes |
| `src/components/dossier/anamnese-obst.tsx` | Écho T1 datée en tête du sous-onglet « T1 / FMF », au-dessus du calcul FMF |
| `src/lib/workflow/calendrier-bio.ts`, carte « Biologie et échographies attendues » | Les 3 échographies de la HAS 2016 : T1 11-13 SA + 6 j (encadré 4), T2 20-25 SA (encadré 8, date du module Morpho T2), T3 30-35 SA (encadré 8) |
| `tests/examens.test.mjs`, `tests/workflow-calendrier-bio.test.mjs` | Projection des mesures T1 vers les champs FMF ; « non vu » jamais compté normal ; échographies attendues |

Contenu conforme à l'ISUOG 2023 (11-14 SA, points de bonne pratique : chorionicité, viabilité et FC, anatomie, placenta,
artères utérines), présent dans le RAG. Aucun seuil ajouté (pas d'alerte sur la CN ni la FC).

### Vérifié (incrément 7)

- 251 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif à 12 SA + 3 j, session de démonstration locale, contrôle d'accès restauré ensuite) : formulaire
  de l'écho T1 complet, terme calculé, enregistrement daté ; la CN saisie (1,9 mm) apparaît dans le champ du calcul FMF.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

### Reste de la phase 1B

Module accreta (§ 6.8), accouchement (§ 6.10), post-partum et clôture de l'épisode (§ 6.11), `contexte_clinique` transmis
à Hawae. Toujours en attente : règle de redatation par la LCC, texte du consentement.

## Incrément 8 (29/11/2026) : module placenta accreta (§ 6.8)

### Existant

Aucun module : « praevia » existe dans la Morpho T2 (`t2_placenta_loc`) et l'accreta n'est cité que dans le texte du
score HPP. Nombre de césariennes : `o_ncs` (anamnèse commune).

### Sources dans le RAG

| Règle | Source |
|---|---|
| Praevia ou placenta bas inséré + cicatrice utérine (césarienne ou autre chirurgie) → écho de gris + Doppler couleur vers 28 SA, au plus tard 29 SA (par un senior expert) | NICE NG192 1.2.7 |
| Suspicion d'accreta → centre expert PAS | NICE NG192 1.2.8 ; ISUOG T3 2024 R07 (praevia + cicatrice = PAS potentiel quel que soit l'écho) |
| IRM à envisager (placenta postérieur, examen non concluant, forme sévère) | NICE NG192 1.2.9 ; ISUOG R08, R09 |
| Discussion par un senior, césarienne programmée en équipe multidisciplinaire | NICE NG192 1.2.10 à 1.2.12 |

**Absent du RAG** : un score accreta validé et la définition standardisée des signes échographiques (FIGO 2018 et
consensus EW-AIP, Collins 2016). Le document FIGO 2018 est marqué inaccessible (accès payant).

### Proposition

1. **Déclenchement** (calculé) : placenta praevia ou bas inséré (Morpho T2 ou écho T3) **et** cicatrice utérine.
2. **Un champ additif** dans l'anamnèse commune : `o_cicatrice_uterine` (aucune / césarienne / myomectomie / autre
   chirurgie utérine), car `o_ncs` ne couvre pas les myomectomies.
3. **Deux types d'écho datée**, valeurs gardées dans l'examen (aucun champ de dossier) :
   - « Écho ciblée accreta » : localisation placentaire, recouvrement de l'orifice, et pour chaque signe présent /
     absent / non évalué : lacunes, perte du liseré clair, amincissement myométrial, interruption de la paroi vésicale,
     hypervascularisation utéro-vésicale, bombement placentaire, vaisseaux pontants ; conclusion (non suspecté /
     douteux / suspecté) ;
   - « IRM placentaire » : conclusion et profondeur d'invasion (texte).
4. **Carte « Placenta accreta »** (sous-onglet Écho T3), visible seulement si le déclenchement est rempli : conduites
   sourcées NICE / ISUOG (écho ciblée 28-29 SA, centre expert si suspicion, IRM à envisager, discussion senior),
   état de l'écho ciblée (faite / à faire / en retard).
5. **Pas de « score Hawae »** tant qu'aucun score validé n'est dans le RAG (« pas de source, pas d'affichage »).

### Décisions attendues

- Valider le champ `o_cicatrice_uterine` et les deux types d'écho.
- Score accreta : chercher un score publié (par exemple le PAS score de Tovbin 2016 ou le Placenta Accreta Index de
  Rac 2015) et la définition EW-AIP pour l'ajouter au RAG, ou s'en passer.

### Décision et réalisation (incrément 8)

Schéma validé ; score : « Chercher un score publié ».

| Fichier | Rôle |
|---|---|
| `src/types/domain.ts`, `src/lib/dossier/socle.ts` | Champ additif `o_cicatrice_uterine` (anamnèse commune, histoire obstétricale) |
| `src/lib/dossier/examens.ts` | Écho ciblée accreta (placenta, face, 7 signes présent / absent / non évalué, conclusion) et IRM placentaire (conclusion, invasion) : valeurs gardées dans l'examen daté |
| `src/lib/workflow/accreta.ts` | Déclenchement (placenta praevia ou bas inséré **et** cicatrice), fenêtre de l'écho ciblée, conduites sourcées |
| `src/components/dossier/obst-accreta-card.tsx` | Carte « Placenta accreta » en tête du sous-onglet Écho T3, visible seulement si déclenché |
| `tests/workflow-accreta.test.mjs` | Conduites confrontées au RAG, fenêtre, déclenchement, état de l'écho ciblée |

**Correction faite grâce au test** : la fenêtre de l'écho ciblée est **28-29 SA** (NICE NG192 2025 : « around 28 weeks,
but no later than 29 weeks »), et non 28-32 SA comme écrit d'abord dans la proposition.

**Scores publiés** (PubMed) : Placenta Accreta Index (Rac 2015, doi:10.1016/j.ajog.2014.10.022), score de Tovbin 2016
(doi:10.1002/uog.15813), descripteurs EW-AIP (Collins 2016, doi:10.1002/uog.14952), FIGO 2018 (doi:10.1002/ijgo.12408).
**Aucun en accès ouvert** : les pondérations ne sont que dans le texte intégral. PDF à déposer par le médecin dans
`data/clinical_kb/a_deposer/` pour les ajouter au RAG ; pas de score affiché d'ici là.

### Vérifié (incrément 8)

- 255 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif praevia + 1 césarienne à 28 SA, session de démonstration locale, contrôle d'accès restauré
  ensuite) : carte déclenchée, écho ciblée « à faire maintenant », conduites sourcées ; après une écho ciblée concluant
  « suspecté » : écho « faite », renvoi en centre expert (NICE 1.2.8) affiché.
- Non vérifié : base MongoDB réelle, mobile, mode sombre.

## Incrément 9 (29/11/2026) : accouchement (§ 6.10)

### Existant

- Partogramme : module à part (`types/modules.ts`, sessions de points : dilatation, descente, BCF, contractions, LA, TA,
  pouls, température, diurèse, oxytocine, analgésie) avec règles d'alerte (`lib/partogram/rules.ts`).
- Issue de l'accouchement : seulement l'événement « Accouchement » de l'anamnèse commune (date, terme, voie, indication
  de césarienne en texte) ; ni nouveau-né, ni délivrance, ni périnée, ni perte sanguine structurés.

### Confrontation au RAG

| Règle du code | RAG | État |
|---|---|---|
| Phase active à 4 cm, ligne d'alerte 1 cm/h, ligne d'action + 4 h (`partogram/constants.ts`) | OMS 2018 (soins intrapartum) R5 : phase active à partir de **5 cm** ; R7 : seuil de 1 cm/h de la ligne d'alerte **non recommandé** (« inaccurate ») ; NICE NG235 1.8.42 : retard si < 2 cm en 4 h (1re naissance) | **Écart** |
| BCF anormal < 110 ou > 160 bpm | NICE NG229 1.4.4, 1.4.15 | Conforme |
| Stagnation de la dilatation 2 h (orange) et 4 h (rouge) | NICE NG235 1.8.42 (en 4 h) | Écart partiel (2 h non sourcé) |
| Apgar | NICE NG235 1.11.1 : à 1 et 5 min (le cahier des charges ajoute 10 min) | Conforme, 10 min hors source |
| Gaz du sang au cordon | NICE NG192 1.4.42 (césarienne pour suspicion d'atteinte fœtale) | Sourcé |
| Lésions du sphincter anal | RCOG GTG 29 (2015) | Sourcé (classification à extraire) |

### Schéma proposé (additif)

Un objet `o_accouchement` dans le dossier (double écriture vers un événement d'épisode « accouchement ») :

| Bloc | Champs |
|---|---|
| Entrée en travail | date et heure ; mode (spontané / déclenché / césarienne avant travail) ; rupture des membranes (heure, aspect du liquide) ; saignement |
| Travail | lien vers la session de partogramme ; analgésie (aucune / péridurale / rachianesthésie / générale / autre) ; oxytocine (oui / non) ; heures de dilatation complète, de début des efforts expulsifs |
| Naissance | date et heure ; mode (voie basse spontanée / ventouse / forceps / spatules / césarienne en travail / césarienne avant travail) ; niveau et rotation pour l'extraction (partie basse / médio-pelvienne, rotation oui / non) ; indication (texte) ; présentation |
| Nouveau-né (un par enfant) | sexe ; poids, taille, PC ; Apgar 1, 5, 10 min ; pH et lactates artériels au cordon ; transfert (non / néonatologie / réanimation) ; mort-né (oui / non) |
| Délivrance | dirigée (oxytocine) oui / non ; naturelle / artificielle ; révision utérine ; perte sanguine (mL) mesurée ou estimée ; transfusion |
| Périnée | intact / déchirure 1er, 2e, 3a, 3b, 3c, 4e degré / épisiotomie (classification RCOG GTG 29, à extraire du RAG) |
| Complications | maternelles et néonatales (listes fermées + texte) |

**Calculé, rien de saisi deux fois** : durées des phases ; à la validation, l'événement « Accouchement » de l'anamnèse
commune (G/P, césariennes, `o_date_dernier_acc`) ; facteurs postnatals du score de thrombose (césarienne en travail,
programmée, extraction médio-pelvienne ou rotation, travail > 24 h, HPP > 1 L ou transfusion, prématurité < 37 SA,
mort-né), ce qui permet enfin le **score postnatal RCOG** (seuil ≥ 2).

### Décisions attendues

1. Valider l'objet `o_accouchement` et ses blocs.
2. Partogramme : aligner les lignes sur l'OMS 2018 (phase active 5 cm, pas de ligne d'alerte à 1 cm/h, OMS Labour Care
   Guide) ou NICE NG235 (< 2 cm en 4 h), ou garder le partogramme actuel marqué « non conforme à l'OMS 2018 ».

### Décision et réalisation (incrément 9)

Schéma validé ; partogramme : « laisse le médecin choisir entre l'OMS ou l'ancien partogramme ».

| Fichier | Rôle |
|---|---|
| `src/lib/partogram/constants.ts`, `rules.ts`, `canvas.ts`, `alerts.ts`, `analysis.ts` | Référentiel par partogramme : « classique » (inchangé, marqué non conforme à l'OMS 2018) ou « OMS 2018 » (phase active à 5 cm, pas de lignes d'alerte ni d'action, alerte si la phase active dépasse 12 h pour une première naissance ou 10 h ensuite ; pas de règle de stagnation non sourcée) |
| `src/components/partogram/partogram-panel.tsx`, `src/types/modules.ts` | Choix du référentiel à l'écran, avec sa source ; enregistré dans la session (`referentiel`, champ additif) |
| `src/types/domain.ts` | Objet additif `o_accouchement` (et `NouveauNe`) |
| `src/lib/workflow/accouchement.ts` | Listes de valeurs, durées calculées, terme à la naissance, validation vers l'anamnèse commune (une seule fois), facteurs postnatals RCOG |
| `src/components/dossier/obst-accouchement-card.tsx` | Sous-onglet « 🍼 Accouchement » : entrée en travail, travail, naissance, nouveau-nés, délivrance, périnée (NICE NG235 1.12.3), complications, validation |
| `src/lib/assist/scores-cross.ts`, `profile.ts`, `types.ts` | Score de thrombose **postnatal** RCOG (seuil ≥ 2 : thromboprophylaxie d'au moins 10 jours) dès que l'accouchement est saisi ; l'AMP n'est comptée qu'en antenatal |
| `tests/partogramme-referentiel.test.mjs`, `tests/workflow-accouchement.test.mjs` | Paramètres OMS 2018 confrontés au RAG, même travail jugé par les deux référentiels, durées, validation unique, facteurs et score postnatals |

### Vérifié (incrément 9)

- 263 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : saisie d'un
  accouchement (travail 9 h 10, 1re étape 8 h 30, terme 39 SA + 0 j calculés), validation → G2P2 dans le bandeau, score
  postnatal RCOG 2 (césarienne en travail) « thromboprophylaxie d'au moins 10 jours » ; choix OMS 2018 / classique sur le
  partogramme avec la source affichée.
- Non vérifié : base MongoDB réelle, mobile, mode sombre ; dessin du partogramme en mode OMS 2018 non inspecté à l'image.

### Reste de la phase 1B

Post-partum et clôture de l'épisode (§ 6.11), `contexte_clinique` transmis à Hawae (l'accouchement n'est pas encore dans
le contexte envoyé à l'IA).

## Incrément 10 (29/11/2026) : post-partum et clôture de l'épisode (§ 6.11)

### Existant

Rien de structuré : motif « Consultation post-partum » seulement. Le modèle d'épisode (phase 1A) prévoit déjà
`etat: "clos"`, `closLe` et `issue` ; la double écriture ne les renseigne pas encore.

### Sources dans le RAG

| Thème | Source |
|---|---|
| Surveillance des 24 premières heures (saignement, tonus utérin, HU, température, pouls) | OMS postnatal 2022, R1 ; NICE NG235 1.12.1 |
| Au moins 4 contacts postnatals | OMS postnatal 2022, R44 |
| Contenu de chaque contact (santé générale, bien-être psychique, infection, douleur, saignement, vécu de la naissance) | NICE NG194 1.2.1 à 1.2.5 |
| Dépistage de la dépression et de l'anxiété du post-partum par un instrument validé | OMS postnatal 2022, R18 ; NICE CG192 (cite l'EPDS) |
| Allaitement exclusif jusqu'à 6 mois, soutien à chaque contact | OMS postnatal 2022, R42 ; NICE NG194 1.5.10 |
| Contraception du post-partum | OMS postnatal 2022 (R50b, organisation) ; CNGOF-SFD 2025 (diabète) |

**Absents du RAG** : le texte et le seuil de l'EPDS (Cox 1987, version française de Guedeney 1998), une source française
sur la consultation de 6 à 8 semaines.

### Schéma proposé (additif)

1. `o_postpartum` : liste de **contacts postnatals datés** (jour du contact calculé depuis la naissance), chacun avec :
   TA, pouls, température ; saignement (normal / abondant / malodorant) ; involution utérine (normale / anormale) ;
   douleur (EVA) ; périnée ou cicatrice (normal / anormal) ; allaitement (maternel exclusif / mixte / artificiel) et
   difficultés ; humeur : **score EPDS total (0-30) saisi**, sans interprétation tant que le seuil n'est pas sourcé ;
   contraception choisie ; vaccins faits ; examens à reprogrammer (texte) ; rééducation périnéale prescrite (oui / non).
2. Carte « Post-partum » (sous-onglet de l'obstétrique, visible après l'accouchement validé) : contacts, compte des
   contacts par rapport aux 4 de l'OMS, rappels sourcés (dépistage de la dépression, allaitement, score de thrombose
   postnatal déjà calculé).
3. **Clôture de l'épisode** : bouton « Clôturer la grossesse » (après l'accouchement validé, ou pour une issue autre :
   fausse couche, IVG, IMG, GEU, mort fœtale) → `o_episode_cloture` { date, issue, résumé } ; la double écriture passe
   l'épisode à `clos` avec son `issue`. **Aucune donnée n'est effacée** ; la consultation suivante se fait en gynécologie
   (le médecin choisit la spécialité, comme aujourd'hui).

### Décisions attendues

1. Valider `o_postpartum`, la carte et la clôture.
2. EPDS : saisir le total seulement (sans seuil), ou chercher la version française validée et son seuil pour les
   ajouter au RAG (PDF à fournir si l'accès est payant).

### Décision et réalisation (incrément 10)

Schéma validé ; EPDS : « Chercher la version validée ».

| Fichier | Rôle |
|---|---|
| `src/types/domain.ts` | Champs additifs `o_postpartum` (contacts datés) et `o_episode_cloture` (date, issue, résumé) |
| `src/lib/workflow/postpartum.ts` | Repères sourcés (OMS postnatal 2022 R18, R42, R44 ; NICE NG194), jour postnatal, EPDS borné 0-30, règles de clôture |
| `src/components/dossier/obst-postpartum-card.tsx` | Sous-onglet « 🤱 Post-partum » : contacts (TA, saignement, involution, douleur, périnée, allaitement, EPDS, contraception, vaccins, examens à reprogrammer, rééducation), compte des contacts / 4 ; carte « Clôture de la grossesse » |
| `src/lib/workflow/derive.ts` | Double écriture : l'accouchement et chaque contact deviennent des événements d'épisode (`accouchement`, `post_partum`) ; la clôture passe l'épisode à `clos` avec son `issue` |
| `tests/workflow-postpartum.test.mjs` | Repères confrontés au RAG, jour postnatal, EPDS, clôture (naissance seulement après accouchement validé, jamais deux fois, aucun champ retiré), double écriture |

**EPDS** (PubMed) : version française validée de Guedeney et Fermanian 1998 (doi:10.1016/S0924-9338(98)80023-0), seuil
de 10,5 selon le résumé (sensibilité 0,80, spécificité 0,92) ; article original de Cox 1987 (doi:10.1192/bjp.150.6.782).
Aucun en accès ouvert : questions et seuil hors du RAG tant que le PDF n'est pas fourni. Le score total est saisi
**sans interprétation**.

### Vérifié (incrément 10)

- 267 tests, contrôle des types, lint (3 avertissements antérieurs), build de production.
- Navigateur (dossier fictif accouché, session de démonstration locale, contrôle d'accès restauré ensuite) : contact à J3
  enregistré (EPDS 35 refusé, 7 accepté), « 1 contact postnatal sur les 4 recommandés » ; clôture « Naissance vivante » :
  contact conservé, plus d'ajout possible.
- Non vérifié : base MongoDB réelle (écriture de l'épisode clos testée sur la dérivation), mobile, mode sombre.

### Reste de la phase 1B

`contexte_clinique` transmis à Hawae (accouchement, post-partum et issue absents du contexte envoyé à l'IA). Puis rapport
de fin de phase 1B.

## Incrément 11 (29/11/2026) : `contexte_clinique` transmis à Hawae

- `src/lib/workflow/derive-core.ts` : partie pure de la dérivation (sans dépendance Node), réutilisable côté navigateur ;
  `derive.ts` garde l'empreinte sha256 côté serveur (comportement inchangé, 60 tests du workflow identiques).
- `src/lib/workflow/contexte.ts` : version `contexte-clinique-v2` : accouchement, contacts postnatals et issue de
  l'épisode ; `contexteDepuisDossier(d)` ; le dépistage des violences et l'identité directe ne sont jamais transmis.
- `src/lib/ia/build-dossier-context.ts` : bloc JSON « Contexte clinique structuré » ajouté au contexte envoyé à Hawae,
  avec son propre budget (8 000 caractères) ; une erreur de dérivation ne bloque jamais le reste. Le texte existant est
  conservé (rien de retiré).
- Test : contexte structuré complet, sans identité ni violences, présent dans le texte envoyé.
- 268 tests, contrôle des types, lint (3 avertissements antérieurs), build de production. Non vérifié dans le navigateur
  (aperçu du contexte dans le panneau Hawae).

---

# Rapport de fin de phase 1B

## Commits (branche `refonte/workflow-episodes`)

| Commit | Contenu |
|---|---|
| `7e5e81c` | Incrément 1 : terme tracé, consultation prénatale « normal en un tap » |
| `51e0fb5` | Incréments 2 à 4 : sources des scores affichées, thrombose alignée sur le RCOG (annexe I amendée), facteurs MTEV recueillis |
| `23bdae0` | Incrément 5 : premier entretien structuré, aspirine (ESC 2025), confidentialité des violences |
| `c619ecd` | Incrément 6 : biologie attendue selon le terme (HAS 2016, CNGOF-SFD 2010) |
| `16cf59b` | Incrément 7 : écho du 1er trimestre datée |
| `52479cc` | Incrément 8 : module placenta accreta |
| `4624139` | Incrément 9 : accouchement, choix du référentiel du partogramme, score de thrombose postnatal |
| `a78bdd7` | Incrément 10 : post-partum et clôture de l'épisode |
| (ce commit) | Incrément 11 : `contexte_clinique` transmis à Hawae, rapport de fin de phase |

RAG (`hawaemd_rag`, branche `feat/kb-sources-scores-obstetrique`, **sans dépôt distant**) : `d2f54e4` (sources des
scores : RCOG 37a et position statement, FIGO RCIU, miniPIERS, OMS IMC), `ed094b2` et `37bceee` (biologie : HAS 2016,
ANAES 2001, CNGOF-SFD 2010, CNGOF 2024). Base : 153 documents ; 83 tests, évaluation clinique 237/237.

## Tests et vérifications

- haouaweb : 268 tests (`node --import ./scripts/register-ts.mjs --test tests/*.test.mjs`), `npx tsc --noEmit -p .`,
  `npx eslint src`, `npm run build` ; 3 avertissements de lint antérieurs, dans des fichiers non modifiés.
- Chaque seuil, cotation ou conduite introduit est confronté au texte de son unité du RAG par un test (thrombose,
  aspirine, miniPIERS, biologie, échographies, accreta, partogramme OMS 2018, périnée, Apgar, post-partum).
- Navigateur : chaque incrément d'interface vérifié sur un dossier fictif, en session de démonstration locale
  (secret et jeton jetables, contrôle d'accès restauré et configuration supprimée après chaque vérification).
- **Non vérifié** : base MongoDB réelle (double écriture testée sur base simulée et sur la dérivation), mobile et mode
  sombre pour les nouvelles cartes, dessin du partogramme en mode OMS 2018, aperçu du contexte structuré dans le panneau.

## Commandes

```powershell
node --import ./scripts/register-ts.mjs --test tests/*.test.mjs
npx tsc --noEmit -p .
npm run build
python -P -E scripts/export_web_bundle.py <haouaweb>   # dans hawaemd_rag, après tout ajout au RAG
```

Ne jamais lancer `npm run build` pendant que le serveur de développement tourne (le dossier `.next` est partagé).

## Données ajoutées (toutes additives, validées)

Champs : `o_terme_obst`, `etatsChamps`, `o_lcc`, facteurs MTEV (`o_vte_*`, `o_hyperemese`, `o_sho_actuel`), premier
entretien (17 champs dont `o_violences`), `o_cicatrice_uterine`, `o_accouchement`, `o_postpartum`, `o_episode_cloture` ;
session de partogramme : `referentiel`. Analyses et types d'écho : VHC (examen daté seulement), écho T1, écho ciblée
accreta, IRM placentaire. Aucune donnée supprimée.

## Risques

1. La double écriture n'a pas tourné sur la base réelle ; la reprise (`scripts/workflow-reprise.mjs`) reste à lancer
   d'abord en simulation.
2. Le contexte envoyé à Hawae grossit (bloc structuré jusqu'à 8 000 caractères) : à surveiller sur le coût et la latence.
3. Les écarts signalés et non tranchés restent affichés comme tels (voir ci-dessous) : le médecin peut voir un score
   marqué « écart » ou « non sourcé ».
4. Le RAG n'a pas de dépôt distant : ses commits n'existent que sur ce poste (OneDrive).

## Décisions et documents attendus

| Sujet | Attendu |
|---|---|
| Règle de redatation par la LCC | règle du médecin |
| Consentement Hawae Predict | texte |
| Diabète gestationnel | aligner les facteurs du score sur le CNGOF-SFD 2010 ou non |
| IMC, col court, stades RCIU | aligner, exception écrite ou masquer |
| Anti-D à 28 SA | RPC CNGOF 2005 / 2017 à ajouter au RAG ou NICE NG201 suffit |
| Strepto B | 35-38 SA (HAS 2016, retenu) ou 34-38 SA (ANAES 2001) |
| Maladie rénale chronique (aspirine) | champ à ajouter ou non |
| AMP | IAC / IAD et clomifène comptés ou non (thrombose, aspirine) |
| PDF à déposer dans `data/clinical_kb/a_deposer/` | HAS 2009 toxoplasmose ; Ciobanu 2019 (CPR) ; Rac 2015, Tovbin 2016, Collins 2016, FIGO 2018 (accreta) ; Guedeney 1998 et Cox 1987 (EPDS) |
| Validation clinique | des 9 documents ajoutés au RAG pendant la phase |

**Phase 1B validée par le médecin le 29/11/2026** (« Oui, pousse et valide »). Les décisions et documents ci-dessus restent attendus ; la phase 2 (gynécologie) peut commencer.
