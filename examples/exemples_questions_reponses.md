# Exemples de questions et de réponses réelles

Généré par `scripts/make_examples.py` à partir de la base `data/kb`. Chaque réponse est produite par le moteur, sans retouche. Le champ « ancrage » indique que le contrôle automatique a vérifié que chaque mot de la réponse provient du document.

## Source d'une pathologie

**Question :** Quelle société savante pour le diabète gestationnel ?

*statut : ok · intention : entry_search · ancrage : vérifié*

```text
**Diabète gestationnel** — OB-21 · Obstétrique · section OB-D · p. 8
- Sources principales : CNGOF · SFD · IADPSG · ADA
- Sources complémentaires : OMS · FIGO · ACOG · NICE
- Dénominations : CNGOF = Collège national des gynécologues et obstétriciens français ; SFD = Société francophone du diabète ; IADPSG = International Association of the Diabetes and Pregnancy Study Groups ; ADA = American Diabetes Association ; OMS = Organisation mondiale de la santé (WHO) ; FIGO = International Federation of Gynecology and Obstetrics ; ACOG = American College of Obstetricians and Gynecologists ; NICE = National Institute for Health and Care Excellence

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 8
```

## Documents à consulter

**Question :** Quels documents pour la prééclampsie ?

*statut : ok · intention : entry_search · ancrage : vérifié*

```text
**Prééclampsie, éclampsie et HELLP syndrome** — OB-20 · Obstétrique · section OB-D · p. 8
- Documents de référence indiqués :
  1. ● ISSHP – 2021 recommendations (Magee, 2022)
  2. ● ACOG PB 222 – Gestational Hypertension and Preeclampsia (2020, réaffirmé 2026)
  3. ● FIGO – Initiative on pre-eclampsia : first-trimester screening and prevention (Poon, 2019)
  4. ● RFE SFAR/CNGOF/SFMP/SFNN – Prise en charge multidisciplinaire des formes graves de prééclampsie (2009)
  5. ● OMS – Recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011)
  6. ▲ ISUOG – Consensus statement on maternal hemodynamic assessment (2025)

Légende du document :
▲ Document publié ou mis à jour entre 2024 et 2026, dont l’existence a été vérifiée lors de la rédaction (octobre 2026) : 96 documents.
● Référence classique : titre et année issus des sources habituelles, à reconfirmer (version en vigueur, remplacement éventuel).

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 8
```

## Fiche par identifiant

**Question :** OB-20

*statut : ok · intention : entry_id · ancrage : vérifié*

```text
**Prééclampsie, éclampsie et HELLP syndrome** — OB-20 · Obstétrique · section OB-D · p. 8
- Sources principales : ISSHP · CNGOF · SFAR · FIGO
- Sources complémentaires : ACOG · NICE · FMF · OMS · ISUOG
- Dénominations : ISSHP = International Society for the Study of Hypertension in Pregnancy ; CNGOF = Collège national des gynécologues et obstétriciens français ; SFAR = Société française d’anesthésie et de réanimation ; FIGO = International Federation of Gynecology and Obstetrics ; ACOG = American College of Obstetricians and Gynecologists ; NICE = National Institute for Health and Care Excellence ; FMF = Fetal Medicine Foundation ; OMS = Organisation mondiale de la santé (WHO) ; ISUOG = International Society of Ultrasound in Obstetrics and Gynecology
- Documents de référence indiqués :
  1. ● ISSHP – 2021 recommendations (Magee, 2022)
  2. ● ACOG PB 222 – Gestational Hypertension and Preeclampsia (2020, réaffirmé 2026)
  3. ● FIGO – Initiative on pre-eclampsia : first-trimester screening and prevention (Poon, 2019)
  4. ● RFE SFAR/CNGOF/SFMP/SFNN – Prise en charge multidisciplinaire des formes graves de prééclampsie (2009)
  5. ● OMS – Recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011)
  6. ▲ ISUOG – Consensus statement on maternal hemodynamic assessment (2025)
- Périmètre indiqué : prédiction (FMF), prévention (aspirine, calcium), sulfate de magnésium, terme d’extraction, post-partum
- Priorité : P1

Légende du document :
▲ Document publié ou mis à jour entre 2024 et 2026, dont l’existence a été vérifiée lors de la rédaction (octobre 2026) : 96 documents.
● Référence classique : titre et année issus des sources habituelles, à reconfirmer (version en vigueur, remplacement éventuel).
P1 Cœur de base : fréquent et/ou grave, à ingérer en premier (66 entrées).

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 8
```

## Priorité

**Question :** Quelle est la priorité de l'endométriose ?

*statut : ok · intention : entry_search · ancrage : vérifié*

```text
**Endométriose** — GY-16 · Gynécologie · section GY-B · p. 19
- Priorité : P1

Légende du document :
P1 Cœur de base : fréquent et/ou grave, à ingérer en premier (66 entrées).

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 19
```

## Définition d'une société

**Question :** Que signifie ESHRE ?

*statut : ok · intention : society · ancrage : vérifié*

```text
**ESHRE** : European Society of Human Reproduction and Embryology — portée : Europe
- Types de documents / usage indiqués : Guidelines et good practice recommendations (infertilité, PMA, endométriose, FCS à répétition, IOP)
- Citée dans 33 entrées : source principale pour 28, complémentaire pour 5

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 39
```

## Couverture d'une société

**Question :** Pour quelles pathologies la HAS est-elle source principale ?

*statut : ok · intention : society · ancrage : vérifié*

```text
**HAS** est citée dans 36 entrées : source principale pour 35, complémentaire pour 1.

Source principale :
• OB-01 · Consultation préconceptionnelle et prévention primaire (P2, p. 5)
• OB-02 · Suivi de la grossesse normale (P1, p. 5)
• OB-04 · Nutrition, prise de poids, supplémentation et activité physique (P2, p. 5)
• OB-05 · Vaccination et prévention des infections pendant la grossesse (P2, p. 5)
• OB-06 · Tabac, alcool, cannabis, opioïdes et autres addictions (P2, p. 5)
• OB-08 · Dépistage de la trisomie 21 et des aneuploïdies (P1, p. 6)
• OB-36 · Obésité et chirurgie bariatrique (P2, p. 10)
• OB-37 · Santé mentale périnatale (P1, p. 10)
• OB-38 · Violences, précarité et vulnérabilités (P2, p. 10)
• OB-40 · Infection à cytomégalovirus (CMV) (P1, p. 10)
• OB-41 · Toxoplasmose (P2, p. 10)
• OB-44 · Syphilis et grossesse (P1, p. 11)
• OB-47 · Streptocoque B, infection intra-amniotique et infections néonatales précoces (P1, p. 11)
• OB-54 · Grossesse prolongée et terme de la naissance (P2, p. 12)
• OB-57 · Menace d’accouchement prématuré (P1, p. 13)
• OB-61 · Travail et accouchement normal (P1, p. 13)
• OB-63 · Déclenchement du travail (P1, p. 13)
• OB-68 · Césarienne (P1, p. 14)
• OB-77 · Suites de couches et sortie de maternité (P2, p. 15)
• OB-78 · Allaitement maternel (P2, p. 15)
• OB-80 · Rééducation périnéale et plancher pelvien du post-partum (P3, p. 16)
• OB-82 · Nouveau-né à risque en suites de naissance (P3, p. 16)
• OB-83 · Mort fœtale in utero et deuil périnatal (P2, p. 16)
• OB-84 · Organisation des soins périnatals (P3, p. 16)
• GY-16 · Endométriose (P1, p. 19)
• GY-22 · Infections sexuellement transmissibles : dépistage, diagnostic, traitement (P1, p. 19)
• GY-23 · Infection à HPV, condylomes et lésions associées (P2, p. 20)
• GY-25 · Contraception hormonale (P1, p. 20)
• GY-26 · Contraception intra-utérine et implants (LARC) (P2, p. 20)
• GY-27 · Contraception d’urgence et situations particulières (P2, p. 20)
… et 5 autres entrées (liste complète dans les données JSON).

Source complémentaire :
• GY-21 · Infections génitales hautes et abcès tubo-ovarien (P2, p. 19)

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 5, 6, 10, 11, 12, 13, …
```

## Sociétés par portée

**Question :** Quelles sociétés tunisiennes sont citées ?

*statut : ok · intention : society_scope · ancrage : vérifié*

```text
3 sociétés et organismes ont pour portée « Tunisie » dans le glossaire (annexe F) :
• MSP-TN : Ministère de la Santé (Tunisie) — Protocoles nationaux, programmes de périnatalité et de dépistage
• ONFP : Office national de la famille et de la population — Planification familiale, contraception, IVG médicamenteuse
• STGO : Société tunisienne de gynécologie obstétrique — Consensus et recommandations nationales (disponibilité à vérifier)

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 38
```

## Portée et sujet

**Question :** Quelles sociétés françaises pour la ménopause ?

*statut : ok · intention : entry_search · ancrage : vérifié*

```text
Plusieurs entrées correspondent à la question :

**Ménopause, périménopause et traitement hormonal** — GY-32 · Gynécologie · section GY-E · p. 21
- Sources principales : CNGOF · GEMVi · IMS · NICE
- Sources complémentaires : Menopause Society · EMAS · Endocrine Society
- Parmi ces sociétés, portée « France » dans le glossaire : CNGOF · GEMVi

**Syndrome génito-urinaire de la ménopause** — GY-33 · Gynécologie · section GY-E · p. 21
- Sources principales : CNGOF · GEMVi · ISSWSH
- Sources complémentaires : Menopause Society · NICE · EMAS
- Parmi ces sociétés, portée « France » dans le glossaire : CNGOF · GEMVi

**Suites de cancer, soins de support et ménopause induite** — ON-15 · Oncologie gynécologique et sénologie · section ON-C · p. 26
- Sources principales : ESGO · CNGOF · GEMVi
- Sources complémentaires : ASCO · IMS
- Parmi ces sociétés, portée « France » dans le glossaire : CNGOF · GEMVi

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 21, 26
```

## Sigle que le document ne définit pas

**Question :** Quelle société pour la GEU ?

*statut : ok · intention : abbreviation · ancrage : vérifié*

```text
« GEU » n'est défini ni dans le glossaire ni dans un titre de fiche ; le document l'emploie dans 4 passages :
• GY-42 · Douleur pelvienne aiguë et urgences gynécologiques — périmètre : « torsion, GEU rompue, abcès, kyste hémorragique, syndrome d’hyperstimulation »
• PM-09 · Complications de l’AMP — périmètre : « SHO, complications de la ponction, grossesses multiples, GEU/hétérotopique, risques obstétricaux après AMP »
• Annexe A · GEU (France) — thème : « GEU (France) »
• Annexe A · GEU (France) — référence à privilégier : « CNGOF – GEU tubaire (mise à jour 2024) et GEU non tubaires (2025) »

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 22, 28, 31
```

## Version à privilégier

**Question :** Quelle version privilégier pour NICE fertilité ?

*statut : ok · intention : version · ancrage : vérifié*

```text
**Infertilité (Royaume-Uni)** (annexe A, p. 31)
- Ancienne référence : NICE CG156 – Fertility problems (2013)
- Référence à privilégier : NICE NG257 – Fertility problems : assessment and treatment (31 mars 2026)
- Statut indiqué : Vérifié

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 31
```

## Légende

**Question :** Que signifie ▲ ?

*statut : ok · intention : note · ancrage : vérifié*

```text
**Légende** (p. 4)
▲ Document publié ou mis à jour entre 2024 et 2026, dont l’existence a été vérifiée lors de la rédaction (octobre 2026) : 96 documents.

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 4
```

## Licence

**Question :** Quelles sont les règles de licence pour l'OMS ?

*statut : ok · intention : note · ancrage : vérifié*

```text
**Pratiques conseillées** (p. 35)
OMS : documents en général publiés sous licence Creative Commons BY-NC-SA 3.0 IGO (usage non commercial) ; NICE et HAS : licences de réutilisation propres, à lire attentivement avant un usage commercial.

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 35
```

## Dénombrement

**Question :** Combien de pathologies et de sociétés savantes contient le document ?

*statut : ok · intention : count · ancrage : vérifié*

```text
Le document recense 169 entrées réparties en 22 sections et 5 parties (sommaire, p. 2) ; le glossaire définit 162 sociétés et organismes.

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 2
```

## Liste filtrée

**Question :** Liste des pathologies de priorité 1 en oncologie gynécologique

*statut : ok · intention : list · ancrage : vérifié*

```text
8 entrées correspondent au filtre (partie 3 — Oncologie gynécologique et sénologie, priorité P1) :

• ON-01 · Dépistage du cancer du col et vaccination HPV (P1, p. 24)
• ON-02 · Lésions précancéreuses du col (CIN, AIS) et colposcopie (P1, p. 24)
• ON-03 · Cancer du col de l’utérus (P1, p. 24)
• ON-04 · Cancer de l’endomètre (P1, p. 24)
• ON-06 · Cancer de l’ovaire, de la trompe et du péritoine (P1, p. 24)
• ON-09 · Maladie trophoblastique gestationnelle (P1, p. 25)
• ON-11 · Cancer du sein : dépistage, diagnostic, traitement et surveillance (P1, p. 25)
• ON-14 · Préservation de la fertilité en oncologie (onco-fertilité) (P1, p. 26)

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 24, 25, 26
```

## Question clinique (le document n'a pas de contenu clinique)

**Question :** Quelle est la dose d'aspirine pour prévenir la prééclampsie ?

*statut : ok · intention : entry_search · ancrage : vérifié*

```text
**Prééclampsie, éclampsie et HELLP syndrome** — OB-20 · Obstétrique · section OB-D · p. 8
- Sources principales : ISSHP · CNGOF · SFAR · FIGO
- Sources complémentaires : ACOG · NICE · FMF · OMS · ISUOG
- Dénominations : ISSHP = International Society for the Study of Hypertension in Pregnancy ; CNGOF = Collège national des gynécologues et obstétriciens français ; SFAR = Société française d’anesthésie et de réanimation ; FIGO = International Federation of Gynecology and Obstetrics ; ACOG = American College of Obstetricians and Gynecologists ; NICE = National Institute for Health and Care Excellence ; FMF = Fetal Medicine Foundation ; OMS = Organisation mondiale de la santé (WHO) ; ISUOG = International Society of Ultrasound in Obstetrics and Gynecology
- Documents de référence indiqués :
  1. ● ISSHP – 2021 recommendations (Magee, 2022)
  2. ● ACOG PB 222 – Gestational Hypertension and Preeclampsia (2020, réaffirmé 2026)
  3. ● FIGO – Initiative on pre-eclampsia : first-trimester screening and prevention (Poon, 2019)
  4. ● RFE SFAR/CNGOF/SFMP/SFNN – Prise en charge multidisciplinaire des formes graves de prééclampsie (2009)
  5. ● OMS – Recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011)
  6. ▲ ISUOG – Consensus statement on maternal hemodynamic assessment (2025)
- Périmètre indiqué : prédiction (FMF), prévention (aspirine, calcium), sulfate de magnésium, terme d’extraction, post-partum
- Priorité : P1

Légende du document :
▲ Document publié ou mis à jour entre 2024 et 2026, dont l’existence a été vérifiée lors de la rédaction (octobre 2026) : 96 documents.
● Référence classique : titre et année issus des sources habituelles, à reconfirmer (version en vigueur, remplacement éventuel).
P1 Cœur de base : fréquent et/ou grave, à ingérer en premier (66 entrées).

Source : Référentiel des pathologies et des sociétés savantes sources du RAG (version 1.0, 27 octobre 2026), p. 8

Remarque : le document ne contient pas de contenu clinique (traitements, doses, critères, conduite à tenir) ; il indique les sociétés et documents à consulter. Extrait du document : « Ce document ne contient aucune recommandation clinique et n’a pas vocation à remplacer la lecture des documents sources. » (p. 4).
```

## Sujet absent du document

**Question :** Sources pour la fibrose pulmonaire idiopathique

*statut : abstain · intention : abstain · ancrage : vérifié*

```text
Je ne trouve pas cette information dans le document « Référentiel des pathologies et des sociétés savantes sources du RAG » (version 1.0, 27 octobre 2026). Je réponds uniquement à partir de ce document. Termes absents du document : fibrose, idiopathique.
```

## Hors périmètre

**Question :** Quelle est la capitale de la France ?

*statut : abstain · intention : abstain · ancrage : vérifié*

```text
Je ne trouve pas cette information dans le document « Référentiel des pathologies et des sociétés savantes sources du RAG » (version 1.0, 27 octobre 2026). Je réponds uniquement à partir de ce document. Termes absents du document : capital.
```
