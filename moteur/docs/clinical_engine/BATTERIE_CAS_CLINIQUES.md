# Batterie de cas cliniques complets — rapport de relecture

Date de référence des cas : 2026-12-10. Moteur en mode `développement` ; toutes les règles chargées sont signées.
Chaque cas liste les alertes et recommandations produites, les posologies citées, les contradictions, les règles indéterminées et les écarts avec les attendus (préfixes de règles attendues).

Ce rapport est un outil de relecture : les attendus sont des hypothèses de l'équipe, pas un contenu clinique.

## Synthèse

| Cas | Alertes | Éléments affichés | Attendus manquants | Non attendus | Indéterminées |
|---|---|---|---|---|---|
| V01-premiere-consultation | 0 | 8 | 0 | 0 | 1 |
| V02-age-41-12sa | 0 | 6 | 0 | 0 | 0 |
| V03-hta-gravidique-36sa | 1 | 5 | 0 | 0 | 0 |
| V04-hta-severe-34sa | 2 | 4 | 0 | 0 | 0 |
| V05-map-30sa | 0 | 5 | 0 | 0 | 0 |
| V06-rpm-32sa | 0 | 5 | 0 | 1 | 2 |
| V07-diabete-type1-10sa | 0 | 4 | 0 | 0 | 1 |
| V08-hgpo-26sa | 0 | 3 | 0 | 0 | 0 |
| V09-travail-stagnation | 1 | 5 | 0 | 0 | 1 |
| V10-deuxieme-stade-ventouse | 0 | 5 | 0 | 0 | 1 |
| V11-hpp | 1 | 2 | 0 | 1 | 0 |
| V12-endometrite-pp | 0 | 1 | 0 | 0 | 1 |
| V13-depression-pp | 0 | 2 | 0 | 1 | 0 |
| V14-suspicion-geu | 2 | 2 | 0 | 0 | 0 |
| V15-ivg-7sa | 0 | 3 | 0 | 0 | 0 |
| V16-regles-abondantes-myome | 0 | 2 | 0 | 0 | 2 |
| V17-menopause-thm-atcd-tvp | 0 | 2 | 0 | 0 | 3 |
| V18-saignement-thm | 1 | 2 | 0 | 0 | 0 |
| V19-hpv-positif | 0 | 3 | 0 | 0 | 0 |
| V20-contraception-migraine-aura | 0 | 1 | 0 | 0 | 0 |
| V21-cystite-simple | 0 | 2 | 0 | 1 | 0 |
| V22-igh | 0 | 3 | 0 | 0 | 0 |
| V23-infertilite-couple | 0 | 3 | 0 | 0 | 1 |
| V24-sopk-infertilite | 0 | 3 | 0 | 0 | 0 |
| V25-endometriose-desir | 0 | 2 | 0 | 0 | 2 |
| V26-cancer-col-ib1 | 1 | 2 | 0 | 0 | 0 |
| V27-jumeaux-ttts | 1 | 4 | 0 | 0 | 1 |
| V28-agression-sexuelle | 1 | 1 | 1 | 0 | 1 |
| V29-adolescente | 0 | 2 | 0 | 0 | 0 |
| V30-valve-mecanique-avk | 1 | 4 | 0 | 0 | 0 |

Total : 30 cas, 96 éléments affichés, 1 attendus non déclenchés, 4 déclenchements non attendus (rappels de suivi exclus), 0 cas avec erreur de saisie.

Éléments affichés avec une branche dont le message général de la règle n'est pas affiché : 0.

Règles les plus souvent déclenchées hors attendus : `OB-DECL-RPM-PRET-001` (1), `OB-PER-EXAM-001` (1), `OB-PP-6SEM-001` (1), `GY-ENDO-SUSP-001` (1).

## V01-premiere-consultation — Première consultation à 9 SA, fumeuse, rhésus négatif, toxoplasmose négative

**Situation.** Primipare de 28 ans, 9+2 SA, première consultation, 10 cigarettes par jour, rhésus D négatif, non immunisée contre la toxoplasmose, IMC 24, aucun dépistage VIH ni syphilis encore fait.

**Phase** : antenatal ; **8 élément(s) affiché(s)**.

- [reco] `OB-RH-SURV-001` (branche 0) : Rhésus D négatif non immunisée : groupe sanguin complet (deux déterminations), RAI au 6e mois et au 8e mois (8e mois non nécessaire si une injection anti-D a été faite à 28 SA) ; RAI positive : identification et titrage obligatoires. — Avant 28 SA : RAI au 6e mois ; prévoir la prophylaxie anti-D à la consultation de 28 SA (avec numération, groupe et recherche d'anticorps).
  - divergence : OMS 2016 (soins prénatals) : prophylaxie anti-D anténatale systématique à 28 et 34 SA recommandée seulement dans le cadre d'une recherche rigoureuse ; HAS et NICE : prophylaxie à 28 SA.
- [reco] `OB-TABAC-001` (branche 0) : Tabagisme : interroger sur le tabac antérieur à la grossesse, l'entourage puis la consommation actuelle, toutes formes (cigarette électronique comprise), sans culpabiliser ; informer des risques (dont tabagisme passif) ; rechercher les autres consommations (alcool, autres substances) ; arrêt immédiat recommandé, réduction accompagnée sous substituts possible ; CO expiré avec l'accord de la femme pour renforcer la motivation ; anxiété et dépression à prendre en charge. — Grossesse : interventions soutenues d'aide au sevrage dès la première consultation et tout au long de la grossesse, arrêt le plus tôt possible, TCC si besoin ; substituts nicotiniques moins nocifs que le tabac, toutes formes possibles en privilégiant les formes orales, à dose efficace si la consommation persiste ; varénicline et bupropion contre-indiqués ; anticiper la rechute après la naissance.
- [reco] `OB-TOXO-001` (branche 2) : Toxoplasmose : sérologie obligatoire au premier bilan prénatal (HAS 2016). — Non immunisée : sérologie de la toxoplasmose chaque mois (4e au 8e mois) tant qu'elle reste négative.
  - divergence : L'ACOG ne recommande pas de dépistage sérologique systématique (R10) ; la HAS rend la sérologie obligatoire au premier bilan et mensuelle si négative. Le moteur suit la HAS ; l'énoncé ACOG est cité pour information.
- [reco] `OB-VIH-DEP-001` : Dépistage du VIH non réalisé pendant cette grossesse : sérologie VIH à proposer, avec la syphilis et l'AgHBs, le plus tôt possible ; information sur la transmission mère-enfant.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SUIVI-HAS-001` (branche 0) : Suivi de grossesse : première consultation prénatale avant 10 SA ; examens selon la consultation ; les règles dédiées précisent la conduite (toxoplasmose, rhésus, infections urinaires, VIH, streptocoque B). — 1re consultation, obligatoires : glycosurie et protéinurie, toxoplasmose et rubéole, syphilis, groupe sanguin (ABO, phénotypes rhésus complet et Kell), RAI, AgHBs ; à proposer : échographie entre 11 et 13 SA + 6 jours, sérologie VIH ; éventuellement : ECBU, hémogramme si facteurs de risque, frottis s'il date de plus de 2 à 3 ans.
- [rappel] `OB-SUIVI-NICE-001` (branche 3) : À chaque consultation : bien-être, santé mentale, pression artérielle avec un appareil validé, protéinurie à la bandelette ; risques thromboembolique, de diabète gestationnel, de prééclampsie (aspirine si risque) et de retard de croissance au début et au 2e trimestre ; violences conjugales abordées seule ; respect des décisions de la femme. — Avant 24 SA : échographies de datation (11+2 à 14+1 SA) et morphologique (18+0 à 20+6 SA selon NICE) ; dépistages proposés à la première consultation.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-RH-ALLO-001
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V02-age-41-12sa — Grossesse à 41 ans, 12+3 SA, IMC 33

**Situation.** Femme de 41 ans, deuxième grossesse, 12+3 SA, IMC 33, échographie du premier trimestre prévue, grossesse unique.

**Phase** : antenatal ; **6 élément(s) affiché(s)**.

- [reco] `EC-T1-001` (branche indéterminée) : Échographie de 11+0 à 14+0 SA : opérateur formé, compte rendu archivé et transmis ; vitalité (activité cardiaque) puis localisation intra-utérine ; examen de l'anatomie fœtale, les anomalies structurelles graves devant être recherchées au minimum (l'ADN libre circulant ne les détecte pas) ; voies abdominale et vaginale si besoin ; placenta (masses, kystes, hématome sous-chorial > 5 cm), sans conclure à un placenta prævia à ce terme ; dépistage de la prééclampsie précoce selon les ressources.
- [reco] `OB-AGE-001` (branche 0) : Âge maternel de 35 ans ou plus : facteur de risque de complications maternelles, fœtales et néonatales à intégrer au conseil ; échographie du premier trimestre (grossesses multiples plus fréquentes) ; échographie morphologique détaillée ; aspirine à faible dose si au moins un autre facteur de risque modéré de prééclampsie ; dépistage et diagnostic prénatals proposés à toutes, quel que soit l'âge ; l'âge seul n'est pas une indication de césarienne. — 40 ans ou plus : échographie de croissance au 3e trimestre, surveillance fœtale anténatale et naissance entre 39+0 et 39+6 SA si le terme est bien daté.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SUIVI-HAS-001` (branche 1) : Suivi de grossesse : première consultation prénatale avant 10 SA ; examens selon la consultation ; les règles dédiées précisent la conduite (toxoplasmose, rhésus, infections urinaires, VIH, streptocoque B). — 2e consultation : glycosurie et protéinurie ; toxoplasmose si négative ; rubéole si négative (jusqu'à 18 SA).
- [rappel] `OB-SUIVI-NICE-001` (branche 3) : À chaque consultation : bien-être, santé mentale, pression artérielle avec un appareil validé, protéinurie à la bandelette ; risques thromboembolique, de diabète gestationnel, de prééclampsie (aspirine si risque) et de retard de croissance au début et au 2e trimestre ; violences conjugales abordées seule ; respect des décisions de la femme. — Avant 24 SA : échographies de datation (11+2 à 14+1 SA) et morphologique (18+0 à 20+6 SA selon NICE) ; dépistages proposés à la première consultation.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V03-hta-gravidique-36sa — Hypertension gravidique non sévère à 36 SA

**Situation.** Primipare, 36+2 SA, pression artérielle 150/95 mmHg, protéinurie à la bandelette négative, pas de céphalée, consultation du 8e mois.

**Phase** : antenatal ; **5 élément(s) affiché(s)**.

- [alerte] `OB-HTA-001` (branche 2) : Hypertension pendant la grossesse (PA ≥ 140/90 mmHg) : objectif PAS < 140 et PAD < 90 mmHg ; traitement par méthyldopa, labétalol, métoprolol ou inhibiteur calcique dihydropyridine ; automesure ou MAPA pour éliminer une HTA blouse blanche ou masquée ; repos strict et régime sans sel non recommandés ; si un antihypertenseur est pris pendant la grossesse, le poursuivre après l'accouchement. — Après 20 SA, première hypertension : avis spécialisé pour être vue dans les 24 heures ; HTA gravidique : traitement dès PAS ≥ 140 ou PAD ≥ 90 mmHg, naissance recommandée à 39 SA (OMS : déclenchement à terme).
  - divergence : Seuil de traitement : ESC 2025, PAS ≥ 140 ou PAD ≥ 90 mmHg dans l'HTA gravidique ; NICE NG201 : adressage sous 24 h d'une première HTA ≥ 140/90 après 20 SA. Terme de naissance : ESC, 37 SA (prééclampsie sans signe de sévérité) et 39 SA (HTA gravidique) ; OMS 2011, déclenchement à terme.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SUIVI-HAS-001` (branche 6) : Suivi de grossesse : première consultation prénatale avant 10 SA ; examens selon la consultation ; les règles dédiées précisent la conduite (toxoplasmose, rhésus, infections urinaires, VIH, streptocoque B). — 8e mois : glycosurie, protéinurie, toxoplasmose si négative, bandelette ; 2e détermination du groupe si non faite ; RAI selon le rhésus (sauf anti-D à 28 SA) ; prélèvement vaginal pour streptocoque B entre 35 et 38 SA.
- [rappel] `OB-SUIVI-NICE-001` (branche 0) : À chaque consultation : bien-être, santé mentale, pression artérielle avec un appareil validé, protéinurie à la bandelette ; risques thromboembolique, de diabète gestationnel, de prééclampsie (aspirine si risque) et de retard de croissance au début et au 2e trimestre ; violences conjugales abordées seule ; respect des décisions de la femme. — À partir de 36 SA : palpation abdominale pour la présentation ; siège suspecté : échographie ; siège confirmé : discussion des options ; grossesse prolongée abordée à partir de 38 SA.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V04-hta-severe-34sa — Prééclampsie sévère à 34 SA

**Situation.** Femme de 32 ans, 34+0 SA, pression artérielle 172/114 mmHg, protéinurie 3+, céphalées et troubles visuels.

**Phase** : antenatal ; **4 élément(s) affiché(s)**.

- [alerte] `OB-HTA-SEV-001` : URGENCE : critère d'hypertension sévère de la source atteint. Escalade immédiate ; la conduite à tenir est celle des recommandations citées.
  - divergence : ESC 2025 : traitement en milieu hospitalier ; NICE NG201 : adressage urgent le jour même. Seuil : « ≥ 160 / ≥ 110 » (ESC, NG201) contre « over 160 / over 110 » (NICE NG133, définition). Répétition : NICE NG133 1.5.2 retient une PAS ≥ 160 « sustained » (prééclampsie) ; l'ESC ne demande pas de mesure répétée. Toutes les positions sont citées, sans arbitrage automatique.
- [alerte] `OB-PE-SEV-001` (branche 3) : URGENCE : prééclampsie sévère : sulfate de magnésium en prévention de l'éclampsie, de préférence aux autres anticonvulsivants, selon le schéma complet IV ou IM (dose de charge puis transfert si le schéma complet est impossible) ; traitement antihypertenseur de l'HTA sévère (labétalol IV, urapidil, nicardipine, nifédipine orale d'action courte ou méthyldopa ; hydralazine IV en deuxième intention), molécule selon l'expérience et la disponibilité ; HELLP : pas de corticoïdes dans le seul but de le traiter ; œdème aigu du poumon : trinitrine IV ; après l'accouchement, poursuivre l'antihypertenseur. — 34 à 36+6 SA, fœtus viable : expectative possible dans les mêmes conditions.
- [rappel, à reprendre après l'urgence] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel, à reprendre après l'urgence] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V05-map-30sa — Menace d'accouchement prématuré à 30 SA

**Situation.** Grossesse unique, 30+1 SA, contractions douloureuses, col à 15 mm à l'échographie, membranes intactes, travail prématuré suspecté.

**Phase** : antenatal ; **5 élément(s) affiché(s)**.

- [reco] `OB-MAP-CORT-001` (branche 0) : Corticothérapie anténatale : discuter les bénéfices et les risques avec la femme ; diabète : se reporter aux recommandations propres au diabète pendant la grossesse. — 24+0 à 33+6 SA : proposer la corticothérapie anténatale.
- [reco] `OB-MAP-DIAG-001` (branche 1) : Travail prématuré suspecté, membranes intactes : évaluation clinique (anamnèse, constantes, examen au spéculum puis toucher si la dilatation ne peut être appréciée ; prélèvement pour fibronectine avant tout toucher) ; ne pas associer longueur cervicale et fibronectine pour le diagnostic. — Longueur cervicale ≤ 15 mm : travail prématuré diagnostiqué, traitement (tocolyse et corticoïdes).
- [reco] `OB-MAP-TOCO-001` (branche indéterminée) : Décision de tocolyse selon : travail suspecté ou diagnostiqué, éléments cliniques la contre-indiquant (saignement, infection…), terme, bénéfice attendu des corticoïdes, disponibilité d'un niveau de soins néonatals adapté (transfert), préférence de la femme. Ne pas proposer de bêtamimétiques.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-MAP-TOCO-001, OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : antenatal_treatment_contraindication, bleeding_risk_identified, nifedipine_contraindicated
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V06-rpm-32sa — Rupture prématurée des membranes à 32 SA

**Situation.** 32+0 SA, rupture des membranes confirmée, pas de signe d'infection intra-utérine, pas de travail.

**Phase** : antenatal ; **5 élément(s) affiché(s)**.

- [reco] `OB-DECL-RPM-PRET-001` (branche 0) : Rupture prématurée des membranes : terme de naissance à décider avec la femme. — Avant 34+0 SA : pas de déclenchement sauf indication obstétricale supplémentaire (infection, retentissement fœtal) ; expectative jusqu'à 37+0 SA.
- [reco] `OB-RPM-ATB-001` (branche indéterminée) : Rupture prématurée des membranes : antibioprophylaxie de l'infection intra-utérine jusqu'à 10 jours au plus ou jusqu'au travail établi (le premier des deux) ; ne pas utiliser l'amoxicilline-acide clavulanique.
- [reco] `OB-RPM-INF-001` : Surveillance de l'infection intra-utérine : associer l'examen clinique, la CRP, la numération leucocytaire et l'enregistrement du rythme cardiaque fœtal ; aucun de ces éléments isolément ne confirme ni n'exclut l'infection ; en cas de résultats discordants, poursuivre la surveillance et envisager de répéter les examens.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : OB-DECL-RPM-PRET-001
- Règles indéterminées (données manquantes) : OB-MAP-CORT-001, OB-MAP-MGSO4-001
- Règles affichées avec branche indéterminée : OB-RPM-ATB-001, OB-IU-DEP-001
- Posologies affichées : aucune ; retenues : OB-RPM-ATB-001
- Informations obligatoires manquantes : antibiotic_allergy_history, bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V07-diabete-type1-10sa — Diabète de type 1 à 10 SA

**Situation.** Femme diabétique de type 1, 10+0 SA, HbA1c 8 %, sous insuline.

**Phase** : antenatal ; **4 élément(s) affiché(s)**.

- [reco] `OB-DPG-GROSS-OBJ-001` : Objectif métabolique de grossesse non atteint (à jeun < 0,95 g/L ; 2 h postprandiale < 1,20 g/L ; temps entre 0,63 et 1,40 g/L > 70 % en type 1, > 90 % en type 2 ; HbA1c < 6 %, en limitant les hypoglycémies) : à revoir avec le diabétologue.
- [reco] `OB-DPG-SUIVI-001` (branche 0) : Suivi régulier avec un diabétologue et mensuel par un gynécologue-obstétricien en lien avec une maternité dès le premier trimestre ; suivi ophtalmologique trimestriel (mensuel si facteurs de progression) ; fonction rénale initiale (créatinine, DFG estimé, albuminurie), mensuelle en cas de néphropathie ; identifier les femmes qui ne perçoivent pas leurs hypoglycémies. Aspirine systématique : données insuffisantes pour une proposition. — Type 1 : mesure continue du glucose, délivrance automatisée d'insuline ; risque accru d'hypoglycémie au premier trimestre (à expliquer).
- [rappel] `OB-IU-DEP-001` (branche 0) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive. — Haut risque (uropathie, diabète, cystite récidivante) : ECBU d'emblée.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-DPG-PRECONC-OBJ-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified, preconception_context
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V08-hgpo-26sa — HGPO pathologique à 26 SA

**Situation.** 26 SA, HGPO 75 g : à jeun 0,95 g/L, 1 h 1,50 g/L, 2 h 1,20 g/L.

**Phase** : antenatal ; **3 élément(s) affiché(s)**.

- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).
- [critère] `OB-DG-HGPO-001` : Critère diagnostique de la source atteint (« et/ou » : une valeur suffit). Ce n'est pas un diagnostic posé : décision du médecin.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V09-travail-stagnation — Travail à terme : stagnation, péridurale demandée, RCF suspect

**Situation.** Primipare, 40+1 SA, premier stade du travail, dilatation 6 cm avec 1 cm de progression en 4 h, demande de péridurale, RCF : base 150 bpm, variabilité blanche, décélérations ambre, 4 contractions par 10 min.

**Phase** : antenatal ; **5 élément(s) affiché(s)**.

- [alerte] `OB-RCF-CTG-001` (branche 1) : Classification de l'enregistrement : à intégrer à l'évaluation horaire complète (facteurs de risque anténatals et pendant le travail, évolution dans le temps) ; distinguer le rythme fœtal du pouls maternel ; un rythme de base stable entre 110 et 160 avec une variabilité normale correspond à un faible risque d'acidose ; les accélérations sont rassurantes ; pas d'oxygène maternel ni d'amnio-infusion comme mesures de réanimation fœtale. — Enregistrement suspect (un critère ambre) : évaluation complète du risque et constantes maternelles ; causes possibles et mesures conservatrices (position, hypotension, hyperstimulation) ; accélérations présentes : acidose peu probable ; facteurs de risque associés (stagnation, sepsis, méconium) : revue urgente ; stimulation digitale du scalp à envisager.
- [reco] `OB-ANALG-001` (branche 0) : Douleur du travail : respecter le choix de la femme ; respiration, bain ou douche, massage ; bain possible (eau ≤ 37,5 °C) ; injections d'eau stérile pour les lombalgies ; protoxyde d'azote (Entonox) disponible ; pas d'acupuncture, d'acupression ni d'hypnose proposées. — Péridurale : information (plus efficace que les opioïdes, deuxième stade plus long, plus d'extractions instrumentales, pas plus de césariennes) ; voie veineuse avant la pose ; pas de remplissage systématique ; péridurale ou rachi-péridurale (rachi-péridurale si analgésie rapide) ; solutions à faible concentration, pas de forte concentration en routine ; pression artérielle toutes les 5 minutes pendant 15 minutes à l'installation et après chaque bolus ; enregistrement continu du RCF au moins 30 minutes ; bloc sensitif et moteur chaque heure ; pas de décubitus dorsal ; poursuite jusqu'à la fin de la délivrance et de la réfection périnéale.
  - posologie `DOSE-ANALG-PERI-001` : « Use low-concentration local anaesthetic and opioid solutions (0.0625% to 0.1% bupivacaine or equivalent combined with 2.0 micrograms per ml fentanyl) for maintaining epidural analgesia in labour. »
- [reco] `OB-T1-001` (branche 1) : Premier stade : écoute et soutien ; toucher vaginal seulement s'il est utile ; auscultation du RCF à chaque évaluation ; contractions toutes les 30 minutes, pouls chaque heure, température, tension et fréquence respiratoire toutes les 4 h ; évaluation du risque chaque heure ; partogramme en phase active ; vessie au moins toutes les 4 h ; boire selon la soif, alimentation légère possible ; pas d'intervention si le travail progresse normalement (pas d'amniotomie ni d'ocytocine systématiques) ; méconium : évaluation et transfert discuté ; durée moyenne 8 h (premier travail, rarement plus de 18 h) et 5 h ensuite (rarement plus de 12 h). — Stagnation suspectée (moins de 2 cm en 4 h) : évaluer descente, rotation et contractions ; discuter avec la femme, analgésie efficace ; toucher 2 h plus tard, stagnation si moins de 1 cm ; amniotomie si membranes intactes, nouveau toucher 2 h après ; sans progrès : transfert et avis obstétrical ; ocytocine discutée (péridurale proposée avant, paliers espacés d'au moins 30 minutes jusqu'à 3 à 4 contractions par 10 minutes, arrêt si RCF pathologique) ; toucher 4 h après le début de l'ocytocine, avis obstétrical si progression de moins de 2 cm.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-DECL-TERME-001
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : DOSE-ANALG-PERI-001
- Informations obligatoires manquantes : bleeding_risk_identified, uncomplicated_pregnancy
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V10-deuxieme-stade-ventouse — Deuxième stade prolongé chez une nullipare, ventouse envisagée

**Situation.** Nullipare, 40+3 SA, sous péridurale, 2 h 30 d'efforts expulsifs, extraction par ventouse envisagée.

**Phase** : antenatal ; **5 élément(s) affiché(s)**.

- [reco] `OB-EXTR-001` : Forceps ou ventouse : proposés si inquiétude sur l'état fœtal, deuxième stade prolongé ou demande de la femme ; évaluation de l'urgence, de l'examen abdominal et vaginal, de la difficulté attendue, du lieu et de l'analgésie ; explication à la femme ; heure de la décision notée ; instrument choisi selon la situation et l'expérience ; analgésie acceptable avant la pose ; refus : discuter les options restantes ; césarienne si la voie vaginale est impossible ; épisiotomie et antibioprophylaxie : voir la règle de prévention périnéale (OB-PER-INSTR-001).
- [reco] `OB-PER-INSTR-001` (branche indéterminée) : Naissance avec instrument : si plusieurs instruments sont possibles, ventouse de préférence (moins de LOSA) ; forceps ou spatules retirés juste avant la déflexion céphalique ; épisiotomie médio-latérale à envisager pour éviter une LOSA, angle d'incision de 60° ; analgésie efficace avant le geste.
  - divergence : Angle de l'épisiotomie médio-latérale : 60° au moment de l'incision (CNGOF 2018, RCOG) ; NICE NG235 : entre 45 et 60° par rapport à l'axe vertical.
- [reco] `OB-T2-DUREE-001` (branche 0) : Deuxième stade : toucher vaginal toutes les heures en phase active (position, descente, bosse et chevauchement) ; réévaluation après 1 h d'efforts chez la nullipare, 30 min chez la multipare ; absence de progression : toucher vaginal, amniotomie à envisager, puis diagnostic de stagnation et avis senior ; péridurale : phase passive possible jusqu'à 2 h (nullipare) ou 1 h (multipare) avant les efforts ; épisiotomie non systématique. — Nullipare, 2 h d'efforts ou plus sans naissance imminente : avis senior et décision sur le lieu et le mode d'accouchement.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-DECL-TERME-001
- Règles affichées avec branche indéterminée : OB-PER-INSTR-001, OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified, penicillin_allergy, uncomplicated_pregnancy
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V11-hpp — Hémorragie du post-partum 1 200 mL après accouchement vaginal

**Situation.** Accouchement vaginal il y a 30 min, délivrance dirigée, placenta expulsé, pertes estimées à 1 200 mL, saignement en cours.

**Phase** : postnatal ; **2 élément(s) affiché(s)**.

- [alerte] `OB-HPP-001` (branche 0) : URGENCE : hémorragie du post-partum. Conduite selon les recommandations citées (aucune dose proposée par le moteur). — URGENCE : HPP sévère selon la définition CNGOF 2014 (perte ≥ 1000 ml). Conduite selon les recommandations citées (aucune dose proposée par le moteur).
  - posologie `DOSE-HPP-TXA-NICE-001` : « In addition to uterotonic drugs, give tranexamic acid (1 g by intravenous injection over 10 minutes). Repeat if necessary after at least 30 minutes for managing continuing postpartum haemorrhage. »
  - divergence : NICE NG235 et OMS 2023 décrivent des paquets de soins proches mais non identiques ; les deux sont cités.
- [reco] `OB-PER-EXAM-001` : Juste après l'accouchement : examen systématique du périnée, avec toucher rectal, à la recherche d'une LOSA ou d'une déchirure en boutonnière, avant toute suture (explication, analgésie, bon éclairage, position adaptée) ; second avis en cas de doute ; en cas de doute sur le degré d'une déchirure du 3e degré, retenir le degré supérieur ; documenter l'examen.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : OB-PER-EXAM-001
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : DOSE-HPP-TXA-NICE-001
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V12-endometrite-pp — Fièvre à J5 du post-partum

**Situation.** J5 d'une césarienne, température 38,6 °C, douleur utérine provoquée, lochies fétides.

**Phase** : postnatal ; **1 élément(s) affiché(s)**.

- [critère] `OB-ENDOM-PP-001` : Post-partum, signes d'appel (douleurs abdomino-pelviennes, fièvre et/ou lochies fétides) avec douleur utérine provoquée et température ≥ 38 °C : critère de confirmation clinique de l'endométrite (ce n'est pas un diagnostic posé par le moteur).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-GEU-SUSP-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified, cervical_motion_tenderness, pain_and_abdominal_tenderness, pregnancy_test_positive
- Données déduites par implication : pelvic_tenderness
- Questions liées proposées : abdominal_or_pelvic_pain

## V13-depression-pp — Dépistage positif de dépression à 6 semaines du post-partum

**Situation.** Consultation à 6 semaines du post-partum, questions de Whooley positives.

**Phase** : postnatal ; **2 élément(s) affiché(s)**.

- [reco] `OB-PP-6SEM-001` : Consultation de 6 à 8 semaines : santé générale et inquiétudes ; bien-être psychique (repérage des troubles psychiques du post-partum) ; santé physique (saignements, cicatrisation, mictions et transit, seins) ; rééducation du plancher pelvien ; fatigue ; nutrition, activité physique, tabac, alcool et drogues ; contraception ; sexualité ; violences et sécurité ; possibilité de parler de l'accouchement ; orientation vers des services spécialisés (dont kinésithérapie) si besoin ; suivi propre en cas d'hypertension, de pré-éclampsie ou de diabète pendant la grossesse.
- [reco] `OB-PSY-REPERAGE-001` (branche 1) : Repérage en début de grossesse, au début du post-partum et à chaque contact (première année) : deux questions de repérage de la dépression et GAD-2 ; dépression et troubles anxieux sont sous-repérés ; la femme peut hésiter à en parler (peur de la stigmatisation ou du placement de l'enfant). — Question de repérage de la dépression positive : EPDS ou PHQ-9 dans le cadre d'une évaluation complète, ou orientation vers le médecin traitant (professionnel de santé mentale si trouble sévère suspecté).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : OB-PP-6SEM-001
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V14-suspicion-geu — Douleur et saignement à 6 SA, test de grossesse positif

**Situation.** Test de grossesse positif, aménorrhée de 6 semaines, douleur pelvienne et saignement, hémodynamique stable, pas de sac intra-utérin visible.

**Phase** : antenatal ; **2 élément(s) affiché(s)**.

- [alerte] `OB-GDG-HEMO-001` : URGENCE : critère d'orientation directe vers les urgences de la source atteint (début de grossesse).
- [alerte] `OB-GEU-SUSP-001` : ALERTE : critères d'orientation immédiate de la source atteints (grossesse extra-utérine à évaluer). Ce n'est pas un diagnostic.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : abdominal_tenderness
- Questions liées proposées : aucune

## V15-ivg-7sa — IVG médicamenteuse à 7 SA

**Situation.** Demande d'IVG, 7+0 SA, méthode médicamenteuse choisie.

**Phase** : antenatal ; **3 élément(s) affiché(s)**.

- [reco] `GY-IVG-MED-T1-001` : IVG médicamenteuse avant 12 semaines : association mifépristone puis misoprostol (plus efficace que le misoprostol seul), intervalle minimal de 24 heures ; antalgiques (AINS) proposés systématiquement ; pas d'antibioprophylaxie ; pas de visite de contrôle systématique si l'évolution est simple, mais information sur les signes qui doivent faire consulter (saignement abondant prolongé, absence de saignement, douleur non calmée, fièvre, signes de grossesse persistante) ; contraception hormonale possible dès la première prise, DIU posé quand le succès est confirmé. Autogestion possible avec information et accès aux soins.
  - posologie `DOSE-IVG-MED-T1-001` : « a. Recommend the use of 200 mg mifepristone administered orally, followed 1–2 days later by 800 μg misoprostol administered vaginally, sublingually or buccally. The minimum recommended interval between use of mifepristone and misoprostol is 24 hours.* b. When using misoprostol alone: Recommend the use of 800 μg misoprostol administered vaginally, sublingually or buccally.* c. (NEW) Suggest the use of a combination regimen of letrozole plus misoprostol (letrozole 10 mg orally each day for 3 days followed by misoprostol 800 μg sublingually on the fourth day) as a safe and effective option. »
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : DOSE-IVG-MED-T1-001
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V16-regles-abondantes-myome — Règles abondantes avec myome de 4 cm

**Situation.** Femme de 38 ans, règles abondantes, myome interstitiel de 4 cm, souhait de grossesse ultérieure.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [reco] `GY-SUA-BILAN-001` (branche indéterminée) : Règles abondantes : l'objectif est la qualité de vie ; interrogatoire (nature des saignements, symptômes associés, retentissement, comorbidités, traitements antérieurs) ; numération formule sanguine pour toutes, en parallèle du traitement ; recherche d'un trouble de la coagulation (par exemple maladie de Willebrand) si règles abondantes depuis les premières règles avec antécédents personnels ou familiaux évocateurs ; pas de dosages hormonaux ; bilan thyroïdien seulement s'il y a des signes de dysthyroïdie ; classification PALM-COEIN des causes.
- [reco] `GY-SUA-TTT-001` (branche 2) : Choix du traitement selon les préférences, les comorbidités, les lésions et les symptômes ; informer sur toutes les options (désir de grossesse, conservation de l'utérus) ; en cas d'échec, de refus du traitement médical ou de symptômes sévères : avis spécialisé (exploration, autres traitements, ablation de l'endomètre de 2e génération, hystérectomie) ; dans l'attente d'un bilan ou d'un traitement définitif : acide tranexamique et/ou AINS, poursuivis tant qu'ils sont utiles ; pas de curetage comme traitement. — Myome ≥ 3 cm : avis spécialisé ; selon la taille, la localisation, le nombre et la sévérité : acide tranexamique, AINS, DIU au lévonorgestrel, contraception combinée, progestatifs cycliques, ulipristal (indications restreintes), embolisation, myomectomie ou hystérectomie ; ablation de l'endomètre de 2e génération possible selon les critères du fabricant ; efficacité des traitements médicaux limitée pour les gros myomes.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : GY-SUA-UPA-001, GY-VWD-HMB-001
- Règles affichées avec branche indéterminée : GY-SUA-BILAN-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : fibroid_surgery_uae_not_option, liver_injury, von_willebrand_disease
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V17-menopause-thm-atcd-tvp — Ménopause symptomatique, THM souhaité, antécédent de TVP

**Situation.** Femme de 53 ans ménopausée, bouffées de chaleur, souhaite un THM, utérus en place, antécédent de thrombose veineuse profonde.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [reco] `GY-THM-TYPE-001` (branche 0) : Type de THM selon la présence de l'utérus (recommandation de la source) ; aucune molécule ni dose proposée. — Utérus présent : THM combiné (œstrogène et progestatif).
- [reco] `GY-THM-VTE-001` : Recommandation de la source : préférer la voie transdermale à la voie orale.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : GY-MENO-DIAG-001, GY-SGUM-URO-001, GY-THM-CV-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : breast_cancer_history_or_high_risk, history_chd_or_stroke, otherwise_healthy
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V18-saignement-thm — Saignement non programmé sous THM continu combiné, endomètre 6 mm

**Situation.** Femme de 57 ans sous THM continu combiné depuis 2 ans, saignement non programmé, endomètre à 6 mm.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [alerte] `GY-THM-SAIGN-001` : ALERTE : saignement non programmé au-delà des délais où il est attendu sous THM ; la source demande un avis médical rapide et renvoie aux recommandations sur le cancer de l'endomètre.
- [reco] `GY-THM-ECHO-001` (branche 1) : Saignement non programmé sous THM : évaluer les facteurs de risque de cancer de l'endomètre, le profil du saignement, le type et la dose du THM ; examen pelvien et abdominal, frottis, recherche d'infection basse, échographie ; examen de première intention : échographie endovaginale ; vérifier l'observance et la durée du progestatif ; sans facteur de risque, ajustement du progestatif possible avant exploration, THM poursuivi pendant le bilan. — Continu combiné, endomètre > 4 mm : anormal, exploration de l'endomètre (biopsie à l'aveugle en consultation ou hystéroscopie avec prélèvement) ; prélèvement insuffisant : hystéroscopie ; hyperplasie atypique ou cancer : sevrage du THM et avis spécialisé urgent.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V19-hpv-positif — Test HPV positif à 35 ans, cytologie réflexe ASC-US

**Situation.** Femme de 35 ans, dépistage du col : test HPV positif, cytologie réflexe ASC-US.

**Phase** : None ; **3 élément(s) affiché(s)**.

- [reco] `ON-CCU-COLPO-001` : Recommandation de la source : rappel de la patiente pour colposcopie.
- [reco] `ON-CCU-DEP-001` (branche 1) : Dépistage du cancer du col : modalités de la HAS selon l'âge (programme national). — À partir de 30 ans : test HPV en dépistage primaire (3 ans après la dernière cytologie normale, puis tous les 5 ans si négatif).
- [reco] `ON-CCU-HPVPOS-001` : Recommandation de la source : examen cytologique réflexe après un test HPV positif.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V20-contraception-migraine-aura — Demande de pilule combinée chez une femme migraineuse avec aura

**Situation.** Femme de 22 ans, migraine avec aura, demande une pilule œstroprogestative.

**Phase** : None ; **1 élément(s) affiché(s)**.

- [reco] `GY-CONTRA-INIT-001` : Consultation de contraception structurée (information complète, choix de la femme, support d'aide à la décision), expliquant les effets indésirables ; si une forme orale œstroprogestative est choisie : lévonorgestrel ou norgestimate en première intention (grade A) ; schémas étendus ou continus possibles ; implant à l'étonogestrel et DIU proposés comme méthodes de longue durée ; initiation en « quickstart » possible après information : absence de grossesse vérifiée, méthode barrière associée pendant 7 jours, métrorragies possibles pendant la première plaquette ; conseil sur le préservatif et les IST.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V21-cystite-simple — Cystite simple chez une femme de 30 ans

**Situation.** Femme de 30 ans non enceinte, brûlures mictionnelles et pollakiurie, sans facteur de risque de complication.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [reco] `GY-CYST-001` (branche 1) : Cystite : diagnostic sur les signes urinaires bas (brûlures, pollakiurie, impériosités) sans pertes vaginales ; bandelette urinaire ; ni fluoroquinolone ni céfixime en probabiliste ; bactériurie asymptomatique : ni dépistage ni traitement hors situations particulières. — Cystite simple : fosfomycine-trométamol en dose unique en première intention, pivmécillinam pendant 5 jours en deuxième ; ni fluoroquinolone ni nitrofurantoïne ; ECBU si aucune des deux n'est possible.
- [reco] `GY-ENDO-SUSP-001` : Au moins un signe ou symptôme listé par l'ESHRE : envisager le diagnostic d'endométriose.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : GY-ENDO-SUSP-001
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V22-igh — Infection génitale haute probable

**Situation.** Femme de 24 ans, douleur pelvienne, douleur à la mobilisation utérine, fièvre 38,4 °C, sans signe de gravité.

**Phase** : None ; **3 élément(s) affiché(s)**.

- [reco] `GY-IGH-ATB-001` (branche indéterminée) : Traitement antibiotique indiqué dès que le diagnostic clinique d'IGH est probable, après les prélèvements microbiologiques ; en externe pour les IGH simples ; mêmes protocoles en cas d'infection par le VIH ; protocoles alternatifs notamment en cas d'allergie. Schémas et posologies : voir la source (tableaux 1 et 2) ; aucune molécule ni dose proposée par le moteur.
- [reco] `GY-IGH-BILAN-001` : IGH suspectée : examen clinique pelvien (douleur annexielle, douleur à la mobilisation utérine) ; NFS et CRP ; prélèvements de l'endocol sous spéculum (et des collections en cas d'intervention) ; échographie pelvienne pour rechercher une forme compliquée ou un diagnostic différentiel, TDM abdomino-pelvienne injectée en cas de difficulté diagnostique. NFS ou CRP normales et microbiologie négative n'éliminent pas le diagnostic. Pas de sérologie Chlamydia ; pas de cœlioscopie dans le seul but du diagnostic positif.
  - divergence : OMS 2021 (IST symptomatiques) : chez la femme sexuellement active avec douleur abdominale basse, douleur à la mobilisation cervicale OU sensibilité abdominale basse à l'examen bimanuel -> traitement de l'infection pelvienne le jour même et réévaluation à 3 jours (S3-13, S3-14) ; le CNGOF retient la douleur annexielle provoquée ou la douleur à la mobilisation utérine et une réévaluation entre 3 et 5 jours.
- [critère] `GY-IGH-DIAG-001` (branche 0) : Douleur pelvienne avec douleur annexielle provoquée ou douleur à la mobilisation utérine : signe clinique permettant le diagnostic positif d'infection génitale haute (ce n'est pas un diagnostic posé par le moteur). — Signes associés présents (fièvre, leucorrhées ou métrorragies) : ils renforcent le diagnostic clinique.
  - divergence : OMS 2021 (IST symptomatiques) : chez la femme sexuellement active avec douleur abdominale basse, douleur à la mobilisation cervicale OU sensibilité abdominale basse à l'examen bimanuel -> traitement de l'infection pelvienne le jour même et réévaluation à 3 jours (S3-13, S3-14) ; le CNGOF retient la douleur annexielle provoquée ou la douleur à la mobilisation utérine et une réévaluation entre 3 et 5 jours.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : GY-IGH-ATB-001
- Posologies affichées : aucune ; retenues : GY-IGH-ATB-001
- Informations obligatoires manquantes : antibiotic_allergy_history
- Données déduites par implication : pelvic_tenderness
- Questions liées proposées : aucune

## V23-infertilite-couple — Infertilité depuis 18 mois, femme de 37 ans, oligospermie

**Situation.** Couple, femme de 37 ans, 18 mois sans grossesse, cycles réguliers, spermogramme : concentration 3 M/mL.

**Phase** : None ; **3 élément(s) affiché(s)**.

- [reco] `PM-INF-FEMME-001` (branche 2) : Bilan féminin : progestérone en milieu de phase lutéale pour confirmer l'ovulation même si les cycles sont réguliers (contrôle si elle n'indique pas d'ovulation) ; pas de courbe de température ; prolactine seulement si trouble ovulatoire, galactorrhée ou adénome hypophysaire ; TSH seulement si signes de dysthyroïdie ; AMH ou compte des follicules antraux pour prédire la réponse ovarienne en AMP, pas la grossesse spontanée ; pas d'hystéroscopie sans suspicion d'anomalie utérine (hystérosonographie si suspicion) ; statut rubéole (vaccination si non immune, pas de grossesse pendant 1 mois) ; frottis à jour ; Chlamydia avant tout geste endo-utérin ; maladie cœliaque à rechercher si infertilité inexpliquée ; pas de test post-coïtal. — Sans comorbidité pelvienne : hystérosalpingographie (ou HyCoSy selon l'expertise) pour la perméabilité tubaire.
- [reco] `PM-INF-ORIENT-001` (branche 0) : Difficulté à concevoir : recevoir le couple ensemble ; évaluation initiale (mode de vie, histoire sexuelle) ; plus de 80 % des couples conçoivent en 1 an (femme de moins de 40 ans, rapports réguliers), la moitié des autres la deuxième année ; la fertilité baisse avec l'âge ; rapports tous les 2 à 3 jours ; arrêt du tabac, alcool limité, IMC (≥ 30 : délai plus long ; < 18,5 avec troubles du cycle : prise de poids) ; médicaments et toxiques (agonistes du GLP-1, testostérone, cannabis, stéroïdes anabolisants) ; exposition professionnelle ; information sur les IST ; acide folique. — 36 ans ou plus, ou cause connue ou suspectée chez l'un des partenaires : orientation d'emblée vers une consultation spécialisée ; traitement à venir pouvant altérer la fertilité (cancer) : orientation accélérée.
- [reco] `PM-INF-SPERME-001` (branche 2) : Spermogramme : valeurs de référence de l'OMS (volume ≥ 1,4 mL, concentration ≥ 16 millions/mL, nombre total ≥ 39 millions, mobilité totale ≥ 42 %, progressive ≥ 30 %, vitalité ≥ 54 %, formes typiques ≥ 4 %) ; pas de recherche systématique d'anticorps anti-spermatozoïdes ni de fragmentation de l'ADN ; pas d'androgènes ni d'antioxydants pour améliorer le sperme ; varicocèle clinique avec anomalies : traitement chirurgical ou radiologique à envisager. — Concentration persistante < 5 millions/mL : caryotype à envisager ; contrôle, puis examen des bourses et dosages de testostérone et gonadotrophines si deux spermogrammes sont anormaux.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : PM-INF-FIV-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : unexplained_infertility
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V24-sopk-infertilite — SOPK avec infertilité anovulatoire et hirsutisme

**Situation.** Femme de 29 ans, SOPK diagnostiqué, IMC 31, hirsutisme, infertilité par anovulation, pas encore d'induction.

**Phase** : None ; **3 élément(s) affiché(s)**.

- [reco] `GY-SOPK-BILAN-001` : SOPK : profil lipidique et statut glycémique au diagnostic (HGPO 75 g = test le plus précis, quel que soit l'IMC), statut glycémique réévalué tous les 1 à 3 ans selon les facteurs de risque, pression artérielle chaque année et en projet de grossesse ou de traitement de l'infertilité.
- [reco] `GY-SOPK-TTT-001` (branche 0) : SOPK : mode de vie (alimentation, activité physique, stratégies comportementales) pour toutes, sans stigmatisation du poids ; COC pour l'hirsutisme et les cycles irréguliers (pas d'avantage aux fortes doses d'éthinylestradiol, éthinylestradiol 35 µg-acétate de cyprotérone en deuxième intention) ; protection endométriale (progestatifs) ; information sur le risque d'hyperplasie et de cancer de l'endomètre ; dépistage de la dépression et de l'anxiété, de l'apnée du sommeil ; traitements anti-obésité possibles en complément (contraception sous agonistes du GLP-1). — Hirsutisme : COC en première intention ; anti-androgènes avec contraception efficace si réponse insuffisante après au moins 6 mois de COC ou de traitements cosmétiques (risque de sous-virilisation d'un fœtus masculin) ; acétate de cyprotérone à forte dose déconseillé (méningiome).
  - posologie `DOSE-SOPK-AA-001` : « When prescribing anti-androgens, based on general population recommendations, healthcare professionals should consider that • Spironolactone at 25-100 mg/day appears to have lower risks of adverse effects. • Cyproterone acetate at doses ≥ 10 mg is not advised due to an increased risk including for meningioma. • Finasteride has an increased risk of liver toxicity. • Flutamide and bicalutamide have an increased risk of severe liver toxicity. • The relatively limited evidence on anti-androgens in PCOS needs to be appreciated with small numbers of studies and limited numbers of participants. »
- [reco] `PM-SOPK-OVU-001` (branche 0) : SOPK et infertilité anovulatoire : grossesse souvent possible ; préparation préconceptionnelle (poids, tension, tabac, alcool, alimentation, acide folique à dose plus forte si IMC > 30) ; vitamines prénatales avec l'induction ; grossesse éliminée avant toute induction ; perméabilité tubaire à discuter ; produits hors AMM à expliquer. — Première intention : létrozole (pas en cas de grossesse possible), plutôt que le citrate de clomifène ; metformine seule moins efficace ; clomifène : risque de grossesse multiple, surveillance échographique.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : DOSE-SOPK-AA-001
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V25-endometriose-desir — Endométriose stade I-II, désir de grossesse, imagerie de première intention

**Situation.** Femme de 31 ans, endométriose confirmée stade rASRM I-II, douleurs, désir de grossesse, échographie endovaginale de première intention.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [reco] `GY-ENDO-IMG-001` (branche 0) : Examen d'imagerie : information détaillée, consentement oral recueilli avant et pendant l'examen et retirable à tout moment, déshabillage limité, respect de la dignité, résultats expliqués ; vigilance sur les violences sexuelles ; échographie normale : ne pas conclure à l'absence d'endométriose superficielle ; doppler couleur pour l'endométriome ; IRM selon O-RADS si doute sur une masse annexielle ; recherche d'hydrosalpinx, d'atteinte urinaire (dilatation pyélocalicielle) et d'adénomyose ; compte rendu standardisé. — Première intention : échographie endovaginale par un praticien formé (analyse compartimentale, reins) ; elle n'élimine pas une atteinte des ligaments utérosacrés, des paramètres ou extra-pelvienne, ni une endométriose superficielle ; échographie 3D non systématique.
- [reco] `PM-ENDO-FERT-001` (branche 0) : Endométriose et désir de grossesse : pas de suppression ovarienne, ni de traitement hormonal postopératoire dans le seul but de la fertilité, ni de pentoxifylline, d'anti-inflammatoires ou de létrozole hors induction ; décision chirurgicale selon la douleur, l'âge, les antécédents et la réserve ovarienne ; FIV si trompes altérées, facteur masculin, EFI bas ou échec ; pas d'agoniste prolongé ni de chirurgie systématique de l'endométriome avant FIV (chirurgie pour la douleur ou l'accès aux follicules) ; préservation de la fertilité à discuter si atteinte ovarienne étendue ; grossesse non conseillée dans le but de traiter l'endométriose. — Stade rASRM I-II : cœlioscopie opératoire possible (plus de grossesses évolutives) ; IIU avec stimulation plutôt qu'expectative ; pas de chirurgie systématique avant FIV.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : GY-ENDO-ADO-TTT-001, GY-ENDO-TTT-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : adolescent
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V26-cancer-col-ib1 — Cancer du col IB1 à bas risque, sans emboles, désir de fertilité

**Situation.** Femme de 30 ans, cancer du col IB1 à bas risque, sans emboles, souhaite préserver sa fertilité.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [alerte] `ON-COL-001` (branche 1) : Cancer du col : traitement débuté dans les 3 mois suivant le diagnostic histologique ; IRM lombo-pelvienne avec diffusion pour la stadification ; examen clinique en consultation ; décision en RCP ; hystérectomie élargie par laparotomie (pas de voie mini-invasive) ; conservation ovarienne en cas de chirurgie exclusive ; ganglion sentinelle avec curage pelvien (sentinelle seul possible pour les équipes entraînées) ; extemporané ganglionnaire positif : pas d'hystérectomie. — IB1 à bas risque : TEP-TDM ; conisation diagnostique ; hystérectomie simple extra-fasciale, pas élargie aux paramètres.
- [reco] `ON-COL-FERT-001` (branche 2) : Préservation de la fertilité : critères initiaux à respecter ; pas de chimiothérapie néoadjuvante pour rendre possible un traitement conservateur ; après trachélectomie, pas d'hystérectomie complémentaire systématique une fois le projet parental terminé ; transposition ovarienne non recommandée si adénocarcinome ou atteinte lombo-aortique. — IB1 sans emboles : trachélectomie simple plutôt qu'élargie, de préférence par voie vaginale ; pas de recommandation sur le cerclage.

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : aucune
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V27-jumeaux-ttts — Grossesse gémellaire monochoriale biamniotique, STT stade II à 20 SA

**Situation.** 20+0 SA, jumeaux monochoriaux biamniotiques, syndrome transfuseur-transfusé stade II de Quintero.

**Phase** : antenatal ; **4 élément(s) affiché(s)**.

- [alerte] `OB-GEM-STT-001` (branche 0) : Grossesse monochoriale avec syndrome transfuseur-transfusé ou discordance de liquide : prise en charge en centre de médecine fœtale ; stadification de Quintero ; après traitement, échographie hebdomadaire puis tous les 15 jours après résolution. — Stades II à IV : traitement par laser (grade A) ; sans laser disponible, amnioréductions répétées acceptables après 26 SA.
- [reco] `OB-GEM-SUIVI-001` (branche 2) : Grossesse gémellaire : datation idéalement avant 13+6 SA sur la plus grande LCC (après 14 SA, périmètre céphalique du plus grand ; FIV : âge embryonnaire et date de transfert) ; étiquetage des jumeaux fiable et documenté ; dépistage de la trisomie 21 au premier trimestre (ADN libre circulant dès 10 SA, sinon test combiné) ; échographie morphologique vers 20 SA (18-22) ; longueur cervicale mesurée à l'échographie morphologique. — Monochoriale biamniotique : échographie toutes les 2 semaines à partir de 16 SA pour dépister à temps un syndrome transfuseur-transfusé ; évaluation cardiaque fœtale.
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : OB-MFIU-GEM-001
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified, twin_single_fetal_death
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V28-agression-sexuelle — Agression sexuelle il y a 24 h

**Situation.** Femme de 26 ans, agression sexuelle il y a 24 heures, non enceinte.

**Phase** : None ; **1 élément(s) affiché(s)**.

- [alerte] `GY-AGRSEX-001` (branche 0) : Agression sexuelle : soutien de première ligne ; anamnèse complète (délai, type d'agression) et examen de la tête aux pieds, organes génitaux compris ; contraception d'urgence jusqu'à 5 jours (lévonorgestrel, sinon DIU au cuivre) ; au-delà ou grossesse issue du viol : IVG proposée selon la loi ; prophylaxie de Chlamydia, gonocoque, Trichomonas et syphilis selon les recommandations nationales ; vaccination contre l'hépatite B sans immunoglobulines (sérologie avant) ; informations écrites ; pas de débriefing psychologique ; attente vigilante 1 à 3 mois, TCC ou EMDR si stress post-traumatique ou incapacité. — Dans les 72 heures : prophylaxie post-exposition au VIH à discuter (décision partagée, risque, limites) et à débuter le plus tôt possible, dépistage et conseil, suivi, observance.
  - posologie `DOSE-AGRSEX-LNG-001` : « Health-care providers should offer levonorgestrel, if available. A single dose of 1.5 mg is recommended, since it is as effective as two doses of 0.75 mg given 12–24 hours apart. »

**Contrôle**

- Attendus non déclenchés : GY-CU
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : GY-CU-001
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : DOSE-AGRSEX-LNG-001
- Informations obligatoires manquantes : unprotected_sex
- Données déduites par implication : aucune
- Questions liées proposées : unprotected_sex

## V29-adolescente — Adolescente de 14 ans, première consultation, non vaccinée HPV

**Situation.** Adolescente de 14 ans, première consultation de santé reproductive, vaccination HPV non faite.

**Phase** : None ; **2 élément(s) affiché(s)**.

- [reco] `GY-ADO-001` : Adolescente : première consultation de santé reproductive entre 13 et 15 ans ; accueil adapté ; information sur la confidentialité et ses limites ; temps d'échange seule avec le professionnel ; pas d'examen pelvien interne sauf symptômes, dépistage du col après l'adolescence ; expliquer l'examen et recueillir l'accord (examen possible lors d'une autre visite) ; décision partagée en associant les parents si l'adolescente le souhaite ; éducation sur les premières règles et la durée normale des cycles ; date des dernières règles et profil des cycles à chaque consultation (repérage précoce des anomalies).
- [reco] `GY-HPV-VAC-001` (branche 2) : Vaccination HPV : prévention du cancer du col dans une stratégie globale (dépistage, information) ; vaccins bivalent, quadrivalent et nonavalent comparables pour le col ; même vaccin pour toutes les doses si possible ; sûrs, y compris chez les immunodéprimées ; contre-indiqués après allergie grave à une dose ou à un composant ; non recommandés pendant la grossesse (dose suivante reportée, pas d'interruption si vaccination par erreur) ; allaitement possible ; 15 minutes d'observation assise ; schémas dans le registre des posologies. — 9 à 14 ans : cible prioritaire, avant le début de la vie sexuelle.
  - posologie `DOSE-HPV-2D-001` : « Two-dose schedule. The current evidence supports the recommendation that a 2-dose schedule be used in the primary target group from 9 years of age and for all older age groups for which HPV vaccines are licensed. The minimum interval between first and second dose is 6 months. A 12-month schedule results in higher GMTs and is suggested for programmatic and efficiency reasons. »
  - posologie `DOSE-HPV-1D-001` : « Alternative single-dose schedule. As an off-label option, a single-dose schedule can be used in girls and boys aged 9–20 years. »

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : aucune
- Posologies affichées : DOSE-HPV-2D-001, DOSE-HPV-1D-001
- Informations obligatoires manquantes : aucune
- Données déduites par implication : aucune
- Questions liées proposées : aucune

## V30-valve-mecanique-avk — Valve mécanique sous AVK à 10 SA

**Situation.** Femme porteuse d'une valve mécanique, sous antivitamine K, 10+0 SA, cardiopathie classée mWHO III.

**Phase** : antenatal ; **4 élément(s) affiché(s)**.

- [alerte] `OB-CARDIO-VALVE-001` (branche 0) : Valve mécanique : plan d'anticoagulation écrit avant la grossesse ou dès sa découverte (poursuite des AVK ou relais par HBPM curative au premier trimestre), suivi par l'équipe « cœur et grossesse » ; arrêt des AVK et relais par HBPM curative ou HNF IV à la 36e semaine ou 2 semaines avant la naissance programmée ; naissance planifiée pour une anticoagulation péripartum sûre ; travail sous AVK ou moins de 2 semaines après leur arrêt : césarienne ; reprise des anticoagulants oraux 7 à 14 jours après l'accouchement ; projet de remplacement valvulaire chez une jeune femme : bioprothèse de préférence. — Sous AVK : INR chaque semaine ou au moins toutes les 2 semaines ; poursuite des AVK aux 2e et 3e trimestres jusqu'à 36 SA à envisager si le risque thrombotique est élevé.
- [reco] `OB-CARDIO-MWHO-001` (branche 1) : Cardiopathie : évaluation du risque par la classification mWHO 2.0 ; échocardiographie en première intention devant tout signe nouveau ; accouchement par voie vaginale dans la plupart des cas, pas de déclenchement systématique avant 39 SA si la cardiopathie est stable ; radiations limitées au minimum ; IEC, ARA2, ARNI, antialdostérones, ivabradine et inhibiteurs de SGLT2 contre-indiqués pendant la grossesse. — Classes II-III et III : évaluation et prise en charge par l'équipe « cœur et grossesse » avant, pendant et après la grossesse ; contraception individualisée (y compris d'urgence).
- [rappel] `OB-IU-DEP-001` (branche indéterminée) : Dépistage de la colonisation urinaire gravidique : bandelette urinaire chaque mois du 4e au 8e mois ; ECBU d'emblée chez les patientes à haut risque (uropathie connue, diabète, antécédent de cystite récidivante) et en cas de bandelette positive.
- [rappel] `OB-SYPH-VHB-DEP-001` : Sérologie syphilitique et/ou antigène HBs non documentés pour cette grossesse : examens obligatoires de la première consultation (HAS), à réaliser au moins une fois et le plus tôt possible pendant la grossesse (OMS), même en cas de test antérieur (CDC).

**Contrôle**

- Attendus non déclenchés : aucun
- Déclenchements non attendus : aucun
- Règles indéterminées (données manquantes) : aucune
- Règles affichées avec branche indéterminée : OB-IU-DEP-001
- Posologies affichées : aucune
- Informations obligatoires manquantes : bleeding_risk_identified
- Données déduites par implication : aucune
- Questions liées proposées : aucune

