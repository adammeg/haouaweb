# Relecture des règles critiques et élevées du moteur clinique

Document généré par `scripts/relecture_regles.py` (ne pas modifier à la main : relancer le script). Une fiche par règle, classée par gravité puis par type (urgences, alertes, critères diagnostiques, recommandations, informations). Le moteur évalue en logique à trois valeurs : une donnée utile non renseignée rend la règle « indéterminée » (rien n'est affiché comme conclusion), jamais « non remplie ». Les seuils numériques portent une ancre recopiée mot pour mot de la source et contrôlée au chargement.

Pour chaque règle : cocher **OK**, ou noter la correction voulue. Toute correction annule la signature et repasse la règle en attente de validation jusqu'à une nouvelle signature.

| Gravité | urgence | alerte | critère diagnostique | recommandation | information | Total |
|---|---|---|---|---|---|---|
| critique | 8 | 6 | 0 | 0 | 0 | 14 |
| élevée | 1 | 31 | 1 | 53 | 0 | 86 |

**100 règles**, dont **11** avec au moins un point à vérifier repéré automatiquement. Couverture par le dossier de l'application calculée depuis l'adaptateur.

## Propositions de correction (à décider en premier)

- **4. `OB-HPP-001`** (à corriger) : (1) La branche « dans les autres cas » répète mot pour mot le message général : en cas d'HPP non sévère, le médecin lit deux fois la même phrase. Proposition : supprimer cette branche (affichage seulement, aucun changement de déclenchement). (2) La perte sanguine mesurée n'est pas recueillie dans le dossier : aujourd'hui, seul le diagnostic « HPP » saisi déclenche la règle, et la branche « HPP sévère ≥ 1000 ml » ne peut jamais s'afficher. Proposition : ajouter un champ « perte sanguine mesurée (mL) » à l'accouchement.
- **10. `GY-HYSTERO-FLUID-001`** (à corriger) : La règle se déclenche avec la gravité « critique » dès que le déficit et le milieu sont saisis, même pour un déficit de 200 mL : le message de surveillance s'affiche comme une alerte critique. Proposition : réserver la gravité critique au seuil atteint, en séparant (a) une information de surveillance (déficit et milieu renseignés) et (b) l'alerte critique « arrêt immédiat » quand le seuil est atteint (1 000 / 2 500 mL, ou 750 / 1 500 mL si patiente âgée ou comorbide). Seuils et ancres inchangés ; la valeur exactement au maximum déclenche l'arrêt, ce qui est la bonne lecture de « maximum fluid deficit ».
- **14. `OB-PE-SEV-001`** (à corriger) : (1) Le moteur n'affiche que la première branche vraie. La branche « œdème aigu du poumon » est en tête : en cas d'OAP, la conduite selon le terme (avant 34 SA, 34 à 36+6, à terme) n'est plus affichée, alors que c'est précisément la situation où la décision de naissance compte le plus. Proposition : mettre les branches du terme en premier et faire figurer l'OAP dans le message général (« si œdème aigu du poumon associé : trinitrine IV »), ou faire de l'OAP une règle séparée. (2) Type « alerte » alors que le message commence par « URGENCE » : proposition de passer le type en « urgence » (gravité déjà critique), pour que l'affichage soit cohérent avec OB-HTA-SEV-001.
- **19. `GY-TURNER-PREG-001`** (à discuter) : La source écrit « ASI < 2.0 » pour le groupe à moindre risque ; la règle range 2,0 exactement dans ce groupe (≤ 2,0). Proposition, par prudence : ranger 2,0 exactement dans le groupe le plus surveillé (suivi péripartum en centre expert), c'est-à-dire utiliser « < 2,0 » comme la source.
- **31. `OB-HTA-SEV-PP-001`** (à corriger) : La source (NICE NG133) écrit « over 160 mmHg systolic or over 110 mmHg diastolic », donc la règle exige > 160 / > 110. Conséquence : en post-partum, une PA d'exactement 160/110 ne déclenche pas cette règle, et OB-HTA-001 ne s'applique que pendant la grossesse : aucune alerte. Pendant la grossesse, la même valeur est une urgence critique (≥ 160 / ≥ 110, ESC). Proposition, par prudence et par cohérence : seuils inclusifs (≥ 160 / ≥ 110) avec l'écart consigné, comme pour les seuils d'hCG, et gravité critique comme en grossesse (l'HTA sévère du post-partum expose au même risque d'AVC).

Les autres avis proposés (« OK ») figurent dans chaque fiche. Les règles sans avis n'ont pas été commentées individuellement : relecture du relecteur seulement.

## Sommaire et points à vérifier

| # | Règle | Type | Gravité | Points repérés automatiquement | Avis proposé |
|---|---|---|---|---|---|
| 1 | `OB-ECLAMP-001` Éclampsie (OMS 2011) | urgence | critique | — | OK |
| 2 | `OB-GDG-HEMO-001` Début de grossesse : instabilité hémodynamique ou douleur / saignement | urgence | critique | — | OK, lacune à combler |
| 3 | `OB-HAN-COMP-001` Hémorragie anténatale avec retentissement maternel et/ou fœtal (RCOG G | urgence | critique | — | OK |
| 4 | `OB-HPP-001` Hémorragie du post-partum (NICE NG235, OMS 2023) | urgence | critique | Message de branche identique au message général | à corriger |
| 5 | `OB-HTA-SEV-001` Hypertension sévère pendant la grossesse (PAS ≥ 160 ou PAD ≥ 110 mmHg) | urgence | critique | — | OK |
| 6 | `OB-PROCID-001` Procidence du cordon (RCOG GTG 50) | urgence | critique | — | OK |
| 7 | `OB-SEPSIS-001` Sepsis maternel : infection avec dysfonction d'organe (définition OMS  | urgence | critique | — | OK |
| 8 | `PM-SHO-CRIT-001` SHO critique : au moins un critère « critical » du tableau 3 RCOG GTG  | urgence | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | OK |
| 9 | `GY-AGRSEX-001` Agression sexuelle : soutien, examen complet ; contraception d'urgence | alerte | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | OK |
| 10 | `GY-HYSTERO-FLUID-001` Hystéroscopie opératoire : arrêt immédiat si déficit liquidien ≥ 1 000 | alerte | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | à corriger |
| 11 | `OB-ACR-001` Arrêt cardiaque pendant la grossesse : réanimation standard (compressi | alerte | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | OK |
| 12 | `OB-DE-ACC-001` Dystocie des épaules : prévenir l'obstétricien, McRoberts avec ou sans | alerte | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | OK |
| 13 | `OB-PALU-001` Paludisme pendant la grossesse : grave, artésunate IV ou IM à tous les | alerte | critique | Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui | OK |
| 14 | `OB-PE-SEV-001` Prééclampsie sévère : sulfate de magnésium pour prévenir l'éclampsie,  | alerte | critique | — | à corriger |
| 15 | `GY-TORSION-001` Torsion d'annexe suspectée (ACOG CO 783) | urgence | élevée | Type « urgence » avec une gravité « élevée » | OK |
| 16 | `GY-IGH-GRAV-001` IGH compliquée avec signes de gravité : prise en charge chirurgicale à | alerte | élevée | — | — |
| 17 | `GY-IST-DAB-ORIENT-001` Douleur abdominale basse chez une femme sexuellement active : situatio | alerte | élevée | — | — |
| 18 | `GY-THM-SAIGN-001` Saignement non programmé sous THM systémique au-delà des délais attend | alerte | élevée | — | — |
| 19 | `GY-TURNER-PREG-001` Syndrome de Turner et projet de grossesse ou d'AMP : imagerie cardiova | alerte | élevée | Seuil inclusif | à discuter |
| 20 | `GY-VIOL-001` Violences conjugales révélées : soutien de première ligne (écoute sans | alerte | élevée | — | — |
| 21 | `EC-PRAEVIA-001` Placenta prævia : prævia majeur ou utérus cicatriciel, échographie ver | alerte | élevée | — | — |
| 22 | `OB-CARDIO-AORTE-001` Aortopathie et grossesse : voie vaginale si aorte < 40 mm ; 40-45 mm,  | alerte | élevée | — | — |
| 23 | `OB-CARDIO-VALVE-001` Valve cardiaque mécanique et grossesse : plan d'anticoagulation écrit, | alerte | élevée | — | — |
| 24 | `OB-CHIR-001` Appendicite ou pathologie biliaire pendant la grossesse : appendicecto | alerte | élevée | — | — |
| 25 | `OB-DECL-CI-001` Déclenchement et situations particulières : pas de déclenchement en ca | alerte | élevée | — | — |
| 26 | `OB-DPG-CETO-001` Diabète antérieur, grossesse : cétonémie capillaire si glycémie ≥ 2 g/ | alerte | élevée | — | — |
| 27 | `OB-DPG-PRECONC-TERATO-001` Diabète antérieur, projet de grossesse : statine, IEC/ARA II ou antidi | alerte | élevée | — | — |
| 28 | `OB-GEM-STT-001` Syndrome transfuseur-transfusé : laser aux stades II à IV ; stade I :  | alerte | élevée | — | — |
| 29 | `OB-GEU-SUSP-001` Test de grossesse positif avec sensibilité abdominale, pelvienne ou à  | alerte | élevée | — | — |
| 30 | `OB-HTA-001` Hypertension non sévère pendant la grossesse (PA ≥ 140/90 mmHg, < 160/ | alerte | élevée | Seuil inclusif | OK |
| 31 | `OB-HTA-SEV-PP-001` Post-partum : PA répondant à la définition NICE NG133 de l'HTA sévère  | alerte | élevée | — | à corriger |
| 32 | `OB-MFIU-GEM-001` Mort fœtale d'un jumeau : évaluation du jumeau survivant ; monochorial | alerte | élevée | — | — |
| 33 | `OB-PER-LOSA-REP-001` Lésion du sphincter anal (3e ou 4e degré) : réparation par un opérateu | alerte | élevée | — | — |
| 34 | `OB-PLI-HCG-003` Grossesse de localisation indéterminée : hCG en baisse de moins de 50  | alerte | élevée | Seuil inclusif; Seuil inclusif; Les notes mentionnent « choix clinique » | OK |
| 35 | `OB-PP-ALERTE-001` Signe d'alerte du post-partum : avis médical sans délai (saignement, i | alerte | élevée | — | — |
| 36 | `OB-PP-NN-001` Nouveau-né : signe de gravité, évaluation immédiate en urgence ; absen | alerte | élevée | — | — |
| 37 | `OB-PPGL-001` Phéochromocytome ou paragangliome : métanéphrines plasmatiques libres  | alerte | élevée | — | — |
| 38 | `OB-PSY-URGENCE-001` Urgence psychiatrique périnatale : psychose du post-partum suspectée ( | alerte | élevée | — | — |
| 39 | `OB-RCF-BRADY-001` Bradycardie aiguë ou décélération prolongée de 3 minutes ou plus : rev | alerte | élevée | — | — |
| 40 | `OB-RCF-CTG-001` Enregistrement du RCF pendant le travail : classification NICE (normal | alerte | élevée | — | — |
| 41 | `OB-RCIU-URG-001` PAG/RCIU avec symptomatologie vasculaire maternelle ou diastole ombili | alerte | élevée | — | — |
| 42 | `OB-SYPH-ECHO-001` Syphilis pendant la grossesse avec signes échographiques de syphilis f | alerte | élevée | — | — |
| 43 | `ON-AJA-001` Masse ovarienne suspecte chez l'adolescente ou la jeune adulte : centr | alerte | élevée | — | — |
| 44 | `ON-COL-001` Cancer du col de l'utérus : traitement dans les 3 mois ; TEP-TDM à par | alerte | élevée | — | — |
| 45 | `ON-SARC-001` Suspicion de sarcome utérin (myome atypique) : IRM ou échographie expe | alerte | élevée | — | — |
| 46 | `PM-SHO-SEV-001` SHO sévère : au moins un critère « severe » du tableau 3 RCOG GTG 5 | alerte | élevée | — | — |
| 47 | `OB-DG-AVERE-001` Diabète pendant la grossesse : critères OMS 2006 repris par l'OMS 2013 | critère diagnostique | élevée | — | — |
| 48 | `GY-CONTRA-MIGR-001` Migraine sous œstroprogestatif : arrêt définitif si migraine nouvelle  | recommandation | élevée | — | — |
| 49 | `GY-CU-001` Contraception d'urgence jusqu'à 120 h : DIU au cuivre en première inte | recommandation | élevée | — | — |
| 50 | `GY-DIU-COMPL-001` DIU en place, complication : perforation suspectée (échographie et ASP | recommandation | élevée | — | — |
| 51 | `GY-HYPER-001` Hyperplasie de l'endomètre : sans atypie, DIU au lévonorgestrel en pre | recommandation | élevée | — | — |
| 52 | `GY-IVG-CHIR-T2-001` IVG chirurgicale à partir de 12 semaines : préparation du col ; aspira | recommandation | élevée | — | — |
| 53 | `GY-IVG-MED-T2-001` IVG médicamenteuse à partir de 12 semaines : mifépristone puis misopro | recommandation | élevée | — | — |
| 54 | `GY-MESH-001` Complication suspectée après bandelette ou prothèse : avis spécialisé  | recommandation | élevée | — | — |
| 55 | `GY-SUA-UPA-001` Myome ≥ 3 cm avec règles abondantes, chirurgie et embolisation non ada | recommandation | élevée | — | — |
| 56 | `OB-CARDIO-IC-001` Insuffisance cardiaque ou cardiomyopathie du péripartum : HBPM curativ | recommandation | élevée | — | — |
| 57 | `OB-CARDIO-MWHO-001` Cardiopathie et projet de grossesse ou grossesse : risque selon la cla | recommandation | élevée | — | — |
| 58 | `OB-CHIRNO-001` Chirurgie non obstétricale pendant la grossesse : ne jamais refuser ni | recommandation | élevée | — | — |
| 59 | `OB-DECL-MFIU-001` Mort fœtale in utero : soutien ; rupture des membranes, infection ou s | recommandation | élevée | — | — |
| 60 | `OB-DELIV-001` Délivrance : conduite dirigée (moins d'HPP et de transfusion) ou physi | recommandation | élevée | — | — |
| 61 | `OB-DPG-MACRO-001` Diabète antérieur : poids fœtal estimé > 4500 g, césarienne proposée ( | recommandation | élevée | — | — |
| 62 | `OB-GEM-RCIUS-001` RCIU sélectif : discordance de poids ≥ 25 % ou plus petit jumeau < 10e | recommandation | élevée | — | — |
| 63 | `OB-GEM-TAPS-001` Séquence anémie-polyglobulie (TAPS) suspectée : diagnostic sur le Dopp | recommandation | élevée | — | — |
| 64 | `OB-HSV-ACC-001` Herpès et accouchement : césarienne si lésions génitales ou prodromes  | recommandation | élevée | — | — |
| 65 | `OB-HTA-PP-TTT-001` Post-partum après prééclampsie, sans traitement : PA ≥ 150/100 mmHg →  | recommandation | élevée | — | — |
| 66 | `OB-IMG-001` Anomalie fœtale : information non directive, médecine fœtale, parcours | recommandation | élevée | — | — |
| 67 | `OB-IU-PNA-001` Pyélonéphrite gravidique : avis obstétrical, ECBU, C3G parentérale en  | recommandation | élevée | — | — |
| 68 | `OB-MAP-CERCL-URG-001` Col dilaté avec membranes exposées non rompues entre 16+0 et 27+6 SA : | recommandation | élevée | — | — |
| 69 | `OB-MAP-CORT-001` Corticothérapie anténatale : à discuter de 22+0 à 23+6 SA, à proposer  | recommandation | élevée | — | — |
| 70 | `OB-MAP-DIAG-001` Travail prématuré suspecté, membranes intactes : traitement d'emblée j | recommandation | élevée | — | — |
| 71 | `OB-MAP-MGSO4-001` Sulfate de magnésium pour la neuroprotection fœtale (travail prématuré | recommandation | élevée | — | — |
| 72 | `OB-MAP-TOCO-001` Tocolyse, membranes intactes : nifédipine à envisager de 24+0 à 25+6 S | recommandation | élevée | — | — |
| 73 | `OB-MFIU-ACC-001` Mort fœtale : naissance sans délai si risque de CIVD ou risque vital m | recommandation | élevée | — | — |
| 74 | `OB-MFIU-BILAN-001` Mort fœtale : bilan étiologique (examen, échographie, Kleihauer, RAI,  | recommandation | élevée | — | — |
| 75 | `OB-MTEV-IMC50-001` IMC ≥ 50 kg/m² à la déclaration : thromboprophylaxie par HBPM à propos | recommandation | élevée | — | — |
| 76 | `OB-OPIOID-001` Trouble de l'usage des opioïdes pendant la grossesse : traitement agon | recommandation | élevée | — | — |
| 77 | `OB-PIG-PEC-001` Cholestase gravidique : prise en charge selon le pic d'acides biliaire | recommandation | élevée | — | — |
| 78 | `OB-PP-PERINEE-001` Cicatrisation périnéale du post-partum : questionner à chaque contact, | recommandation | élevée | — | — |
| 79 | `OB-PSY-MED-001` Psychotropes avant, pendant et après la grossesse : seuil de prescript | recommandation | élevée | — | — |
| 80 | `OB-PSY-SEVERE-001` Antécédent de maladie mentale sévère ou antécédent familial de maladie | recommandation | élevée | — | — |
| 81 | `OB-RCIU-CORT-001` RCIU avec extraction envisagée avant 34 SA : cure de corticoïdes ; sul | recommandation | élevée | — | — |
| 82 | `OB-RCIU-NAISS-001` RCIU : indications de naissance selon le terme (avant 32 SA : traiteme | recommandation | élevée | — | — |
| 83 | `OB-RH-ALLO-001` RAI positive ou allo-immunisation anti-D connue : identification et ti | recommandation | élevée | — | — |
| 84 | `OB-RH-SAIGN-20-001` Rhésus D négatif, saignement à partir de 20+0 SA : au moins 500 UI d'a | recommandation | élevée | — | — |
| 85 | `OB-RPM-ATB-001` Rupture prématurée des membranes : antibioprophylaxie par érythromycin | recommandation | élevée | — | — |
| 86 | `OB-SYPH-NN-001` Nouveau-né de mère ayant une syphilis : traitement (benzylpénicilline  | recommandation | élevée | — | — |
| 87 | `OB-SYPH-TTT-001` Syphilis pendant la grossesse : pénicilline G selon le stade (benzathi | recommandation | élevée | — | — |
| 88 | `OB-T2-DUREE-001` Deuxième stade du travail : naissance attendue en 3 h (nullipare) ou 2 | recommandation | élevée | — | — |
| 89 | `OB-THAL-001` Thalassémie dépendante des transfusions : préparation à la grossesse ( | recommandation | élevée | — | — |
| 90 | `OB-THY-HYPER-001` Hyperthyroïdie pendant la grossesse : pas d'antithyroïdien si infracli | recommandation | élevée | — | — |
| 91 | `OB-VHB-PROPH-001` AgHBs positif pendant la grossesse : ténofovir prophylactique à partir | recommandation | élevée | — | — |
| 92 | `OB-VIH-NN-001` Nouveau-né de mère vivant avec le VIH : prophylaxie (AZT et NVP pendan | recommandation | élevée | — | — |
| 93 | `OB-VIH-TTT-001` VIH pendant la grossesse : traitement antirétroviral en urgence quel q | recommandation | élevée | — | — |
| 94 | `OB-VWD-001` Maladie de Willebrand et accouchement : cible d'activité du facteur Wi | recommandation | élevée | — | — |
| 95 | `OB-VZV-EXPO-001` Contact avec la varicelle pendant la grossesse : vérifier l'immunité ; | recommandation | élevée | — | — |
| 96 | `OB-VZV-VARICELLE-001` Varicelle pendant la grossesse : aciclovir oral si consultation dans l | recommandation | élevée | — | — |
| 97 | `ON-CCU-COLPO-001` HPV positif et cytologie réflexe ASC-US ou plus : colposcopie (HAS 201 | recommandation | élevée | — | — |
| 98 | `ON-COL-FERT-001` Cancer du col et préservation de la fertilité : conisation en marges s | recommandation | élevée | — | — |
| 99 | `ON-FP-001` Traitement gonadotoxique prévu : information sur la fertilité et la pr | recommandation | élevée | — | — |
| 100 | `ON-PREG-001` Cancer gynécologique pendant la grossesse : équipe pluridisciplinaire  | recommandation | élevée | — | — |

## Fiches

### 1. `OB-ECLAMP-001` — Éclampsie (OMS 2011)

Urgence · gravité **critique** · priorité 100 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (prééclampsie, éclampsie) · fichier `urgences.json`

**S'applique si :**
- **au moins une** des conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Post-partum (puerpérium) en cours (`postpartum`) = oui

**Se déclenche si :**
- Éclampsie (crise convulsive, diagnostic clinique) (`eclampsia`) = oui

**Message affiché :**
> URGENCE : éclampsie. Traitement selon la recommandation citée ; aucune dose ni schéma n'est proposé par le moteur.

**Sources citées :**
- `WHO-PE-ECLAMPSIA-2011-R07` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Moderate (qualité des preuves GRADE), traitement de référence) : « Magnesium sulfate is recommended for the treatment of women with eclampsia in preference to other anticonvulsants. »

**Limites :** Source de 2011. Diagnostic clinique saisi par le médecin.

**Cas de test embarqués :** éclampsie → remplie ; statut non saisi → possible (critère clinique à confirmer)

**Données depuis le dossier de l'application :** complète

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (OMS 2011, sulfate de magnésium). Pas de dose dans le message, comme décidé.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 2. `OB-GDG-HEMO-001` — Début de grossesse : instabilité hémodynamique ou douleur / saignement inquiétants → urgences (NICE NG126)

Urgence · gravité **critique** · priorité 95 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (début de grossesse) · fichier `urgences.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Consultation pour un problème de début de grossesse (champ de la NICE NG126) (`early_pregnancy_consultation`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Instabilité hémodynamique (évaluation clinique) (`haemodynamically_unstable`) = oui
  - Inquiétude importante sur l'intensité de la douleur ou du saignement (évaluation clinique) (`significant_pain_or_bleeding_concern`) = oui

**Message affiché :**
> URGENCE : critère d'orientation directe vers les urgences de la source atteint (début de grossesse).

**Sources citées :**
- `NICE-NG126-2026-1.4.1` (NICE, Ectopic pregnancy and miscarriage: diagnosis and initial management (NICE guideline NG126) (2026), p. 12, Recommandation NICE - verbe « refer » (force non qualifiée par la convention offer/consider), critère et orientation) : « Refer women who are haemodynamically unstable, or in whom there is significant concern about the degree of pain or bleeding, directly to A&E. »

**Limites :** Champ de la NICE NG126 (problèmes du début de grossesse) ; « A&E » = service d'urgences britannique. Les deux critères sont des appréciations cliniques saisies par le médecin.

**Cas de test embarqués :** instable → remplie ; stable, sans inquiétude → non remplie ; contexte non précisé → possible (critère clinique à confirmer) ; hors champ (pas de grossesse) → non applicable

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK, lacune à combler.** Règle correcte pour son champ (NICE NG126, consultation de début de grossesse). Mais une instabilité hémodynamique à un autre moment de la grossesse, sans hémorragie déclarée (décollement placentaire non extériorisé, rupture utérine, embolie amniotique), ou en post-partum hors HPP saisie, ne déclenche aucune urgence. Proposition : ajouter une règle générale « instabilité hémodynamique pendant la grossesse ou le post-partum » ; il faut d'abord une source VERIFIED (par exemple RCOG GTG 56, collapse maternel, à déposer si elle n'est pas dans la base).

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 3. `OB-HAN-COMP-001` — Hémorragie anténatale avec retentissement maternel et/ou fœtal (RCOG GTG 63)

Urgence · gravité **critique** · priorité 100 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (hémorragies du 2e/3e trimestre) · fichier `urgences.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Hémorragie anténatale (APH) (`antepartum_haemorrhage`) = oui
  - **au moins une** des conditions suivantes :
    - Retentissement maternel (évaluation clinique) (`maternal_compromise`) = oui
    - Retentissement fœtal (évaluation clinique) (`fetal_compromise`) = oui

**Message affiché :**
> URGENCE : hémorragie anténatale avec retentissement ; la source demande une naissance immédiate.

**Sources citées :**
- `RCOG-GTG63-2011-R031` (RCOG, Antepartum Haemorrhage (Green-top Guideline No. 63) (2011), p. 11, Point de bonne pratique ✓ (RCOG, good practice point), critère et conduite) : « Women with APH and associated maternal and/or fetal compromise are required to be delivered immediately. »

**Limites :** Source de 2011 (point de bonne pratique). Le retentissement est une appréciation clinique saisie par le médecin.

**Cas de test embarqués :** retentissement fœtal → remplie ; sans retentissement documenté → non remplie ; retentissement non évalué → indéterminée

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme à la RCOG GTG 63 : retentissement maternel ou fœtal = naissance immédiate.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 4. `OB-HPP-001` — Hémorragie du post-partum (NICE NG235, OMS 2023)

Urgence · gravité **critique** · priorité 100 · version 1.1.0 · signée le 2026-12-05 · domaine obstetrique (hémorragie du post-partum) · fichier `urgences.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Hémorragie du post-partum diagnostiquée (`postpartum_haemorrhage`) = oui
  - Perte sanguine mesurée après l'accouchement (`postpartum_blood_loss_ml`) ≥ 500 mL

**Seuils et ancrage mot pour mot dans la source :**
- `postpartum_blood_loss_ml` ≥ 500 mL — « le seuil de 500 ml de perte sanguine »
- `postpartum_blood_loss_ml` ≥ 1000 mL — « perte sanguine ≥ 1000 ml »

**Message affiché :**
> URGENCE : hémorragie du post-partum. Conduite selon les recommandations citées (aucune dose proposée par le moteur).
>
> *Branche (si Perte sanguine mesurée après l'accouchement (`postpartum_blood_loss_ml`) ≥ 1000 mL)* : URGENCE : HPP sévère selon la définition CNGOF 2014 (perte ≥ 1000 ml). Conduite selon les recommandations citées (aucune dose proposée par le moteur).
>
> *Branche (dans les autres cas)* : URGENCE : hémorragie du post-partum. Conduite selon les recommandations citées (aucune dose proposée par le moteur).

**Sources citées :**
- `CNGOF-HPP-2014-R1` (CNGOF, Recommandations pour la pratique clinique - Les hémorragies du post-partum (texte court) (2014), PDF p. 4, Accord professionnel, définition (≥ 500 ml ; sévère ≥ 1000 ml) et seuil d'intervention) : « Quelle que soit la voie d’accouchement, l’hémorragie du post-partum (HPP) est définie comme une perte sanguine ≥ 500 m après l’accouchement, et l’HPP sévère comme une perte sanguine ≥ 1000 ml (accord professionnel). Le seuil d’intervention clinique doit tenir compte du débit du saignement et du contexte clinique. Ainsi, il peut être justifié de débuter une prise en charge active avant que le seuil de 500 ml de perte sanguine ne soit atteint, si le débit de saignement est élevé ou la tolérance clinique mauvaise. À l’inverse, dans le contexte de l’accouchement par césarienne, compte tenu de la perte sanguine inhérente au geste chirurgical lui-même, le seuil d’action peut être fixé à un niveau  […] »
- `NICE-NG235-2026-1.10.33` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 78, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), conduite immédiate) : « If a woman has a postpartum haemorrhage: • call for help • give immediate clinical treatment: － emptying of the bladder and － uterine massage and － uterotonic drugs and － intravenous fluids and － controlled cord traction if the placenta has not yet been delivered • continuously assess blood loss and the woman's condition, and identify the source of the bleeding • consider giving supplementary oxygen (starting at 15 L/minute to obtain a target oxygen saturation of 94% to 98%, using a non-rebreathing mask with a reservoir bag) • arrange for transfer of the woman to obstetric-led care (following the general principles for transfer of care described in section 1.5). »
- `NICE-NG235-2026-1.10.4` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 70, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), observation et transfert) : « If there is postpartum haemorrhage, a retained placenta or maternal collapse, or any other concerns about the woman's wellbeing: • carry out frequent observations to assess whether resuscitation is needed • transfer her to obstetric-led care; follow the general principles for transfer of care described in section 1.5, taking into account that multiple risk factors may increase the urgency of the transfer, particularly if they have a cumulative effect. »
- `WHO-PPH-BUNDLE-2023-R2` (OMS (WHO), WHO recommendations on the assessment of postpartum blood loss and use of a treatment bundle for postpartum haemorrhage (2023), p. 11 (pages du PDF), Recommandée (« Recommended » : l'intervention doit être mise en œuvre), paquet de soins de première ligne) : « A standardized and timely approach to the management of postpartum haemorrhage (PPH), comprising an objective assessment of blood loss and use of a treatment bundle supported by an implementation strategy, is recommended for all women having a vaginal birth. The care bundle for the first-line treatment of PPH should include rapid institution of uterine massage, administration of an oxytocic agent and tranexamic acid, intravenous fluids, examination of the genital tract and escalation of care. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-HPP-TXA-NICE-001` (validated) : « In addition to uterotonic drugs, give tranexamic acid (1 g by intravenous injection over 10 minutes). Repeat if necessary after at least 30 minutes for managing continuing postpartum haemorrhage. » (NICE-NG235-2026-1.10.35)

**Divergences entre sources :** NICE NG235 et OMS 2023 décrivent des paquets de soins proches mais non identiques ; les deux sont cités.

**Notes d'interprétation :** Définition CNGOF 2014 : perte ≥ 500 ml (le texte imprime « ≥ 500 m », coquille ; la phrase suivante écrit « 500 ml »), HPP sévère ≥ 1000 ml. La règle se déclenche aussi sur le diagnostic saisi par le médecin : la source précise que le seuil d'intervention dépend du débit et du contexte (prise en charge possible avant 500 ml ; seuil plus élevé possible après césarienne).

**Limites :** Perte sanguine mesurée (en mL) ou diagnostic posé par le médecin. Après césarienne, la source admet un seuil d'action plus élevé si la tolérance le permet : décision du médecin. La recommandation OMS citée vise les naissances par voie vaginale.

**Cas de test embarqués :** HPP → remplie ; pas d'HPP diagnostiquée, perte non mesurée → indéterminée ; perte mesurée 500 mL → remplie ; perte 450 mL sans diagnostic → non remplie ; pas d'HPP, perte mesurée 300 mL → non remplie ; HPP sévère 1200 mL → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `postpartum_blood_loss_ml`)

**Points à vérifier :** 
- ⚠ Message de branche identique au message général : affiché deux fois (« général — branche »).

**Avis proposé (expert, à confirmer par le relecteur) : à corriger.** (1) La branche « dans les autres cas » répète mot pour mot le message général : en cas d'HPP non sévère, le médecin lit deux fois la même phrase. Proposition : supprimer cette branche (affichage seulement, aucun changement de déclenchement). (2) La perte sanguine mesurée n'est pas recueillie dans le dossier : aujourd'hui, seul le diagnostic « HPP » saisi déclenche la règle, et la branche « HPP sévère ≥ 1000 ml » ne peut jamais s'afficher. Proposition : ajouter un champ « perte sanguine mesurée (mL) » à l'accouchement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 5. `OB-HTA-SEV-001` — Hypertension sévère pendant la grossesse (PAS ≥ 160 ou PAD ≥ 110 mmHg)

Urgence · gravité **critique** · priorité 100 · version 1.1.0 · signée le 2026-12-05 · domaine obstetrique (troubles hypertensifs) · fichier `obstetrique.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Pression artérielle systolique (`sbp`) ≥ 160 mmHg
  - Pression artérielle diastolique (`dbp`) ≥ 110 mmHg

**Seuils et ancrage mot pour mot dans la source :**
- `sbp` ≥ 160 mmHg — « Systolic BP ≥160 mmHg »
- `dbp` ≥ 110 mmHg — « diastolic BP ≥110 mmHg »

**Message affiché :**
> URGENCE : critère d'hypertension sévère de la source atteint. Escalade immédiate ; la conduite à tenir est celle des recommandations citées.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT13-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, seuil et caractère d'urgence) : « Systolic BP ≥160 mmHg or diastolic BP ≥110 mmHg in a pregnant woman is an emergency, and treatment in a hospital setting is recommended. »
- `NICE-NG201-2021-1.2.27` (NICE, Antenatal care (NICE guideline NG201) (2021), p. 27, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), orientation urgente (soins prénatals)) : « Urgently refer women with severe hypertension (blood pressure of 160/ 110 mmHg or higher) to secondary care to be seen on the same day. The urgency of the referral should be determined by an overall clinical assessment. »
- `NICE-NG133-2023-DEF-SEVHTN` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 53, Définition (« Terms used in this guideline »), non gradée, définition NICE (« over 160 / over 110 »)) : « Blood pressure over 160 mmHg systolic or over 110 mmHg diastolic. »
- `NICE-NG133-2023-1.5.2` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 25, PDF p. 26, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), prééclampsie : hospitalisation si PAS ≥ 160 « soutenue ») : « Carry out a full clinical assessment at each antenatal appointment for women with pre-eclampsia, and offer admission to hospital for surveillance and any interventions needed if there are concerns for the wellbeing of the woman or baby. Concerns could include any of the following: • sustained systolic blood pressure of 160 mmHg or higher • any maternal biochemical or haematological investigations that cause concern, for example, a new and persistent: － rise in creatinine (90 micromol/litre or more, 1 mg/100 ml or more) or － rise in alanine transaminase (over 70 IU/litre, or twice upper limit of normal range) or － fall in platelet count (under 150,000/microlitre) • signs of impending eclampsi […] »

**Divergences entre sources :** ESC 2025 : traitement en milieu hospitalier ; NICE NG201 : adressage urgent le jour même. Seuil : « ≥ 160 / ≥ 110 » (ESC, NG201) contre « over 160 / over 110 » (NICE NG133, définition). Répétition : NICE NG133 1.5.2 retient une PAS ≥ 160 « sustained » (prééclampsie) ; l'ESC ne demande pas de mesure répétée. Toutes les positions sont citées, sans arbitrage automatique.

**Notes d'interprétation :** « or » de l'ESC : une seule composante suffit (OU logique). Une seule mesure actuelle déclenche l'alerte (choix le plus prudent, validé par le relecteur le 05/12/2026) ; NICE NG133 parle de mesure « soutenue » pour l'hospitalisation en cas de prééclampsie : voir les divergences.

**Limites :** Grossesse seulement (le texte ESC dit « in a pregnant woman ») ; le post-partum est couvert par OB-HTA-SEV-PP-001 (définition NICE NG133). Une mesure de plus d'un jour est considérée comme périmée (paramètre validé le 05/12/2026).

**Cas de test embarqués :** positif typique → remplie ; limite exacte PAS 160 → remplie ; limite exacte PAD 110 → remplie ; négatif typique → non remplie ; PAD manquante, PAS sous le seuil → indéterminée ; urgence sans statut de grossesse → possible (critère clinique à confirmer) ; hors champ : pas de grossesse → non applicable

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Seuils ≥ 160 / ≥ 110 conformes à l'ESC 2025. Une seule mesure suffit à déclencher : c'est la bonne option pour un outil d'alerte (le médecin confirme par une deuxième mesure, sans retarder le traitement). La date de la mesure peut être approximative quand elle vient d'un champ de consultation (décision D8) : la mention s'affiche alors dans les limites.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 6. `OB-PROCID-001` — Procidence du cordon (RCOG GTG 50)

Urgence · gravité **critique** · priorité 100 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (procidence du cordon) · fichier `urgences.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Procidence du cordon diagnostiquée (`cord_prolapse`) = oui

**Message affiché :**
> URGENCE : procidence du cordon. Conduite selon les recommandations citées.

**Sources citées :**
- `RCOG-GTG50-2014-R016` (RCOG, Umbilical Cord Prolapse (Green-top Guideline No. 50) (2014), p. 3, p. 8, Point de bonne pratique ✓ (RCOG, good practice point), appel immédiat et naissance en salle d'opération (avant dilatation complète)) : « When cord prolapse is diagnosed before full dilatation, assistance should be immediately called and preparations made for immediate birth in theatre. »
- `RCOG-GTG50-2014-R023` (RCOG, Umbilical Cord Prolapse (Green-top Guideline No. 50) (2014), p. 3, p. 9, Grade B (RCOG), césarienne de catégorie 1 si RCF suspect ou pathologique) : « A category 1 caesarean section should be performed with the aim of achieving birth within 30 minutes or less if the cord prolapse is associated with a suspicious or pathological fetal heart rate pattern but without compromising maternal safety. »

**Limites :** R016 vise le diagnostic avant dilatation complète ; R023 dépend du rythme cardiaque fœtal. Source de 2014.

**Cas de test embarqués :** procidence → remplie ; statut de grossesse non saisi → possible (critère clinique à confirmer)

**Données depuis le dossier de l'application :** complète

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (RCOG GTG 50).

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 7. `OB-SEPSIS-001` — Sepsis maternel : infection avec dysfonction d'organe (définition OMS 2017)

Urgence · gravité **critique** · priorité 100 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (sepsis maternel) · fichier `urgences.json`

**S'applique si :**
- **au moins une** des conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Post-partum (puerpérium) en cours (`postpartum`) = oui
  - Période suivant un avortement (IVG, IMG ou fausse couche) (`post_abortion`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Infection suspectée ou confirmée (`infection_suspected_or_confirmed`) = oui
  - Dysfonction d'organe (évaluation clinique) (`organ_dysfunction`) = oui

**Message affiché :**
> URGENCE : définition OMS du sepsis maternel remplie (condition menaçant le pronostic vital).

**Sources citées :**
- `WHO-MATERNAL-SEPSIS-2017-DEF` (OMS (WHO), Statement on maternal sepsis (2017), p. 3 (pages du PDF), Non gradée : définition proposée après une revue de la littérature et une consultation d'experts (avril 2016), p. 2, définition) : « Maternal sepsis is a life-threatening condition defined as organ dysfunction resulting from infection during pregnancy, childbirth, post-abortion, or postpartum period. »

**Limites :** Définition, pas une conduite à tenir : la base ne contient qu'une recommandation sur le sepsis maternel (RPC CNGOF urgences vitales 2025 introuvable). La dysfonction d'organe est appréciée par le médecin (aucun score type qSOFA n'est appliqué ici).

**Cas de test embarqués :** sepsis post-partum → remplie ; infection sans dysfonction → non remplie ; dysfonction non évaluée → indéterminée

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Définition OMS 2017 respectée (infection + dysfonction d'organe), grossesse, post-partum et après avortement couverts. La dysfonction d'organe est une évaluation clinique saisie par le médecin : le moteur ne calcule pas de score (qSOFA, etc.), ce qui évite d'inventer des seuils.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 8. `PM-SHO-CRIT-001` — SHO critique : au moins un critère « critical » du tableau 3 RCOG GTG 5

Urgence · gravité **critique** · priorité 95 · version 1.0.0 · signée le 2026-12-05 · domaine pma (syndrome d'hyperstimulation ovarienne) · fichier `urgences.json`

**S'applique si :**
- Stimulation ovarienne récente (contexte du SHO) (`ovarian_stimulation_recent`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Ascite sous tension ou hydrothorax abondant (`tense_ascites_or_large_hydrothorax`) = oui
  - Hématocrite (fraction, L/L) (`haematocrit`) > 0.55 L/L
  - Leucocytose « > 25 000/ml » (libellé RCOG tel qu'imprimé ; unité vraisemblablement erronée : appréciation du médecin) (`ohss_wcc_critical`) = oui
  - Oligurie / anurie (critère « critique » du tableau RCOG, sans seuil chiffré) (`oliguria_anuria_critical`) = oui
  - Thromboembolie en cours (`thromboembolism_current`) = oui
  - Syndrome de détresse respiratoire aiguë (`ards`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `haematocrit` > 0.55 L/L — « Haematocrit > 0.55 »

**Message affiché :**
> URGENCE : critère de SHO critique de la source atteint (« any feature » suffit).

**Sources citées :**
- `RCOG-GTG5-2016-T3-CRITIQUE` (RCOG, The Management of Ovarian Hyperstimulation Syndrome (Green-top Guideline No. 5) (2016), p. 8 (table 3), Grade D (RCOG), critères) : « RCOG Green-top 5 (2016), Table 3, Critical OHSS: Tense ascites/large hydrothorax; Haematocrit > 0.55; White cell count > 25 000/ml; Oliguria/anuria; Thromboembolism; Acute respiratory distress syndrome. Note (a): Ovarian size may not correlate with severity of OHSS in cases of assisted reproduction because of the effect of follicular aspiration. Women demonstrating any feature of severe or critical OHSS should be classified in that category. »
- `RCOG-GTG5-2016-R9.2-MULTI` (RCOG, The Management of Ovarian Hyperstimulation Syndrome (Green-top Guideline No. 5) (2016), p. 2-5, Grade D (RCOG), prise en charge pluridisciplinaire) : « Multidisciplinary assistance should be sought for the care of women with critical OHSS and severe OHSS who have persistent haemoconcentration and dehydration. »

**Notes d'interprétation :** « Women demonstrating any feature of severe or critical OHSS should be classified in that category » (note du tableau) : une seule caractéristique suffit.

**Limites :** Source de 2016. Hématocrite saisi en fraction (L/L), comme la source (0.55) ; aucune conversion depuis un pourcentage. « White cell count > 25 000/ml » : unité imprimée vraisemblablement erronée, critère laissé à l'appréciation du médecin (ohss_wcc_critical).

**Cas de test embarqués :** hématocrite 0,56 → remplie ; limite 0,55 non incluse → non remplie ; SDRA → remplie ; hors contexte de stimulation → non applicable

**Données depuis le dossier de l'application :** aucune (manquent : `ards`, `haematocrit`, `ohss_wcc_critical`, `oliguria_anuria_critical`, `ovarian_stimulation_recent`, `tense_ascites_or_large_hydrothorax`, `thromboembolism_current`)

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Critères du tableau 3 de la RCOG GTG 5 (« any feature »). À noter : l'hématocrite n'est comparé qu'en L/L (> 0,55), comme imprimé ; un hématocrite saisi en % (55 %) laisserait ce critère indéterminé. Le dossier ne transmet pas encore l'hématocrite : à traiter le jour où on l'ajoute (passage % → L/L à décider).

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 9. `GY-AGRSEX-001` — Agression sexuelle : soutien, examen complet ; contraception d'urgence jusqu'à 5 jours ; prophylaxie VIH si dans les 72 h ; prophylaxie des IST ; vaccination contre l'hépatite B ; suivi psychologique (OMS 2013)

Alerte · gravité **critique** · priorité 90 · version 1.0.0 · signée le 2026-12-10 · domaine gynecologie (violences) · fichier `violences.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Agression sexuelle (`sexual_assault`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `hours_since_unprotected_sex` ≤ 72 hours — « within 72 hours of a sexual assault »
- `hours_since_unprotected_sex` > 72 hours — « within 72 hours of a sexual assault »

**Message affiché :**
> Agression sexuelle : soutien de première ligne ; anamnèse complète (délai, type d'agression) et examen de la tête aux pieds, organes génitaux compris ; contraception d'urgence jusqu'à 5 jours (lévonorgestrel, sinon DIU au cuivre) ; au-delà ou grossesse issue du viol : IVG proposée selon la loi ; prophylaxie de Chlamydia, gonocoque, Trichomonas et syphilis selon les recommandations nationales ; vaccination contre l'hépatite B sans immunoglobulines (sérologie avant) ; informations écrites ; pas de débriefing psychologique ; attente vigilante 1 à 3 mois, TCC ou EMDR si stress post-traumatique ou incapacité.
>
> *Branche (si **toutes** les conditions suivantes :; Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) renseigné(e); Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) ≤ 72 hours)* : Dans les 72 heures : prophylaxie post-exposition au VIH à discuter (décision partagée, risque, limites) et à débuter le plus tôt possible, dépistage et conseil, suivi, observance.
>
> *Branche (si **toutes** les conditions suivantes :; Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) renseigné(e); Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) > 72 hours)* : Au-delà de 72 heures : pas de prophylaxie VIH selon ce délai ; contraception d'urgence encore possible jusqu'à 5 jours.

**Sources citées :**
- `WHO-IPV-SV-2013-R10` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 14 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Offer first-line support to women survivors of sexual assault by any perpetrator (see also recommendation 1), which includes: • providing practical care and support, which responds to her concerns, but does not intrude on her autonomy • listening without pressuring her to respond or disclose information • offering comfort and help to alleviate or reduce her anxiety • offering information, and helping her to connect to services and social supports. »
- `WHO-IPV-SV-2013-R11` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 15 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Take a complete history, recording events to determine what interventions are appropriate, and conduct a complete physical examination (head-to-toe including genitalia). The history should include: • the time since assault and type of assault • risk of pregnancy • risk of HIV and other sexually transmitted infections (STIs) • mental health status. »
- `WHO-IPV-SV-2013-R12` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 15 (pages du PDF), forte (« Strong ») ; Moderate (qualité des preuves, telle qu'imprimée), recommandation) : « Offer emergency contraception to survivors of sexual assault presenting within 5 days of sexual assault, ideally as soon as possible after the assault, to maximize effectiveness. »
- `WHO-IPV-SV-2013-R13` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 15 (pages du PDF), forte (« Strong ») ; Moderate (qualité des preuves, telle qu'imprimée), recommandation) : « Health-care providers should offer levonorgestrel, if available. A single dose of 1.5 mg is recommended, since it is as effective as two doses of 0.75 mg given 12–24 hours apart. If levonorgestrel is NOT available, the combined oestrogen–progestogen regimen may be offered, along with anti-emetics if available. If oral emergency contraception is not available and it is feasible, copper-bearing intrauterine devices (IUDs) may be offered to women seeking ongoing pregnancy prevention. Taking into account the risk of STIs, the IUD may be inserted up to 5 days after sexual assault for those who are medically eligible (see the WHO medical eligibility criteria , 2010). »
- `WHO-IPV-SV-2013-R14` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 15 (pages du PDF), forte (« Strong ») ; No relevant evidence was identified (qualité des preuves, telle qu'imprimée), recommandation) : « If a woman presents after the time required for emergency contraception (5 days), emergency contraception fails, or the woman is pregnant as a result of rape, she should be offered safe abortion, in accordance with national law. »
- `WHO-IPV-SV-2013-R19` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Low–very low, based on indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Women survivors of sexual assault should be offered prophylaxis for: • chlamydia • gonorrhoea • trichomonas • syphilis, depending on the prevalence. The choice of drug and regimens should follow national guidance. »
- `WHO-IPV-SV-2013-R20` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Very low, based on indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Hepatitis B vaccination without hepatitis B immune globulin should be offered as per national guidelines. • Take blood for hepatitis B status prior to administering the first vaccine dose. • If immune, no further course of vaccination is required. »
- `WHO-IPV-SV-2013-R22` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; No relevant evidence was identified (qualité des preuves, telle qu'imprimée), recommandation) : « Provide written information on coping strategies for dealing with severe stress (with appropriate warnings about taking printed material home if an abusive partner is there). »
- `WHO-IPV-SV-2013-R23` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Very low–low (qualité des preuves, telle qu'imprimée), recommandation) : « Psychological debriefing should not be used. »
- `WHO-IPV-SV-2013-R25` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 17 (pages du PDF), forte (« Strong ») ; Very low–low (qualité des preuves, telle qu'imprimée), recommandation) : « Unless the person is depressed, has alcohol or drug use problems, psychotic symptoms, is suicidal or self- harming, or has difficulties functioning in day-to-day tasks, apply “watchful waiting” for 1–3 months after the event. Watchful waiting involves explaining to the woman that she is likely to improve over time, and offering the option to come back for further support by making regular follow-up appointments. »
- `WHO-IPV-SV-2013-R26` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 17 (pages du PDF), forte (« Strong ») ; Low–moderate (qualité des preuves, telle qu'imprimée), recommandation) : « If the person is incapacitated by the post-rape symptoms (i.e. she cannot function in day-to-day tasks), arrange for cognitive behaviour therapy (CBT) or eye movement desensitization and reprocessing (EMDR), by a health-care provider with a good understanding of sexual violence. »
- `WHO-IPV-SV-2013-R29` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 17 (pages du PDF), forte (« Strong ») ; Low–moderate (qualité des preuves, telle qu'imprimée), recommandation) : « If the person has been assessed as experiencing post traumatic stress disorder (PTSD), arrange for PTSD treatment with cognitive behaviour therapy (CBT) or eye movement desensitization and reprocessing (EMDR). »
- `WHO-IPV-SV-2013-R15` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 15 (pages du PDF), forte (« Strong ») ; Indirect evidence (see joint International Labour Organization (ILO)/WHO guidelines, 2008) (qualité des preuves, telle qu'imprimée), recommandation) : « Consider offering HIV post-exposure prophylaxis (PEP) for women presenting within 72 hours of a sexual assault. Use shared decision-making with the survivor, to determine whether HIV PEP is appropriate. »
- `WHO-IPV-SV-2013-R16` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Discuss HIV risk to determine use of PEP with the survivor, including: • HIV prevalence in the geographic area • limitations of PEP • the HIV status and characteristics of the perpetrator if known • assault characteristics, including the number of perpetrators • side-effects of the antiretroviral drugs used in the PEP regimen • the likelihood of HIV transmission. »
- `WHO-IPV-SV-2013-R17` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « If HIV PEP is used: • start the regimen as soon as possible and before 72 hours • provide HIV testing and counselling at the initial consultation • ensure patient follow-up at regular intervals • two-drug regimens (using a fixed dose combination) are generally preferred over three-drug regimens, prioritizing drugs with fewer side-effects • the choice of drug and regimens should follow national guidance. »
- `WHO-IPV-SV-2013-R18` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 16 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves, telle qu'imprimée), recommandation) : « Adherence counselling should be an important element in PEP provision. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-AGRSEX-LNG-001` (validated) : « Health-care providers should offer levonorgestrel, if available. A single dose of 1.5 mg is recommended, since it is as effective as two doses of 0.75 mg given 12–24 hours apart. » (WHO-IPV-SV-2013-R13)

**Notes d'interprétation :** Délai en heures depuis l'agression (variable commune avec la contraception d'urgence) ; seuil de 72 h inclus.

**Limites :** OMS 2013 ; schémas de prophylaxie VIH et des IST selon les recommandations nationales (non encodés) ; la contraception d'urgence relève aussi de GY-CU-001.

**Cas de test embarqués :** 48 h → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `sexual_assault`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (OMS 2013) ; délais de 72 h (prophylaxie VIH) et de 5 jours (contraception d'urgence) bien séparés. La donnée n'est pas recueillie dans le dossier : règle sans effet tant que le champ n'existe pas.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 10. `GY-HYSTERO-FLUID-001` — Hystéroscopie opératoire : arrêt immédiat si déficit liquidien ≥ 1 000 mL (milieu hypotonique) ou ≥ 2 500 mL (isotonique) ; seuils plus bas (750 et 1 500 mL) si patiente âgée ou comorbide ; embolie gazeuse si désaturation brutale (BSGE/ESGE 2016)

Alerte · gravité **critique** · priorité 90 · version 1.0.0 · signée le 2026-12-10 · domaine gynecologie (hystéroscopie) · fichier `hysteroscopie.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) renseigné(e)
  - Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `hysteroscopy_fluid_deficit_ml` ≥ 1000 mL — « maximum fluid deficit of 1000 ml »
- `hysteroscopy_fluid_deficit_ml` ≥ 2500 mL — « maximum fluid deficit of 2500 ml »
- `hysteroscopy_fluid_deficit_ml` ≥ 750 mL — « 750 ml for hypotonic solutions »
- `hysteroscopy_fluid_deficit_ml` ≥ 1500 mL — « 1500 ml for isotonic solutions »
- `hysteroscopy_fluid_deficit_ml` ≥ 500 mL — « absorption of 500–1000 ml of a hypotonic solution »
- `hysteroscopy_fluid_deficit_ml` < 1000 mL — « maximum fluid deficit of 1000 ml »

**Message affiché :**
> Hystéroscopie opératoire : déficit liquidien mesuré au moins toutes les 10 minutes (systèmes fermés) ; seuil convenu avec l'anesthésiste ; milieux isotoniques plus sûrs (sérum physiologique avec instruments mécaniques ou bipolaires ; glycine ou sorbitol seulement en monopolaire) ; pas de CO2 en hystéroscopie opératoire ; pression intra-utérine la plus basse possible ; désaturation brutale ou collapsus : évoquer une embolie gazeuse.
>
> *Branche (si **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) ∈ {hypotonique}; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) ≥ 1000 mL; **toutes** les conditions suivantes :; Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) ∈ {isotonique}; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) ≥ 2500 mL; **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Patiente âgée ou avec comorbidité cardiovasculaire, rénale ou autre (`hysteroscopy_high_risk_patient`) renseigné(e); Patiente âgée ou avec comorbidité cardiovasculaire, rénale ou autre (`hysteroscopy_high_risk_patient`) = oui; Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) ∈ {hypotonique}; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) ≥ 750 mL; **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Patiente âgée ou avec comorbidité cardiovasculaire, rénale ou autre (`hysteroscopy_high_risk_patient`) renseigné(e); Patiente âgée ou avec comorbidité cardiovasculaire, rénale ou autre (`hysteroscopy_high_risk_patient`) = oui; Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) ∈ {isotonique}; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) ≥ 1500 mL)* : ALERTE : seuil de déficit liquidien atteint, arrêt immédiat de l'intervention ; bilan entrées-sorties strict, sonde urinaire, ionogramme ; hypervolémie asymptomatique : restriction hydrique avec ou sans diurétique ; hyponatrémie symptomatique : prise en charge pluridisciplinaire en soins intensifs.
>
> *Branche (si **toutes** les conditions suivantes :; Milieu de distension en hystéroscopie opératoire (`hysteroscopy_distension_medium`) ∈ {hypotonique}; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) ≥ 500 mL; Déficit liquidien en cours d'hystéroscopie opératoire (mL) (`hysteroscopy_fluid_deficit_ml`) < 1000 mL)* : Milieu hypotonique, déficit de 500 à 1 000 mL : symptômes légers possibles (hyponatrémie) ; surveillance rapprochée.

**Sources citées :**
- `BSGE-ESGE-HYSTERO-2016-R34` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Measurement of the fluid deficit should be done at a minimum of 10 min intervals during hysteroscopic surgery. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R31` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Closed systems should be used as they allow more accurate measurement of the fluid output. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R20` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « The fluid deficit threshold should be agreed with the anaesthetist pre-operatively and the overall fluid deficit and estimated intravascular component should be communicated to the anaesthetist at the end of the procedure to guide post-operative care. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R15` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade A (convention SIGN de l'article), recommandation) : « Isotonic media are safer than hypotonic media as fluid absorption does not cause hyponatraemia. [A] »
- `BSGE-ESGE-HYSTERO-2016-R22` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade D (convention SIGN de l'article), recommandation) : « Isotonic electrolyte-containing distension media such as normal saline should be used with mechanical instrumentation and bipolar electrosurgery because they are less likely to cause hyponatraemia if fluid overload occurs. [D] »
- `BSGE-ESGE-HYSTERO-2016-R23` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade D (convention SIGN de l'article), recommandation) : « Hypotonic, electrolyte-free distension media such as glycine and sorbitol should only be used with monopolar electrosurgical instruments. [D] »
- `BSGE-ESGE-HYSTERO-2016-R24` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Carbon dioxide gaseous media should not be used for operative hysteroscopy. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R27` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade B (convention SIGN de l'article), recommandation) : « The intrauterine pressure needed for distension should be maintained as low as possible to allow adequate visualisation and kept below the mean arterial pressure. [B] »
- `BSGE-ESGE-HYSTERO-2016-R21` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade D (convention SIGN de l'article), recommandation) : « Clinically significant gas or air embolism is a rare complication of hysteroscopy. However this diagnosis should be considered if the patient develops sudden oxygen desaturation or cardiovascular collapse during the procedure. [D] »
- `BSGE-ESGE-HYSTERO-2016-R17` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade C (convention SIGN de l'article), recommandation) : « A maximum fluid deficit of 1000 ml should be set when using a hypotonic solution in a healthy woman and surgery immediately stopped on reaching this limit [C] »
- `BSGE-ESGE-HYSTERO-2016-R18` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « A maximum fluid deficit of 2500 ml should be set when using an isotonic solution in a healthy woman and surgery immediately stopped on reaching this limit [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R19` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Lower thresholds for fluid deficit should be considered in the elderly and women with cardiovascular, renal or other co-morbidities. Suggested upper limits are 750 ml for hypotonic solutions and 1500 ml for isotonic solutions although these limits may need to be reduced depending upon the clinical condition of the woman during surgery. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R09` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Where excessive systemic absorption of fluid distension media is suspected, strict fluid balance monitoring should be commenced, a urinary catheter inserted and serum electrolytes measured. If the patient develops signs of cardiac failure or pulmonary oedema a cardiac echocardiogram and chest X-ray should be undertaken. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R10` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « Asymptomatic hypervolemia with or without hyponatraemia should be managed by fluid restriction with or without diuretics. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R11` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Good practice point (GPP), recommandation) : « The management of symptomatic hypervolemic hyponatraemia requires multidisciplinary involvement including anaesthetists, physicians and intensivists in a high dependency or intensive care unit. Initial treatment with 3 % hypertonic sodium chloride infusion is indicated to restore serum sodium concentrations to safe levels. [GPP] »
- `BSGE-ESGE-HYSTERO-2016-R13` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade C (convention SIGN de l'article), recommandation) : « Mild symptoms can develop even with absorption of 500–1000 ml of a hypotonic solution. [C] »
- `BSGE-ESGE-HYSTERO-2016-R12` (BSGE / ESGE, BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy (2016), texte intégral XML (pas de pagination), Grade D (convention SIGN de l'article), recommandation) : « Fluid absorption of over 1000 ml of hypotonic solution can cause clinical hyponatraemia. [D] »

**Notes d'interprétation :** Déficit en mL ; seuils de 1 000, 2 500, 750 et 1 500 mL inclus (« on reaching this limit ») ; la catégorie « patiente à risque » est saisie par le médecin.

**Limites :** BSGE/ESGE 2016 (gestion des milieux de distension) ; aucune dose.

**Cas de test embarqués :** hypotonique 1000 → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `hysteroscopy_distension_medium`, `hysteroscopy_fluid_deficit_ml`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : à corriger.** La règle se déclenche avec la gravité « critique » dès que le déficit et le milieu sont saisis, même pour un déficit de 200 mL : le message de surveillance s'affiche comme une alerte critique. Proposition : réserver la gravité critique au seuil atteint, en séparant (a) une information de surveillance (déficit et milieu renseignés) et (b) l'alerte critique « arrêt immédiat » quand le seuil est atteint (1 000 / 2 500 mL, ou 750 / 1 500 mL si patiente âgée ou comorbide). Seuils et ancres inchangés ; la valeur exactement au maximum déclenche l'arrêt, ce qui est la bonne lecture de « maximum fluid deficit ».

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 11. `OB-ACR-001` — Arrêt cardiaque pendant la grossesse : réanimation standard (compressions, défibrillation), déplacement utérin manuel à gauche à partir de 20 SA, voie veineuse au-dessus du diaphragme, aucun médicament refusé ; césarienne sur place si pas de RACS après 4 minutes et fœtus viable (ESC 2025)

Alerte · gravité **critique** · priorité 100 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (urgences vitales) · fichier `arret_cardiaque_maternel.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Arrêt cardiaque maternel (`maternal_cardiac_arrest`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` ≥ 20 weeks — « (≥20 weeks) »

**Message affiché :**
> ALERTE : arrêt cardiaque pendant la grossesse : compressions thoraciques et défibrillation comme hors grossesse (électrode latérale sous le sein, position antéro-latérale) ; voie veineuse au-dessus du diaphragme ; aucun médicament refusé par crainte de tératogénicité ; sans retour à une circulation spontanée après 4 minutes, fœtus viable : césarienne immédiate sur place à préparer.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 20 weeks)* : À partir de 20 SA : déplacement manuel continu de l'utérus vers la gauche pendant la réanimation.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT16-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to perform the same chest compressions and defibrillation protocols in pregnant as in non-pregnant women. »
- `ESC-CVD-PREG-2025-RT16-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Anterolateral defibrillator pad placement is recommended with the lateral pad placed under the breast. »
- `ESC-CVD-PREG-2025-RT16-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to establish i.v. access above the diaphragm to ensure that the i.v. therapy is not obstructed by the gravid uterus. »
- `ESC-CVD-PREG-2025-RT16-05` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that no drugs are withheld in pregnant women with cardiac arrest due to concerns of teratogenicity. »
- `ESC-CVD-PREG-2025-RT16-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Immediate caesarean section at the site of the arrest should be considered and immediately prepared if ROSC has not been achieved in the mother after 4 min of resuscitative efforts and if the foetus is viable, taking gestational age, comorbidities, and the available level of medical care into account. »
- `ESC-CVD-PREG-2025-RT16-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4530 (Recommendation Table 16), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Continuous manual left uterine displacement during CPR in pregnant women (≥20 weeks) with cardiac arrest is recommended to relieve aortocaval compression. »

**Notes d'interprétation :** Terme calculé ; seuil de 20 SA inclus (« ≥20 weeks »).

**Limites :** ESC 2025 (maladies cardiovasculaires et grossesse) ; protocole local de réanimation maternelle ; aucune dose.

**Cas de test embarqués :** 30 SA → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `maternal_cardiac_arrest`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (ESC 2025) ; déplacement utérin à partir de 20 SA en branche. Règle d'intérêt surtout pédagogique : un arrêt cardiaque n'est pas saisi dans le dossier pendant la réanimation.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 12. `OB-DE-ACC-001` — Dystocie des épaules : prévenir l'obstétricien, McRoberts avec ou sans pression sus-pubienne, puis Wood inversée ou Jacquemier ; ni traction excessive, ni expression utérine, ni rotation paradoxale ; gazométrie, pédiatre, vérification du sphincter anal (CNGOF 2015)

Alerte · gravité **critique** · priorité 95 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (dystocie des épaules) · fichier `dystocie_epaules.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Dystocie des épaules en cours ou survenue à l'accouchement (`shoulder_dystocia_current`) = oui

**Message affiché :**
> Dystocie des épaules : prévenir l'obstétricien au plus vite et le pédiatre immédiatement ; aide d'une 3e personne ; position gynécologique ; analgésie optimale ; manœuvres le plus rapidement possible ; en premier, McRoberts associée ou non à une pression sus-pubienne ; ensuite, Wood inversée si l'épaule postérieure est engagée, Jacquemier sinon ; Zavanelli, symphyséotomie, cléidotomie et hystérotomie en dernier recours ; pas de traction excessive sur la tête, pas d'expression utérine, pas de rotation paradoxale ; épisiotomie non systématique ; après la naissance : gazométrie au cordon, examen pédiatrique, vérification du sphincter anal (risque d'HPP et de lésions périnéales), compte rendu détaillé, information du couple, débriefing d'équipe.

**Sources citées :**
- `CNGOF-DYSTOCIE-EPAULES-2015-S035` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Lors de la survenue d’une dystocie des épaules, si l’obstétricien n’est pas présent au moment de l’accouchement, il doit être systématiquement prévenu le plus rapidement possible (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S075` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 13 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Compte tenu de la morbidité néonatale associée à la dystocie des épaules et de l’importance d’un diagnostic précoce d’éventuelles lésions traumatiques pour une prise en charge adaptée, le pédiatre doit être informé immédiatement en cas de survenue d’une dystocie des épaules (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S036` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Il est souhaitable, si l’organisation locale le permet, de demander l’aide d’une 3e personne afin de faciliter la réalisation de la manœuvre de McRoberts (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S037` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « La patiente doit être correctement installée en position gynécologique (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S038` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « L’analgésie/anesthésie doit être optimale afin de faciliter les manœuvres obstétricales (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S039` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « Il existe un lien entre la rapidité des manœuvres et le risque d’asphyxie néonatale, ainsi les manœuvres doivent être réalisées le plus rapidement possible (grade B). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S044` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Du fait de sa simplicité de réalisation, de son efficacité et de sa faible morbidité, il est recommandé en cas de dystocie des épaules de réaliser dans un 1er temps une manœuvre de McRoberts (grade C), associée ou non à une pression sus-pubienne. »
- `CNGOF-DYSTOCIE-EPAULES-2015-S046` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9, p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Le schéma suivant est proposé, il doit cependant être adapté à l’expérience de l’opérateur (accord professionnel) : - si l’épaule postérieure est engagée, la manœuvre de Wood inversée est réalisée de façon préférentielle ; - si l’épaule postérieure n’est pas engagée, la manœuvre de Jacquemier est réalisée de façon préférentielle. »
- `CNGOF-DYSTOCIE-EPAULES-2015-S048` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Les manœuvres de Zavanelli, la symphyséotomie, la cléidotomie et la laparotomie avec hystérotomie ne doivent être utilisées qu’en dernier recours après échec des autres manœuvres de 1re et 2e intention réalisées dans de bonnes conditions et à plusieurs reprises (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S040` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Il est recommandé de ne pas tirer de façon excessive sur la tête fœtale, ni vers le bas, ni latéralement (grade C). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S041` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Il est recommandé de ne pas réaliser d’expression utérine (grade C). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S042` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Il est recommandé de ne pas réaliser de rotation paradoxale c’est-à-dire de faire pivoter la tête fœtale vers le dos fœtal (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S049` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Lors de la réalisation de manœuvres obstétricales pour traiter une dystocie des épaules, il n’est pas nécessaire de réaliser systématiquement une épisiotomie (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S043` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 9 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Il est recommandé de réaliser systématiquement une gazométrie au cordon en cas de dystocie des épaules (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S076` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 13 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « L’enfant devra être examiné systématiquement par un pédiatre (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S054` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Grade C (CNGOF, gradation HAS) ; NP3 (niveau de preuve des données citées dans la phrase), recommandation) : « Après la survenue d’une dystocie des épaules, le risque d’hémorragie du post-partum et de lésions périnéales sévères est augmenté (NP3), la vérification systématique de l’intégrité du sphincter anal doit être réalisée (grade C). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S052` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Les informations devant au mieux figurer dans le compte rendu de l’accouchement sont : le ou les noms des praticiens (sages-femmes et médecins) ayant réalisé l’accouchement et les manœuvres, le côté du dos fœtal ou le côté de l’épaule antérieure, la description précise de toutes les manœuvres réalisées (plutôt que seulement le nom de la manœuvre réalisée), le recours à une épisiotomie, l’appel de l’anesthésiste et du pédiatre, le score d’Apgar, le résultat de la gazométrie au cordon réalisée à la naissance et l’examen pédiatrique (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S056` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Les circonstances de l’accouchement doivent être expliquées à la patiente et son conjoint après l’accouchement et cette information doit être renouvelée lors du séjour en suites de couches (accord professionnel). »
- `CNGOF-DYSTOCIE-EPAULES-2015-S057` (CNGOF, La dystocie des épaules : recommandations pour la pratique clinique (texte court) (2015), p. 10 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Un débriefing avec l’ensemble de l’équipe ayant pris en charge la patiente au moment de la dystocie des épaules avec manœuvres de 2e intention est encouragé (accord professionnel). »

**Notes d'interprétation :** Alerte d'urgence sans seuil.

**Limites :** RPC CNGOF 2015 (dystocie des épaules) ; décision de l'équipe obstétricale.

**Cas de test embarqués :** dystocie → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `shoulder_dystocia_current`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (CNGOF 2015), même remarque : situation gérée en salle, pas saisie en temps réel.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 13. `OB-PALU-001` — Paludisme pendant la grossesse : grave, artésunate IV ou IM à tous les trimestres ; P. falciparum non compliqué, artéméther-luméfantrine au premier trimestre, CTA ensuite ; pas de primaquine pendant la grossesse ; chimioprévention et moustiquaires en zone d'endémie (OMS 2026)

Alerte · gravité **critique** · priorité 85 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (paludisme) · fichier `paludisme.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Paludisme pendant la grossesse (P. falciparum non compliqué ; grave ; P. vivax ou ovale) (`malaria_pregnancy`) renseigné(e)

**Message affiché :**
> Paludisme pendant la grossesse : pas de primaquine (grossesse et allaitement d'un nourrisson de moins d'un mois) ; en zone d'endémie, traitement préventif intermittent à intervalles fixés pour toutes les femmes enceintes et moustiquaires imprégnées via les consultations prénatales ; avis spécialisé.
>
> *Branche (si Paludisme pendant la grossesse (P. falciparum non compliqué ; grave ; P. vivax ou ovale) (`malaria_pregnancy`) ∈ {grave})* : Paludisme grave : artésunate IV ou IM pendant au moins 24 h jusqu'à tolérance orale, puis 3 jours de CTA, à tous les trimestres.
>
> *Branche (si Paludisme pendant la grossesse (P. falciparum non compliqué ; grave ; P. vivax ou ovale) (`malaria_pregnancy`) ∈ {falciparum_non_complique})* : P. falciparum non compliqué : artéméther-luméfantrine au premier trimestre ; ensuite, une des CTA recommandées.
>
> *Branche (si Paludisme pendant la grossesse (P. falciparum non compliqué ; grave ; P. vivax ou ovale) (`malaria_pregnancy`) ∈ {vivax_ovale})* : P. vivax ou ovale : pas de primaquine pendant la grossesse ; chimioprophylaxie hebdomadaire par chloroquine jusqu'à la fin de la grossesse et de l'allaitement, puis primaquine selon le statut G6PD.

**Sources citées :**
- `WHO-MALARIA-2026-B039` (OMS (WHO), WHO guidelines for malaria (2026), p. 18 (pages du PDF), forte pour (« Strong recommendation for ») ; Very low certainty evidence, recommandation) : « In low-transmission areas, a single dose of 0.25 mg/kg bw primaquine should be given with an ACT to patients with P. falciparum malaria (except pregnant women, infants aged < 1 months and women breastfeeding infants aged < 1 months) to reduce transmission. G6PD testing is not required. »
- `WHO-MALARIA-2026-B021` (OMS (WHO), WHO guidelines for malaria (2026), p. 11 (pages du PDF), forte pour (« Strong recommendation for ») ; Moderate certainty evidence, recommandation) : « In malaria-endemic areas, pregnant women of all gravidities should be given antimalarial medicine at predetermined intervals to reduce disease burden in pregnancy and adverse pregnancy and birth outcomes. »
- `WHO-MALARIA-2026-B008` (OMS (WHO), WHO guidelines for malaria (2026), p. 7 (pages du PDF), Good practice statement (non gradé), recommandation) : « To achieve and maintain optimal ITN coverage, countries should apply mass free net distribution through campaigns, combined with other locally appropriate delivery mechanisms such as continuous distribution using antenatal care (ANC) clinics and the Expanded Programme on Immunization (EPI). Recipients of ITNs should be advised (through appropriate communication strategies) to continue using their nets, irrespective of the condition and age of the net, until a replacement net is available. »
- `WHO-MALARIA-2026-B055` (OMS (WHO), WHO guidelines for malaria (2026), p. 22 (pages du PDF), forte pour (« Strong recommendation for ») ; High certainty evidence, recommandation) : « Adults and children with severe malaria (including infants, pregnant women in all trimesters and lactating women) should be treated with intravenous or intramuscular artesunate for at least 24 h and until they can tolerate oral medication. Once a patient has received at least 24 h of parenteral therapy and can tolerate oral therapy, treatment should be completed with 3 days of an ACT. »
- `WHO-MALARIA-2026-B040` (OMS (WHO), WHO guidelines for malaria (2026), p. 18, p. 19 (pages du PDF), forte pour (« Strong recommendation for ») ; Low certainty evidence, recommandation) : « Pregnant women with uncomplicated P. falciparum malaria should be treated with artemether-lumefantrine during the first trimester. »
- `WHO-MALARIA-2026-B035` (OMS (WHO), WHO guidelines for malaria (2026), p. 17 (pages du PDF), forte pour (« Strong recommendation for ») ; High certainty evidence, recommandation) : « Children and adults with uncomplicated P. falciparum malaria should be treated with one of the following ACTs*: • artemether-lumefantrine (AL) • artesunate-amodiaquine (AS+AQ) • artesunate-mefloquine (ASMQ) • dihydroartemisinin-piperaquine (DHAP) • artesunate + sulfadoxine-pyrimethamine (AS+SP) • artesunate-pyronaridine (ASPY) (2022) »
- `WHO-MALARIA-2026-B051` (OMS (WHO), WHO guidelines for malaria (2026), p. 21 (pages du PDF), forte pour (« Strong recommendation for ») ; Moderate certainty evidence, recommandation) : « To prevent relapse, children and adult (except pregnant women, infants aged < 1 months and women breastfeeding infants aged < 1 months, and people with G6PD deficiency), primaquine should be given at a high total dose (7 mg/kg) at 0.5 mg/kg/day for 14 days or 1 mg/kg/day for 7 days for prevention of relapses in patients with uncomplicated P. vivax or P. ovale malaria. »
- `WHO-MALARIA-2026-B054` (OMS (WHO), WHO guidelines for malaria (2026), p. 21, p. 22 (pages du PDF), conditionnelle pour (« Conditional recommendation for ») ; Moderate certainty evidence, recommandation) : « In women who are pregnant or breastfeeding, weekly chemoprophylaxis with chloroquine can be given until delivery and breastfeeding are completed, then, on the basis of G6PD status, primaquine can be given to prevent future relapse. »

**Notes d'interprétation :** Forme saisie par le médecin ; trimestre calculé à partir du terme.

**Limites :** OMS 2026 (paludisme) ; aucune dose dans les messages ; recommandations françaises du voyageur non présentes dans la base.

**Cas de test embarqués :** grave → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `malaria_pregnancy`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Conforme (OMS 2026). La variable n'a que des valeurs de paludisme avéré : « renseigné » signifie bien paludisme présent, pas de faux déclenchement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 14. `OB-PE-SEV-001` — Prééclampsie sévère : sulfate de magnésium pour prévenir l'éclampsie, antihypertenseur, naissance selon le terme (avant 34 SA, expectative si surveillable ; 34 à 36+6 SA, expectative possible ; à terme, naissance rapide) (OMS 2011, ESC 2025)

Alerte · gravité **critique** · priorité 95 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (hypertension et grossesse) · fichier `hta_preeclampsie.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Prééclampsie sévère (définition NICE NG133 : HTA sévère résistante au traitement ou associée à céphalées, scotomes, nausées ou vomissements, douleur épigastrique, oligurie, aggravation biologique, retentissement fœtal) (`preeclampsia_severe`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` < 34 weeks — « before 34 weeks of gestation »
- `ga_completed_weeks` ≤ 36 weeks — « between 34 and 36 (plus 6 days) weeks »
- `ga_completed_weeks` > 36 weeks — « between 34 and 36 (plus 6 days) weeks »

**Message affiché :**
> URGENCE : prééclampsie sévère : sulfate de magnésium en prévention de l'éclampsie, de préférence aux autres anticonvulsivants, selon le schéma complet IV ou IM (dose de charge puis transfert si le schéma complet est impossible) ; traitement antihypertenseur de l'HTA sévère (labétalol IV, urapidil, nicardipine, nifédipine orale d'action courte ou méthyldopa ; hydralazine IV en deuxième intention), molécule selon l'expérience et la disponibilité ; HELLP : pas de corticoïdes dans le seul but de le traiter ; œdème aigu du poumon : trinitrine IV ; après l'accouchement, poursuivre l'antihypertenseur.
>
> *Branche (si **toutes** les conditions suivantes :; Œdème aigu du poumon (`pulmonary_oedema`) renseigné(e); Œdème aigu du poumon (`pulmonary_oedema`) = oui)* : Œdème aigu du poumon associé : trinitrine en perfusion IV.
>
> *Branche (si **toutes** les conditions suivantes :; Fœtus considéré comme viable (`fetus_viable`) renseigné(e); Fœtus considéré comme viable (`fetus_viable`) = non)* : Fœtus non viable ou ne pouvant l'être dans une à deux semaines : déclenchement du travail.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 34 weeks)* : Avant 34 SA, fœtus viable : expectative si l'HTA est contrôlée, sans aggravation des dysfonctions d'organe ni souffrance fœtale, et si la surveillance est possible.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) renseigné(e); Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) ≤ 36 weeks)* : 34 à 36+6 SA, fœtus viable : expectative possible dans les mêmes conditions.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) renseigné(e); Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) > 36 weeks)* : À terme : naissance rapide.

**Sources citées :**
- `WHO-PE-ECLAMPSIA-2011-R06` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; High (qualité des preuves GRADE), recommandation) : « Magnesium sulfate is recommended for the prevention of eclampsia in women with severe pre-eclampsia in preference to other anticonvulsants. »
- `WHO-PE-ECLAMPSIA-2011-R08` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Moderate (qualité des preuves GRADE), recommandation) : « The full intravenous or intramuscular magnesium sulfate regimens are recommended for the prevention and treatment of eclampsia. »
- `WHO-PE-ECLAMPSIA-2011-R09` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), faible (« Weak ») ; Very low (qualité des preuves GRADE), recommandation) : « For settings where it is not possible to administer the full magnesium sulfate regimen, the use of magnesium sulfate loading dose followed by immediate transfer to a higher level health-care facility is recommended for women with severe pre-eclampsia and eclampsia. »
- `WHO-PE-ECLAMPSIA-2011-R04` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves GRADE), recommandation) : « Women with severe hypertension during pregnancy should receive treatment with antihypertensive drugs. »
- `ESC-CVD-PREG-2025-RT13-07` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In severe hypertension, drug treatment with i.v. labetalol, urapidil, nicardipine, or oral short acting nifedipine or methyldopa is recommended for acute reduction in blood pressure. Intravenous hydralazine is a second-line option. »
- `WHO-PE-ECLAMPSIA-2011-R05` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), faible (« Weak ») ; Very low (qualité des preuves GRADE), recommandation) : « The choice and route of administration of an antihypertensive drug for severe hypertension during pregnancy, in preference to others, should be based primarily on the prescribing clinician's experience with that particular drug, its cost and local availability. »
- `WHO-PE-ECLAMPSIA-2011-R23` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 11 (pages du PDF), faible (« Weak ») ; Very low (qualité des preuves GRADE), recommandation) : « The use of corticosteroids for the specific purpose of treating women with HELLP syndrome is not recommended. »
- `ESC-CVD-PREG-2025-RT13-08` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In pre-eclampsia associated with pulmonary oedema, nitroglycerine given as an i.v. infusion is recommended. »
- `WHO-PE-ECLAMPSIA-2011-R15` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves GRADE), recommandation) : « In women treated with antihypertensive drugs antenatally, continued antihypertensive treatment postpartum is recommended. »
- `WHO-PE-ECLAMPSIA-2011-R10` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves GRADE), recommandation) : « Induction of labour is recommended for women with severe pre-eclampsia at a gestational age when the fetus is not viable or unlikely to achieve viability within one or two weeks. »
- `WHO-PE-ECLAMPSIA-2011-R11` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), faible (« Weak ») ; Very low (qualité des preuves GRADE), recommandation) : « In women with severe pre-eclampsia, a viable fetus and before 34 weeks of gestation, a policy of expectant management is recommended, provided that uncontrolled maternal hypertension, increasing maternal organ dysfunction or fetal distress are absent and can be monitored. »
- `WHO-PE-ECLAMPSIA-2011-R12` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), faible (« Weak ») ; Very low (qualité des preuves GRADE), recommandation) : « In women with severe pre-eclampsia, a viable fetus and between 34 and 36 (plus 6 days) weeks of gestation, a policy of expectant management may be recommended, provided that uncontrolled maternal hypertension, increasing maternal organ dysfunction or fetal distress are absent and can be monitored. »
- `WHO-PE-ECLAMPSIA-2011-R13` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Low (qualité des preuves GRADE), recommandation) : « In women with severe pre-eclampsia at term, early delivery is recommended. »

**Notes d'interprétation :** Prééclampsie sévère saisie par le médecin (définition NICE NG133) ; terme calculé ; seuils de terme : « before 34 weeks » (strict) et « between 34 and 36 (plus 6 days) » (34 SA révolues à 36 SA révolues) ; aucune dose (la source n'en imprime pas).

**Limites :** NICE NG133 (2023) et NG201 (2021), ESC 2025 (RT13), OMS 2011 ; aucune RPC française sur l'HTA de la grossesse dans la base ; molécules citées sans dose ; l'HTA sévère relève de OB-HTA-SEV-001.

**Cas de test embarqués :** 31 SA → remplie

**Données depuis le dossier de l'application :** complète

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : à corriger.** (1) Le moteur n'affiche que la première branche vraie. La branche « œdème aigu du poumon » est en tête : en cas d'OAP, la conduite selon le terme (avant 34 SA, 34 à 36+6, à terme) n'est plus affichée, alors que c'est précisément la situation où la décision de naissance compte le plus. Proposition : mettre les branches du terme en premier et faire figurer l'OAP dans le message général (« si œdème aigu du poumon associé : trinitrine IV »), ou faire de l'OAP une règle séparée. (2) Type « alerte » alors que le message commence par « URGENCE » : proposition de passer le type en « urgence » (gravité déjà critique), pour que l'affichage soit cohérent avec OB-HTA-SEV-001.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 15. `GY-TORSION-001` — Torsion d'annexe suspectée (ACOG CO 783)

Urgence · gravité **élevée** · priorité 90 · version 1.0.1 · signée le 2026-12-05 · domaine gynecologie (torsion d'annexe) · fichier `urgences.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Torsion d'annexe suspectée (`adnexal_torsion_suspected`) = oui

**Message affiché :**
> URGENCE : torsion d'annexe suspectée ; la source indique une intervention rapide.

**Sources citées :**
- `ACOG-CO-783-2019-R06` (ACOG, Adnexal Torsion in Adolescents (Committee Opinion No. 783) (2019), p. 1, Non graduée (ACOG Committee Opinion), conduite) : « If ovarian torsion is suspected, timely intervention with diagnostic laparoscopy is indicated to preserve ovarian function and future fertility. »
- `ACOG-CO-783-2019-R03` (ACOG, Adnexal Torsion in Adolescents (Committee Opinion No. 783) (2019), p. 1, Non graduée (ACOG Committee Opinion), aucun critère clinique ou d'imagerie ne confirme le diagnostic) : « There are no clinical or imaging criteria sufficient to confirm the preoperative diagnosis of adnexal torsion. »

**Limites :** Document ACOG consacré aux adolescentes ; application à toutes les patientes décidée par le relecteur clinique le 05/12/2026.

**Cas de test embarqués :** suspicion → remplie ; pas de suspicion → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** 
- ⚠ Type « urgence » avec une gravité « élevée » : cohérence à confirmer.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Type « urgence » avec gravité « élevée » : cohérent. La torsion est une urgence chirurgicale pour sauver l'ovaire, rarement une menace vitale immédiate ; la gravité critique est réservée aux menaces vitales.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 16. `GY-IGH-GRAV-001` — IGH compliquée avec signes de gravité : prise en charge chirurgicale à envisager rapidement après antibiothérapie probabiliste et mise en condition (CNGOF/SPILF 2018)

Alerte · gravité **élevée** · priorité 75 · version 1.0.0 · signée le 2026-12-06 · domaine gynecologie (infections génitales hautes) · fichier `infections.json`

**S'applique si :**
- **au moins une** des conditions suivantes :
  - Infection génitale haute suspectée (appréciation du médecin) (`igh_suspected`) = oui
  - Diagnostic clinique d'infection génitale haute probable (appréciation du médecin) (`igh_clinically_probable`) = oui
  - Abcès tubo-ovarien diagnostiqué (`tubo_ovarian_abscess`) = oui

**Se déclenche si :**
- Signes de gravité d'une infection génitale haute (appréciation du médecin) (`igh_severity_signs`) = oui

**Message affiché :**
> Signes de gravité : prise en charge chirurgicale à envisager rapidement, après instauration d'une antibiothérapie probabiliste et mise en condition adaptée ; cœlioscopie de préférence ; drainage préférable à l'exérèse.

**Sources citées :**
- `CNGOF-SPILF-IGH-2018-S036` (CNGOF, Les infections génitales hautes : mise à jour des recommandations pour la pratique clinique (texte court, CNGOF et SPILF) (2018), p. 9 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « 22. En présence de signes de gravité, une prise en charge chirurgicale des IGH compliquées doit être envisagée rapidement après instauration d’une antibiothérapie probabiliste et mise en conditions adaptées (grade B). »
- `CNGOF-SPILF-IGH-2018-S037` (CNGOF, Les infections génitales hautes : mise à jour des recommandations pour la pratique clinique (texte court, CNGOF et SPILF) (2018), p. 9 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « La chirurgie doit être réalisée de préférence par cœlioscopie (grade C). »
- `CNGOF-SPILF-IGH-2018-S038` (CNGOF, Les infections génitales hautes : mise à jour des recommandations pour la pratique clinique (texte court, CNGOF et SPILF) (2018), p. 9 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Le drainage est préférable à l’exérèse (grade C). »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-IGH-COMPL-001` (validated) : « la ceftriaxone 1 à 2 g/j IV (2 g si signes de gravité ou poids > 80 kg) jusqu’à amélioration clinique, associée à la doxycycline 100 mg x 2/j, IV ou PO, et au métronidazole 500 mg x 3/j, IV ou PO, avec un relais par la doxycycline et le métronidazole aux mêmes posologies par voie orale pendant 14 jours au total (grade B) » (CNGOF-SPILF-IGH-2018-S039)

**Notes d'interprétation :** « Signes de gravité » : appréciation du médecin (non énumérés dans les énoncés extraits). Le sepsis maternel a sa propre règle d'urgence (OB-SEPSIS-001).

**Limites :** CNGOF/SPILF 2018 (infections génitales hautes) ; décision du médecin. Aucune molécule ni dose proposée par le moteur : les schémas sont dans la source.

**Cas de test embarqués :** signes de gravité → remplie ; pas de signe de gravité → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `igh_clinically_probable`, `igh_severity_signs`, `igh_suspected`, `tubo_ovarian_abscess`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 17. `GY-IST-DAB-ORIENT-001` — Douleur abdominale basse chez une femme sexuellement active : situations imposant une évaluation chirurgicale ou gynécologique (OMS 2021)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-06 · domaine gynecologie (IST) · fichier `infections.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Femme sexuellement active (`sexually_active`) = oui
  - Douleur abdominale ou pelvienne (`abdominal_or_pelvic_pain`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Retard ou absence de règles (`missed_or_overdue_period`) = oui
  - Accouchement, avortement ou fausse couche récents (`recent_delivery_abortion_or_miscarriage`) = oui
  - Défense et/ou douleur à la décompression abdominale (`abdominal_guarding_or_rebound`) = oui
  - Saignement vaginal anormal au-delà de simples spottings (`abnormal_bleeding_beyond_spotting`) = oui
  - Masse abdominale (`abdominal_mass`) = oui
  - Lésion cervicale suspecte (`suspected_cervical_lesion`) = oui

**Message affiché :**
> Douleur abdominale basse avec retard de règles, accouchement, avortement ou fausse couche récents, défense ou douleur à la décompression, saignement anormal au-delà de spottings, masse abdominale ou lésion cervicale suspecte : orientation vers une évaluation chirurgicale ou gynécologique.

**Sources citées :**
- `WHO-STI-SYMPTOMATIC-2021-S3-14` (OMS (WHO), Guidelines for the management of symptomatic sexually transmitted infections (2021), p. 14 (page du PDF), Good practice statement (OMS) - pas de gradation GRADE, recommandation) : « WHO suggests the following. 1. Treat for pelvic inflammatory disease on the same visit. 2. Test for infection with N. gonorrhoeae and C. trachomatis and, if available, M. genitalium, to support partner management when tests are available. 3. Schedule follow-up assessment three days later to assess for clinical improvement, and if the woman has not improved, refer for further assessment. For women with lower abdominal pain with any of the following conditions, good practice includes referral to surgical or gynaecological assessment: • missed or overdue period; • recent delivery, abortion or miscarriage; • abdominal guarding and/or rebound tenderness; • abnormal vaginal bleeding in excess of s […] »
- `WHO-STI-SYMPTOMATIC-2021-S3-12` (OMS (WHO), Guidelines for the management of symptomatic sexually transmitted infections (2021), p. 13 (page du PDF), Good practice statement (OMS) - pas de gradation GRADE, recommandation) : « Good practice includes: • taking a medical and sexual history and assessing the risk of STIs; • performing a physical examination, including abdominal and pelvic examination, to assess for pelvic inflammatory disease, surgical conditions or pregnancy and vulvovaginal examination to visualize any lesions, overt genital discharge, vulval erythema and excoriations; • performing a bimanual digital examination of the vagina (1) to assess for cervical motion tenderness or pain with palpation of the pelvic area to exclude pelvic inflammatory disease; and (2) to assess for the presence of vaginal discharge and the colour and consistency of the discharge on the glove; and • offering HIV and syphilis  […] »
- `WHO-STI-SYMPTOMATIC-2021-S3-11` (OMS (WHO), Guidelines for the management of symptomatic sexually transmitted infections (2021), p. 16 (page du PDF), Conditionnelle (conditional) - GRADE ; Certitude des preuves : low (GRADE) - telle qu'imprimée : « Conditional recommendation; low-certainty evidence », recommandation) : « For sexually active women with symptom of lower abdominal pain, WHO suggests assessing for pelvic inflammatory disease and treating syndromically. »

**Notes d'interprétation :** Alerte d'orientation ; un test de grossesse positif relève aussi du diagnostic différentiel validé (GEU jamais écartée).

**Limites :** OMS 2021, IST symptomatiques (rang 4 de la politique de preuves ; aucune source française équivalente dans la base) ; décision du médecin. Aucune molécule ni dose proposée par le moteur.

**Cas de test embarqués :** défense abdominale → remplie ; aucune situation → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `abdominal_guarding_or_rebound`, `abdominal_mass`, `abdominal_or_pelvic_pain`, `abnormal_bleeding_beyond_spotting`, `missed_or_overdue_period`, `recent_delivery_abortion_or_miscarriage`, `sexually_active`, `suspected_cervical_lesion`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 18. `GY-THM-SAIGN-001` — Saignement non programmé sous THM systémique au-delà des délais attendus (NICE NG23 1.8.4)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-06 · domaine gynecologie (ménopause) · fichier `gynecologie.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Consultation pour symptômes de la (péri)ménopause (`menopause_context`) = oui
  - Traitement hormonal systémique en cours (`systemic_hrt_current`) = oui
  - Hystérectomie totale (utérus absent) (`total_hysterectomy`) = non

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Saignement vaginal non programmé sous traitement hormonal (`unscheduled_vaginal_bleeding`) = oui
  - Mois depuis le début du traitement hormonal systémique (`systemic_hrt_months`) > 6 months
  - Mois depuis le dernier changement de dose ou de préparation (`months_since_hrt_change`) > 3 months

**Seuils et ancrage mot pour mot dans la source :**
- `systemic_hrt_months` > 6 months — « first 6 months »
- `months_since_hrt_change` > 3 months — « within any 3 months »

**Message affiché :**
> ALERTE : saignement non programmé au-delà des délais où il est attendu sous THM ; la source demande un avis médical rapide et renvoie aux recommandations sur le cancer de l'endomètre.

**Sources citées :**
- `NICE-NG23-2026-1.8.4` (NICE, Menopause: identification and management (NICE guideline NG23) (2026), p. 46, Recommandation NICE - verbe « explain » (force non qualifiée par la convention offer/consider), recommandation) : « Explain to people with a uterus that vaginal bleeding is a common side effect during the following timeframes and that they will be asked about this during their 3-month review: • during the first 6 months of taking systemic HRT or • within any 3 months of changing the dose or preparation of systemic HRT. Advise them to seek medical help promptly if they experience unscheduled vaginal bleeding beyond these timeframes. See the section on endometrial cancer in NICE's guideline on suspected cancer. »

**Notes d'interprétation :** « beyond these timeframes » : plus de 6 mois de THM ET plus de 3 mois depuis le dernier changement (6 et 3 mois exclus).

**Limites :** NICE NG23 (Royaume-Uni, mise à jour 2026) ; décision du médecin. Aucune molécule ni dose proposée par le moteur.

**Cas de test embarqués :** saignement à 9 mois, sans changement récent → remplie ; saignement à 4 mois → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `menopause_context`, `months_since_hrt_change`, `systemic_hrt_current`, `systemic_hrt_months`, `total_hysterectomy`, `unscheduled_vaginal_bleeding`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 19. `GY-TURNER-PREG-001` — Syndrome de Turner et projet de grossesse ou d'AMP : imagerie cardiovasculaire dans les 2 ans, avis cardiologue et médecine fœtale ; ASI > 2,5 cm/m2 : grossesse à éviter ; ASI > 2,0 ou autre facteur de risque : suivi péripartum en centre expert ; pression artérielle < 130/80 (Turner 2024)

Alerte · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-10 · domaine gynecologie (syndrome de Turner) · fichier `turner.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Syndrome de Turner (`turner_syndrome`) = oui
  - **au moins une** des conditions suivantes :
    - **toutes** les conditions suivantes :
      - Grossesse en cours (`pregnant`) renseigné(e)
      - Grossesse en cours (`pregnant`) = oui
    - **toutes** les conditions suivantes :
      - Projet de grossesse ou d'AMP (`pregnancy_or_art_planned`) renseigné(e)
      - Projet de grossesse ou d'AMP (`pregnancy_or_art_planned`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `aortic_size_index` > 2.5 cm/m2 — « ASI > 2.5 cm m−2 »
- `aortic_size_index` > 2.0 cm/m2 — « ASI > 2.0 cm m−2 »
- `aortic_size_index` ≤ 2.0 cm/m2 — « ASI <2.0 cm m−2 »

**Message affiché :**
> Syndrome de Turner, grossesse envisagée ou en cours : bilan cardiaque complet et conseil par un spécialiste de médecine fœtale et un cardiologue expert avant la grossesse (surtout en cas de don d'ovocytes ou d'embryons) ; IRM ou scanner cardiovasculaire au moins dans les 2 ans précédant la grossesse ou l'AMP ; pression artérielle < 130/80 mmHg en péripartum ; aspirine et antihypertenseurs selon les recommandations usuelles ; diagnostic prénatal si mosaïque enceinte spontanément ; consulter en urgence devant une douleur évocatrice de dissection.
>
> *Branche (si **toutes** les conditions suivantes :; Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) renseigné(e); Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) > 2.5 cm/m2)* : Dilatation aortique sévère (ASI > 2,5 cm/m2) : AMP et conception spontanée à éviter, surtout avec un autre facteur de risque de dissection.
>
> *Branche (si **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Autre facteur de risque de dissection aortique (bicuspidie, coarctation, HTA, croissance aortique rapide, antécédent de chirurgie ou de dissection aortique) (`turner_dissection_risk_factor`) renseigné(e); Autre facteur de risque de dissection aortique (bicuspidie, coarctation, HTA, croissance aortique rapide, antécédent de chirurgie ou de dissection aortique) (`turner_dissection_risk_factor`) = oui; **toutes** les conditions suivantes :; Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) renseigné(e); Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) > 2.0 cm/m2)* : Dilatation aortique (ASI > 2,0 cm/m2) ou autre facteur de risque de dissection : prise en charge cardiovasculaire péripartum individualisée par une équipe pluridisciplinaire, de préférence dans un centre ayant une expertise en chirurgie aortique et en syndrome de Turner.
>
> *Branche (si **toutes** les conditions suivantes :; Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) renseigné(e); Index de taille aortique (ASI, cm/m2) – syndrome de Turner (adulte et adolescente ≥ 15 ans) (`aortic_size_index`) ≤ 2.0 cm/m2; Autre facteur de risque de dissection aortique (bicuspidie, coarctation, HTA, croissance aortique rapide, antécédent de chirurgie ou de dissection aortique) (`turner_dissection_risk_factor`) = non)* : Faible risque : échographie cardiaque au moins une fois pendant la grossesse, idéalement vers 20 SA.

**Sources citées :**
- `TURNER-2024-R6.5` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁⨁⨁ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend thorough cardiac screening and appropriate counselling by a maternal–fetal medicine specialists and cardiologists with expertise in managing women with TS prior to planning a pregnancy, especially if oocyte or embryo donation is considered. (⨁⨁⨁⨁) »
- `TURNER-2024-R4.32` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend that cardiovascular imaging, ideally CMR or CT, should be performed at least within 2 years before planned pregnancy or assisted reproductive methods and repeated closer to pregnancy if recommended by a cardiovascular specialist (⨁⨁○○). »
- `TURNER-2024-R4.35` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend tight blood pressure control to a target of less than 130/80 mm Hg during the peripartum period. Antihypertensive therapies and low dose aspirin for the prevention of adverse pregnancy outcomes due to preeclampsia and related hypertensive disorders should be administered according to current clinical practice guidelines (⨁⨁○○). »
- `TURNER-2024-R1.13` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁⨁○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend that preimplantation testing can be offered to individuals with TS who want to use their own oocytes for pregnancies. TS individuals with mosaicism (45,X/46,XX), who become pregnant spontaneously, should be offered prenatal diagnostic testing (⨁⨁⨁○). »
- `TURNER-2024-R4.12` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend that individuals with TS, especially with aortic dilation or BAV, should be counseled to seek prompt evaluation if they experience acute symptoms consistent with aortic dissection, such as chest, neck, shoulder, back, or flank discomfort, particularly if it is sudden in onset and severe (⨁⨁○○). »
- `TURNER-2024-R4.34` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), faible (« suggest » = weak recommendation, convention imprimée dans le résumé) ; ⨁○○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « In the presence of severe aortic dilation (AHI > 25 mm m−1, ASI > 2.5 cm m−2, or Z > 4) and especially when other risk factors for aortic dissection are present (previous aortic surgery, previous aortic dissection, or rapid aortic diameter increase (>3 mm year−1), BAV, hypertension, or aortic coarctation), we suggest that assisted reproductive technologies or spontaneous conception should be avoided (⨁○○○). »
- `TURNER-2024-R4.33` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁○○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « In the presence of aortic dilation (AHI > 20 mm m−1, ASI > 2.0 cm m−2, or Z > 2.5) or at least one other risk factor for dissection (BAV, aortic coarctation, hypertension, rapid aortic diameter increase), we recommend informed, individualized peripartum cardiovascular care by a multidisciplinary team that ideally should include a maternal–fetal medicine specialist and a cardiologist with expertise in managing women with TS, preferably in a center with expertise in aortic surgery and TS (⨁○○○). »
- `TURNER-2024-R4.36` (International Turner Syndrome Consensus Group (ESE, PES et sociétés partenaires), Clinical practice guidelines for the care of girls and women with Turner syndrome (2024), texte intégral XML (pas de pagination), forte (« recommend » = strong recommendation, convention imprimée dans le résumé) ; ⨁⨁○○ (qualité des preuves, échelle ⨁○○○ à ⨁⨁⨁⨁), recommandation) : « We recommend obtaining a TTE at least once during pregnancies in low-risk women (AHI < 20 mm m−1, Z < 2.5, ASI <2.0 cm m−2 and no BAV, aortic coarctation, hypertension, or rapid aortic diameter increase), ideally around 20 weeks of gestation (⨁⨁○○). »

**Notes d'interprétation :** ASI en cm/m2 ; seuils stricts (> 2,0 et > 2,5) ; la source ne classe pas une valeur exactement égale à 2,0, rangée ici avec le faible risque.

**Limites :** Guideline internationale du syndrome de Turner 2024 ; prise en charge par une équipe experte ; aucune dose.

**Cas de test embarqués :** ASI 2.6 → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `pregnancy_or_art_planned`, `turner_syndrome`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** 
- ⚠ Seuil inclusif (≤ 2.0) alors que l'ancre est stricte : « ASI <2.0 cm m−2 ».

**Avis proposé (expert, à confirmer par le relecteur) : à discuter.** La source écrit « ASI < 2.0 » pour le groupe à moindre risque ; la règle range 2,0 exactement dans ce groupe (≤ 2,0). Proposition, par prudence : ranger 2,0 exactement dans le groupe le plus surveillé (suivi péripartum en centre expert), c'est-à-dire utiliser « < 2,0 » comme la source.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 20. `GY-VIOL-001` — Violences conjugales révélées : soutien de première ligne (écoute sans jugement, sécurité, ressources), consultation en privé et confidentielle ; pas de dépistage universel ; pendant la grossesse, accompagnement renforcé ; pas de signalement obligatoire à la police (OMS 2013)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-10 · domaine gynecologie (violences) · fichier `violences.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Violences conjugales ou intrafamiliales révélées (`intimate_partner_violence_disclosed`) = oui

**Message affiché :**
> Violences révélées : soutien immédiat de première ligne (sans jugement, aide pratique, écoute sans pression, information sur les ressources juridiques et autres, sécurité de la femme et des enfants, soutien social) ; consultation en privé, confidentialité et ses limites expliquées ; troubles psychiques associés : prise en charge ; TCC ou EMDR si besoin ; enfants exposés : intervention psychothérapeutique ; signalement aux autorités proposé si la femme le souhaite ; maltraitance d'enfant ou danger vital : signalement selon la loi.
>
> *Branche (si **toutes** les conditions suivantes :; Grossesse en cours (`pregnant`) renseigné(e); Grossesse en cours (`pregnant`) = oui)* : Grossesse : accompagnement d'autonomisation de courte à moyenne durée et soutien, avec un volet sécurité, par des intervenants formés.

**Sources citées :**
- `WHO-IPV-SV-2013-R01` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 13 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Women who disclose any form of violence by an intimate partner (or other family member) or sexual assault by any perpetrator should be offered immediate support. Health-care providers should, as a minimum, offer first- line support when women disclose violence. First-line support includes: • being non-judgemental and supportive and validating what the woman is saying • providing practical care and support that responds to her concerns, but does not intrude • asking about her history of violence, listening carefully, but not pressuring her to talk (care should be taken when discussing sensitive topics when interpreters are involved) • helping her access information about resources, including  […] »
- `WHO-IPV-SV-2013-R05` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 14 (pages du PDF), forte (« Strong ») ; Indirect evidence, variable (varies with intervention, see http://www. who.int/mental_ health/mhgap/ evidence/en/ ) (qualité des preuves, telle qu'imprimée), recommandation) : « Women with a pre-existing diagnosed or partner violence-related mental disorder (such as depressive disorder or alcohol use disorder) who are experiencing intimate partner violence should receive mental health care for the disorder (in accordance with the WHO Mental Health Gap Action Programme (mhGAP) intervention guide, 2010), delivered by health-care professionals with a good understanding of violence against women. »
- `WHO-IPV-SV-2013-R06` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 14 (pages du PDF), forte (« Strong ») ; Low–moderate (qualité des preuves, telle qu'imprimée), recommandation) : « Cognitive behavioural therapy (CBT) or eye movement desensitization and reprocessing (EMDR) interventions, delivered by health-care professionals with a good understanding of violence against women, are recommended for women who are no longer experiencing violence but are suffering from post- traumatic stress disorder (PTSD). »
- `WHO-IPV-SV-2013-R09` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 14 (pages du PDF), conditionnelle (« Conditional ») ; Moderate (qualité des preuves, telle qu'imprimée), recommandation) : « Where children are exposed to intimate partner violence at home, a psychotherapeutic intervention, including sessions where they are with, and sessions where they are without their mother, should be offered, although the extent to which this would apply in low- and middle- income settings is unclear. »
- `WHO-IPV-SV-2013-R37` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 19 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves, telle qu'imprimée), recommandation) : « Mandatory reporting of intimate partner violence to the police by the health-care provider is not recommended. However, health-care providers should offer to report the incident to the appropriate authorities (including the police) if the woman wants this and is aware of her rights. »
- `WHO-IPV-SV-2013-R38` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 19 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves, telle qu'imprimée), recommandation) : « Child maltreatment and life-threatening incidents must be reported to the relevant authorities by the health-care provider, where there is a legal requirement to do so. »
- `WHO-IPV-SV-2013-R02` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 13 (pages du PDF), conditionnelle (« Conditional ») ; Low–moderate (qualité des preuves, telle qu'imprimée), recommandation) : « “Universal screening” or “routine enquiry” (i.e. asking women in all health-care encounters) should not be implemented. »
- `WHO-IPV-SV-2013-R03` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 13 (pages du PDF), forte (« Strong ») ; Indirect evidence (qualité des preuves, telle qu'imprimée), recommandation) : « Health-care providers should ask about exposure to intimate partner violence when assessing conditions that may be caused or complicated by intimate partner violence (see Box 1: Examples of clinical conditions associated with intimate partner violence, p. 19), in order to improve diagnosis/identification and subsequent care (see recommendation 30). »
- `WHO-IPV-SV-2013-R08` (OMS (WHO), Responding to intimate partner violence and sexual violence against women: WHO clinical and policy guidelines (2013), p. 14 (pages du PDF), conditionnelle (« Conditional ») ; Low (qualité des preuves, telle qu'imprimée), recommandation) : « Pregnant women who disclose intimate partner violence should be offered brief to medium-duration empowerment counselling (up to 12 sessions) and advocacy/support, including a safety component, offered by trained service providers where health-care systems can support this. The extent to which this may apply to settings outside of antenatal care, or its feasibility in low- or middle-income countries, is uncertain. »

**Notes d'interprétation :** Révélation saisie par le médecin ; le cadre légal du signalement relève du droit national.

**Limites :** OMS 2013 (violences conjugales et sexuelles) ; aucune recommandation française dans la base ; cadre légal français du signalement non encodé.

**Cas de test embarqués :** enceinte → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `intimate_partner_violence_disclosed`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 21. `EC-PRAEVIA-001` — Placenta prævia : prævia majeur ou utérus cicatriciel, échographie vers 28 SA ; voie vaginale si prævia postérieur ; prævia et antécédent de césarienne ou de chirurgie utérine : spectre du placenta accreta à rechercher, prise en charge en centre expert ; vasa prævia : examen endovaginal ciblé (ISUOG 2024)

Alerte · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (placenta) · fichier `echographie_t3.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) renseigné(e)
  - **toutes** les conditions suivantes :
    - Facteur de risque de vasa prævia ou vasa prævia déjà identifiée (`vasa_previa_risk`) renseigné(e)
    - Facteur de risque de vasa prævia ou vasa prævia déjà identifiée (`vasa_previa_risk`) = oui

**Message affiché :**
> Anomalie d'insertion placentaire ou des vaisseaux : localisation placentaire à chaque échographie du 3e trimestre.
>
> *Branche (si **toutes** les conditions suivantes :; Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) renseigné(e); **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) renseigné(e); Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) = oui; **toutes** les conditions suivantes :; Antécédent de chirurgie utérine (myomectomie, autre) en dehors de la césarienne (`prior_uterine_surgery`) renseigné(e); Antécédent de chirurgie utérine (myomectomie, autre) en dehors de la césarienne (`prior_uterine_surgery`) = oui)* : Placenta prævia et antécédent de césarienne ou de chirurgie utérine : échographie détaillée pour un spectre du placenta accreta ; à considérer comme un accreta potentiel quel que soit le résultat, prise en charge dans un centre expérimenté ; IRM possible si localisation inhabituelle (postérieure, site de myomectomie) ou échographie non concluante.
>
> *Branche (si **toutes** les conditions suivantes :; Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) renseigné(e); Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) ∈ {majeur})* : Placenta prævia majeur : échographie vers 28 SA.
>
> *Branche (si **toutes** les conditions suivantes :; Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) renseigné(e); Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) ∈ {posterieur_suspect})* : Prævia postérieur suspecté : voie endovaginale de préférence.
>
> *Branche (si **toutes** les conditions suivantes :; Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) renseigné(e); Placenta prævia (recouvrant ou marginal majeur ; mineur ; postérieur suspecté) (`placenta_previa`) ∈ {mineur})* : Placenta prævia mineur : contrôle plus tard au 3e trimestre.
>
> *Branche (si **toutes** les conditions suivantes :; Facteur de risque de vasa prævia ou vasa prævia déjà identifiée (`vasa_previa_risk`) renseigné(e); Facteur de risque de vasa prævia ou vasa prævia déjà identifiée (`vasa_previa_risk`) = oui)* : Risque de vasa prævia : examen endovaginal ciblé ; vasa prævia déjà vue : réévaluation au 3e trimestre.

**Sources citées :**
- `ISUOG-T3-2024-R03` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 5 (pages du PDF), Grade de recommandation C (ISUOG), recommandation) : « • Assessment of placental location should be a component of third-trimester ultrasound (GRADE OF RECOMMENDATION: C) »
- `ISUOG-T3-2024-R06` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 7 (pages du PDF), Grade de recommandation C (ISUOG), recommandation) : « • Women with placenta previa and prior Cesarean birth or uterine surgery should undergo a detailed ultrasound assessment to rule out PAS disorders (GRADE OF RECOMENDATION: C) »
- `ISUOG-T3-2024-R07` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 7 (pages du PDF), Good practice point (ISUOG), recommandation) : « • Irrespective of ultrasound ﬁndings, a woman with placenta previa and a prior Cesarean birth or uterine surgery should be considered as a potential case of PAS and managed in a center with experience in the surgical management of morbidly adherent placenta (GOOD PRACTICE POINT) »
- `ISUOG-T3-2024-R08` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 7 (pages du PDF), Good practice point (ISUOG), recommandation) : « • MRI can be considered in pregnancies at risk for PAS in uncommon locations, including pregnancies with posterior placenta previa and prior uterine scarring or if the placenta is implanted in the area of a prior myomectomy (GOOD PRACTICE POINT) »
- `ISUOG-T3-2024-R09` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 7 (pages du PDF), Good practice point (ISUOG), recommandation) : « • MRI can be considered in the case of inconclusive ultrasound diagnosis or in cases of severe PAS, especially when parametrial invasion is suspected (GOOD PRACTICE POINT) »
- `ISUOG-T3-2024-R04` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 5 (pages du PDF), Good practice point (ISUOG), recommandation) : « • Women with major placenta previa or a uterine scar may be offered a scan at around 28 weeks, while women with minor placenta previa may be assessed later in the third trimester (GOOD PRACTICE POINT) »
- `ISUOG-T3-2024-R05` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 5 (pages du PDF), Grade de recommandation B (ISUOG), recommandation) : « • The transvaginal approach is preferred in cases of suspected posterior placenta previa (GRADE OF RECOMMENDATION: B) »
- `ISUOG-T3-2024-R10` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 8 (pages du PDF), Grade de recommandation B (ISUOG), recommandation) : « • In the presence of risk factors for vasa previa, a targeted examination using a transvaginal approach is recommended, depending on experience and resources (GRADE OF RECOMMENDATION: B) »
- `ISUOG-T3-2024-R11` (ISUOG, ISUOG Practice Guidelines: performance of third-trimester obstetric ultrasound scan (2024), p. 8 (pages du PDF), Good practice point (ISUOG), recommandation) : « • When vasa previa has been identiﬁed earlier in the pregnancy, reassessment in the third trimester is recommended (GOOD PRACTICE POINT) »

**Notes d'interprétation :** Type de prævia et antécédents saisis par le médecin.

**Limites :** ISUOG 2024 (échographie du troisième trimestre) ; aucune RPC française dans la base ; aucune dose.

**Cas de test embarqués :** prævia cicatrice → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `placenta_previa`, `vasa_previa_risk`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 22. `OB-CARDIO-AORTE-001` — Aortopathie et grossesse : voie vaginale si aorte < 40 mm ; 40-45 mm, voie vaginale avec péridurale et deuxième stade raccourci (césarienne possible) ; ≥ 45 mm ou dissection, césarienne ; pas d'ergométrine (ESC 2025)

Alerte · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (cardiopathies) · fichier `cardiopathies_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Aortopathie (dilatation aortique, maladie héréditaire de l'aorte, antécédent de dissection) (`aortopathy`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `aortic_diameter_mm` ≥ 45 mm — « aorta ≥45 mm »
- `aortic_diameter_mm` ≥ 40 mm — « aorta 40–45 mm »
- `aortic_diameter_mm` < 40 mm — « aorta <40 mm »

**Message affiché :**
> Aortopathie : antécédent de dissection ou de chirurgie aortique, conseil préconceptionnel par une équipe élargie ; imagerie : classes II et II-III, échographie une fois entre 20 et 30 SA et à 6 mois du post-partum ; classes III et IV, toutes les 4 à 12 semaines jusqu'à 6 mois du post-partum, dans un centre disposant de chirurgie cardiaque ; pas d'ergométrine après l'accouchement ; Ehlers-Danlos vasculaire : césarienne à 37 SA.
>
> *Branche (si Dissection aortique (aiguë, subaiguë ou chronique) (`aortic_dissection`) = oui)* : Dissection aortique (aiguë, subaiguë ou chronique) : césarienne à envisager.
>
> *Branche (si **toutes** les conditions suivantes :; Diamètre aortique maximal (mm) (`aortic_diameter_mm`) renseigné(e); Diamètre aortique maximal (mm) (`aortic_diameter_mm`) ≥ 45 mm)* : Aorte ≥ 45 mm : césarienne à envisager.
>
> *Branche (si **toutes** les conditions suivantes :; Diamètre aortique maximal (mm) (`aortic_diameter_mm`) renseigné(e); Diamètre aortique maximal (mm) (`aortic_diameter_mm`) ≥ 40 mm)* : Aorte de 40 à 45 mm : voie vaginale avec péridurale et deuxième stade raccourci à envisager ; césarienne possible.
>
> *Branche (si **toutes** les conditions suivantes :; Diamètre aortique maximal (mm) (`aortic_diameter_mm`) renseigné(e); Diamètre aortique maximal (mm) (`aortic_diameter_mm`) < 40 mm)* : Aorte < 40 mm : voie vaginale.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT08-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that women with a history of aortic dissection or -surgery have pre-pregnancy counselling about the high risk by an extended Pregnancy Heart Team (footnote c) considering the presence and type of genetic variant, aortic morphology, growth rate, and aetiology of aortic dissection. »
- `ESC-CVD-PREG-2025-RT08-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with low-risk aortic disease (mWHO 2.0 classes II and II–III), one-time echocardiographic imaging between 20 and 30 weeks of gestation and imaging at 6 months post-partum is recommended. »
- `ESC-CVD-PREG-2025-RT08-07` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with moderate to high-risk aortic disease (mWHO 2.0 classes III and IV), repeated echocardiographic imaging every 4–12 weeks (depending on diagnosis and severity of dilatation) is recommended during pregnancy and until 6 months post-partum. »
- `ESC-CVD-PREG-2025-RT08-13` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that centres managing pregnancies in women with moderate to high-risk aortic disease (mWHO 2.0 class III/IV) can provide cardiovascular surgery in case of peripartum adverse events. »
- `ESC-CVD-PREG-2025-RT08-32` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « The use of ergometrine post-delivery is not recommended in women with aortopathy. »
- `ESC-CVD-PREG-2025-RT08-27` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with vascular Ehlers–Danlos syndrome, caesarean section at 37 weeks is recommended for obstetrical reasons. »
- `ESC-CVD-PREG-2025-RT08-30` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with acute, subacute, or chronic aortic dissection, caesarean section should be considered. »
- `ESC-CVD-PREG-2025-RT08-29` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with an aorta ≥45 mm, caesarean section should be considered. »
- `ESC-CVD-PREG-2025-RT08-28` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with an aorta 40–45 mm, vaginal delivery with epidural anaesthesia and an expedited second stage should be considered. »
- `ESC-CVD-PREG-2025-RT08-31` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe IIb - utilité/efficacité moins bien établie par les preuves/avis (« may be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with an aorta 40–45 mm, caesarean section may be considered. »
- `ESC-CVD-PREG-2025-RT08-26` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4503 (Recommendation Table 8), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women with an aorta <40 mm, vaginal delivery is recommended. »

**Notes d'interprétation :** Diamètre saisi en mm.

**Limites :** ESC 2025 (maladies cardiovasculaires et grossesse) ; décision de l'équipe « cœur et grossesse » (Pregnancy Heart Team) ; le Réseau de périnatalité Occitanie 2025 est disponible dans la base en complément ; aucune dose dans les énoncés.

**Cas de test embarqués :** aorte 42 mm → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `aortopathy`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 23. `OB-CARDIO-VALVE-001` — Valve cardiaque mécanique et grossesse : plan d'anticoagulation écrit, équipe « cœur et grossesse », INR chaque semaine ou au moins toutes les 2 semaines sous AVK, anti-Xa sous HBPM ; relais par HBPM ou HNF à 36 SA ; césarienne si travail sous AVK (ESC 2025)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (cardiopathies) · fichier `cardiopathies_grossesse.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Valve cardiaque mécanique (`mechanical_heart_valve`) = oui

**Message affiché :**
> Valve mécanique : plan d'anticoagulation écrit avant la grossesse ou dès sa découverte (poursuite des AVK ou relais par HBPM curative au premier trimestre), suivi par l'équipe « cœur et grossesse » ; arrêt des AVK et relais par HBPM curative ou HNF IV à la 36e semaine ou 2 semaines avant la naissance programmée ; naissance planifiée pour une anticoagulation péripartum sûre ; travail sous AVK ou moins de 2 semaines après leur arrêt : césarienne ; reprise des anticoagulants oraux 7 à 14 jours après l'accouchement ; projet de remplacement valvulaire chez une jeune femme : bioprothèse de préférence.
>
> *Branche (si Anticoagulation en cours (antivitamine K ; HBPM à dose curative ; héparine non fractionnée IV) (`anticoagulant_current`) ∈ {avk})* : Sous AVK : INR chaque semaine ou au moins toutes les 2 semaines ; poursuite des AVK aux 2e et 3e trimestres jusqu'à 36 SA à envisager si le risque thrombotique est élevé.
>
> *Branche (si Anticoagulation en cours (antivitamine K ; HBPM à dose curative ; héparine non fractionnée IV) (`anticoagulant_current`) ∈ {hbpm_curative})* : Sous HBPM curative : pic d'anti-Xa avec cible individualisée ; pas d'HBPM sans dosage d'anti-Xa ; naissance programmée vers 39 SA ; risque faible : anesthésie neuraxiale et accouchement 24 h après la dernière dose ; risque élevé : relais par HNF IV au moins 36 h avant, arrêt 4 à 6 h avant la naissance, TCA normal avant l'anesthésie locorégionale.
>
> *Branche (si Anticoagulation en cours (antivitamine K ; HBPM à dose curative ; héparine non fractionnée IV) (`anticoagulant_current`) ∈ {hnf_iv})* : Sous HNF IV : arrêt de la perfusion 4 à 6 h avant la naissance prévue ; TCA normal avant l'anesthésie locorégionale.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT19-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that a care plan documenting the agreed anticoagulant strategy (including the decision to continue VKAs or converting to therapeutic-dose LMWH in the first trimester) is in place for women of childbearing age with an MHV prior to pregnancy or as soon as pregnancy is recognized. »
- `ESC-CVD-PREG-2025-RT19-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that pregnant women with an MHV are managed by the Pregnancy Heart Team. »
- `ESC-CVD-PREG-2025-RT03-05` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to discontinue VKAs and start therapeutic-dose LMWH or adjusted-dose i.v. UFH at the 36th week of gestation or 2 weeks before the planned delivery. »
- `ESC-CVD-PREG-2025-RT03-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that the timing of delivery is planned to ensure safe and effective peripartum anticoagulation. »
- `ESC-CVD-PREG-2025-RT03-08` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « If delivery starts while the mother is on VKAs or <2 weeks after discontinuation of VKAs, caesarean section is recommended for foetal protection. »
- `ESC-CVD-PREG-2025-RT03-10` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to postpone the switch from heparin back to oral anticoagulants until 7–14 days post-partum when the wound area has healed, in consultation with the Pregnancy Heart Team. »
- `ESC-CVD-PREG-2025-RT19-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « A bioprosthetic valve is recommended (over a mechanical valve) in young women contemplating pregnancy requiring a valve prosthesis. »
- `ESC-CVD-PREG-2025-RT19-05` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In pregnant women on VKAs, it is recommended to perform INR monitoring weekly or at a minimum every 2 weeks. »
- `ESC-CVD-PREG-2025-RT19-07` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « During the second and third trimesters until the 36th week, continuing VKAs should be considered in women with prosthetic heart valves at higher risk of thrombosis. »
- `ESC-CVD-PREG-2025-RT19-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In pregnant women with MHVs on therapeutic-dose LMWH, it is recommended to check peak anti-factor Xa levels and to target levels according to individualized risk. »
- `ESC-CVD-PREG-2025-RT19-09` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « LMWH is not recommended when anti-factor Xa level monitoring is not available. »
- `ESC-CVD-PREG-2025-RT19-08` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4534 (Recommendation Table 19), Classe IIb - utilité/efficacité moins bien établie par les preuves/avis (« may be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « During the second and third trimesters, continuing LMWH with anti-factor Xa level monitoring and dose adjustment may be considered in women at lower risk of thrombosis. »
- `ESC-CVD-PREG-2025-RT03-11` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women on therapeutic-dose LMWH, planned delivery should be considered at around 39 weeks to avoid the risk of spontaneous labour while fully anticoagulated. »
- `ESC-CVD-PREG-2025-RT03-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women at low risk (footnote d) on therapeutic-dose LMWH, neuraxial anaesthesia and vaginal delivery (or caesarean section for obstetric indications) is recommended 24 h after the last dose of LMWH. »
- `ESC-CVD-PREG-2025-RT03-07` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In women at high risk (footnote d), it is recommended to convert LMWH to i.v. UFH at least 36 h prior to delivery and stop the UFH infusion 4–6 h prior to anticipated delivery. The aPTT should be normal before regional anaesthesia. »

**Notes d'interprétation :** Anticoagulation saisie par le médecin.

**Limites :** ESC 2025 (maladies cardiovasculaires et grossesse) ; décision de l'équipe « cœur et grossesse » (Pregnancy Heart Team) ; le Réseau de périnatalité Occitanie 2025 est disponible dans la base en complément ; aucune dose dans les énoncés.

**Cas de test embarqués :** AVK → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `mechanical_heart_valve`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 24. `OB-CHIR-001` — Appendicite ou pathologie biliaire pendant la grossesse : appendicectomie (cœlioscopie si le fond utérin est sous l'ombilic), cholécystectomie cœlioscopique pour la cholécystite, CPRE pour la lithiase de la voie biliaire principale (SAGES 2024)

Alerte · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (chirurgie et grossesse) · fichier `chirurgie_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - **toutes** les conditions suivantes :
    - Appendicite aiguë (`acute_appendicitis`) renseigné(e)
    - Appendicite aiguë (`acute_appendicitis`) = oui
  - Pathologie biliaire symptomatique (cholécystite aiguë ; colique biliaire ; lithiase de la voie biliaire principale) (`biliary_disease_type`) renseigné(e)

**Message affiché :**
> Chirurgie digestive pendant la grossesse : décision avec le chirurgien et l'équipe obstétricale.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Appendicite aiguë (`acute_appendicitis`) renseigné(e); Appendicite aiguë (`acute_appendicitis`) = oui; Fond utérin au-dessus de l'ombilic (`uterine_fundus_above_umbilicus`) = non)* : Appendicite, fond utérin sous l'ombilic : appendicectomie, par cœlioscopie plutôt que par laparotomie.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Appendicite aiguë (`acute_appendicitis`) renseigné(e); Appendicite aiguë (`acute_appendicitis`) = oui; Fond utérin au-dessus de l'ombilic (`uterine_fundus_above_umbilicus`) = oui)* : Appendicite, fond utérin au-dessus de l'ombilic : appendicectomie par cœlioscopie ou laparotomie au choix du chirurgien ; pneumopéritoine par voie ouverte en cas de cœlioscopie.
>
> *Branche (si Pathologie biliaire symptomatique (cholécystite aiguë ; colique biliaire ; lithiase de la voie biliaire principale) (`biliary_disease_type`) ∈ {cholecystite_aigue})* : Cholécystite aiguë : cholécystectomie cœlioscopique plutôt que traitement non opératoire.
>
> *Branche (si Pathologie biliaire symptomatique (cholécystite aiguë ; colique biliaire ; lithiase de la voie biliaire principale) (`biliary_disease_type`) ∈ {colique_biliaire})* : Colique biliaire : cholécystectomie cœlioscopique ; au 3e trimestre, traitement non opératoire ou cholécystectomie.
>
> *Branche (si Pathologie biliaire symptomatique (cholécystite aiguë ; colique biliaire ; lithiase de la voie biliaire principale) (`biliary_disease_type`) ∈ {lithiase_voie_biliaire})* : Lithiase symptomatique de la voie biliaire principale : CPRE plutôt qu'exploration chirurgicale de la voie biliaire, quel que soit le trimestre.

**Sources citées :**
- `SAGES-LAP-PREG-2024-R1` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), conditionnelle (« conditional recommendation, very low certainty of evidence ») ; very low certainty of evidence, recommandation) : « The panel suggests that appendectomy rather than nonoperative treatment should be used for acute appendicitis during pregnancy (conditional recommendation, very low certainty of evidence). »
- `SAGES-LAP-PREG-2024-R4` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), conditionnelle (« conditional recommendation, very low certainty evidence ») ; very low certainty evidence, recommandation) : « The panel suggests that laparoscopic cholecystectomy should be used rather than nonoperative treatment for the management of biliary disease during pregnancy (conditional recommendation, very low certainty evidence). »
- `SAGES-LAP-PREG-2024-R2` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), « expert opinion due to low quality of evidence » ; expert opinion due to low quality of evidence, recommandation) : « The panel suggests that laparoscopic appendectomy rather than open appendectomy should be used for acute appendicitis when the fundus of the uterus is below the umbilicus (expert opinion due to low quality of evidence). »
- `SAGES-LAP-PREG-2024-R3` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), « expert opinion due to low quality of evidence » ; expert opinion due to low quality of evidence, recommandation) : « The panel suggests that laparoscopic or open appendectomy should be used for acute appendicitis when the fundus of the uterus is above the umbilicus, at the surgeon’s discretion. The panel additionally suggests the open establishment of pneumoperitoneum when the laparoscopic approach is utilized (expert opinion due to low quality of evidence). »
- `SAGES-LAP-PREG-2024-R5` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), conditionnelle (« conditional recommendation, low certainty of evidence ») ; low certainty of evidence, recommandation) : « For acute cholecystitis during pregnancy, the panel suggests laparoscopic cholecystectomy rather than nonoperative treatment (conditional recommendation, low certainty of evidence). »
- `SAGES-LAP-PREG-2024-R6` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), conditionnelle (« conditional recommendation, expert opinion due to low quality of evidence ») ; expert opinion due to low quality of evidence, recommandation) : « For biliary colic during the third trimester of pregnancy, the panel suggests either nonoperative treatment or laparoscopic cholecystectomy may be considered (conditional recommendation, expert opinion due to low quality of evidence). »
- `SAGES-LAP-PREG-2024-R7` (SAGES, SAGES guidelines for the use of laparoscopy during pregnancy (2024), texte intégral XML (pas de pagination), conditionnelle (« conditional recommendation, expert opinion due to low quality of evidence ») ; expert opinion due to low quality of evidence, recommandation) : « The panel suggests ERCP rather than common bile duct exploration for the treatment of symptomatic choledocholithiasis during pregnancy (any trimester, conditional recommendation, expert opinion due to low quality of evidence). »

**Notes d'interprétation :** Fond utérin saisi par le médecin.

**Limites :** SAGES 2024 ; recommandations conditionnelles à très faible niveau de preuve ; aucune RPC française dans la base.

**Cas de test embarqués :** appendicite → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `acute_appendicitis`, `biliary_disease_type`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 25. `OB-DECL-CI-001` — Déclenchement et situations particulières : pas de déclenchement en cas de RCIU avec retentissement fœtal confirmé (césarienne) ; siège : déclenchement non recommandé en général (NICE NG207)

Alerte · gravité **élevée** · priorité 72 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (déclenchement du travail) · fichier `declenchement.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Déclenchement du travail envisagé ou décidé (`induction_planned`) = oui
  - **au moins une** des conditions suivantes :
    - **toutes** les conditions suivantes :
      - RCIU retenu par le médecin (`fgr_diagnosed`) = oui
      - Retentissement fœtal (évaluation clinique) (`fetal_compromise`) = oui
    - Présentation du siège (`breech_presentation`) = oui

**Message affiché :**
> Déclenchement envisagé dans une situation où la source le déconseille.
>
> *Branche (si **toutes** les conditions suivantes :; RCIU retenu par le médecin (`fgr_diagnosed`) = oui; Retentissement fœtal (évaluation clinique) (`fetal_compromise`) = oui)* : RCIU avec retentissement fœtal confirmé : ne pas déclencher ; proposer une césarienne.
>
> *Branche (si Présentation du siège (`breech_presentation`) = oui)* : Présentation du siège : déclenchement non recommandé en général ; à envisager seulement si la naissance doit être accélérée, que la version par manœuvre externe a échoué, est refusée ou contre-indiquée, et que la femme ne souhaite pas de césarienne programmée.

**Sources citées :**
- `NICE-NG207-2021-1.2.23` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 14, Négative - formulation NICE « do not » ; contient aussi « offer », recommandation) : « Do not induce labour if there is fetal growth restriction with confirmed fetal compromise. Offer caesarean birth instead. »
- `NICE-NG207-2021-1.2.21` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 14, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Induction of labour is not generally recommended if a woman's baby is in the breech position. »
- `NICE-NG207-2021-1.2.22` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 14, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider induction of labour for babies in the breech position if: • birth needs to be expedited, and • external cephalic version is unsuccessful, declined or contraindicated, and • the woman chooses not to have a planned caesarean birth. Discuss the benefits and risks associated with induction of labour with the woman. »

**Notes d'interprétation :** Alerte non masquable ; la conduite reste la décision du médecin.

**Limites :** NICE NG207 (2021, déclenchement du travail, Royaume-Uni) et OMS 2022 (déclenchement à terme ou au-delà) ; décision partagée avec la femme, qui peut refuser, retarder ou arrêter le déclenchement ; aucune RPC française sur ce thème dans la base.

**Cas de test embarqués :** RCIU avec retentissement → remplie ; sans contre-indication → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `breech_presentation`, `fgr_diagnosed`, `induction_planned`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 26. `OB-DPG-CETO-001` — Diabète antérieur, grossesse : cétonémie capillaire si glycémie ≥ 2 g/L (11 mmol/L) ou signes évocateurs d'acidocétose (CNGOF/SFD 2025)

Alerte · gravité **élevée** · priorité 75 · version 1.0.0 · signée le 2026-12-06 · domaine obstetrique (diabète antérieur à la grossesse) · fichier `diabete.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Diabète antérieur à la grossesse : type (1 ou 2) (`diabetes_pregestational_type`) renseigné(e)

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Glycémie actuelle (capillaire ou plasmatique) (`blood_glucose_current`) ≥ 2 g/L ou ≥ 11 mmol/L (selon l'unité saisie)
  - Signes évocateurs d'acidocétose (nausées, vomissements, douleurs abdominales) (`dka_suggestive_signs`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `blood_glucose_current` ≥ 2 g/L — « de manière systématique en cas de glycémie supérieure ou égale à 2 g/L (11 mmol/L) »
- `blood_glucose_current` ≥ 11 mmol/L — « de manière systématique en cas de glycémie supérieure ou égale à 2 g/L (11 mmol/L) »

**Message affiché :**
> Rechercher une acidocétose : cétonémie capillaire (glycémie ≥ 2 g/L [11 mmol/L], ou nausées, vomissements, douleurs abdominales).

**Sources citées :**
- `CNGOF-SFD-DIAB-PREEXIST-2025-P2.7.1` (CNGOF / SFD, Diabète antérieur à la grossesse : consensus formalisé d'experts du CNGOF et de la Société francophone du diabète (SFD) (2025), PDF p. 7 (p. 138, Tableau 1) ; PDF p. 16 (p. 147, proposition 13), Proposition de consensus formalisé d'experts (non gradée GRADE) ; Avis D'Experts - consensus formalisé d'experts (CFE, méthode GRADE non applicable selon les auteurs) ; Delphi : médiane 9, accord 93,3 %, recommandation) : « Concernant l’hypoglycémie maternelle, il est proposé d’identifier les femmes ne percevant pas cliniquement leurs hypoglycémies afin d’adapter la surveillance. Il est proposé de prévenir les femmes avec un DT1 du risque accru d’hypoglycémie survenant au premier trimestre de grossesse. Concernant l’acidocétose diabétique, il est proposé de réaliser une cétonémie capillaire en présence de signes cliniques évocateurs d’acidocétose (nausées, vomissement et douleurs abdominales) et de manière systématique en cas de glycémie supérieure ou égale à 2 g/L (11 mmol/L). »

**Notes d'interprétation :** 2 g/L inclus (« supérieure ou égale »).

**Limites :** CNGOF/SFD 2025, consensus formalisé d'experts (propositions non gradées) ; décision du médecin et du diabétologue. Aucune dose proposée par le moteur.

**Cas de test embarqués :** glycémie 2 g/L → remplie ; glycémie 10,9 mmol/L sans signe → non remplie ; vomissements → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `blood_glucose_current`, `dka_suggestive_signs`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 27. `OB-DPG-PRECONC-TERATO-001` — Diabète antérieur, projet de grossesse : statine, IEC/ARA II ou antidiabétique autre que metformine/insuline à interrompre et remplacer (CNGOF/SFD 2025)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-06 · domaine obstetrique (diabète antérieur à la grossesse) · fichier `diabete.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Consultation préconceptionnelle (projet de grossesse) (`preconception_context`) = oui
  - Diabète antérieur à la grossesse : type (1 ou 2) (`diabetes_pregestational_type`) renseigné(e)

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Statine en cours (`statin_current`) = oui
  - IEC ou ARA II en cours (`acei_or_arb_current`) = oui
  - **toutes** les conditions suivantes :
    - Diabète antérieur à la grossesse : type (1 ou 2) (`diabetes_pregestational_type`) ∈ {type_2}
    - Antidiabétique autre que metformine ou insuline en cours (`other_antidiabetic_current`) = oui

**Message affiché :**
> Traitement à revoir avant la grossesse : interrompre les statines et les antihypertenseurs potentiellement tératogènes (IEC, ARA II) et les remplacer par des traitements compatibles avec la grossesse (alpha-méthyldopa, nicardipine, nifédipine, labétalol) ; diabète de type 2 : arrêt des antidiabétiques autres que la metformine et l'insuline.

**Sources citées :**
- `CNGOF-SFD-DIAB-PREEXIST-2025-P1.3.3` (CNGOF / SFD, Diabète antérieur à la grossesse : consensus formalisé d'experts du CNGOF et de la Société francophone du diabète (SFD) (2025), PDF p. 7 (p. 138, Tableau 1) ; PDF p. 10 (p. 141, proposition 5), Proposition de consensus formalisé d'experts (non gradée GRADE) ; Avis D'Experts - consensus formalisé d'experts (CFE, méthode GRADE non applicable selon les auteurs) ; Delphi : médiane 9, accord 91,9 %, recommandation) : « Il est proposé : 1) d’interrompre les traitements par statines et les traitements anti-hypertenseurs potentiellement tératogènes (Inhibiteurs de l’Enzyme de Conversion, Antagonistes des Récepteurs de l’Angiotensine) et de les remplacer par des traitements compatibles avec la grossesse (alpha methyldopa, nicardipine, nifédipine, labétalol) ; 2) de dispenser systématiquement chez les femmes fumeuses un conseil d’arrêt du tabac avec proposition d’accompagnement par un soignant formé en tabacologie ; 3) de débuter une supplémentation par 0,4 mg d’acide folique par jour en préconceptionnel. »
- `CNGOF-SFD-DIAB-PREEXIST-2025-P1.3.2` (CNGOF / SFD, Diabète antérieur à la grossesse : consensus formalisé d'experts du CNGOF et de la Société francophone du diabète (SFD) (2025), PDF p. 7 (p. 138, Tableau 1) ; PDF p. 10 (p. 141, proposition 4), Proposition de consensus formalisé d'experts (non gradée GRADE) ; Avis D'Experts - consensus formalisé d'experts (CFE, méthode GRADE non applicable selon les auteurs) ; Delphi : médiane 9, accord 86,7 %, recommandation) : « En cas de diabète de type 2, il est proposé un traitement par metformine et/ou par une insulinothérapie si nécessaire. Les autres traitements antidiabétiques doivent être arrêtés en préconceptionnel. »

**Notes d'interprétation :** Alerte d'arrêt (pas de prescription) ; champ de la source : période préconceptionnelle. Aucune dose.

**Limites :** CNGOF/SFD 2025, consensus formalisé d'experts (propositions non gradées) ; décision du médecin et du diabétologue. Aucune dose proposée par le moteur.

**Cas de test embarqués :** IEC en cours → remplie ; aucun traitement à risque → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `acei_or_arb_current`, `other_antidiabetic_current`, `preconception_context`, `statin_current`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 28. `OB-GEM-STT-001` — Syndrome transfuseur-transfusé : laser aux stades II à IV ; stade I : surveillance rapprochée possible si asymptomatique et col > 15 mm ; discordance de liquide sans STT : contrôle hebdomadaire (ISUOG 2025)

Alerte · gravité **élevée** · priorité 76 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (grossesse gémellaire) · fichier `gemellaire.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Grossesse gémellaire (`twin_pregnancy`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) renseigné(e)
  - Grossesse monochoriale : discordance de liquide amniotique sans critère de STT (`mc_af_discordance`) = oui

**Message affiché :**
> Grossesse monochoriale avec syndrome transfuseur-transfusé ou discordance de liquide : prise en charge en centre de médecine fœtale ; stadification de Quintero ; après traitement, échographie hebdomadaire puis tous les 15 jours après résolution.
>
> *Branche (si **toutes** les conditions suivantes :; Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) renseigné(e); Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) ∈ {II, III, IV})* : Stades II à IV : traitement par laser (grade A) ; sans laser disponible, amnioréductions répétées acceptables après 26 SA.
>
> *Branche (si **toutes** les conditions suivantes :; Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) renseigné(e); Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) ∈ {I})* : Stade I : surveillance rapprochée possible chez une femme asymptomatique dont le col mesure plus de 15 mm.
>
> *Branche (si **toutes** les conditions suivantes :; Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) renseigné(e); Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) ∈ {V})* : Stade V (mort d'un ou des deux jumeaux) : orientation vers un centre de niveau 3 ; après laser, imagerie cérébrale du survivant 4 à 6 semaines plus tard et évaluation neurodéveloppementale à 2 ans.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; Syndrome transfuseur-transfusé : stade de Quintero (ISUOG, tableau 1) (`ttts_quintero_stage`) renseigné(e); Grossesse monochoriale : discordance de liquide amniotique sans critère de STT (`mc_af_discordance`) = oui)* : Discordance de liquide amniotique sans STT : contrôle hebdomadaire pour dépister une évolution vers un STT.

**Sources citées :**
- `ISUOG-TWIN-2025-S18-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 14 (p. 266), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « Quintero staging remains the classification system of choice, although it does not always predict accurately outcome or chronological evolution of TTTS. »
- `ISUOG-TWIN-2025-S22-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 16 (p. 268), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « A common practice is weekly ultrasound assessment after treatment of TTTS, reducing to alternate weeks following clinical evidence of resolution. »
- `ISUOG-TWIN-2025-TABLE1` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 14 (p. 266), Tableau de classification (non gradé), recommandation) : « Table 1 Quintero staging system for twin‐to‐twin transfusion syndrome : Stage | Classification / I | Polyhydramnios–oligohydramnios sequence: DVP ≥ 8 cm in recipient twin and DVP ≤ 2 cm in donor twin / II | Bladder in donor twin not visible on ultrasound imaging / III | Absent/reversed end‐diastolic flow in the umbilical artery, reversed flow in the ductus venosus or pulsatile flow in the umbilical vein in either twin / IV | Hydrops in one or both twins / V | Death of one or both twins »
- `ISUOG-TWIN-2025-S21-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 15 (p. 267), Grade A (ISUOG, Appendix 1) ; Grade A : au moins une méta-analyse, revue systématique ou ECR de niveau 1++ directement applicable, ou ensemble de preuves principalement de niveau 1+ cohérent, recommandation) : « Laser ablation is the treatment of choice for TTTS at Quintero Stages II, III and IV. »
- `ISUOG-TWIN-2025-S21-03` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 15 (p. 267), Grade A (ISUOG, Appendix 1) ; Grade A : au moins une méta-analyse, revue systématique ou ECR de niveau 1++ directement applicable, ou ensemble de preuves principalement de niveau 1+ cohérent, recommandation) : « When laser treatment is not available, serial amnioreduction is an acceptable alternative after 26 weeks' gestation. »
- `ISUOG-TWIN-2025-S21-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 15 (p. 267), Grade A (ISUOG, Appendix 1) ; Grade A : au moins une méta-analyse, revue systématique ou ECR de niveau 1++ directement applicable, ou ensemble de preuves principalement de niveau 1+ cohérent, recommandation) : « Conservative management with close surveillance may be considered for asymptomatic women with Quintero Stage I and a long cervix (> 15 mm). »
- `ISUOG-TWIN-2025-S17-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 13 (p. 265), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « When single IUD occurs in a twin pregnancy, the woman should be referred to a tertiary‐level center with relevant expertise. »
- `ISUOG-TWIN-2025-S22-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 16 (p. 268), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « In case of demise of one fetus (post‐laser), brain imaging of the surviving cotwin should be considered 4–6 weeks later, and neurodevelopmental assessment should take place at 2 years of age. »
- `ISUOG-TWIN-2025-S20-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 15 (p. 267), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « Monochorionic twin pregnancies with uncomplicated amniotic fluid discordance can be followed up on a weekly basis to exclude progression to TTTS. »

**Notes d'interprétation :** Stade saisi par le médecin (tableau 1). Alerte non masquable.

**Limites :** ISUOG 2025 (rôle de l'échographie dans la grossesse gémellaire) ; décision du médecin ; aucune source française sur ce thème dans la base.

**Cas de test embarqués :** stade II → remplie ; ni STT ni discordance → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `mc_af_discordance`, `ttts_quintero_stage`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 29. `OB-GEU-SUSP-001` — Test de grossesse positif avec sensibilité abdominale, pelvienne ou à la mobilisation cervicale → consultation spécialisée immédiate (NICE NG126)

Alerte · gravité **élevée** · priorité 80 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (grossesse extra-utérine) · fichier `urgences.json`

**S'applique si :**
- Test de grossesse positif (`pregnancy_test_positive`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Douleur et sensibilité abdominale à l'examen (`pain_and_abdominal_tenderness`) = oui
  - Sensibilité pelvienne à l'examen (`pelvic_tenderness`) = oui
  - Douleur à la mobilisation cervicale (`cervical_motion_tenderness`) = oui

**Message affiché :**
> ALERTE : critères d'orientation immédiate de la source atteints (grossesse extra-utérine à évaluer). Ce n'est pas un diagnostic.

**Sources citées :**
- `NICE-NG126-2026-1.4.7` (NICE, Ectopic pregnancy and miscarriage: diagnosis and initial management (NICE guideline NG126) (2026), p. 14, Recommandation NICE - verbe « refer » (force non qualifiée par la convention offer/consider), critères et orientation) : « Refer immediately to an early pregnancy assessment service (or out-of-hours gynaecology service if the early pregnancy assessment service is not available) for further assessment of women with a positive pregnancy test and the following on examination: • pain and abdominal tenderness or • pelvic tenderness or • cervical motion tenderness. »

**Limites :** Orientation vers une consultation de début de grossesse (ou gynécologie de garde) selon l'organisation britannique.

**Cas de test embarqués :** sensibilité pelvienne → remplie ; examen négatif documenté → non remplie ; test négatif → non applicable

**Données depuis le dossier de l'application :** aucune (manquent : `cervical_motion_tenderness`, `pain_and_abdominal_tenderness`, `pelvic_tenderness`, `pregnancy_test_positive`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 30. `OB-HTA-001` — Hypertension non sévère pendant la grossesse (PA ≥ 140/90 mmHg, < 160/110) : après 20 SA, première hypertension adressée pour être vue dans les 24 h ; traitement dès 140/90 dans l'HTA gravidique, cible < 140/90 ; prééclampsie sans signe de sévérité : naissance à 37 SA ; HTA gravidique : naissance à 39 SA (NICE, ESC 2025)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (hypertension et grossesse) · fichier `hta_preeclampsie.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - **au moins une** des conditions suivantes :
    - **toutes** les conditions suivantes :
      - Pression artérielle systolique (`sbp`) renseigné(e)
      - Pression artérielle systolique (`sbp`) ≥ 140 mmHg
    - **toutes** les conditions suivantes :
      - Pression artérielle diastolique (`dbp`) renseigné(e)
      - Pression artérielle diastolique (`dbp`) ≥ 90 mmHg
  - **PAS** :
    - **au moins une** des conditions suivantes :
      - Pression artérielle systolique (`sbp`) ≥ 160 mmHg
      - Pression artérielle diastolique (`dbp`) ≥ 110 mmHg
  - **PAS** :
    - **toutes** les conditions suivantes :
      - Prééclampsie sévère (définition NICE NG133 : HTA sévère résistante au traitement ou associée à céphalées, scotomes, nausées ou vomissements, douleur épigastrique, oligurie, aggravation biologique, retentissement fœtal) (`preeclampsia_severe`) renseigné(e)
      - Prééclampsie sévère (définition NICE NG133 : HTA sévère résistante au traitement ou associée à céphalées, scotomes, nausées ou vomissements, douleur épigastrique, oligurie, aggravation biologique, retentissement fœtal) (`preeclampsia_severe`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `sbp` ≥ 140 mmHg — « 140 mmHg systolic or higher »
- `dbp` ≥ 90 mmHg — « 90 mmHg diastolic or higher »
- `sbp` ≥ 160 mmHg — « Systolic BP ≥160 mmHg »
- `dbp` ≥ 110 mmHg — « diastolic BP ≥110 mmHg »
- `ga_weeks` ≥ 20 weeks — « over 20+0 weeks »
- `ga_weeks` < 20 weeks — « under 20+0 weeks »

**Message affiché :**
> Hypertension pendant la grossesse (PA ≥ 140/90 mmHg) : objectif PAS < 140 et PAD < 90 mmHg ; traitement par méthyldopa, labétalol, métoprolol ou inhibiteur calcique dihydropyridine ; automesure ou MAPA pour éliminer une HTA blouse blanche ou masquée ; repos strict et régime sans sel non recommandés ; si un antihypertenseur est pris pendant la grossesse, le poursuivre après l'accouchement.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Prééclampsie dans la grossesse actuelle (`preeclampsia_current`) renseigné(e); Prééclampsie dans la grossesse actuelle (`preeclampsia_current`) = oui; **toutes** les conditions suivantes :; Prééclampsie avec marqueurs défavorables (troubles de l'hémostase, dysfonction d'organe croissante, HTA non contrôlée, souffrance fœtale) (`preeclampsia_adverse_markers`) renseigné(e); Prééclampsie avec marqueurs défavorables (troubles de l'hémostase, dysfonction d'organe croissante, HTA non contrôlée, souffrance fœtale) (`preeclampsia_adverse_markers`) = oui)* : Prééclampsie avec marqueurs défavorables (troubles de l'hémostase) : naissance à accélérer ; hospitalisation.
>
> *Branche (si **toutes** les conditions suivantes :; Prééclampsie dans la grossesse actuelle (`preeclampsia_current`) renseigné(e); Prééclampsie dans la grossesse actuelle (`preeclampsia_current`) = oui)* : Prééclampsie sans signe de sévérité : évaluation clinique complète à chaque consultation, hospitalisation si inquiétude (PAS ≥ 160 soutenue, biologie inquiétante, signes d'éclampsie ou d'œdème pulmonaire imminents, souffrance fœtale) ; naissance recommandée à 37 SA.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 20 weeks)* : Après 20 SA, première hypertension : avis spécialisé pour être vue dans les 24 heures ; HTA gravidique : traitement dès PAS ≥ 140 ou PAD ≥ 90 mmHg, naissance recommandée à 39 SA (OMS : déclenchement à terme).
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 20 weeks)* : Avant 20 SA : hypertension chronique, prise en charge selon les recommandations de l'HTA chronique (NICE NG133).

**Sources citées :**
- `NICE-NG133-2023-DEF-HTN` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 52, Définition (« Terms used in this guideline »), non gradée, recommandation) : « Blood pressure of 140 mmHg systolic or higher, or 90 mmHg diastolic or higher. [2019] »
- `ESC-CVD-PREG-2025-RT13-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Systolic BP ≥160 mmHg or diastolic BP ≥110 mmHg in a pregnant woman is an emergency, and treatment in a hospital setting is recommended. »
- `ESC-CVD-PREG-2025-RT13-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « It is recommended to aim for systolic BP <140 mmHg and diastolic BP <90 mmHg in pregnant women. »
- `ESC-CVD-PREG-2025-RT13-05` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « Methyldopa is recommended for the treatment of hypertension in pregnancy. »
- `ESC-CVD-PREG-2025-RT13-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Labetalol, metoprolol, and dihydropyridine CCBs are recommended for the treatment of hypertension in pregnancy. »
- `ESC-CVD-PREG-2025-RT13-12` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Ambulatory BP or home BP monitoring should be considered to exclude white-coat and masked hypertension, which are common in pregnancy. »
- `WHO-PE-ECLAMPSIA-2011-R18` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 11 (pages du PDF), faible (« Weak ») ; Low (qualité des preuves GRADE), recommandation) : « Strict bedrest is not recommended for improving pregnancy outcomes in women with hypertension (with or without proteinuria) in pregnancy. »
- `WHO-PE-ECLAMPSIA-2011-R19` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 11 (pages du PDF), faible (« Weak ») ; Moderate (qualité des preuves GRADE), recommandation) : « Restriction in dietary salt intake during pregnancy with the aim of preventing the development of pre-eclampsia and its complications is not recommended. »
- `WHO-PE-ECLAMPSIA-2011-R15` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), forte (« Strong ») ; Very low (qualité des preuves GRADE), recommandation) : « In women treated with antihypertensive drugs antenatally, continued antihypertensive treatment postpartum is recommended. »
- `ESC-CVD-PREG-2025-RT13-10` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to expedite delivery in women with pre-eclampsia associated with adverse markers such as haemostatic disorders. »
- `NICE-NG133-2023-1.5.2` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 25, PDF p. 26, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Carry out a full clinical assessment at each antenatal appointment for women with pre-eclampsia, and offer admission to hospital for surveillance and any interventions needed if there are concerns for the wellbeing of the woman or baby. Concerns could include any of the following: • sustained systolic blood pressure of 160 mmHg or higher • any maternal biochemical or haematological investigations that cause concern, for example, a new and persistent: － rise in creatinine (90 micromol/litre or more, 1 mg/100 ml or more) or － rise in alanine transaminase (over 70 IU/litre, or twice upper limit of normal range) or － fall in platelet count (under 150,000/microlitre) • signs of impending eclampsi […] »
- `ESC-CVD-PREG-2025-RT13-09` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « In women with pre-eclampsia without severe features, delivery is recommended at 37 weeks. »
- `NICE-NG201-2021-1.2.26` (NICE, Antenatal care (NICE guideline NG201) (2021), p. 27, Recommandation NICE - verbe « refer » (force non qualifiée par la convention offer/consider), recommandation) : « Refer women over 20+0 weeks with a first episode of hypertension (blood pressure of 140/90 mmHg or higher) to secondary care to be seen within 24 hours. See the recommendations on diagnosing hypertension in the NICE guideline on hypertension in adults. »
- `ESC-CVD-PREG-2025-RT13-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « In women with gestational hypertension, initiation of drug treatment is recommended at systolic BP ≥140 mmHg or diastolic BP ≥90 mmHg (footnote c). »
- `ESC-CVD-PREG-2025-RT13-11` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4521 (Recommendation Table 13), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « In women with gestational hypertension, delivery is recommended at 39 weeks. »
- `WHO-PE-ECLAMPSIA-2011-R14` (OMS (WHO), WHO recommendations for prevention and treatment of pre-eclampsia and eclampsia (2011), p. 10 (pages du PDF), faible (« Weak ») ; Moderate (qualité des preuves GRADE), recommandation) : « In women with mild pre-eclampsia or mild gestational hypertension at term, induction of labour is recommended. »
- `NICE-NG201-2021-1.2.25` (NICE, Antenatal care (NICE guideline NG201) (2021), p. 27, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women under 20+0 weeks with hypertension, follow the recommendations on the management of chronic hypertension in pregnancy in the NICE guideline on hypertension in pregnancy. »

**Divergences entre sources :** Seuil de traitement : ESC 2025, PAS ≥ 140 ou PAD ≥ 90 mmHg dans l'HTA gravidique ; NICE NG201 : adressage sous 24 h d'une première HTA ≥ 140/90 après 20 SA. Terme de naissance : ESC, 37 SA (prééclampsie sans signe de sévérité) et 39 SA (HTA gravidique) ; OMS 2011, déclenchement à terme.

**Notes d'interprétation :** PA en mmHg ; seuils de 140/90 inclus (« or higher »), forme non sévère si PAS < 160 et PAD < 110 ; terme calculé ; prééclampsie saisie par le médecin. Une seule mesure suffit au moteur : la confirmation relève du médecin.

**Limites :** NICE NG133 (2023) et NG201 (2021), ESC 2025 (RT13), OMS 2011 ; aucune RPC française sur l'HTA de la grossesse dans la base ; molécules citées sans dose ; l'HTA sévère relève de OB-HTA-SEV-001.

**Cas de test embarqués :** 150/95 36 SA → remplie ; 130/85 → non remplie ; PE sévère : relève de OB-PE-SEV-001 → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** 
- ⚠ Seuil inclusif (≥ 20) alors que l'ancre est stricte : « over 20+0 weeks ».

**Avis proposé (expert, à confirmer par le relecteur) : OK.** « over 20+0 weeks » lu comme « à partir de 20+0 SA » : c'est la convention usuelle de l'hypertension gravidique (après 20 SA), l'écart à la virgule près n'a pas de conséquence clinique.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 31. `OB-HTA-SEV-PP-001` — Post-partum : PA répondant à la définition NICE NG133 de l'HTA sévère (> 160 ou > 110 mmHg)

Alerte · gravité **élevée** · priorité 90 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (troubles hypertensifs) · fichier `obstetrique.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Pression artérielle systolique (`sbp`) > 160 mmHg
  - Pression artérielle diastolique (`dbp`) > 110 mmHg

**Seuils et ancrage mot pour mot dans la source :**
- `sbp` > 160 mmHg — « Blood pressure over 160 mmHg systolic »
- `dbp` > 110 mmHg — « over 110 mmHg diastolic »

**Message affiché :**
> ALERTE : pression artérielle répondant à la définition NICE NG133 de l'HTA sévère, en post-partum. La base ne contient pas de conduite chiffrée propre au post-partum pour ce seuil : évaluation médicale ; en cas de prééclampsie, rechercher céphalées sévères et douleur épigastrique (NICE NG133 1.5.15).

**Sources citées :**
- `NICE-NG133-2023-DEF-SEVHTN` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 53, Définition (« Terms used in this guideline »), non gradée, définition) : « Blood pressure over 160 mmHg systolic or over 110 mmHg diastolic. »
- `NICE-NG133-2023-1.5.15` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 34, Recommandation NICE - verbe « ask » (force non qualifiée par la convention offer/consider), symptômes à rechercher après une prééclampsie) : « Ask women with pre-eclampsia who have given birth about severe headache and epigastric pain each time blood pressure is measured. [2010] »

**Divergences entre sources :** Seuil strict « over » (NICE NG133) ; l'ESC (« ≥ ») ne vise que la grossesse.

**Notes d'interprétation :** Définition générale de NICE NG133 appliquée au post-partum ; « over » lu comme strictement supérieur (160 et 110 exclus).

**Limites :** Définition, pas une conduite à tenir : aucune source vérifiée de la base ne fixe de conduite d'urgence propre au post-partum pour ce seuil.

**Cas de test embarqués :** PAS 161 post-partum → remplie ; PAS 160 exactement (non incluse) → non remplie ; PAD 111 → remplie ; pendant la grossesse : hors champ → non applicable ; statut obstétrical inconnu → indéterminée

**Données depuis le dossier de l'application :** partielle (manquent : `phase`)

**Points à vérifier :** aucun repéré automatiquement.

**Avis proposé (expert, à confirmer par le relecteur) : à corriger.** La source (NICE NG133) écrit « over 160 mmHg systolic or over 110 mmHg diastolic », donc la règle exige > 160 / > 110. Conséquence : en post-partum, une PA d'exactement 160/110 ne déclenche pas cette règle, et OB-HTA-001 ne s'applique que pendant la grossesse : aucune alerte. Pendant la grossesse, la même valeur est une urgence critique (≥ 160 / ≥ 110, ESC). Proposition, par prudence et par cohérence : seuils inclusifs (≥ 160 / ≥ 110) avec l'écart consigné, comme pour les seuils d'hCG, et gravité critique comme en grossesse (l'HTA sévère du post-partum expose au même risque d'AVC).

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 32. `OB-MFIU-GEM-001` — Mort fœtale d'un jumeau : évaluation du jumeau survivant ; monochoriale : centre de compétence, recherche urgente d'une anémie fœtale aiguë, pas de naissance immédiate ; bichoriale : échographie mensuelle, pas de prématurité induite (CNGOF 2024)

Alerte · gravité **élevée** · priorité 74 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (mort fœtale) · fichier `mort_foetale.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Grossesse gémellaire : mort fœtale d'un des jumeaux, l'autre vivant (`twin_single_fetal_death`) = oui

**Message affiché :**
> Mort fœtale d'un jumeau : évaluer le jumeau survivant dès le diagnostic ; bilan étiologique orienté vers le risque pour le cojumeau ; pas de suivi du bilan d'hémostase ; examens génétiques, fœtopathologiques et placentaires possibles après l'accouchement.
>
> *Branche (si Chorionicité de la grossesse gémellaire (`twin_chorionicity`) ∈ {monochoriale_biamniotique})* : Monochoriale biamniotique : informer le centre de compétence ; rechercher en urgence des signes échographiques d'anémie fœtale aiguë chez le survivant ; échographie hebdomadaire le premier mois ; imagerie cérébrale (échographie et IRM) au moins 4 semaines après ; ne pas induire la naissance immédiatement, terme discuté avec le centre de compétence.
>
> *Branche (si Chorionicité de la grossesse gémellaire (`twin_chorionicity`) ∈ {bichoriale})* : Bichoriale : suivi échographique mensuel ; ne pas induire de prématurité.

**Sources citées :**
- `CNGOF-MORT-FOETALE-2024-P8.1.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 46 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale dans le cadre d’une grossesse gémellaire, il est proposé qu’une évaluation du jumeau survivant soit réalisée dès que le diagnostic est posé. »
- `CNGOF-MORT-FOETALE-2024-P8.1.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 47 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé que la réalisation d’un bilan étiologique de la mort fœtale au moment du diagnostic soit adaptée aux circonstances de celle-ci et s’attache surtout à évaluer s’il existe un risque pour le cojumeau. Après l’accouchement, des examens cytogénétiques, fœtopathologiques et placentaires peuvent être proposés comme pour les grossesses monofœtales, mais en informant le couple que ceux-ci risquent d’être moins contributifs si le délai entre la mort fœtale et l’accouchement est important. »
- `CNGOF-MORT-FOETALE-2024-P8.1.3` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 47 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale dans le cadre d’une grossesse gémellaire, il est proposé de ne pas réaliser de suivi du bilan d’hémostase. »
- `CNGOF-MORT-FOETALE-2024-P8.3.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 48 (pages du PDF), Avis d'experts, recommandation) : « En cas de diagnostic de mort fœtale dans le cadre d’une grossesse gémellaire monochoriale biamniotique, il est proposé d’informer le centre de compétence. »
- `CNGOF-MORT-FOETALE-2024-P8.3.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 48 (pages du PDF), Avis d'experts, recommandation) : « En cas de diagnostic de mort fœtale dans le cadre d’une grossesse gémellaire monochoriale biamniotique, il est proposé de rechercher en urgence des signes d’anémie fœtale aiguë à l’échographie chez le jumeau survivant. »
- `CNGOF-MORT-FOETALE-2024-P8.3.3` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 48 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale dans le cadre d’une grossesse gémellaire monochoriale biamniotique, il est proposé une surveillance échographique hebdomadaire le premier mois. Une imagerie cérébrale fœtale associant une échographie diagnostique et une IRM est préconisée au moins 4 semaines après le diagnostic de mort fœtale selon l’âge gestationnel. »
- `CNGOF-MORT-FOETALE-2024-P8.3.4` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 49 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale d’un des jumeaux dans un contexte de grossesse monochoriale, il est proposé de ne pas induire la naissance immédiatement. L’âge gestationnel de naissance pourra être discuté avec le centre de compétences. »
- `CNGOF-MORT-FOETALE-2024-P8.2.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 47 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé que le suivi échographique soit mensuel dans les suites d’une mort fœtale en cas de grossesse bichoriale. »
- `CNGOF-MORT-FOETALE-2024-P8.2.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 47 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé de ne pas induire de pré- maturité à la suite de la mort fœtale d’un jumeau en cas de grossesse bichoriale. »

**Notes d'interprétation :** Alerte non masquable. Ne pas cocher en plus « mort fœtale » (règles de déclenchement non applicables au jumeau survivant) : le moteur signale cette incohérence.

**Limites :** CNGOF 2024 (mort fœtale, recommandations pour la pratique clinique) ; décision du médecin et souhait des parents. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** monochoriale → remplie ; pas de mort fœtale → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `twin_single_fetal_death`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 33. `OB-PER-LOSA-REP-001` — Lésion du sphincter anal (3e ou 4e degré) : réparation par un opérateur formé, au bloc sous anesthésie locorégionale ou générale ; technique selon le degré ; toucher rectal après ; compte rendu détaillé (RCOG, CNGOF 2018)

Alerte · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (périnée) · fichier `perinee.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- Lésion périnéale après l'accouchement (classification NICE/RCOG : 1 = peau ; 2 = muscles du périnée ; 3a = moins de 50 % du sphincter externe ; 3b = plus de 50 % ; 3c = sphincter interne ; 4 = muqueuse anale ; épisiotomie suturée comme un 2e degré) (`perineal_tear_degree`) ∈ {3a, 3b, 3c, 4}

**Message affiché :**
> LOSA : réparation par un praticien formé (ou un interne supervisé), au bloc opératoire, sous anesthésie locorégionale ou générale, avec bon éclairage et instruments adaptés (en salle de naissance seulement après avis d'un senior) ; en cas de saignement abondant, méchage vaginal et bloc au plus vite ; en cas de difficulté, réparation différable de quelques heures ; éviter les points en X ; toucher rectal après la réparation (retirer tout fil transfixiant) ; compte rendu détaillé des structures atteintes, de la technique et du matériel.
>
> *Branche (si Lésion périnéale après l'accouchement (classification NICE/RCOG : 1 = peau ; 2 = muscles du périnée ; 3a = moins de 50 % du sphincter externe ; 3b = plus de 50 % ; 3c = sphincter interne ; 4 = muqueuse anale ; épisiotomie suturée comme un 2e degré) (`perineal_tear_degree`) ∈ {3a})* : 3a (rupture partielle du sphincter externe) : suture bout-à-bout.
>
> *Branche (si Lésion périnéale après l'accouchement (classification NICE/RCOG : 1 = peau ; 2 = muscles du périnée ; 3a = moins de 50 % du sphincter externe ; 3b = plus de 50 % ; 3c = sphincter interne ; 4 = muqueuse anale ; épisiotomie suturée comme un 2e degré) (`perineal_tear_degree`) ∈ {3b})* : 3b : sphincter externe en paletot ou bout-à-bout si la rupture est complète (résultats équivalents), bout-à-bout si elle est partielle ; fil monofilament 3-0 PDS ou tressé 2-0 polyglactine ; noeuds enfouis sous les muscles superficiels.
>
> *Branche (si Lésion périnéale après l'accouchement (classification NICE/RCOG : 1 = peau ; 2 = muscles du périnée ; 3a = moins de 50 % du sphincter externe ; 3b = plus de 50 % ; 3c = sphincter interne ; 4 = muqueuse anale ; épisiotomie suturée comme un 2e degré) (`perineal_tear_degree`) ∈ {3c, 4})* : 3c ou 4 : muqueuse anorectale suturée (polyglactine 3-0) si elle est atteinte ; sphincter interne réparé séparément par points séparés ou en U, sans chevauchement ; sphincter externe en paletot ou bout-à-bout ; pronostic fonctionnel moins bon que pour 3a-3b.

**Sources citées :**
- `RCOG-GTG29-2015-R012` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 2, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Repair of third-and fourth-degree tears should be conducted by an appropriately trained clinician or by a trainee under supervision. »
- `RCOG-GTG29-2015-R013` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 2, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Repair should take place in an operating theatre, under regional or general anaesthesia, with good lighting and with appropriate instruments. If there is excessive bleeding, a vaginal pack should be inserted and the woman should be taken to the theatre as soon as possible. Repair of OASIS in the delivery room may be performed in certain circumstances after discussion with a senior obstetrician. »
- `CNGOF-PREVENTION-PERINEALE-2018-S079` (CNGOF, Prévention et protection périnéale en obstétrique : recommandations pour la pratique clinique (texte court) (2018), p. 14 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « En cas de difficulté, la réparation des LOSA peut être différée de quelques heures pour qu’elle soit réalisée dans de meilleures conditions (grade C). »
- `RCOG-GTG29-2015-R014` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Figure of eight sutures should be avoided during the repair of OASIS because they are haemostatic in nature and may cause tissue ischaemia. »
- `RCOG-GTG29-2015-R015` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « A rectal examination should be performed after the repair to ensure that sutures have not been inadvertently inserted through the anorectal mucosa. If a suture is identified it should be removed. »
- `CNGOF-PREVENTION-PERINEALE-2018-S074` (CNGOF, Prévention et protection périnéale en obstétrique : recommandations pour la pratique clinique (texte court) (2018), p. 14 (pages du PDF), Accord professionnel ; Grade C (CNGOF, gradation HAS), recommandation) : « Pour la réparation des LOSA, il est recommandé de se mettre dans les meilleures conditions chirurgicales possibles (accord professionnel) ; un compte rendu détaillé de l'étendue des lésions, de la méthode de réparation et du matériel utilisé est recommandé (grade C). »
- `RCOG-GTG29-2015-R037` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 4, p. 14, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Documentation of the anatomical structures involved, the method of repair and the suture materials should be made. »
- `RCOG-GTG29-2015-R019` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Grade D (RCOG), recommandation) : « For partial thickness (all 3a and some 3b) tears, an end-to-end technique should be used. »
- `RCOG-GTG29-2015-R018` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Grade A (RCOG), recommandation) : « For repair of a full thickness EAS tear, either an overlapping or an end-to-end (approximation) method can be used with equivalent outcomes. »
- `CNGOF-PREVENTION-PERINEALE-2018-S077` (CNGOF, Prévention et protection périnéale en obstétrique : recommandations pour la pratique clinique (texte court) (2018), p. 14 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « La réparation du sphincter externe peut être indifféremment suturée en paletot ou en bout-à-bout (grade B). »
- `RCOG-GTG29-2015-R021` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 11, Grade B (RCOG), recommandation) : « When repair of the EAS and/or IAS muscle is being performed, either monofilament sutures such as 3-0 PDS or modern braided sutures such as 2-0 polyglactin can be used with equivalent outcomes. »
- `RCOG-GTG29-2015-R022` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 11, Grade B (RCOG), recommandation) : « When obstetric anal sphincter repairs are being performed, the burying of surgical knots beneath the superficial perineal muscles is recommended to minimise the risk of knot and suture migration to the skin. »
- `RCOG-GTG29-2015-R016` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Grade D (RCOG), recommandation) : « The torn anorectal mucosa should be repaired with sutures using either the continuous or interrupted technique. »
- `RCOG-GTG29-2015-R020` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 11, Grade D (RCOG), recommandation) : « 3-0 polyglactin should be used to repair the anorectal mucosa as it may cause less irritation and discomfort than polydioxanone (PDS) sutures. »
- `RCOG-GTG29-2015-R017` (RCOG, The Management of Third- and Fourth-Degree Perineal Tears (Green-top Guideline No. 29) (2015), p. 3, p. 10, Grade C (RCOG), recommandation) : « Where the torn IAS can be identified, it is advisable to repair this separately with interrupted or mattress sutures without any attempt to overlap the IAS. »
- `CNGOF-PREVENTION-PERINEALE-2018-S012` (CNGOF, Prévention et protection périnéale en obstétrique : recommandations pour la pratique clinique (texte court) (2018), p. 7 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP3 (niveau de preuve des données citées dans la phrase), recommandation) : « Les LOSA avec une atteinte isolée du sphincter anal externe (3a et 3b) semblent avoir un meilleur pronostic fonctionnel que les LOSA avec atteinte du sphincter anal interne ou de la muqueuse rectale (3c et 4) (NP3). »

**Notes d'interprétation :** Alerte non masquable ; le degré est saisi par le médecin (degré supérieur en cas de doute).

**Limites :** CNGOF 2018 (prévention et protection périnéale en obstétrique), RCOG GTG 29 (2015, lésions du sphincter anal) et NICE NG235 (2026, soins pendant le travail) ; décision du médecin et choix de la femme.

**Cas de test embarqués :** 3b → remplie ; 2e degré → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `perineal_tear_degree`, `phase`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 34. `OB-PLI-HCG-003` — Grossesse de localisation indéterminée : hCG en baisse de moins de 50 % ou en hausse de moins de 63 % à 48 heures, revue sous 24 heures (NICE NG126 1.8.9)

Alerte · gravité **élevée** · priorité 80 · version 1.1.0 · signée le 2026-12-10 · domaine obstetrique (début de grossesse : grossesse de localisation indéterminée) · fichier `grossesse_localisation_indeterminee.json`

**S'applique si :**
- Grossesse de localisation indéterminée (diagnostic posé par le médecin) (`pregnancy_unknown_location`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - **toutes** les conditions suivantes :
    - Sens de la variation de l'hCG sérique entre les deux derniers dosages espacés de 48 heures (`serum_hcg_change_48h_direction`) ∈ {decrease}
    - Amplitude (valeur absolue, %) de la variation de l'hCG sérique entre les deux derniers dosages espacés de 48 heures (`serum_hcg_change_48h_magnitude_pct`) ≤ 50 %
  - **toutes** les conditions suivantes :
    - Sens de la variation de l'hCG sérique entre les deux derniers dosages espacés de 48 heures (`serum_hcg_change_48h_direction`) ∈ {increase, unchanged}
    - Amplitude (valeur absolue, %) de la variation de l'hCG sérique entre les deux derniers dosages espacés de 48 heures (`serum_hcg_change_48h_magnitude_pct`) ≤ 63 %

**Seuils et ancrage mot pour mot dans la source :**
- `serum_hcg_change_48h_magnitude_pct` ≤ 50 % — « a decrease in serum hCG levels less than 50% »
- `serum_hcg_change_48h_magnitude_pct` ≤ 63 % — « an increase less than 63% »

**Message affiché :**
> Variation de l'hCG à 48 heures entre les deux seuils de la source : revue clinique dans le service d'urgences gynécologiques du début de grossesse dans le délai de la recommandation citée. Décision du médecin.

**Sources citées :**
- `NICE-NG126-2026-1.8.9` (NICE, Ectopic pregnancy and miscarriage: diagnosis and initial management (NICE guideline NG126) (2026), p. 22, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), seuils et délai de revue) : « For a woman with a decrease in serum hCG levels less than 50%, or an increase less than 63%, refer her for clinical review in the early pregnancy assessment service within 24 hours. »
- `NICE-NG126-2026-1.8.5` (NICE, Ectopic pregnancy and miscarriage: diagnosis and initial management (NICE guideline NG126) (2026), p. 21, Recommandation NICE - verbe « take » (force non qualifiée par la convention offer/consider), deux dosages à 48 heures d'intervalle, jamais moins) : « Take 2 serum hCG measurements as near as possible to 48 hours apart (but no earlier) to determine subsequent management of a pregnancy of unknown location. Take further measurements only after review by a senior healthcare professional. »

**Notes d'interprétation :** Variation calculée par le moteur entre les deux derniers dosages datés, seulement s'ils sont espacés d'exactement 2 jours (les dates ne portent pas l'heure ; NICE NG126 1.8.5 : « as near as possible to 48 hours apart (but no earlier) »). Autre intervalle, ou plusieurs dosages le même jour : variation inconnue, règle indéterminée. Valeur inchangée (plateau, 0 %) rangée avec « une hausse de moins de 63 % » : choix clinique du relecteur (10/12/2026), le plateau étant le profil le plus évocateur de grossesse extra-utérine ; la source ne cite pas le plateau.

**Limites :** Seuils inclus (≤ 50 % de baisse, ≤ 63 % de hausse) alors que la source écrit « less than » : valeurs exactement au seuil rangées ici par prudence (choix clinique du relecteur, 10/12/2026), pour qu'aucune variation ne reste sans conduite.

**Cas de test embarqués :** hausse de 40 % → remplie ; baisse de 30 % → remplie ; plateau → remplie ; hausse de 70 % (règle 001) → non remplie ; baisse de 60 % (règle 002) → non remplie ; hausse de exactement 63 % (seuil inclus par prudence) → remplie ; statut de localisation non documenté → indéterminée ; baisse de exactement 50 % (seuil inclus par prudence) → remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** 
- ⚠ Seuil inclusif (≤ 50) alors que l'ancre est stricte : « a decrease in serum hCG levels less than 50% ».
- ⚠ Seuil inclusif (≤ 63) alors que l'ancre est stricte : « an increase less than 63% ».
- ⚠ Les notes mentionnent « choix clinique » : choix non tiré de la source, à confirmer.

**Avis proposé (expert, à confirmer par le relecteur) : OK.** Seuils inclus et plateau en revue sous 24 h : décisions signées le 10/12/2026.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 35. `OB-PP-ALERTE-001` — Signe d'alerte du post-partum : avis médical sans délai (saignement, infection, thrombose, douleur thoracique, céphalée, mastite) (NICE NG194)

Alerte · gravité **élevée** · priorité 80 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (post-partum) · fichier `post_partum.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) renseigné(e)

**Message affiché :**
> Signe d'alerte du post-partum : avis médical sans délai ; orienter selon la cause suspectée.
>
> *Branche (si Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) ∈ {saignement})* : Saignement brutal, très abondant, persistant ou qui augmente, caillots ou débris : rétention placentaire ou endométrite possibles ; évaluer la sévérité et les facteurs de risque d'hémorragie du post-partum ; l'anémie et un poids inférieur à 50 kg en début de grossesse aggravent les conséquences d'une hémorragie secondaire.
>
> *Branche (si Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) ∈ {infection})* : Douleur abdominale, pelvienne ou périnéale, fièvre, frissons ou pertes malodorantes : infection possible ; sepsis puerpéral suspecté ou confirmé : examiner aussi le bébé.
>
> *Branche (si Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) ∈ {jambe_ou_dyspnee, douleur_thoracique})* : Jambe gonflée et douloureuse, essoufflement ou douleur thoracique : thromboembolie veineuse ou problème cardiaque possibles.
>
> *Branche (si Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) ∈ {cephalee})* : Céphalée persistante ou sévère : hypertension, pré-éclampsie, brèche dure-mérienne, migraine, pathologie intracrânienne ou infection possibles.
>
> *Branche (si Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) (`pp_warning_sign`) ∈ {sein_rouge_24h})* : Sein rouge et gonflé depuis plus de 24 heures malgré les mesures simples : mastite possible.

**Sources citées :**
- `NICE-NG194-2026-1.2.4` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 14, p. 15, Négative - formulation NICE « do not », recommandation) : « At the first postnatal midwife contact, inform the woman that the following are symptoms or signs of potentially serious conditions, and she should seek medical advice without delay if any of these occur: • sudden or very heavy vaginal bleeding, or persistent or increased vaginal bleeding, which could indicate retained placental tissue or endometritis • abdominal, pelvic or perineal pain, fever, shivering, or vaginal discharge with an unpleasant smell, which could indicate infection • leg swelling and tenderness, or shortness of breath, which could indicate venous thromboembolism • chest pain, which could indicate venous thromboembolism or cardiac problems • persistent or severe headache, wh […] »
- `NICE-NG194-2026-1.2.6` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 15, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « All healthcare professionals should ensure appropriate referral if there are concerns about the woman's health. »
- `NICE-NG194-2026-1.2.13` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 17, Recommandation NICE - verbe « discuss » (force non qualifiée par la convention offer/consider), recommandation) : « Discuss with women what vaginal bleeding to expect after the birth (lochia), and advise women to seek medical advice if: • the vaginal bleeding is sudden or very heavy • the bleeding increases • they pass clots, placental tissue or membranes • they have symptoms of possible infection, such as abdominal, pelvic or perineal pain, fever, shivering, or vaginal bleeding or discharge has an unpleasant smell • they have concerns about vaginal bleeding after the birth. »
- `NICE-NG194-2026-1.2.14` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 17, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a women seeks medical advice about vaginal bleeding after the birth, assess the severity, and be aware of the risk factors for postpartum haemorrhage in the NICE guideline on intrapartum care. Also be aware of the following factors, which may worsen the consequences of secondary postpartum haemorrhage: • anaemia • weight of less than 50 kg at the first appointment with the midwife during pregnancy (booking appointment). »
- `NICE-NG194-2026-1.2.8` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 15, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For guidance on care for women with symptoms or signs of sepsis, see the NICE guideline on suspected sepsis in pregnant or recently pregnant people. If the woman has confirmed or suspected puerperal sepsis, assess the baby for symptoms or signs of infection. »
- `NICE-NG194-2026-1.2.9` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 15, p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For postnatal care of women who have had hypertension or pre‑eclampsia in pregnancy, see the NICE guideline on hypertension in pregnancy, in particular: • postnatal investigation, monitoring and treatment: － for women with chronic hypertension － for women with gestational hypertension － for women with pre-eclampsia • antihypertensive treatment during the postnatal period, including when breastfeeding • advice and follow-up at transfer to community care. »

**Notes d'interprétation :** Alerte non masquable ; les règles d'urgence (HPP, sepsis, HTA du post-partum, MTEV) restent prioritaires.

**Limites :** NICE NG194 (2026, soins postnatals) ; organisation britannique (sage-femme, visiteuse de santé) adaptée au contexte local ; les recommandations OMS post-partum 2022 de la base ne sont pas encodées dans ce lot.

**Cas de test embarqués :** céphalée → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `phase`, `pp_warning_sign`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 36. `OB-PP-NN-001` — Nouveau-né : signe de gravité, évaluation immédiate en urgence ; absence de méconium à 24 heures, avis médical (NICE NG194)

Alerte · gravité **élevée** · priorité 85 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (post-partum) · fichier `post_partum.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- Nouveau-né : signe de gravité (« red flag » NICE) ou absence d'émission de méconium à 24 h (`newborn_concern`) renseigné(e)

**Message affiché :**
> Inquiétude des parents : indicateur important d'une maladie grave du bébé ; la fièvre peut manquer chez le jeune nourrisson infecté.
>
> *Branche (si Nouveau-né : signe de gravité (« red flag » NICE) ou absence d'émission de méconium à 24 h (`newborn_concern`) ∈ {signe_de_gravite})* : Signe de gravité (aspect malade, pâleur, marbrures ou cyanose, absence de réaction, cri faible ou aigu, geignement, polypnée > 60/min, tirage, température ≥ 38 °C ou < 36 °C, purpura, fontanelle bombée, raideur de nuque, convulsions, déshydratation, vomissements en jet ou bilieux) : évaluation immédiate par un service d'urgence.
>
> *Branche (si Nouveau-né : signe de gravité (« red flag » NICE) ou absence d'émission de méconium à 24 h (`newborn_concern`) ∈ {absence_meconium_24h})* : Méconium non émis dans les 24 heures : possible affection grave, avis médical.

**Sources citées :**
- `NICE-NG194-2026-1.4.1` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 24, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Listen carefully to parents' concerns about their baby's health and treat their concerns as an important indicator of possible serious illness in their baby. »
- `NICE-NG194-2026-1.4.4` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 24, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Be aware that fever may not be present in young babies with a serious infection. »
- `NICE-NG194-2026-1.4.9` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 25, p. 26, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « Recognise the following as 'red flags' for serious illness in young babies: • appearing ill to a healthcare professional • appearing pale, ashen, mottled or blue (cyanosis) • unresponsive or unrousable • having a weak, abnormally high-pitched or continuous cry • abnormal breathing pattern, such as: － grunting respirations － increased respiratory rate (over 60 breaths/minute) － chest indrawing • temperature of 38°C or over or under 36°C • non-blanching rash • bulging fontanelle • neck stiffness • seizures • focal neurological signs • diarrhoea associated with dehydration • frequent forceful (projectile) vomiting • bilious vomiting (green or yellow-green vomit). See the following sections in o […] »
- `NICE-NG194-2026-1.4.10` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 26, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a baby is thought to be seriously unwell based on a 'red flag' (see recommendation 1.4.9) or on an overall assessment of their condition, arrange an immediate assessment with an appropriate emergency service. If the baby's condition is immediately life-threatening, dial 999. »
- `NICE-NG194-2026-1.3.2` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 19, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Be aware that if the baby has not passed meconium within 24 hours of birth, this may indicate a serious disorder and requires medical advice. »
- `NICE-NG194-2026-1.1.10` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 10, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Before transfer from the maternity unit to community care, or before the midwife leaves after a home birth: • assess the woman's health (see recommendations 1.2.2 and 1.2.3) • assess the woman's bladder function by measuring the volume of the first void after giving birth • assess the baby's health (including physical inspection and observation) • if the baby has not passed meconium, advise the parents that if the baby does not do so within 24 hours of birth, they should seek advice from a healthcare professional (also see recommendation 1.3.12) • make sure there is a plan for feeding the baby, which should include observing at least 1 effective feed. »

**Notes d'interprétation :** Alerte non masquable ; l'évaluation du nouveau-né relève du pédiatre.

**Limites :** NICE NG194 (2026, soins postnatals) ; organisation britannique (sage-femme, visiteuse de santé) adaptée au contexte local ; les recommandations OMS post-partum 2022 de la base ne sont pas encodées dans ce lot.

**Cas de test embarqués :** signe de gravité → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `newborn_concern`, `phase`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 37. `OB-PPGL-001` — Phéochromocytome ou paragangliome : métanéphrines plasmatiques libres ou urinaires fractionnées ; imagerie après preuve biologique ; blocage alpha 7 à 14 jours avant la chirurgie ; centre expert, en particulier pendant la grossesse (Endocrine Society 2014)

Alerte · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (endocrinopathies) · fichier `pheochromocytome.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Phéochromocytome ou paragangliome suspecté ou connu (`ppgl_suspected_or_known`) = oui
  - Phéochromocytome ou paragangliome confirmé biologiquement (métanéphrines) (`ppgl_biochemically_confirmed`) renseigné(e)

**Message affiché :**
> Phéochromocytome ou paragangliome : prise en charge par une équipe pluridisciplinaire d'un centre expert, orientation impérative en cas de grossesse ; conseil génétique avec décision partagée.
>
> *Branche (si Phéochromocytome ou paragangliome confirmé biologiquement (métanéphrines) (`ppgl_biochemically_confirmed`) = non)* : Suspicion : dosage des métanéphrines plasmatiques libres (patiente allongée) ou urinaires fractionnées, par chromatographie liquide avec spectrométrie de masse ; imagerie seulement après preuve biologique.
>
> *Branche (si Phéochromocytome ou paragangliome confirmé biologiquement (métanéphrines) (`ppgl_biochemically_confirmed`) = oui)* : Confirmé : localisation (scanner en premier, IRM selon les situations dont la limitation de l'irradiation) ; blocage préopératoire, alpha-bloquants en premier, pendant 7 à 14 jours avec régime riche en sel et apports hydriques ; surveillance tensionnelle, cardiaque et glycémique après l'intervention ; métanéphrines annuelles à vie.

**Sources citées :**
- `ENDO-PPGL-2014-R024` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 3 (PDF), Ungraded recommendation (énoncé non gradé, imprimé tel quel), recommandation) : « We recommend that patients with PPGLs should be evaluated and treated by multidisciplinary teams at centers with appropriate expertise to ensure favorable outcome. In particular, patients should be referred to such centers should there be pregnancy, metastatic disease, or issues concerning the complexity or difficulty in biochemical diagnosis; localization; performance and interpretation of genetic testing; preoperative preparation; surgical treatment; and follow-up. »
- `ENDO-PPGL-2014-R010` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕⊕○ – moderate quality (GRADE, Endocrine Society), recommandation) : « We recommend that all patients with PPGLs should be engaged in shared decision making for genetic testing. »
- `ENDO-PPGL-2014-R013` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), Ungraded recommendation (énoncé non gradé, imprimé tel quel), recommandation) : « We recommend that genetic testing for PPGL be delivered within the framework of health care. Specifically, pretest and post-test counseling should be available. All tests for PPGL genetic testing should be performed by accredited laboratories. »
- `ENDO-PPGL-2014-R001` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕⊕⊕ – high quality (GRADE, Endocrine Society), recommandation) : « We recommend that initial biochemical testing for PPGLs should include measurements of plasma free metanephrines or urinary fractionated metanephrines. »
- `ENDO-PPGL-2014-R002` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 2 – recommandation faible (« we suggest ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We suggest using liquid chromatography with mass spectrometric or electrochemical detection methods rather than other laboratory methods to establish a biochemical diagnosis of PPGL. »
- `ENDO-PPGL-2014-R003` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 2 – recommandation faible (« we suggest ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « For measurements of plasma metanephrines, we suggest drawing blood with the patient in the supine position and use of reference intervals established in the same position. »
- `ENDO-PPGL-2014-R005` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We recommend that imaging studies to locate PPGL should be initiated once there is clear biochemical evidence of a PPGL. »
- `ENDO-PPGL-2014-R006` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 2 – recommandation faible (« we suggest ») (Endocrine Society, GRADE) ; ⊕⊕⊕○ – moderate quality (GRADE, Endocrine Society), recommandation) : « We suggest computed tomography (CT) rather than magnetic resonance imaging (MRI) as the first-choice imaging modality because of its excellent spatial resolution for thorax, abdomen, and pelvis. »
- `ENDO-PPGL-2014-R007` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕⊕○ – moderate quality (GRADE, Endocrine Society), recommandation) : « We recommend MRI in patients with metastatic PPGL, for detection of skull base and neck paragangliomas, in patients with surgical clips that cause artifacts when using CT, in patients with an allergy to CT contrast, and in patients in whom radiation exposure should be limited (children, pregnant women, patients with known germline mutations, and those with recent excessive radiation exposure). »
- `ENDO-PPGL-2014-R014` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We recommend that all patients with a hormonally functional PPGL should undergo preoperative blockade to prevent perioperative cardiovascular complications. »
- `ENDO-PPGL-2014-R015` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 2 – recommandation faible (« we suggest ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We suggest α-adrenergic receptor blockers as the first choice. »
- `ENDO-PPGL-2014-R016` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We recommend preoperative medical treatment for 7 to 14 days to allow adequate time to normalize blood pressure and heart rate. Treatment should also include a high-sodium diet and fluid intake to reverse catecholamine-induced blood volume contraction preoperatively to prevent severe hypotension after tumor removal. »
- `ENDO-PPGL-2014-R017` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 1 – recommandation forte (« we recommend ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We recommend monitoring blood pressure, heart rate, and blood glucose levels with adjustment of associated therapies in the immediate postoperative period. »
- `ENDO-PPGL-2014-R018` (Endocrine Society, Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (2014), p. 2 (PDF), 2 – recommandation faible (« we suggest ») (Endocrine Society, GRADE) ; ⊕⊕○○ – low quality (GRADE, Endocrine Society), recommandation) : « We suggest measuring plasma or urine levels of metanephrines on follow-up to diagnose persistent disease. We suggest lifelong annual biochemical testing to assess for recurrent or metastatic disease. »

**Notes d'interprétation :** Confirmation biologique saisie par le médecin.

**Limites :** Endocrine Society 2014 ; la seule mention de la grossesse est l'orientation vers un centre expert ; l'imagerie pendant la grossesse (scanner) relève de l'avis expert ; aucune dose.

**Cas de test embarqués :** confirmé enceinte → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `ppgl_biochemically_confirmed`, `ppgl_suspected_or_known`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 38. `OB-PSY-URGENCE-001` — Urgence psychiatrique périnatale : psychose du post-partum suspectée (évaluation spécialisée dans les 4 heures) ; risque suicidaire (aide adaptée au niveau de risque) (NICE CG192)

Alerte · gravité **élevée** · priorité 90 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (santé mentale périnatale) · fichier `sante_mentale_perinatale.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Urgence psychiatrique périnatale : symptômes d'apparition brutale évoquant une psychose du post-partum ; risque d'auto-agression ou suicidaire (`perinatal_mh_emergency`) renseigné(e)

**Message affiché :**
> Urgence psychiatrique périnatale : évaluation des risques avec la femme (auto-négligence, auto-agression, idées et intentions suicidaires, risque pour autrui dont le bébé) ; protection de l'enfant selon les protocoles locaux si besoin.
>
> *Branche (si Urgence psychiatrique périnatale : symptômes d'apparition brutale évoquant une psychose du post-partum ; risque d'auto-agression ou suicidaire (`perinatal_mh_emergency`) ∈ {psychose_post_partum})* : Symptômes d'apparition brutale évoquant une psychose du post-partum : orientation vers un service de psychiatrie (de préférence périnatale) pour une évaluation immédiate, dans les 4 heures.
>
> *Branche (si Urgence psychiatrique périnatale : symptômes d'apparition brutale évoquant une psychose du post-partum ; risque d'auto-agression ou suicidaire (`perinatal_mh_emergency`) ∈ {risque_suicidaire})* : Risque d'auto-agression ou suicidaire : vérifier le soutien social, organiser une aide adaptée au niveau de risque, informer les professionnels concernés, conseiller de recourir à l'aide si la situation s'aggrave.

**Sources citées :**
- `NICE-CG192-2020-1.6.3` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 23, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Carry out a risk assessment in conjunction with the woman and, if she agrees, her partner, family or carer. Focus on areas that are likely to present possible risk such as self‑neglect, self‑harm, suicidal thoughts and intent, risks to others (including the baby), smoking, drug or alcohol misuse and domestic violence and abuse. »
- `NICE-CG192-2020-1.6.4` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 23, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If there is a risk of, or there are concerns about, suspected child maltreatment, follow local safeguarding protocols. »
- `NICE-CG192-2020-1.5.12` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 21, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman has sudden onset of symptoms suggesting postpartum psychosis, refer her to a secondary mental health service (preferably a specialist perinatal mental health service) for immediate assessment (within 4 hours of referral). »
- `NICE-CG192-2020-1.6.5` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 23, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If there is a risk of self‑harm or suicide: • assess whether the woman has adequate social support and is aware of sources of help • arrange help appropriate to the level of risk • inform all relevant healthcare professionals (including the GP and those identified in the care plan [see recommendation 1.6.6]) • advise the woman, and her partner, family or carer, to seek further help if the situation deteriorates. »

**Notes d'interprétation :** Alerte non masquable.

**Limites :** NICE CG192 (santé mentale anténatale et postnatale, mise à jour 2020) ; décision partagée ; organisation britannique (services de santé mentale périnatale) adaptée au contexte local ; aucune dose de psychotrope dans la source.

**Cas de test embarqués :** psychose → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `perinatal_mh_emergency`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 39. `OB-RCF-BRADY-001` — Bradycardie aiguë ou décélération prolongée de 3 minutes ou plus : revue obstétricale urgente, naissance accélérée si événement aigu, préparation d'une naissance urgente (NICE NG229)

Alerte · gravité **élevée** · priorité 95 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (surveillance fœtale) · fichier `rythme_cardiaque_foetal.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Bradycardie aiguë ou décélération prolongée unique de 3 minutes ou plus (`prolonged_deceleration_3min`) = oui

**Message affiché :**
> Bradycardie aiguë ou décélération prolongée unique de 3 minutes ou plus : revue obstétricale urgente ; événement aigu (procidence du cordon, hématome rétroplacentaire, rupture utérine) : accélérer la naissance ; mesures conservatrices selon la cause ; préparer une naissance urgente avec le pédiatre et l'anesthésiste ; noter l'heure de la demande de revue et de la décision.

**Sources citées :**
- `NICE-NG229-2026-1.5.9` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 27, p. 28, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If there is an acute bradycardia, or a single prolonged deceleration for 3 minutes or more: • urgently seek obstetric review • if there has been an acute event (for example, cord prolapse, suspected placental abruption or suspected uterine rupture), expedite the birth • consider possible underlying causes and undertake conservative measures as indicated (see the section on underlying causes and conservative measures) • make preparations for an urgent birth, including a request for paediatric or neonatal support. • expedite the birth if the acute bradycardia persists for 9 minutes, or less if there are significant antenatal or intrapartum risk factors for fetal compromise. If the fetal heart  […] »
- `NICE-NG229-2026-1.5.10` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 28, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a decision is made to expedite birth, ensure the time at which urgent review was sought, and the time the decision was made, are documented. »

**Notes d'interprétation :** Alerte non masquable.

**Limites :** NICE NG229 (2026, surveillance fœtale pendant le travail) ; classification des enregistrements du travail seulement (pas des enregistrements anténatals) ; décision clinique d'ensemble ; aucune RPC française sur ce thème dans la base.

**Cas de test embarqués :** décélération prolongée → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `prolonged_deceleration_3min`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 40. `OB-RCF-CTG-001` — Enregistrement du RCF pendant le travail : classification NICE (normal, suspect, pathologique) à partir du rythme de base, de la variabilité, des décélérations et des contractions ; conduite selon la catégorie (NICE NG229)

Alerte · gravité **élevée** · priorité 75 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (surveillance fœtale) · fichier `rythme_cardiaque_foetal.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) renseigné(e)
  - Nombre de contractions en 10 minutes (`contractions_per_10min`) renseigné(e)
  - Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) renseigné(e)
  - Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `fhr_baseline_bpm` < 100 bpm — « below 100 beats a minute »
- `fhr_baseline_bpm` > 160 bpm — « above 160 »
- `fhr_baseline_bpm` entre 100 et 109 bpm — « 100 to 109 beats a minute »
- `contractions_per_10min` ≥ 5 /10 min — « 5 or more contractions in 10 minutes »
- `fhr_baseline_bpm` entre 100 et 109 bpm — « 100 to 109 beats a minute »
- `fhr_baseline_bpm` entre 100 et 109 bpm — « 100 to 109 beats a minute »
- `contractions_per_10min` ≥ 5 /10 min — « 5 or more contractions in 10 minutes »
- `contractions_per_10min` ≥ 5 /10 min — « 5 or more contractions in 10 minutes »
- `fhr_baseline_bpm` entre 100 et 109 bpm — « 100 to 109 beats a minute »
- `contractions_per_10min` ≥ 5 /10 min — « 5 or more contractions in 10 minutes »
- `fhr_baseline_bpm` entre 110 et 160 bpm — « stable baseline of 110 to 160 beats a minute »
- `contractions_per_10min` < 5 /10 min — « fewer than 5 contractions in 10 minutes »

**Message affiché :**
> Classification de l'enregistrement : à intégrer à l'évaluation horaire complète (facteurs de risque anténatals et pendant le travail, évolution dans le temps) ; distinguer le rythme fœtal du pouls maternel ; un rythme de base stable entre 110 et 160 avec une variabilité normale correspond à un faible risque d'acidose ; les accélérations sont rassurantes ; pas d'oxygène maternel ni d'amnio-infusion comme mesures de réanimation fœtale.
>
> *Branche (si **au moins une** des conditions suivantes :; **au moins une** des conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) < 100 bpm; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) > 160 bpm; **toutes** les conditions suivantes :; Phase active du deuxième stade du travail (`second_stage_active`) = oui; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = oui; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {rouge}; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {rouge}; **toutes** les conditions suivantes :; **au moins une** des conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) entre 100 et 109 bpm; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = oui; **au moins une** des conditions suivantes :; Nombre de contractions en 10 minutes (`contractions_per_10min`) ≥ 5 /10 min; Hypertonie utérine (`uterine_hypertonus`) = oui; **toutes** les conditions suivantes :; **au moins une** des conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) entre 100 et 109 bpm; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = oui; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {ambre}; **toutes** les conditions suivantes :; **au moins une** des conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) entre 100 et 109 bpm; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = oui; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {ambre}; **toutes** les conditions suivantes :; **au moins une** des conditions suivantes :; Nombre de contractions en 10 minutes (`contractions_per_10min`) ≥ 5 /10 min; Hypertonie utérine (`uterine_hypertonus`) = oui; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {ambre}; **toutes** les conditions suivantes :; **au moins une** des conditions suivantes :; Nombre de contractions en 10 minutes (`contractions_per_10min`) ≥ 5 /10 min; Hypertonie utérine (`uterine_hypertonus`) = oui; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {ambre}; **toutes** les conditions suivantes :; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {ambre}; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {ambre})* : Enregistrement pathologique (un critère rouge, ou au moins deux critères ambre) : revue urgente par un obstétricien et une sage-femme senior ; éliminer un événement aigu (procidence, hématome rétroplacentaire, rupture utérine) ; mesures conservatrices selon la cause probable ; si l'enregistrement reste pathologique, envisager d'accélérer la naissance (seuil très bas si les facteurs de risque évoluent).
>
> *Branche (si **au moins une** des conditions suivantes :; **au moins une** des conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) entre 100 et 109 bpm; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = oui; **au moins une** des conditions suivantes :; Nombre de contractions en 10 minutes (`contractions_per_10min`) ≥ 5 /10 min; Hypertonie utérine (`uterine_hypertonus`) = oui; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {ambre}; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {ambre})* : Enregistrement suspect (un critère ambre) : évaluation complète du risque et constantes maternelles ; causes possibles et mesures conservatrices (position, hypotension, hyperstimulation) ; accélérations présentes : acidose peu probable ; facteurs de risque associés (stagnation, sepsis, méconium) : revue urgente ; stimulation digitale du scalp à envisager.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Rythme cardiaque fœtal de base (battements/min) (`fhr_baseline_bpm`) entre 110 et 160 bpm; Augmentation du rythme de base de 20 battements/min ou plus depuis le début du travail ou la revue précédente (il y a une heure) (`fhr_baseline_rise_20`) = non; **toutes** les conditions suivantes :; Nombre de contractions en 10 minutes (`contractions_per_10min`) < 5 /10 min; Hypertonie utérine (`uterine_hypertonus`) = non; Variabilité du RCF, catégorie NICE (blanc : 5 à 25 bpm ; ambre : < 5 bpm pendant 30 à 50 min ou > 25 bpm jusqu'à 10 min ; rouge : < 5 bpm plus de 50 min, > 25 bpm plus de 10 min, ou sinusoïdal) (`ctg_variability_category`) ∈ {blanc}; Décélérations, catégorie NICE (blanc : absentes, précoces, ou variables sans caractère préoccupant ; ambre ou rouge : selon la durée et les caractères préoccupants des décélérations variables ou tardives) (`ctg_deceleration_category`) ∈ {blanc})* : Enregistrement normal (quatre critères blancs) : poursuite de la surveillance et des soins habituels, évaluation complète au moins toutes les heures.

**Sources citées :**
- `NICE-NG229-2026-1.4.31` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 24, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Include CTG categorisation as part of the full assessment of the condition of the woman and baby. Be aware categorisation is a tool which quickly communicates the current state of the CTG and should be used together with antenatal and intrapartum risk factors, to assess changes over time. »
- `NICE-NG229-2026-1.4.32` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 24, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Categorise CTG traces as follows, based on whether each of the 4 features (contractions, baseline, variability, decelerations) have been scored as white, amber or red: • normal － no amber or red features (all 4 features are white) • suspicious － any 1 feature is amber • pathological － any 1 feature is red, or － 2 or more features are amber. »
- `NICE-NG229-2026-1.4.33` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 24, Recommandation NICE - verbe « take » (force non qualifiée par la convention offer/consider), recommandation) : « Take into account any change in the categorisation of the CTG alongside other antenatal and intrapartum risk factors for hypoxia. Discuss the change and its implications with the woman, and take into account her preferences when deciding how to proceed. »
- `NICE-NG229-2026-1.4.12` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 17, p. 18, Recommandation NICE - verbe « use » (force non qualifiée par la convention offer/consider), recommandation) : « Use the following to work out the categorisation for contractions (see recommendation 1.4.31 to work out the overall categorisation for the CTG): • white － fewer than 5 contractions in 10 minutes • amber － 5 or more contractions in 10 minutes, leading to reduced resting time between contractions, or － hypertonus. »
- `NICE-NG229-2026-1.4.15` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 18, p. 19, Recommandation NICE - verbe « use » (force non qualifiée par la convention offer/consider), recommandation) : « Use the following to work out the categorisation for baseline fetal heart rate (see recommendation 1.4.31 to work out the overall categorisation for the CTG): • white － stable baseline of 110 to 160 beats a minute • amber － increase in baseline fetal heart rate of 20 beats a minute or more from the start of labour or since the last review an hour ago, or － 100 to 109 beats a minute (but see recommendation 1.4.16), or － unable to determine baseline • red － below 100 beats a minute, or － above 160 beats a minute. »
- `NICE-NG229-2026-1.4.18` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 20, Recommandation NICE - verbe « use » (force non qualifiée par la convention offer/consider), recommandation) : « Use the following to work out the categorisation for fetal heart rate variability (see recommendation 1.4.31 to work out the overall categorisation for the CTG): • white － 5 to 25 beats a minute • amber － fewer than 5 beats a minute for between 30 and 50 minutes, or － more than 25 beats a minute for up to 10 minutes • red － fewer than 5 beats a minute for more than 50 minutes, or － more than 25 beats a minute for more than 10 minutes, or － sinusoidal. »
- `NICE-NG229-2026-1.4.24` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 22, Recommandation NICE - verbe « use » (force non qualifiée par la convention offer/consider), recommandation) : « Use the following to work out the categorisation for decelerations in fetal heart rate (see recommendation 1.4.31 to work out the overall categorisation for the CTG): • white － no decelerations, or － early decelerations, or － variable decelerations that are not evolving to have concerning characteristics • amber － repetitive variable decelerations with any concerning characteristics for less than 30 minutes, or － non-repetitive variable decelerations with any concerning characteristics for more than 30 minutes • red － repetitive variable decelerations with any concerning characteristics for more than 30 minutes, or － late decelerations, or － acute bradycardia, or a single prolonged decelerat […] »
- `NICE-NG229-2026-1.4.37` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 25, Recommandation NICE - verbe « take » (force non qualifiée par la convention offer/consider), recommandation) : « Take into account that onset of hypoxia is both more common and more rapid in the active second stage of labour. Take an increase in the baseline fetal heart rate of 20 beats a minute or more from the start of labour or since the last review an hour ago as a red feature in active second stage labour. »
- `NICE-NG229-2026-1.4.5` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Differentiate between the maternal and fetal heartbeats hourly, or more often if there are any concerns. »
- `NICE-NG229-2026-1.4.4` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If there is a stable baseline fetal heart rate between 110 and 160 beats a minute and normal variability, continue usual care as the risk of fetal acidosis is low. »
- `NICE-NG229-2026-1.4.30` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 23, Recommandation NICE - verbe « take » (force non qualifiée par la convention offer/consider), recommandation) : « Take the following into account when assessing accelerations in fetal heart rate: • the presence of fetal heart rate accelerations, even with reduced variability, is generally a sign that the baby is healthy • the absence of accelerations on an otherwise normal CTG trace does not indicate fetal acidosis. »
- `NICE-NG229-2026-1.5.12` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 29, Négative - formulation NICE « do not offer », recommandation) : « Do not offer maternal facial oxygen therapy as part of conservative measures because it may harm the baby. However, it can be used if it is given for maternal issues such as hypoxia, or as part of preoxygenation before a potential anaesthetic. »
- `NICE-NG229-2026-1.5.13` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 29, Négative - formulation NICE « do not offer », recommandation) : « Do not offer amnioinfusion for intrauterine fetal resuscitation. »
- `NICE-NG229-2026-1.5.7` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 27, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If the CTG trace is categorised as pathological: • obtain an urgent review by an obstetrician and a senior midwife • exclude acute events (for example, cord prolapse, suspected placental abruption or suspected uterine rupture) that need immediate intervention • perform a full risk assessment, including a full set of maternal observations, taking into account the whole clinical picture, and document the findings • consider possible underlying causes and undertake conservative measures as indicated (see the section on underlying causes and conservative measures). »
- `NICE-NG229-2026-1.5.8` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 27, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If the CTG trace is still pathological after implementing conservative measures: • obtain a further urgent review by an obstetrician and a senior midwife • evaluate the whole clinical picture and consider expediting birth • if there are evolving intrapartum risk factors for fetal compromise, have a very low threshold for expediting birth. »
- `NICE-NG229-2026-1.5.11` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 28, p. 29, Négative - formulation NICE « do not offer » ; contient aussi « offer », recommandation) : « If there are any concerns about the baby's wellbeing, be aware of the possible underlying causes and start 1 or more of the following conservative measures based on an assessment of the most likely cause(s): • maternal position (as this can affect uterine blood flow and cord compression), encourage the woman to mobilise, or adopt an alternative position, and to avoid being supine • hypotension: － do not offer intravenous fluids to treat fetal heart rate abnormalities unless the woman is hypotensive or has signs of sepsis － if the woman is hypotensive secondary to an epidural top-up, start intravenous fluids, move her to a left lateral position and call an anaesthetist to review • excessive c […] »
- `NICE-NG229-2026-1.5.5` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 26, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If the CTG trace is categorised as suspicious and there are no other concerning risk factors: • perform a full risk assessment, including a full set of maternal observations, taking into account the whole clinical picture, and document the findings • note that if accelerations are present then fetal acidosis is unlikely • if the CTG trace was previously normal, consider possible underlying reasons for the change • undertake conservative measures as indicated (see the section on underlying causes and conservative measures). »
- `NICE-NG229-2026-1.5.6` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 26, p. 27, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If the CTG trace is categorised as suspicious and there are additional intrapartum risk factors such as slow progress, sepsis or meconium: • perform a full risk assessment, including a full set of maternal observations, taking into account the whole clinical picture, and document the findings • consider possible underlying causes, and undertake conservative measures as indicated (see the section on underlying causes and conservative measures) • obtain an urgent review by an obstetrician or a senior midwife • consider: － fetal scalp stimulation (see the section on fetal scalp stimulation), or － expediting birth. »
- `NICE-NG229-2026-1.6.1` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 29, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If the CTG trace is suspicious with antenatal or intrapartum risk factors for fetal compromise, then consider digital fetal scalp stimulation. If this leads to an acceleration in fetal heart rate and a sustained improvement in the CTG trace, continue to monitor the fetal heart rate and clinical picture. »
- `NICE-NG229-2026-1.6.2` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 29, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Be aware that the absence of an acceleration in response to fetal scalp stimulation is a worrying sign that fetal compromise may be present, and that expedited birth may be necessary. »
- `NICE-NG229-2026-1.5.4` (NICE, Fetal monitoring in labour (NICE guideline NG229) (2026), p. 26, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If the CTG trace is categorised as normal: • continue CTG (unless it was started because of concerns arising from intermittent auscultation and there are no ongoing antenatal or intrapartum risk factors) and usual care • continue to perform a full risk assessment at least hourly and document the findings. »

**Notes d'interprétation :** Rythme de base et contractions chiffrés ; variabilité et décélérations saisies en catégorie NICE par le médecin ; au deuxième stade actif, une augmentation de 20 bpm ou plus compte comme rouge (1.4.37).

**Limites :** NICE NG229 (2026, surveillance fœtale pendant le travail) ; classification des enregistrements du travail seulement (pas des enregistrements anténatals) ; décision clinique d'ensemble ; aucune RPC française sur ce thème dans la base.

**Cas de test embarqués :** normal → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `contractions_per_10min`, `ctg_deceleration_category`, `ctg_variability_category`, `fhr_baseline_bpm`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 41. `OB-RCIU-URG-001` — PAG/RCIU avec symptomatologie vasculaire maternelle ou diastole ombilicale nulle/reverse flow : prise en charge en urgence ; orientation vers une maternité de type IIb ou III (CNGOF 2013)

Alerte · gravité **élevée** · priorité 80 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (croissance fœtale) · fichier `croissance_foetale.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - **au moins une** des conditions suivantes :
    - Estimation du poids fœtal : percentile (courbe ajustée) (`efw_percentile`) < 10 percentile
    - RCIU retenu par le médecin (`fgr_diagnosed`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Symptomatologie vasculaire maternelle (`maternal_vascular_symptoms`) = oui
  - Doppler ombilical (normal ; anormal à diastole positive ; diastole nulle ; reverse flow) (`umbilical_artery_doppler`) ∈ {diastole_nulle, reverse_flow}
  - Anomalie du Doppler veineux (`ductus_venosus_abnormal`) = oui
  - Estimation du poids fœtal (g) (`efw_g`) < 1500 g
  - Pathologie fœtale associée (`fetal_pathology_associated`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `efw_percentile` < 10 percentile — « au 10e percentile »
- `efw_g` < 1500 g — « de poids estimé < 1 500 g »
- `efw_g` < 1500 g — « de poids estimé < 1 500 g »

**Message affiché :**
> Prise en charge (et bilan) en urgence en cas de symptomatologie vasculaire maternelle ou de diastole ombilicale nulle ou de reverse flow ; orientation vers une maternité de type IIb ou III si poids estimé < 1 500 g, naissance prévisible avant 32-34 SA (diastole nulle ou reverse, anomalie du Doppler veineux) ou pathologie fœtale associée.
>
> *Branche (si **au moins une** des conditions suivantes :; Symptomatologie vasculaire maternelle (`maternal_vascular_symptoms`) = oui; Doppler ombilical (normal ; anormal à diastole positive ; diastole nulle ; reverse flow) (`umbilical_artery_doppler`) ∈ {diastole_nulle, reverse_flow})* : Symptomatologie vasculaire maternelle ou diastole ombilicale nulle/reverse flow : prise en charge en urgence.
>
> *Branche (si **au moins une** des conditions suivantes :; Anomalie du Doppler veineux (`ductus_venosus_abnormal`) = oui; Estimation du poids fœtal (g) (`efw_g`) < 1500 g; Pathologie fœtale associée (`fetal_pathology_associated`) = oui)* : Poids estimé < 1 500 g, anomalie du Doppler veineux ou pathologie fœtale associée : orientation vers une maternité de type IIb ou III.

**Sources citées :**
- `CNGOF-RCIU-2013-S057` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 11 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « – La prise en charge (et le cas échéant le bilan) doit être réalisée en urgence lorsqu’il existe une symptomatologie vasculaire maternelle et/ou une anomalie du Doppler ombilical à type de diastole nulle ou de reverse flow (accord professionnel). »
- `CNGOF-RCIU-2013-S091` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 17 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « – L’orientation vers une maternité de type IIb ou III doit être proposée en cas de poids estimé < 1 500 g, de naissance prévisible avant 32-34 SA (flux ombilical diastolique nul ou reverse, anomalie du Doppler veineux) ou d’une pathologie fœtale associée (accord professionnel). »
- `CNGOF-RCIU-2013-S001` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 5 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), définition) : « Définitions La terminologie suivante, à utiliser en anté comme en postnatal, est proposée : – Le petit poids pour l’âge gestationnel ou PAG (équivalent français de Small for Gestational Age ou SGA) est défini par un poids isolé (estimation pondérale in utero ou poids de naissance) infér ieur au 10e percentile, (accord professionnel). »

**Notes d'interprétation :** Alerte, pas une décision d'extraction. 1 500 g exclu (« < 1 500 g »). « Symptomatologie vasculaire maternelle » : appréciation du médecin (les règles HTA et prééclampsie restent indépendantes). Déclenchement par le Doppler ou un RCIU retenu : une PA ou un poids estimé seuls ne déclenchent pas l'alerte.

**Limites :** CNGOF 2013, RPC « Le retard de croissance intra-utérin » (source française la plus récente de la base ; FIGO 2021 inaccessible) ; décision du médecin et de l'équipe. Aucune molécule nouvelle ni dose proposée par le moteur.

**Cas de test embarqués :** reverse flow → remplie ; Doppler normal, 2 000 g → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `ductus_venosus_abnormal`, `efw_g`, `efw_percentile`, `fetal_pathology_associated`, `fgr_diagnosed`, `maternal_vascular_symptoms`, `umbilical_artery_doppler`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 42. `OB-SYPH-ECHO-001` — Syphilis pendant la grossesse avec signes échographiques de syphilis fœtale ou placentaire : avis obstétrical spécialisé (CDC 2021)

Alerte · gravité **élevée** · priorité 75 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (syphilis) · fichier `infections.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Sérologie syphilitique réactive pendant la grossesse actuelle (test tréponémique et/ou non tréponémique) (`syphilis_serology_positive`) = oui
  - Signes échographiques de syphilis fœtale ou placentaire (hépatomégalie, ascite, anasarque, anémie fœtale, placenta épaissi) (`fetal_syphilis_us_signs`) = oui

**Message affiché :**
> Signes échographiques de syphilis fœtale ou placentaire : risque plus élevé d'échec du traitement fœtal ; prise en charge avec des spécialistes obstétricaux ; une deuxième injection de benzathine pénicilline G peut être bénéfique.

**Sources citées :**
- `CDC-STI-2021-K098` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Syphilis During Pregnancy > Other Management Considerations. The following recommendations should be considered for pregnant women with syphilis infection: - Certain evidence indicates that additional therapy is beneficial for pregnant women to prevent congenital syphilis. For women who have primary, secondary, or early latent syphilis, a second dose of benzathine penicillin G 2.4 million units IM can be administered 1 week after the initial dose. - When syphilis is diagnosed during the second half of pregnancy, management should include a sonographic fetal evaluation for congenital syphilis. However, this evaluatio […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-SYPH-GR-PRECOCE-2-001` (validated) : « For women who have primary, secondary, or early latent syphilis, a second dose of benzathine penicillin G 2.4 million units IM can be administered 1 week after the initial dose. » (CDC-STI-2021-K098)

**Notes d'interprétation :** Le traitement ne doit pas être retardé par l'échographie (même source).

**Limites :** OMS 2016 (traitement de la syphilis), CDC 2021 (IST) et HAS 2016 (suivi de grossesse) ; décision du médecin. Posologies : seulement celles que la source imprime, citées mot pour mot, jamais calculées par le moteur.

**Cas de test embarqués :** signes échographiques → remplie ; échographie normale → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `fetal_syphilis_us_signs`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 43. `ON-AJA-001` — Masse ovarienne suspecte chez l'adolescente ou la jeune adulte : centre spécialisé, échographie et IRM, marqueurs, pas de ponction, éviter la rupture, ovariectomie plutôt que kystectomie, chirurgie conservatrice de la fertilité, conseil en oncofertilité (ESGO-SIOPE)

Alerte · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (tumeurs ovariennes rares) · fichier `tumeurs_ovariennes_aja.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Masse ovarienne suspecte (tumeur non épithéliale possible) chez une adolescente ou une jeune adulte (`aya_ovarian_mass_suspicious`) = oui

**Message affiché :**
> Tumeur ovarienne non épithéliale possible chez l'adolescente ou la jeune adulte : orientation vers un centre spécialisé pluridisciplinaire ; échographie abdominale et pelvienne, IRM abdomino-pelvienne, marqueurs tumoraux et calcémie ; pas de TEP-TDM ; pas de ponction d'un contingent kystique ; voie d'abord choisie pour éviter la rupture (laparotomie si malignité probable), ovariectomie plutôt que kystectomie ; cytologie péritonéale et stadification ; chirurgie conservatrice (utérus et au moins une partie d'une annexe) en première intention ; pas de curage systématique ni de réintervention de stadification ; relecture anatomopathologique experte ; conseil en oncofertilité et soutien psycho-oncologique ; conseil génétique selon le type tumoral.
>
> *Branche (si **toutes** les conditions suivantes :; Tumeur ovarienne bilatérale (`ovarian_tumour_bilateral`) renseigné(e); Tumeur ovarienne bilatérale (`ovarian_tumour_bilateral`) = oui)* : Tumeurs bilatérales : annexectomie bilatérale fortement déconseillée, préserver au moins une partie d'un ovaire ; analyse génétique des anomalies des chromosomes sexuels avec conseil génétique.

**Sources citées :**
- `ESGO-SIOPE-AYA-POCKET-R001` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « Due to the rarity of the various non-epithelial ovarian tumours covered in these guidelines, the patients should be referred to a specialized centre, with a multidisciplinary setting, including adult and paediatric expertises. »
- `ESGO-SIOPE-AYA-POCKET-R004` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Grade D (ESGO/SIOPE, SIGN), recommandation) : « In patients with suspected ovarian tumours, the preoperative diagnostic work-up should include, in addition to abdominal and pelvic ultrasound (US), an abdomino-pelvic magnetic resonance imaging (MRI) with thoracic computed tomography (CT) scan, and the serum tumour markers alpha-fetoprotein (AFP), β-human chorionic gonadotropin (β-HCG), inhibin B, anti-Mullerian hormone (AMH) and lactate dehydrogenase (LDH). »
- `ESGO-SIOPE-AYA-POCKET-R005` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « A serum calcium level should also be measured. »
- `ESGO-SIOPE-AYA-POCKET-R008` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « There is no indication for positron emission tomography-computed tomography (PET-CT) because of low negative predictive value. »
- `ESGO-SIOPE-AYA-POCKET-R009` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « In the case of a cystic component within the suspicious tumour mass, diagnostic puncture is to be avoided. »
- `ESGO-SIOPE-AYA-POCKET-R010` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « The surgical approach should be carefully selected on the basis of initial imaging to avoid intraoperative rupture of the tumour. Oophorectomy should be preferred to cystectomy/tumorectomy. Biopsies of the tumour are contraindicated, except in patients with extraovarian spread. »
- `ESGO-SIOPE-AYA-POCKET-R011` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 8 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « Median laparotomy is the preferred option in suspected malignant tumours. A minimally invasive approach is an acceptable option only if: • The surgeon is trained in laparoscopic oncologic surgery • The removal of the tumour can be performed without rupture • No morcellation of the specimen occurs during the removal • Full exploration of the peritoneal cavity can be done »
- `ESGO-SIOPE-AYA-POCKET-R041` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 13 (PDF), Grade C (ESGO/SIOPE, SIGN), recommandation) : « If a tumour is considered likely to be malignant (secreting, imaging of tissular or mixed or important extraovarian spread), a laparotomic approach is appropriate for removal of the tumour for staging and to minimize the risk of intraperitoneal spillage. »
- `ESGO-SIOPE-AYA-POCKET-R012` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 9 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « Before manipulating the tumour, peritoneal fluid should be sent for cytological examination. If there is no fluid in the abdominal cavity, peritoneal washing should be performed. »
- `ESGO-SIOPE-AYA-POCKET-R013` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 9 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « Staging of tumours also includes examination of the peritoneal surfaces, biopsy of diaphragmatic peritoneum, paracolic gutters, pelvic peritoneum, examination and palpation of pelvic and para-aortic lymph nodes, excision of enlarged lymph nodes, inspection, palpation and large biopsy of the omentum if normal, removal of adherent or abnormal omentum and inspection of the contralateral ovary with biopsy of abnormal appearing areas. »
- `ESGO-SIOPE-AYA-POCKET-R014` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 9 (PDF), Grade D (ESGO/SIOPE, SIGN), recommandation) : « Fertility sparing surgery (FSS) (saving the uterus and at least a part of one adnexa) is the first surgical option when awaiting the definitive pathological results. »
- `ESGO-SIOPE-AYA-POCKET-R044` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 13 (PDF), Grade C (ESGO/SIOPE, SIGN), recommandation) : « Nodal removal should be done only where there is evidence of nodal abnormalities during surgical exploration, MRI, or CT scan (lymphadenopathy). »
- `ESGO-SIOPE-AYA-POCKET-R043` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 13 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « If the diagnosis is made postoperatively, reoperation for comprehensive surgical staging with lymphadenectomy is to be avoided. »
- `ESGO-SIOPE-AYA-POCKET-R022` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 10 (PDF), Grade D (ESGO/SIOPE, SIGN), recommandation) : « Confirmation of diagnosis by an experienced specialist gynaecological or paediatric pathologist is strongly advised given the rarity of these neoplasms and the significant risk of misdiagnosis. Exchange of specimens between the experts is strongly encouraged. »
- `ESGO-SIOPE-AYA-POCKET-R017` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 9 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « Oncofertility counseling has to be offered to all AYA patients before therapy. »
- `ESGO-SIOPE-AYA-POCKET-R018` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 9 (PDF), Grade D (ESGO/SIOPE, SIGN), recommandation) : « Psycho-oncological support tailored to the specific needs of AYA patients should be offered to all patients and their relatives at each step of the initial treatment and follow-up. »
- `ESGO-SIOPE-AYA-POCKET-R024` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 10 (PDF), Grade D (ESGO/SIOPE, SIGN), recommandation) : « With certain tumour types, a familial tumour syndrome should be considered and genetic counseling including psychological consultation service and germline mutation analysis are advised. In particular, these should be undertaken in case of bilateral GCT, unilateral GCT with streak gonad or pubertal retardation, Sertoli-Leydig cell tumour (SLCT), and SCCOHT. »
- `ESGO-SIOPE-AYA-POCKET-R033` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 12 (PDF), Grade C (ESGO/SIOPE, SIGN), recommandation) : « In the case of bilateral tumours, bilateral salpingo-oophorectomy (BSO) is strongly discouraged and the preservation of at least a part of one ovary should be promoted. »
- `ESGO-SIOPE-AYA-POCKET-R037` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 12 (PDF), Grade C (ESGO/SIOPE, SIGN), recommandation) : « In the case of macroscopic bilateral ovarian disease (mainly dysgerminoma), preservation of at least a healthy part of one ovary (unilateral salpingo-oophorectomy and contralateral partial oophorectomy) and the uterus should be encouraged unless genetic analysis reveals dysgenetic gonads. For dysgenetic gonads, removal of the remaining ovary is encouraged. »
- `ESGO-SIOPE-AYA-POCKET-R038` (ESGO, ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (), p. 12 (PDF), Point de bonne pratique ✓ (ESGO/SIOPE, SIGN), recommandation) : « In case of bilateral tumours, genetic analysis for sex chromosomal aberrations should be done in combination with genetic counselling and psychological support. Because of the risk of gonadoblastoma and dysgerminoma, in case of dysgenetic gonad, BSO could be performed. »

**Notes d'interprétation :** Suspicion saisie par le médecin.

**Limites :** ESGO-SIOPE (tumeurs ovariennes rares de l'adolescente et de la jeune adulte, version de poche) ; aucune dose de chimiothérapie.

**Cas de test embarqués :** bilatérale → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `aya_ovarian_mass_suspicious`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 44. `ON-COL-001` — Cancer du col de l'utérus : traitement dans les 3 mois ; TEP-TDM à partir du stade IB1 ; IA, hystérectomie simple ; IB1 à bas risque, hystérectomie simple ; IB1 non à bas risque et IB2, chirurgie élargie aux paramètres par laparotomie ; IB3 à IVA, radio-chimiothérapie et curiethérapie (CNGOF 2025)

Alerte · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (cancer du col) · fichier `cancer_col.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) renseigné(e)

**Message affiché :**
> Cancer du col : traitement débuté dans les 3 mois suivant le diagnostic histologique ; IRM lombo-pelvienne avec diffusion pour la stadification ; examen clinique en consultation ; décision en RCP ; hystérectomie élargie par laparotomie (pas de voie mini-invasive) ; conservation ovarienne en cas de chirurgie exclusive ; ganglion sentinelle avec curage pelvien (sentinelle seul possible pour les équipes entraînées) ; extemporané ganglionnaire positif : pas d'hystérectomie.
>
> *Branche (si Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IA1, IA2})* : IA1-IA2 : pas de TEP-TDM ; conisation diagnostique (IA2) ; si hystérectomie, hystérectomie simple extra-fasciale, pas élargie aux paramètres ; emboles : risque ganglionnaire et paramétrial accru.
>
> *Branche (si **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB1}; **toutes** les conditions suivantes :; Cancer du col IB1 à bas risque (type histologique classique et invasion < 10 mm ou < 50 % du stroma) (`cervical_cancer_low_risk_ib1`) renseigné(e); Cancer du col IB1 à bas risque (type histologique classique et invasion < 10 mm ou < 50 % du stroma) (`cervical_cancer_low_risk_ib1`) = oui)* : IB1 à bas risque : TEP-TDM ; conisation diagnostique ; hystérectomie simple extra-fasciale, pas élargie aux paramètres.
>
> *Branche (si **au moins une** des conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB2}; **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB1}; Cancer du col IB1 à bas risque (type histologique classique et invasion < 10 mm ou < 50 % du stroma) (`cervical_cancer_low_risk_ib1`) = non)* : IB1 non à bas risque ou IB2 : TEP-TDM ; chirurgie élargie aux paramètres si chirurgie seule ; pas de chirurgie d'emblée si une irradiation est prévisible ; pas de curage lombo-aortique si TEP négative (IB2).
>
> *Branche (si Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB3, IIA1, IIA2, IIB})* : IB3 à IIB : TEP-TDM ; pas d'hystérectomie (y compris après chimiothérapie néoadjuvante) ; radio-chimiothérapie complétée par une curiethérapie guidée par l'image ; pas de curage lombo-aortique si TEP négative ; pas de chirurgie de clôture.
>
> *Branche (si Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IIIA, IIIB, IIIC1, IIIC2, IVA})* : IIIA à IVA : TEP-TDM ; radio-chimiothérapie concomitante avec curiethérapie, associée au pembrolizumab (IIIA, IIIB, IIIC si T3, IVA) ; IIIC1 : curage lombo-aortique s'il modifie le traitement, pas de lymphadénectomie pelvienne ; IIIC2 isolé : pas de curage lombo-aortique.
>
> *Branche (si Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IVB})* : IVB : maladie métastatique, prise en charge en RCP (hors du champ des énoncés encodés).

**Sources citées :**
- `CNGOF-COL-2025-PICO006-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve très basse (GRADE), recommandation) : « Chez une femme ayant un primo-diagnostic histologique de cancer du col de l’utérus, il est recommandé d’initier le traitement dans les 3 mois maximum après le diagnostic histologique, quel que soit le stade FIGO au diagnostic et/ou le traitement curatif envisagé. »
- `CNGOF-COL-2025-PICO005-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus il est recommandé de réaliser une IRM lombo-pelvienne de stadification initiale avec séquences de diffusion plutôt qu’une IRM lombo-pelvienne simple. »
- `CNGOF-COL-2025-PICO002-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve très basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus, il est recommandé de faire un examen clinique en consultation afin d’évaluer une potentielle atteinte vaginale (notamment en cas de doute sur une atteinte vaginale à l’IRM) en complément de l’IRM lombo-pelvienne. »
- `CNGOF-COL-2025-PICO051-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez les patientes ayant un cancer du col de l’utérus pour lesquelles une hystérectomie élargie est indiquée, il est recommandé de réaliser ce geste par laparotomie afin d’améliorer la survie. »
- `CNGOF-COL-2025-PICO053-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus pour laquelle une hystérectomie est indiquée, il est recommandé de ne pas réaliser une voie mini-invasive (robot-assistée ou cœlioscopie conventionnelle) par rapport à une laparotomie afin d’en améliorer la survie. »
- `CNGOF-COL-2025-PICO048-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus bénéficiant d’un traitement chirurgical exclusif par hystérectomie, il est recommandé de réaliser une conservation ovarienne plutôt qu’une ovariectomie pour les patientes présentant un cancer épidermoïde et les patientes présentant un adénocarcinome afin d’en améliorer la survie. »
- `CNGOF-COL-2025-PICO042-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez les femmes ayant un cancer du col de l’utérus pour lesquelles la réalisation d’une stadification ganglionnaire pelvienne est indiquée, il est recommandé de réaliser un ganglion sentinelle en plus du curage pelvien afin de bénéficier d’une ultra stadification. La réalisation d’un ganglion sentinelle seul peut être réalisé en option par les équipes entraînées. »
- `CNGOF-COL-2025-PICO041-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez les femmes ayant un cancer du col de l’utérus de stade précoce pour lesquelles un traitement chirurgical est indiqué et ayant une analyse extemporanée positive d’au moins un des ganglions pelviens prélevés, il est recommandé de ne pas réaliser d’hystérectomie. »
- `CNGOF-COL-2025-PICO007-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IA1 à IA2, il est recommandé de ne pas réaliser une TEP-TDM au 18FDG. »
- `CNGOF-COL-2025-PICO011-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IA2-IB1, il est recommandé de réaliser une conisation diagnostique pour mieux définir le stade FIGO et le statut des emboles. »
- `CNGOF-COL-2025-PICO045-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IA1 à IA2, lorsqu’une hystérectomie est indiquée, il est recommandé de ne pas réaliser une hystérectomie élargie aux paramètres mais une hystérectomie simple extra-fasciale. »
- `CNGOF-COL-2025-PICO015-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Pas de recommandation (données de la littérature insuffisantes), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IA1 à IA2, la présence d’emboles augmente le risque d’atteinte ganglionnaire. »
- `CNGOF-COL-2025-PICO008-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB1, il est recommandé de réaliser une TEP-TDM au 18FDG dans le cadre du bilan initial. »
- `CNGOF-COL-2025-PICO012-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IA2 à IB1, il est recommandé de réaliser une conisation diagnostique initiale pour améliorer la survie sans récidive. »
- `CNGOF-COL-2025-PICO046-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB1 à bas risque (type histologique classique et invasion de moins de 10 mm de profondeur ou avec une atteinte de moins de 50 % du stroma cervical), il est recommandé de ne pas élargir la chirurgie d’exérèse tumorale aux paramètres mais une hystérectomie simple extra-fasciale. »
- `CNGOF-COL-2025-PICO009-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB2 à IIB, il est recommandé de réaliser une TEP-TDM au 18FDG dans le cadre du bilan initial. »
- `CNGOF-COL-2025-PICO046-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB1 non à bas risque (type histologique non classique et invasion de plus de 10 mm de profondeur ou avec une atteinte de plus de 50 % du stroma cervical), il est recommandé de réaliser la chirurgie d’exérèse tumorale élargie aux paramètres. »
- `CNGOF-COL-2025-PICO047-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB2 pour laquelle une chirurgie seule est indiquée, il est recommandé de réaliser une chirurgie d’exérèse tumorale élargie aux paramètres. »
- `CNGOF-COL-2025-PICO062-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB1 à IB2, il est recommandé de ne pas réaliser de chirurgie d’emblée lorsque les éléments anatomopathologiques et/ou radiologiques suggèrent qu’une irradiation sera indiquée, pour ne pas additionner les morbidités de la chirurgie et de la radiothérapie. »
- `CNGOF-COL-2025-PICO034-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de stade IB2 à IIB à l’issue du bilan initial complet d’imagerie avec TEP-TDM, il est recommandé de ne pas réaliser un curage ganglionnaire lombo-aortique de stadification en cas de TEP-TDM négative. »
- `CNGOF-COL-2025-PICO062-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IB3, il est recommandé de ne pas réaliser d’hystérectomie et d’indiquer en première intention une radio-chimiothérapie complétée par une curiethérapie guidée par imagerie. »
- `CNGOF-COL-2025-PICO063-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une patiente ayant un cancer du col utérin de stade IIA1, en présence de facteurs radiologiques ou histopronostiques suggérant qu’une radiothérapie postopératoire sera indiquée, il est recommandé de ne pas réaliser d’hystérectomie et d’indiquer plutôt en première intention une radio-chimiothérapie complétée d’une curiethérapie guidée par imagerie. »
- `CNGOF-COL-2025-PICO063-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez une patiente ayant un cancer du col utérin de stade IIA2, il est recommandé de ne pas réaliser d’hystérectomie et d’indiquer une radio-chimiothérapie complétée d’une curiethérapie guidée par imagerie. »
- `CNGOF-COL-2025-PICO064-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez les patientes prises en charge pour un cancer du col utérin de stade IIB, il est recommandé de ne pas réaliser d’hystérectomie, même précédée d’une chimiothérapie néoadjuvante. »
- `CNGOF-COL-2025-PICO064-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve élevée (GRADE), recommandation) : « Chez les patientes présentant un cancer du col utérin de stade IIB, il est recommandé de réaliser une radio-chimiothérapie complétée d’une curiethérapie utérovaginale guidée par imagerie. »
- `CNGOF-COL-2025-PICO068-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve très basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus ayant bénéficié d’une radio-chimiothérapie concomitante et curiethérapie, il est recommandé de ne pas réaliser une chirurgie de clôture, celle-ci augmentant significativement la morbidité. »
- `CNGOF-COL-2025-PICO010-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation forte (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IIIA à IVA, il est recommandé de réaliser une TEP-TDM au 18FDG dans le cadre du bilan initial. »
- `CNGOF-COL-2025-PICO066-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 7 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade FIGO 2018 IIIA, IIIB, IIIC (si stade T3 de la TNM) et IVA pour laquelle une radiochimiothérapie concomitante est indiquée, il est recommandé d’administrer une immunothérapie par PEMBROLIZUMAB en complément de la radiochimiothérapie concomitante afin d’en améliorer le pronostic. »
- `CNGOF-COL-2025-PICO023-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 5 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve modérée (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus dont la TEP-TDM met en évidence une atteinte ganglionnaire pelvienne (IIIC1), il est recommandé de réaliser un curage ganglionnaire lombo-aortique si celui-ci modifie les modalités du traitement. »
- `CNGOF-COL-2025-PICO033-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IIIC1 dont la TEP-TDM met en évidence une atteinte ganglionnaire pelvienne isolée, il est recommandé de ne pas réaliser de lymphadénectomie pelvienne en complément de la stadification ganglionnaire chirurgicale lombo-aortique. »
- `CNGOF-COL-2025-PICO035-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 6 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de l’utérus de stade IIIC2 dont la TEP-TDM met en évidence une fixation ganglionnaire suspecte isolée en lombo-aortique, il n’est pas recommandé de réaliser un curage lombo-aortique de stadification. »

**Notes d'interprétation :** Stade et facteurs de risque saisis par le médecin.

**Limites :** RPC CNGOF/FRANCOGYN 2025 (cancer du col) ; décision en réunion de concertation pluridisciplinaire ; aucune dose (radio-chimiothérapie, immunothérapie).

**Cas de test embarqués :** IIB → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `cervical_cancer_figo_stage`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 45. `ON-SARC-001` — Suspicion de sarcome utérin (myome atypique) : IRM ou échographie experte, pas de morcellement, chirurgie ouverte, hystérectomie sans effraction utérine, centre de référence ; sarcome découvert après myomectomie : hystérectomie (ESGO 2024)

Alerte · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (sarcomes utérins) · fichier `sarcomes.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - **toutes** les conditions suivantes :
    - Myome d'aspect atypique (imagerie suspecte, croissance rapide) faisant suspecter un sarcome (`fibroid_suspicious_features`) renseigné(e)
    - Myome d'aspect atypique (imagerie suspecte, croissance rapide) faisant suspecter un sarcome (`fibroid_suspicious_features`) = oui
  - **toutes** les conditions suivantes :
    - Sarcome utérin découvert de façon inattendue après myomectomie ou morcellement (`unexpected_uterine_sarcoma`) renseigné(e)
    - Sarcome utérin découvert de façon inattendue après myomectomie ou morcellement (`unexpected_uterine_sarcoma`) = oui

**Message affiché :**
> Sarcome utérin : prise en charge centralisée en centre de référence, décision pluridisciplinaire, relecture anatomopathologique experte ; morcellement toujours évité en cas de suspicion ; voie ouverte préférée, mini-invasive seulement si l'intégrité de l'utérus est assurée ; exérèse de l'utérus intact ; annexectomie après la ménopause ; pas de curage systématique ; scanner thoraco-abdomino-pelvien pour le bilan d'extension.
>
> *Branche (si **toutes** les conditions suivantes :; Sarcome utérin découvert de façon inattendue après myomectomie ou morcellement (`unexpected_uterine_sarcoma`) renseigné(e); Sarcome utérin découvert de façon inattendue après myomectomie ou morcellement (`unexpected_uterine_sarcoma`) = oui)* : Sarcome découvert après myomectomie ou morcellement : hystérectomie ; résection complète si maladie résiduelle ou extra-utérine résécable ; orientation en centre de référence.
>
> *Branche (si **toutes** les conditions suivantes :; Myome d'aspect atypique (imagerie suspecte, croissance rapide) faisant suspecter un sarcome (`fibroid_suspicious_features`) renseigné(e); Myome d'aspect atypique (imagerie suspecte, croissance rapide) faisant suspecter un sarcome (`fibroid_suspicious_features`) = oui)* : Myome d'aspect atypique : IRM (de préférence) ou échographie par un expert en centre spécialisé ; interprétation par un radiologue spécialisé ; biopsie guidée possible si l'hystérectomie n'est pas immédiatement réalisable.

**Sources citées :**
- `ESGO-SARC-2024-R001` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 3 (pages du PDF), grade A (A-E) ; niveau de preuve IV (I-V), recommandation) : « Centralizationn of care in specialized centers and referral network is encouraged (IV, A). »
- `ESGO-SARC-2024-R002` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 3 (pages du PDF), grade A (A-E) ; niveau de preuve IV (I-V), recommandation) : « Treatment planning should be multidisciplinary (within a tumor board, composed according to local guidelines) and supported by all available evidence including an understanding and appreciation of prognostic and predictive factors, potential adverse effects of treatments, and quality of life (IV, A). »
- `ESGO-SARC-2024-R007` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 5 (pages du PDF), grade A (A-E) ; niveau de preuve IV (I-V), recommandation) : « Pathological diagnosis should be confirmed by a pathologist with expertise and experience in the diagnosis of gynecologic mesenchymal tumors, preferably at a sarcoma reference center (IV, A). »
- `ESGO-SARC-2024-R036` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), plusieurs mentions (niveau, grade) dans le texte, par élément ; plusieurs mentions dans le texte, recommandation) : « Morcellation should always be avoided in cases with preoperative suspicion of uterine sarcoma—for example, rapid growing mass or suspicious appearances on MRI (II, A). Patients undergoing morcellation for an apparently benign condition must be counseled on the low risk of unsuspected sarcoma even in an apparently benign lesion (V, A). »
- `ESGO-SARC-2024-R034` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), grade B (A-E) ; niveau de preuve IV (I-V), recommandation) : « An open approach should be the preferred route of surgery in most cases (IV, B). »
- `ESGO-SARC-2024-R035` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), grade C (A-E) ; niveau de preuve IV (I-V), recommandation) : « Only in cases when integrity of the uterus can be assured, minimally invasive techniques may be considered (IV, C). »
- `ESGO-SARC-2024-R037` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), grade A (A-E) ; niveau de preuve III (I-V), recommandation) : « Complete removal of the intact uterus is the gold standard of surgical management (III, A). »
- `ESGO-SARC-2024-R038` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), grade A (A-E) ; niveau de preuve III (I-V), recommandation) : « Bilateral salpingooophorectomy is the standard of care in postmenopausal women (III, A). »
- `ESGO-SARC-2024-R040` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 10 (pages du PDF), grade D (A-E) ; niveau de preuve III (I-V), recommandation) : « Routine systematic lymphadenectomy should not be performed (III, D). »
- `ESGO-SARC-2024-R032` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 8 (pages du PDF), grade B (A-E) ; niveau de preuve IV (I-V), recommandation) : « Chest/abdomen/pelvis contrastenhanced CT scan or abdominal/pelvic MRI plus chest CT scan are recommended for evaluation of locoregional tumor extension and distant metastases (IV, B). »
- `ESGO-SARC-2024-R051` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 11 (pages du PDF), grade B (A-E) ; niveau de preuve IV (I-V), recommandation) : « In cases of unexpected diagnosis of sarcoma after myomectomy, a hysterectomy should be performed. If extra-uterine disease or residual disease is suspected and surgically resectable, complete resection is recommended along with the total hysterectomy (IV, B). »
- `ESGO-SARC-2024-R025` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 8 (pages du PDF), grade B (A-E) ; niveau de preuve V (I-V), recommandation) : « In cases with atypical uterine fibroid findings on baseline pelvic ultrasound scans, the patient should be referred to MRI or specialized ultrasound (V, B). »
- `ESGO-SARC-2024-R026` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 8 (pages du PDF), grade A (A-E) ; niveau de preuve V (I-V), recommandation) : « The interpretation should be performed by subspecialist radiologists evaluating specific MRI features (V, A). »
- `ESGO-SARC-2024-R028` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 8 (pages du PDF), grade B (A-E) ; niveau de preuve IV (I-V), recommandation) : « Preoperative pelvic MRI (preferably), or transvaginal/transabdominal ultrasound performed only by an expert sonographer at a highly specialized site to assess the mass and to determine if features associated with a higher likelihood of sarcoma are present, is recommended (IV, B). »
- `ESGO-SARC-2024-R029` (ESGO / EURACAN / GCIG, ESGO/EURACAN/GCIG guidelines for the management of patients with uterine sarcomas (2024), p. 8 (pages du PDF), grade B (A-E) ; niveau de preuve IV (I-V), recommandation) : « In patients with suspicious imaging features in whom hysterectomy is not immediately feasible, pre-operative imageguided biopsy is an option in a specialized cancer center by an experienced sonographer or interventional radiologist, while also making the patient aware that false negatives may exist with this pathway (IV, B). »

**Notes d'interprétation :** Suspicion saisie par le médecin.

**Limites :** ESGO/EURACAN/GCIG 2024 (sarcomes utérins) ; aucune dose de chimiothérapie.

**Cas de test embarqués :** atypique → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `fibroid_suspicious_features`, `unexpected_uterine_sarcoma`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 46. `PM-SHO-SEV-001` — SHO sévère : au moins un critère « severe » du tableau 3 RCOG GTG 5

Alerte · gravité **élevée** · priorité 85 · version 1.0.0 · signée le 2026-12-05 · domaine pma (syndrome d'hyperstimulation ovarienne) · fichier `urgences.json`

**S'applique si :**
- Stimulation ovarienne récente (contexte du SHO) (`ovarian_stimulation_recent`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Ascite clinique (± hydrothorax) (`clinical_ascites`) = oui
  - Diurèse des 24 h (`urine_output_ml_day`) < 300 mL/day
  - Diurèse horaire (`urine_output_ml_hour`) < 30 mL/hour
  - Hématocrite (fraction, L/L) (`haematocrit`) > 0.45 L/L
  - Natrémie (`sodium`) < 135 mmol/L
  - Osmolalité plasmatique (`osmolality`) < 282 mOsm/kg
  - Kaliémie (`potassium`) > 5 mmol/L
  - Albuminémie (`albumin`) < 35 g/L

**Seuils et ancrage mot pour mot dans la source :**
- `urine_output_ml_day` < 300 mL/day — « < 300 ml/day »
- `urine_output_ml_hour` < 30 mL/hour — « < 30 ml/hour »
- `haematocrit` > 0.45 L/L — « Haematocrit > 0.45 »
- `sodium` < 135 mmol/L — « sodium < 135 mmol/l »
- `osmolality` < 282 mOsm/kg — « osmolality < 282 mOsm/kg »
- `potassium` > 5 mmol/L — « potassium > 5 mmol/l »
- `albumin` < 35 g/L — « serum albumin < 35 g/l »

**Message affiché :**
> ALERTE : critère de SHO sévère de la source atteint (« any feature » suffit). Vérifier aussi les critères de SHO critique.

**Sources citées :**
- `RCOG-GTG5-2016-T3-SEVERE` (RCOG, The Management of Ovarian Hyperstimulation Syndrome (Green-top Guideline No. 5) (2016), p. 8 (table 3), Grade D (RCOG), critères) : « RCOG Green-top 5 (2016), Table 3, Severe OHSS: Clinical ascites (± hydrothorax); Oliguria (< 300 ml/day or < 30 ml/hour); Haematocrit > 0.45; Hyponatraemia (sodium < 135 mmol/l); Hypo-osmolality (osmolality < 282 mOsm/kg); Hyperkalaemia (potassium > 5 mmol/l); Hypoproteinaemia (serum albumin < 35 g/l); Ovarian size usually > 12 cm (a). Note (a): Ovarian size may not correlate with severity of OHSS in cases of assisted reproduction because of the effect of follicular aspiration. Women demonstrating any feature of severe or critical OHSS should be classified in that category. »
- `RCOG-GTG5-2016-R9.2-MULTI` (RCOG, The Management of Ovarian Hyperstimulation Syndrome (Green-top Guideline No. 5) (2016), p. 2-5, Grade D (RCOG), prise en charge pluridisciplinaire si hémoconcentration et déshydratation persistantes) : « Multidisciplinary assistance should be sought for the care of women with critical OHSS and severe OHSS who have persistent haemoconcentration and dehydration. »

**Notes d'interprétation :** « any feature » : une seule caractéristique suffit ; seuils stricts (<, >) comme imprimés.

**Limites :** Source de 2016. La taille ovarienne (« usually > 12 cm ») n'est pas utilisée : la source précise qu'elle peut ne pas refléter la sévérité.

**Cas de test embarqués :** hyponatrémie 134 → remplie ; limite 135 non incluse, reste inconnu → indéterminée ; diurèse 25 mL/h → remplie ; bilan complet normal → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `albumin`, `clinical_ascites`, `haematocrit`, `osmolality`, `ovarian_stimulation_recent`, `potassium`, `sodium`, `urine_output_ml_day`, `urine_output_ml_hour`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 47. `OB-DG-AVERE-001` — Diabète pendant la grossesse : critères OMS 2006 repris par l'OMS 2013 (glycémie à jeun ≥ 7,0 mmol/l ou 2 h ≥ 11,1 mmol/l après 75 g)

Critère diagnostique · gravité **élevée** · priorité 70 · version 1.1.0 · signée le 2026-12-10 · domaine obstetrique (diabète gestationnel) · fichier `obstetrique.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Glycémie à jeun (hors HGPO) (`plasma_glucose_fasting`) ≥ 1.26 g/L ou ≥ 7.0 mmol/L ou ≥ 126 mg/dL (selon l'unité saisie)
  - HGPO 75 g : glycémie à jeun (`ogtt_75g_fasting`) ≥ 1.26 g/L ou ≥ 7.0 mmol/L ou ≥ 126 mg/dL (selon l'unité saisie)
  - HGPO 75 g : glycémie à 2 h (`ogtt_75g_2h`) ≥ 11.1 mmol/L ou ≥ 200 mg/dL (selon l'unité saisie)

**Seuils et ancrage mot pour mot dans la source :**
- `plasma_glucose_fasting` ≥ 1.26 g/L — « glycémie à jeun ≥ 1,26 g/l »
- `plasma_glucose_fasting` ≥ 7.0 mmol/L — « fasting plasma glucose ≥ 7.0 mmol/l »
- `plasma_glucose_fasting` ≥ 126 mg/dL — « (126 mg/ dl) »
- `ogtt_75g_fasting` ≥ 1.26 g/L — « glycémie à jeun ≥ 1,26 g/l »
- `ogtt_75g_fasting` ≥ 7.0 mmol/L — « fasting plasma glucose ≥ 7.0 mmol/l »
- `ogtt_75g_fasting` ≥ 126 mg/dL — « (126 mg/ dl) »
- `ogtt_75g_2h` ≥ 11.1 mmol/L — « 2-hplasma glucose ≥ 11.1 mmol/l »
- `ogtt_75g_2h` ≥ 200 mg/dL — « (200 mg/dl) following a 75g oral glucose load »

**Message affiché :**
> Critère de diabète pendant la grossesse de la source atteint (une valeur suffit) : à distinguer du diabète gestationnel. Ce n'est pas un diagnostic posé : décision du médecin.

**Sources citées :**
- `WHO-GDM-DIAG-2013-R2` (OMS (WHO), Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy (2013), p. 36 (pages du PDF), not evaluated (« Strength of recommendation ») ; not graded (« Quality of evidence »), seuils) : « Diabetes mellitus in pregnancy should be diagnosed by the 2006 WHO criteria for diabetes if one or more of the following criteria are met: • fasting plasma glucose ≥ 7.0 mmol/l (126 mg/ dl) • 2-hplasma glucose ≥ 11.1 mmol/l (200 mg/dl) following a 75g oral glucose load • random plasma glucose ≥ 11.1 mmol/l (200 mg/ dl) in the presence of diabetes symptoms. »
- `CNGOF-SFD-DG-2010-R08` (CNGOF / SFD, Recommandations pour la pratique clinique - Le diabète gestationnel (2010), p. 5-8, Accord professionnel, seuil de la glycémie à jeun en g/l (DT2 en début de grossesse, même valeur que 7 mmol/l)) : « En début de grossesse, il est admis de porter le diagnostic de DT2 sur une glycémie à jeun ≥ 1,26 g/l (7 mmol/l). »

**Notes d'interprétation :** Seuils comparés dans l'unité saisie, avec la valeur imprimée par une source pour cette unité, sans conversion : mmol/l et mg/dl (OMS 2013) ; g/l pour la glycémie à jeun (CNGOF/SFD 2010 : « glycémie à jeun ≥ 1,26 g/l (7 mmol/l) », énoncé formulé pour le début de grossesse, même valeur que le seuil OMS). Aucune source de la base n'imprime le seuil de 2 heures en g/l : une glycémie à 2 heures saisie en g/l laisse ce critère indéterminé (le critère de diabète gestationnel à 1,53 g/l reste évalué). Portage de la règle OBS-DG-002 du moteur TypeScript de l'application.

**Limites :** Le troisième critère de la source (glycémie au hasard ≥ 11,1 mmol/l avec symptômes de diabète) n'est pas évalué : pas de champ de glycémie au hasard ni de symptômes dans le dossier. Source de 2013 reprenant les critères OMS 2006.

**Cas de test embarqués :** à jeun 7,2 mmol/L → remplie ; 2 h à 200 mg/dL → remplie ; valeurs de diabète gestationnel seulement → non remplie ; glycémie à jeun 1,30 g/L (seuil CNGOF 1,26 g/l) → remplie ; hors grossesse → non applicable ; glycémie à jeun 1,20 g/L, autres valeurs inconnues → indéterminée ; glycémie à 2 heures en g/L : pas de seuil imprimé → indéterminée

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 48. `GY-CONTRA-MIGR-001` — Migraine sous œstroprogestatif : arrêt définitif si migraine nouvelle ou aggravée ; migraine menstruelle de l'intervalle libre : schéma continu ou œstrogènes percutanés (CNGOF 2018)

Recommandation · gravité **élevée** · priorité 58 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (contraception) · fichier `contraception.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Migraine apparue ou aggravée sous contraception œstroprogestative (`migraine_new_or_worse_on_coc`) = oui
  - Migraine menstruelle survenant pendant l'intervalle libre sous œstroprogestatif (`menstrual_migraine_pill_free`) = oui

**Message affiché :**
> Migraine et contraception œstroprogestative.
>
> *Branche (si Migraine apparue ou aggravée sous contraception œstroprogestative (`migraine_new_or_worse_on_coc`) = oui)* : Migraine apparue ou aggravée sous œstroprogestatif : arrêt définitif de la contraception œstroprogestative (grade C).
>
> *Branche (si Migraine menstruelle survenant pendant l'intervalle libre sous œstroprogestatif (`menstrual_migraine_pill_free`) = oui)* : Migraine menstruelle pendant l'intervalle libre : schéma d'administration continu (grade A) ou œstrogènes percutanés pendant l'intervalle libre (grade C).

**Sources citées :**
- `CNGOF-CONTRACEPTION-2018-S188` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 29 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « La survenue de migraines de novo, ou l’aggravation de la maladie migraineuse préexistante sous contraception œstroprogestative, doit faire interrompre définitivement la contraception œstroprogestative (grade C). »
- `CNGOF-CONTRACEPTION-2018-S189` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 29 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « En cas de migraines menstruelles survenant lors de l’intervalle libre sous contraception œstroprogestative, il est possible de proposer un schéma d’administration continu (grade A). »
- `CNGOF-CONTRACEPTION-2018-S190` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 29 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « L’administration d’œstrogènes percutanés assez fortement dosés (minimum 1,5 mg de gel/jour ou patchs dosés à 100 µg/24 h) pendant l’intervalle libre constitue une alternative à l’administration continue de la contraception œstroprogestative (grade C). »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-CONTRA-MIGR-001` (validated) : « L’administration d’œstrogènes percutanés assez fortement dosés (minimum 1,5 mg de gel/jour ou patchs dosés à 100 µg/24 h) pendant l’intervalle libre constitue une alternative à l’administration continue de la contraception œstroprogestative (grade C). » (CNGOF-CONTRACEPTION-2018-S190)

**Notes d'interprétation :** Les migraines avec aura relèvent aussi des critères OMS (score MEC).

**Limites :** CNGOF 2018 (recommandations pour la pratique clinique sur la contraception) ; décision partagée avec la femme ; les contre-indications relèvent des critères OMS (score MEC du moteur). Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** migraine nouvelle → remplie ; aucune → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `menstrual_migraine_pill_free`, `migraine_new_or_worse_on_coc`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 49. `GY-CU-001` — Contraception d'urgence jusqu'à 120 h : DIU au cuivre en première intention ; ulipristal ou lévonorgestrel dans les 72 h, ulipristal au-delà ; pas d'ulipristal sous contraception hormonale ; IMC > 30 : DIU au cuivre ou ulipristal (CNGOF 2018)

Recommandation · gravité **élevée** · priorité 62 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (contraception) · fichier `contraception.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Rapports sexuels non protégés (`unprotected_sex`) = oui
  - Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) ≤ 120 hours

**Seuils et ancrage mot pour mot dans la source :**
- `hours_since_unprotected_sex` ≤ 120 hours — « dans les 5 jours (120 h) »
- `bmi` > 30 kg/m2 — « IMC > 30 »
- `hours_since_unprotected_sex` ≤ 72 hours — « dans les 72 premières heures »
- `hours_since_unprotected_sex` > 72 hours — « Au-delà de 72 h »

**Message affiché :**
> Contraception d'urgence : le DIU au cuivre est la méthode la plus efficace, utilisable en première intention jusqu'à 5 jours (120 h), avec une contraception prolongée ensuite ; la contraception d'urgence hormonale n'est pas efficace à 100 % et l'est d'autant plus qu'elle est prise tôt ; test de grossesse en cas de retard de règles.
>
> *Branche (si Contraception hormonale en cours (`hormonal_contraception_current`) = oui)* : Contraception hormonale au long cours : ne pas utiliser l'ulipristal (grade C) ; lévonorgestrel dans les 72 h ou DIU au cuivre jusqu'à 120 h.
>
> *Branche (si **toutes** les conditions suivantes :; IMC (`bmi`) renseigné(e); IMC (`bmi`) > 30 kg/m2)* : IMC > 30 : DIU au cuivre ou ulipristal plutôt que lévonorgestrel (grade A).
>
> *Branche (si Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) ≤ 72 hours)* : Dans les 72 h sans contraception au long cours : ulipristal ou lévonorgestrel (grade A), l'ulipristal pouvant être préféré (meilleure efficacité en période péri-ovulatoire) ; DIU au cuivre en première intention ; si IMC > 30 : DIU au cuivre ou ulipristal.
>
> *Branche (si Délai depuis le rapport sexuel non protégé ou l'échec de la contraception (heures) (`hours_since_unprotected_sex`) > 72 hours)* : Au-delà de 72 h : préférer l'ulipristal (grade A) ou le DIU au cuivre (jusqu'à 120 h).

**Sources citées :**
- `CNGOF-CONTRACEPTION-2018-S058` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP1 (niveau de preuve des données citées dans la phrase), recommandation) : « Le DIU au cuivre est le plus efficace des moyens de contraception d’urgence (NP1) [18, 19]. »
- `CNGOF-CONTRACEPTION-2018-S059` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP2 (niveau de preuve des données citées dans la phrase), recommandation) : « Le DIU au cuivre peut être utilisé en CU dans les 5 jours (120 h) après un rapport sexuel non protégé ou en cas de risque d’échec d’une méthode contraceptive (NP2). »
- `CNGOF-CONTRACEPTION-2018-S061` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « Le DIU au cuivre est utilisable en première intention (grade A) et son utilisation devrait être encouragée. »
- `CNGOF-CONTRACEPTION-2018-S043` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 12 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « Il est recommandé d’informer les patientes que la CU n’est pas efficace à 100 % (grade A). »
- `CNGOF-CONTRACEPTION-2018-S042` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 12 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP1 (niveau de preuve des données citées dans la phrase), recommandation) : « La CU hormonale n’est pas efficace à 100 % et son efficacité est d’autant plus grande que sa prise a été effectuée plus précocement après le rapport non protégé (NP1). »
- `CNGOF-CONTRACEPTION-2018-S044` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 12 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Un test de grossesse est recommandé en cas de retard de règles après prise d’une CU (AP). »
- `CNGOF-CONTRACEPTION-2018-S057` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Chez les femmes utilisant une contraception hormonale au long cours, il n’est pas recommandé d’utiliser l’UPA en CU (grade C). »
- `CNGOF-CONTRACEPTION-2018-S045` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 12 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP1 (niveau de preuve des données citées dans la phrase), recommandation) : « Le LNG est un progestatif qui doit être utilisé dans les 72 heures après un rapport sexuel non protégé ou en cas d’échec d’une méthode contraceptive (NP1) [16]. »
- `CNGOF-CONTRACEPTION-2018-S064` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « En contraception d’urgence et en cas d’IMC > 30, il est recommandé de prescrire plutôt un DIU au cuivre ou de l’UPA (grade A). »
- `CNGOF-CONTRACEPTION-2018-S063` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP1 (niveau de preuve des données citées dans la phrase), recommandation) : « Le risque d’échec de la CU chez les patientes obèses (IMC ≥ 30) est multiplié par 4,4 avec le LNG et par 2,6 avec l’UPA (NP1). »
- `CNGOF-CONTRACEPTION-2018-S053` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « En l’absence de contraception au long cours, dans les 72 premières heures après le rapport sans protection, l’UPA et le LNG peuvent être proposés (grade A). »
- `CNGOF-CONTRACEPTION-2018-S054` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « En raison de sa meilleure efficacité en période péri-ovulatoire, et cette période étant difficile à déterminer, la prescription d’UPA peut être recommandée (AP). »
- `CNGOF-CONTRACEPTION-2018-S055` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 13 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « Au-delà de 72 h, la préférence doit aller à l’UPA (grade A). »

**Notes d'interprétation :** Délai saisi en heures. La source ne donne pas les doses du lévonorgestrel ni de l'ulipristal : aucune posologie. Si l'IMC n'est pas connu, la branche IMC n'est pas évaluée (rappel dans le message).

**Limites :** CNGOF 2018 (recommandations pour la pratique clinique sur la contraception) ; décision partagée avec la femme ; les contre-indications relèvent des critères OMS (score MEC du moteur). Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** 48 h sans contraception → remplie ; 6 jours → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `hormonal_contraception_current`, `hours_since_unprotected_sex`, `unprotected_sex`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 50. `GY-DIU-COMPL-001` — DIU en place, complication : perforation suspectée (échographie et ASP, cœlioscopie si DIU abdominal) ; grossesse (éliminer une GEU, retirer le DIU si les fils sont accessibles) ; métrorragies persistantes (explorations) ; Actinomyces asymptomatique (rien) (CNGOF 2018)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (contraception) · fichier `contraception.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Dispositif intra-utérin en place (`iud_in_place`) = oui
  - Situation sous DIU (perforation suspectée ; grossesse ; métrorragies persistantes ou associées à des douleurs pelviennes ; organismes Actinomyces-like au frottis chez une femme asymptomatique) (`iud_complication`) renseigné(e)

**Message affiché :**
> Complication sous DIU : conduite selon la situation.
>
> *Branche (si Situation sous DIU (perforation suspectée ; grossesse ; métrorragies persistantes ou associées à des douleurs pelviennes ; organismes Actinomyces-like au frottis chez une femme asymptomatique) (`iud_complication`) ∈ {perforation_suspectee})* : Perforation suspectée : échographie pelvienne et cliché d'abdomen sans préparation pour localiser le DIU ; retrait par cœlioscopie s'il est en position abdominale.
>
> *Branche (si Situation sous DIU (perforation suspectée ; grossesse ; métrorragies persistantes ou associées à des douleurs pelviennes ; organismes Actinomyces-like au frottis chez une femme asymptomatique) (`iud_complication`) ∈ {grossesse})* : Grossesse sous DIU : éliminer d'abord une grossesse extra-utérine ; grossesse intra-utérine évolutive et désirée : retirer le DIU si les fils sont accessibles.
>
> *Branche (si Situation sous DIU (perforation suspectée ; grossesse ; métrorragies persistantes ou associées à des douleurs pelviennes ; organismes Actinomyces-like au frottis chez une femme asymptomatique) (`iud_complication`) ∈ {metrorragies_persistantes_ou_douleurs})* : Métrorragies persistantes ou associées à des douleurs pelviennes : explorations à la recherche d'une complication.
>
> *Branche (si Situation sous DIU (perforation suspectée ; grossesse ; métrorragies persistantes ou associées à des douleurs pelviennes ; organismes Actinomyces-like au frottis chez une femme asymptomatique) (`iud_complication`) ∈ {actinomyces_asymptomatique})* : Organismes Actinomyces-like chez une femme asymptomatique : ni exploration, ni retrait anticipé, ni antibiotique.

**Sources citées :**
- `CNGOF-CONTRACEPTION-2018-S096` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 15 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Quel que soit le type de DIU, les métrorragies persistantes ou associées à des douleurs pelviennes doivent motiver des explorations complémentaires à la recherche d’une complication (AP) [24]. »
- `CNGOF-CONTRACEPTION-2018-S089` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 15 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Devant toute suspicion de perforation, des examens complémentaires (échographie pelvienne et cliché d’abdomen sans préparation (ASP)) doivent être réalisés pour localiser le DIU (AP). »
- `CNGOF-CONTRACEPTION-2018-S090` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 15 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « L’abord laparoscopique est la voie à privilégier pour le retrait des DIU en situation abdominale (AP). »
- `CNGOF-CONTRACEPTION-2018-S098` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 15 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « Néanmoins, en cas de grossesse sur DIU, il convient en premier lieu d’éliminer une GEU (grade B). »
- `CNGOF-CONTRACEPTION-2018-S100` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 15, p. 16 (pages du PDF), Grade C (CNGOF, gradation HAS) ; NP3 (niveau de preuve des données citées dans la phrase), recommandation) : « En cas de grossesse intra-utérine évolutive et désirée, il y a plus de complications en présence d’un DIU (NP3) ; en cas de grossesse intra-utérine sur DIU, il est recommandé de retirer le DIU si les fils sont accessibles (grade C). »
- `CNGOF-CONTRACEPTION-2018-S103` (CNGOF, Contraception : recommandations pour la pratique clinique (texte court) (2018), p. 16 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « La présence d’organismes Actinomyces-like sur le frottis cervicoutérin chez une patiente asymptomatique ne doit pas motiver d’exploration complémentaire, de retrait anticipé ou de traitement antibiotique (grade B). »

**Notes d'interprétation :** Infection sur DIU : règle existante GY-IGH-DIU-001 (pas de retrait systématique).

**Limites :** CNGOF 2018 (recommandations pour la pratique clinique sur la contraception) ; décision partagée avec la femme ; les contre-indications relèvent des critères OMS (score MEC du moteur). Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** grossesse → remplie ; pas de DIU → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `iud_complication`, `iud_in_place`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 51. `GY-HYPER-001` — Hyperplasie de l'endomètre : sans atypie, DIU au lévonorgestrel en première intention (progestatifs continus sinon) au moins 6 mois et biopsies tous les 6 mois ; atypique, hystérectomie totale (traitement conservateur encadré si désir de grossesse) (RCOG 2016)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine gynecologie (endomètre) · fichier `hyperplasie_endometre.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Hyperplasie de l'endomètre (classification OMS 2014) (`endometrial_hyperplasia`) renseigné(e)

**Message affiché :**
> Hyperplasie de l'endomètre : classification OMS 2014 (sans atypie, atypique) ; diagnostic histologique ; facteurs de risque réversibles (obésité, THM) ; pas d'ablation de l'endomètre ; polype : exérèse complète et biopsie de l'endomètre ; THM : pas d'œstrogène seul si utérus, passage au progestatif continu ; tamoxifène : réévaluer avec l'oncologue.
>
> *Branche (si **toutes** les conditions suivantes :; Hyperplasie de l'endomètre (classification OMS 2014) (`endometrial_hyperplasia`) ∈ {atypique}; **toutes** les conditions suivantes :; Projet de grossesse (`wishes_to_conceive`) renseigné(e); Projet de grossesse (`wishes_to_conceive`) = oui)* : Atypique avec désir de grossesse : information sur le risque de cancer ; bilan excluant un cancer invasif ou ovarien, discussion pluridisciplinaire ; DIU au lévonorgestrel (progestatifs oraux sinon), biopsies tous les 3 mois jusqu'à deux négatives ; régression avant la conception, orientation en AMP ; hystérectomie une fois le projet terminé.
>
> *Branche (si Hyperplasie de l'endomètre (classification OMS 2014) (`endometrial_hyperplasia`) ∈ {atypique})* : Atypique : hystérectomie totale, de préférence par cœlioscopie ; annexectomie bilatérale après la ménopause, salpingectomie à envisager avant ; pas d'examen extemporané ni de curage systématique.
>
> *Branche (si Hyperplasie de l'endomètre (classification OMS 2014) (`endometrial_hyperplasia`) ∈ {sans_atypie})* : Sans atypie : risque de cancer < 5 % sur 20 ans, régression spontanée fréquente ; surveillance seule possible mais progestatifs plus efficaces ; DIU au lévonorgestrel en première intention, progestatifs continus sinon (pas cycliques), au moins 6 mois ; biopsies tous les 6 mois (deux négatives avant sortie, annuelles si IMC ≥ 35 ou progestatifs oraux) ; pas d'hystérectomie en première intention ; hystérectomie si progression, absence de régression à 12 mois, récidive ou saignements persistants.

**Sources citées :**
- `RCOG-GTG67-2016-R002` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 2, p. 7, Grade D (RCOG), recommandation) : « The revised 2014 World Health Organization (WHO) classification is recommended. This separates endometrial hyperplasia into two groups based upon the presence of cytological atypia: i.e. (i) hyperplasia without atypia and (ii) atypical hyperplasia. »
- `RCOG-GTG67-2016-R003` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 2, p. 8, Grade B (RCOG), recommandation) : « Diagnosis of endometrial hyperplasia requires histological examination of the endometrial tissue. Endometrial surveillance should include endometrial sampling by outpatient endometrial biopsy. »
- `RCOG-GTG67-2016-R009` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 2, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Reversible risk factors such as obesity and the use of HRT should be identified and addressed if possible. »
- `RCOG-GTG67-2016-R027` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 15, Grade D (RCOG), recommandation) : « Endometrial ablation is not recommended for the treatment of endometrial hyperplasia because complete and persistent endometrial destruction cannot be ensured and intrauterine adhesion formation may preclude future endometrial histological surveillance. »
- `RCOG-GTG67-2016-R053` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 6, p. 24, Grade D (RCOG), recommandation) : « Complete removal of the uterine polyp(s) is recommended and an endometrial biopsy should be obtained to sample the background endometrium. »
- `RCOG-GTG67-2016-R045` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 21, Grade A (RCOG), recommandation) : « Systemic estrogen-only HRT should not be used in women with a uterus. »
- `RCOG-GTG67-2016-R047` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 21, Grade B (RCOG), recommandation) : « Women with endometrial hyperplasia taking a sequential HRT preparation who wish to continue HRT should be advised to change to continuous progestogen intake using the LNG-IUS or a continuous combined HRT preparation. Subsequent management should be as described in the preceding sections of the guideline. »
- `RCOG-GTG67-2016-R052` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 6, p. 23, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « The need for tamoxifen should be reassessed and management should be according to the histological classification of endometrial hyperplasia and in conjunction with the woman’s oncologist. »
- `RCOG-GTG67-2016-R034` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 18, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women wishing to retain their fertility should be counselled about the risks of underlying malignancy and subsequent progression to endometrial cancer. »
- `RCOG-GTG67-2016-R035` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 18, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Pretreatment investigations should aim to rule out invasive endometrial cancer or co-existing ovarian cancer. »
- `RCOG-GTG67-2016-R036` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 18, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Histology, imaging and tumour marker results should be reviewed in a multidisciplinary meeting and a plan for management and ongoing endometrial surveillance formulated. »
- `RCOG-GTG67-2016-R037` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 18, Grade B (RCOG), recommandation) : « First-line treatment with the LNG-IUS should be recommended, with oral progestogens as a second-best alternative (see section 7.2). »
- `RCOG-GTG67-2016-R039` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 19, Grade D (RCOG), recommandation) : « Routine endometrial surveillance should include endometrial biopsy. Review schedules should be individualised and be responsive to changes in a woman’s clinical condition. Review intervals should be every 3 months until two consecutive negative biopsies are obtained. »
- `RCOG-GTG67-2016-R041` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 20, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Disease regression should be achieved on at least one endometrial sample before women attempt to conceive. »
- `RCOG-GTG67-2016-R042` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 20, Grade D (RCOG), recommandation) : « Women with endometrial hyperplasia who wish to conceive should be referred to a fertility specialist to discuss the options for attempting conception, further assessment and appropriate treatment. »
- `RCOG-GTG67-2016-R043` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 20, Grade C (RCOG), recommandation) : « Assisted reproduction may be considered as the live birth rate is higher and it may prevent relapse compared with women who attempt natural conception. »
- `RCOG-GTG67-2016-R038` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 5, p. 18, Grade B (RCOG), recommandation) : « Once fertility is no longer required, hysterectomy should be offered in view of the high risk of disease relapse. »
- `RCOG-GTG67-2016-R028` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 16, Grade B (RCOG), recommandation) : « Women with atypical hyperplasia should undergo a total hysterectomy because of the risk of underlying malignancy or progression to cancer. »
- `RCOG-GTG67-2016-R029` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 16, Grade B (RCOG), recommandation) : « A laparoscopic approach to total hysterectomy is preferable to an abdominal approach as it is associated with a shorter hospital stay, less postoperative pain and quicker recovery. »
- `RCOG-GTG67-2016-R031` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 16, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Postmenopausal women with atypical hyperplasia should be offered bilateral salpingo-oophorectomy together with the total hysterectomy. »
- `RCOG-GTG67-2016-R032` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 17, Grade D (RCOG), recommandation) : « For premenopausal women, the decision to remove the ovaries should be individualised; however, bilateral salpingectomy should be considered as this may reduce the risk of a future ovarian malignancy. »
- `RCOG-GTG67-2016-R030` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 4, p. 16, Grade C (RCOG), recommandation) : « There is no benefit from intraoperative frozen section analysis of the endometrium or routine lymph adenectomy. »
- `RCOG-GTG67-2016-R008` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 2, p. 10, Grade B (RCOG), recommandation) : « Women should be informed that the risk of endometrial hyperplasia without atypia progressing to endometrial cancer is less than 5% over 20 years and that the majority of cases of endometrial hyperplasia without atypia will regress spontaneously during follow-up. »
- `RCOG-GTG67-2016-R010` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 2, p. 10, Grade C (RCOG), recommandation) : « Observation alone with follow-up endometrial biopsies to ensure disease regression can be considered, especially when identifiable risk factors can be reversed. However, women should be informed that treatment with progestogens has a higher disease regression rate compared with observation alone. »
- `RCOG-GTG67-2016-R013` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 12, Grade A (RCOG), recommandation) : « The LNG-IUS should be the first-line medical treatment because compared with oral progestogens it has a higher disease regression rate with a more favourable bleeding profile and it is associated with fewer adverse effects. »
- `RCOG-GTG67-2016-R014` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 12, Grade B (RCOG), recommandation) : « Continuous progestogens should be used (medroxyprogesterone 10–20 mg/day or norethisterone 10–15 mg/day) for women who decline the LNG-IUS. »
- `RCOG-GTG67-2016-R015` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 12, Grade A (RCOG), recommandation) : « Cyclical progestogens should not be used because they are less effective in inducing regression of endometrial hyperplasia without atypia compared with continuous oral progestogens or the LNG-IUS. »
- `RCOG-GTG67-2016-R016` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 13, Grade B (RCOG), recommandation) : « Treatment with oral progestogens or the LNG-IUS should be for a minimum of 6 months in order to induce histological regression of endometrial hyperplasia without atypia. »
- `RCOG-GTG67-2016-R017` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 13, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « If adverse effects are tolerable and fertility is not desired, women should be encouraged to retain the LNG-IUS for up to 5 years as this reduces the risk of relapse, especially if it alleviates abnormal uterine bleeding symptoms. »
- `RCOG-GTG67-2016-R019` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 13, Grade D (RCOG), recommandation) : « Endometrial surveillance should be arranged at a minimum of 6-monthly intervals, although review schedules should be individualised and responsive to changes in a woman’s clinical condition. At least two consecutive 6-monthly negative biopsies should be obtained prior to discharge. »
- `RCOG-GTG67-2016-R021` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 13, Grade D (RCOG), recommandation) : « In women at higher risk of relapse, such as women with a BMI of 35 or greater or those treated with oral progestogens, 6-monthly endometrial biopsies are recommended. Once two consecutive negative endometrial biopsies have been obtained then long-term follow-up should be considered with annual endometrial biopsies. »
- `RCOG-GTG67-2016-R022` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 15, Grade C (RCOG), recommandation) : « Hysterectomy should not be considered as a first-line treatment for hyperplasia without atypia because progestogen therapy induces histological and symptomatic remission in the majority of women and avoids the morbidity associated with major surgery. »
- `RCOG-GTG67-2016-R023` (RCOG, Management of Endometrial Hyperplasia (Green-top Guideline No. 67, RCOG/BSGE) (2016), p. 3, p. 15, Grade C (RCOG), recommandation) : « Hysterectomy is indicated in women not wanting to preserve their fertility when (i) progression to atypical hyperplasia occurs during follow-up, or (ii) there is no histological regression of hyperplasia despite 12 months of treatment, or (iii) there is relapse of endometrial hyperplasia after completing progestogen treatment, or (iv) there is persistence of bleeding symptoms, or (v) the woman declines to undergo endometrial surveillance or comply with medical treatment. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-HYPER-PROG-001` (validated) : « Continuous progestogens should be used (medroxyprogesterone 10–20 mg/day or norethisterone 10–15 mg/day) for women who decline the LNG-IUS. » (RCOG-GTG67-2016-R014)

**Notes d'interprétation :** Type d'hyperplasie et désir de grossesse saisis par le médecin.

**Limites :** RCOG Green-top 67 (2016) ; aucune RPC française dans la base ; doses de progestatifs dans le registre.

**Cas de test embarqués :** atypique → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `endometrial_hyperplasia`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 52. `GY-IVG-CHIR-T2-001` — IVG chirurgicale à partir de 12 semaines : préparation du col ; aspiration avant 14 semaines, dilatation-évacuation à partir de 14 ; dilatateur osmotique et médicament à partir de 19 semaines (OMS 2022)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (avortement) · fichier `avortement.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Interruption volontaire de grossesse envisagée : méthode choisie (`abortion_method`) ∈ {chirurgicale}
  - Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 12 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` ≥ 12 weeks — « For surgical abortion at ≥ 12 weeks »
- `ga_weeks` < 14 weeks — « For surgical abortion at < 14 weeks »
- `ga_weeks` ≥ 14 weeks — « For surgical abortion at ≥ 14 weeks »
- `ga_weeks` < 19 weeks — « For surgical abortion at ≥ 19 weeks »
- `ga_weeks` ≥ 19 weeks — « For surgical abortion at ≥ 19 weeks »

**Message affiché :**
> IVG chirurgicale à partir de 12 semaines : préparation du col proposée ; bloc paracervical, éventuellement associé à une sédation consciente ; antibioprophylaxie pré- ou peropératoire quel que soit le risque infectieux ; antalgiques (AINS) proposés, pas d'anesthésie générale systématique ; contraception possible dès le geste (DIU compris, sauf avortement septique) ; pas de visite de contrôle systématique si l'évolution est simple.
>
> *Branche (si Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 14 weeks)* : 12 à 13 semaines : aspiration ; préparation du col par médicament seul (mifépristone et misoprostol de préférence) ou dilatateur osmotique et médicament (dilatateur posé au plus deux jours avant).
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 14 weeks; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 19 weeks)* : 14 à 18 semaines : dilatation et évacuation ; préparation du col par médicament seul ou dilatateur osmotique et médicament.
>
> *Branche (si Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 19 weeks)* : À partir de 19 semaines : dilatation et évacuation ; préparation du col par dilatateur osmotique et médicament (mifépristone, misoprostol ou les deux).

**Sources citées :**
- `WHO-ABORTION-CARE-2022-R18` (OMS (WHO), Abortion care guideline (2022), p. 30 (pages du PDF, tableau récapitulatif), Formulation(s) : faible / conditionnelle en faveur (« Suggest ») ; forte en faveur (« Recommend ») - convention du document, recommandation) : « Prior to surgical abortion at later gestational ages: a. For surgical abortion at ≥ 12 weeks: Suggest cervical priming prior to the procedure. b. F or surgical abortion between 12 and 19 weeks: Suggest cervical priming with medication alone (a combination of mifepristone plus misoprostol is preferred) or with an osmotic dilator plus medication (mifepristone, misoprostol, or a combination of both). c. For surgical abortion between 12 and 19 weeks, when using an osmotic dilator for cervical priming: Suggest that the period between osmotic dilator placement and the procedure should not extend beyond two days. d. For surgical abortion at ≥ 19 weeks: Recommend cervical priming with an osmotic dil […] »
- `WHO-ABORTION-CARE-2022-R11-14` (OMS (WHO), Abortion care guideline (2022), p. 29 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; forte contre (« Recommend against ») ; faible / conditionnelle en faveur (« Suggest ») - convention du document, recommandation) : « 11. For pain management for surgical abortion at any gestational age: a. Recommend that pain medication should be offered routinely (e.g. non-steroidal anti-inflammatory drugs [NSAIDS]) and that it should be provided to those who want it; and b. Recommend against the routine use of general anaesthesia. 12. (NEW) For pain management for surgical abortion at < 14 weeks: a. Recommend the use of a paracervical block; and b. Suggest that the option of combination pain management using conscious sedation plus paracervical block should be offered, where conscious sedation is available. 13. ( NEW) For pain management for cervical priming with osmotic dilators prior to surgical abortion at ≥ 14 weeks […] »
- `WHO-ABORTION-CARE-2022-R9` (OMS (WHO), Abortion care guideline (2022), p. 28 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; forte contre (« Recommend against ») - convention du document, recommandation) : « a. For surgical abortion, regardless of the individual’s risk of pelvic inflammatory infection: Recommend appropriate prophylactic antibiotics pre- or perioperatively. b. For medical abortion: Recommend against the use of prophylactic antibiotics. Remark: • Lack of antibiotics should not limit access to abortion services. »
- `WHO-ABORTION-CARE-2022-R42` (OMS (WHO), Abortion care guideline (2022), p. 34 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») - convention du document, recommandation) : « For individuals undergoing surgical abortion and wishing to use contraception: Recommend the option of initiating the contraception at the time of surgical abortion. Remark: • The quality of evidence based on randomized controlled trials was very low. »
- `WHO-ABORTION-CARE-2022-R41` (OMS (WHO), Abortion care guideline (2022), p. 34 (pages du PDF, tableau récapitulatif), Non déterminée par la formulation, recommandation) : « The following contraceptive methods may be started immediately (MEC Category 1 – no restrictions) after a surgical or medical abortion (first and second trimester, and also after a septic abortion): combined hormonal contraceptives (CHCs), progesterone-only contraceptives (POCs) and barrier methods (condoms, spermicide, diaphragm, cap – note: The diaphragm and cap are unsuitable until 6 weeks after second-trimester abortion). Intrauterine devices (IUDs) may be started immediately after a first-trimester surgical or medical abortion (MEC Category 1 – no restrictions) or after second-trimester abortion (MEC Category 2 – the advantages generally outweigh the risks), but should not be started im […] »
- `WHO-ABORTION-CARE-2022-R34` (OMS (WHO), Abortion care guideline (2022), p. 33 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») - convention du document, recommandation) : « Following uncomplicated surgical abortion or medical abortion: Recommend that there is no medical need for a routine follow-up visit. However, information should be provided about the availability of additional services if they are needed or desired. Remarks: • Women, girls and other pregnant persons must be adequately informed about symptoms of ongoing pregnancy (which may or may not indicate failure of the abortion) and other medical reasons to return for follow-up, such as prolonged heavy bleeding, no bleeding at all with medical management of abortion, pain not relieved by medication, or fever. • The quality of the evidence was low (observational studies and indirect evidence). »
- `WHO-ABORTION-CARE-2022-R23` (OMS (WHO), Abortion care guideline (2022), p. 31 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; forte contre (« Recommend against ») - convention du document, recommandation) : « For surgical abortion at < 14 weeks: a. Recommend vacuum aspiration. b. Recommend against the practice of dilatation and sharp curettage (D&C), including sharp curette checks (i.e. to “complete” the abortion) following vacuum aspiration. Remarks: • Observational studies indicate that vacuum aspiration is associated with fewer complications than D&C; however, randomized controlled trials were underpowered to detect a difference in complication rates. • No evidence supports the use of sharp curette checks following vacuum aspiration. • The quality of the evidence based on randomized controlled trials is low to moderate. »
- `WHO-ABORTION-CARE-2022-R25` (OMS (WHO), Abortion care guideline (2022), p. 31 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») - convention du document, recommandation) : « For surgical abortion at ≥ 14 weeks: Recommend dilatation and evacuation (D&E). Remark: • Vacuum aspiration can be used during a D&E (i.e. for the purpose of amniotomy or tissue removal at the end of the D&E). »

**Notes d'interprétation :** La source ne donne pas de dose pour la préparation du col après 12 semaines.

**Limites :** OMS 2022 (abortion care guideline) ; aucune recommandation française (HAS, CNGOF) sur l'IVG dans la base ; le cadre légal national (délais, procédure) s'applique et n'est pas évalué par le moteur. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 15 SA → remplie ; 10 SA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `abortion_method`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 53. `GY-IVG-MED-T2-001` — IVG médicamenteuse à partir de 12 semaines : mifépristone puis misoprostol répété toutes les 3 heures ; prudence en cas d'utérus cicatriciel ; antalgie renforcée (OMS 2022)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (avortement) · fichier `avortement.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Interruption volontaire de grossesse envisagée : méthode choisie (`abortion_method`) ∈ {medicamenteuse}
  - Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 12 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` ≥ 12 weeks — « For medical abortion at ≥ 12 weeks »

**Message affiché :**
> IVG médicamenteuse à partir de 12 semaines : par des médecins généralistes ou spécialistes, avec accès à une reprise chirurgicale ; association mifépristone puis misoprostol répété (plus efficace que le misoprostol seul), intervalle minimal de 24 heures ; antalgie systématique, avec des moyens supplémentaires (antiémétiques, péridurale si disponible) ; utérus cicatriciel : nombre maximal de doses de misoprostol décidé avec prudence (rupture utérine rare) ; au-delà de 24 semaines, dose de misoprostol réduite. antalgiques (AINS) proposés systématiquement ; pas d'antibioprophylaxie ; pas de visite de contrôle systématique si l'évolution est simple, mais information sur les signes qui doivent faire consulter (saignement abondant prolongé, absence de saignement, douleur non calmée, fièvre, signes de grossesse persistante) ; contraception hormonale possible dès la première prise, DIU posé quand le succès est confirmé.

**Sources citées :**
- `WHO-ABORTION-CARE-2022-R29` (OMS (WHO), Abortion care guideline (2022), p. 32 (pages du PDF, tableau récapitulatif), Formulation(s) : faible / conditionnelle en faveur (« Suggest ») - convention du document, recommandation) : « For medical abortion at ≥ 12 weeks: a. Suggest the use of 200 mg mifepristone administered orally, followed 1–2 days later by repeat doses of 400 μg misoprostol administered vaginally, sublingually or buccally every 3 hours.*^ǂ The minimum recommended interval between use of mifepristone and misoprostol is 24 hours. b. When using misoprostol alone: Suggest the use of repeat doses of 400 μg misoprostol administered vaginally, sublingually or buccally every 3 hours.*^ǂ Remarks: • The combination regimen (Recommendation 29a) is more effective than use of misoprostol alone. • Evidence suggests that the vaginal route is the most effective. Consideration for patient and provider preference suggest […] »
- `WHO-ABORTION-CARE-2022-R30` (OMS (WHO), Abortion care guideline (2022), p. 32 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; faible / conditionnelle en faveur (« Suggest ») - convention du document, recommandation) : « For medical abortion at ≥ 12 weeks: a. Recommend medical management by generalist medical practitioners and specialist medical practitioners. b. Suggest medical management by traditional and complementary medicine professionals, auxiliary nurses/ ANMs, nurses, midwives and associate/advanced associate clinicians. • Condition: In contexts where established and easy access to appropriate surgical backup and proper infrastructure is available to address incomplete abortion or other complications. »
- `WHO-ABORTION-CARE-2022-R15-16` (OMS (WHO), Abortion care guideline (2022), p. 29 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; faible / conditionnelle en faveur (« Suggest ») - convention du document, recommandation) : « 15. For medical abortion at any gestational age: Recommend that pain medication should be offered routinely (e.g. non-steroidal anti-inflammatory drugs [NSAIDs]) and that it should be provided for the individual to use if and when wanted. 16. ( NEW) For pain management for medical abortion at ≥ 12 weeks: Suggest consideration of additional methods to control pain or discomfort due to increased pain with increasing gestational age. Such methods include certain anti-emetics and epidural anaesthesia, where available. Remark: • For medical abortion at gestational ages < 14 weeks, if NSAIDS (e.g. ibuprofen) are not available or not an option, then acetaminophen can be considered for pain control. »
- `WHO-ABORTION-CARE-2022-R9` (OMS (WHO), Abortion care guideline (2022), p. 28 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») ; forte contre (« Recommend against ») - convention du document, recommandation) : « a. For surgical abortion, regardless of the individual’s risk of pelvic inflammatory infection: Recommend appropriate prophylactic antibiotics pre- or perioperatively. b. For medical abortion: Recommend against the use of prophylactic antibiotics. Remark: • Lack of antibiotics should not limit access to abortion services. »
- `WHO-ABORTION-CARE-2022-R34` (OMS (WHO), Abortion care guideline (2022), p. 33 (pages du PDF, tableau récapitulatif), Formulation(s) : forte en faveur (« Recommend ») - convention du document, recommandation) : « Following uncomplicated surgical abortion or medical abortion: Recommend that there is no medical need for a routine follow-up visit. However, information should be provided about the availability of additional services if they are needed or desired. Remarks: • Women, girls and other pregnant persons must be adequately informed about symptoms of ongoing pregnancy (which may or may not indicate failure of the abortion) and other medical reasons to return for follow-up, such as prolonged heavy bleeding, no bleeding at all with medical management of abortion, pain not relieved by medication, or fever. • The quality of the evidence was low (observational studies and indirect evidence). »
- `WHO-ABORTION-CARE-2022-R43` (OMS (WHO), Abortion care guideline (2022), p. 35 (pages du PDF, tableau récapitulatif), Formulation(s) : faible / conditionnelle en faveur (« Suggest ») - convention du document, recommandation) : « For individuals undergoing medical abortion with the combination mifepristone and misoprostol regimen or with misoprostol alone: a. For those who choose to use hormonal contraception (pills, patch, ring, implant or injections): Suggest that they be given the option of starting hormonal contraception immediately after the first pill of the medical abortion regimen. b. F or those who choose to have an IUD inserted: Suggest IUD placement at the time that success of the abortion procedure is determined. Remark (for Recommendations 43a and b): • This recommendation applies to the combination mifepristone plus misoprostol regimen and the use of misoprostol alone. The letrozole plus misoprostol com […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-IVG-MED-T2-001` (validated) : « a. Suggest the use of 200 mg mifepristone administered orally, followed 1–2 days later by repeat doses of 400 μg misoprostol administered vaginally, sublingually or buccally every 3 hours.*^ǂ The minimum recommended interval between use of mifepristone and misoprostol is 24 hours. b. When using misoprostol alone: Suggest the use of repeat doses of 400 μg misoprostol administered vaginally, sublingually or buccally every 3 hours. » (WHO-ABORTION-CARE-2022-R29)

**Notes d'interprétation :** Anti-D à partir de 12 semaines : selon les règles de l'allo-immunisation (OB-RH-*).

**Limites :** OMS 2022 (abortion care guideline) ; aucune recommandation française (HAS, CNGOF) sur l'IVG dans la base ; le cadre légal national (délais, procédure) s'applique et n'est pas évalué par le moteur. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 16 SA → remplie ; 10 SA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `abortion_method`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 54. `GY-MESH-001` — Complication suspectée après bandelette ou prothèse : avis spécialisé ; petite exposition vaginale isolée : crème œstrogénique et revue à 3 mois ; sinon centre régional (NICE NG123)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (urogynécologie) · fichier `urogynecologie.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Symptômes évoquant une complication après chirurgie avec bandelette ou prothèse (`mesh_complication_suspected`) = oui

**Message affiché :**
> Symptômes nouveaux après chirurgie avec prothèse (douleur, symptômes vaginaux, urinaires, digestifs, infection) : évaluer une complication et orienter vers un urogynécologue, un urologue ou un chirurgien colorectal ; ablation à discuter avec l'équipe régionale (bénéfice incertain, complications possibles, retrait complet parfois impossible, récidive possible).
>
> *Branche (si Exposition vaginale unique de la prothèse inférieure à 1 cm², sans autre symptôme (`mesh_exposure_small_isolated`) = oui)* : Exposition vaginale unique < 1 cm² sans autre symptôme : crème œstrogénique locale à discuter, revue dans les 3 mois ; ablation partielle ou complète si refus, absence de réponse à 3 mois.
>
> *Branche (si Exposition vaginale unique de la prothèse inférieure à 1 cm², sans autre symptôme (`mesh_exposure_small_isolated`) = non)* : Complication confirmée, exposition ≥ 1 cm², extrusion ou symptômes inexpliqués : centre régional spécialisé dans les complications des prothèses ; infection associée : imagerie et traitement.

**Sources citées :**
- `NICE-NG123-2019-1.10.1` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 57, p. 58, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women who report new-onset symptoms after having mesh surgery for urinary incontinence or pelvic organ prolapse, evaluate whether the symptoms might be caused by a mesh-related complication. These symptoms could include: • pain or sensory change in the back, abdomen, vagina, pelvis, leg, groin or perineum that is: － either unprovoked, or provoked by movement or sexual activity and － either generalised, or in the distribution of a specific nerve, such as the obturator nerve • vaginal problems including discharge, bleeding, painful sexual intercourse, or penile trauma or pain in sexual partners • urinary problems including recurrent infection, incontinence, retention, or difficulty or pain […] »
- `NICE-NG123-2019-1.10.2` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 58, Recommandation NICE - verbe « refer » (force non qualifiée par la convention offer/consider), recommandation) : « Refer women with a suspected mesh-related complication to a urogynaecologist, urologist or colorectal surgeon for specialist assessment. »
- `NICE-NG123-2019-1.11.1` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 66, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman who has had a mesh procedure to treat urinary incontinence or pelvic organ prolapse is thinking about having the mesh removed, discuss the decision with her and with a regional MDT. »
- `NICE-NG123-2019-1.11.2` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 66, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « When discussing surgery to remove mesh, explain to the woman that: • there is limited evidence on the benefits of partial or complete removal compared with no mesh removal • surgery to remove mesh can have significant complications including organ injury, worsening pain, and urinary, bowel and sexual dysfunction • it is not certain that removing the mesh will relieve symptoms • it might not be possible to remove all of the mesh • removing only part of the mesh might be just as effective at improving symptoms as removing all of it • urinary incontinence or prolapse can recur after the mesh has been removed. »
- `NICE-NG123-2019-1.10.4` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 59, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women with a confirmed mesh-related complication or unexplained symptoms after a mesh procedure: • refer to a consultant at a regional centre specialising in the diagnosis and management of mesh-related complications or • if the woman has a vaginal exposure of mesh that is smaller than 1 cm2 and no other symptoms, follow the recommendations on discussing topical oestrogen cream treatment and a follow-up appointment for those having topical oestrogen cream in the section on managing vaginal complications. »
- `NICE-NG123-2019-1.11.3` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 66, Recommandation NICE - verbe « discuss » (force non qualifiée par la convention offer/consider), recommandation) : « Discuss non-surgical treatment with topical oestrogen cream with women who have a single area of vaginal mesh exposure that is smaller than 1 cm2. »
- `NICE-NG123-2019-1.11.4` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 66, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer a follow‑up appointment within 3 months to women with vaginal mesh exposure who choose treatment with topical oestrogen cream. »
- `NICE-NG123-2019-1.11.5` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 66, p. 67, Conditionnelle - formulation NICE « consider » (bénéfice moins certain) ; contient aussi « do not », recommandation) : « Consider partial or complete surgical removal of the vaginal portion of mesh for women: • who do not wish to have treatment with topical oestrogen or • if the area of vaginal mesh sling exposure is 1 cm2 or larger or • if there is vaginal mesh extrusion or • if there has been no response to non-surgical treatment after a period of 3 months. »
- `NICE-NG123-2019-1.11.6` (NICE, Urinary incontinence and pelvic organ prolapse in women: management (NICE guideline NG123) (2019), p. 67, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer imaging and further treatment to women who have signs of infection in addition to vaginal mesh exposure or extrusion. »

**Notes d'interprétation :** Taille de l'exposition saisie par le médecin (oui/non : < 1 cm² isolée).

**Limites :** NICE NG123 (2019, incontinence urinaire et prolapsus génital de la femme) ; décision partagée ; aucune RPC française sur ce thème dans la base ; organisation britannique (équipes pluridisciplinaires, registre) adaptée au contexte local.

**Cas de test embarqués :** petite exposition → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `mesh_complication_suspected`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 55. `GY-SUA-UPA-001` — Myome ≥ 3 cm avec règles abondantes, chirurgie et embolisation non adaptées, en échec ou refusées, sans atteinte hépatique : ulipristal en traitement intermittent avec surveillance hépatique (NICE NG88)

Recommandation · gravité **élevée** · priorité 50 · version 1.0.0 · signée le 2026-12-09 · domaine gynecologie (saignements utérins) · fichier `saignements_uterins.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Règles abondantes (ménorragies) ayant un retentissement pour la femme (`heavy_menstrual_bleeding`) = oui
  - Résultat du bilan des règles abondantes (aucune pathologie ; myome < 3 cm ne déformant pas la cavité ; myome ≥ 3 cm ; myome sous-muqueux ; adénomyose suspectée ou diagnostiquée) (`hmb_finding`) ∈ {myome_3cm_ou_plus}
  - Chirurgie et embolisation des myomes non adaptées, en échec ou refusées (`fibroid_surgery_uae_not_option`) = oui
  - Atteinte hépatique sous-jacente (`liver_injury`) = non

**Seuils et ancrage mot pour mot dans la source :**
- `haemoglobin` ≤ 102 g/L — « 102 g per litre or below »

**Message affiché :**
> Ulipristal en traitement intermittent (femme non ménopausée) : discuter les risques et bénéfices ; risque d'atteinte hépatique grave pouvant aller jusqu'à l'insuffisance hépatique, signes à surveiller ; bilan hépatique avant le début, chaque mois pendant les 2 premières cures, puis avant chaque nouvelle cure si indiqué ; arrêt et bilan hépatique urgent en cas de signes d'insuffisance hépatique.
>
> *Branche (si **toutes** les conditions suivantes :; Hémoglobine (g/L ; g/dL accepté, conversion exacte × 10) (`haemoglobin`) renseigné(e); Hémoglobine (g/L ; g/dL accepté, conversion exacte × 10) (`haemoglobin`) ≤ 102 g/L)* : Hémoglobine ≤ 102 g/L : situation où l'ulipristal est particulièrement à envisager.

**Sources citées :**
- `NICE-NG88-2026-1.5.13` (NICE, Heavy menstrual bleeding: assessment and management (NICE guideline NG88) (2026), p. 15, p. 16, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « Only think about ulipristal acetate for the intermittent treatment of moderate to severe symptoms of uterine fibroids in premenopausal women if: • surgery and uterine artery embolisation for fibroids are not suitable, for example, because the risks to a woman outweigh the possible benefits, or • surgery and uterine artery embolisation for fibroids have failed, or • the woman declines surgery and uterine artery embolisation for fibroids. See the MHRA drug safety update on ulipristal acetate. »
- `NICE-NG88-2026-1.5.14` (NICE, Heavy menstrual bleeding: assessment and management (NICE guideline NG88) (2026), p. 16, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Discuss with the woman the risks and possible benefits of intermittent treatment with ulipristal acetate. • Advise that ulipristal acetate can be associated with serious liver injury leading to liver failure, and the signs and symptoms to look out for. • Measure liver function before starting ulipristal acetate, monthly for the first 2 courses and once before each new treatment course when clinically indicated. • If there is no underlying liver injury, and surgery and uterine artery embolisation for fibroids are unsuitable or have failed, consider ulipristal acetate 5 mg (up to 4 courses) for premenopausal women with heavy menstrual bleeding and fibroids of 3 cm or more in diameter, particul […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-SUA-UPA-001` (validated) : « If there is no underlying liver injury, and surgery and uterine artery embolisation for fibroids are unsuitable or have failed, consider ulipristal acetate 5 mg (up to 4 courses) for premenopausal women with heavy menstrual bleeding and fibroids of 3 cm or more in diameter, particularly if the haemoglobin level is 102 g per litre or below. » (NICE-NG88-2026-1.5.14)

**Notes d'interprétation :** Atteinte hépatique : exclusion explicite (critère « is_false ») ; si elle n'est pas documentée, la règle reste indéterminée. La source renvoie à l'alerte de sécurité de l'agence britannique (MHRA).

**Limites :** NICE NG88 (2026, règles abondantes) et classification FIGO 2018 (PALM-COEIN) ; décision partagée avec la femme ; aucune RPC française sur ce thème dans la base. Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** Hb 95 g/L → remplie ; atteinte hépatique → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `fibroid_surgery_uae_not_option`, `heavy_menstrual_bleeding`, `hmb_finding`, `liver_injury`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 56. `OB-CARDIO-IC-001` — Insuffisance cardiaque ou cardiomyopathie du péripartum : HBPM curative si FEVG < 35 % ou thrombus ; bêtabloquant cardiosélectif ; bromocriptine possible avec HBPM ; conseil sur la récidive et la contraception (ESC 2025)

Recommandation · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (cardiopathies) · fichier `cardiopathies_grossesse.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Cardiomyopathie du péripartum (`peripartum_cardiomyopathy`) = oui
  - **toutes** les conditions suivantes :
    - Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) renseigné(e)
    - Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) < 35 %

**Seuils et ancrage mot pour mot dans la source :**
- `lvef_pct` < 35 % — « EF <35% »
- `lvef_pct` < 35 % — « EF <35% »
- `lvef_pct` ≥ 35 % — « EF <35% »

**Message affiché :**
> Insuffisance cardiaque à fraction d'éjection réduite : informer du risque d'aggravation ; bêtabloquants non sélectifs remplacés par un bêta-1 sélectif (métoprolol, bisoprolol) ; IEC, ARA2, ARNI, antialdostérones, ivabradine et inhibiteurs de SGLT2 contre-indiqués pendant la grossesse ; traitement optimisé après l'accouchement en tenant compte de l'allaitement ; choc cardiogénique : césarienne urgente dès la viabilité ; cardiomyopathie du péripartum : conseil sur la récidive et la contraception même après récupération, conseil génétique, traitement prolongé au moins 12 mois après récupération, bromocriptine possible associée à une HBPM au moins préventive.
>
> *Branche (si **toutes** les conditions suivantes :; Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) renseigné(e); Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) < 35 %)* : FEVG < 35 % (ou thrombus intracardiaque) : anticoagulation par HBPM à dose curative ; cardiomyopathie du péripartum avec FEVG < 35 % : défibrillateur portable à envisager.
>
> *Branche (si **toutes** les conditions suivantes :; Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) renseigné(e); Fraction d'éjection ventriculaire gauche (%) (`lvef_pct`) ≥ 35 %)* : FEVG ≥ 35 % : HBPM au moins préventive à envisager si bromocriptine.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT20-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that women with HFrEF are advised about the risk of deterioration of cardiac function during pregnancy and peripartum. »
- `ESC-CVD-PREG-2025-RT20-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « In pregnant women with HFrEF, it is recommended that non-selective beta-blockers are switched to beta-1-selective blockers (metoprolol, bisoprolol) with close maternal and foetal monitoring. »
- `ESC-CVD-PREG-2025-RT20-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « ACE-Is, ARBs, ARNIs, MRAs, ivabradine, and SGLT2 inhibitors are not recommended during pregnancy due to adverse foetal effects. »
- `ESC-CVD-PREG-2025-RT20-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to optimize HF guideline-directed medical therapy after delivery, taking contraindicated drugs during lactation into account (footnote c). »
- `ESC-CVD-PREG-2025-RT20-08` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Urgent delivery with caesarean section is recommended in pregnant women with cardiogenic shock as soon as the foetus is viable, taking gestational age, comorbidities, and the available level of medical care into account. »
- `ESC-CVD-PREG-2025-RT07-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Counselling for women with PPCM about the risk of recurrence during a subsequent pregnancy and about contraception is recommended in all cases, even after recovery of LV function (LVEF >50%). »
- `ESC-CVD-PREG-2025-RT07-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Genetic counselling and testing should be considered in women with PPCM. »
- `ESC-CVD-PREG-2025-RT07-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « When a reversible course of HF is assumed, treatment in accordance with HF guidelines should be considered for at least 12 months after complete LV recovery (normalization of LV volumes and EF). »
- `ESC-CVD-PREG-2025-RT07-05` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe IIb - utilité/efficacité moins bien établie par les preuves/avis (« may be considered ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « Bromocriptine treatment may be considered in addition to optimal HF treatment to enhance recovery of LV function in women with PPCM. »
- `ESC-CVD-PREG-2025-RT07-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe IIa - le poids des preuves/avis est en faveur de l'utilité/efficacité (« should be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Adding at least prophylactic LMWH treatment to bromocriptine treatment in women with PPCM should be considered. »
- `ESC-CVD-PREG-2025-RT20-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Anticoagulation with therapeutic doses of LMWH is recommended in pregnant women with intracardiac thrombus or decreased LV function with EF <35%. »
- `ESC-CVD-PREG-2025-RT07-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4500 (Recommendation Table 7), Classe IIb - utilité/efficacité moins bien établie par les preuves/avis (« may be considered ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « The use of a WCD may be considered in women with PPCM and LVEF <35%. »

**Notes d'interprétation :** FEVG saisie en %.

**Limites :** ESC 2025 (maladies cardiovasculaires et grossesse) ; décision de l'équipe « cœur et grossesse » (Pregnancy Heart Team) ; le Réseau de périnatalité Occitanie 2025 est disponible dans la base en complément ; aucune dose dans les énoncés.

**Cas de test embarqués :** FEVG 30 → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `lvef_pct`, `peripartum_cardiomyopathy`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 57. `OB-CARDIO-MWHO-001` — Cardiopathie et projet de grossesse ou grossesse : risque selon la classe mWHO 2.0 ; équipe « cœur et grossesse » dès la classe II-III ; classe IV : risque très élevé, interruption discutée ; contraception adaptée (ESC 2025)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (cardiopathies) · fichier `cardiopathies_grossesse.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) (`mwho_class`) renseigné(e)

**Message affiché :**
> Cardiopathie : évaluation du risque par la classification mWHO 2.0 ; échocardiographie en première intention devant tout signe nouveau ; accouchement par voie vaginale dans la plupart des cas, pas de déclenchement systématique avant 39 SA si la cardiopathie est stable ; radiations limitées au minimum ; IEC, ARA2, ARNI, antialdostérones, ivabradine et inhibiteurs de SGLT2 contre-indiqués pendant la grossesse.
>
> *Branche (si Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) (`mwho_class`) ∈ {IV})* : Classe IV : risque très élevé de mortalité ou de morbidité maternelle et de risque fœtal, discussion par l'équipe « cœur et grossesse » avec décision partagée sur l'interruption de grossesse et soutien psychologique.
>
> *Branche (si Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) (`mwho_class`) ∈ {II-III, III})* : Classes II-III et III : évaluation et prise en charge par l'équipe « cœur et grossesse » avant, pendant et après la grossesse ; contraception individualisée (y compris d'urgence).
>
> *Branche (si Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) (`mwho_class`) ∈ {II})* : Classe II : conseil individualisé sur la contraception (y compris d'urgence).
>
> *Branche (si Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) (`mwho_class`) ∈ {I})* : Classe I : risque faible ; suivi selon la cardiopathie.

**Sources citées :**
- `ESC-CVD-PREG-2025-RT01-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4483 (Recommendation Table 1), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to perform a risk assessment in all women with CVD of childbearing age using the mWHO 2.0 classification. »
- `ESC-CVD-PREG-2025-RT02-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4485 (Recommendation Table 2), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Transthoracic echocardiography is recommended as first-line imaging tool in any pregnant woman with unexplained or new cardiovascular signs or symptoms. »
- `ESC-CVD-PREG-2025-RT03-01` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau B - données issues d'un seul essai randomisé ou de grandes études non randomisées, recommandation) : « Vaginal delivery is recommended in most women with CVD. »
- `ESC-CVD-PREG-2025-RT03-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4487 (Recommendation Table 3), Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « Routine induction of labour prior to 39 weeks is not recommended in women with stable CVD. »
- `ESC-CVD-PREG-2025-RT02-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4485 (Recommendation Table 2), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended to limit exposure to all medical ionizing radiation doses to ALARA levels. »
- `ESC-CVD-PREG-2025-RT20-06` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4536 (Recommendation Table 20), Classe III - preuves ou accord général sur l'inutilité/inefficacité, parfois nocivité (« is not recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « ACE-Is, ARBs, ARNIs, MRAs, ivabradine, and SGLT2 inhibitors are not recommended during pregnancy due to adverse foetal effects. »
- `ESC-CVD-PREG-2025-RT01-02` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4483 (Recommendation Table 1), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « A discussion by the Pregnancy Heart Team about the high risk of maternal mortality or morbidity and the related high foetal risk is recommended for women with mWHO 2.0 class IV conditions, including a shared decision-making process for pregnancy termination, involving psychological support. »
- `ESC-CVD-PREG-2025-RT01-03` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4483 (Recommendation Table 1), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that women with CVD of mWHO 2.0 class II–III and above are evaluated and managed by a Pregnancy Heart Team from pre-pregnancy onwards through pregnancy and post-partum. »
- `ESC-CVD-PREG-2025-RT01-04` (ESC (European Society of Cardiology), endorsed by ESG, 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy (2025), p. 4483 (Recommendation Table 1), Classe I - preuves et/ou accord général sur le bénéfice, l'utilité, l'efficacité (« is recommended ») ; Niveau C - consensus d'experts et/ou petites études, études rétrospectives, registres, recommandation) : « It is recommended that women with CVD of mWHO 2.0 class II and above, or those at risk of developing CVD, receive individualized advice to determine the most suitable contraception method, including emergency contraception. »

**Notes d'interprétation :** Classe saisie par le médecin.

**Limites :** ESC 2025 (maladies cardiovasculaires et grossesse) ; décision de l'équipe « cœur et grossesse » (Pregnancy Heart Team) ; le Réseau de périnatalité Occitanie 2025 est disponible dans la base en complément ; aucune dose dans les énoncés.

**Cas de test embarqués :** classe III → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `mwho_class`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 58. `OB-CHIRNO-001` — Chirurgie non obstétricale pendant la grossesse : ne jamais refuser ni retarder une chirurgie nécessaire ; chirurgie de convenance après l'accouchement ; prévention thromboembolique ; centre avec néonatologie ; surveillance du rythme cardiaque fœtal selon la viabilité (ACOG 2019)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (chirurgie et grossesse) · fichier `imagerie_chirurgie_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Chirurgie non obstétricale pendant la grossesse (médicalement nécessaire ; programmée de convenance) (`nonobstetric_surgery`) renseigné(e)

**Message affiché :**
> Chirurgie non obstétricale pendant la grossesse : évaluation du risque thromboembolique et prophylaxie ; prévenir l'obstétricien référent ; établissement disposant de néonatologie et de pédiatrie ; obstétricien pouvant réaliser une césarienne disponible ; professionnel pouvant interpréter le RCF disponible.
>
> *Branche (si Chirurgie non obstétricale pendant la grossesse (médicalement nécessaire ; programmée de convenance) (`nonobstetric_surgery`) ∈ {programmee})* : Chirurgie de convenance : à reporter après l'accouchement.
>
> *Branche (si **toutes** les conditions suivantes :; Chirurgie non obstétricale pendant la grossesse (médicalement nécessaire ; programmée de convenance) (`nonobstetric_surgery`) ∈ {necessaire}; **toutes** les conditions suivantes :; Fœtus considéré comme viable (`fetus_viable`) renseigné(e); Fœtus considéré comme viable (`fetus_viable`) = oui)* : Chirurgie nécessaire, fœtus viable : ne pas retarder ; corticothérapie anténatale à envisager ; enregistrement du RCF et des contractions avant et après l'intervention (peropératoire selon les conditions) ; surveillance d'une menace d'accouchement prématuré.
>
> *Branche (si **toutes** les conditions suivantes :; Chirurgie non obstétricale pendant la grossesse (médicalement nécessaire ; programmée de convenance) (`nonobstetric_surgery`) ∈ {necessaire}; Fœtus considéré comme viable (`fetus_viable`) = non)* : Chirurgie nécessaire, fœtus non viable : ne pas retarder ; rythme cardiaque fœtal au Doppler avant et après l'intervention.

**Sources citées :**
- `ACOG-CO-775-2019-R04` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « Pregnant women undergoing nonobstetric surgery should be screened for venous thromboembolism risk and should have the appropriate perioperative prophylaxis administered. When nonobstetric surgery is planned, the primary obstetric care provider should be notified. If that health care provider is not at the institution where surgery is to be performed, another obstetric care provider with privileges at that institution should be involved. If fetal monitoring is to be used, consider the following recommendations: »
- `ACOG-CO-775-2019-R05` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « Surgery should be done at an institution with neonatal and pediatric services. »
- `ACOG-CO-775-2019-R06` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « An obstetric care provider with cesarean delivery privileges should be readily available. VOL. 133, NO. 4, APRIL 2019 OBSTETRICS & GYNECOLOGY e285 »
- `ACOG-CO-775-2019-R07` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « A qualified individual should be readily available to interpret fetal heart rate patterns. General guidelines for fetal monitoring include the following: »
- `ACOG-CO-775-2019-R02` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « Elective surgery should be postponed until after delivery. »
- `ACOG-CO-775-2019-R01` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « A pregnant woman should never be denied medically necessary surgery or have that surgery delayed regardless of trimester because this can adversely affect the pregnant woman and her fetus. »
- `ACOG-CO-775-2019-R03` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 1, Non graduée (ACOG Committee Opinion), recommandation) : « Given the potential for preterm delivery with some nonobstetric procedures during pregnancy, corticosteroid administration for fetal benefit should be considered for patients with fetuses at viable premature gestational ages, and patients should be monitored in the perioperative period for signs or symptoms of preterm labor. »
- `ACOG-CO-775-2019-R09` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « At a minimum, if the fetus is considered to be viable, simultaneous electronic fetal heart rate and contraction monitoring should be performed before and after the procedure to assess fetal well-being and the absence of contractions. »
- `ACOG-CO-775-2019-R10` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « Intraoperative electronic fetal monitoring may be appropriate when all of the following apply: B The fetus is viable. B It is physically possible to perform intraoperative electronic fetal monitoring. B A health care provider with obstetric surgery privileges is available. B When possible, the woman has provided informed consent that allows for emergency cesarean delivery for fetal indications. B The nature of the planned surgery will allow the safe interruption or alteration of the procedure to provide access to perform emergency delivery. In select circumstances, intraoperative fetal monitoring may be considered for previable fetuses to facilitate positioning or oxygenation interventions.  […] »
- `ACOG-CO-775-2019-R08` (ACOG, Nonobstetric Surgery During Pregnancy (Committee Opinion No. 775, interim update) (2019), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « If the fetus is considered previable, it is generally sufficient to ascertain the fetal heart rate by Doppler before and after the procedure. »

**Notes d'interprétation :** Viabilité appréciée par le médecin.

**Limites :** ACOG Committee Opinions 723 (2017) et 775 (2019) ; aucune RPC française dans la base ; aucune dose.

**Cas de test embarqués :** nécessaire viable → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `nonobstetric_surgery`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 59. `OB-DECL-MFIU-001` — Mort fœtale in utero : soutien ; rupture des membranes, infection ou saignement : déclenchement immédiat ou césarienne ; sinon options discutées ; déclenchement par mifépristone puis prostaglandine, ou méthode mécanique (NICE NG207)

Recommandation · gravité **élevée** · priorité 68 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (déclenchement du travail) · fichier `declenchement.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Mort fœtale dans la grossesse actuelle (`stillbirth_current`) = oui

**Message affiché :**
> Mort fœtale in utero : proposer un soutien et une information sur l'accompagnement spécialisé ; en cas de déclenchement, surveillance des contractions (de préférence manuelle) et accompagnement individuel par une sage-femme.
>
> *Branche (si **au moins une** des conditions suivantes :; Membranes rompues (`membranes_ruptured`) = oui; Signes d'infection (appréciation clinique) (`intrauterine_infection_signs`) = oui; Saignement vaginal (avec ou sans caillots) (`vaginal_bleeding`) = oui)* : Membranes rompues, infection ou saignement : proposer un déclenchement immédiat ou une césarienne.
>
> *Branche (si Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) = oui)* : Antécédent de césarienne : discuter les méthodes (risque de rupture utérine ; dinoprostone et misoprostol contre-indiqués par leur AMM en cas d'utérus cicatriciel ; méthode mécanique et risque infectieux ; césarienne).
>
> *Branche (si **toutes** les conditions suivantes :; Membranes rompues (`membranes_ruptured`) = non; Signes d'infection (appréciation clinique) (`intrauterine_infection_signs`) = non; Saignement vaginal (avec ou sans caillots) (`vaginal_bleeding`) = non; Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) = non)* : Femme en bon état général, membranes intactes, sans infection ni saignement : discuter expectative, déclenchement ou césarienne et respecter sa décision ; déclenchement : mifépristone orale puis dinoprostone vaginale ou misoprostol oral ou vaginal, ou méthode mécanique.

**Sources citées :**
- `NICE-NG207-2021-1.2.27` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 16, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « In the event of an intrauterine fetal death, offer support to help women and their partners and family cope with the emotional and physical consequences of the death. Offer them information about specialist support. »
- `NICE-NG207-2021-1.2.30` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman with an intrauterine fetal death chooses an induced labour, follow the recommendations on monitoring of uterine contractions (preferably using manual assessment) and provide one-to-one midwifery care of the woman during labour and birth. »
- `NICE-NG207-2021-1.2.29` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 16, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « In the event of an intrauterine fetal death, if there is evidence of ruptured membranes, infection or bleeding, offer immediate induction of labour or caesarean birth. »
- `NICE-NG207-2021-1.2.32` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 17, Recommandation NICE - verbe « discuss » (force non qualifiée par la convention offer/consider), recommandation) : « Discuss methods of induction with a woman who has had intrauterine fetal death and a previous caesarean birth, so that she can make an informed decision about the most appropriate choice. This should cover the following: • induction of labour can lead to a risk of uterine rupture • the suitability of mechanical methods of induction, including the risk of infection • the marketing authorisations for dinoprostone and misoprostol contraindicate their use for inducing labour in women with a uterine scar, because they increase the risk of uterine rupture • the risks and consequences of caesarean birth, including both short- and long-term morbidity. »
- `NICE-NG207-2021-1.2.28` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « In the event of an intrauterine fetal death, if the woman appears to be physically well, her membranes are intact and there is no evidence of infection or bleeding, discuss the options for birth (expectant management, induction of labour or caesarean birth) and respect the woman's decision. »
- `NICE-NG207-2021-1.2.31` (NICE, Inducing labour (NICE guideline NG207) (2021), p. 16, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If a woman with an intrauterine fetal death chooses an induced labour, offer: • oral mifepristone 200 mg followed by vaginal dinoprostone or oral or vaginal misoprostol. Base the choice and dosage of drug used on clinical circumstances and national protocols, or • a mechanical method of induction. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-DECL-MFIU-001` (validated) : « If a woman with an intrauterine fetal death chooses an induced labour, offer: • oral mifepristone 200 mg followed by vaginal dinoprostone or oral or vaginal misoprostol. Base the choice and dosage of drug used on clinical circumstances and national protocols, or • a mechanical method of induction. » (NICE-NG207-2021-1.2.31)

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que l'antécédent de césarienne n'est pas documenté (contre-indication des prostaglandines selon leur AMM citée par la source).

**Limites :** NICE NG207 (2021, déclenchement du travail, Royaume-Uni) et OMS 2022 (déclenchement à terme ou au-delà) ; décision partagée avec la femme, qui peut refuser, retarder ou arrêter le déclenchement ; aucune RPC française sur ce thème dans la base.

**Cas de test embarqués :** membranes intactes → remplie ; pas de mort fœtale → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 60. `OB-DELIV-001` — Délivrance : conduite dirigée (moins d'HPP et de transfusion) ou physiologique choisie et notée ; délivrance prolongée au-delà de 30 min (dirigée) ou 60 min (physiologique) : conduite de la rétention placentaire (NICE NG235)

Recommandation · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (délivrance) · fichier `delivrance.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Conduite de la délivrance choisie (dirigée ; physiologique) (`third_stage_management`) renseigné(e)
  - Placenta expulsé (`placenta_delivered`) = non

**Seuils et ancrage mot pour mot dans la source :**
- `minutes_since_birth` ≥ 30 min — « within 30 minutes of the birth with active management »
- `minutes_since_birth` ≥ 60 min — « within 60 minutes of the birth with physiological management »
- `minutes_since_birth` < 30 min — « within 30 minutes of the birth with active management »
- `minutes_since_birth` < 60 min — « within 60 minutes of the birth with physiological management »

**Message affiché :**
> Délivrance : conduite dirigée associée à moins d'hémorragie et de transfusion ; choix discuté et noté ; utérotonique juste après la naissance, avant le clampage ; clampage pas avant 1 minute (sauf cordon lésé ou enfant à moins de 60/min sans amélioration) et avant 5 minutes pour une traction contrôlée ; traction après l'ocytocine et les signes de décollement ; ocytocine-ergométrine contre-indiquée en cas d'HTA sévère, de prééclampsie, d'éclampsie ou de pathologie cardiaque, hépatique ou rénale sévère ; passer en conduite dirigée si hémorragie ou placenta non expulsé à 1 heure ; facteurs de risque d'HPP signalés dans le dossier avec un plan de délivrance.
>
> *Branche (si **toutes** les conditions suivantes :; Saignement abondant en cours (`excessive_bleeding_now`) renseigné(e); Saignement abondant en cours (`excessive_bleeding_now`) = oui)* : Placenta non expulsé et saignement abondant : ocytociques IV, appel à l'aide, transfert en unité obstétricale ; conduite de l'HPP.
>
> *Branche (si **toutes** les conditions suivantes :; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) renseigné(e); **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Conduite de la délivrance choisie (dirigée ; physiologique) (`third_stage_management`) ∈ {active}; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) ≥ 30 min; **toutes** les conditions suivantes :; Conduite de la délivrance choisie (dirigée ; physiologique) (`third_stage_management`) ∈ {physiologique}; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) ≥ 60 min)* : Délivrance prolongée (rétention placentaire) : voie veineuse ; pas d'injection dans la veine ombilicale ni d'ocytocique IV en routine ; si inquiétude, toucher vaginal sous analgésie pour décider d'une délivrance artificielle, jamais sans anesthésie ; transfert en unité obstétricale.
>
> *Branche (si **toutes** les conditions suivantes :; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) renseigné(e); **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Conduite de la délivrance choisie (dirigée ; physiologique) (`third_stage_management`) ∈ {active}; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) < 30 min; **toutes** les conditions suivantes :; Conduite de la délivrance choisie (dirigée ; physiologique) (`third_stage_management`) ∈ {physiologique}; Minutes écoulées depuis la naissance de l'enfant (`minutes_since_birth`) < 60 min)* : Délivrance dans les délais attendus : observation de l'état général et des pertes sanguines.

**Sources citées :**
- `NICE-NG235-2026-1.10.6` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 72, Recommandation NICE - verbe « advise » (force non qualifiée par la convention offer/consider), recommandation) : « Advise women that active management of the third stage of labour is associated with a lower risk of a postpartum haemorrhage or blood transfusion. »
- `NICE-NG235-2026-1.10.8` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 72, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Document in her records the decision that is agreed with the woman about management of the third stage. »
- `NICE-NG235-2026-1.10.9` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 72, p. 73, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For a woman who is having a vaginal birth and has chosen to have an active third stage, discuss the choice of uterotonic for active management. Include that: • oxytocin plus ergometrine may be more effective than oxytocin alone at reducing the risk of postpartum haemorrhage • oxytocin plus ergometrine is advised if there are risk factors which could increase the risk of postpartum haemorrhage • oxytocin plus ergometrine is more likely to lead to nausea and vomiting compared with oxytocin alone • oxytocin plus ergometrine is contraindicated in women with severe hypertension, pre-eclampsia, eclampsia, or severe cardiac, hepatic or renal disease. »
- `NICE-NG235-2026-1.10.14` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 74, Négative - formulation NICE « do not », recommandation) : « After administering the uterotonic, clamp and cut the cord, but: • do not clamp the cord earlier than 1 minute from the birth of the baby unless there is concern about the integrity of the cord or the baby has a heart rate below 60 beats a minute that is not getting faster • clamp the cord before 5 minutes in order to perform controlled cord traction as part of active management • if the woman requests that the cord is clamped and cut later than 5 minutes, support her choice. »
- `NICE-NG235-2026-1.10.15` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 74, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « After cutting the cord, perform controlled cord traction as part of active management only after administration of oxytocin and signs of separation of the placenta. »
- `NICE-NG235-2026-1.10.17` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Recommandation NICE - verbe « advise » (force non qualifiée par la convention offer/consider), recommandation) : « Advise a change from physiological management to active management if either of the following occur: • haemorrhage • the placenta is not delivered within 1 hour of the birth of the baby. »
- `NICE-NG235-2026-1.10.29` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 76, p. 77, Recommandation NICE - verbe « advise » (force non qualifiée par la convention offer/consider), recommandation) : « Advise women with antenatal risk factors for postpartum haemorrhage to give birth in an obstetric unit, where more emergency treatment options are available. Risk factors include: • previous postpartum haemorrhage over 1,000 mL or requiring blood transfusion • placenta accreta spectrum • pre-eclampsia • maternal haemoglobin level below 85 g/litre at onset of labour • BMI greater than 35 kg/m2 • grand multiparity (parity 4 or more) • antepartum haemorrhage or placental abruption • overdistention of the uterus (for example, multiple pregnancy, polyhydramnios) • existing uterine abnormalities (for example, fibroids) • low-lying placenta. »
- `NICE-NG235-2026-1.10.32` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 78, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman has risk factors for postpartum haemorrhage, highlight these in her notes, and agree with her a care plan covering the third stage of labour. »
- `NICE-NG235-2026-1.10.24` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Recommandation NICE - verbe « give » (force non qualifiée par la convention offer/consider), recommandation) : « Give intravenous oxytocic agents if the placenta is retained and the woman is bleeding excessively. »
- `NICE-NG235-2026-1.10.4` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 70, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If there is postpartum haemorrhage, a retained placenta or maternal collapse, or any other concerns about the woman's wellbeing: • carry out frequent observations to assess whether resuscitation is needed • transfer her to obstetric-led care; follow the general principles for transfer of care described in section 1.5, taking into account that multiple risk factors may increase the urgency of the transfer, particularly if they have a cumulative effect. »
- `NICE-NG235-2026-1.10.33` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 78, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If a woman has a postpartum haemorrhage: • call for help • give immediate clinical treatment: － emptying of the bladder and － uterine massage and － uterotonic drugs and － intravenous fluids and － controlled cord traction if the placenta has not yet been delivered • continuously assess blood loss and the woman's condition, and identify the source of the bleeding • consider giving supplementary oxygen (starting at 15 L/minute to obtain a target oxygen saturation of 94% to 98%, using a non-rebreathing mask with a reservoir bag) • arrange for transfer of the woman to obstetric-led care (following the general principles for transfer of care described in section 1.5). »
- `NICE-NG235-2026-1.10.20` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Diagnose a prolonged third stage of labour if it is not completed within 30 minutes of the birth with active management or within 60 minutes of the birth with physiological management. Follow the recommendations on managing a retained placenta. »
- `NICE-NG235-2026-1.10.21` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Secure intravenous access if the placenta is retained, and explain to the woman why this is needed. »
- `NICE-NG235-2026-1.10.22` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Négative - formulation NICE « do not use », recommandation) : « Do not use umbilical vein agents if the placenta is retained. »
- `NICE-NG235-2026-1.10.23` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, Négative - formulation NICE « do not use », recommandation) : « Do not use intravenous oxytocic agents routinely to deliver a retained placenta. »
- `NICE-NG235-2026-1.10.25` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 75, p. 76, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If the placenta is retained and there is concern about the woman's condition: • offer a vaginal examination to assess the need to undertake manual removal of the placenta • explain that this assessment can be painful and advise her to have analgesia. »
- `NICE-NG235-2026-1.10.28` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 76, Négative - formulation NICE « do not », recommandation) : « Do not carry out uterine exploration or manual removal of the placenta without an anaesthetic. »
- `NICE-NG235-2026-1.10.27` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 76, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If the placenta is retained and the woman is not already in an obstetric unit, arrange transfer. Follow the general principles for transfer of care described in section 1.5, taking into account that multiple risk factors may increase the urgency of the transfer, particularly if they have a cumulative effect. »
- `NICE-NG235-2026-1.10.3` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 70, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Record the following observations for a woman in the third stage of labour: • her general physical condition, as shown by her colour, respiration and her own report of how she feels • vaginal blood loss. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-DELIV-UTERO-001` (validated) : « For active management after vaginal birth, administer 10 units of oxytocin (by intramuscular injection), 5 units of oxytocin (by intravenous injection, see recommendation 1.10.12) or 5 units of oxytocin plus 500 micrograms of ergometrine (by intramuscular injection) immediately after the birth of the baby and before the cord is clamped and cut. » (NICE-NG235-2026-1.10.11)

**Notes d'interprétation :** Minutes depuis la naissance ; seuils de 30 et 60 minutes atteints inclus (délivrance « not completed within »).

**Limites :** NICE NG235 (2026) ; organisation britannique ; l'hémorragie du post-partum relève de la règle OB-HPP-001 (CNGOF).

**Cas de test embarqués :** dirigée 35 min → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `placenta_delivered`, `third_stage_management`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 61. `OB-DPG-MACRO-001` — Diabète antérieur : poids fœtal estimé > 4500 g, césarienne proposée (CNGOF/SFD 2025)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-06 · domaine obstetrique (diabète antérieur à la grossesse) · fichier `diabete.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Diabète antérieur à la grossesse : type (1 ou 2) (`diabetes_pregestational_type`) renseigné(e)

**Se déclenche si :**
- Estimation du poids fœtal (g) (`efw_g`) > 4500 g

**Seuils et ancrage mot pour mot dans la source :**
- `efw_g` > 4500 g — « suspicion de poids fœtal supérieur à 4500 g »

**Message affiché :**
> Suspicion de poids fœtal supérieur à 4500 g dans un contexte de diabète antérieur : césarienne proposée (paralysie du plexus brachial et autres traumatismes néonataux).

**Sources citées :**
- `CNGOF-SFD-DIAB-PREEXIST-2025-P3.1` (CNGOF / SFD, Diabète antérieur à la grossesse : consensus formalisé d'experts du CNGOF et de la Société francophone du diabète (SFD) (2025), PDF p. 8 (p. 139, Tableau 1) ; PDF p. 18 (p. 149, proposition 15), Proposition de consensus formalisé d'experts (non gradée GRADE) ; Avis D'Experts - consensus formalisé d'experts (CFE, méthode GRADE non applicable selon les auteurs) ; Delphi : médiane 9, accord 96,6 %, recommandation) : « Il est proposé devant une suspicion de poids fœtal supérieur à 4500 g dans un contexte de diabète préexistant à la grossesse de réaliser une césarienne afin de réduire le risque de paralysie du plexus brachial et des autres traumatismes néonataux associés. »

**Notes d'interprétation :** 4500 g exclu (« supérieur à »).

**Limites :** CNGOF/SFD 2025, consensus formalisé d'experts (propositions non gradées) ; décision du médecin et du diabétologue. Aucune dose proposée par le moteur.

**Cas de test embarqués :** 4600 g → remplie ; 4500 g → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `efw_g`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 62. `OB-GEM-RCIUS-001` — RCIU sélectif : discordance de poids ≥ 25 % ou plus petit jumeau < 10e percentile, orientation vers un centre de médecine fœtale ; surveillance selon la chorionicité (ISUOG 2025)

Recommandation · gravité **élevée** · priorité 58 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (grossesse gémellaire) · fichier `gemellaire.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Grossesse gémellaire (`twin_pregnancy`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Discordance d'estimation de poids fœtal entre jumeaux (%) (`twin_efw_discordance_pct`) ≥ 25 %
  - Percentile d'estimation de poids du plus petit jumeau (`twin_smaller_efw_percentile`) < 10 percentile

**Seuils et ancrage mot pour mot dans la source :**
- `twin_efw_discordance_pct` ≥ 25 % — « intertwin discordance is ≥ 25% »
- `twin_smaller_efw_percentile` < 10 percentile — « EFW of one twin is < 10th centile »

**Message affiché :**
> Discordance de poids ≥ 25 % ou poids estimé d'un jumeau < 10e percentile : orientation vers un centre spécialisé de médecine fœtale ; RCIU sélectif défini par un jumeau < 10e percentile avec une discordance ≥ 25 % ; une discordance de 20 % repère déjà un risque accru ; poids estimé à partir de la tête, de l'abdomen et du fémur.
>
> *Branche (si Chorionicité de la grossesse gémellaire (`twin_chorionicity`) ∈ {bichoriale})* : Bichoriale : surveillance comme un RCIU en grossesse unique.
>
> *Branche (si Chorionicité de la grossesse gémellaire (`twin_chorionicity`) ∈ {monochoriale_biamniotique, monochoriale_monoamniotique})* : Monochoriale : Doppler fœtal au moins hebdomadaire (classification selon le flux diastolique ombilical) ; interruption sélective à discuter si le risque de mort d'un jumeau avant 26 SA est important.

**Sources citées :**
- `ISUOG-TWIN-2025-S13-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 11 (p. 263), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « If intertwin discordance is ≥ 25% or the EFW of one twin is < 10th centile, a referral should be made to a specialist fetal medicine center. »
- `ISUOG-TWIN-2025-S12-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 10 (p. 262), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « sFGR is conventionally defined as a condition in which one fetus has EFW < 10th centile and the intertwin EFW discordance is ≥ 25%. »
- `ISUOG-TWIN-2025-S12-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 10 (p. 262), Grade B (ISUOG, Appendix 1) ; Grade B : ensemble de preuves de niveau 2++ directement applicable et cohérent, ou extrapolation d'études de niveau 1++ ou 1+, recommandation) : « A discordance cut‐off of 20% seems acceptable to distinguish pregnancies at increased risk of adverse outcome. »
- `ISUOG-TWIN-2025-S13-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 11 (p. 263), Grade B (ISUOG, Appendix 1) ; Grade B : ensemble de preuves de niveau 2++ directement applicable et cohérent, ou extrapolation d'études de niveau 1++ ou 1+, recommandation) : « A combination of head, abdomen and femur measurements performs best in calculating EFW. »
- `ISUOG-TWIN-2025-S15-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 12 (p. 264), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « In dichorionic twin pregnancies, sFGR should be monitored similarly to growth‐restricted singletons. »
- `ISUOG-TWIN-2025-S16-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 12 (p. 264), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « In monochorionic twin pregnancy complicated by sFGR, fetal Doppler should be assessed at least weekly. »
- `ISUOG-TWIN-2025-S14-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 12 (p. 264), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « Classification of sFGR in monochorionic twins has traditionally relied on the pattern of end‐diastolic velocity on UA Doppler. »
- `ISUOG-TWIN-2025-S16-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 13 (p. 265), Grade D (ISUOG, Appendix 1) ; Grade D : preuves de niveau 3 (séries de cas) ou 4 (avis d'experts), recommandation) : « If there is a substantial risk of fetal demise of one cotwin before 26 weeks, selective termination may be considered. »

**Notes d'interprétation :** Chorionicité saisie par le médecin.

**Limites :** ISUOG 2025 (rôle de l'échographie dans la grossesse gémellaire) ; décision du médecin ; aucune source française sur ce thème dans la base.

**Cas de test embarqués :** discordance 27 % → remplie ; discordance 10 %, 40e → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `twin_efw_discordance_pct`, `twin_smaller_efw_percentile`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 63. `OB-GEM-TAPS-001` — Séquence anémie-polyglobulie (TAPS) suspectée : diagnostic sur le Doppler de l'artère cérébrale moyenne discordant, stadification, prise en charge individualisée (ISUOG 2025)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (grossesse gémellaire) · fichier `gemellaire.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Grossesse gémellaire (`twin_pregnancy`) = oui

**Se déclenche si :**
- Séquence anémie-polyglobulie (TAPS) suspectée : Doppler de l'artère cérébrale moyenne discordant (`taps_suspected`) = oui

**Message affiché :**
> TAPS : diagnostic anténatal sur des anomalies discordantes du Doppler de l'artère cérébrale moyenne (pic systolique exprimé en multiples de la médiane, tableau 2 de stadification) ; données limitées : options individualisées et discutées avec les parents, en centre de médecine fœtale.

**Sources citées :**
- `ISUOG-TWIN-2025-S23-01` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 17 (p. 269), Grade D (ISUOG, Appendix 1) ; Grade D : preuves de niveau 3 (séries de cas) ou 4 (avis d'experts), recommandation) : « The prenatal diagnosis of TAPS is based on the finding of discordant MCA Doppler abnormalities. »
- `ISUOG-TWIN-2025-S23-02` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 17 (p. 269), Good practice point (GPP), non gradé ; Good practice point : zone sans preuve suffisante, pratique recommandée par le groupe, recommandation) : « There is limited evidence from observational studies regarding the outcome and optimal management of TAPS; therefore, treatment options should be individualized and discussed with parents. »
- `ISUOG-TWIN-2025-TABLE2` (ISUOG, ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025), PDF p. 17 (p. 269), Tableau de classification (non gradé), recommandation) : « Table 2 Antenatal and postnatal staging of twin anemia–polycythemia sequence (TAPS) : Stage | Antenatal staging | Postnatal staging: intertwin Hb diff (g/dL) / 1 | Donor MCA‐PSV > 1.5 MoM and recipient MCA‐PSV < 1.0 MoM, without other signs of fetal compromise | > 8.0 / 2 | Donor MCA‐PSV > 1.7 MoM and recipient MCA‐PSV < 0.8 MoM, without other signs of fetal compromise | > 11.0 / 3 | Stage 1 or 2 and cardiac compromise in donor (UA‐AREDF, UV pulsatile flow, or DV increased or reversed flow) | > 14.0 / 4 | Hydrops of donor | > 17.0 / 5 | Death of one or both fetuses preceded by TAPS | > 20.0 »

**Notes d'interprétation :** Les seuils du tableau 2 (MoM) sont affichés par la citation, pas évalués par le moteur.

**Limites :** ISUOG 2025 (rôle de l'échographie dans la grossesse gémellaire) ; décision du médecin ; aucune source française sur ce thème dans la base.

**Cas de test embarqués :** TAPS → remplie ; pas de TAPS → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `taps_suspected`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 64. `OB-HSV-ACC-001` — Herpès et accouchement : césarienne si lésions génitales ou prodromes au travail ; pas de césarienne pour un simple antécédent ni pour des lésions non génitales (ACOG PB 220)

Recommandation · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (infections virales) · fichier `herpes_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Lésions génitales d'herpès ou prodromes (douleur, brûlure vulvaire) au moment du travail (`hsv_lesions_or_prodrome_at_labour`) renseigné(e)
  - Lésions d'herpès non génitales seulement (dos, cuisse, fesse) (`hsv_nongenital_lesions_only`) renseigné(e)

**Message affiché :**
> Herpès au moment de l'accouchement : la voie dépend des lésions et des prodromes.
>
> *Branche (si Lésions génitales d'herpès ou prodromes (douleur, brûlure vulvaire) au moment du travail (`hsv_lesions_or_prodrome_at_labour`) = oui)* : Lésions génitales actives ou prodromes (douleur, brûlure vulvaire) : césarienne indiquée.
>
> *Branche (si **toutes** les conditions suivantes :; Lésions génitales d'herpès ou prodromes (douleur, brûlure vulvaire) au moment du travail (`hsv_lesions_or_prodrome_at_labour`) = non; Lésions d'herpès non génitales seulement (dos, cuisse, fesse) (`hsv_nongenital_lesions_only`) = oui)* : Lésions non génitales seulement : pas de césarienne ; lésions couvertes par un pansement occlusif, accouchement par voie vaginale.
>
> *Branche (si **toutes** les conditions suivantes :; Lésions génitales d'herpès ou prodromes (douleur, brûlure vulvaire) au moment du travail (`hsv_lesions_or_prodrome_at_labour`) = non; **PAS** :; Lésions d'herpès non génitales seulement (dos, cuisse, fesse) (`hsv_nongenital_lesions_only`) = oui)* : Antécédent d'herpès sans lésion génitale ni prodrome au travail : pas de césarienne pour ce motif.

**Sources citées :**
- `ACOG-PB-220-2020-R04` (ACOG, Management of Genital Herpes in Pregnancy (Practice Bulletin No. 220) (2020), p. 6 (PDF), Level B (ACOG) - limited or inconsistent scientific evidence, recommandation) : « Cesarean delivery is indicated in women with active genital lesions or prodromal symptoms, such as vulvar pain or burning at delivery, because these symptoms may indicate viral shedding. »
- `ACOG-PB-220-2020-R06` (ACOG, Management of Genital Herpes in Pregnancy (Practice Bulletin No. 220) (2020), p. 6 (PDF), Level C (ACOG) - consensus and expert opinion, recommandation) : « In general, cesarean birth is not recommended for women with a history of HSV infection but no active genital lesions or prodromal symptoms during labor. However, for women with a primary or nonprimary first-episode genital HSV infection during the third trimester of pregnancy, cesarean delivery may be offered due to the possibility of prolonged viral shedding. »
- `ACOG-PB-220-2020-R07` (ACOG, Management of Genital Herpes in Pregnancy (Practice Bulletin No. 220) (2020), p. 6 (PDF), Level C (ACOG) - consensus and expert opinion, recommandation) : « Cesarean delivery is not recommended for women with nongenital lesions (eg, lesions on back, thigh, buttock). These lesions may be covered with an occlusive dressing and the patient can give birth vaginally. »

**Notes d'interprétation :** Constat au travail saisi par le médecin.

**Limites :** ACOG Practice Bulletin 220 (2020, herpès génital pendant la grossesse ; doses issues des recommandations CDC 2015) ; aucune RPC française sur ce thème dans la base ; décision du médecin.

**Cas de test embarqués :** lésions au travail → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `hsv_lesions_or_prodrome_at_labour`, `hsv_nongenital_lesions_only`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 65. `OB-HTA-PP-TTT-001` — Post-partum après prééclampsie, sans traitement : PA ≥ 150/100 mmHg → débuter un antihypertenseur (NICE NG133 1.5.14)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (troubles hypertensifs) · fichier `obstetrique.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - `phase` (variable inconnue) = postnatal
  - Prééclampsie dans la grossesse actuelle (`preeclampsia_current`) = oui
  - Traitement antihypertenseur en cours (`antihypertensive_treatment`) = non

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Pression artérielle systolique (`sbp`) ≥ 150 mmHg
  - Pression artérielle diastolique (`dbp`) ≥ 100 mmHg

**Seuils et ancrage mot pour mot dans la source :**
- `sbp` ≥ 150 mmHg — « 150/100 mmHg or higher »
- `dbp` ≥ 100 mmHg — « 150/100 mmHg or higher »

**Message affiché :**
> Recommandation de la source applicable (débuter un traitement antihypertenseur). Aucun médicament ni dose n'est proposé par le moteur ; décision du médecin.

**Sources citées :**
- `NICE-NG133-2023-1.5.14` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 33, PDF p. 34, Recommandation NICE - verbe « start » (force non qualifiée par la convention offer/consider), seuil et recommandation) : « In women with pre-eclampsia who did not take antihypertensive treatment and have given birth, start antihypertensive treatment if blood pressure is 150/100 mmHg or higher. [2010] »
- `NICE-NG133-2023-1.5.15` (NICE, Hypertension in pregnancy: diagnosis and management (NICE guideline NG133) (2023), PDF p. 34, Recommandation NICE - verbe « ask » (force non qualifiée par la convention offer/consider), symptômes à rechercher) : « Ask women with pre-eclampsia who have given birth about severe headache and epigastric pain each time blood pressure is measured. [2010] »

**Notes d'interprétation :** « 150/100 mmHg or higher » lu comme PAS ≥ 150 OU PAD ≥ 100.

**Limites :** Femmes ayant eu une prééclampsie, non traitées, après l'accouchement (champ de la recommandation NICE). Contexte britannique.

**Cas de test embarqués :** PAS 150 exactement → remplie ; déjà traitée : hors champ → non applicable ; PA 145/95 → non remplie ; enceinte : hors champ → non applicable

**Données depuis le dossier de l'application :** partielle (manquent : `antihypertensive_treatment`, `phase`, `preeclampsia_current`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 66. `OB-IMG-001` — Anomalie fœtale : information non directive, médecine fœtale, parcours pluridisciplinaire ; refus de l'interruption pleinement soutenu ; interruption décidée à partir de 22 SA : fœticide proposé (RCOG 2010)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (médecine fœtale) · fichier `img_anomalie_foetale.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Anomalie fœtale diagnostiquée (`fetal_anomaly_diagnosed`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `ga_completed_weeks` ≥ 22 weeks — « Live birth becomes increasingly common after 22 weeks »
- `ga_completed_weeks` ≥ 22 weeks — « Live birth becomes increasingly common after 22 weeks »
- `ga_completed_weeks` < 22 weeks — « Live birth becomes increasingly common after 22 weeks »

**Message affiché :**
> Anomalie fœtale diagnostiquée : orientation vers un médecin expert en médecine fœtale ; annonce par un professionnel formé avec soutien immédiat ; parcours pluridisciplinaire ; attitude non directive, sans jugement ; ne pas présumer du choix, même pour une anomalie létale, et soutenir pleinement la poursuite de la grossesse ; suivi organisé après une interruption.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) renseigné(e); Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) = oui; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) renseigné(e); Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) ≥ 22 weeks; **toutes** les conditions suivantes :; Anomalie fœtale incompatible avec la survie (`fetal_anomaly_lethal`) renseigné(e); Anomalie fœtale incompatible avec la survie (`fetal_anomaly_lethal`) = oui)* : Interruption à partir de 22 SA, anomalie incompatible avec la survie : fœticide proposé, une interruption sans fœticide peut être préférée ; plan d'accouchement discuté.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) renseigné(e); Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) = oui; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) renseigné(e); Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) ≥ 22 weeks)* : Interruption à partir de 22 SA : fœticide proposé systématiquement ; sans fœticide, une naissance vivante est possible et l'enfant doit recevoir les soins adaptés.
>
> *Branche (si **toutes** les conditions suivantes :; **toutes** les conditions suivantes :; Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) renseigné(e); Interruption de grossesse pour anomalie fœtale décidée (`termination_for_fetal_anomaly_decided`) = oui; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) renseigné(e); Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) < 22 weeks)* : Interruption avant 22 SA : naissance vivante très rare mais possible, à expliquer au couple ; équipe formée.

**Sources citées :**
- `RCOG-TOPFA-2010-R02` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « A robust management pathway must be in place to ensure that appropriate information and support are available. For most major fetal abnormalities, referral to a doctor with expertise in fetal medicine is recommended (section 6). »
- `RCOG-TOPFA-2010-R03` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « All practitioners performing fetal anomaly ultrasound screening should be trained to impart information about abnormal findings to women and a health professional should be available to provide immediate support to the woman and her partner (section 6). »
- `RCOG-TOPFA-2010-R04` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « Optimal care for women after a diagnosis of fetal abnormality relies on a multidisciplinary approach. Those involved should be clear about their own roles and should ensure that the woman is carefully guided along a planned care pathway by fully briefed and supportive staff (section 6). »
- `RCOG-TOPFA-2010-R05` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « All staff involved in the care of a woman or couple facing a possible termination of pregnancy must adopt a non-directive, non-judgemental and supportive approach (section 6). »
- `RCOG-TOPFA-2010-R06` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « It should not be assumed that, even in the presence of an obviously fatal fetal condition such as anencephaly, a woman will choose to have a termination. A decision to decline the offer of termination must be fully supported (section 6). »
- `RCOG-TOPFA-2010-R10` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « After a termination for fetal abnormality, well-organised follow-up care is essential (section 6). »
- `RCOG-TOPFA-2010-R08` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « Live birth becomes increasingly common after 22 weeks of gestation and, when a decision has been reached to terminate the pregnancy for a fetal abnormality after 21+6 weeks, feticide should be routinely offered. Where the fetal abnormality is not compatible with survival, termination of pregnancy without prior feticide may be preferred by some women. In such cases, the delivery management should be discussed and planned with the parents and all health professionals involved and a written care plan agreed before the termination takes place (section 8). »
- `RCOG-TOPFA-2010-R09` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « Where the fetal abnormality is not lethal and termination of pregnancy is being undertaken after 21+6 weeks of gestation, failure to perform feticide could result in live birth and survival, an outcome that contradicts the intention of the abortion. In such situations, the child should receive the neonatal support and intensive care that is in the child’s best interest and its condition managed within published guidance for neonatal practice. A fetus born alive with abnormalities incompatible with life should be managed to maintain comfort and dignity during terminal care (section 8). »
- `RCOG-TOPFA-2010-R07` (RCOG, Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales (Report of a Working Party) (2010), p. 9 (pages du PDF), recommandation) : « Live birth following termination of pregnancy before 21+6 weeks of gestation is very uncommon. Nevertheless, women and their partners should be counselled about this unlikely possibility and staff should be trained to deal with this eventuality (section 8). »

**Notes d'interprétation :** Terme en semaines révolues ; décision d'interruption saisie par le médecin.

**Limites :** RCOG 2010 (interruption de grossesse pour anomalie fœtale, cadre britannique) ; en France, l'IMG relève d'un CPDPN et du cadre légal français, non encodés ; aucune dose.

**Cas de test embarqués :** 23 SA décidée → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `fetal_anomaly_diagnosed`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 67. `OB-IU-PNA-001` — Pyélonéphrite gravidique : avis obstétrical, ECBU, C3G parentérale en probabiliste (ciprofloxacine si allergie aux bêtalactamines) ; signes de gravité : comme en population générale (SPILF 2018)

Recommandation · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (infections urinaires) · fichier `infections.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Pyélonéphrite suspectée (appréciation du médecin) (`pyelonephritis_suspected`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `qsofa_score` ≥ 2 points — « qSOFA ≥ 2 »

**Message affiché :**
> Pyélonéphrite gravidique : avis obstétrical systématique, hospitalisation initiale fréquente ; ECBU systématique avant l'antibiothérapie, réévaluée selon l'antibiogramme ; sans signe de gravité, C3G parentérale en probabiliste, en évitant le cotrimoxazole au relais les deux premiers mois de grossesse.
>
> *Branche (si **au moins une** des conditions suivantes :; Choc septique (`septic_shock`) = oui; Score qSOFA (`qsofa_score`) ≥ 2 points)* : Signes de gravité : antibiothérapie comparable à la population générale (bithérapie bêtalactamine et aminoside ; carbapénème en cas de choc septique) ; hémocultures, NFS, CRP, urée, créatininémie.
>
> *Branche (si Allergie aux bêtalactamines (`betalactam_allergy`) = oui)* : Allergie aux bêtalactamines : ciprofloxacine en alternative.
>
> *Branche (si Allergie aux bêtalactamines (`betalactam_allergy`) = non)* : Sans signe de gravité : C3G parentérale en probabiliste.

**Sources citées :**
- `SPILF-IU-2018-R049` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 27, p. 28 (pages du PDF), Grade C ; Niveau de preuve IV, recommandation) : « L’antibiothérapie des PNA gravidiques sans signe de gravité fait appel en probabiliste à une C3G parentérale [81], la ciprofloxacine peut être une alternative en cas d’allergie aux bêtalactamines avec une stratégie de relais cherchant ici à éviter, pour les deux premiers mois de grossesse, le cotrimoxazole (SMX-TMP) (IV-C). »
- `SPILF-IU-2018-R018` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 22 (pages du PDF), Grade C ; Niveau de preuve IV ; Niveau de preuve II, recommandation) : « Dans tous les cas une BU est conseillée (IV-C) et l’ECBU doit être systématique (II-C). »
- `SPILF-IU-2018-R020` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 22 (pages du PDF), Grade B ; Niveau de preuve II, recommandation) : « Dès l’ECBU réalisé, une antibiothérapie probabiliste est instaurée, à réévaluer dès que possible selon les résultats de l’antibiogramme (II-B) [51]. »
- `SPILF-IU-2018-R050` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 28 (pages du PDF), Accord professionnel, recommandation) : « L’antibiothérapie des PNA gravidiques avec signe de gravité ou documentée à E-BLSE est comparable à celle décrite en population générale (accord professionnel). »
- `SPILF-IU-2018-R033` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 25 (pages du PDF), Grade B ; Niveau de preuve II, recommandation) : « Pour tous les cas de PNA grave, une bithérapie associant une β-lactamine avec aminoside est recommandée (bactéricidie rapide, synergie avec la β-lactamine associée, forte concentration intrarénale) (II-B) [66–68]. »
- `SPILF-IU-2018-R034` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 25 (pages du PDF), Grade C ; Niveau de preuve IV, recommandation) : « Le choix de la β-lactamine dépend de l’appréciation du risque d’infection à E-BLSE et de critères de gravité : • les patientes présentant des éléments de gravité du sepsis (qSOFA ≥ 2, anciennement sepsis sévère) sans choc septique, ou devant bénéficier d’un geste urologique, et n’ayant aucun antécédent d’IU ou de colonisation à E-BLSE dans les 6 mois, relèvent d’une C3G (céfotaxime ou ceftriaxone) associée à l’amikacine (cet aminoside étant à forte probabilité de couvrir une éventuelle E-BLSE non prédite par l’anamnèse alors que la C3G est le plus souvent inefficace) (IV-C). »
- `SPILF-IU-2018-R037` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 26 (pages du PDF), Accord professionnel, recommandation) : « Au regard de l’extrême gravité du choc septique, il est recommandé ici d’avoir recours aux carbapénèmes (accord professionnel). »
- `SPILF-IU-2018-R031` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 24 (pages du PDF), Grade C ; Niveau de preuve IV, recommandation) : « Hémocultures, NFS, CRP, urée, créatininémie sont ici systématiques (IV-C). »
- `SPILF-IU-2018-MC11` (SPILF, Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte (2018), p. 28 (pages du PDF), encadré) : « SPILF 2018 - Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte - 2.7. Infections urinaires gravidiques > 2.7.3. Pyélonéphrite gravidique - Messages clés (encadré, page 28). Messages clés • avis obstétrical systématique et hospitalisation initiale fréquente. • traitement globalement comparable à celui des PNA à risque de complication. »

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que l'allergie aux antibiotiques n'est pas documentée. Signes de gravité : qSOFA ≥ 2 ou choc septique (critères de la source pour la population générale) ; le sepsis maternel a sa propre règle (OB-SEPSIS-001).

**Limites :** SPILF 2018 (infections urinaires communautaires de l'adulte, section grossesse) et HAS 2016 (suivi de grossesse) ; décision du médecin. Molécules citées par la source ; posologies : seulement celles que la source imprime (durées), jamais calculées par le moteur.

**Cas de test embarqués :** PNA sans gravité → remplie ; pas de PNA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `pyelonephritis_suspected`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 68. `OB-MAP-CERCL-URG-001` — Col dilaté avec membranes exposées non rompues entre 16+0 et 27+6 SA : cerclage en urgence à envisager, jamais en cas d'infection, de saignement actif ou de contractions (NICE NG25)

Recommandation · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 16 et 27 weeks

**Se déclenche si :**
- Col dilaté avec membranes exposées non rompues (`dilated_cervix_exposed_membranes`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `ga_completed_weeks` entre 16 et 27 weeks — « between 16+0 and 27+6 weeks »

**Message affiché :**
> Col dilaté avec membranes exposées non rompues : discuter un cerclage en urgence avec un obstétricien senior et un pédiatre senior, en tenant compte du terme (bénéfice probablement plus grand aux termes précoces) et de la dilatation ; informer des risques et de l'objectif (retarder la naissance) ; plan d'ablation du fil documenté.
>
> *Branche (si **au moins une** des conditions suivantes :; Signes d'infection (appréciation clinique) (`intrauterine_infection_signs`) = oui; Saignement vaginal (avec ou sans caillots) (`vaginal_bleeding`) = oui; Contractions utérines (`uterine_contractions`) = oui)* : Signes d'infection, saignement vaginal actif ou contractions : ne pas proposer de cerclage en urgence.
>
> *Branche (si **toutes** les conditions suivantes :; Signes d'infection (appréciation clinique) (`intrauterine_infection_signs`) = non; Saignement vaginal (avec ou sans caillots) (`vaginal_bleeding`) = non; Contractions utérines (`uterine_contractions`) = non)* : Aucune des contre-indications de la source : envisager le cerclage en urgence.

**Sources citées :**
- `NICE-NG25-2022-1.6.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 11, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider emergency cervical cerclage for women between 16+0 and 27+6 weeks of pregnancy with a dilated cervix and exposed, unruptured fetal membranes. Also: • take into account gestational age (being aware that the benefits are likely to be greater for earlier gestations) and the extent of cervical dilatation • discuss with a consultant obstetrician and consultant paediatrician. »
- `NICE-NG25-2022-1.6.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 11, p. 12, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If emergency cervical cerclage is being considered, explain to the woman (and their family members or carers, as appropriate): • about the risks of the procedure • that it aims to delay the birth, and so increase the likelihood of the baby surviving and of reducing serious neonatal morbidity »
- `NICE-NG25-2022-1.6.4` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 12, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If emergency cervical cerclage is used, ensure that a plan is made and documented for removal of the suture. »
- `NICE-NG25-2022-1.6.1` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 11, Négative - formulation NICE « do not offer », recommandation) : « Do not offer emergency cervical cerclage to women with: • signs of infection, or • active vaginal bleeding, or • uterine contractions. »

**Notes d'interprétation :** Les trois contre-indications de la source sont vérifiées avant de proposer le geste.

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** sans contre-indication → remplie ; au-delà de 27+6 → non applicable

**Données depuis le dossier de l'application :** partielle (manquent : `dilated_cervix_exposed_membranes`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 69. `OB-MAP-CORT-001` — Corticothérapie anténatale : à discuter de 22+0 à 23+6 SA, à proposer de 24+0 à 33+6 SA, à envisager de 34+0 à 35+6 SA (travail prématuré, naissance prématurée programmée ou rupture prématurée des membranes) (NICE NG25)

Recommandation · gravité **élevée** · priorité 64 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - **au moins une** des conditions suivantes :
    - Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin (`preterm_labour_status`) ∈ {suspecte, diagnostique, etabli}
    - Naissance prématurée programmée (`planned_preterm_birth`) = oui
    - Rupture prématurée des membranes avant terme (P-PROM) retenue (`pprom`) = oui
  - **PAS** :
    - Corticothérapie anténatale administrée (`antenatal_corticosteroids_given`) = oui
  - **au moins une** des conditions suivantes :
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 22 et 23 weeks
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 33 weeks
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 34 et 35 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_completed_weeks` entre 22 et 23 weeks — « between 22+0 and 23+6 weeks »
- `ga_completed_weeks` entre 24 et 33 weeks — « between 24+0 and 33+6 weeks »
- `ga_completed_weeks` entre 34 et 35 weeks — « between 34+0 and 35+6 weeks »
- `ga_completed_weeks` entre 24 et 33 weeks — « between 24+0 and 33+6 weeks »
- `ga_completed_weeks` entre 34 et 35 weeks — « between 34+0 and 35+6 weeks »
- `ga_completed_weeks` entre 22 et 23 weeks — « between 22+0 and 23+6 weeks »

**Message affiché :**
> Corticothérapie anténatale : discuter les bénéfices et les risques avec la femme ; diabète : se reporter aux recommandations propres au diabète pendant la grossesse.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 33 weeks)* : 24+0 à 33+6 SA : proposer la corticothérapie anténatale.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 34 et 35 weeks)* : 34+0 à 35+6 SA : envisager la corticothérapie anténatale.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 22 et 23 weeks)* : 22+0 à 23+6 SA : discuter la corticothérapie avec la femme et l'équipe pluridisciplinaire selon sa situation.

**Sources citées :**
- `NICE-NG25-2022-1.9.6` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 16, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider », recommandation) : « When offering or considering maternal corticosteroids, discuss the benefits and risks with the woman (and her family members or carers, as appropriate). »
- `NICE-NG25-2022-1.9.7` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For guidance on the use of corticosteroids in people with diabetes, see NICE's guideline on diabetes in pregnancy. »
- `NICE-NG25-2022-1.9.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 16, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer maternal corticosteroids to women between 24+0 and 33+6 weeks of pregnancy who are in suspected, diagnosed or established preterm labour, are having a planned preterm birth or have P-PROM. »
- `NICE-NG25-2022-1.9.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 16, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider maternal corticosteroids for women between 34+0 and 35+6 weeks of pregnancy who are in suspected, diagnosed or established preterm labour, are having a planned preterm birth or have P-PROM. »
- `NICE-NG25-2022-1.9.1` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women between 22+0 and 23+6 weeks of pregnancy who are in suspected or established preterm labour, are having a planned preterm birth or have P-PROM (see the section on diagnosing P-PROM), discuss with the woman (and her family members or carers, as appropriate) and the multidisciplinary team the use of maternal corticosteroids in the context of her individual circumstances. »

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que la contre-indication à la corticothérapie anténatale n'est pas documentée. La source ne donne ni la molécule ni la dose. Règles voisines : OB-RCIU-CORT-001 (RCIU) et OB-DPG-CORTICO-001 (diabète).

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 28 SA, travail suspecté → remplie ; déjà reçue → non remplie ; 37 SA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `antenatal_corticosteroids_given`, `planned_preterm_birth`, `pprom`, `preterm_labour_status`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 70. `OB-MAP-DIAG-001` — Travail prématuré suspecté, membranes intactes : traitement d'emblée jusqu'à 29+6 SA ; à partir de 30+0 SA, longueur cervicale (≤ 15 mm) ou à défaut fibronectine fœtale (> 50 ng/mL) (NICE NG25)

Recommandation · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin (`preterm_labour_status`) ∈ {suspecte}
  - Rupture prématurée des membranes avant terme (P-PROM) retenue (`pprom`) = non

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` < 30 weeks — « 30+0 weeks pregnant or more »
- `cervical_length_mm` ≤ 15 mm — « cervical length is 15 mm or less »
- `cervical_length_mm` > 15 mm — « cervical length is more than 15 mm »
- `fetal_fibronectin_ng_ml` > 50 ng/mL — « concentration more than 50 ng/ml »
- `fetal_fibronectin_ng_ml` ≤ 50 ng/mL — « concentration 50 ng/ml or less »

**Message affiché :**
> Travail prématuré suspecté, membranes intactes : évaluation clinique (anamnèse, constantes, examen au spéculum puis toucher si la dilatation ne peut être appréciée ; prélèvement pour fibronectine avant tout toucher) ; ne pas associer longueur cervicale et fibronectine pour le diagnostic.
>
> *Branche (si Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 30 weeks)* : Jusqu'à 29+6 SA : traiter le travail prématuré (tocolyse et corticoïdes) sans examen complémentaire.
>
> *Branche (si **toutes** les conditions suivantes :; Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) renseigné(e); Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) ≤ 15 mm)* : Longueur cervicale ≤ 15 mm : travail prématuré diagnostiqué, traitement (tocolyse et corticoïdes).
>
> *Branche (si **toutes** les conditions suivantes :; Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) renseigné(e); Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) > 15 mm)* : Longueur cervicale > 15 mm : travail prématuré peu probable ; rechercher un autre diagnostic, discuter retour à domicile ou surveillance, revenir si les symptômes persistent ou récidivent.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) renseigné(e); Fibronectine fœtale (ng/mL) (`fetal_fibronectin_ng_ml`) renseigné(e); Fibronectine fœtale (ng/mL) (`fetal_fibronectin_ng_ml`) > 50 ng/mL)* : Fibronectine fœtale > 50 ng/mL : travail prématuré diagnostiqué, traitement.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) renseigné(e); Fibronectine fœtale (ng/mL) (`fetal_fibronectin_ng_ml`) renseigné(e); Fibronectine fœtale (ng/mL) (`fetal_fibronectin_ng_ml`) ≤ 50 ng/mL)* : Fibronectine fœtale ≤ 50 ng/mL : travail prématuré peu probable ; autre diagnostic, retour à domicile ou surveillance discutés.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; Longueur cervicale à l'échographie endovaginale (mm) (`cervical_length_mm`) renseigné(e); **PAS** :; Fibronectine fœtale (ng/mL) (`fetal_fibronectin_ng_ml`) renseigné(e))* : À partir de 30+0 SA : envisager la longueur cervicale (ou à défaut la fibronectine) ; sans l'un ou l'autre pour écarter le travail prématuré, traiter comme un travail prématuré diagnostiqué.

**Sources citées :**
- `NICE-NG25-2022-1.7.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 12, p. 13, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer a clinical assessment to women reporting symptoms of preterm labour who have intact membranes. This should include: • clinical history taking • the observations described for the initial assessment of labour in NICE's guideline on intrapartum care • a speculum examination (followed by a digital vaginal examination if the extent of cervical dilatation cannot be assessed; be aware that if a swab for fetal fibronectin testing is anticipated [see recommendation 1.7.5] the swab should be taken before any digital vaginal examination). »
- `NICE-NG25-2022-1.7.7` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 14, Négative - formulation NICE « do not use », recommandation) : « Do not use transvaginal ultrasound measurement of cervical length and fetal fibronectin testing in combination to diagnose preterm labour. »
- `NICE-NG25-2022-1.7.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 13, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If the clinical assessment suggests that the woman is in suspected preterm labour and she is 29+6 weeks pregnant or less, advise treatment for preterm labour as described in the sections on tocolysis and maternal corticosteroids. »
- `NICE-NG25-2022-1.7.4` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 13, Conditionnelle - formulation NICE « consider » (bénéfice moins certain) ; contient aussi « offer », recommandation) : « If the clinical assessment suggests that the woman is in suspected preterm labour and she is 30+0 weeks pregnant or more, consider transvaginal ultrasound measurement of cervical length as a diagnostic test to determine likelihood of birth within 48 hours. Act on the results as follows: • if cervical length is more than 15 mm, explain to the woman that it is unlikely to be preterm labour and: － think about alternative diagnoses － discuss with her the benefits and risks of going home compared with continued monitoring and treatment in hospital － advise her that if she does decide to go home, she should return if symptoms suggestive of preterm labour persist or recur • if cervical length is 15 […] »
- `NICE-NG25-2022-1.7.5` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 13, p. 14, Conditionnelle - formulation NICE « consider » (bénéfice moins certain) ; contient aussi « offer », recommandation) : « Consider fetal fibronectin testing as a diagnostic test to determine likelihood of birth within 48 hours for women who are 30+0 weeks pregnant or more if transvaginal ultrasound measurement of cervical length is indicated, but is not available or not acceptable. Act on the results as follows: • if fetal fibronectin testing is negative (concentration 50 ng/ml or less), explain to the woman that it is unlikely she is in preterm labour and: － think about alternative diagnoses － discuss with her the benefits and risks of going home compared with continued monitoring and treatment in hospital － advise her that if she decides to go home, she should return if symptoms suggestive of preterm labour p […] »
- `NICE-NG25-2022-1.7.6` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 14, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If a woman in suspected preterm labour who is 30+0 weeks pregnant or more does not have transvaginal ultrasound measurement of cervical length or fetal fibronectin testing to exclude preterm labour, offer treatment consistent with her being in diagnosed preterm labour (see the sections on tocolysis and maternal corticosteroids). »

**Notes d'interprétation :** Mesure de la longueur cervicale par un professionnel formé à l'échographie endovaginale.

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 28 SA → remplie ; RPM → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `pprom`, `preterm_labour_status`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 71. `OB-MAP-MGSO4-001` — Sulfate de magnésium pour la neuroprotection fœtale (travail prématuré établi ou naissance programmée dans les 24 heures) : à discuter à 23 SA, à proposer de 24+0 à 29+6 SA, à envisager de 30+0 à 33+6 SA (NICE NG25)

Recommandation · gravité **élevée** · priorité 66 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - **au moins une** des conditions suivantes :
    - Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin (`preterm_labour_status`) ∈ {etabli}
    - Naissance prématurée programmée dans les 24 heures (`planned_preterm_birth_within_24h`) = oui
  - **au moins une** des conditions suivantes :
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 23 et 23 weeks
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 29 weeks
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 30 et 33 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_completed_weeks` entre 23 et 23 weeks — « between 23+0 and 23+6 weeks »
- `ga_completed_weeks` entre 24 et 29 weeks — « between 24+0 and 29+6 weeks »
- `ga_completed_weeks` entre 30 et 33 weeks — « between 30+0 and 33+6 weeks »
- `ga_completed_weeks` entre 24 et 29 weeks — « between 24+0 and 29+6 weeks »
- `ga_completed_weeks` entre 30 et 33 weeks — « between 30+0 and 33+6 weeks »
- `ga_completed_weeks` entre 23 et 23 weeks — « between 23+0 and 23+6 weeks »

**Message affiché :**
> Sulfate de magnésium intraveineux pour la neuroprotection du nouveau-né ; surveiller les signes cliniques de toxicité au moins toutes les 4 heures (pouls, pression artérielle, fréquence respiratoire, réflexes ostéotendineux) ; oligurie ou insuffisance rénale : surveillance plus fréquente, réduire ou arrêter la perfusion.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 29 weeks)* : 24+0 à 29+6 SA : proposer le sulfate de magnésium.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 30 et 33 weeks)* : 30+0 à 33+6 SA : envisager le sulfate de magnésium.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 23 et 23 weeks)* : 23+0 à 23+6 SA : discuter le sulfate de magnésium avec la femme selon sa situation.

**Sources citées :**
- `NICE-NG25-2022-1.10.4` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 18, Recommandation NICE - verbe « give » (force non qualifiée par la convention offer/consider), recommandation) : « Give a 4 g intravenous bolus of magnesium sulfate over 15 minutes, followed by an intravenous infusion of 1 g per hour until the birth or for 24 hours (whichever is sooner). »
- `NICE-NG25-2022-1.10.5` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women on magnesium sulfate, monitor for clinical signs of magnesium toxicity at least every 4 hours by recording pulse, blood pressure, respiratory rate and deep tendon (for example, patellar) reflexes. »
- `NICE-NG25-2022-1.10.6` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman has or develops oliguria or other evidence of renal failure: • monitor more frequently for magnesium toxicity • reduce or stop the dose of magnesium sulfate. »
- `NICE-NG25-2022-1.10.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 17, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer intravenous magnesium sulfate for neuroprotection of the baby to women between 24+0 and 29+6 weeks of pregnancy who are: • in established preterm labour, or • having a planned preterm birth within 24 hours. »
- `NICE-NG25-2022-1.10.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 17, p. 18, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider intravenous magnesium sulfate for neuroprotection of the baby for women between 30+0 and 33+6 weeks of pregnancy who are: • in established preterm labour, or • having a planned preterm birth within 24 hours. »
- `NICE-NG25-2022-1.10.1` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 17, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For women between 23+0 and 23+6 weeks of pregnancy who are in established preterm labour or having a planned preterm birth within 24 hours, discuss with the woman (and her family members or carers, as appropriate) the use of intravenous magnesium sulfate for neuroprotection of the baby, in the context of her individual circumstances. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-MAP-MGSO4-001` (validated) : « Give a 4 g intravenous bolus of magnesium sulfate over 15 minutes, followed by an intravenous infusion of 1 g per hour until the birth or for 24 hours (whichever is sooner). » (NICE-NG25-2022-1.10.4)

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que la contre-indication au sulfate de magnésium n'est pas documentée. La pré-éclampsie a ses propres règles (sulfate de magnésium d'autre indication).

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 27 SA, travail établi → remplie ; 35 SA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `planned_preterm_birth_within_24h`, `preterm_labour_status`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 72. `OB-MAP-TOCO-001` — Tocolyse, membranes intactes : nifédipine à envisager de 24+0 à 25+6 SA et à proposer de 26+0 à 33+6 SA ; antagoniste de l'ocytocine si nifédipine contre-indiquée ; pas de bêtamimétiques (NICE NG25)

Recommandation · gravité **élevée** · priorité 62 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin (`preterm_labour_status`) ∈ {suspecte, diagnostique}
  - Rupture prématurée des membranes avant terme (P-PROM) retenue (`pprom`) = non
  - **au moins une** des conditions suivantes :
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 25 weeks
    - Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 26 et 33 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_completed_weeks` entre 24 et 25 weeks — « between 24+0 and 25+6 weeks »
- `ga_completed_weeks` entre 26 et 33 weeks — « between 26+0 and 33+6 weeks »
- `ga_completed_weeks` entre 26 et 33 weeks — « between 26+0 and 33+6 weeks »
- `ga_completed_weeks` entre 24 et 25 weeks — « between 24+0 and 25+6 weeks »

**Message affiché :**
> Décision de tocolyse selon : travail suspecté ou diagnostiqué, éléments cliniques la contre-indiquant (saignement, infection…), terme, bénéfice attendu des corticoïdes, disponibilité d'un niveau de soins néonatals adapté (transfert), préférence de la femme. Ne pas proposer de bêtamimétiques.
>
> *Branche (si Nifédipine contre-indiquée (vérification du médecin) (`nifedipine_contraindicated`) = oui)* : Nifédipine contre-indiquée : proposer un antagoniste des récepteurs de l'ocytocine.
>
> *Branche (si Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 26 et 33 weeks)* : 26+0 à 33+6 SA : proposer la nifédipine.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines révolues, dérivé) (`ga_completed_weeks`) entre 24 et 25 weeks; Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin (`preterm_labour_status`) ∈ {suspecte})* : 24+0 à 25+6 SA, travail suspecté : envisager la nifédipine.

**Sources citées :**
- `NICE-NG25-2022-1.8.1` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 14, p. 15, Recommandation NICE - verbe « take » (force non qualifiée par la convention offer/consider), recommandation) : « Take the following factors into account when making a decision about whether to start tocolysis: • whether the woman is in suspected or diagnosed preterm labour • other clinical features (for example, bleeding or infection) that may suggest that stopping labour is contraindicated • gestational age at presentation • likely benefit of maternal corticosteroids (see the section on maternal corticosteroids) • availability of an appropriate level of neonatal care (if there is need for transfer to another unit). See also NHS England's guidance on saving babies' lives care bundle version 2 (recommendation 5.9). • the preference of the woman. »
- `NICE-NG25-2022-1.8.5` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 15, Négative - formulation NICE « do not offer », recommandation) : « Do not offer betamimetics for tocolysis. »
- `NICE-NG25-2022-1.8.4` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 15, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If nifedipine is contraindicated, offer oxytocin receptor antagonists for tocolysis. »
- `NICE-NG25-2022-1.8.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 15, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer nifedipine for tocolysis to women between 26+0 and 33+6 weeks of pregnancy who have intact membranes and are in suspected or diagnosed preterm labour. In November 2015, this was an off-label use of nifedipine. See NICE's information on prescribing medicines. »
- `NICE-NG25-2022-1.8.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 15, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider nifedipine for tocolysis for women between 24+0 and 25+6 weeks of pregnancy who have intact membranes and are in suspected preterm labour. In November 2015, this was an off-label use of nifedipine. See NICE's information on prescribing medicines. »

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que la contre-indication à la nifédipine n'est pas documentée. Usage hors AMM de la nifédipine selon la source (novembre 2015). La source ne donne aucune posologie de tocolytique.

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** 30 SA → remplie ; 34 SA → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `pprom`, `preterm_labour_status`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 73. `OB-MFIU-ACC-001` — Mort fœtale : naissance sans délai si risque de CIVD ou risque vital maternel, sinon délai selon le souhait de la patiente ; voie basse privilégiée, y compris en cas d'utérus cicatriciel ; mifépristone 24 h avant le misoprostol (CNGOF 2024)

Recommandation · gravité **élevée** · priorité 67 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (mort fœtale) · fichier `mort_foetale.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Mort fœtale dans la grossesse actuelle (`stillbirth_current`) = oui

**Message affiché :**
> Mort fœtale, accouchement : retour à domicile possible avant le déclenchement si la patiente le souhaite et sans risque vital maternel ; mifépristone au moins 24 heures avant la prostaglandine (informer d'un début de travail possible) ; pas de dilatateurs osmotiques ; analgésie péridurale dès le début si souhaitée (morphiniques intraveineux en cas de contre-indication) ; rupture de la poche des eaux le plus tôt possible ; césarienne en cas d'urgence vitale maternelle.
>
> *Branche (si **au moins une** des conditions suivantes :; **au moins une** des conditions suivantes :; Hématome rétroplacentaire (suspecté ou confirmé) (`placental_abruption`) = oui; Trouble hypertensif de la grossesse diagnostiqué (population miniPIERS) (`hdp_diagnosis`) = oui; Sepsis maternel (diagnostic du médecin) (`maternal_sepsis`) = oui; Situation à risque vital maternel (`maternal_vital_risk`) = oui)* : Risque de coagulation intravasculaire disséminée (pathologie hypertensive, hématome rétroplacentaire, sepsis) ou risque vital maternel : induire la naissance sans délai ; césarienne à envisager en cas d'urgence vitale maternelle.
>
> *Branche (si Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) = oui)* : Utérus cicatriciel (quel que soit le nombre de cicatrices) : déclenchement préférable à une césarienne programmée dans la majorité des cas, après discussion des bénéfices et des risques ; protocole de misoprostol à dose réduite de 14 à 31 SA.
>
> *Branche (si Antécédent de césarienne (utérus cicatriciel) (`previous_caesarean`) = non)* : Utérus non cicatriciel : voie basse ; délai d'expectative selon le souhait de la patiente ; misoprostol de 14 à 31 SA, méthodes utilisées sur fœtus vivant à partir de 32 SA.

**Sources citées :**
- `CNGOF-MORT-FOETALE-2024-P5.1.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 30 (pages du PDF), Avis d'experts, recommandation) : « En cas de situation à risque de coagulation intravasculaire disséminée (pathologie hypertensive, hématome rétroplacentaire ou sepsis) ou à risque vital maternel, il est proposé d’induire la naissance sans délai. Dans les autres situations, il est proposé de prendre en compte le souhait de la patiente pour déterminer le délai d’expectative. Le retour à domicile est possible si souhaité. »
- `CNGOF-MORT-FOETALE-2024-P5.1.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 30 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale, il est proposé de privilégier la voie basse en cas d’utérus non cicatriciel. En cas d’utérus cicatriciel, quel que soit le nombre de cicatrices utérines, le déclenchement du travail paraı̂t préférable à une césarienne programmée dans la majorité des cas. Dans tous les cas, en cas d’urgence vitale maternelle, une césarienne doit être envisagée. »
- `CNGOF-MORT-FOETALE-2024-R5.1.3.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 32 (pages du PDF), Recommandation faible (GRADE) ; Qualité de la preuve : basse (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de prescrire un traitement par mifépristone 200 mg au moins 24 heures avant de débuter la prise de prostaglandine pour réduire le délai déclenchement—accouchement. »
- `CNGOF-MORT-FOETALE-2024-R5.1.3.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 31 (pages du PDF), Recommandation faible (GRADE) ; Qualité de la preuve : modérée (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de ne pas utiliser de façon concomitante les dilatateurs osmotiques et une prostaglandine. »
- `CNGOF-MORT-FOETALE-2024-P5.1.6` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 35 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale, le groupe d’experts propose la prise en charge suivante : - Une possibilité de retour à domicile avant le déclenchement, si celui-ci est souhaité par la patiente et en l’absence de situation à risque vital maternel. - La prise de 200 mg de mifépristone au moins 24 h avant le début du déclenchement. La patiente doit être informée de la possibilité de début de travail après la prise de ce traitement. - L’utilisation de dilatateurs osmotiques n’a pas démontré son efﬁcacité dans la prise en charge des morts fœtales et n’est donc pas proposée. - Une analgésie périmédullaire dès le début du déclenchement si la patiente le souhaite, ou une analgésie par morphiniques intravein […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-MFIU-MIFE-001` (validated) : « En cas de mort fœtale, il est recommandé de prescrire un traitement par mifépristone 200 mg au moins 24 heures avant de débuter la prise de prostaglandine pour réduire le délai déclenchement—accouchement. » (CNGOF-MORT-FOETALE-2024-R5.1.3.2)
- `DOSE-MFIU-MISO-001` (validated) : « En cas d’utérus non cicatriciel : - Entre 14 et 31 SA : Un déclenchement par misoprostol 400 µg toutes les 4 h par voie orale ou vaginale. - À partir de 32 SA : Les méthodes de déclenchement utilisées sur fœtus vivant sont possibles. En cas de déclenchement par misoprostol, la dose maximale préconisée est de 200 µg toutes les 4 h. » (CNGOF-MORT-FOETALE-2024-P5.1.6)
- `DOSE-MFIU-MISO-CIC-001` (validated) : « En cas d’utérus unicicatriciel : - La tentative de voie basse est à privilégier dans la majorité des cas après discussion avec la patiente sur la balance bénéﬁces/risques entre les deux voies d’accouchement (voie basse ou césarienne). - Entre 14 et 31 SA : Un déclenchement par misoprostol 200 µg toutes les 4 h par voie orale ou vaginale, sans dépasser la dose de 600 µg/24 h. - À partir de 32 SA : Les méthodes de déclenchement utilisées sur fœtus vivant sont possibles. - En cas d’utérus multicicatriciel : - La voie basse doit être privilégiée dans la majorité des cas. - Si celle-ci est choisie, le même protocole que pour l’utérus unicicatriciel pourra s’appliquer. » (CNGOF-MORT-FOETALE-2024-P5.1.6)

**Divergences entre sources :** NICE NG207 (règle OB-DECL-MFIU-001) : dinoprostone et misoprostol contre-indiqués par leur AMM en cas d'utérus cicatriciel ; CNGOF 2024 : en cas d'utérus cicatriciel, le déclenchement paraît préférable à une césarienne programmée dans la majorité des cas, avec un protocole de misoprostol à dose réduite de 14 à 31 SA.

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que l'antécédent de césarienne n'est pas documenté (protocole différent en cas d'utérus cicatriciel). Mort d'un seul jumeau : règle propre.

**Limites :** CNGOF 2024 (mort fœtale, recommandations pour la pratique clinique) ; décision du médecin et souhait des parents. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** sans risque de CIVD → remplie ; pas de mort fœtale → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 74. `OB-MFIU-BILAN-001` — Mort fœtale : bilan étiologique (examen, échographie, Kleihauer, RAI, anticorps antiphospholipides, génétique par puce à ADN, examen fœtopathologique et placentaire) ; bilan d'hémostase si HRP, pathologie hypertensive ou sepsis (CNGOF 2024)

Recommandation · gravité **élevée** · priorité 66 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (mort fœtale) · fichier `mort_foetale.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Mort fœtale dans la grossesse actuelle (`stillbirth_current`) = oui

**Message affiché :**
> Mort fœtale, bilan étiologique : interrogatoire et examen physique ; échographie (présentation, liquide amniotique, placenta, hématome rétroplacentaire) ; test de Kleihauer et recherche d'agglutinines irrégulières systématiques ; anticorps antiphospholipides ; selon le contexte, bilan infectieux, recherche d'un diabète, bilan thyroïdien, acides biliaires ; bilan génétique fœtal par analyse chromosomique sur puce à ADN (prélèvement sur la face fœtale du placenta) ; examen externe fœtal, examen fœtopathologique et examen anatomopathologique du placenta ; thrombophilie constitutionnelle seulement en cas d'antécédent personnel ou familial thromboembolique ; consultation de synthèse ensuite.
>
> *Branche (si **au moins une** des conditions suivantes :; Hématome rétroplacentaire (suspecté ou confirmé) (`placental_abruption`) = oui; Trouble hypertensif de la grossesse diagnostiqué (population miniPIERS) (`hdp_diagnosis`) = oui; Sepsis maternel (diagnostic du médecin) (`maternal_sepsis`) = oui)* : Hématome rétroplacentaire, pathologie hypertensive ou sepsis : bilan d'hémostase (plaquettes, TP, TCA, fibrinogène) à la recherche d'une coagulation intravasculaire disséminée.
>
> *Branche (si **toutes** les conditions suivantes :; Hématome rétroplacentaire (suspecté ou confirmé) (`placental_abruption`) = non; Trouble hypertensif de la grossesse diagnostiqué (population miniPIERS) (`hdp_diagnosis`) = non; Sepsis maternel (diagnostic du médecin) (`maternal_sepsis`) = non)* : Sans hématome rétroplacentaire, pathologie hypertensive ni sepsis : pas d'indication de bilan d'hémostase posée par la source.

**Sources citées :**
- `CNGOF-MORT-FOETALE-2024-P4.2.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 20 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale, il est proposé qu’un interrogatoire systématique associé à un examen physique soit conduit aﬁn d’orienter le bilan étiologique. »
- `CNGOF-MORT-FOETALE-2024-P4.2.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 20 (pages du PDF), Avis d'experts, recommandation) : « Lors du diagnostic de mort fœtale, il est proposé de réaliser un examen échographique qui peut se limiter à la vériﬁcation de la présentation fœtale, de la quantité de liquide amniotique, de la localisation placentaire et à la recherche d’un hématome rétroplacentaire. »
- `CNGOF-MORT-FOETALE-2024-P4.2.8` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 27 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale, il est proposé de réaliser systématiquement un test de Kleihauer et la recherche d’agglutinines irrégulières. Selon le contexte clinique et échographique, on pourra réaliser un bilan infectieux (sérologies et prélèvements bactériologiques ou virologiques selon le contexte), la recherche d’un diabète, un bilan thyroı̈dien et/ ou un dosage d’acides biliaires. »
- `CNGOF-MORT-FOETALE-2024-P4.2.4` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 22 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé de rechercher des anticorps antiphospholipides en cas de mort fœtale. La recherche de thrombophilies constitutionnelles classiques doit être réservée aux cas des femmes présentant des antécédents personnels ou familiaux d’évènements thromboemboliques. »
- `CNGOF-MORT-FOETALE-2024-R4.3.2.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 21 (pages du PDF), Recommandation forte (GRADE) ; Qualité de la preuve : basse (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de proposer un bilan génétique fœtal aﬁn de contribuer à en déterminer la cause. »
- `CNGOF-MORT-FOETALE-2024-R4.2.3.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 21 (pages du PDF), Recommandation forte (GRADE) ; Qualité de la preuve : modérée (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de réaliser une analyse chromosomique par puce à ADN plutôt qu’un caryotype conventionnel aﬁn d’identiﬁer plus fréquemment une anomalie potentiellement causale. »
- `CNGOF-MORT-FOETALE-2024-P4.2.3.3` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 22 (pages du PDF), Avis d'experts, recommandation) : « En cas de mort fœtale, il est proposé de privilégier un prélèvement postnatal à visée génétique sur la face fœtale placentaire. »
- `CNGOF-MORT-FOETALE-2024-P4.2.5.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 24 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé qu’un examen externe fœtal soit systématiquement proposé en cas de mort fœtale. Au mieux, un examen externe sera réalisé par un médecin fœtopathologiste, et si cela n’est pas possible, par un professionnel de santé en salle de naissance à l’aide de la ﬁche standardisée. En cas de doute sur le sexe fœtal, il est proposé de ne pas faire ﬁgurer le sexe sur l’acte de naissance et d’attendre le résultat de l’examen fœtopathologique ou génétique s’ils sont réalisés. »
- `CNGOF-MORT-FOETALE-2024-R4.2.5.2` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 24 (pages du PDF), Recommandation forte (GRADE) ; Qualité de la preuve : modérée (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de proposer un examen fœtopathologique aﬁn de contribuer à en déterminer la cause. »
- `CNGOF-MORT-FOETALE-2024-R4.2.6` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 25 (pages du PDF), Recommandation forte (GRADE) ; Qualité de la preuve : modérée (GRADE), recommandation) : « En cas de mort fœtale, il est recommandé de réaliser un examen anatomopathologique placentaire aﬁn d’en déterminer la cause. »
- `CNGOF-MORT-FOETALE-2024-P4.2.10` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 29 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé de réaliser une consultation de synthèse dans les suites d’une mort fœtale ayant pour objectifs : • d’évaluer l’état physique et psychologique des parents ; • de restituer les résultats des bilans prescrits ; • de discuter la cause de la mort fœtale ; • d’informer sur la surveillance pour une future grossesse (risque de récurrence et prise en charge). »
- `CNGOF-MORT-FOETALE-2024-P4.1` (CNGOF, Mort fœtale : consensus formalisé d'experts du Collège national des gynécologues-obstétriciens français (2024), p. 19 (pages du PDF), Avis d'experts, recommandation) : « Il est proposé de réaliser un bilan d’hémostase (numération plaquettaire, TP, TCA et un dosage du ﬁbrinogène plasmatique) lors du diagnostic de mort fœtale dans les contextes d’hématome rétroplacentaire, de pathologie hypertensive ou de sepsis aﬁn de rechercher une coagulation intravasculaire disséminée. »

**Notes d'interprétation :** Mort d'un seul jumeau : règle propre (OB-MFIU-GEM-001), ne pas cocher « mort fœtale » (incohérence signalée). La sérologie syphilitique a sa règle (OB-SYPH-MFIU-001).

**Limites :** CNGOF 2024 (mort fœtale, recommandations pour la pratique clinique) ; décision du médecin et souhait des parents. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** HRP → remplie ; pas de mort fœtale → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 75. `OB-MTEV-IMC50-001` — IMC ≥ 50 kg/m² à la déclaration : thromboprophylaxie par HBPM à proposer (RCOG, position 2026)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-05 · domaine obstetrique (maladie thromboembolique veineuse) · fichier `obstetrique.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- IMC à la déclaration de grossesse (booking) (`bmi_booking`) ≥ 50 kg/m2

**Seuils et ancrage mot pour mot dans la source :**
- `bmi_booking` ≥ 50 kg/m2 — « BMI of 50 kg/m2 or more »

**Message affiché :**
> Recommandation de la source applicable. Traitement médicamenteux : vérification des contre-indications obligatoire avant toute décision du médecin ; aucune dose n'est proposée par le moteur.

**Sources citées :**
- `RCOG-GTG37A-PS-R1` (RCOG, Green-top Guideline No. 37a Reducing the Risk of Venous Thromboembolism During Pregnancy and the Puerperium - Position Statement (2026), p. 1, Position statement RCOG (non gradée), seuil et recommandation) : « Women with a booking BMI of 50 kg/m2 or more should be offered low molecular weight heparin (LMWH) thromboprophylaxis during pregnancy and for 6 weeks postpartum, in line with the NHS England MCB. »
- `RCOG-GTG37A-PS-RA6` (RCOG, Green-top Guideline No. 37a Reducing the Risk of Venous Thromboembolism During Pregnancy and the Puerperium - Position Statement (2026), p. 3, Position statement RCOG (non gradée), risque hémorragique identifié) : « For patients with an identified bleeding risk, the balance of risks of bleeding and thrombosis should be discussed in consultation with a haematologist with expertise in thrombosis and bleeding in pregnancy. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-MTEV-HBPM-001` (validated) : « Weight | Enoxaparin | Dalteparin | Tinzaparin (75 u/kg/day) < 100 kg | 40 mg daily | 5000 units daily | 4500 units daily 100–129 kg | 60 mg daily* | 7500 units daily | 7000 units daily* 130–169 kg | 80 mg daily* | 10 000 units daily | 9000 units daily* 170+ kg | 0.6 mg/kg/day* | 75 u/kg/day | 75 u/kg/day* * May be given in two divided doses » (RCOG-GTG37A-PS-K02)

**Notes d'interprétation :** Utilise l'IMC de la déclaration (bmi_booking), pas l'IMC actuel.

**Limites :** Position statement RCOG alignée sur le NHS England Maternal Care Bundle (contexte britannique).

**Cas de test embarqués :** limite exacte 50 → remplie ; négatif 49,9 → non remplie ; IMC de déclaration manquant → indéterminée

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 76. `OB-OPIOID-001` — Trouble de l'usage des opioïdes pendant la grossesse : traitement agoniste opioïde plutôt que sevrage ; surveillance du nouveau-né (syndrome de sevrage néonatal) (ACOG 2017)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (addictions) · fichier `addictions_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Trouble de l'usage des opioïdes (`opioid_use_disorder`) = oui

**Message affiché :**
> Trouble de l'usage des opioïdes pendant la grossesse : traitement agoniste opioïde recommandé, préférable au sevrage sous surveillance (rechutes fréquentes) ; suivi du nouveau-né par un pédiatre pour le syndrome de sevrage néonatal ; avant toute prescription d'opioïdes, vérifier l'indication et les antécédents ; la grossesse ne doit pas empêcher de traiter une douleur aiguë.

**Sources citées :**
- `ACOG-CO-711-2017-R05` (ACOG, Opioid Use and Opioid Use Disorder in Pregnancy (Committee Opinion No. 711) (2017), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « For pregnant women with an opioid use disorder, opioid agonist pharmacotherapy is the recommended therapy and is preferable to medically supervised withdrawal because withdrawal is associated with high relapse rates, which lead to worse outcomes. More research is needed to assess the safety (particularly regarding maternal relapse), efficacy, and long-term outcomes of medically supervised withdrawal. »
- `ACOG-CO-711-2017-R06` (ACOG, Opioid Use and Opioid Use Disorder in Pregnancy (Committee Opinion No. 711) (2017), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « Infants born to women who used opioids during pregnancy should be monitored by a pediatric care provider for neonatal abstinence syndrome, a drug withdrawal syndrome that opioid-exposed neonates may experience shortly after birth. »
- `ACOG-CO-711-2017-R08` (ACOG, Opioid Use and Opioid Use Disorder in Pregnancy (Committee Opinion No. 711) (2017), p. 2, Non graduée (ACOG Committee Opinion), recommandation) : « Before prescribing opioids for their patients, obstetrician–gynecologists and other health care providers should ensure that opioids are appropriately indicated; discuss the risks and benefits of opioid use and review treatment goals; and take a thorough history of substance use and review the Prescription Drug Monitoring Program to determine whether patients have received prior opioid prescriptions. »
- `ACOG-CO-711-2017-R10` (ACOG, Opioid Use and Opioid Use Disorder in Pregnancy (Committee Opinion No. 711) (2017), p. 3, Non graduée (ACOG Committee Opinion), recommandation) : « Finally, a cautious approach to prescribing opioids should be balanced with the need to address pain in the pregnant woman. Pregnancy should not be a reason to avoid treating acute pain because of concern for opioid misuse or NAS. »

**Notes d'interprétation :** Diagnostic saisi par le médecin ; certains énoncés ACOG CO 711 de la base sont mal extraits (colonnes mêlées) et ne sont pas cités.

**Limites :** ACOG CO 711 (2017) ; aucune RPC française dans la base ; prise en charge avec une équipe d'addictologie ; aucune dose.

**Cas de test embarqués :** TUO → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `opioid_use_disorder`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 77. `OB-PIG-PEC-001` — Cholestase gravidique : prise en charge selon le pic d'acides biliaires (19-39 : naissance programmée à 40 SA à discuter ; 40-99 : à 38-39 SA ; ≥ 100 : à 35-36 SA et monitorage continu) ; pas d'acide ursodésoxycholique systématique (RCOG GTG 43)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (cholestase gravidique) · fichier `cholestase.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Cholestase intrahépatique gravidique retenue (`icp_diagnosed`) = oui
  - Acides biliaires totaux, pic (dosage aléatoire, µmol/L) (`bile_acids_peak_umol_l`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `bile_acids_peak_umol_l` ≥ 100 µmol/L — « peak bile acids 100 micromol/L or more »
- `bile_acids_peak_umol_l` ≥ 40 µmol/L — « peak bile acids 40–99 micromol/L »
- `bile_acids_peak_umol_l` ≥ 19 µmol/L — « peak bile acids 19–39 micromol/L »

**Message affiché :**
> Cholestase gravidique : suivi dans une maternité avec obstétricien ; bilan hépatique et acides biliaires à 1 semaine puis selon la situation ; surveillance de la pression artérielle, des urines et dépistage du diabète gestationnel ; surveillance des mouvements fœtaux (consulter en cas d'inquiétude), l'échographie et l'enregistrement du RCF ne prédisant pas la mort fœtale ; aucun traitement n'améliore l'issue de la grossesse ; émollients et antihistaminique le soir pour le prurit ; pas d'acide ursodésoxycholique en routine ; vitamine K seulement si stéatorrhée ou TP anormal ; comorbidités (diabète gestationnel, pré-éclampsie, grossesse multiple) : risque accru, à intégrer dans la date de naissance ; voie d'accouchement et analgésie habituelles.
>
> *Branche (si Acides biliaires totaux, pic (dosage aléatoire, µmol/L) (`bile_acids_peak_umol_l`) ≥ 100 µmol/L)* : Cholestase sévère (pic ≥ 100 µmol/L) : risque de mort fœtale supérieur au risque de base ; naissance programmée à 35-36 SA à envisager ; monitorage fœtal continu pendant le travail.
>
> *Branche (si Acides biliaires totaux, pic (dosage aléatoire, µmol/L) (`bile_acids_peak_umol_l`) ≥ 40 µmol/L)* : Cholestase modérée (pic 40-99 µmol/L) sans autre facteur de risque : risque comparable au risque de base jusqu'à 38-39 SA ; naissance programmée à 38-39 SA à envisager.
>
> *Branche (si Acides biliaires totaux, pic (dosage aléatoire, µmol/L) (`bile_acids_peak_umol_l`) ≥ 19 µmol/L)* : Cholestase légère (pic 19-39 µmol/L) sans autre facteur de risque : risque comparable au risque de base ; naissance programmée à 40 SA ou suivi habituel.

**Sources citées :**
- `RCOG-GTG43-2022-R016` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 8, Point de bonne pratique ✓ (RCOG, good practice point) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Review women with ICP within a consultant-led maternity unit »
- `RCOG-GTG43-2022-R017` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 8, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « For women with ICP, consider repeating liver function tests and bile acids after 1 week, and then determine frequency on an individual basis »
- `RCOG-GTG43-2022-R009` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 5, Grade B (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Women with ICP may have a higher chance of developing pre-eclampsia or gestational diabetes. They should have blood pressure and urine monitoring, and testing for gestational diabetes according to national guidance »
- `RCOG-GTG43-2022-R019` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 8, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women with ICP to monitor fetal movements and present for immediate assessment at their local maternity unit if they have any concerns »
- `RCOG-GTG43-2022-R018` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 8, Grade D (RCOG) ; Evidence quality 3 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Clinicians should be aware that fetal ultrasound and/or cardiotocography (CTG) do not predict or prevent stillbirth in ICP »
- `RCOG-GTG43-2022-R020` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 9, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women that there are no treatments that improve pregnancy outcome (or raised bile acid concentrations) and treatments to improve maternal itching are of limited benefit »
- `RCOG-GTG43-2022-R021` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 9, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider topical emollients such as aqueous cream (with or without menthol added) to ameliorate skin symptoms »
- `RCOG-GTG43-2022-R022` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 9, Point de bonne pratique ✓ (RCOG, good practice point) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider antihistamine agents, such as chlorphenamine, particularly at night although the effectiveness of this treatment is uncertain in women with ICP »
- `RCOG-GTG43-2022-R023` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 9, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Do not routinely offer ursodeoxycholic acid for the purpose of reducing adverse perinatal outcomes in women with ICP »
- `RCOG-GTG43-2022-R025` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 10, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider maternal vitamin K treatment only if there appears to be reduced absorption of dietary fats (e.g. presence of steatorrhoea) and/or evidence of abnormal prothrombin time if coagulation studies are performed »
- `RCOG-GTG43-2022-R011` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 6, Grade D (RCOG) ; Evidence quality 2+ to 2– (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women with ICP that the presence of risk factors or co-morbidities (such as gestational diabetes and/or pre-eclampsia and/or multifetal pregnancy) appear to increase the risk of stillbirth and may influence decision-making around timing of planned birth »
- `RCOG-GTG43-2022-R029` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 11, Grade C (RCOG) ; Evidence quality 2+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women that the presence of co-morbidities (such as gestational diabetes, pre-eclampsia, multifetal pregnancy) appear to increase the risk of stillbirth and may influence decision-making around timing of planned birth »
- `RCOG-GTG43-2022-R030` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 11, Grade D (RCOG) ; Evidence quality 2+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women that ICP in itself does not impact their choice around mode of birth and that these decisions should be based on usual obstetric practice for that woman »
- `RCOG-GTG43-2022-R032` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 12, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Offer women with uncomplicated ICP standard analgesia and anaesthesia options for birth »
- `RCOG-GTG43-2022-R010` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 6, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Advise women with isolated ICP and a singleton pregnancy that the risk of stillbirth only increases above population rate once their serum bile acid concentration is 100 micromol/L or more: • In women with peak bile acids 19–39 micromol/L and no other risk factors, advise them that the risk of stillbirth is similar to the background risk. • In women with peak bile acids 40–99 micromol/L and no other risk factors, advise them that the risk of stillbirth is similar to the background risk until 38–39 weeks' gestation. • In women with peak bile acids 100 micromol/L or more, advise them that the risk of stillbirth is higher than the background risk »
- `RCOG-GTG43-2022-R028` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 11, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider planned birth at 35–36 weeks' gestation in women with severe ICP with peak bile acids 100 micromol/L or more; advise them that the risk of stillbirth is higher than the background risk »
- `RCOG-GTG43-2022-R031` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 12, Grade D (RCOG) ; Evidence quality 4 (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « • Offer continuous electronic fetal monitoring (CEFM) to women with peak bile acids 100 micromol/L or more. • There is insufficient evidence for or against CEFM in women with peak bile acids below 100 micromol/L. A shared decision can be made based on co-morbidities and preferences. Advise women that the presence of risk factors (such as gestational diabetes, pre-eclampsia, multifetal pregnancy) appear to increase the risk of adverse perinatal outcomes and that these conditions themselves may necessitate monitoring during birth or in conjunction with ICP may influence decision-making around monitoring in labour. Advise women that meconium-stained liquor is more common in moderate and severe  […] »
- `RCOG-GTG43-2022-R027` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 11, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider planned birth at 38–39 weeks' gestation in women with moderate ICP with peak bile acids 40–99 micromol/L and no other risk factors; advise them that the overall risk of stillbirth is similar to the background risk until 38–39 weeks' gestation »
- `RCOG-GTG43-2022-R026` (RCOG, Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (2022), p. 10, Grade A (RCOG) ; Evidence quality 1+ (classification des niveaux de preuve SIGN imprimée dans l'annexe du guideline), recommandation) : « Consider options of planned birth by 40 weeks' gestation or ongoing antenatal care according to national guidance in women with mild ICP (peak bile acids 19–39 micromol/L) and no other risk factors; advise women that the risk of stillbirth is similar to the background risk »

**Notes d'interprétation :** Pic d'acides biliaires saisi en µmol/L ; seuils de la source (19, 40, 100) inclus.

**Limites :** RCOG GTG 43 (2022, cholestase intrahépatique gravidique) ; décision partagée ; aucune RPC française sur ce thème dans la base ; la source ne donne aucune dose.

**Cas de test embarqués :** acides biliaires 120 → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `bile_acids_peak_umol_l`, `icp_diagnosed`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 78. `OB-PP-PERINEE-001` — Cicatrisation périnéale du post-partum : questionner à chaque contact, hygiène, examen si inquiétude ; désunion de la plaie : avis spécialisé le jour même (NICE NG194)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (post-partum) · fichier `post_partum.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- Désunion de la plaie périnéale ou problème de cicatrisation persistant (`perineal_wound_breakdown`) = oui

**Message affiché :**
> Désunion de la plaie périnéale ou problème de cicatrisation persistant : orientation urgente vers les services de maternité spécialisés, le jour même en cas de désunion ; hygiène périnéale (douche quotidienne, changes fréquents, lavage des mains) ; antalgie compatible avec l'allaitement ; une douleur périnéale qui persiste ou s'aggrave peut s'associer à une dépression et à des difficultés psychosexuelles (facteurs de risque : épisiotomie ou déchirure, extraction instrumentale, infection ou désunion, accouchement vécu comme traumatique).

**Sources citées :**
- `NICE-NG194-2026-1.2.20` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If the perineal wound breaks down or there are ongoing healing concerns, refer the woman urgently to specialist maternity services (to be seen the same day in the case of a perineal wound breakdown). »
- `NICE-NG194-2026-1.2.15` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 17, p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « At each postnatal contact, as part of assessing perineal wound healing, ask the woman if she has any concerns and ask about: • pain not resolving or worsening • increasing need for pain relief • discharge that has a strong or unpleasant smell • swelling • wound breakdown. »
- `NICE-NG194-2026-1.2.16` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, Recommandation NICE - verbe « advise » (force non qualifiée par la convention offer/consider), recommandation) : « Advise the woman about the importance of good perineal hygiene, including daily showering of the perineum, frequent changing of sanitary pads, and hand washing before and after doing this. »
- `NICE-NG194-2026-1.2.18` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If the woman or the healthcare professional has concerns about perineal healing or if the woman asks for reassurance, offer or arrange an examination of the perineum by a midwife or a doctor. »
- `NICE-NG194-2026-1.2.19` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If needed, discuss available pain relief options, taking into account if the woman is breastfeeding. »
- `NICE-NG194-2026-1.2.21` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Be aware that perineal pain that persists or gets worse within the first few weeks after the birth may be associated with symptoms of depression, long-term perineal pain, problems with daily functioning and psychosexual difficulties. »
- `NICE-NG194-2026-1.2.22` (NICE, Postnatal care (NICE guideline NG194) (2026), p. 18, p. 19, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Be aware of the following risk factors for persistent postnatal perineal pain: • episiotomy, or labial or perineal tear • assisted vaginal birth • wound infection or breakdown • birth experienced as traumatic. »

**Notes d'interprétation :** Les lésions du sphincter anal ont leurs règles (OB-PER-LOSA-*).

**Limites :** NICE NG194 (2026, soins postnatals) ; organisation britannique (sage-femme, visiteuse de santé) adaptée au contexte local ; les recommandations OMS post-partum 2022 de la base ne sont pas encodées dans ce lot.

**Cas de test embarqués :** désunion → remplie ; cicatrisation normale → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `perineal_wound_breakdown`, `phase`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 79. `OB-PSY-MED-001` — Psychotropes avant, pendant et après la grossesse : seuil de prescription plus élevé, molécule au profil le moins risqué, dose minimale efficace, monothérapie ; valproate et carbamazépine à éviter ; lithium sous surveillance (NICE CG192)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (santé mentale périnatale) · fichier `sante_mentale_perinatale.json`

**S'applique si :**
- **au moins une** des conditions suivantes :
  - `phase` (variable inconnue) = antenatal
  - `phase` (variable inconnue) = postnatal
  - Consultation préconceptionnelle (projet de grossesse) (`preconception_context`) = oui

**Se déclenche si :**
- Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) renseigné(e)

**Message affiché :**
> Psychotropes en période périnatale : discuter le seuil plus élevé des traitements médicamenteux et l'intérêt d'une intervention psychologique ; si un traitement est nécessaire, avis spécialisé, molécule au profil de risque le plus bas, dose minimale efficace (une dose infra-thérapeutique expose aussi le fœtus), une seule molécule si possible ; exposition tératogène au premier trimestre : confirmer la grossesse, expliquer que l'arrêt n'efface pas le risque, proposer le dépistage des anomalies fœtales ; examen néonatal complet si traitement pendant la grossesse ; surveiller le bébé si traitement pendant l'allaitement ; arrêt décidé par la femme : discuter les risques et renforcer la surveillance.
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {valproate})* : Valproate : ne pas le prescrire pour un trouble psychique chez une femme en âge de procréer qui envisage une grossesse, est enceinte ou envisage d'allaiter ; projet de grossesse : arrêt progressif ; grossesse : arrêt (malformations et troubles du neurodéveloppement).
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {carbamazepine})* : Carbamazépine : ne pas la prescrire pour un trouble psychique en cas de projet de grossesse, de grossesse ou d'allaitement ; si elle est déjà prise, discuter l'arrêt ; allaitement non encouragé.
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {lithium})* : Lithium : seulement si les antipsychotiques ont échoué ; risque de malformation cardiaque au premier trimestre ; grossesse chez une femme stable : arrêt progressif sur 4 semaines à envisager (risque de rechute, surtout après l'accouchement) ; si poursuivi : lithiémie toutes les 4 semaines puis chaque semaine à partir de la 36e semaine, hydratation, accouchement à l'hôpital, arrêt pendant le travail et lithiémie 12 heures après la dernière prise ; allaitement non encouragé.
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {lamotrigine})* : Lamotrigine : dosages fréquents avant, pendant et après la grossesse (taux très variables).
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {benzodiazepine})* : Benzodiazépines : seulement pour l'anxiété ou l'agitation sévère de courte durée ; arrêt progressif à envisager en cas de projet de grossesse, de grossesse ou d'allaitement.
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {antipsychotique})* : Antipsychotique : poursuivre si la femme est stable et à risque de rechute ; conseils alimentaires et surveillance de la prise de poids ; HGPO pour dépister un diabète gestationnel ; pas de forme retard sauf bonne réponse et antécédent de mauvaise observance ; prolactine à doser en cas de projet de grossesse sous antipsychotique hyperprolactinémiant.
>
> *Branche (si Psychotrope en cours ou envisagé (antidépresseur tricyclique, ISRS ou IRSN ; antipsychotique ; lithium ; valproate ; carbamazépine ; lamotrigine ; benzodiazépine) (`psychotropic_drug`) ∈ {antidepresseur})* : Antidépresseur (tricyclique, ISRS, IRSN) : tenir compte de la réponse antérieure, du terme (risque d'hémorragie du post-partum avec ISRS et IRSN le mois précédant l'accouchement), des données de sécurité (cardiopathies, hypertension pulmonaire persistante du nouveau-né) et, en cas d'allaitement, de l'incertitude sur la sécurité pour le bébé.

**Sources citées :**
- `NICE-CG192-2020-1.4.10` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 11, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Before starting any treatment in pregnancy and the postnatal period, discuss with the woman the higher threshold for pharmacological interventions arising from the changing risk‑benefit ratio for psychotropic medication at this time and the likely benefits of a psychological intervention. »
- `NICE-CG192-2020-1.4.12` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 11, p. 12, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « When psychotropic medication is started in pregnancy and the postnatal period, consider seeking advice, preferably from a specialist in perinatal mental health, and: • choose the drug with the lowest risk profile for the woman, fetus and baby, taking into account a woman's previous response to medication • use the lowest effective dose (this is particularly important when the risks of adverse effects to the woman, fetus and baby may be dose related), but note that sub‑therapeutic doses may also expose the fetus to risks and not treat the mental health problem effectively • use a single drug, if possible, in preference to 2 or more drugs • take into account that dosages may need to be adjuste […] »
- `NICE-CG192-2020-1.4.15` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 13, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « If a pregnant woman has taken psychotropic medication with known teratogenic risk at any time in the first trimester: • confirm the pregnancy as soon as possible • explain that stopping or switching the medication after pregnancy is confirmed may not remove the risk of fetal malformations • offer screening for fetal abnormalities and counselling about continuing the pregnancy • explain the need for additional monitoring and the risks to the fetus if she continues to take the medication. Seek advice from a specialist if there is uncertainty about the risks associated with specific drugs. »
- `NICE-CG192-2020-1.9.2` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 31, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman has taken psychotropic medication during pregnancy, carry out a full neonatal assessment of the newborn baby, bearing in mind: • the variation in the onset of adverse effects of psychotropic medication • the need for further monitoring • the need to inform relevant healthcare professionals and the woman and her partner, family or carer of any further monitoring, particularly if the woman has been discharged early. »
- `NICE-CG192-2020-1.9.11` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 33, p. 34, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman is taking psychotropic medication while breastfeeding, monitor the baby for adverse effects. »
- `NICE-CG192-2020-1.4.13` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 12, Recommandation NICE - verbe « ensure » (force non qualifiée par la convention offer/consider), recommandation) : « When a woman with severe mental illness decides to stop psychotropic medication in pregnancy and the postnatal period, discuss with her: • her reasons for doing so • the possibility of: － restarting the medication － switching to other medication － having a psychological intervention • increasing the level of monitoring and support. Ensure she knows about any risks to herself, the fetus or baby when stopping medication. »
- `NICE-CG192-2020-1.4.14` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 12, p. 13, Recommandation NICE - verbe « ensure » (force non qualifiée par la convention offer/consider), recommandation) : « When a woman with depression or an anxiety disorder decides to stop taking psychotropic medication in pregnancy and the postnatal period, discuss with her: • her reasons for doing so • the possibility of: － having a psychological intervention － restarting the medication if the depression or anxiety disorder is or has been severe and there has been a previous good response to treatment － switching to other medication • increasing the level of monitoring and support while she is not taking any medication. Ensure she knows about any risks to herself, the fetus or baby when stopping medication. »
- `NICE-CG192-2020-1.4.27` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, p. 16, Négative - formulation NICE « do not offer » ; contient aussi « consider », recommandation) : « Do not offer valproate for acute or long‑term treatment of a mental health problem in women or girls who are planning a pregnancy, pregnant or considering breastfeeding. Valproate must not be used in girls and women unless alternative treatments are not suitable and the pregnancy prevention programme is in place. See the MHRA safety advice on valproate use by women and girls and valproate use in people younger than 55 years. »
- `NICE-CG192-2020-1.4.28` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 16, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman or girl is already taking valproate and is planning a pregnancy, advise her to gradually stop the drug because of the risk of fetal malformations and adverse neurodevelopment outcomes after any exposure in pregnancy. See the MHRA safety advice on valproate use by women and girls. »
- `NICE-CG192-2020-1.4.29` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 16, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman or girl is already taking valproate and becomes pregnant, stop the drug because of the risk of fetal malformations and adverse neurodevelopmental outcomes. See the MHRA safety advice on valproate use by women and girls. »
- `NICE-CG192-2020-1.2.3` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 7, Négative - formulation NICE « do not offer », recommandation) : « Do not offer valproate for acute or long‑term treatment of a mental health problem in women or girls of childbearing potential (including young girls who are likely to need treatment into their childbearing years), unless other options are ineffective or not tolerated and the pregnancy prevention programme is in place. See the MHRA safety advice on valproate use by women and girls and valproate use in people younger than 55 years. »
- `NICE-CG192-2020-1.4.30` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 16, Négative - formulation NICE « do not offer » ; contient aussi « consider », recommandation) : « Do not offer carbamazepine to treat a mental health problem in women who are planning a pregnancy, pregnant or considering breastfeeding. »
- `NICE-CG192-2020-1.4.31` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman is already taking carbamazepine and is planning a pregnancy or becomes pregnant, discuss with the woman the possibility of stopping the drug (because of the risk of adverse drug interactions and fetal malformations). Follow the MHRA safety advice on anti-epileptic drugs in pregnancy. »
- `NICE-CG192-2020-1.9.8` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 33, Recommandation NICE - verbe « encourage » (force non qualifiée par la convention offer/consider), recommandation) : « Encourage women with a mental health problem to breastfeed, unless they are taking carbamazepine, clozapine or lithium (valproate is not recommended to treat a mental health problem in women or girls of childbearing potential – see the MHRA safety advice on valproate use by women and girls and valproate use in people younger than 55 years). However, support each woman in the choice of feeding method that best suits her and her family. »
- `NICE-CG192-2020-1.4.33` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 17, Négative - formulation NICE « do not offer », recommandation) : « Do not offer lithium to women who are planning a pregnancy or pregnant, unless antipsychotic medication has not been effective. In December 2014, this was an off-label use of lithium. See NICE's information on prescribing medicines. »
- `NICE-CG192-2020-1.4.34` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 17, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If antipsychotic medication has not been effective and lithium is offered to a woman who is planning a pregnancy or pregnant, ensure: • the woman knows that there is a risk of fetal heart malformations when lithium is taken in the first trimester, but the size of the risk is uncertain • the woman knows that lithium levels may be high in breast milk with a risk of toxicity for the baby • lithium levels are monitored more frequently throughout pregnancy and the postnatal period. »
- `NICE-CG192-2020-1.4.35` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 17, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If a woman taking lithium becomes pregnant, consider stopping the drug gradually over 4 weeks if she is well. Explain to her that: • stopping medication may not remove the risk of fetal heart malformations • there is a risk of relapse, particularly in the postnatal period, if she has bipolar disorder. »
- `NICE-CG192-2020-1.4.36` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 17, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « If a woman taking lithium becomes pregnant and is not well or is at high risk of relapse, consider: • switching gradually to an antipsychotic or • stopping lithium and restarting it in the second trimester (if the woman is not planning to breastfeed and her symptoms have responded better to lithium than to other drugs in the past) or • continuing with lithium if she is at high risk of relapse and an antipsychotic is unlikely to be effective. »
- `NICE-CG192-2020-1.4.37` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 18, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman continues taking lithium during pregnancy: • check plasma lithium levels every 4 weeks, then weekly from the 36th week • adjust the dose to keep plasma lithium levels in the woman's therapeutic range • ensure the woman maintains an adequate fluid balance • ensure the woman gives birth in hospital • ensure monitoring by the obstetric team when labour starts, including checking plasma lithium levels and fluid balance because of the risk of dehydration and lithium toxicity • stop lithium during labour and check plasma lithium levels 12 hours after her last dose. »
- `NICE-CG192-2020-1.4.32` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 16, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman is taking lamotrigine, check lamotrigine levels frequently before pregnancy, during pregnancy and into the postnatal period because they vary substantially at these times. Follow the MHRA safety advice on anti-epileptic drugs in pregnancy. »
- `NICE-CG192-2020-1.4.18` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 14, Négative - formulation NICE « do not offer », recommandation) : « Do not offer benzodiazepines to women in pregnancy and the postnatal period except for the short‑term treatment of severe anxiety and agitation. »
- `NICE-CG192-2020-1.4.19` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 14, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider gradually stopping benzodiazepines in women who are planning a pregnancy, pregnant or considering breastfeeding. »
- `NICE-CG192-2020-1.4.23` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a pregnant woman is stable on an antipsychotic and likely to relapse without medication, advise her to continue the antipsychotic. »
- `NICE-CG192-2020-1.4.20` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « When assessing the risks and benefits of antipsychotic medication for a pregnant woman, take into account risk factors for gestational diabetes and excessive weight gain. In December 2014, this was an off-label use of antipsychotic medication. See NICE's information on prescribing medicines. »
- `NICE-CG192-2020-1.4.24` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Recommandation NICE - verbe « advise » (force non qualifiée par la convention offer/consider), recommandation) : « Advise pregnant women taking antipsychotic medication about diet and monitor for excessive weight gain, in line with the NICE guideline on weight management before, during and after pregnancy. »
- `NICE-CG192-2020-1.4.25` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Monitor for gestational diabetes in pregnant women taking antipsychotic medication in line with the NICE guideline on diabetes in pregnancy and offer an oral glucose tolerance test. »
- `NICE-CG192-2020-1.4.26` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Négative - formulation NICE « do not offer » ; contient aussi « consider », recommandation) : « Do not offer depot antipsychotics to a woman who is planning a pregnancy, pregnant or considering breastfeeding, unless she is responding well to a depot and has a previous history of non‑adherence with oral medication. »
- `NICE-CG192-2020-1.4.22` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 15, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Measure prolactin levels in women who are taking prolactin‑raising antipsychotic medication and planning a pregnancy, because raised prolactin levels reduce the chances of conception. If prolactin levels are raised, consider a prolactin‑sparing antipsychotic. »
- `NICE-CG192-2020-1.4.16` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 13, p. 14, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « When choosing a tricyclic antidepressant (TCA), selective serotonin reuptake inhibitor (SSRI) or (serotonin‑) noradrenaline reuptake inhibitor [(S)NRI], take into account: • the woman's previous response to these drugs • the stage of pregnancy (for example, see the MHRA's drug safety update on SSRI/SNRI antidepressant medicines: for information on a small increased risk of postpartum haemorrhage with SSRI and SNRI antidepressant medicines when used in the month before delivery) • what is known about the reproductive safety of these drugs (for example, the risk of fetal cardiac abnormalities and persistent pulmonary hypertension in the newborn baby) • the uncertainty about whether any increas […] »
- `NICE-CG192-2020-1.4.17` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 14, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « When assessing the risks and benefits of TCAs, SSRIs or (S)NRIs for a woman who is considering breastfeeding, take into account: • the benefits of breastfeeding for the woman and baby • the uncertainty about the safety of these drugs for the breastfeeding baby • the risks associated with switching from or stopping a previously effective medication. Seek advice from a specialist (preferably from a specialist perinatal mental health service) if there is uncertainty about specific drugs. See also the UK Drugs in Lactation Advisory Service for information on the use of specific drugs. »
- `NICE-CG192-2020-1.9.9` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 33, Recommandation NICE - verbe « see » (force non qualifiée par la convention offer/consider), recommandation) : « When assessing the risks and benefits of TCAs, SSRIs or (S)NRIs for women who are breastfeeding, take into account: • the limited data about the safety of these drugs and • the risks associated with switching from a previously effective medication. Seek advice from a specialist (preferably from a specialist perinatal mental health service) if needed for specific drugs. See also the UK Drugs in Lactation Advisory Service for information on the use of specific drugs. »

**Notes d'interprétation :** Molécule saisie par le médecin.

**Limites :** NICE CG192 (santé mentale anténatale et postnatale, mise à jour 2020) ; décision partagée ; organisation britannique (services de santé mentale périnatale) adaptée au contexte local ; aucune dose de psychotrope dans la source.

**Cas de test embarqués :** lithium → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `phase`, `preconception_context`, `psychotropic_drug`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 80. `OB-PSY-SEVERE-001` — Antécédent de maladie mentale sévère ou antécédent familial de maladie mentale périnatale sévère : orientation vers la psychiatrie périnatale, plan de soins écrit, vigilance pour une psychose du post-partum dans les 2 premières semaines (NICE CG192)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (santé mentale périnatale) · fichier `sante_mentale_perinatale.json`

**S'applique si :**
- **au moins une** des conditions suivantes :
  - `phase` (variable inconnue) = antenatal
  - `phase` (variable inconnue) = postnatal
  - Consultation préconceptionnelle (projet de grossesse) (`preconception_context`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Antécédent ou présence d'une maladie mentale sévère (y compris suivi spécialisé ou hospitalisation psychiatrique) (`severe_mental_illness_history`) = oui
  - Maladie mentale périnatale sévère chez une apparentée du premier degré (mère, sœur, fille) (`family_history_severe_perinatal_mental_illness`) = oui

**Message affiché :**
> Maladie mentale sévère actuelle ou passée : orientation vers un service de psychiatrie (de préférence périnatale) pour évaluation et traitement, médecin traitant informé ; conseil préconceptionnel si projet de grossesse ; plan de soins écrit couvrant grossesse, accouchement et post-partum ; après la naissance, réévaluer le traitement psychotrope dès que la femme est stable ; vigilance pour une psychose du post-partum dans les 2 premières semaines (aussi en cas d'antécédent familial au premier degré) ; hospitalisation éventuelle dans une unité mère-bébé.

**Sources citées :**
- `NICE-CG192-2020-1.5.9` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 20, p. 21, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « At a woman's first contact with services in pregnancy and the postnatal period, ask about: • any past or present severe mental illness • past or present treatment by a specialist mental health service, including inpatient care • any severe perinatal mental illness in a first‑degree relative (mother, sister or daughter). »
- `NICE-CG192-2020-1.5.10` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 21, Recommandation NICE - verbe « refer » (force non qualifiée par la convention offer/consider), recommandation) : « Refer to a secondary mental health service (preferably a specialist perinatal mental health service) for assessment and treatment, all women who: • have or are suspected to have severe mental illness • have any history of severe mental illness (during pregnancy or the postnatal period or at any other time). Ensure that the woman's GP knows about the referral. »
- `NICE-CG192-2020-1.4.2` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 9, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « Consider referring a woman to a secondary mental health service (preferably a specialist perinatal mental health service) for preconception counselling if she has a current or past severe mental health problem and is planning a pregnancy. »
- `NICE-CG192-2020-1.6.6` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 23, p. 24, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Professionals in secondary mental health services, including specialist perinatal mental health services, should develop a written care plan in collaboration with a woman who has or has had a severe mental illness. If she agrees, her partner, family or carer should also be involved. The plan should cover pregnancy, childbirth and the postnatal period (including the potential impact of the illness on the baby) and should include: • a clear statement of jointly agreed treatment goals and how outcomes will be routinely monitored • increased contact with and referral to specialist perinatal mental health services • the names and contact details of key professionals. The care plan should be recor […] »
- `NICE-CG192-2020-1.9.1` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 31, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « After childbirth, review and assess the need for starting, restarting or adjusting psychotropic medication as soon as a woman with a past or present severe mental illness is medically stable. »
- `NICE-CG192-2020-1.5.11` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 21, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « If a woman has any past or present severe mental illness or there is a family history of severe perinatal mental illness in a first‑degree relative, be alert for possible symptoms of postpartum psychosis in the first 2 weeks after childbirth. »
- `NICE-CG192-2020-1.10.1` (NICE, Antenatal and postnatal mental health: clinical management and service guidance (NICE clinical guideline CG192) (2020), p. 34, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « Women who need inpatient care for a mental health problem within 12 months of childbirth should normally be admitted to a specialist mother and baby unit, unless there are specific reasons for not doing so. »

**Notes d'interprétation :** Antécédents saisis par le médecin.

**Limites :** NICE CG192 (santé mentale anténatale et postnatale, mise à jour 2020) ; décision partagée ; organisation britannique (services de santé mentale périnatale) adaptée au contexte local ; aucune dose de psychotrope dans la source.

**Cas de test embarqués :** antécédent familial → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `family_history_severe_perinatal_mental_illness`, `phase`, `preconception_context`, `severe_mental_illness_history`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 81. `OB-RCIU-CORT-001` — RCIU avec extraction envisagée avant 34 SA : cure de corticoïdes ; sulfate de magnésium avant 32-33 SA comme pour tout accouchement prématuré (CNGOF 2013)

Recommandation · gravité **élevée** · priorité 62 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (croissance fœtale) · fichier `croissance_foetale.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - RCIU retenu par le médecin (`fgr_diagnosed`) = oui

**Se déclenche si :**
- Extraction fœtale envisagée avant 34 SA (`extraction_considered_before_34`) = oui

**Message affiché :**
> Extraction envisagée avant 34 SA : cure de corticoïdes recommandée ; sulfate de magnésium en cas d'accouchement avant 32-33 SA, sans attitude différente en cas de RCIU. Aucune molécule ni dose proposée par le moteur.

**Sources citées :**
- `CNGOF-RCIU-2013-S069` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 13 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « – Une cure de corticoïdes est recommandée chez les patientes dont le fœtus présente un RCIU et chez qui une extraction fœtale est envisagée avant 34 SA (grade C). »
- `CNGOF-RCIU-2013-S070` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 13 (pages du PDF), Grade A (CNGOF, gradation HAS), recommandation) : « – Il y a une indication à recommander une prescription de sulfate de magnésium en cas d’accouchement prématuré avant 32-33 SA (grade A). »
- `CNGOF-RCIU-2013-S071` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 13 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « Il n’y a pas d’argument pour avoir une attitude différente en cas de RCIU prématuré (grade C). »

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que la contre-indication n'est pas documentée.

**Limites :** CNGOF 2013, RPC « Le retard de croissance intra-utérin » (source française la plus récente de la base ; FIGO 2021 inaccessible) ; décision du médecin et de l'équipe. Aucune molécule nouvelle ni dose proposée par le moteur.

**Cas de test embarqués :** extraction envisagée → remplie ; pas d'extraction envisagée → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `extraction_considered_before_34`, `fgr_diagnosed`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 82. `OB-RCIU-NAISS-001` — RCIU : indications de naissance selon le terme (avant 32 SA : traitement conservateur ; après 32 SA : naissance ou expectative ; diastole nulle ou reverse permanents après 34 SA : accouchement à envisager) (CNGOF 2013)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (croissance fœtale) · fichier `croissance_foetale.json`

**S'applique si :**
- **toutes** les conditions suivantes :
  - Grossesse en cours (`pregnant`) = oui
  - RCIU retenu par le médecin (`fgr_diagnosed`) = oui

**Se déclenche si :**
- Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` < 32 weeks — « Avant 32 SA »
- `ga_weeks` ≥ 34 weeks — « après 34 SA »
- `ga_weeks` ≥ 32 weeks — « Après 32 SA »

**Message affiché :**
> Indications de naissance du RCIU selon le terme, la sévérité et les explorations ; arrêt de croissance isolé (Doppler fœtaux et RCF normaux) : pas en soi une indication d'extraction ; information conjointe obstétrico-pédiatrique du couple.
>
> *Branche (si Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 32 weeks)* : Avant 32 SA : traitement conservateur à envisager même si le Doppler ombilical est pathologique ; accouchement à envisager si les Doppler fœtaux ou le RCF sont anormaux de manière persistante ; la variabilité à court terme peut aider à la décision.
>
> *Branche (si **toutes** les conditions suivantes :; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 34 weeks; Diastole ombilicale nulle ou reverse flow permanents (`umbilical_aredf_persistent`) = oui)* : Après 34 SA, diastole nulle ou reverse flow permanents : accouchement à envisager.
>
> *Branche (si Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 32 weeks)* : Après 32 SA : naissance ou expectative (surveillance ambulatoire possible).

**Sources citées :**
- `CNGOF-RCIU-2013-S077` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 14 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « - Un arrêt de la croissance fœtale isolé (Doppler fœtaux normaux et RCF normal) n’est pas en soi une indication d’extraction fœtale (accord professionnel). »
- `CNGOF-RCIU-2013-S083` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 16 (pages du PDF), Pas de grade : énoncé de niveau de preuve (NP), pas une recommandation ; NP1 (niveau de preuve des données citées dans la phrase), recommandation) : « L’âge gestationnel et le poids sont deux critères pronostiques majeurs (NP1). »
- `CNGOF-RCIU-2013-S084` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 16 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Le poids fœtal estimé et la dynamique de croissance, les Doppler fœtaux, les signes d’hypoxie chronique (hyperéchogénicité intestinale, oligoamnios…) sont autant d’éléments qui doivent être pris en compte (accord professionnel). »
- `CNGOF-RCIU-2013-S087` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 16 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « – La collaboration obstétrico-pédiatrique est essentielle et l’information donnée au couple devra être faite conjointement (accord professionnel). »
- `CNGOF-RCIU-2013-S076` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 14 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « Indications de naissance – Avant 32 SA (Figures 1 et 2) : - L’impact de la prématurité induite est majeur et justifie d’envisager un traitement conservateur même en cas de Doppler ombilical pathologique (grade B). »
- `CNGOF-RCIU-2013-S078` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 15 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « L’accouchement doit être envisagé lorsqu’un de ces deux paramètres est anormal de manière persistante (accord professionnel). »
- `CNGOF-RCIU-2013-S063` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 12 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Cependant, devant le caractère objectif et reproductible de la VCT, celle-ci peut être une aide à la décision d’extraction pour les RCIU < 32 SA (accord professionnel). »
- `CNGOF-RCIU-2013-S080` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 15 (pages du PDF), Grade C (CNGOF, gradation HAS), recommandation) : « - En cas de reverse flow ou de diastole nulle permanente sur le Doppler ombilical après 34 SA, un accouchement devra être envisagé (grade C). »
- `CNGOF-RCIU-2013-S079` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 15 (pages du PDF), Grade B (CNGOF, gradation HAS), recommandation) : « – Après 32 SA : - La naissance ou l’expectative sont deux options possibles (grade B). »
- `CNGOF-RCIU-2013-S081` (CNGOF, Le retard de croissance intra-utérin : recommandations pour la pratique clinique (texte court) (2013), p. 15 (pages du PDF), Accord professionnel (CNGOF, gradation HAS), recommandation) : « Une surveillance en ambulatoire est possible (accord professionnel). »

**Notes d'interprétation :** « Avant 32 SA » : < 32 SA ; « Après 32 SA » : ≥ 32 SA ; « après 34 SA » lu ≥ 34 SA. La branche « après 34 SA » exige la permanence de la diastole nulle ou du reverse flow (« permanente »), donnée saisie par le médecin.

**Limites :** CNGOF 2013, RPC « Le retard de croissance intra-utérin » (source française la plus récente de la base ; FIGO 2021 inaccessible) ; décision du médecin et de l'équipe. Aucune molécule nouvelle ni dose proposée par le moteur.

**Cas de test embarqués :** 30 SA → remplie ; pas de RCIU retenu → non applicable

**Données depuis le dossier de l'application :** partielle (manquent : `fgr_diagnosed`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 83. `OB-RH-ALLO-001` — RAI positive ou allo-immunisation anti-D connue : identification et titrage des anticorps obligatoires ; pas de prophylaxie anti-D en cas d'immunisation anti-D (HAS 2016, NICE)

Recommandation · gravité **élevée** · priorité 58 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (allo-immunisation) · fichier `allo_immunisation.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **au moins une** des conditions suivantes :
  - Recherche d'agglutinines irrégulières (RAI) positive (`rai_positive`) = oui
  - Allo-immunisation anti-D (RH1) connue (`rhd_sensitised`) = oui

**Message affiché :**
> RAI positive : identification et titrage des anticorps obligatoires ; allo-immunisation anti-D connue : la prophylaxie anti-D ne concerne que les femmes non immunisées ; prise en charge spécialisée de l'allo-immunisation.

**Sources citées :**
- `HAS-SUIVI-GROSSESSE-2016-E4-1` (HAS, Suivi et orientation des femmes enceintes en fonction des situations à risque identifiées - Recommandations professionnelles (2016), p. 17 (PDF p. 19), recommandation) : « Examens à prescrire obligatoirement : Glycosurie et protéinurie ; Toxoplasmose et rubéole ; Syphilis ; Groupe sanguin (ABO, phénotypes rhésus complet et Kell) ; Recherche d’agglutinines irrégulières, à l’exclusion des anticorps dirigés contre les antigènes A et B ; Recherche de l’antigène HBs »
- `HAS-SUIVI-GROSSESSE-2016-E8-03` (HAS, Suivi et orientation des femmes enceintes en fonction des situations à risque identifiées - Recommandations professionnelles (2016), p. 21 (PDF p. 23), Accord professionnel, recommandation) : « Examens à prescrire obligatoirement : RAI : si Rhésus D négatif à toutes les femmes, et si Rhésus D positif, aux femmes avec un passé transfusionnel - 6e mois, 8e mois (6e mois (b) : Recommandations « Prévention de l’allo-immunisation Rhésus D fœto-maternelle », CNGOF 2005 ; 8e mois (c) : sauf si une injection anti-D a été pratiquée à 28 SA) »
- `NICE-NG201-2021-1.2.16` (NICE, Antenatal care (NICE guideline NG201) (2021), p. 22, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « At the antenatal appointment at 28 weeks, offer: • a blood test to check full blood count, blood group and antibodies • anti-D prophylaxis to rhesus D-negative women who are not known to be sensitised to the rhesus D antigen in line with NICE's technology appraisal guidance on routine antenatal anti-D prophylaxis (TA156, 2008), also see NICE's HealthTech guidance on high-throughput non-invasive prenatal testing for fetal RHD genotype. »

**Notes d'interprétation :** La surveillance de l'anémie fœtale (Doppler de l'artère cérébrale moyenne) n'a pas de source spécifique à l'allo-immunisation dans la base : non encodée.

**Limites :** HAS 2016 (suivi de grossesse), CNGOF 2024 (anti-RH1 avant 12 SA), NICE NG126 (2026) et NG201 (2021), RCOG GTG 63 (2011) ; la RPC complète du CNGOF sur la prévention de l'allo-immunisation RH1 (28 SA, doses) n'est pas dans la base. Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** RAI positive → remplie ; RAI négative → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `rai_positive`, `rhd_sensitised`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 84. `OB-RH-SAIGN-20-001` — Rhésus D négatif, saignement à partir de 20+0 SA : au moins 500 UI d'anti-D puis recherche d'une hémorragie fœto-maternelle > 4 mL (Kleihauer), doses supplémentaires si besoin ; saignements récidivants : au moins toutes les 6 semaines (RCOG)

Recommandation · gravité **élevée** · priorité 52 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (allo-immunisation) · fichier `allo_immunisation.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - **toutes** les conditions suivantes :
    - Rhésus D (RH1) négatif (`rhd_negative`) = oui
    - Allo-immunisation anti-D (RH1) connue (`rhd_sensitised`) = non
  - Situation à risque d'allo-immunisation (métrorragies, dont hémorragie anténatale ; fausse couche, IVG ou grossesse arrêtée ; grossesse extra-utérine) (`rh_sensitising_event`) ∈ {metrorragies}
  - Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 20 weeks

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` ≥ 20 weeks — « after 20+0 weeks of gestation »

**Message affiché :**
> À partir de 20+0 SA : anti-D après toute hémorragie anténatale, que la prophylaxie de routine ait été faite ou non ; test de Kleihauer pour quantifier l'hémorragie fœto-maternelle et adapter la dose ; saignements récidivants : anti-D au moins toutes les 6 semaines.

**Sources citées :**
- `RCOG-GTG63-2011-R045` (RCOG, Antepartum Haemorrhage (Green-top Guideline No. 63) (2011), p. 14, Grade D (RCOG), recommandation) : « In the non-sensitised RhD-negative woman for all events after 20+0 weeks of gestation, at least 500 iu anti-D Ig should be given followed by a test to identify FMH greater than 4 ml red blood cells; additional anti-D Ig should be given as required. »
- `RCOG-GTG63-2011-R043` (RCOG, Antepartum Haemorrhage (Green-top Guideline No. 63) (2011), p. 13, Grade B (RCOG), recommandation) : « Anti-D Ig should be given to all non-sensitised RhD-negative women after any presentation with APH, independent of whether routine antenatal prophylactic anti-D has been administered. »
- `RCOG-GTG63-2011-R013` (RCOG, Antepartum Haemorrhage (Green-top Guideline No. 63) (2011), p. 8, Grade D (RCOG), recommandation) : « The Kleihauer test should be performed in rhesus D (RhD)-negative women to quantify fetomaternal haemorrhage (FMH) in order to gauge the dose of anti-D immunoglobulin (anti-D Ig) required. »
- `RCOG-GTG63-2011-R044` (RCOG, Antepartum Haemorrhage (Green-top Guideline No. 63) (2011), p. 13, Grade D (RCOG), recommandation) : « In the non-sensitised RhD-negative woman in the event of recurrent vaginal bleeding after 20+0 weeks of gestation, anti-D Ig should be given at a minimum of 6-weekly intervals. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-RH-500-001` (validated) : « In the non-sensitised RhD-negative woman for all events after 20+0 weeks of gestation, at least 500 iu anti-D Ig should be given followed by a test to identify FMH greater than 4 ml red blood cells; additional anti-D Ig should be given as required. » (RCOG-GTG63-2011-R045)

**Notes d'interprétation :** Divergence apparente sur le Kleihauer : NICE NG126 le déconseille pour la quantification en début de grossesse ; le RCOG le recommande au-delà de 20 SA.

**Limites :** HAS 2016 (suivi de grossesse), CNGOF 2024 (anti-RH1 avant 12 SA), NICE NG126 (2026) et NG201 (2021), RCOG GTG 63 (2011) ; la RPC complète du CNGOF sur la prévention de l'allo-immunisation RH1 (28 SA, doses) n'est pas dans la base. Posologies : seulement celles que la source imprime.

**Cas de test embarqués :** hémorragie 30 SA → remplie ; immunisée → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `rh_sensitising_event`, `rhd_sensitised`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 85. `OB-RPM-ATB-001` — Rupture prématurée des membranes : antibioprophylaxie par érythromycine orale 10 jours au plus ; pénicilline orale si érythromycine impossible ; pas d'amoxicilline-acide clavulanique (NICE NG25)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (prématurité) · fichier `prematurite.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Rupture prématurée des membranes avant terme (P-PROM) retenue (`pprom`) = oui

**Message affiché :**
> Rupture prématurée des membranes : antibioprophylaxie de l'infection intra-utérine jusqu'à 10 jours au plus ou jusqu'au travail établi (le premier des deux) ; ne pas utiliser l'amoxicilline-acide clavulanique.
>
> *Branche (si Érythromycine contre-indiquée ou mal tolérée (`erythromycin_contraindicated`) = oui)* : Érythromycine contre-indiquée ou mal tolérée : envisager une pénicilline orale.
>
> *Branche (si Érythromycine contre-indiquée ou mal tolérée (`erythromycin_contraindicated`) = non)* : Érythromycine orale.

**Sources citées :**
- `NICE-NG25-2022-1.4.1` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 10, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « As prophylaxis for intrauterine infection, offer women with P-PROM oral erythromycin 250 mg 4 times a day for a maximum of 10 days or until the woman is in established labour (whichever is sooner). »
- `NICE-NG25-2022-1.4.2` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 10, Conditionnelle - formulation NICE « consider » (bénéfice moins certain), recommandation) : « For women with P-PROM who cannot tolerate erythromycin or in whom erythromycin is contraindicated, consider an oral penicillin for a maximum of 10 days or until the woman is in established labour (whichever is sooner). »
- `NICE-NG25-2022-1.4.3` (NICE, Preterm labour and birth (NICE guideline NG25) (2022), p. 10, Négative - formulation NICE « do not offer », recommandation) : « Do not offer women with P-PROM co-amoxiclav as prophylaxis for intrauterine infection. »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-RPM-ERY-001` (validated) : « As prophylaxis for intrauterine infection, offer women with P-PROM oral erythromycin 250 mg 4 times a day for a maximum of 10 days or until the woman is in established labour (whichever is sooner). » (NICE-NG25-2022-1.4.1)

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que l'allergie aux antibiotiques n'est pas documentée. Antibiotiques per partum : renvoi de la source à la guideline NICE sur l'infection néonatale (non intégrée ici).

**Limites :** NICE NG25 (2022, naissance prématurée et accouchement prématuré, Royaume-Uni) ; décision du médecin ; aucune source française sur ce thème dans la base. Posologies : seulement celles que la source imprime, citées mot pour mot.

**Cas de test embarqués :** RPM → remplie ; membranes intactes → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `pprom`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 86. `OB-SYPH-NN-001` — Nouveau-né de mère ayant une syphilis : traitement (benzylpénicilline aqueuse ou pénicilline procaïne) si syphilis congénitale ou traitement maternel non adéquat ; sinon surveillance rapprochée (OMS 2016)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (syphilis) · fichier `infections.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- Sérologie syphilitique réactive pendant la grossesse actuelle (test tréponémique et/ou non tréponémique) (`syphilis_serology_positive`) = oui

**Message affiché :**
> Nouveau-né d'une mère ayant eu une syphilis pendant la grossesse : la conduite dépend du traitement maternel et de l'examen du nouveau-né.
>
> *Branche (si **au moins une** des conditions suivantes :; Syphilis congénitale confirmée ou nouveau-né cliniquement anormal (`newborn_congenital_syphilis_confirmed`) = oui; Syphilis maternelle traitée de façon adéquate pendant la grossesse (OMS : non adéquat = non traitée, traitement inadéquat, y compris dans les 30 jours avant l'accouchement, ou sans pénicilline) (`maternal_syphilis_treatment_adequate`) = non)* : Syphilis congénitale confirmée, ou nouveau-né normal mais mère non traitée, traitée de façon inadéquate (y compris dans les 30 jours avant l'accouchement) ou sans pénicilline : benzylpénicilline aqueuse ou pénicilline procaïne (OMS, recommandation conditionnelle).
>
> *Branche (si **toutes** les conditions suivantes :; Syphilis congénitale confirmée ou nouveau-né cliniquement anormal (`newborn_congenital_syphilis_confirmed`) = non; Syphilis maternelle traitée de façon adéquate pendant la grossesse (OMS : non adéquat = non traitée, traitement inadéquat, y compris dans les 30 jours avant l'accouchement, ou sans pénicilline) (`maternal_syphilis_treatment_adequate`) = oui)* : Nouveau-né cliniquement normal, mère traitée de façon adéquate sans signe de réinfection : surveillance rapprochée du nouveau-né (OMS, recommandation conditionnelle).

**Sources citées :**
- `WHO-SYPHILIS-2016-R9` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 13 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « In infants with confirmed congenital syphilis or infants who are clinically normal, but whose mothers had untreated syphilis, inadequately treated syphilis (including treatment within 30 days of delivery) or syphilis that was treated with non-penicillin regimens, the WHO STI guideline suggests aqueous benzyl penicillin or procaine penicillin. »
- `WHO-SYPHILIS-2016-R10` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 13 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « In infants who are clinically normal and whose mothers had syphilis that was adequately treated with no signs of reinfection, the WHO STI guideline suggests close monitoring of the infants. »
- `WHO-SYPHILIS-2016-K05` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 13 (page du PDF), recommandation) : « OMS 2016 - WHO guidelines for the treatment of Treponema pallidum (syphilis) - 4.3 CONGENITAL SYPHILIS - INFANTS. - Recommendation 9 [Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In infants with confirmed congenital syphilis or infants who are clinically normal, but whose mothers had untreated syphilis, inadequately treated syphilis (including treatment within 30 days of delivery) or syphilis that was treated with non-penicillin regimens, the WHO STI guideline suggests aqueous benzyl penicillin or procaine penicillin. Remarks (document) : If an experienced venipuncturist is available, aqueous benzyl penicillin may be preferred […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-SYPH-NN-001` (validated) : « If treatment is provided, benzathine penicillin G 50 000 U/kg/day single dose intramuscularly is an option. » (WHO-SYPHILIS-2016-K05)

**Notes d'interprétation :** Si l'adéquation du traitement maternel et l'état du nouveau-né ne sont pas saisis, la branche reste indéterminée. Les doses néonatales du CDC (par kg) ne sont pas reprises : leurs scénarios ne correspondent pas aux catégories de l'OMS.

**Limites :** OMS 2016 (traitement de la syphilis), CDC 2021 (IST) et HAS 2016 (suivi de grossesse) ; décision du médecin. Posologies : seulement celles que la source imprime, citées mot pour mot, jamais calculées par le moteur.

**Cas de test embarqués :** traitement maternel non adéquat → remplie ; pendant la grossesse → non applicable

**Données depuis le dossier de l'application :** partielle (manquent : `phase`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 87. `OB-SYPH-TTT-001` — Syphilis pendant la grossesse : pénicilline G selon le stade (benzathine pénicilline G) ; allergie : désensibilisation (OMS 2016, CDC 2021)

Recommandation · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (syphilis) · fichier `infections.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Sérologie syphilitique réactive pendant la grossesse actuelle (test tréponémique et/ou non tréponémique) (`syphilis_serology_positive`) = oui
  - **PAS** :
    - Syphilis antérieure dont le traitement adéquat est documenté dans le dossier, avec décroissance des titres, sans signe de réinfection ni d'échec (`syphilis_previously_adequately_treated`) = oui

**Message affiché :**
> Syphilis pendant la grossesse (sérologie positive sans traitement antérieur adéquat documenté : considérer la femme comme infectée) : traitement par pénicilline G selon le stade, seul traitement efficace sur l'infection fœtale ; stade inconnu : traiter comme une syphilis tardive. Doxycycline contre-indiquée pendant la grossesse.
>
> *Branche (si Allergie à la pénicilline déclarée (`penicillin_allergy`) = oui)* : Allergie à la pénicilline : désensibilisation puis pénicilline G (CDC : aucune alternative prouvée pendant la grossesse). OMS : si la désensibilisation est impossible ou la pénicilline indisponible, érythromycine, ceftriaxone ou azithromycine avec prudence ; le fœtus n'est alors pas traité : traiter le nouveau-né après la naissance.
>
> *Branche (si Stade de la syphilis (OMS : précoce = primaire, secondaire ou latente de moins de deux ans ; tardive = plus de deux ans ; inconnu = traiter comme tardive) (`syphilis_stage`) ∈ {precoce})* : Syphilis précoce : benzathine pénicilline G en une injection intramusculaire (OMS, recommandation forte) ; le CDC admet une deuxième injection une semaine après la première.
>
> *Branche (si Stade de la syphilis (OMS : précoce = primaire, secondaire ou latente de moins de deux ans ; tardive = plus de deux ans ; inconnu = traiter comme tardive) (`syphilis_stage`) ∈ {tardive, inconnu})* : Syphilis tardive ou de stade inconnu : benzathine pénicilline G, une injection intramusculaire par semaine pendant trois semaines consécutives (OMS, recommandation forte) ; intervalle entre deux injections : 14 jours au plus (OMS), 7 jours idéalement et jamais plus de 9 jours pendant la grossesse, sinon reprendre le traitement complet (CDC).

**Sources citées :**
- `WHO-SYPHILIS-2016-R3` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 12 (page du PDF), Forte (strong) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Strong recommendation, very low quality evidence », recommandation) : « In pregnant women with early syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units once intramuscularly over no treatment. »
- `WHO-SYPHILIS-2016-R7` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 13 (page du PDF), Forte (strong) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Strong recommendation, very low quality evidence », recommandation) : « In pregnant women with late syphilis or unknown stage of syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units intramuscularly once weekly for three consecutive weeks over no treatment. »
- `CDC-STI-2021-K097` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Syphilis During Pregnancy > Treatment. Penicillin G is the only known effective antimicrobial for treating fetal infection and preventing congenital syphilis. Evidence is insufficient to determine the optimal penicillin regimen during pregnancy. Recommended Regimen for Syphilis During Pregnancy : Pregnant women should be treated with the recommended penicillin regimen for their stage of infection »
- `CDC-STI-2021-K095` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Syphilis During Pregnancy > Diagnostic Considerations (partie 1). Pregnant women seropositive for syphilis should be considered infected unless an adequate treatment history is clearly documented in the medical records and sequential serologic antibody titers have decreased as recommended for the syphilis stage. The risk for antepartum fetal infection or congenital syphilis at delivery is related to the syphilis stage during pregnancy, with the highest risk occurring during the primary and secondary stages. Quantitative maternal nontreponemal titer, especially if >1:8, might be a marker of early infection and bacter […] »
- `WHO-SYPHILIS-2016-K01` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 11 (page du PDF), recommandation) : « OMS 2016 - WHO guidelines for the treatment of Treponema pallidum (syphilis) - 4.1 EARLY SYPHILIS (PRIMARY, SECONDARY AND EARLY LATENT SYPHILIS OF NOT MORE THAN TWO YEARS’ DURATION) - ADULTS AND ADOLESCENTS. - Recommendation 1 [Forte (strong) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In adults and adolescents with early syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units once intramuscularly over no treatment. - Recommendation 2 [Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In adults and adolescents with early syphilis, the WHO STI guideline suggests usin […] »
- `CDC-STI-2021-K101` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Syphilis During Pregnancy > Special Considerations > Penicillin Allergy. No proven alternatives to penicillin are available for treatment of syphilis during pregnancy. Pregnant women who have a history of penicillin allergy should be desensitized and treated with penicillin G. Skin testing or oral graded penicillin dose challenge might be helpful in identifying women at risk for acute allergic reactions (see Management of Persons Who Have a History of Penicillin Allergy). Tetracycline and doxycycline are to be avoided in the second and third trimesters of pregnancy. Erythromycin and azithromycin should not be used b […] »
- `CDC-STI-2021-K045` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Treatment > Special Considerations > Pregnancy. Parenteral penicillin G is the only therapy with documented efficacy for syphilis during pregnancy. Pregnant women with syphilis at any stage who report penicillin allergy should be desensitized and treated with penicillin (see Management of Persons Who Have a History of Penicillin Allergy). »
- `WHO-SYPHILIS-2016-R4b` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 11 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « When benzathine or procaine penicillin cannot be used (e.g. due to penicillin allergy where penicillin desensitization is not possible) or are not available (e.g. due to stock-outs), the WHO STI guideline suggests using, with caution, erythromycin 500 mg orally four times daily for 14 days or ceftriaxone 1 g intramuscularly once daily for 10–14 days or azithromycin 2 g once orally. »
- `WHO-SYPHILIS-2016-R8b` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 11 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « When benzathine or procaine penicillin cannot be used (e.g. due to penicillin allergy where penicillin desensitization is not possible) or are not available (e.g. due to stock-outs), the WHO STI guideline suggests using, with caution, erythromycin 500 mg orally four times daily for 30 days. »
- `WHO-SYPHILIS-2016-K02` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 11 (page du PDF), p. 12 (page du PDF), recommandation) : « OMS 2016 - WHO guidelines for the treatment of Treponema pallidum (syphilis) - 4.1 EARLY SYPHILIS (PRIMARY, SECONDARY AND EARLY LATENT SYPHILIS OF NOT MORE THAN TWO YEARS’ DURATION) - PREGNANT WOMEN. - Recommendation 3 [Forte (strong) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In pregnant women with early syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units once intramuscularly over no treatment. - Recommendation 4 [Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In pregnant women with early syphilis, the WHO STI guideline suggests using benzathine penicillin  […] »
- `WHO-SYPHILIS-2016-R4` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 12 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « In pregnant women with early syphilis, the WHO STI guideline suggests using benzathine penicillin G 2.4 million units once intramuscularly over procaine penicillin 1.2 million units intramuscularly once daily for 10 days. »
- `CDC-STI-2021-K098` (CDC, Sexually Transmitted Infections Treatment Guidelines, 2021 (2021), texte intégral XML (pas de pagination), recommandation) : « CDC 2021 - Sexually Transmitted Infections Treatment Guidelines - Syphilis > Syphilis During Pregnancy > Other Management Considerations. The following recommendations should be considered for pregnant women with syphilis infection: - Certain evidence indicates that additional therapy is beneficial for pregnant women to prevent congenital syphilis. For women who have primary, secondary, or early latent syphilis, a second dose of benzathine penicillin G 2.4 million units IM can be administered 1 week after the initial dose. - When syphilis is diagnosed during the second half of pregnancy, management should include a sonographic fetal evaluation for congenital syphilis. However, this evaluatio […] »
- `WHO-SYPHILIS-2016-R8` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 13 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE) - telle qu'imprimée : « Conditional recommendation, very low quality evidence », recommandation) : « In pregnant women with late syphilis or unknown stage of syphilis, the WHO STI guideline suggests benzathine penicillin G 2.4 million units intramuscularly once weekly for three consecutive weeks over procaine penicillin 1.2 million units intramuscularly once daily for 20 days. »
- `WHO-SYPHILIS-2016-K04` (OMS (WHO), WHO guidelines for the treatment of Treponema pallidum (syphilis) (2016), p. 11 (page du PDF), p. 13 (page du PDF), recommandation) : « OMS 2016 - WHO guidelines for the treatment of Treponema pallidum (syphilis) - 4.2 LATE SYPHILIS (INFECTION OF MORE THAN TWO YEARS’ DURATION WITHOUT EVIDENCE OF TREPONEMAL INFECTION) - PREGNANT WOMEN. - Recommendation 7 [Forte (strong) - GRADE ; Qualité des preuves : very low (very low quality / certainty, GRADE)] : In pregnant women with late syphilis or unknown stage of syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units intramuscularly once weekly for three consecutive weeks over no treatment. Remarks (document) : The interval between consecutive doses of benzathine penicillin should not exceed 14 days. - Recommendation 8 [Conditionnelle (conditional) - GR […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-SYPH-GR-PRECOCE-001` (validated) : « In pregnant women with early syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units once intramuscularly over no treatment. » (WHO-SYPHILIS-2016-R3)
- `DOSE-SYPH-GR-PRECOCE-2-001` (validated) : « For women who have primary, secondary, or early latent syphilis, a second dose of benzathine penicillin G 2.4 million units IM can be administered 1 week after the initial dose. » (CDC-STI-2021-K098)
- `DOSE-SYPH-GR-TARDIVE-001` (validated) : « In pregnant women with late syphilis or unknown stage of syphilis, the WHO STI guideline recommends benzathine penicillin G 2.4 million units intramuscularly once weekly for three consecutive weeks over no treatment. » (WHO-SYPHILIS-2016-R7)
- `DOSE-SYPH-GR-ALT-PRECOCE-001` (validated) : « When benzathine or procaine penicillin cannot be used (e.g. due to penicillin allergy where penicillin desensitization is not possible) or are not available (e.g. due to stock-outs), the WHO STI guideline suggests using, with caution, erythromycin 500 mg orally four times daily for 14 days or ceftriaxone 1 g intramuscularly once daily for 10–14 days or azithromycin 2 g once orally. » (WHO-SYPHILIS-2016-R4b)
- `DOSE-SYPH-GR-ALT-TARDIVE-001` (validated) : « When benzathine or procaine penicillin cannot be used (e.g. due to penicillin allergy where penicillin desensitization is not possible) or are not available (e.g. due to stock-outs), the WHO STI guideline suggests using, with caution, erythromycin 500 mg orally four times daily for 30 days. » (WHO-SYPHILIS-2016-R8b)

**Divergences entre sources :** OMS 2016 : si la pénicilline ne peut être utilisée (allergie sans désensibilisation possible) ou est indisponible, érythromycine, ceftriaxone ou azithromycine avec prudence, le fœtus n'étant pas traité (traiter le nouveau-né) ; CDC 2021 : aucune alternative prouvée pendant la grossesse, désensibilisation puis pénicilline G ; érythromycine et azithromycine à ne pas utiliser, données insuffisantes pour la ceftriaxone.

**Notes d'interprétation :** Recommandation médicamenteuse : suspendue tant que l'allergie à la pénicilline n'est pas documentée. Si le stade n'est pas saisi, la branche de traitement reste indéterminée.

**Limites :** OMS 2016 (traitement de la syphilis), CDC 2021 (IST) et HAS 2016 (suivi de grossesse) ; décision du médecin. Posologies : seulement celles que la source imprime, citées mot pour mot, jamais calculées par le moteur.

**Cas de test embarqués :** syphilis précoce → remplie ; traitement antérieur adéquat → non remplie ; sérologie négative → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `syphilis_previously_adequately_treated`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 88. `OB-T2-DUREE-001` — Deuxième stade du travail : naissance attendue en 3 h (nullipare) ou 2 h (multipare) de phase active ; réévaluation après 1 h (nullipare) ou 30 min (multipare) d'efforts ; avis senior si la naissance n'est pas imminente après 2 h (nullipare) ou 1 h (multipare) d'efforts expulsifs (NICE NG235)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (deuxième stade du travail) · fichier `deuxieme_stade.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Phase active du deuxième stade du travail (`second_stage_active`) = oui
  - Durée des efforts expulsifs (heures) (`active_pushing_hours`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `active_pushing_hours` ≥ 2 hours — « if birth is not imminent after 2 hours of pushing »
- `active_pushing_hours` ≥ 1 hours — « if birth is not imminent after 1 hour of pushing »
- `active_pushing_hours` < 2 hours — « if birth is not imminent after 2 hours of pushing »
- `active_pushing_hours` < 1 hours — « if birth is not imminent after 1 hour of pushing »

**Message affiché :**
> Deuxième stade : toucher vaginal toutes les heures en phase active (position, descente, bosse et chevauchement) ; réévaluation après 1 h d'efforts chez la nullipare, 30 min chez la multipare ; absence de progression : toucher vaginal, amniotomie à envisager, puis diagnostic de stagnation et avis senior ; péridurale : phase passive possible jusqu'à 2 h (nullipare) ou 1 h (multipare) avant les efforts ; épisiotomie non systématique.
>
> *Branche (si **toutes** les conditions suivantes :; Parité (`parity`) ∈ {0}; Durée des efforts expulsifs (heures) (`active_pushing_hours`) ≥ 2 hours)* : Nullipare, 2 h d'efforts ou plus sans naissance imminente : avis senior et décision sur le lieu et le mode d'accouchement.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; Parité (`parity`) ∈ {0}; Durée des efforts expulsifs (heures) (`active_pushing_hours`) ≥ 1 hours)* : Multipare, 1 h d'efforts ou plus sans naissance imminente : avis senior et décision sur le lieu et le mode d'accouchement.
>
> *Branche (si **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Parité (`parity`) ∈ {0}; Durée des efforts expulsifs (heures) (`active_pushing_hours`) < 2 hours; **toutes** les conditions suivantes :; **PAS** :; Parité (`parity`) ∈ {0}; Durée des efforts expulsifs (heures) (`active_pushing_hours`) < 1 hours)* : Durée des efforts sous le seuil d'avis senior : réévaluation régulière de la progression.

**Sources citées :**
- `NICE-NG235-2026-1.9.3` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 59, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer a vaginal examination (see recommendations 1.8.9 and 1.8.10) hourly in the active second stage, or in response to the woman's wishes (after abdominal palpation and assessment of vaginal loss). To assess progress, the vaginal examination should include: • position of the head • descent • caput and moulding. »
- `NICE-NG235-2026-1.9.25` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 64, p. 65, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider », recommandation) : « For a nulliparous woman without an epidural: • birth would be expected to take place within 3 hours of the start of the active second stage in most women • after 1 hour of active pushing, reassess the clinical picture, including progress, contractions, and maternal and fetal wellbeing: － if there are signs of progress (in terms of rotation or descent of the presenting part), encourage the woman to continue pushing － if there are no signs of progress, offer vaginal examination and consider amniotomy if the membranes are intact; if there is still no progress, diagnose delay and escalate for senior review • if birth is not imminent after 2 hours of pushing, refer the woman for a senior review a […] »
- `NICE-NG235-2026-1.9.26` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 65, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider », recommandation) : « For a multiparous woman without an epidural: • birth would be expected to take place within 2 hours of the start of the active second stage in most women • after 30 minutes of active pushing, reassess clinical picture, including progress, contractions, and maternal and fetal wellbeing: － if there are signs of progress (in terms of rotation or descent of the presenting part), encourage the woman to continue pushing － if there are no signs of progress, offer vaginal examination and consider amniotomy if the membranes are intact; if there is still no progress, diagnose delay and escalate for senior review • if birth is not imminent after 1 hour of pushing, refer the woman for senior review and  […] »
- `NICE-NG235-2026-1.9.27` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 65, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider », recommandation) : « For a nulliparous woman with an epidural: • birth would be expected to take place within 3 hours of the start of the active second stage in most women, but be aware that these women may have had a passive stage of up to 2 hours after full dilatation before commencing active pushing (see recommendation 1.9.9) • after 1 hour of active pushing, reassess the clinical picture, including progress, contractions, and maternal and fetal wellbeing: － if there are signs of progress (in terms of rotation or descent of the presenting part), encourage the woman to continue pushing － if there are no signs of progress, offer vaginal examination and consider amniotomy if the membranes are intact; if there is […] »
- `NICE-NG235-2026-1.9.28` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 65, p. 66, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice) ; contient aussi « consider », recommandation) : « For a multiparous woman with an epidural: • birth would be expected to take place within 2 hours of the start of the active second stage in most women, but be aware that these women may have had a passive stage of up to 1 hour after full dilatation before commencing active pushing (see recommendation 1.9.10) • after 30 minutes of active pushing, reassess clinical picture, including progress, contractions, and maternal and fetal wellbeing: － if there are signs of progress (in terms of rotation or descent of the presenting part), encourage the woman to continue pushing － if there are no signs of progress, offer vaginal examination and consider amniotomy if the membranes are intact; if there is […] »
- `NICE-NG235-2026-1.9.1` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 58, Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider), recommandation) : « For the purposes of this guideline, use the following definitions of labour: • passive second stage of labour: when there is full dilatation of the cervix (determined by either vaginal examination or noting other external signs of full dilatation) before or in the absence of involuntary or active pushing • the passive second stage of labour may be up to 2 hours when a woman with an epidural in place has been advised to delay pushing (see recommendations 1.9.7 to 1.9.10) • onset of the active second stage of labour is when: － the baby is visible or － there is involuntary or active pushing with full dilatation of the cervix. »
- `NICE-NG235-2026-1.9.16` (NICE, Intrapartum care (NICE guideline NG235) (2026), p. 62, Négative - formulation NICE « do not », recommandation) : « Do not carry out a routine episiotomy during spontaneous vaginal birth. »

**Notes d'interprétation :** Durée des efforts expulsifs en heures ; parité saisie (0 = nullipare) ; seuils inclus.

**Limites :** NICE NG235 (2026, soins pendant le travail) ; organisation britannique (soins par sage-femme, transfert) ; décision de l'équipe.

**Cas de test embarqués :** nullipare 2 h → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `active_pushing_hours`, `second_stage_active`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 89. `OB-THAL-001` — Thalassémie dépendante des transfusions : préparation à la grossesse (acide folique à forte dose 3 mois avant, arrêt des chélateurs oraux et des traitements contre-indiqués), suivi multidisciplinaire, aspirine de 12-16 à 36 SA, hémoglobine prétransfusionnelle > 10 g/dL, HBPM selon le contexte (TIF 2025)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (hémoglobinopathies) · fichier `thalassemie.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Thalassémie dépendante des transfusions (`thalassaemia_tdt`) = oui
  - **au moins une** des conditions suivantes :
    - Grossesse en cours (`pregnant`) = oui
    - Projet de grossesse (`wishes_to_conceive`) = oui

**Message affiché :**
> Thalassémie dépendante des transfusions : avant la grossesse, bilan cardiaque, endocrinien et de fertilité, conseil génétique, acide folique à forte dose au moins 3 mois avant la conception, vitamine D, arrêt des traitements modificateurs de la maladie, relais des chélateurs oraux par la déféroxamine, arrêt des IEC et des bisphosphonates ; pendant la grossesse : suivi multidisciplinaire mensuel puis toutes les 2 semaines après 28 SA, aspirine à faible dose de 12-16 à 36 SA, hémoglobine prétransfusionnelle au-dessus de 10 g/dL, imagerie cardiaque si non faite dans les 12 mois, dépistage du diabète à 16 puis 24-28 SA, échographies de croissance à partir de 24-26 SA, HBPM à chaque hospitalisation ; naissance avant 40 SA possible, voie basse et péridurale privilégiées, délivrance dirigée ; post-partum : HBPM au moins 7 jours, pas d'œstroprogestatif, bilan de la surcharge en fer à 3 mois.
>
> *Branche (si **toutes** les conditions suivantes :; Splénectomie (`splenectomy`) renseigné(e); Splénectomie (`splenectomy`) = oui)* : Splénectomie : antibioprophylaxie par pénicilline ; HBPM de 28 SA à 6 semaines après l'accouchement à envisager.

**Sources citées :**
- `TIF-TDT-2025-R019` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 244 (PDF), Class I (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « Pre-pregnancy planning involves evaluating and optimising the woman’s current health status including thalassaemia care, genetic counselling, and fertility evaluation (Grade B, Class I) (Table 3). »
- `TIF-TDT-2025-R020` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 244 (PDF), Class 1 (TIF : classe de recommandation) ; Grade A (TIF : niveau de preuve), recommandation) : « Medications should be reviewed pre-conception including: - Start high dose folic acid at least 3 months prior to conception (Grade A, Class 1). - Optimise vitamin D supplementation (Grade B, Class 1). - Stop thalassaemia disease-modifying therapies (including luspatercept, pyruvate kinase activators, hydroxyurea) at least 3 months prior to conception (Grade C, Class 1). - Stop oral iron chelators and change to deferoxamine pre-conception (Grade B, Class 1). - Stop angiotensin converting enzyme (ACE) inhibitors (Grade A, Class 1). - Stop bisphosphonates at least 6 months before conception (Grade A, Class 1). - Evaluate diabetes, thyroid, and antiviral medications with appropriate subspecialis […] »
- `TIF-TDT-2025-R022` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade A (TIF : niveau de preuve), recommandation) : « Start high-dose folic acid (5 mg daily) three months prior to conception and continue throughout pregnancy to reduce neural tube defects (Grade A, Class I). »
- `TIF-TDT-2025-R026` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Monthly reviews are recommended until 28 weeks, then biweekly until delivery, with both general and specialised antenatal care provided by a multidisciplinary team (Grade C, Class I). »
- `TIF-TDT-2025-R025` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade A (TIF : niveau de preuve), recommandation) : « To prevent pre-eclampsia, administer low-dose aspirin (150-160 mg daily) from 12-16 weeks until 36 weeks of gestation (Grade A, Class I). »
- `TIF-TDT-2025-R034` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « In TDT, maintain pretransfusion haemoglobin levels above 10 g/dL to prevent maternal and foetal morbidity (Grade B, Class I). »
- `TIF-TDT-2025-R027` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class II (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « Perform cardiac imaging (echocardiography and cardiac magnetic resonance imaging [MRI] T2*) during pregnancy if no assessments were done in the 12 months before conception (Grade B, Class II). »
- `TIF-TDT-2025-R032` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Screen for gestational diabetes at 16 weeks and repeat at 24-28 weeks if initial screening is normal. Monthly serum fructosamine monitoring is recommended for those with diabetes (Grade C, Class I). »
- `TIF-TDT-2025-R033` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Offer a viability scan at 7-9 weeks and serial growth scans from 24-26 weeks to monitor for foetal growth restriction (Grade C, Class I). »
- `TIF-TDT-2025-R035` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « Recommend low molecular weight heparin (LMWH) thromboprophylaxis for all antenatal hospital admissions (Grade B, Class I). Consider LMWH from 28 weeks until six weeks postpartum in patients who have undergone splenectomy or have elevated platelet counts above 600 x109/L (Grade B, Class II). »
- `TIF-TDT-2025-R038` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class II (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Delivery could be planned prior to 40 weeks of gestation in uncomplicated pregnancies to minimise risks such as worsening maternal anaemia, increased iron overload, and potential cardiac complications (Grade C, Class II). »
- `TIF-TDT-2025-R039` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « The mode of delivery should be individualised, with vaginal delivery considered in the absence of specific obstetric or medical contraindications (Grade C, Class I). »
- `TIF-TDT-2025-R041` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Epidural anaesthesia is preferred during labour to avoid the risks associated with general anaesthesia, particularly in patients with maxillofacial deformities (Grade C, Class I). »
- `TIF-TDT-2025-R043` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade A (TIF : niveau de preuve), recommandation) : « Active management of the third stage of labour should be employed to minimise bleeding (Grade A, Class I). »
- `TIF-TDT-2025-R044` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « Administer LMWH prophylaxis during hospitalisation (Grade B, Class I) and for at least 7 days postpartum, extending to 6 weeks in patients with additional venous thromboembolism (VTE) risk factors, splenectomy, or platelet count >600 × 109/L (Grade C, Class I). »
- `TIF-TDT-2025-R046` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Generally, avoid oestrogen-containing birth control pills postpartum due to increased VTE risk; recommend progesterone-only pills or barrier methods instead (Grade C, Class I). »
- `TIF-TDT-2025-R047` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 246 (PDF), Class I (TIF : classe de recommandation) ; Grade C (TIF : niveau de preuve), recommandation) : « Assess iron burden at 3 months postpartum, unless myocardial iron overload requires earlier evaluation (Grade C, Class I). »
- `TIF-TDT-2025-R024` (TIF, Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (2025), p. 245 (PDF), Class I (TIF : classe de recommandation) ; Grade B (TIF : niveau de preuve), recommandation) : « Splenectomised patients should receive penicillin prophylaxis to prevent bacterial infections (Grade B, Class I). »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-THAL-FOL-001` (validated) : « Start high-dose folic acid (5 mg daily) three months prior to conception and continue throughout pregnancy to reduce neural tube defects » (TIF-TDT-2025-R022)
- `DOSE-THAL-ASP-001` (validated) : « To prevent pre-eclampsia, administer low-dose aspirin (150-160 mg daily) from 12-16 weeks until 36 weeks of gestation » (TIF-TDT-2025-R025)

**Notes d'interprétation :** Splénectomie saisie par le médecin ; seuils cités dans le message, non évalués.

**Limites :** Thalassaemia International Federation 2025 (thalassémie dépendante des transfusions) ; suivi avec le centre de référence ; doses dans le registre des posologies.

**Cas de test embarqués :** grossesse splénectomie → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `thalassaemia_tdt`, `wishes_to_conceive`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 90. `OB-THY-HYPER-001` — Hyperthyroïdie pendant la grossesse : pas d'antithyroïdien si infraclinique ou thyrotoxicose gestationnelle transitoire ; antithyroïdien si franche par Basedow ou nodule autonome (PTU avant 16 SA) (ATA 2026)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (thyroïde) · fichier `thyroide.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Bilan thyroïdien interprété par le médecin selon les intervalles de référence (ATA, encadré 1 : franche = TSH élevée et FT4 basse ; infraclinique = TSH élevée et FT4 normale ; hypothyroxinémie isolée = FT4 basse et TSH normale ; hyperthyroïdie franche = TSH basse et FT4 et/ou (F)T3 élevées ; infraclinique = TSH basse, FT4 et (F)T3 normales) (`thyroid_status`) ∈ {hyperthyroidie_franche, hyperthyroidie_infraclinique}

**Seuils et ancrage mot pour mot dans la source :**
- `tsh_mu_l` < 0.1 mU/L — « TSH concentration is <0.1 mU/L »
- `ga_weeks` < 16 weeks — « before 16 weeks of pregnancy »
- `ga_weeks` ≥ 16 weeks — « before 16 weeks of pregnancy »

**Message affiché :**
> Hyperthyroïdie pendant la grossesse : scintigraphie contre-indiquée ; l'échographie thyroïdienne ne distingue pas la thyrotoxicose gestationnelle transitoire de la maladie de Basedow ; propranolol possible pour les symptômes.
>
> *Branche (si **toutes** les conditions suivantes :; Bilan thyroïdien interprété par le médecin selon les intervalles de référence (ATA, encadré 1 : franche = TSH élevée et FT4 basse ; infraclinique = TSH élevée et FT4 normale ; hypothyroxinémie isolée = FT4 basse et TSH normale ; hyperthyroïdie franche = TSH basse et FT4 et/ou (F)T3 élevées ; infraclinique = TSH basse, FT4 et (F)T3 normales) (`thyroid_status`) ∈ {hyperthyroidie_infraclinique}; TSH (mU/L), dernier dosage (`tsh_mu_l`) renseigné(e); TSH (mU/L), dernier dosage (`tsh_mu_l`) < 0.1 mU/L)* : Hyperthyroïdie infraclinique avec TSH < 0,1 mU/L : surveillance du bilan toutes les 2 à 4 semaines, sans antithyroïdien.
>
> *Branche (si **au moins une** des conditions suivantes :; Bilan thyroïdien interprété par le médecin selon les intervalles de référence (ATA, encadré 1 : franche = TSH élevée et FT4 basse ; infraclinique = TSH élevée et FT4 normale ; hypothyroxinémie isolée = FT4 basse et TSH normale ; hyperthyroïdie franche = TSH basse et FT4 et/ou (F)T3 élevées ; infraclinique = TSH basse, FT4 et (F)T3 normales) (`thyroid_status`) ∈ {hyperthyroidie_infraclinique}; Cause de l'hyperthyroïdie (`hyperthyroidism_cause`) ∈ {thyrotoxicose_gestationnelle_transitoire})* : Hyperthyroïdie infraclinique ou thyrotoxicose gestationnelle transitoire : pas d'antithyroïdien (recommandation forte) ; propranolol possible contre les palpitations.
>
> *Branche (si **toutes** les conditions suivantes :; Bilan thyroïdien interprété par le médecin selon les intervalles de référence (ATA, encadré 1 : franche = TSH élevée et FT4 basse ; infraclinique = TSH élevée et FT4 normale ; hypothyroxinémie isolée = FT4 basse et TSH normale ; hyperthyroïdie franche = TSH basse et FT4 et/ou (F)T3 élevées ; infraclinique = TSH basse, FT4 et (F)T3 normales) (`thyroid_status`) ∈ {hyperthyroidie_franche}; Cause de l'hyperthyroïdie (`hyperthyroidism_cause`) ∈ {basedow, nodule_autonome}; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 16 weeks)* : Hyperthyroïdie franche (Basedow ou nodule autonome) avant 16 SA : traitement par antithyroïdien visant une FT4 au tiers supérieur de l'intervalle de référence ou légèrement au-dessus ; PTU possible pour débuter ; sous méthimazole, passage au PTU à envisager jusqu'à 16 SA ; TSH et FT4 toutes les 2 à 4 semaines.
>
> *Branche (si **toutes** les conditions suivantes :; Bilan thyroïdien interprété par le médecin selon les intervalles de référence (ATA, encadré 1 : franche = TSH élevée et FT4 basse ; infraclinique = TSH élevée et FT4 normale ; hypothyroxinémie isolée = FT4 basse et TSH normale ; hyperthyroïdie franche = TSH basse et FT4 et/ou (F)T3 élevées ; infraclinique = TSH basse, FT4 et (F)T3 normales) (`thyroid_status`) ∈ {hyperthyroidie_franche}; Cause de l'hyperthyroïdie (`hyperthyroidism_cause`) ∈ {basedow, nodule_autonome}; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 16 weeks)* : Hyperthyroïdie franche (Basedow ou nodule autonome) à partir de 16 SA : traitement par antithyroïdien visant une FT4 au tiers supérieur de l'intervalle de référence ou légèrement au-dessus ; au-delà de 16 SA, le choix entre PTU et méthimazole n'est pas tranché par la source ; TSH et FT4 toutes les 2 à 4 semaines.

**Sources citées :**
- `ATA-THYROID-PREG-2026-RT13-03` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 506 (PDF éditeur) ; Recommendations Table 13, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « Isotope scanning is contraindicated in pregnancy and should not be used in the diagnostic evaluation of hyperthyroidism. »
- `ATA-THYROID-PREG-2026-RT13-02` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 506 (PDF éditeur) ; Recommendations Table 13, Conditionnelle (conditional) - GRADE : la plupart suivraient la recommandation, mais un nombre substantiel non (selon les préférences) ; Certitude des preuves faible (GRADE), recommandation) : « Thyroid ultrasonography is not suggested as a method to distinguish GTT from Graves' disease in pregnant women. »
- `ATA-THYROID-PREG-2026-RT17-07` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 514 (PDF éditeur) ; Recommendations Table 17, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « In case of thyrotoxicosis, propranolol may be used in routine dosages to ameliorate hyperthyroidism-related symptoms. »
- `ATA-THYROID-PREG-2026-RT15-02` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 511 (PDF éditeur) ; Recommendations Table 15, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « In pregnant women with subclinical hyperthyroidism whose TSH concentration is <0.1 mU/L, serum thyroid function should be monitored without treatment every 2-4 weeks. »
- `ATA-THYROID-PREG-2026-RT15-01` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 511 (PDF éditeur) ; Recommendations Table 15, Forte (strong) - GRADE : toute personne raisonnablement informée suivrait la recommandation ; Certitude des preuves modérée (GRADE), recommandation) : « Subclinical hyperthyroidism or GTT should not be treated with ATD therapy, but propranolol may be used to ameliorate hyperthyroidism-related palpitations. »
- `ATA-THYROID-PREG-2026-RT15-03` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 511 (PDF éditeur) ; Recommendations Table 15, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « Overt hyperthyroidism that is not due to GTT (i.e. Graves' disease, autonomous thyroid nodule) should be treated, to minimize the duration of uncontrolled thyrotoxicosis in pregnancy. »
- `ATA-THYROID-PREG-2026-RT15-04` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 511 (PDF éditeur) ; Recommendations Table 15, Conditionnelle (conditional) - GRADE : la plupart suivraient la recommandation, mais un nombre substantiel non (selon les préférences) ; Certitude des preuves modérée (GRADE), recommandation) : « Overt hyperthyroidism not due to GTT (i.e. Graves' disease, autonomous thyroid nodule) may be treated with ATD therapy, targeting a FT4 concentration at or slightly above the upper third of the reference interval (footnote a). »
- `ATA-THYROID-PREG-2026-RT17-04` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 514 (PDF éditeur) ; Recommendations Table 17, Conditionnelle (conditional) - GRADE : la plupart suivraient la recommandation, mais un nombre substantiel non (selon les préférences) ; Certitude des preuves faible (GRADE), recommandation) : « PTU may be used if initiating ATD for the treatment of hyperthyroidism before 16 weeks of pregnancy. »
- `ATA-THYROID-PREG-2026-RT17-05` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 514 (PDF éditeur) ; Recommendations Table 17, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « If a woman is taking MMI during pregnancy, switching to PTU (footnote a) may be considered until 16 weeks (footnote b) depending on the time of presentation and MMI dose (see text). »
- `ATA-THYROID-PREG-2026-RT17-03` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 514 (PDF éditeur) ; Recommendations Table 17, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « Pregnant women with active Graves' disease managed with ATDs should have serum TSH, FT4, and TRAb and/or TSI concentrations measured as soon as pregnancy is confirmed and monitored with TSH and FT4 every 2-4 weeks thereafter. »
- `ATA-THYROID-PREG-2026-RT20-03` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Thyroid 36(5) p. 519 (PDF éditeur) ; Recommendations Table 20, Good Practice Statement - non gradé (preuve directe insuffisante, forte certitude de bénéfice par des preuves indirectes ; opérationnellement proche d'une recommandation forte), recommandation) : « Women with overt hyperthyroidism arising from autonomous thyroid nodules during pregnancy should be treated with ATD therapy, targeting a FT4 concentration at or slightly above the upper third of the reference interval. For T3-predominant secreting thyroid nodules, the treatment target is a total or free T3 at or slightly above the upper limit of the reference interval. »
- `ATA-THYROID-PREG-2026-K17` (ATA (American Thyroid Association), American Thyroid Association 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum (2026), Recommendations Table 17, recommandation) : « ATA 2026 - Thyroïde, préconception, grossesse et post-partum - Recommendations Table 17 : Antithyroïdiens de synthèse avant et pendant la grossesse (ATD Treatment of Graves' Disease Preconception and in Pregnancy). - [Conditional, certitude Low] Consider discontinuing ATD therapy for Graves' disease upon confirmed pregnancy if the woman is euthyroid on low dose ATD (MMI <5–10 mg/day or PTU <100–200 mg/day) taken for >6 months pre-pregnancy (Figure 4). - [Conditional, certitude Low] Following the discontinuation of ATD use in pregnancy, serum TSH, FT4 and clinical examination may be monitored every 1-2 weeks in the first trimester, then every 2-4 weeks in the second and third trimesters. [In  […] »

**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**
- `DOSE-THY-PTU-001` (validated) : « When switching from MMI to PTU, a dose ratio of approximately 1:20 should be used (e.g., MMI 5mg once daily = PTU 50mg twice daily). » (ATA-THYROID-PREG-2026-K17)

**Notes d'interprétation :** La cause est saisie par le médecin ; si elle n'est pas saisie pour une hyperthyroïdie franche, la branche reste indéterminée. Antithyroïdiens : surveillance échographique de la thyroïde fœtale (note du tableau 16).

**Limites :** ATA 2026 (thyroïde, préconception, grossesse et post-partum) ; décision du médecin ; aucune source française sur ce thème dans la base. Le moteur n'interprète pas le bilan : le statut thyroïdien est saisi par le médecin selon les intervalles de référence (encadré 1).

**Cas de test embarqués :** infraclinique → remplie ; euthyroïdie → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `thyroid_status`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 91. `OB-VHB-PROPH-001` — AgHBs positif pendant la grossesse : ténofovir prophylactique à partir de 28 SA si ADN du VHB ≥ 5,3 log10 UI/mL (ou AgHBe positif si l'ADN n'est pas disponible) ; vaccination du nouveau-né dès la naissance (OMS 2020)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (hépatite B) · fichier `infections.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Antigène HBs positif (grossesse actuelle) (`hbsag_positive`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `hbv_dna_log10` ≥ 5.3 log10 UI/mL — « HBV DNA ≥ 5.3 log10 IU/mL »
- `hbv_dna_log10` < 5.3 log10 UI/mL — « HBV DNA ≥ 5.3 log10 IU/mL »

**Message affiché :**
> AgHBs positif pendant la grossesse : évaluer l'indication du ténofovir prophylactique (ADN du VHB, ou AgHBe si l'ADN n'est pas disponible) ; dans tous les cas, vaccination de tous les nouveau-nés contre l'hépatite B : première dose le plus tôt possible après la naissance, de préférence dans les 24 heures, puis deux ou trois doses.
>
> *Branche (si **toutes** les conditions suivantes :; ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) renseigné(e); ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) ≥ 5.3 log10 UI/mL)* : ADN du VHB ≥ 5,3 log10 UI/mL : ténofovir prophylactique de la 28e semaine jusqu'au moins à la naissance (OMS, recommandation conditionnelle), en plus de la vaccination du nouveau-né.
>
> *Branche (si **toutes** les conditions suivantes :; ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) renseigné(e); ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) < 5.3 log10 UI/mL)* : ADN du VHB < 5,3 log10 UI/mL : critère de la prophylaxie par ténofovir non rempli ; vaccination du nouveau-né dès la naissance.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) renseigné(e); **PAS** :; Antigène HBe positif (`hbeag_positive`) renseigné(e))* : Doser l'ADN du VHB (ou l'AgHBe si l'ADN n'est pas disponible) pour décider du ténofovir prophylactique.
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) renseigné(e); Antigène HBe positif (`hbeag_positive`) = oui)* : ADN du VHB non disponible, AgHBe positif : éligible au ténofovir prophylactique à partir de la 28e semaine (OMS : AgHBe en alternative à l'ADN).
>
> *Branche (si **toutes** les conditions suivantes :; **PAS** :; ADN du VHB (charge virale, log10 UI/mL) (`hbv_dna_log10`) renseigné(e); Antigène HBe positif (`hbeag_positive`) = non)* : ADN du VHB non disponible, AgHBe négatif : critère d'éligibilité de la source non rempli ; doser l'ADN du VHB s'il devient disponible.

**Sources citées :**
- `WHO-HBV-PMTCT-2020-R3` (OMS (WHO), Prevention of mother-to-child transmission of hepatitis B virus: guidelines on antiviral prophylaxis in pregnancy (2020), p. 14 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : moderate (moderate quality / certainty, GRADE) - telle qu'imprimée : « conditional recommendation, moderate quality of evidence », recommandation) : « WHO recommends that pregnant women testing positive for HBV infection (HBsAg positive) with an HBV DNA ≥ 5.3 log10 IU/mL (≥ 200,000 IU/mL)1 receive tenofovir prophylaxis from the 28th week of pregnancy until at least birth, to prevent mother-to-child transmission of HBV. This is in addition to three-dose hepatitis B vaccination in all infants, including timely birth dose (conditional recommendation, moderate quality of evidence). »
- `WHO-HBV-PMTCT-2020-R4` (OMS (WHO), Prevention of mother-to-child transmission of hepatitis B virus: guidelines on antiviral prophylaxis in pregnancy (2020), p. 14 (page du PDF), Conditionnelle (conditional) - GRADE ; Qualité des preuves : moderate (moderate quality / certainty, GRADE) - telle qu'imprimée : « conditional recommendation, moderate quality of evidence », recommandation) : « WHO recommends that in settings in which antenatal HBV DNA testing is not available, HBeAg testing can be used as an alternative to HBV DNA testing to determine eligibility for tenofovir prophylaxis to prevent mother-to-child transmission of HBV2 (conditional recommendation, moderate quality of evidence). »
- `WHO-HBV-PMTCT-2020-R1` (OMS (WHO), Prevention of mother-to-child transmission of hepatitis B virus: guidelines on antiviral prophylaxis in pregnancy (2020), p. 13 (page du PDF), Non gradée dans ce document (recommandation existante), recommandation) : « a)  All infants should receive their first dose of hepatitis B vaccine as soon as possible after birth, preferably within 24 hours; b)  Delivery of hepatitis B vaccine within 24 hours of birth should be a performance indicator for all immunization programmes, and reporting and monitoring systems should be strengthened to improve the quality of data on the birth dose; c) The birth dose should be followed by two or three doses to complete the primary series. »

**Notes d'interprétation :** Pas de contre-indication du ténofovir dans la source : aucune vérification de contre-indication. Seuil d'ADN ancré mot pour mot (≥ 5,3 log10 UI/mL, soit ≥ 200 000 UI/mL selon la source).

**Limites :** OMS 2020 (prévention de la transmission mère-enfant du VHB) ; décision du médecin. La source n'imprime pas la dose de ténofovir : aucune posologie affichée.

**Cas de test embarqués :** ADN élevé → remplie ; AgHBs négatif → non remplie

**Données depuis le dossier de l'application :** complète

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 92. `OB-VIH-NN-001` — Nouveau-né de mère vivant avec le VIH : prophylaxie (AZT et NVP pendant six semaines si haut risque, NVP sinon) ; cotrimoxazole à partir de 4 à 6 semaines ; dépistage de l'enfant (OMS 2021)

Recommandation · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (VIH) · fichier `vih_grossesse.json`

**S'applique si :**
- `phase` (variable inconnue) = postnatal

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Infection par le VIH (`hiv_positive`) = oui
  - Nouveau-né à haut risque d'acquisition du VIH (charge virale maternelle non contrôlée, diagnostic maternel tardif, etc.) (`infant_hiv_high_risk`) renseigné(e)

**Message affiché :**
> Mère vivant avec le VIH, après la naissance : traitement antirétroviral maternel poursuivi ; prophylaxie de l'enfant ; cotrimoxazole chez l'enfant exposé à partir de 4 à 6 semaines jusqu'à l'exclusion de l'infection après l'arrêt de l'allaitement ; dépistage de l'enfant ; allaitement : l'OMS recommande l'allaitement sous traitement antirétroviral maternel (au moins 12 mois), position propre aux contextes de l'OMS, à discuter avec le service référent.
>
> *Branche (si Nouveau-né à haut risque d'acquisition du VIH (charge virale maternelle non contrôlée, diagnostic maternel tardif, etc.) (`infant_hiv_high_risk`) = oui)* : Enfant à haut risque : double prophylaxie zidovudine et névirapine les six premières semaines, prolongée de six semaines en cas d'allaitement.
>
> *Branche (si Nouveau-né à haut risque d'acquisition du VIH (charge virale maternelle non contrôlée, diagnostic maternel tardif, etc.) (`infant_hiv_high_risk`) = non)* : Enfant hors haut risque, mère sous traitement : prophylaxie par névirapine pendant six semaines en cas d'allaitement (quatre à six semaines sinon).

**Sources citées :**
- `WHO-HIV-CONSOLIDATED-2021-S010` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 22 (pages du PDF), Good practice statement (non gradé), recommandation) : « ART should be initiated urgently among all pregnant and breastfeeding women living with HIV, even if they are identified late in pregnancy or postpartum, because the most effective way to prevent HIV vertical transmission is to reduce maternal viral load. »
- `WHO-HIV-CONSOLIDATED-2021-S017` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 30 (pages du PDF), forte (« strong recommendation ») ; very-low-certainty evidence, recommandation) : « Co-trimoxazole prophylaxis is recommended for HIV-exposed infants from four to six weeks of age and should be continued until HIV infection has been excluded by an age-appropriate HIV test to establish final diagnosis after complete cessation of breastfeeding »
- `WHO-HIV-CONSOLIDATED-2021-S002` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 17 (pages du PDF), Good practice statement (non gradé), recommandation) : « In all settings, the biological children of a parent living with HIV (or who may have died from HIV) should be routinely offered HIV testing services and, if found to be either infected or at high risk of infection through breastfeeding, should be linked to services for treatment or prevention and offered a broader package of voluntary provider-assisted referral. »
- `WHO-HIV-CONSOLIDATED-2021-S027` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 38 (pages du PDF), forte (« strong recommendation ») ; low-certainty evidence for 12 months; very-low-certainty evidence for 24 months, recommandation) : « Mothers living with HIV should breastfeed for at least 12 months and may continue breastfeeding for up to 24 months or longer (similar to the general population) while being fully supported for ART adherence (see Chapter 7 for interventions to optimize adherence) »
- `WHO-HIV-CONSOLIDATED-2021-S028` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 38 (pages du PDF), Good practice statement (non gradé), recommandation) : « Mothers living with HIV and health-care workers can be reassured that ART reduces the risk of postnatal HIV transmission in the context of mixed feeding. Although exclusive breastfeeding is recommended, practising mixed feeding is not a reason to stop breastfeeding in the presence of ARV drugs. »
- `WHO-HIV-CONSOLIDATED-2021-S011` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 22 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence, recommandation) : « Infants born to mothers with HIV who are at high risk of acquiring HIV should receive dual prophylaxis with daily AZT and NVP for the first six weeks of life, whether they are breastfed or formula fed »
- `WHO-HIV-CONSOLIDATED-2021-S012` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 22 (pages du PDF), conditionnelle (« conditional recommendation ») ; low-certainty evidence, recommandation) : « Breastfed infants who are at high risk of acquiring HIV, including those first identified as exposed to HIV during the postpartum period, should continue infant prophylaxis for an additional six weeks (total of 12 weeks of infant prophylaxis) using either AZT and NVP or NVP alone »
- `WHO-HIV-CONSOLIDATED-2021-S013` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 22 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence for breastfeeding infants; strong recommendation, low-certainty evidence for infants receiving only replacement feeding, recommandation) : « Infants of mothers who are receiving ART and are breastfeeding should receive six weeks of infant prophylaxis with daily NVP. If infants are receiving replacement feeding, they should be given four to six weeks of infant prophylaxis with daily NVP (or twice-daily AZT) »

**Divergences entre sources :** L'OMS recommande l'allaitement sous traitement antirétroviral (contextes à forte prévalence) ; aucune recommandation française n'est dans la base pour le comparer : décision avec le service référent.

**Notes d'interprétation :** Haut risque de l'enfant apprécié par le médecin (charge virale maternelle, diagnostic tardif).

**Limites :** Lignes directrices consolidées de l'OMS 2021 (contextes à ressources variées) ; aucune recommandation française VIH et grossesse dans la base (notamment sur l'allaitement) ; prise en charge avec le service référent VIH ; aucune dose dans les messages.

**Cas de test embarqués :** haut risque → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `infant_hiv_high_risk`, `phase`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 93. `OB-VIH-TTT-001` — VIH pendant la grossesse : traitement antirétroviral en urgence quel que soit le terme ou le taux de CD4, schéma à base de dolutégravir de préférence, suivi de la charge virale ; cotrimoxazole si CD4 ≤ 350/mm3 ; traitement préventif de la tuberculose (OMS 2021)

Recommandation · gravité **élevée** · priorité 75 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (VIH) · fichier `vih_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Infection par le VIH (`hiv_positive`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `cd4_count` ≤ 350 cells/mm3 — « CD4 cell count ≤350 cells/mm3 »
- `cd4_count` > 350 cells/mm3 — « CD4 cell count ≤350 cells/mm3 »

**Message affiché :**
> VIH et grossesse : traitement antirétroviral à débuter en urgence (y compris en fin de grossesse), le jour même si la femme est prête, quel que soit le stade ou le taux de CD4 ; schéma de première ligne préféré : dolutégravir avec deux INTI ; suivi par la charge virale ; co-infection VHB : schéma contenant du ténofovir et vaccination du nouveau-né dès la naissance ; tuberculose active éliminée : traitement préventif de la tuberculose ; dépistage de la syphilis ; service référent VIH.
>
> *Branche (si **toutes** les conditions suivantes :; Lymphocytes CD4 (cellules/mm3) (`cd4_count`) renseigné(e); Lymphocytes CD4 (cellules/mm3) (`cd4_count`) ≤ 350 cells/mm3)* : CD4 ≤ 350/mm3 : prophylaxie par cotrimoxazole (y compris pendant la grossesse).
>
> *Branche (si **toutes** les conditions suivantes :; Lymphocytes CD4 (cellules/mm3) (`cd4_count`) renseigné(e); Lymphocytes CD4 (cellules/mm3) (`cd4_count`) > 350 cells/mm3)* : CD4 > 350/mm3 : cotrimoxazole seulement si maladie avancée (stade 3 ou 4 de l'OMS).

**Sources citées :**
- `WHO-HIV-CONSOLIDATED-2021-S010` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 22 (pages du PDF), Good practice statement (non gradé), recommandation) : « ART should be initiated urgently among all pregnant and breastfeeding women living with HIV, even if they are identified late in pregnancy or postpartum, because the most effective way to prevent HIV vertical transmission is to reduce maternal viral load. »
- `WHO-HIV-CONSOLIDATED-2021-S014` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 23 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence, recommandation) : « ART should be initiated for all people living with HIV regardless of WHO clinical stage and at any CD4 cell count. • Pregnant and breastfeeding women »
- `WHO-HIV-CONSOLIDATED-2021-G012` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 23 (pages du PDF), voir la mention imprimée : « strong recommendation: high-certainty evidence for adults and adolescents; low-certainty evidence for children », recommandation) : « Rapid ART initiation should be offered to all people living with HIV following a confirmed HIV diagnosis and clinical assessment »
- `WHO-HIV-CONSOLIDATED-2021-G013` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 23 (pages du PDF), voir la mention imprimée : « strong recommendation: high-certainty evidence for adults and adolescents; low-certainty evidence for children », recommandation) : « ART initiation should be offered on the same day to people who are ready to start »
- `WHO-HIV-CONSOLIDATED-2021-G018` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 24 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence, recommandation) : « 1. DTG in combination with an NRTI backbone is recommended as the preferred first-line regimen for people living with HIV initiating ART. • Adults and adolescents »
- `WHO-HIV-CONSOLIDATED-2021-G025` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 25 (pages du PDF), forte (« strong recommendation ») ; low-certainty evidence, recommandation) : « Viral load is recommended as the preferred monitoring approach to diagnose and confirm treatment failure »
- `WHO-HIV-CONSOLIDATED-2021-S024` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 34 (pages du PDF), conditionnelle (« conditional recommendation ») ; moderate-certainty evidence, recommandation) : « Women coinfected with HIV and HBV should be receiving TDF-based ART, which will provide prophylaxis to prevent the mother-to-child transmission of HBV. This is in addition to three-dose HBV vaccination for all infants, including timely birth dose »
- `WHO-HIV-CONSOLIDATED-2021-S018` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 31 (pages du PDF), forte (« strong recommendation ») ; high-certainty evidence, recommandation) : « Adults and adolescents living with HIV who are unlikely to have active TB should receive TB preventive treatment as part of a comprehensive package of HIV care. Treatment should also be given to those receiving ART, to pregnant women and to those who have previously been treated for TB, irrespective of the degree of immunosuppression and even if latent TB infection testing is unavailable »
- `WHO-TB-TPT-2024-R1` (OMS (WHO), WHO consolidated guidelines on tuberculosis. Module 1: prevention - tuberculosis preventive treatment, second edition (2024), p. 21 (pages du PDF), forte (« Strong recommendation ») ; high certainty of the estimates of effect, recommandation) : « Adults and adolescents living with HIV who are unlikely to have TB disease on an appropriate clinical evaluation or according to national guidelines should receive TB preventive treatment as part of a comprehensive package of HIV care. Treatment should also be given to those on antiretroviral treatment, to pregnant women and to those who have previously been treated for TB, irrespective of the degree of immunosuppression and even if testing for TB infection is unavailable. »
- `WHO-HIV-CONSOLIDATED-2021-S026` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 36 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence, recommandation) : « The WHO sexually transmitted infection guideline recommends screening all pregnant women for syphilis during the first antenatal care visit »
- `WHO-HIV-CONSOLIDATED-2021-S015` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 29 (pages du PDF), forte (« strong recommendation ») ; moderate-certainty evidence, recommandation) : « Co-trimoxazole prophylaxis is recommended for adults (including pregnant women) with severe or advanced HIV clinical disease (WHO stage 3 or 4) and/or with CD4 cell count ≤350 cells/mm3 »
- `WHO-HIV-CONSOLIDATED-2021-S016` (OMS (WHO), Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring: recommendations for a public health approach (2021), p. 29 (pages du PDF), conditionnelle (« conditional recommendation ») ; low-certainty evidence, recommandation) : « Co-trimoxazole prophylaxis may be discontinued for adults (including pregnant women) with HIV who are clinically stable on ART, with evidence of immune recovery and viral suppression »

**Notes d'interprétation :** CD4 en cellules/mm3 ; seuil inclus (« ≤350 »).

**Limites :** Lignes directrices consolidées de l'OMS 2021 (contextes à ressources variées) ; aucune recommandation française VIH et grossesse dans la base (notamment sur l'allaitement) ; prise en charge avec le service référent VIH ; aucune dose dans les messages.

**Cas de test embarqués :** CD4 200 → remplie

**Données depuis le dossier de l'application :** complète

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 94. `OB-VWD-001` — Maladie de Willebrand et accouchement : cible d'activité du facteur Willebrand de 0,50 à 1,50 UI/mL pour l'anesthésie neuraxiale ; acide tranexamique dans le post-partum (ASH 2021)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine obstetrique (hémostase) · fichier `willebrand.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Maladie de Willebrand ou taux bas de facteur Willebrand (`von_willebrand_disease`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `vwf_activity_iu_ml` < 0.5 IU/mL — « 0.50 to 1.50 IU/mL »
- `vwf_activity_iu_ml` ≥ 0.5 IU/mL — « 0.50 to 1.50 IU/mL »

**Message affiché :**
> Maladie de Willebrand pendant la grossesse : plan d'accouchement avec l'équipe d'hémostase ; anesthésie neuraxiale possible si l'activité du facteur Willebrand est dans la cible (0,50 à 1,50 UI/mL plutôt qu'au-delà de 1,50) ; acide tranexamique dans le post-partum (type 1 ou taux bas, possiblement types 2 et 3).
>
> *Branche (si **toutes** les conditions suivantes :; Activité du facteur Willebrand (UI/mL) (`vwf_activity_iu_ml`) renseigné(e); Activité du facteur Willebrand (UI/mL) (`vwf_activity_iu_ml`) < 0.5 IU/mL)* : Activité < 0,50 UI/mL : sous la cible pour l'anesthésie neuraxiale ; avis du centre d'hémostase.
>
> *Branche (si **toutes** les conditions suivantes :; Activité du facteur Willebrand (UI/mL) (`vwf_activity_iu_ml`) renseigné(e); Activité du facteur Willebrand (UI/mL) (`vwf_activity_iu_ml`) ≥ 0.5 IU/mL)* : Activité ≥ 0,50 UI/mL : dans la cible (0,50 à 1,50) pour l'anesthésie neuraxiale si elle est jugée adaptée ; pas besoin de viser au-delà de 1,50.

**Sources citées :**
- `ASH-VWD-2021-R7` (ASH / ISTH / NHF / WFH, ASH ISTH NHF WFH 2021 guidelines on the management of von Willebrand disease (2021), p. 18 (pages du PDF), conditionnelle (« conditional recommendation ») ; very low certainty in the evidence of effects ⊕◯◯◯, recommandation) : « In women with VWD for whom neuraxial anesthesia during labor is deemed suitable, the panel suggests targeting a VWF activity level of 0.50 to 1.50 IU/mL over targeting an activity level of >1.50 IU/mL to allow neuraxial anesthesia (conditional recommendation based on very low certainty in the evidence of effects ⊕◯◯◯). »
- `ASH-VWD-2021-R8` (ASH / ISTH / NHF / WFH, ASH ISTH NHF WFH 2021 guidelines on the management of von Willebrand disease (2021), p. 19 (pages du PDF), conditionnelle (« conditional recommendation ») ; low certainty in the evidence of effects ⊕⊕◯◯, recommandation) : « The guideline panel suggests the use of tranexamic acid over not using it in women with type 1 VWD or low VWF levels (and this may also apply to types 2 and 3 VWD) during the postpartum period) (conditional recommendation based on low certainty in the evidence of effects ⊕⊕◯◯). »

**Notes d'interprétation :** Activité du facteur Willebrand en UI/mL ; cible incluse.

**Limites :** ASH/ISTH/NHF/WFH 2021 ; recommandations conditionnelles à faible niveau de preuve ; prise en charge avec le centre de traitement de l'hémophilie ; aucune dose.

**Cas de test embarqués :** 0,3 → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `von_willebrand_disease`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 95. `OB-VZV-EXPO-001` — Contact avec la varicelle pendant la grossesse : vérifier l'immunité ; non immune après contact significatif, prophylaxie par aciclovir ou valaciclovir oral de J7 à J14 (immunoglobulines si antiviraux impossibles, jusqu'à J10) (RCOG GTG 13)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (infections virales) · fichier `infections_virales_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Contact significatif avec la varicelle ou le zona (`vzv_significant_exposure`) = oui
  - **PAS** :
    - Immunité contre la varicelle (antécédent de varicelle ou de zona, vaccination, ou sérologie IgG) (`vzv_immunity`) ∈ {immune}

**Message affiché :**
> Contact avec la varicelle ou le zona : préciser la nature du contact et la réceptivité ; signaler tout début d'éruption ; femme non immune exposée : potentiellement contagieuse de J8 à J21 (J8 à J28 si immunoglobulines) ; nouvelle exposition sans séroconversion : nouvelle cure d'antiviral à partir de J7.
>
> *Branche (si Immunité contre la varicelle (antécédent de varicelle ou de zona, vaccination, ou sérologie IgG) (`vzv_immunity`) ∈ {incertain})* : Antécédent incertain ou absent (ou originaire d'un pays tropical ou subtropical) : sérologie pour déterminer l'immunité.
>
> *Branche (si **toutes** les conditions suivantes :; Immunité contre la varicelle (antécédent de varicelle ou de zona, vaccination, ou sérologie IgG) (`vzv_immunity`) ∈ {non_immune}; Contre-indication ou effets indésirables des antiviraux (`antiviral_contraindicated`) = oui)* : Antiviraux contre-indiqués ou mal tolérés : immunoglobulines anti-VZV à envisager, efficaces jusqu'à 10 jours après le contact.
>
> *Branche (si **toutes** les conditions suivantes :; Immunité contre la varicelle (antécédent de varicelle ou de zona, vaccination, ou sérologie IgG) (`vzv_immunity`) ∈ {non_immune}; Contre-indication ou effets indésirables des antiviraux (`antiviral_contraindicated`) = non)* : Non immune après contact significatif : prophylaxie post-exposition par aciclovir (ou valaciclovir) oral du 7e au 14e jour après le contact.

**Sources citées :**
- `RCOG-GTG13-2024-R006` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 2, p. 7, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « When contact occurs with chickenpox or shingles, a careful history must be taken to confirm the significance of the contact and the susceptibility of the patient. »
- `RCOG-GTG13-2024-R011` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 7, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women who have had exposure to chickenpox or shingles (regardless of whether or not they have received aciclovir or VZIG should be asked to notify their doctor or midwife early if a rash develops. [Updated 2024] »
- `RCOG-GTG13-2024-R010` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 2, p. 7, Grade D (RCOG), recommandation) : « Non-immune pregnant women who have been exposed to chickenpox should be managed as potentially infectious from 8–28 days after exposure if they receive VZIG and from 8–21 days after exposure if they do not receive VZIG. »
- `RCOG-GTG13-2024-R013` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 7, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « If there is further exposure to chickenpox and seroconversion has not occurred, a second course of antiviral can be prescribed from seven days after the exposure. If VZIG is used for PEP, it can be repeated if the exposure occurs three weeks or more after the last dose. [New 2024] »
- `RCOG-GTG13-2024-R007` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 2, p. 7, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Pregnant women with an uncertain or no previous history of chickenpox, or who come from tropical or subtropical countries, who have been exposed to infection should have a blood test to determine VZV immunity or non-immunity. »
- `RCOG-GTG13-2024-R009` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 2, p. 7, Grade D (RCOG), recommandation) : « When there is a contraindication or adverse effects to antivirals, VZIG may be considered as PEP. VZIG is effective when given up to 10 days after contact (in the case of continuous exposures, this is defined as 10 days from the appearance of the rash in the index case). [New 2024] »
- `RCOG-GTG13-2024-R008` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 2, p. 7, Grade D (RCOG), recommandation) : « If the pregnant woman is not immune to VZV and she has had a significant exposure, she should be offered Post Exposure Prophylaxis (PEP). Oral antiviral therapy i.e. aciclovir (or valaciclovir) is recommended as the first choice for PEP by the UKHSA. It should be given from Day 7 to 14 post exposure. [Updated 2024] »
- `RCOG-GTG13-2024-R019` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Aciclovir and valaciclovir are not licensed for use in pregnancy but can be prescribed in the best interest of the woman, on the basis of available evidence, in consultation with her. [Updated 2024] »

**Notes d'interprétation :** Immunité saisie par le médecin ; antiviraux hors AMM pendant la grossesse selon la source.

**Limites :** RCOG GTG 13 (2024, varicelle pendant la grossesse) ; organisation britannique (UKHSA) ; aucune dose d'aciclovir, de valaciclovir ni d'immunoglobulines dans les énoncés de la base.

**Cas de test embarqués :** non immune → remplie ; immune → non remplie

**Données depuis le dossier de l'application :** partielle (manquent : `vzv_immunity`, `vzv_significant_exposure`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 96. `OB-VZV-VARICELLE-001` — Varicelle pendant la grossesse : aciclovir oral si consultation dans les 24 h de l'éruption à partir de 20+0 SA (à envisager avant) ; forme sévère : aciclovir intraveineux et hospitalisation ; avis de médecine fœtale ; éviter la naissance dans les 7 jours suivant l'éruption en fin de grossesse (RCOG GTG 13)

Recommandation · gravité **élevée** · priorité 70 · version 1.0.0 · signée le 2026-12-09 · domaine obstetrique (infections virales) · fichier `infections_virales_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- Varicelle en cours (`chickenpox_current`) = oui

**Seuils et ancrage mot pour mot dans la source :**
- `hours_since_rash_onset` ≤ 24 hours — « within 24 hours of the onset of the rash »
- `ga_weeks` ≥ 20 weeks — « 20+0 weeks of gestation or beyond »
- `hours_since_rash_onset` ≤ 24 hours — « within 24 hours of the onset of the rash »
- `ga_weeks` < 20 weeks — « before 20+0 weeks »
- `hours_since_rash_onset` > 24 hours — « within 24 hours of the onset of the rash »

**Message affiché :**
> Varicelle pendant la grossesse : contacter immédiatement le médecin ; isolement vis-à-vis des autres femmes enceintes et des nouveau-nés jusqu'à la croûte des lésions (environ 5 jours) ; soins symptomatiques et hygiène ; pas d'immunoglobulines une fois l'éruption apparue ; consulter immédiatement en cas de symptômes respiratoires ou d'aggravation ; morbidité accrue chez l'adulte (pneumopathie, hépatite, encéphalite) ; varicelle avant 28 SA : faible risque de syndrome de varicelle fœtale, avis de médecine fœtale à 16-20 SA ou 5 semaines après l'infection ; amniocentèse discutée seulement après cicatrisation ; infection dans les 4 dernières semaines : éviter si possible une naissance programmée dans les 7 jours suivant l'éruption ; prévenir le néonatologiste ; allaitement possible ; péridurale en peau saine.
>
> *Branche (si Varicelle sévère (signes respiratoires, neurologiques, hémorragiques, éruption profuse, aggravation) (`chickenpox_severe`) = oui)* : Varicelle sévère : hospitalisation immédiate en isolement et aciclovir intraveineux ; prise en charge pluridisciplinaire (obstétricien, virologue, néonatologiste).
>
> *Branche (si **toutes** les conditions suivantes :; Varicelle sévère (signes respiratoires, neurologiques, hémorragiques, éruption profuse, aggravation) (`chickenpox_severe`) = non; Délai depuis le début de l'éruption (heures) (`hours_since_rash_onset`) ≤ 24 hours; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) ≥ 20 weeks)* : Consultation dans les 24 heures de l'éruption, à partir de 20+0 SA : aciclovir oral.
>
> *Branche (si **toutes** les conditions suivantes :; Varicelle sévère (signes respiratoires, neurologiques, hémorragiques, éruption profuse, aggravation) (`chickenpox_severe`) = non; Délai depuis le début de l'éruption (heures) (`hours_since_rash_onset`) ≤ 24 hours; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 20 weeks)* : Consultation dans les 24 heures de l'éruption, avant 20+0 SA : aciclovir oral à envisager.
>
> *Branche (si **toutes** les conditions suivantes :; Varicelle sévère (signes respiratoires, neurologiques, hémorragiques, éruption profuse, aggravation) (`chickenpox_severe`) = non; Délai depuis le début de l'éruption (heures) (`hours_since_rash_onset`) > 24 hours)* : Au-delà de 24 heures après l'éruption : critère de l'aciclovir oral de la source non rempli ; surveillance et consultation en cas d'aggravation.

**Sources citées :**
- `RCOG-GTG13-2024-R015` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Pregnant women who develop a chickenpox rash should immediately contact their general practitioner. »
- `RCOG-GTG13-2024-R012` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 7, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « A pregnant woman who develops a chickenpox rash should be isolated from other pregnant women when she attends a general practice surgery or a hospital for assessment. »
- `RCOG-GTG13-2024-R016` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women should avoid contact with potentially susceptible individuals, e.g. other pregnant women and neonates, until the lesions have crusted over. This is usually about 5 days after the onset of the rash. »
- `RCOG-GTG13-2024-R017` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Symptomatic treatment and hygiene is advised to prevent secondary bacterial infection of the lesions. »
- `RCOG-GTG13-2024-R021` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Grade D (RCOG), recommandation) : « VZIG has no therapeutic benefit once chickenpox has developed and should therefore not be used in pregnant women who have developed a chickenpox rash. »
- `RCOG-GTG13-2024-R022` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 11, Grade D (RCOG), recommandation) : « The pregnant woman with chickenpox should be asked to contact her doctor immediately if she develops respiratory symptoms or any other deterioration in her condition. Women who develop the symptoms or signs of severe chickenpox should be referred immediately to hospital. »
- `RCOG-GTG13-2024-R014` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 9, Grade C (RCOG), recommandation) : « Clinicians should be aware of the increased morbidity associated with varicella infection in adults, including pneumonia, hepatitis and encephalitis. Rarely, it may result in death. »
- `RCOG-GTG13-2024-R028` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 12, Grade C (RCOG), recommandation) : « If the pregnant woman develops varicella or shows serological conversion in the first 28 weeks of pregnancy, she has a small risk of FVS and she should be informed of the implications. »
- `RCOG-GTG13-2024-R029` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 12, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women who develop chickenpox in pregnancy should be referred to a fetal medicine specialist, at 16–20 weeks or 5 weeks after infection, for discussion and detailed ultrasound examination. »
- `RCOG-GTG13-2024-R030` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 12, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Given that amniocentesis has a strong negative predictive value but a poor positive predictive value in detecting fetal damage that cannot be detected by non-invasive methods, women who develop varicella infection during pregnancy should be counselled about the risks versus benefits of amniocentesis to detect varicella DNA by polymerase chain reaction (PCR). »
- `RCOG-GTG13-2024-R031` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 12, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Amniocentesis should not be performed before the skin lesions have completely healed. »
- `RCOG-GTG13-2024-R032` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 13, Grade D (RCOG), recommandation) : « If maternal infection occurs in the last 4 weeks of a woman’s pregnancy, there is a significant risk of varicella infection of the newborn. A planned delivery should normally be avoided for at least 7 days after the onset of the maternal rash to allow for the passive transfer of antibodies from mother to child, provided that continuing the pregnancy does not pose any additional risks to the mother or baby. »
- `RCOG-GTG13-2024-R033` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 13, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « A neonatologist should be informed of the birth of all babies born to women who have developed chickenpox at any gestation during pregnancy. »
- `RCOG-GTG13-2024-R034` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 13, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women with chickenpox should breastfeed if they wish to and are well enough to do so. »
- `RCOG-GTG13-2024-R026` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 11, Grade D (RCOG), recommandation) : « When epidural or spinal anaesthesia is undertaken in women with chickenpox, a site free of cutaneous lesions should be chosen for needle placement. »
- `RCOG-GTG13-2024-R025` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 11, Grade D (RCOG), recommandation) : « The timing and mode of delivery of the pregnant woman with chickenpox must be individualised. »
- `RCOG-GTG13-2024-R020` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Grade D (RCOG), recommandation) : « Intravenous aciclovir should be given to all pregnant women with severe chickenpox. »
- `RCOG-GTG13-2024-R023` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 11, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « A hospital assessment should be considered in a woman at high risk of severe or complicated chickenpox even in the absence of concerning symptoms or signs. This assessment needs to take place in an area where she will not come into contact with other pregnant women. Appropriate treatment should be decided in consultation with a multidisciplinary team that includes an obstetrician or fetal medicine specialist, a virologist and a neonatologist. »
- `RCOG-GTG13-2024-R024` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 4, p. 11, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Women hospitalised with varicella should be nursed in isolation from babies, potentially susceptible pregnant women or non-immune staff. »
- `RCOG-GTG13-2024-R018` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Grade C (RCOG), recommandation) : « Oral aciclovir should be prescribed for pregnant women with chickenpox if they present within 24 hours of the onset of the rash and if they are 20+0 weeks of gestation or beyond. Use of aciclovir before 20+0 weeks should also be considered. »
- `RCOG-GTG13-2024-R019` (RCOG, Chickenpox in Pregnancy (Green-top Guideline No. 13) (2015), p. 3, p. 10, Point de bonne pratique ✓ (RCOG, good practice point), recommandation) : « Aciclovir and valaciclovir are not licensed for use in pregnancy but can be prescribed in the best interest of the woman, on the basis of available evidence, in consultation with her. [Updated 2024] »

**Notes d'interprétation :** Délai depuis l'éruption saisi en heures ; antiviraux hors AMM pendant la grossesse selon la source.

**Limites :** RCOG GTG 13 (2024, varicelle pendant la grossesse) ; organisation britannique (UKHSA) ; aucune dose d'aciclovir, de valaciclovir ni d'immunoglobulines dans les énoncés de la base.

**Cas de test embarqués :** 24 SA, 12 h → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `chickenpox_current`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 97. `ON-CCU-COLPO-001` — HPV positif et cytologie réflexe ASC-US ou plus : colposcopie (HAS 2019)

Recommandation · gravité **élevée** · priorité 35 · version 1.0.0 · signée le 2026-12-05 · domaine oncologie (dépistage du cancer du col) · fichier `oncologie.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- Cytologie réflexe après test HPV positif (`reflex_cytology_result`) ∈ {ASC-US ou anomalie plus sévère}

**Message affiché :**
> Recommandation de la source : rappel de la patiente pour colposcopie.

**Sources citées :**
- `HAS-HPV-DEPISTAGE-2019-R7` (HAS, Évaluation de la recherche des papillomavirus humains (HPV) en dépistage primaire des lésions précancéreuses et cancéreuses du col de l’utérus et de la place du double immuno-marquage p16/Ki67 - Synthèse (2019), p. 1-4, Recommandation en santé publique (non gradée), recommandation) : « Si le résultat de la cytologie est ASC-US ou anomalies plus sévères, la femme doit être rappelée pour colposcopie. »

**Notes d'interprétation :** Dépend d'un test HPV positif (règle ON-CCU-HPVPOS-001).

**Limites :** Le moteur ne classe pas la cytologie : le résultat est saisi tel que libellé par la source.

**Cas de test embarqués :** ASC-US → remplie ; cytologie négative → non remplie

**Données depuis le dossier de l'application :** aucune (manquent : `reflex_cytology_result`)

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 98. `ON-COL-FERT-001` — Cancer du col et préservation de la fertilité : conisation en marges saines (IA1, IA2 sans emboles, IA1 avec emboles), trachélectomie simple (IB1 sans emboles) ; pas de chimiothérapie néoadjuvante pour permettre la préservation (CNGOF 2025)

Recommandation · gravité **élevée** · priorité 55 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (cancer du col) · fichier `cancer_col.json`

**S'applique si :**
- toujours

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Souhait de préservation de la fertilité (`fertility_sparing_wished`) = oui
  - Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) renseigné(e)

**Message affiché :**
> Préservation de la fertilité : critères initiaux à respecter ; pas de chimiothérapie néoadjuvante pour rendre possible un traitement conservateur ; après trachélectomie, pas d'hystérectomie complémentaire systématique une fois le projet parental terminé ; transposition ovarienne non recommandée si adénocarcinome ou atteinte lombo-aortique.
>
> *Branche (si **au moins une** des conditions suivantes :; **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IA1, IA2}; Cancer du col : emboles lymphovasculaires (`cervical_cancer_lvsi`) = non; **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IA1}; Cancer du col : emboles lymphovasculaires (`cervical_cancer_lvsi`) = oui)* : IA1-IA2 sans emboles ou IA1 avec emboles : conisation en marges saines plutôt que trachélectomie simple.
>
> *Branche (si **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IA2}; Cancer du col : emboles lymphovasculaires (`cervical_cancer_lvsi`) = oui)* : IA2 avec emboles : pas de recommandation entre trachélectomie et conisation en marges saines.
>
> *Branche (si **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB1}; Cancer du col : emboles lymphovasculaires (`cervical_cancer_lvsi`) = non)* : IB1 sans emboles : trachélectomie simple plutôt qu'élargie, de préférence par voie vaginale ; pas de recommandation sur le cerclage.
>
> *Branche (si **toutes** les conditions suivantes :; Cancer du col de l'utérus : stade FIGO 2018 (`cervical_cancer_figo_stage`) ∈ {IB1}; Cancer du col : emboles lymphovasculaires (`cervical_cancer_lvsi`) = oui)* : IB1 avec emboles : pas de recommandation entre trachélectomie élargie et simple.

**Sources citées :**
- `CNGOF-COL-2025-PICO089-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col dont les caractéristiques initiales ne permettent pas d’indiquer un traitement conservateur de la fertilité il est recommandé de ne pas proposer de chimiothérapie néoadjuvante dans le but de permettre une préservation de la fertilité. »
- `CNGOF-COL-2025-PICO091-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant bénéficié d’une trachélectomie pour un cancer du col utérin, il est recommandé de ne pas réaliser une hystérectomie complémentaire systématique après finalisation du projet obstétrical. »
- `CNGOF-COL-2025-PICO090-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez les femmes jeunes ayant un cancer du col de l’utérus devant bénéficier d’une radio-chimiothérapie concomitante, il est recommandé de ne pas réaliser une transposition ovarienne laparoscopique (LOT) chez les femmes ayant un adénocarcinome et/ou une atteinte ganglionnaire lombo-aortique (IIIC2) du fait du risque de métastase ovarienne et/ou de récidive locorégionale. »
- `CNGOF-COL-2025-PICO084-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de stade IA1 à IA2 de type carcinome épidermoïde ou adénocarcinome sans embole, il est recommandé de réaliser une conisation en marges saines plutôt qu’une trachélectomie simple pour le traitement conservateur de la fertilité. »
- `CNGOF-COL-2025-PICO085-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de stade IA1 de type carcinome épidermoïde ou adénocarcinome avec embole, il est recommandé de réaliser une conisation en marges saines plutôt qu’une trachélectomie simple pour le traitement conservateur de la fertilité. »
- `CNGOF-COL-2025-PICO085-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Pas de recommandation (données de la littérature insuffisantes), recommandation) : « Chez une femme ayant un cancer du col de stade IA2 de type carcinome épidermoïde ou adénocarcinome avec embole, les données actuelles de la littérature ne permettent pas de recommander une trachélectomie plutôt qu’une conisation en marges saines dans le but d’en améliorer le pronostic. »
- `CNGOF-COL-2025-PICO086-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Chez une femme ayant un cancer du col de stade IB1 de type carcinome épidermoïde ou adénocarcinome sans embole, il est recommandé de réaliser une trachélectomie simple plutôt qu’une trachélectomie élargie pour le traitement conservateur de la fertilité. »
- `CNGOF-COL-2025-PICO086-2` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Recommandation faible (GRADE) ; Qualité de la preuve basse (GRADE), recommandation) : « Lors de la réalisation d’une trachélectomie simple pour le traitement d’un cancer du col IB1 de type carcinome épidermoïde ou adénocarcinome sans embole, il est recommandé de privilégier la voie vaginale. »
- `CNGOF-COL-2025-PICO088-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Pas de recommandation (données de la littérature insuffisantes), recommandation) : « Chez une femme ayant un cancer du col pour laquelle une trachélectomie est indiquée, les données actuelles de la littérature ne permettent pas d’émettre de recommandation sur la réalisation d’un cerclage systématique pour améliorer le pronostic obstétrical en cas de grossesse ultérieure. »
- `CNGOF-COL-2025-PICO087-1` (CNGOF (et sociétés partenaires), Le cancer du col de l'utérus : recommandations pour la pratique clinique (2025), PDF p. 8 (Tableau 1), Pas de recommandation (données de la littérature insuffisantes), recommandation) : « Chez une femme ayant un cancer du col de stade IB1 avec emboles, les données actuelles de la littérature ne permettent pas de recommander la réalisation d’une trachélectomie élargie par rapport à une trachélectomie simple dans le but d’en améliorer le pronostic. »

**Notes d'interprétation :** Emboles saisis par le médecin.

**Limites :** RPC CNGOF/FRANCOGYN 2025 (cancer du col) ; décision en réunion de concertation pluridisciplinaire ; aucune dose (radio-chimiothérapie, immunothérapie).

**Cas de test embarqués :** IB1 sans embole → remplie

**Données depuis le dossier de l'application :** aucune (manquent : `cervical_cancer_figo_stage`, `fertility_sparing_wished`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 99. `ON-FP-001` — Traitement gonadotoxique prévu : information sur la fertilité et la préservation, évaluation du risque gonadotoxique et de la réserve ovarienne, vitrification ovocytaire ou embryonnaire, cryoconservation de tissu ovarien si non faisable ; orientation accélérée (ESHRE 2020, NICE NG257)

Recommandation · gravité **élevée** · priorité 60 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (onco-fertilité) · fichier `preservation_fertilite.json`

**S'applique si :**
- **PAS** :
  - **toutes** les conditions suivantes :
    - Grossesse en cours (`pregnant`) renseigné(e)
    - Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Traitement gonadotoxique prévu (chimiothérapie, radiothérapie pelvienne, autre) (`gonadotoxic_treatment_planned`) = oui
  - Insuffisance ovarienne prématurée diagnostiquée (`poi_diagnosed`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `amh` < 0.5 ng/mL — « AMH < 0.5 ng/ml »

**Message affiché :**
> Traitement gonadotoxique prévu : orientation accélérée vers un spécialiste de la fertilité ; information sur l'impact de la maladie et des traitements sur la fonction ovarienne et la fertilité et sur les options de préservation ; aides à la décision et soutien psychologique ; évaluation individuelle en équipe pluridisciplinaire ; risque gonadotoxique selon le traitement, la patiente et la maladie ; AMH avant traitement (cancer du sein, hémopathie) pour prédire la récupération, pas la fertilité ultérieure.
>
> *Branche (si Insuffisance ovarienne prématurée diagnostiquée (`poi_diagnosed`) = oui)* : Insuffisance ovarienne prématurée avérée : préservation de la fertilité non recommandée.
>
> *Branche (si **toutes** les conditions suivantes :; AMH (ng/mL ; pmol/L non converti) (`amh`) renseigné(e); AMH (ng/mL ; pmol/L non converti) (`amh`) < 0.5 ng/mL)* : AMH < 0,5 ng/mL : réserve basse, conseil individualisé, bénéfice de la préservation incertain ; cryoconservation de tissu ovarien probablement pas proposée (efficacité discutable après 36 ans).
>
> *Branche (si Insuffisance ovarienne prématurée diagnostiquée (`poi_diagnosed`) = non)* : Options : vitrification ovocytaire (ou partage ovocytes et embryons si couple), cryoconservation embryonnaire (perte d'autonomie reproductive possible) ; stimulation en protocole antagoniste, démarrage à tout moment du cycle si urgence, létrozole associé si maladie hormonosensible ; cryoconservation de tissu ovarien si traitement à risque modéré ou élevé et vitrification non faisable ; transposition ovarienne possible avant irradiation pelvienne ; taux de succès propres au centre, possiblement plus bas en contexte de cancer.

**Sources citées :**
- `NICE-NG257-2026-1.16.9` (NICE, Fertility problems: assessment and treatment (NICE guideline NG257) (2026), p. 21, Forte - formulation NICE « offer » (preuve claire et solide de bénéfice), recommandation) : « Offer to expedite fertility specialist referral where treatment is planned that may result in infertility (such as treatment for cancer). See the section on fertility preservation for medical indications. »
- `ESHRE-FP-2020-T1.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T1, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « Clinicians should provide information to patients regarding (i) impact of cancer, other diseases and their treatments on reproductive function; (ii) impact of cancer, other diseases and their treatment on fertility, (iii) FP options; (iv) issues related to cryopreservation storage after FP, (v) infertility and fertility treatments; (vi) pregnancy after gonadotoxic treatment or underlying condition; and (vii) other childbearing and parenting options (Peate et al., 2009; Goossens et al., 2014; Silva et al., 2018) (see Supplementary data I for more details). »
- `ESHRE-FP-2020-T2.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T2, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « It is recommended to provide decision aids to patients who are considering FP (Peate et al., 2009; Anazodo et al., 2019; Wang et al., 2019). »
- `ESHRE-FP-2020-T3.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T3, forte ; ⊕◯◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « It is recommended that patients are offered psychological support and counselling when dealing with FP decisions, although the extent of the clinical benefit has not been studied (Chiavari et al., 2015; Greenwood et al., 2018; Logan et al., 2018; Anazodo et al., 2019). »
- `ESHRE-FP-2020-T5.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T5, GPP (good practice point, sans gradation), recommandation) : « Patients require an individual assessment of the indications and risks prior to FP interventions. »
- `ESHRE-FP-2020-T5.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T5, GPP (good practice point, sans gradation), recommandation) : « A multidisciplinary team is recommended to have an accurate assessment of risks. »
- `ESHRE-FP-2020-T6.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T6, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « To estimate the individual risk of gonadotoxicity, the characteristics of the proposed treatment, the patient and the disease should be considered (Tauchmanova et al., 2003; Bernhard et al., 2007; Anderson and Cameron, 2011; Abusief et al., 2012; Lawrenz et al., 2012; van der Kaaij et al., 2012; Valentini et al., 2013; Akhtar et al., 2015; Ruddy et al., 2015; Lekovich et al., 2016; Silva et al., 2016; Freour et al., 2017; Lambertini et al., 2017, 2019a,d; Dezellus et al., 2017a; Anderson et al., 2017b,c). »
- `ESHRE-FP-2020-T7.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T7, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « Assessment of pre-treatment ovarian function, in particular through AMH levels, in premenopausal women with a diagnosis of breast cancer or haematological malignancy is recommended to predict post-treatment recovery of ovarian function (Anderson et al., 2013; Dillon et al., 2013; Peigne and Decanter, 2014; Su et al., 2014; Silva et al., 2016; Dezellus et al., 2017b). »
- `ESHRE-FP-2020-T7.3` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T7, faible ; ⊕◯◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « Pre-treatment AMH levels should not be used as an indicator of post-treatment fertility (Hamy et al., 2016). »
- `ESHRE-FP-2020-T7.4` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T7, forte ; ⊕◯◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « When estimating the risk of post-treatment POI, age, proposed gonadotoxic treatment type and dose, as well as pre-treatment AMH levels, should be taken into consideration (Anderson et al., 2013; Su et al., 2014; Barnabei et al., 2015). »
- `ESHRE-FP-2020-T5.3` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T5, GPP (good practice point, sans gradation), recommandation) : « For women with overt premature ovarian insufficiency (POI), FP is not recommended. »
- `ESHRE-FP-2020-T7.9` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T7, GPP (good practice point, sans gradation), recommandation) : « For women with reduced ovarian reserve (Bologna criteria, AMH <0.5 ng/ml), advice needs to be individualized and the value of FP is unclear. »
- `ESHRE-FP-2020-T12.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T12, faible ; ⊕◯◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « OTC should probably not be offered to patients with low ovarian reserve (AMH < 0.5 ng/ml and AFC < 5) or advanced age considering the unfavourable risk/benefit. Current evidence suggest that the efficiency of OTC procedure is questionable above 36 years of age (Paradisi et al., 2016; Diaz-Garcia et al., 2018; Gellert et al., 2018). »
- `ESHRE-FP-2020-T9.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T9, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « Oocyte cryopreservation should be offered as an established option for FP (Rienzi et al., 2012; Cobo et al., 2013; Druckenmiller et al., 2016; Massarotti et al., 2017; Cobo et al., 2018; Rodriguez-Wallberg et al., 2019b). »
- `ESHRE-FP-2020-T9.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T9, GPP (good practice point, sans gradation), recommandation) : « Women with a partner should be offered the option to cryopreserve unfertilized oocytes or to split the oocytes to attempt both embryo and oocyte cryopreservation. »
- `ESHRE-FP-2020-T11.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T11, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « Embryo cryopreservation is an established option for FP (Dolmans et al., 2005; Barcroft et al., 2013; Courbiere et al., 2013; Debrock et al., 2015; Dolmans et al., 2015; Rienzi et al., 2017; Alvarez and Ramanathan, 2018; Cobo et al., 2018; Rodriguez-Wallberg et al., 2019a). »
- `ESHRE-FP-2020-T11.2` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T11, GPP (good practice point, sans gradation), recommandation) : « Women should be informed about the risk of losing reproductive autonomy and possible issues with ownership of stored embryos. »
- `ESHRE-FP-2020-T8.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T8, forte ; ⊕◯◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « For ovarian stimulation in women seeking FP for medical reasons, the GnRH antagonist protocol is recommended for its feasibility in urgent situations, short time and safety reasons (The ESHRE Guideline Group on Ovarian Stimulation et al., 2020). »
- `ESHRE-FP-2020-T8.3` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T8, faible ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « In urgent FP cycles, random-start ovarian stimulation is an option (Marklund et al., 2020; The ESHRE Guideline Group on Ovarian Stimulation et al., 2020). »
- `ESHRE-FP-2020-T8.5` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T8, GPP (good practice point, sans gradation), recommandation) : « In ovarian stimulation for FP in oestrogen-sensitive diseases the concomitant use of anti-oestrogen therapy, such as letrozole, is probably recommended. »
- `ESHRE-FP-2020-T12.1` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T12, forte ; ⊕⊕◯◯ (certitude des preuves GRADE, symboles de la source), recommandation) : « It is recommended to offer OTC in patients undergoing moderate/high-risk gonadotoxic treatment where oocyte/embryo cryopreservation is not feasible, or at patient preference (Pacheco and Oktay, 2017; Gellert et al., 2018). »
- `ESHRE-FP-2020-T12.7` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T12, GPP (good practice point, sans gradation), recommandation) : « Ovarian transposition can be performed at the same time as OTC in patients who will receive pelvic irradiation. »
- `ESHRE-FP-2020-T9.3` (ESHRE, ESHRE guideline: female fertility preservation (2020), texte intégral XML (sans pagination), tableau T9, GPP (good practice point, sans gradation), recommandation) : « Women should be informed of accurate, centre-specific expertise and live birth rates. They should also be informed that success rates after cryopreservation of oocytes at the time of a cancer diagnosis may be lower than in women without cancer. »

**Notes d'interprétation :** AMH en ng/mL ; seuil de 0,5 strict (« < 0.5 »).

**Limites :** ESHRE 2020 (préservation de la fertilité féminine) ; cadre réglementaire français de l'AMP et de l'autoconservation non encodé ; aucune dose.

**Cas de test embarqués :** AMH 2 → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `gonadotoxic_treatment_planned`, `poi_diagnosed`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---

### 100. `ON-PREG-001` — Cancer gynécologique pendant la grossesse : équipe pluridisciplinaire et centre spécialisé, traitement aussi proche que possible du standard ; pas de chimiothérapie avant 12 SA, ni après 35 SA (toutes les 3 semaines) ou 36 SA (hebdomadaire) ; naissance au moins 3 ou 2 semaines après la dernière cure ; pas de naissance prématurée iatrogène inutile (ESGO 2025)

Recommandation · gravité **élevée** · priorité 65 · version 1.0.0 · signée le 2026-12-10 · domaine oncologie (cancer et grossesse) · fichier `cancer_grossesse.json`

**S'applique si :**
- Grossesse en cours (`pregnant`) = oui

**Se déclenche si :**
- **toutes** les conditions suivantes :
  - Cancer gynécologique diagnostiqué pendant la grossesse (`gyn_cancer_in_pregnancy`) = oui
  - Chimiothérapie prévue ou en cours pendant la grossesse (aucune ; hebdomadaire ; toutes les 3 semaines) (`chemotherapy_schedule`) renseigné(e)

**Seuils et ancrage mot pour mot dans la source :**
- `ga_weeks` < 12 weeks — « Chemotherapy is not recommended before the 12th week »
- `ga_weeks` > 35 weeks — « Three-weekly chemotherapy should not be given after 35 weeks »
- `ga_weeks` > 36 weeks — « Weekly chemotherapy should not be given after 36 weeks »

**Message affiché :**
> Cancer pendant la grossesse : RCP avec périnatalogie et néonatologie, centre spécialisé ; information du couple ; traitement aussi proche que possible du standard, la grossesse n'aggravant pas le pronostic ; échographie de datation et morphologique avant le traitement, croissance fœtale sériée ; échographie et IRM sans gadolinium pour le bilan, pas de tablier plombé ; anesthésie locorégionale préférée, chirurgie non reportée si nécessaire, inclinaison latérale gauche après 20 SA ; prophylaxie thromboembolique (HBPM après chirurgie, post-partum au moins 10 jours) ; éviter une naissance prématurée iatrogène ; césarienne pour cancer invasif du col (incision corporéale) ou cancer vulvo-vaginal présent ; placenta envoyé en anatomopathologie ; pas d'allaitement si traitement systémique après l'accouchement ; soutien psychologique ; examen néonatal et suivi de l'enfant exposé.
>
> *Branche (si **toutes** les conditions suivantes :; Chimiothérapie prévue ou en cours pendant la grossesse (aucune ; hebdomadaire ; toutes les 3 semaines) (`chemotherapy_schedule`) ∈ {hebdomadaire, toutes_3_semaines}; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) < 12 weeks)* : Avant 12 SA : chimiothérapie non recommandée.
>
> *Branche (si **toutes** les conditions suivantes :; Chimiothérapie prévue ou en cours pendant la grossesse (aucune ; hebdomadaire ; toutes les 3 semaines) (`chemotherapy_schedule`) ∈ {toutes_3_semaines}; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) > 35 weeks)* : Après 35 SA : pas de chimiothérapie toutes les 3 semaines ; naissance au moins 3 semaines après la dernière cure.
>
> *Branche (si **toutes** les conditions suivantes :; Chimiothérapie prévue ou en cours pendant la grossesse (aucune ; hebdomadaire ; toutes les 3 semaines) (`chemotherapy_schedule`) ∈ {hebdomadaire}; Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) renseigné(e); Âge gestationnel (semaines décimales, dérivé) (`ga_weeks`) > 36 weeks)* : Après 36 SA : pas de chimiothérapie hebdomadaire ; naissance au moins 2 semaines après la dernière cure.
>
> *Branche (si Chimiothérapie prévue ou en cours pendant la grossesse (aucune ; hebdomadaire ; toutes les 3 semaines) (`chemotherapy_schedule`) ∈ {hebdomadaire, toutes_3_semaines})* : Chimiothérapie dans la fenêtre autorisée : évaluation obstétricale avant chaque cure (col, menace d'accouchement prématuré), Doppler de l'ACM si agents hématotoxiques ; posologie identique à celle d'une femme non enceinte, au poids réel ; naissance au moins 3 semaines (toutes les 3 semaines) ou 2 semaines (hebdomadaire) après la dernière cure.

**Sources citées :**
- `ESGO-INCIP-PREG-POCKET-2025-R001` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 8 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Staging and treatment should be discussed within a multidisciplinary team (generally at a tumor board meeting, composed according to local guidelines and complemented by perinatologist/neonatologist consultation). This discussion should be based on comprehensive and precise knowledge of prognostic and predictive factors for maternal and fetal outcomes, including morbidity, long-term side effects and quality of life. »
- `ESGO-INCIP-PREG-POCKET-2025-R002` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 8 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Patients and their partners should receive careful counseling about the suggested diagnostic and treatment plan and potential alternatives, including risks and benefits, long-term side effects of all options and the impact on quality of life. »
- `ESGO-INCIP-PREG-POCKET-2025-R003` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 8 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Work-up and treatment should be conducted in a specialized center or by a dedicated team of specialists in the diagnosis and management of gynecological cancers. »
- `ESGO-INCIP-PREG-POCKET-2025-R005` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 8 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Pregnant women should receive oncologic treatment as close as possible to the standard care for non-pregnant patients to ensure optimal maternal outcomes. »
- `ESGO-INCIP-PREG-POCKET-2025-R011` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 9 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Pregnancy itself does not worsen the prognosis of gynecological cancers, therefore pregnancy-preserving treatment should be considered. »
- `ESGO-INCIP-PREG-POCKET-2025-R065` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 16 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « After a cancer diagnosis early in pregnancy or an inadvertent pregnancy during cancer treatment, fetal ultrasound should be performed for accurate pregnancy dating. »
- `ESGO-INCIP-PREG-POCKET-2025-R068` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 16 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Before the onset of treatment, a fetal anatomy scan should be performed to identify fetal or placental abnormalities. »
- `ESGO-INCIP-PREG-POCKET-2025-R069` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 16 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Serial ultrasounds for fetal growth are recommended in patients undergoing cancer treatment, including surgery ± chemotherapy. »
- `ESGO-INCIP-PREG-POCKET-2025-R012` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 9 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Ultrasound examination is recommended for diagnosis and staging as it is a safe imaging technique during pregnancy. »
- `ESGO-INCIP-PREG-POCKET-2025-R019` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 10 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « If indicated, whole body diffusion-weighted imaging/MRI or if unavailable, abdominal MRI with chest computed tomography (CT), is recommended as the primary imaging modality for staging pregnant patients with gynecological cancer. MRI should be used according to current clinical and safety guidelines for pregnancy. »
- `ESGO-INCIP-PREG-POCKET-2025-R020` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 10 (PDF), Grade D (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « The use of gadolinium-based contrast agents during MRI examinations in pregnant women is not recommended as this can be obviated in most patients by the addition of a diffusion-weighted imaging sequence to the MRI examination. »
- `ESGO-INCIP-PREG-POCKET-2025-R022` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 10 (PDF), Grade D (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « The use of a lead apron for abdominal shielding during ionizing imaging is not recommended due to the risk of internal scatter leading to increased fetal exposure. »
- `ESGO-INCIP-PREG-POCKET-2025-R028` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 11 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Locoregional anesthesia is preferred over general anesthesia during pregnancy when feasible. »
- `ESGO-INCIP-PREG-POCKET-2025-R029` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 11 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « If general anesthesia is required, surgery should not be postponed as it is safe in all trimesters. »
- `ESGO-INCIP-PREG-POCKET-2025-R030` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 11 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « To avoid vena cava compression, a left lateral tilt (of at least 15 degrees) is recommended after 20 weeks gestation (16 weeks for twin pregnancies). »
- `ESGO-INCIP-PREG-POCKET-2025-R061` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 14 (PDF), Grade C (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « During pregnancy, it is advisable to use: • Compression stockings/intermittent pneumatic compression devices during surgery. • Prophylactic dose low-molecular-weight heparin (LMWH) at least 10 days after uncomplicated curative surgery during pregnancy. • Prophylactic dose LMWH as long as there is pelvic tumor load with an inflammatory reaction (like on chemotherapy), or compression on blood vessels, or an additional thrombosis risk factor (see Table 1). »
- `ESGO-INCIP-PREG-POCKET-2025-R062` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 14 (PDF), Grade C (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Cancer is an indication for postpartum LMWH prophylaxis for at least 10 days. With an additional risk factor (see Table 1) prophylactic use of LMWH till 6 weeks postpartum is advised. Table 1 - Most common additional risk factors for thrombosis apart from gynecological cancer »
- `ESGO-INCIP-PREG-POCKET-2025-R073` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 17 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Iatrogenic preterm birth (<37 weeks) should be avoided as it is associated with greater odds of serious neonatal complications. The decision to induce a preterm delivery needs to be balanced with maternal treatment options and should be discussed within a multidisciplinary team including a neonatologist. »
- `ESGO-INCIP-PREG-POCKET-2025-R077` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 17 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « • Cesarean delivery is recommended in cases of: • Vulvo-vaginal cancer after major surgery or with cancer still present/in situ. • Invasive cervical cancer, in which case it is important to avoid a lower uterine surgical incision or laceration toward the tumor. A corporeal/classical incision is preferred, especially for large tumors. »
- `ESGO-INCIP-PREG-POCKET-2025-R027` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 10 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « In the case of a gynecological malignancy discovered during pregnancy, the placenta should be submitted for pathological examination following delivery, including both gross and microscopic examination. »
- `ESGO-INCIP-PREG-POCKET-2025-R083` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 18 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Breastfeeding should be avoided when systemic anticancer therapy is required postpartum. »
- `ESGO-INCIP-PREG-POCKET-2025-R092` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 20 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Oncopsychologists should be included in the multidisciplinary team of caregivers for pregnant cancer patients. »
- `ESGO-INCIP-PREG-POCKET-2025-R094` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 20 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Psychological support should be offered at every stage of the treatment process during and beyond pregnancy, not only for the patient but also for their partners, family and other supportive persons using evidence-based therapies. »
- `ESGO-INCIP-PREG-POCKET-2025-R079` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 17 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « The child exposed to cancer treatment in utero needs to be examined thoroughly by a neonatologist. »
- `ESGO-INCIP-PREG-POCKET-2025-R053` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 13 (PDF), Grade D (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « • Timing of chemotherapy: • Chemotherapy is not recommended before the 12th week of gestation. • Three-weekly chemotherapy should not be given after 35 weeks of gestation (to avoid hematopoietic suppression/neonatal chemotherapy toxicity). • Weekly chemotherapy should not be given after 36 weeks of gestation. »
- `ESGO-INCIP-PREG-POCKET-2025-R074` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 17 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Timing of delivery: If the patient is receiving chemotherapy, delivery ideally is timed at least 2 weeks following the last course of weekly chemotherapy and at least 3 weeks following the last course of a 3-weekly chemotherapy to avoid potential maternal infection/sepsis due to neutropenia, and potential fetal myelosuppression at the time of delivery. »
- `ESGO-INCIP-PREG-POCKET-2025-R050` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 13 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Before each cycle of chemotherapy during pregnancy, assessment by an obstetrician should be performed to assess maternal and fetal health, and the risk of premature labor. »
- `ESGO-INCIP-PREG-POCKET-2025-R054` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 13 (PDF), Grade A (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « • Chemotherapy dosing should be identical to non-pregnant women and based on actual maternal weight. »
- `ESGO-INCIP-PREG-POCKET-2025-R070` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 16 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « After cervical surgery or right before each cycle of chemotherapy, assessment of cervical competence (or length) is advised, or signs of preterm labor should be investigated. »
- `ESGO-INCIP-PREG-POCKET-2025-R072` (ESGO, ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (2025), p. 16 (PDF), Grade B (ESGO/INCIP, IDSA-USPHS adapté), recommandation) : « Fetal anemia should be monitored using middle cerebral artery peak systolic velocity doppler when giving high-risk hematotoxic agents such as carboplatin, ifosfamide. In case of anemia (multiples of the median (MOM) >1.5) delay/stop of chemotherapy, reduction of dosage, change of chemotherapy regimen or even blood transfusion should be considered. »

**Notes d'interprétation :** Terme calculé ; seuils de 12, 35 et 36 SA (« before the 12th week », « after 35 weeks », « after 36 weeks ») ; schéma de chimiothérapie saisi par le médecin.

**Limites :** ESGO/INCIP 2025 (cancers gynécologiques pendant la grossesse, version de poche) ; aucune dose (la posologie de chimiothérapie est celle des femmes non enceintes, au poids réel).

**Cas de test embarqués :** chimio 10 SA → remplie

**Données depuis le dossier de l'application :** partielle (manquent : `chemotherapy_schedule`, `gyn_cancer_in_pregnancy`)

*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : aucun cas « non remplie » ni « non applicable ».*

**Points à vérifier :** aucun repéré automatiquement.

**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………

---
