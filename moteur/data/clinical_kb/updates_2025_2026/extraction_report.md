# Extraction clinique – mises à jour 2025-2026 (Annexe A du référentiel HawaeMD)

Ce répertoire est indépendant de la base actuelle (`data/kb/`) : rien n'y a été modifié ni écrasé.
Travail **document par document** : chaque document terminé ajoute ses lignes aux fichiers JSONL (écriture idempotente par `source_document_id`) et sa section ci-dessous.

| Fichier | Contenu |
|---|---|
| `recommendations.jsonl` | 1 ligne = 1 recommandation (ou conclusion non gradée), schéma demandé + champs de traçabilité |
| `clinical_chunks.jsonl` | chunks RAG autoportants (1 question clinique, ou 1 tableau/définition complet) |
| `source_documents.jsonl` | 1 ligne = 1 document source (URL, empreinte SHA-256, version, comptages, notes CQ) |
| `failed_extractions.jsonl` | documents inaccessibles / non trouvés, et éléments extraits partiellement (figures) |

Scripts de reproduction :
- ESHRE OS 2025 : `scripts/clinical_kb/parse_eshre_os_2025.py` puis `build_eshre_os_2025.py`
- NICE (générique, réutilisable pour NG23) : `scripts/clinical_kb/parse_nice_guideline.py` puis `build_nice_guideline.py` avec `config_nice_ng257.json`
- OMS Infertilité 2025 : `scripts/clinical_kb/parse_who_infertility_2025.py` (sur le PDF intégral puis sur le résumé B09599) puis `build_who_infertility_2025.py`
- ESHRE IVF Labs 2026 : `scripts/clinical_kb/build_eshre_ivf_lab_2026.py` (XML JATS PMC + PDF éditeur)
- CNGOF/SFD Diabète antérieur à la grossesse : `scripts/clinical_kb/build_cngof_diabete_2025.py`
- ISUOG Twin pregnancy 2025 : `scripts/clinical_kb/build_isuog_twin_2025.py` (XML JATS PMC + PDF éditeur)
- ESC CVD et grossesse 2025 : `scripts/clinical_kb/build_esc_cvd_pregnancy_2025.py` + transcription `esc_cvd_pregnancy_2025_transcription.txt`
- ATA 2026 thyroïde : `scripts/clinical_kb/build_ata_thyroid_pregnancy_2026.py` + transcription `ata_thyroid_pregnancy_2026_transcription.txt`
- CNGOF cancer du col 2025 : `scripts/clinical_kb/build_cngof_col_2025.py`
- NICE NG23 : `parse_nice_guideline.py` + `build_nice_guideline.py` avec `config_nice_ng23.json` (5e argument : texte layout pour les tableaux en colonnes)
- ISUOG 20 + 2 plans : `scripts/clinical_kb/build_isuog_20plus2_2025.py`
- Documents inaccessibles : `scripts/clinical_kb/register_inaccessible.py`

Totaux finaux (05/12/2026) : **8 746 entrées** dans `recommendations.jsonl` (8 675 VERIFIED, 71 PARTIALLY_VERIFIED dont les 66 chemins des arbres du CFE cytologie anormale), **3 367 chunks**, **178 documents sources** ; **168 fiches du référentiel** couvertes sur 169 ; `failed_extractions.jsonl` : 85 entrées.

## Avancement global

| # | Document (Annexe A) | Statut | Recos | Chunks |
|---|---|---|---|---|
| 1 | ESHRE – Ovarian stimulation for IVF/ICSI, update 2025 | **Terminé – VERIFIED** | 121 + 3 conclusions | 24 |
| 2 | NICE NG257 – Fertility problems (2026) | **Terminé – VERIFIED** (2 figures partielles) | 174 + 5 renvois + 1 section retirée | 64 |
| 3 | OMS – Infertility guideline (2025) | **Terminé – VERIFIED** (double source : guideline + résumé officiel) | 34 recos + 9 énoncés de bonne pratique + 1 absence de reco | 22 |
| 4 | ESHRE – IVF laboratories (2026) | **Terminé – VERIFIED** | 230 recos de bonne pratique + 4 lignes de tableau décisionnel + 8 sections narratives (biopsie) | 46 |
| 5 | CNGOF – Diabète et grossesse (2025) | **Terminé – VERIFIED pour le diabète antérieur à la grossesse** (CFE CNGOF-SFD) ; **NOT_FOUND pour le diabète gestationnel** | 25 propositions | 9 |
| 6 | ISUOG – Twin pregnancy (2025) | **Terminé – VERIFIED** | 52 recommandations + 2 tableaux de stadification | 28 |
| 7 | ESC – CVD and pregnancy (2025) | **Terminé – VERIFIED** (transcription des images contrôlée sur le texte du PDF éditeur : 204/204) | 204 recommandations (23 tableaux) | 26 |
| 8 | ATA – Thyroid disease in pregnancy (2026) | **Terminé – VERIFIED** (96/96 contrôlées sur le texte du PDF éditeur ; + 6 encadrés) | 96 recommandations (25 tableaux) | 32 |
| 9 | ESGO/ESTRO/ESP – Endometrial cancer (2025) | **Terminé** – manuscrit accepté (UCL) vérifié contre la version éditeur (copie BGCS) : 114 VERIFIED, 4 PARTIALLY_VERIFIED (énoncés modifiés par l'éditeur) | 118 énoncés | 33 |
| 10 | CNGOF – Cancer du col (2025) | **Terminé – VERIFIED** | 158 énoncés (35 forts, 52 faibles, 71 absences de recommandation) | 28 |
| 11 | NICE NG23 – Menopause (2026) | **Terminé – VERIFIED** (+ 2 tableaux THM structurés, 22 lignes contrôlées sur le PDF) | 85 recommandations | 37 |
| 12 | IMS – Menopause recommendations (2025) | **Terminé – VERIFIED** (version éditeur en libre accès, dépôt Otago ; correctif 2026 appliqué) | 383 énoncés | 47 |
| 13 | ISUOG – 20 + 2 planes (2025) | **Terminé – VERIFIED** (guide pratique, non gradé) | 22 plans/balayages + tableau des 65 anomalies | 23 |

---

## Document 1 – ESHRE Ovarian stimulation for IVF/ICSI, update 2025

**Source** : PDF officiel, page ESHRE « Ovarian Stimulation in IVF/ICSI »
`https://www.eshre.eu/-/media/sitecore-files/Guidelines/COS/2025/ESHRE-OS-guideline-updateSept-2026v23.pdf`
(196 p., accès 2026-11-14, SHA-256 `705eda29…921e0`). Version revue : Hum Reprod 2026;41(4):498-514, doi:10.1093/humrep/deag018 (citée par la page ESHRE ; non téléchargée).
Remplace : ESHRE OS guideline 2019 (Hum Reprod Open 2020;hoaa009). Révision prévue en 2029 (p. 186).

### Méthode
1. Téléchargement du PDF officiel (et de la version pocket, non utilisée pour l'extraction).
2. Extraction du texte (`pdftotext -enc UTF-8 -raw`) du tableau « List of all recommendations » (p. 15-23) : le texte des recommandations est **copié du PDF**, sans reformulation.
3. Pour chaque recommandation, recherche du même énoncé dans le chapitre correspondant → page de chapitre (`source_page`).
4. Force de recommandation lue dans le texte ; **qualité de preuve** (symboles ⊕, non extractibles en texte) transcrite depuis le rendu image des pages 15-23.
5. Champs structurés (dose, seuils, voie, durée…) renseignés **uniquement** quand la valeur figure dans l'énoncé ; sinon `null`.

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations numérotées extraites | 121 / 121 (R1-R121, numérotation continue contrôlée) |
| Conclusions non gradées (« / ») | 3 |
| Force : Strong / Conditional / GPP / Research only | 42 / 48 / 29 / 2 |
| Balises : nouvelles [2025] / [updated] / [reworded] / [2019] inchangées | 47 / 27 / 5 / 42 |
| Recos retrouvées dans le chapitre | 121 / 121 (R98 avec libellé légèrement différent) |
| Statut | 124 VERIFIED, 0 PARTIALLY_VERIFIED, 0 INACCESSIBLE, 0 NOT_FOUND |
| Chunks | 24 (20 questions cliniques dont 1 scindée en 2 parties, + terminologie, + grades, + tableau posologique du soutien lutéal) |

Pathologies alimentées : PM-06 (principal), PM-08 (soutien lutéal), PM-09 (SHO), PM-14 (autoconservation), PM-15 (don d'ovocytes), ON-14 (préservation oncologique) ; PM-02 en lien secondaire.

### Contenus cliniques clés extraits (avec page)
- Définitions (p. 9) : réponse forte = > 18 follicules ≥ 11 mm au déclenchement et/ou 18 ovocytes ; réponse faible = ≤ 3 follicules et/ou ≤ 3 ovocytes ; stimulation conventionnelle 150-225 IU FSH.
- Doses : dose réduite 100 à < 150 IU chez la forte répondeuse prédite (R13) ; 150-225 IU chez la normo-répondeuse (R16) ; > 300 IU non recommandé chez la faible répondeuse (R20).
- Seuil de SHO : cycles agonistes, ≥ 19 follicules ≥ 11 mm → mesures préventives, d'abord annulation du déclenchement (R94).
- Déclenchement : follicules dominants 16-22 mm le plus souvent (R84) ; hCG urinaire 5000 IU vs 10 000 IU (R97) ; triptoréline 0,1-0,4 mg (R100).
- Soutien lutéal : tableau de posologie de la progestérone conservé intact (R105, chunk dédié), fenêtre de début (R106), durée (R107), réserve sur la dydrogestérone (R108, remarque en italique conservée).
- Prévention du SHO : déclenchement agoniste + freeze-all (R114), agonistes dopaminergiques (R119), freeze-all (R120), évaluation du risque avant stimulation (R121).

### Contrôle qualité
- **Force ≠ niveau de preuve** : les deux sont stockés séparément (`recommendation_grade`, `evidence_level`). Ex. R1, R14, R20, R94, R114 sont « Strong » avec une preuve ⊕○○○ (très faible).
- **Écart de décompte** : la page web ESHRE annonce 46 nouvelles, 29 mises à jour et 4 reformulées ; le tableau du PDF compte 47 [2025], 27 [updated] et 5 [reworded]. Les balises du PDF ont été conservées telles quelles ; écart à signaler.
- **R98** : « recombinant human LH » (tableau p. 21) vs « recombinant LH » (chapitre p. 151), même contenu.
- **R108** : la balise [2019] précède une remarque en italique (malformations congénitales, causalité non établie) ; la remarque est stockée dans `document_remark`.
- **R30, R94** : symboles ≥ vérifiés sur l'image de la page (risque de perte à l'extraction texte).
- Recommandations remplacées : `supersedes` indique pour chaque reco si elle remplace la version 2019 ([updated]), la reformule ([reworded]), la reconduit ([2019]) ou est nouvelle ([2025]).
- Grossesse / post-partum : pas de contenu spécifique dans ce document (champ `pregnancy_postpartum_specifics` = null).
- Divergences inter-sociétés : renseignées après l'extraction de NICE NG257 (voir document 2) : concordance R1/R2, nuance R3, adoption explicite par NICE des parties B à G. L'OMS 2025 sera comparée à son tour.

### Limites
- L'interprétation des symboles ⊕ en « très faible / faible / modérée / élevée » suit l'échelle GRADE à 4 niveaux ; le document ne réexplique pas cette correspondance en toutes lettres.
- Les justifications détaillées et les tableaux Summary of Findings (annexe 6, fichier séparé) ne sont pas extraits ; seul leur numéro est référencé (`summary_of_findings_ref`).
- Licence : ESHRE, droits réservés ; un usage commercial dans Hawae Assist nécessite une autorisation (annexe D du référentiel). Les énoncés sont stockés en anglais, à l'identique, pour la traçabilité.

---

## Document 2 – NICE NG257 Fertility problems: assessment and treatment (2026)

**Source** : PDF officiel NICE, publié le 31 mars 2026, 91 p.
`https://www.nice.org.uk/guidance/ng257/resources/fertility-problems-assessment-and-treatment-pdf-66144022104517`
(accès 2026-11-14, SHA-256 `6c8353f8…a035cc`). Remplace NICE CG156 (2013).

### Méthode
1. Extraction du texte (`pdftotext -enc UTF-8 -raw`) des pages 9 à 57 (partie Recommendations).
2. Découpage par numéro (1.x.y) ; chaque recommandation se termine par sa balise d'année ([2004], [2026], [2013, amended 2026]…), y compris quand la balise est coupée sur deux lignes.
3. Titres de sections et chapitres repris du sommaire ; intertitres (« Semen analysis », « Karyotype »…) rattachés aux recommandations qui suivent.
4. Tableaux et figures conservés en blocs entiers ; renvois « Full details of the evidence… » capturés comme références de preuve.
5. Force : convention NICE vérifiée sur nice.org.uk (« Making decisions using NICE guidelines ») : « offer » = preuve claire et solide de bénéfice ; « consider » = bénéfice moins certain. Les autres verbes (inform, advise, use…) sont signalés comme non qualifiés par cette convention. NICE ne gradue pas chaque recommandation : `evidence_level` = null ; `evidence_reviews` cite la revue de preuves NICE (rattachée aux seules recommandations [2026]).

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations numérotées | 174 (numérotation continue 1.1.1 → 1.55.4, aucun trou, aucun doublon) |
| Balises | [2026] 58 · [2013] 28 · [2004] 42 · [2013, amended 2026] 18 · [2004, amended 2026] 15 · [2004, amended 2013] 13 |
| Formulation | offer 48 · consider 21 · do not… 33 · mixte 1 · autres verbes directifs ou énoncés 71 |
| Recos [2026] avec revue de preuves identifiée | 48 |
| Sections de renvoi (sans reco propre) | 5 (1.40, 1.43, 1.44, 1.45, 1.46 → ESHRE OS 2025) |
| Section retirée | 1.31 SOPK (NICE prépare une recommandation dédiée) |
| Tableaux | 2 (probabilités cumulées de grossesse : rapports, insémination ICI/IIU) — tableau 2 contrôlé sur le rendu de la page 14 |
| Figures | 2, légendes seulement → `failed_extractions.jsonl` en PARTIALLY_VERIFIED. Revérifié le 16/11/2026 sur les images haute résolution de la page web NICE (3 355 px) : ce sont des courbes (taux cumulé de grossesse sur 12 cycles, avec IC 95 %, de 30-31 à 42-44 ans ; naissances vivantes par transfert, de 18-34 à > 44 ans), **sans valeurs imprimées**. Les extraire reviendrait à les estimer à l'œil, ce qui n'est pas fait ; le statut reste PARTIALLY_VERIFIED. |
| Statut | 180 entrées VERIFIED |
| Chunks | 64 (1 par section 1.x, sections longues scindées sans couper une recommandation, + 2 tableaux + 2 légendes de figure) |

Pathologies alimentées : PM-01, PM-02, PM-03, PM-04, PM-05, PM-06, PM-08, PM-09, PM-10, PM-11, PM-12, PM-13, PM-15, PM-16, PM-17, PM-18, ON-14, GY-05.

### Contenus cliniques clés extraits (avec numéro)
- Définition et délais de bilan : 1 an de rapports non protégés (1.16.5), 6 cycles d'insémination (1.16.6), orientation d'emblée si ≥ 36 ans (1.16.8) ; une fausse couche ou une GEU ne remet pas le délai à zéro (1.16.7).
- Spermogramme : valeurs de référence OMS avec IC 95 % (1.17.1) ; contrôle à 3 mois (1.17.4) ; microdélétions Y si < 1 million/ml (1.17.7) ; caryotype si < 5 millions/ml persistant (1.17.10).
- Réserve ovarienne : AMH ou CFA (1.18.4), pas de FSH (1.18.5), pas d'AMH pour prédire une conception spontanée (1.18.3) ; progestérone à J21 d'un cycle de 28 j (1.18.7).
- VIH : charge virale < 50 copies/ml depuis > 6 mois (1.19.4) ; lavage du sperme sinon (1.19.5).
- Accès à la FIV : avant 42 ans (1.39.3) ; 3 cycles complets avant 40 ans (1.39.6), jusqu'à 3 de plus (1.39.7) ; 1 cycle à 40-41 ans (1.39.9).
- Add-ons non recommandés : scratching et hystéroscopie (1.40.1-2), tests de réceptivité endométriale (1.41.1), immunothérapies (1.42.1), PGT-A (1.48.1), ICSI hors facteur masculin (1.50.3).
- Transfert : stratégie SET/DET selon l'âge et le rang du cycle (1.49.6), jamais plus de 2 embryons (1.49.8), endomètre < 5 mm (1.49.3).
- Préservation : sperme, ovocytes/embryons (1.53.5-6), tissu ovarien (1.53.7), suivi tous les 5 ans (1.53.8).

### Divergences / concordances avec l'ESHRE OS 2025 (champ `divergences`)
- **Adoption explicite** : pour les prétraitements, le freinage et la stimulation, la surveillance, le déclenchement et le soutien lutéal, et la prévention du SHO, NICE renvoie aux parties B, C, E, F et G de l'ESHRE (sections 1.40, 1.43 à 1.46) ; 1.53.6 renvoie à la partie D. Les 120 fiches ESHRE concernées portent cette mention.
- **Concordance** : AMH ou CFA pour prédire la réponse (ESHRE R1 / NICE 1.18.4) ; pas de FSH (ESHRE R2-R3 / NICE 1.18.5).
- **Nuance** : NICE 1.18.4 utilise AMH/CFA pour éclairer le conseil sur la probabilité de naissance vivante après AMP ; ESHRE R3 ne recommande pas ces marqueurs pour prédire la grossesse et la naissance vivante.

### Contrôle qualité
- Balises coupées sur deux lignes (« [2004, » / « amended 2013] ») : prises en compte ; 0 recommandation non terminée.
- Revues de preuves : la première version les rattachait aussi aux recommandations anciennes amendées (ex. 1.17.1 recevait à tort la revue S) ; corrigé — rattachement limité aux recommandations [2026] de la même section, selon la position du renvoi.
- 1.49.6 : formulation mixte (« use » transfert unique / « consider » double transfert) qualifiée manuellement.
- Grossesse / post-partum : pas de contenu spécifique (hors conseils préconceptionnels : alcool, tabac, acide folique, rubéole).

### Limites
- Partie « Rationale and impact » (p. 64+) et revues de preuves non extraites ; seuls leurs intitulés sont référencés.
- Licence : © NICE 2026, réutilisation commerciale soumise à la licence NICE (annexe D).

---

## Document 3 – OMS : Guideline for the prevention, diagnosis and treatment of infertility (2025)

**Source** : PDF intégral OMS (IRIS), 1re édition du 28 novembre 2025, ISBN 978-92-4-011577-4, 261 p.
`https://iris.who.int/server/api/core/bitstreams/0b4b00be-9412-4d73-a3a9-1fb00874fdb6/content` (accès 2026-11-14, SHA-256 `e146b714…165e28`).
Contrôle croisé : « Summary of recommendations » (B09599, 17 p., SHA-256 `5c85bfa9…55ada4`). Première recommandation OMS sur l'infertilité (pas de version remplacée). Licence CC BY-NC-SA 3.0 IGO.

### Méthode
1. Extraction du « Table 1. Summary of recommendations and key guidance » (PDF p. 15-24, p. xiii-xxii), en séparant la colonne des thèmes de celle des énoncés (`pdftotext -layout`).
2. Les énoncés de l'OMS **ne sont pas numérotés** : chacun se termine par sa mention de grade (« Strong/Conditional recommendation, … certainty of evidence » ou « Good practice statement »). `recommendation_number` = ordre dans le Table 1.
3. Les « Remarks » sont rattachées à leur énoncé (`document_remarks`) ; les puces internes d'un énoncé (définition de l'infertilité inexpliquée) restent dans l'énoncé.
4. **Double vérification** : le même parseur passé sur le résumé officiel B09599 retrouve les 44 énoncés avec un texte identique et le même grade (seuls écarts : numéros de page collés en tête de texte dans le résumé).
5. Chaque énoncé est localisé dans son chapitre ; `clinical_question` = section du sommaire officiel (ex. « 5.4 Assessment of ovarian reserve »). Page imprimée = page PDF − 24 (contrôlé sur 5 pages).

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Énoncés extraits | 44 : 34 recommandations gradées, 9 énoncés de bonne pratique, 1 absence de recommandation (antioxydants chez l'homme) |
| Force | 32 conditionnelles (« WHO suggests »), 2 fortes (« WHO recommends ») |
| Certitude des preuves | très faible 17, faible 14, modérée 1, 2 recommandations à certitude différenciée selon la comparaison (letrozole ; clomifène + metformine) |
| Statut | 44 VERIFIED (texte et grade identiques dans les 2 documents officiels ; localisés dans les chapitres) |
| Chunks | 22 (1 par section clinique du sommaire, énoncés + remarques ensemble, + 1 chunk de lecture des grades) |

Pathologies alimentées : PM-01, PM-02, PM-03, PM-04, PM-11, PM-12, PM-13 (liens secondaires PM-05, PM-06, GY-05).

### Contenus cliniques clés
- Ovulation : progestéronémie en milieu de phase lutéale (~7 jours avant les règles attendues), à répéter si anovulation apparente (n° 11).
- Réserve ovarienne : diagnostic fondé sur l'âge ; si test : CFA, AMH ou FSH J2-J3 (n° 13).
- Trompes : HSG ou HyCoSy (n° 14) ; cavité : SIS > 3D > 2D, SIS plutôt qu'HSG (n° 15-18).
- Spermogramme anormal : contrôle après au moins 11 semaines ; normal : ne pas répéter (n° 19-20).
- Infertilité inexpliquée : définition à 12 mois avec 4 critères (n° 21) ; expectative plutôt qu'IIU non stimulée ou stimulation avec rapports (n° 39-40) ; puis IIU stimulée par clomifène ou létrozole (n° 41-42) ; puis FIV (n° 43) ; FIV conventionnelle plutôt qu'ICSI (n° 44, **forte avec certitude faible**).
- SOPK : létrozole en 1re intention, clomifène + metformine si létrozole hors AMM interdit, gonadotrophines plutôt que drilling, puis FIV (n° 22-26).
- Trompes : chirurgie si < 35 ans et Hull-Rutherford I-II, FIV si III ou ≥ 35 ans ; hydrosalpinx : salpingectomie ou occlusion avant FIV (n° 28-32).
- Cloison sans fausses couches à répétition : pas de septoplastie (n° 33). Varicocèle clinique : traitement, microchirurgie de préférence (n° 35-38).

### Divergences / concordances (champ `divergences`, renseigné dans les deux sens)
- **Divergence réelle** – IIU stimulée dans l'infertilité inexpliquée : OMS (n° 41-42) clomifène ou létrozole plutôt que gonadotrophines, vs NICE 1.38.3 (jusqu'à 4 cycles d'IIU stimulée par gonadotrophines).
- **Divergence partielle** – FSH : l'OMS admet la FSH J2-J3 pour le diagnostic de réserve basse (n° 13) ; NICE 1.18.5 et ESHRE R2 ne la retiennent pas pour prédire la réponse (question voisine mais non identique).
- **Différences de délai** : infertilité inexpliquée (OMS 12 mois vs NICE 2 ans avant traitement) ; contrôle du spermogramme (≥ 11 semaines vs ~3 mois).
- **Concordances** : progestérone lutéale (NICE 1.18.7), HSG/HyCoSy (NICE 1.18.13-14), cabergoline (NICE 1.32.1), hydrosalpinx (NICE 1.34.3-4), pas de stimulation seule (NICE 1.38.2), pas d'ICSI hors facteur masculin (NICE 1.50.3).
- **Sans équivalent NICE** : SOPK (section NICE 1.31 retirée), cloison utérine.

### Contrôle qualité
- **Décompte** : le référentiel HawaeMD (et les résumés d'articles) annoncent « 40 recommandations » ; le document officiel ne donne pas de total chiffré et son Table 1 contient 34 recommandations gradées + 9 énoncés de bonne pratique + 1 absence de recommandation. À corriger dans le référentiel (fiches PM-01, PM-02).
- Grades conservés mot pour mot, y compris les certitudes différenciées et deux formulations sans « of » (« low certainty evidence », « very low certainty evidence »).
- Corrections de parseur tracées pendant le développement : fusion énoncé/remarques quand une étiquette s'intercale ; remarques avalant l'énoncé suivant ; intitulés de thème erronés → remplacés par les sections du sommaire.
- Grossesse / post-partum : pas de contenu spécifique (hors préconception : tabac, IST, mode de vie).

### Limites
- Algorithmes et organigrammes des chapitres (figures 5.1, 6.1…) non extraits ; tableaux GRADE détaillés non extraits.
- Licence CC BY-NC-SA : un usage commercial dans Hawae Assist nécessite l'autorisation de l'OMS (annexe D).

---

## Document 4 – ESHRE Recommendations on Good Practice in the IVF laboratory (2026)

**Source** : Human Reproduction 2026;41(8):1245-1269, doi:10.1093/humrep/deag096 (Advance Access 6 juillet 2026), article en accès libre (PMC13429877, licence CC BY-NC 4.0).
- Texte : XML JATS de l'article (OAI-PMH PMC, SHA-256 `c374aa7f…`).
- Pages : PDF éditeur du même article (dépôt ouvert PMC, 25 p., SHA-256 `b205599e…`) ; page de revue = 1244 + page PDF.
- **Accès** : la page ESHRE ne propose pas de PDF anglais 2026 (seulement la traduction turque et le rapport de relecture) ; elle renvoie au DOI. Le site de l'éditeur (OUP) bloque les accès automatisés ; la version PMC est la version publiée.
- Remplace : ESHRE Revised guidelines for good practice in IVF laboratories (2015).

### Méthode
1. Dans ce document de bonnes pratiques, les recommandations sont les **puces des tableaux** placés dans chaque section (31 tableaux). Une ligne de tableau = une recommandation ; la phrase d'introduction (« Laboratory director responsibilities include ensuring: ») est reprise devant chaque puce, les sous-puces (◦) restent dans leur recommandation.
2. **Niveau de preuve**, d'après la section Materials and methods : une recommandation accompagnée de références en découle (`evidence_level` = références citées) ; sinon il s'agit du consensus du groupe de travail (avis d'experts). Pas de grade GRADE : `recommendation_grade` = « recommandation de bonne pratique (consensus), non gradée ».
3. Chaque ligne est retrouvée dans le texte du PDF éditeur pour sa page.
4. Les valeurs chiffrées (températures, délais, volumes, nombre de cellules…) sont recopiées telles quelles dans `laboratory_parameters` ; les lignes des plans de continuité et d'urgence alimentent `emergency_management`.
5. La section **Biopsy procedure** (nouvelle en 2026) ne contient pas de tableau de recommandations : elle est conservée en texte narratif (8 entrées) et renvoie aux recommandations ESHRE PGT Consortium / SIG Embryology 2020.
6. Le **Table 1 de la discussion** (zygotes à fécondation atypique : absence de pronucléus visible avec 2e globule polaire, 1PN, etc.) est un tableau décisionnel gardé intact dans un chunk dédié (4 lignes).

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations (lignes de tableaux) | 230, dont 56 avec références et 174 de consensus d'experts |
| Tableau décisionnel (discussion) | 4 lignes |
| Biopsie (texte narratif) | 8 entrées (section + 7 sous-sections) |
| Sections | personnel 28 · qualité 10 · sécurité 53 · traçabilité 19 · consommables 22 · matériel biologique 10 · andrologie 13 · ponction 9 · insémination 17 · fécondation 4 · culture 6 · transfert 12 · cryoconservation 11 · continuité/urgence 16 |
| Statut | 242 VERIFIED (texte de l'article publié + page retrouvée dans le PDF) |
| Chunks | 46 (1 par tableau, longs tableaux scindés sans couper une ligne, + tableau décisionnel + 8 biopsie) |

Pathologies alimentées : PM-07 (principal), PM-16 (biopsie) ; liens PM-06, PM-08, PM-13, PM-17.

### Contrôle qualité
- Le XML colle parfois deux paragraphes d'une même cellule (« premises.If ») : 12 espaces insérés aux frontières de paragraphes, toutes vérifiées ; aucun mot modifié.
- Divergences : document de laboratoire, sans recommandation clinique concurrente dans les documents 1 à 3 ; champ `divergences` = null.
- Grossesse / post-partum : sans objet.

### Limites
- Tableaux supplémentaires (S1 abréviations, S2 relecteurs) non extraits.
- Les recommandations techniques détaillées de biopsie relèvent du document ESHRE PGT 2020 (hors annexe A).
- Licence CC BY-NC 4.0 : usage commercial à autoriser.

---

## Document 5 – CNGOF « Diabète et grossesse (2025) » → CFE CNGOF-SFD « Diabète antérieur à la grossesse »

**Ce que le référentiel annonce** : « CNGOF – RPC Diabète et grossesse (2025) », rattachée à OB-21 (diabète gestationnel) et OB-22 (diabète prégestationnel).
**Ce qui existe réellement** (page cngof.fr/rpc consultée le 2026-11-14) :
- « 2026 – Diabète antérieur à la grossesse » : **consensus formalisé d'experts (CFE)** CNGOF et Société francophone du diabète, Gynécol Obstét Fertil Sénol 2026;54:132-164, doi:10.1016/j.gofs.2025.12.001, en ligne le 7 décembre 2025 (présenté au congrès CNGOF le 5 décembre 2025), licence CC BY 4.0 ;
- « 2010 – Diabète » : anciennes RPC (diabète gestationnel), toujours en ligne.
→ Aucun document CNGOF 2025 sur le **diabète gestationnel** : entrée **NOT_FOUND** dans `failed_extractions.jsonl` ; **rien n'a été extrait pour OB-21**. Le libellé du référentiel (« RPC », OB-21) est à corriger.
- **Nouvelle vérification (16/11/2026)** : le PDF déposé sur cngof.fr en novembre 2025 (`DIABETE20201020RPC.pdf`) est la RPC « Le diabète gestationnel » de **2010**. La présentation « PSF 2025 – RPC du CNGOF » du réseau périnatal de Normandie (janvier 2026) ne traite que du diabète antérieur à la grossesse. Aucune recommandation HAS 2025 sur le diabète gestationnel n'a été trouvée : la page HAS renvoie au rapport de 2005. **Le NOT_FOUND est maintenu.**

### Méthode
1. PDF de l'article (33 p., SHA-256 `aacf8749…`), téléchargé depuis cngof.fr.
2. Dans le corps du texte, la police du PDF casse les accents (« diabO`te », « propos e ») : le texte des propositions est donc repris du **Tableau 1 « Synthèse des propositions »** (texte propre, numérotation 1.1 à 5.2).
3. Le corps du texte fournit, pour chaque proposition (numérotée 1 à 25), le libellé « AVIS D'EXPERTS », la **médiane Delphi et le % d'accord**, et la page. Correspondance Tableau 1 ↔ corps contrôlée par similarité de caractères (0,73 à 1,00) et relue à la main pour les 3 propositions où les accents cassés gênaient la comparaison par mots (1.3.2, 3.3, 5.2).
4. Deux propositions (7 et 10) traversent un saut de page : recherche sur le texte complet, pages notées « PDF p. 11-12 », « 14-15 ».
5. Tableau 2 (bilan préconceptionnel, check-list à deux colonnes) reconstitué depuis la mise en page et contrôlé élément par élément sur la page ; chunk dédié.
6. Le PDF diffusé par cngof.fr porte un **filigrane nominatif de l'éditeur** (nom de la personne ayant téléchargé) : il n'est recopié nulle part (contrôle automatique) ; la référence de l'enregistrement est le DOI de l'article en accès libre.

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Propositions | 25 / 25 (préconception 6 · grossesse 8 · naissance 4 · post-partum 5 · nouveau-né 2) |
| Niveau | toutes « avis d'experts » (CFE : GRADE jugé non applicable par les auteurs) ; Delphi, 65 relecteurs, 25/25 validées au 1er tour ; médiane 9 pour 24 propositions, 8,5 pour une ; accord de 86 % à 97,8 % |
| Absence de proposition | 1 (2.5 : aspirine systématique, données insuffisantes) ; 2.4 contient aussi un « données insuffisantes » sur le RCF |
| Statut | 25 VERIFIED |
| Chunks | 9 (1 par champ, champ 2 scindé, + Tableau 2 + méthode) |

Pathologie : OB-22 (liens OB-01 préconception, OB-78 allaitement, GY-27 contraception, OB-82 nouveau-né).

### Seuils et conduites extraits
- Préconception : HbA1c < 6,5 % ; temps dans la cible ≥ 70 % (0,70-1,80 g/L) ; acide folique 0,4 mg/j ; arrêt des IEC, ARA II et statines (relais par alpha-méthyldopa, nicardipine, nifédipine, labétalol) ; DT2 : metformine et/ou insuline, arrêt des autres antidiabétiques.
- Grossesse : glycémie à jeun < 0,95 g/L ; postprandiale à 2 h < 1,20 g/L ; temps dans la cible 0,63-1,40 g/L > 70 % (DT1) / > 90 % (DT2) ; HbA1c < 6 % ; MCG et délivrance automatisée d'insuline (DT1) ; échographie à 36-37 SA ; cétonémie si glycémie ≥ 2 g/L ; PA < 140/90 mmHg ; fond d'œil trimestriel.
- Naissance : césarienne si poids fœtal estimé > 4500 g ; naissance entre 37 SA et 38+6 SA ; glycémie per-partum 0,8-1,4 g/L.
- Post-partum : baisse des doses d'insuline (DT1) ; allaitement : seule la metformine comme antidiabétique oral ; contraception par DIU, implant ou microprogestatif ; diabétologie dans les 6 mois.
- Nouveau-né : glycémie avant la 2e tétée et avant 4 h de vie, puis toutes les 3 h pendant au moins 24 h.

### Divergences
Pas d'autre document du corpus sur le diabète préexistant à ce stade ; à comparer quand d'autres sources (ADA, NICE NG3) seront intégrées.

### Limites
- Argumentaires et tableaux de données du corps du texte non extraits (seuls les propositions, leur cotation et le Tableau 2).

---

## Document 6 – ISUOG Practice Guidelines (updated): role of ultrasound in twin pregnancy (2025)

**Source** : Ultrasound Obstet Gynecol 2025;65(2):253-276, doi:10.1002/uog.29166, en ligne le 15 janvier 2025, en accès libre (PMC11788470, licence CC BY 4.0).
Texte : XML JATS (SHA-256 `60db2a20…`) ; pages : PDF éditeur du dépôt ouvert PMC (24 p., SHA-256 `301ec047…`), page de revue = 252 + page PDF. Remplace les ISUOG Practice Guidelines « twin pregnancy » de 2016.

### Méthode
1. Chaque sous-section de « RECOMMENDATIONS » commence par un encadré listant ses recommandations ; chacune se termine par « (GRADE OF RECOMMENDATION: A-D) » ou « (GOOD PRACTICE POINT) ». 25 encadrés → 52 recommandations (non numérotées par l'ISUOG ; identifiant = encadré + rang).
2. Grades définis dans l'**Appendix 1** (de type SIGN) : le grade traduit le **niveau des preuves** (A : méta-analyses/ECR 1++ ou 1+ ; B : 2++ ou extrapolation ; C : 2+ ou extrapolation ; D : niveau 3-4). Les zones sans preuve sont des « good practice points ». `evidence_level` reprend la définition du grade.
3. Chaque recommandation est retrouvée dans le PDF pour sa page ; les phrases chiffrées sont copiées dans `numeric_criteria`.
4. **Tableau 1** (stadification de Quintero du STT) et **Tableau 2** (stadification anté- et postnatale du TAPS) sont gardés intacts (entrée + chunk dédiés).

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations | 52 : grade A 4 · B 8 · C 7 · D 10 · good practice point 23 |
| Tableaux de classification | 2 (Quintero, TAPS) |
| Statut | 54 VERIFIED (texte de l'article publié + page retrouvée dans le PDF) |
| Chunks | 28 (1 par question clinique + 2 tableaux + lecture des grades) |

Pathologies : OB-55 (principal) ; OB-12 (thérapie fœtale : STT, TAPS, TRAP, fœticide, RCIU sélectif, décès d'un jumeau).

### Contenus cliniques clés (exemples)
- Datation avant 13+6 SA sur la plus grande LCC (C) ; chorionicité avant 13+6 SA, signe du lambda / T (D).
- Surveillance : bichorial non compliqué toutes les 4 semaines après l'échographie morphologique (GPP) ; monochorial non compliqué toutes les 2 semaines dès 16 SA (C).
- Discordance de LCC ≥ 10 % ou de clarté nucale ≥ 20 % → avis d'un spécialiste de médecine fœtale (GPP).
- Prématurité : longueur cervicale (idéalement transvaginale), seuil pragmatique de 25 mm entre 18 et 24 SA (B) ; progestérone vaginale envisageable si col ≤ 25 mm (C).
- RCIU sélectif : poids estimé < 10e centile d'un jumeau et discordance ≥ 25 % (GPP).
- STT : laser de première intention aux stades II à IV de Quintero (A) ; dépistage dès 16 SA toutes les 2 semaines (GPP).
- MCMA : césarienne à 32-34 SA (D).

### Divergences
NICE NG137 (jumeaux) et la RPC CNGOF « Grossesses gémellaires 2026 » (affichée sur cngof.fr) ne font pas partie du corpus extrait : comparaison à faire lors de leur intégration. Champ `divergences` = null.

### Limites
- Texte argumentatif, figures (parcours de surveillance) et références non extraits.

---

## Document 7 – 2025 ESC Guidelines for the management of cardiovascular disease and pregnancy

**Source** : Eur Heart J 2025;46(43):4462-4568, doi:10.1093/eurheartj/ehaf193, publié le 29 août 2025, endossé par l'ESG. Correctif ehaf1011 (2026) : 6 corrections (abréviation LA, projection radiologique, misoprostol 600 µg, tableau 12, vérapamil 2,5-10 mg en figure 15), **aucune ne touche les tableaux de recommandations**. Remplace les guidelines ESC 2018.

### Accès et méthode
1. La page ESC renvoie à l'article OUP ; le PDF éditeur n'est pas téléchargeable par script (403 / téléchargement). Le texte HTML de l'article a été lu dans le navigateur.
2. Les **23 « Recommendation Tables » ne sont publiées qu'en images** (pas de tableau HTML). Chaque image officielle (`ehaf193ilt1..23.jpeg`, CDN de l'éditeur) a été téléchargée, découpée en bandes lisibles et **transcrite mot à mot** : texte, classe (couleur et libellé) et niveau ; renvois bibliographiques omis, notes de tableau conservées. La transcription est versionnée : `scripts/clinical_kb/esc_cvd_pregnancy_2025_transcription.txt`.
3. Définitions des classes et niveaux lues dans les Tables 1 et 2 du guideline (images `il1`, `il2`) ; recommandations **révisées depuis 2018** lues dans la Table 5 (10 lignes, toutes rattachées à leur recommandation 2025 avec l'ancien et le nouveau grade).
4. Empreintes SHA-256 (12 premiers caractères) des images sources : t1 879fe99f8f28 · t2 9a4ddc91dff8 · t3 cda44c1845f4 · t4 064aa2c92e… · t5 53a233a46a… · t6 ca8515a8b7f0 · t7 57613dbb4364 · t8 9d9b9a2cf00d · t9 dcab5f96f3c5 · t10 92915ba8c169 · t11 24bb3ed50b6e · t12 fbb9a5324d26 · t13 84d45bc5cfa7 · t14 00bd13fab7b7 · t15 0e920ac29c0b · t16 7914086f4031 · t17 97a6163c88bb · t18 b0133f55c475 · t19 fb471e5789d1 · t20 70ffc9772f7a · t21 a4497e0ec452 · t22 b882dece088b · t23 6e389961e664.

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations | 204 (23 tableaux, aucun manquant) |
| Classe | I 123 · IIa 47 · IIb 25 · III 9 |
| Niveau | A 1 · B 21 · C 182 |
| Classe × niveau | I/C 106 · I/B 16 · I/A 1 · IIa/C 45 · IIa/B 2 · IIb/C 22 · IIb/B 3 · III/C 9 |
| Révisées depuis 2018 | 10 (Table 5) |
| Statut | **204 VERIFIED** : texte, classe et niveau identiques à la couche texte du PDF éditeur |
| Chunks | 26 (1 par tableau, tableau 8 scindé ; + lecture des grades) |

Pathologies : OB-25 (principal), OB-19/OB-20 (HTA, Table 13), OB-26 (MTEV, AOD), OB-79 (cardiomyopathie du péripartum, suites à long terme) ; liens OB-01, GY-27, OB-21, OB-75.

### Points clés (exemples)
- **Force ≠ preuve** : 106 recommandations de classe I reposent sur un niveau C (consensus). Seule recommandation de niveau A : aspirine 75-150 mg/j de 12 à 36/37 SA si risque modéré ou élevé de prééclampsie (I A).
- HTA : objectif < 140/90 mmHg (I B) ; ≥ 160/110 mmHg = urgence (I C) ; traitement dès 140/90 dans l'HTA gestationnelle (I B) ; naissance à 37 SA (prééclampsie sans signe de gravité) et 39 SA (HTA gestationnelle) (I B).
- Anticoagulation : AOD non recommandés (III C) ; relais AVK → HBPM/HNF à 36 SA ; HBPM préventive à dose fixe chez les femmes à haut risque de MTEV (I B).
- Aorte : chirurgie avant grossesse si Marfan > 45 mm (I C) ; voie basse si aorte < 40 mm, césarienne à envisager si ≥ 45 mm.
- Arrêt cardiaque : déviation utérine gauche dès 20 SA ; césarienne en péri-mortem si pas de RACS après 4 min (IIa C).
- Post-partum : HGPO 6-12 semaines après un diabète gestationnel puis à 6-12 mois et chaque année (I C).

### Divergences / concordances
- Objectif tensionnel < 140/90 mmHg : **concordant** avec le CFE CNGOF-SFD diabète (proposition 2.7.2) ; antihypertenseurs (méthyldopa, labétalol, nifédipine…) concordants avec la proposition 1.3.3 ; renseigné dans les deux sens.
- Transfert d'un embryon unique pour toute femme avec CVD (Table 1) vs stratégie selon l'âge de NICE NG257 1.49.6 : noté comme contexte.

### Limites et contrôle qualité
- **Contrôle sur le PDF éditeur (16/11/2026)** : le PDF complet (107 p., mention « Downloaded from academic.oup.com », DOI imprimé ; SHA-256 `bfe38772…`) est diffusé par le North West Congenital Heart Disease Network (NHS). Il contient les 23 tableaux en texte. OUP bloque les téléchargements automatisés ; cette copie sert uniquement à la vérification.
  - Script `verify_esc_2025_pdf.py`. Les appels de référence collés au texte (« classificationc.44,45 ») sont retirés, mais pas les chiffres des acronymes ou des unités (LQTS2, cm2). Seules les lettres de note en exposant sont tolérées. La classe et le niveau imprimés juste après l'énoncé doivent être identiques ; la page du journal est relevée.
  - Résultat : **204/204 identiques**, après correction d'**une erreur de transcription** en Table 6 (CPVT) : « before pregnancy**,** continue both drugs **also** during pregnancy and post-partum ».
  - Témoin négatif sur une copie : un seuil modifié (≥ 140 → ≥ 150 mmHg), une FEVG modifiée (< 35 % → < 30 %) et une classe modifiée (IIa → IIb) sont tous détectés.
- Table 4 (nouvelles recommandations) transcrite : 38 recommandations marquées « 2025 (nouvelle) », toutes retrouvées dans les 23 tableaux ; 10 « révisées » (Table 5) ; les 156 autres sont « reconduites ou modifiées, hors Tables 4-5 ».
- **Tableaux d'information extraits (16/11/2026)** avec `build_esc_info_tables_2025.py`, en 8 chunks `information_table` non gradés et tous VERIFIED :
  - **6** (classification mWHO 2.0, en 4 parties : diagnostics ×2, niveau de risque et taux d'événements dont CARPREG II, organisation des soins) ;
  - **11** (doses des HBPM) ;
  - **13** (indications de la thromboprophylaxie anté- et post-partum) ;
  - **14** (troubles hypertensifs de la grossesse) ;
  - **15** (facteurs de risque de prééclampsie).
- Méthode :
  - Grilles lues avec pdfplumber (installé avec l'accord de l'utilisateur) ; intitulés de lignes rattachés par position verticale.
  - Chaque cellule est retrouvée mot pour mot dans le texte brut de sa page, et les cellules d'une ligne y apparaissent de gauche à droite. Témoin négatif : deux colonnes échangées sont bien détectées (Tableaux 6 et 11).
  - Tableau 13 : les réponses sont des pictogrammes. Leur couleur est mesurée sur la page rendue en image, et la légende imprimée en donne le sens (pouce vert = oui, rouge = non, gris = à individualiser). Les 20 cases sont non ambiguës et concordent avec la lecture visuelle.
  - Tableaux 14 et 15 : listes recopiées du texte brut et retrouvées ligne par ligne dans le texte pdfplumber.
  - Ordre de la chaîne : `build_esc_cvd_pregnancy_2025.py` → `verify_esc_2025_pdf.py` → `build_esc_info_tables_2025.py` ; outil de rendu dans `scripts/clinical_kb/tools/`.
- Non structurés : Tableaux 7 (options pré-implantatoires et prénatales), 8 (contraception : noms des méthodes non rattachables aux lignes), 9, 10, 12 (cardiopathies congénitales, grille fragmentée) et les figures.
- Licence : ESC/OUP tous droits réservés ; usage commercial soumis à autorisation.

---

## Document 8 – ATA 2026 Guidelines for Thyroid Disease in Preconception, Pregnancy, and Postpartum

**Source** : Thyroid 2026;36(5), doi:10.1177/10507256261445624, en ligne le 31 mai 2026, accès gratuit (SAGE). Remplace les ATA 2017. Endossées notamment par ACOG, ESE, ESHRE, ETA, Endocrine Society.

### Méthode
- Les **25 « Recommendations Tables » ne sont publiées qu'en images** (fig100, fig101, fig209-fig231) : téléchargées et transcrites mot à mot (`ata_thyroid_pregnancy_2026_transcription.txt`), force et certitude lues dans les colonnes.
- Grades (section Methods) : GRADE, force forte / conditionnelle, certitude élevée / modérée / faible / très faible ; **Good Practice Statements** non gradés (opérationnellement proches d'une recommandation forte).
- Une cellule fusionnée (Table 6, ligne 3) a été scindée en deux recommandations selon leurs cotations distinctes (Conditional/Moderate puis Conditional/Low).
- **Encadrés 1 à 6** (« practical considerations » ; l'article en compte 6, pas 4), ajoutés le 16/11/2026 avec `build_ata_boxes_2026.py`.
  - Ils sont extraits du PDF éditeur sous forme de 6 chunks d'information `practical_box`, **non gradés et jamais présentés comme des recommandations**. Chacun est relié aux tableaux de recommandations du même thème (définitions → Table 1 ; infertilité → Tables 4-8 ; hypothyroïdie → 9 ; auto-immunité → 11 ; (F)T3 → 13 et 15 ; crise thyrotoxique → 15, 17 et 18).
  - Bornes de chaque encadré : du titre jusqu'à l'en-tête de page, au numéro de page ou au début d'un tableau de recommandations imprimé sur la même page.
  - Le flux texte du PDF colle certains mots (« emergenciesduring ») ; ils ne sont séparés que là où la mise en page du même PDF montre les deux mots côte à côte.
  - Contrôle : **37/37 paragraphes** retrouvés dans le texte du PDF, la comparaison ramenant les lettres doublées à une seule car le mode mise en page en perd parfois une (« wil », « suficient »). Témoin négatif : 3 chiffres modifiés sont bien rejetés.
- **Contrôle sur le PDF éditeur (16/11/2026)** : le PDF (mise en page Thyroid 36(5):481-544, DOI imprimé p. 481 ; 64 p. ; SHA-256 `0c13c731…`) contient les 25 tableaux en texte. SAGE bloque les téléchargements automatisés : la copie utilisée est hébergée par un site tiers (eledrisi.com). Elle sert uniquement à la vérification, et son URL et son empreinte sont consignées dans `source_documents.jsonl`.
  - Script `verify_ata_2026_pdf.py` : chaque énoncé est retrouvé dans le PDF (plusieurs ancres, réalignement, choix de l'occurrence la plus proche car plusieurs tables partagent des phrases). Le texte doit être identique, hors appels de note en exposant. La cotation imprimée juste avant l'énoncé (« Low Conditional », « Good Practice Statement ») doit être identique ; la page du journal est relevée.
  - Résultat : **96/96 identiques**. Témoin négatif : sur une copie, deux chiffres et une certitude modifiés sont bien tous détectés.
  - **Table 1 relue sur le PDF (p. 488)**, avec 3 corrections de la lecture faite sur l'image basse résolution : « a **TSH** reference interval of 0.1-4.0 mU/L », « best **reflects** », « test **methods**/assay ». Les notes a à e sont ajoutées mot à mot : méthode des intervalles de référence ; centres où la limite haute de TSH hors grossesse dépasse 4,5 mU/L ; TT4 ajustée, soit +5 % par semaine de 7 à 16 SA, plafond +50 %, puis +50 % après 16 SA ; index de FT4 ; sous-estimation de la FT4 par les dosages en 2de moitié de grossesse.

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Recommandations | 96 (25 tableaux) |
| Force | GPS 39 · conditionnelle 40 · forte 17 |
| Certitude (hors GPS) | élevée 5 · modérée 16 · faible 32 · très faible 4 |
| Statut | **96 VERIFIED** : texte, force et certitude identiques à la couche texte du PDF éditeur |
| Chunks | 26 |

Pathologie : OB-23 (liens PM-02 infertilité, OB-79/OB-78 post-partum et allaitement, OB-01 iode).

### Points clés
- TSH 0,1-4,0 mU/L aux 1er et 2e trimestres si pas d'intervalle spécifique ; iode 250 µg/j (forte), < 500 µg/j.
- Infertilité : TSH chez toutes ; cible TSH 0,5-2,5 mU/L sous LT4 ; pas de LT4 chez la femme euthyroïdienne TPOAb+ (**forte, certitude élevée**).
- Hypothyroïdie infraclinique : TSH > 10 mU/L → LT4 (GPS) ; légère diagnostiquée après le 1er trimestre → pas de LT4 (forte, élevée) ; hypothyroxinémie isolée → pas de LT4.
- Basedow : MMI → PTU en préconception (forte) ; PTU avant 16 SA ; ratio MMI:PTU ≈ 1:20 ; TRAb > 3 × LSN → contrôle à 18-22 et 30-34 SA.
- Post-partum : bêtabloquant à la plus faible dose en phase thyrotoxique de thyroïdite (forte, élevée) ; MMI jusqu'à 20 mg/j ou PTU 450 mg/j compatibles avec l'allaitement.

### Divergences
- **NICE NG257 1.18.12** (TSH seulement si symptômes) vs **ATA Table 4** (TSH chez toutes les femmes infertiles) : divergence renseignée dans les deux sens.
- ATA Tables 7/11 (pas de corticoïdes ni d'IgIV) **concordantes** avec NICE 1.42.1.

### Limites
- Transcription faite depuis les images puis contrôlée automatiquement sur le PDF éditeur ; l'entrée Table 1 a été retirée de `failed_extractions.jsonl`. Encadrés 1-6 extraits en chunks d'information.
- Licence : droits réservés, usage commercial à autoriser.

---

## Document 9 – ESGO-ESTRO-ESP guidelines for the management of patients with endometrial carcinoma: update 2025

**Source** : Lancet Oncol 2025;26(8):e423-e435, doi:10.1016/S1470-2045(25)00167-6. Le site de l'éditeur est inaccessible (vérification anti-robot), mais **le manuscrit auteur accepté est en libre accès (« green open access ») sur UCL Discovery** : PDF de 21 p. (SHA-256 `cd9de144…`) et web appendix de 60 p. (`452df785…`, algorithmes et résumé des preuves, téléchargé mais non extrait).

### Méthode
- Les recommandations sont rédigées en texte courant, chacune suivie de son étiquette **[niveau de preuve, grade]** (système IDSA-USPHS adapté, Table 1 : niveaux I à V, grades A à E). Une entrée = le texte depuis l'étiquette précédente, dans la même section.
- Hiérarchie des sections reconstituée (ex. « Early stage disease > Adjuvant therapy > High-intermediate risk »).
- Étiquettes composites gérées : `[II, A (for stage I); IV, B (for stage II)]` → deux cotations sur la même entrée ; une étiquette inversée dans le manuscrit (`[C, IV]`) est lue comme niveau IV, grade C.
- 3 blocs de texte narratif sans étiquette (fin de section) ne sont pas comptés comme recommandations.

### Vérification contre la version éditeur
- Version éditeur (Lancet Oncol, PDF diffusé par la BGCS : bgcs.org.uk/wp-content/uploads/2025/08/ESGO-guidelines-2025.pdf, SHA-256 `e261ecbc…`) comparée au manuscrit, cotation par cotation (format éditeur « (niveau, grade) »).
- 1re passe : similarité de fin d'énoncé ≥ 0,80 et cotation identique → VERIFIED, page éditeur ajoutée (`publisher_page`) ; 2e passe : alignement par ordre entre deux énoncés ancrés, même cotation, similarité ≥ 0,45.
- Aucun grade n'est écrasé : une cotation différente est seulement signalée (`publisher_tags`) ; aucune n'a été trouvée parmi les rattachements sûrs.

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Énoncés gradés | 118 (119 cotations) dans 32 sections |
| Grade | A 45 · B 55 · C 18 |
| Niveau | I 12 · II 15 · III 10 · IV 63 · V 18 |
| Statut | **114 VERIFIED, 4 PARTIALLY_VERIFIED** après comparaison avec la version éditeur |
| Chunks | 33 (1 par section + niveaux/grades et groupes de risque) |

Pathologie ON-04 (lien GY-35 pour Lynch).

### Groupes de risque pronostique (ajout du 16/11/2026)
- **Seuils** (risque global de récidive à 5 ans), version éditeur p. e428 : faible < 8 %, intermédiaire **8-14 %**, intermédiaire-élevé **15-24 %**, élevé **≥ 25 %**. Le manuscrit accepté (p. 5) indiquait 8-15 %, 15-25 % et > 25 %. Le chunk de méthodologie est corrigé et signale cet écart.
- **Figure 3 de l'éditeur** (p. e427-e428 ; stade FIGO 2023 × 5 sous-groupes moléculaires, soit 100 cases) : le groupe de risque n'y est donné que par la couleur des cases.
  - Le classement vient du **texte de l'éditeur** (« Low risk includes four categories… », p. e430-e431). Les 10 passages cités, dont les notes de la figure, sont retrouvés mot pour mot.
  - Il est contrôlé **case par case** par la couleur mesurée sur les pages PDF rendues en image. Le script de mesure, les points et les mesures sont versionnés dans `scripts/clinical_kb/esgo_fig3/`.
  - Résultat : **100/100 cases conformes** (18 faible, 5 intermédiaire, 5 intermédiaire-élevé, 54 élevé, 13 incertain, 5 NA). Témoin négatif : une couleur modifiée est bien détectée.
- Script `build_esgo_risk_groups_2025.py`, à lancer après le builder et la vérification éditeur. Il produit 2 chunks autonomes, `RG-FIG3` (grille complète, lignes identiques regroupées sans rien omettre) et `RG-DEF` (définitions et seuils, texte de l'éditeur), reliés aux recommandations du traitement adjuvant (R042-R054).
- Libellé imprimé « IIIC2ii Micrometastasis » conservé tel quel avec la mention [sic] : IIIC2ii correspond probablement aux macrométastases, mais ce n'est pas corrigé.
- La Figure 4 de l'éditeur (mêmes groupes, présentés selon l'extension anatomique et l'invasion lymphovasculaire) n'est pas structurée séparément.

### Limites
- 3e passe, après lecture de la version éditeur : 18 énoncés supplémentaires retrouvés grâce à une phrase d'ancrage. L'étiquette est relue automatiquement, y compris sous les formes « (VA) » sans virgule et « appendix p 18; IV, A ». Cotation identique pour tous.
- Relecture des 28 appariements « par ordre » de la 2e passe : 27 sont exacts ; R075 avait été rattaché à l'énoncé suivant, ce qui est corrigé.
- **4 énoncés restent PARTIALLY_VERIFIED, car la version éditeur les a modifiés.** Le texte et la cotation de l'éditeur sont stockés à côté (`publisher_text`, `publisher_tags`, `publisher_change_note`) ; la cotation du manuscrit est conservée.
  - **R042 (risque faible)** : l'éditeur crée un groupe distinct, « risque incertain » (IA1m et ICm NSMP haut grade/RE négatif ou p53abn), pour lequel un traitement adjuvant n'est généralement pas recommandé (IV, C). Le manuscrit classait ces stades en risque faible (IV, B).
  - **R075 (récidive du fond vaginal)** : l'éditeur écrit « with or without intrauterine IGBT » là où le manuscrit écrit « ± interstitial » ; cotation identique (IV, A).
  - **R104 et R106 (doublon du manuscrit)** : l'éditeur remplace « carboplatine-paclitaxel + trastuzumab (HER2 3+) » par « HER2 targeting strategies could be considered » (II, B and III, B).
- Les 20 cotations de l'éditeur sans énoncé du manuscrit apparié sont des étiquettes de figures (figures 2 et 5) ou des énoncés déjà rattachés en 3e passe. Aucune recommandation propre à la version éditeur n'a été trouvée.
- Web appendix (algorithmes, classement sans classification moléculaire) non extrait ; Figure 4 non structurée séparément.
- Licence : réutilisation selon les conditions d'Elsevier ; usage commercial à autoriser.

## Document 10 – CNGOF RPC « Le cancer du col de l'utérus » (2025)
**Source** : GOFS 2025;53:365-489, PDF diffusé par cngof.fr (125 p., SHA-256 `907b14bd…`). Méthode GRADE + Delphi (87 experts, 2 tours), FIGO 2018.
- Extraction du **Tableau 1 « Synthèse des recommandations »** (texte propre) : 130 PICO, **158 énoncés**, rattachés à leurs 17 sous-champs (bilan, chirurgie, curiethérapie, RCC, adjuvant, métastatique, fertilité, réponse, surveillance, récidive, situations particulières).
- **Contrôle** : décompte identique à celui annoncé dans les Résultats : **35 fortes, 52 faibles, 71 « pas de recommandation »**. Deux énoncés partageant une même cellule de grade (PICO 79) ont été séparés.
- Écart noté : la répartition de la qualité de la preuve recalculée sur le Tableau 1 (élevée 20, modérée 15, basse 26, très basse 26) diffère d'une unité de celle annoncée dans le texte (basse 25, très basse 27) ; les grades sont conservés tels qu'imprimés dans le Tableau 1.
- Filigrane nominatif de l'éditeur sur le PDF : non recopié (contrôle automatique).
- 28 chunks (1 par sous-champ, scindés si longs, + méthode). Pathologie ON-03 (lien ON-14 pour la préservation de fertilité).

## Document 11 – NICE NG23 Menopause: identification and management (mise à jour du 15 avril 2026)
**Source** : PDF NICE (105 p., SHA-256 `199c5404…`). Parseur NICE générique réutilisé (amélioré : clôture des recommandations sans balise d'année, arrêt à « Terms used in this guideline »).
- **85 recommandations** (1.1.1 → 1.9.3, numérotation continue) : [2024] 39 · [2015] 32 · [2015, amended 2024] 7 · [2026] 1 · [2015, amended 2026] 1 · sans balise 2 (1.5.3 fézolinétant, renvoi au TA1143 de 2026 ; 1.5.16).
- 39 recommandations [2024/2026] rattachées à leur revue de preuves NICE.
- **Tableaux THM structurés (16/11/2026)** : « Combined HRT versus no HRT » (cité par 1.6.2) et « Oestrogen-only HRT versus no HRT » (cité par 1.6.3), avec 11 critères de santé chacun. Ils sont traités par le script `build_nice_ng23_hrt_tables.py`, à lancer après `build_nice_guideline.py`.
  - **Source des cellules** : les tableaux HTML de la page NICE, où l'alignement des cellules est sans ambiguïté.
  - **Contrôle de chaque cellule** sur le PDF de la même version (p. 24-41), par deux méthodes :
    - 57/61 cellules sont retrouvées d'un seul tenant dans le texte du PDF ;
    - les 4 autres, coupées par un saut de page, sont reconstituées dans l'ordre à partir des fragments de lignes du PDF.
  - **Résultat** : 61/61 cellules confirmées.
  - Les 18 chunks page par page (`table_layout`, PARTIALLY_VERIFIED) sont remplacés par **22 chunks `information_table_row` VERIFIED**, un par critère de santé. Chacun reprend le titre du tableau et les intitulés des colonnes : aucune ligne n'est coupée et chaque chunk se lit seul. Les cellules vides « – » sont signalées.
  - Les 2 entrées correspondantes sont retirées de `failed_extractions.jsonl`.
  - Les liens vers ON-11 (sein), ON-04 (endomètre) et ON-06 (ovaire) sont ajoutés sur les lignes cancer.
- Pathologies GY-32 (ménopause) et GY-07 (IOP, section 1.7).
- Divergences avec l'IMS 2025 : voir la section « Comparaison IMS 2025 ↔ NICE NG23 » ci-dessous (14 thèmes).
- Correctif : un fragment de pied de page NICE (« and-conditions#notice-of-rights). ») collé dans la recommandation 1.7.7 a été retiré ; le parseur l'exclut désormais.

## Document 12 – IMS Recommendations and key messages on women's midlife health and menopause (Climacteric 2025)
**Source** : Climacteric 2025;28(6):634-656, doi:10.1080/13697137.2025.2585487 (en ligne le 23/12/2025). Le site de l'éditeur et imsociety.org restent bloqués, mais **le PDF éditeur est en libre accès sur le dépôt de l'Université d'Otago** (24 p., SHA-256 `b2d85e7e…`), avec le **correctif 2026** (doi:10.1080/13697137.2026.2638063, 4 p., `bace290b…`). Licence : **CC BY-NC-ND 4.0**.

### Méthode
- Une entrée = une puce (•) ou sous-puce (○), avec sa cotation en fin de puce : niveau de preuve GRADE (⨁⨁⨁⨁ élevé → ⨁◯◯◯ très faible) et grade A-D, ou **GPP** (good practice point) ou **KM** (key message, sans force de recommandation). Niveau et grade sont stockés séparément (`evidence_level`, `recommendation_grade`, `ims_level`, `ims_grade`).
- Cas particuliers conservés tels que publiés : doubles grades (A/B ×2, B/C ×1) ; une puce à cotations multiples dans le texte (régime méditerranéen, `ims_inline_ratings`) ; un lien FRAX imprimé après le grade (`linked_url`) ; une puce sans cotation (section 11, ET et démence après ovariectomie) → PARTIALLY_VERIFIED.
- Correctif 2026 appliqué : section 2 remplacée entièrement (7 énoncés) ; énoncés modifiés en 4b, 5, 6, 9 et 12. La copie Otago intègre déjà la plupart des corrections ; seul l'énoncé fezolinetant différait (mot « highly » retiré). 14 énoncés portent `correction_note`.
- Rattachement : GY-32 par défaut ; GY-07 (section 22, IOP), GY-27 (section 21, contraception), ON-11 (section 12, cancer du sein ; liens GY-32, ON-15), GY-35 (section 13) ; liens ON-06 (section 14) et ON-03 (section 17).

### Couverture et statistiques

| Indicateur | Valeur |
|---|---|
| Énoncés | 383 dans 30 sections (1 à 29, avec 4a/4b) |
| Recommandations | 343 : 285 cotées (A 113 · B 92 · C 69 · D 7 · A/B 2 · B/C 1 · non coté 1) + 58 GPP |
| Key messages | 40 |
| Niveau de preuve | ⨁⨁⨁⨁ 91 · ⨁⨁⨁◯ 98 · ⨁⨁◯◯ 92 · ⨁◯◯◯ 13 |
| Statut | 382 VERIFIED, 1 PARTIALLY_VERIFIED |
| Chunks | 47 (par section/sous-section, scindés si longs, + lecture des cotations) |

**Contrôle du décompte** : le résumé corrigé annonce 342 recommandations (285 + 57 GPP) et 40 key messages. Extrait : 285 cotées (conforme) et 40 KM (conforme), mais **58 GPP au lieu de 57**. L'écart est signalé dans `qc_notes` ; aucun énoncé n'a été retiré pour forcer le total. Répartition des GPP par section, pour relecture : 2 (4) · 3 (2) · 4a (2) · 4b (1) · 5 (18) · 6 (4) · 8 (1) · 9 (1) · 10 (3) · 12 (2) · 13 (4) · 15 (1) · 16 (2) · 17 (1) · 18 (1) · 22 (5) · 24 (6). L'article et son correctif ne permettent pas d'identifier quel GPP serait en trop.

### Limites
- Version longue (texte détaillé, méta-analyses, figures) publiée sur imsociety.org : non accessible, non extraite.
- Sections 27 à 29 (médias, industrie, éthique) : avis d'experts, pas de revue systématique (mention du correctif).

## Document 13 – ISUOG « How to apply the 20 + 2-planes method… » (2025)
**Source** : UOG 2025;66(3):383-396, doi:10.1002/uog.29299, accès libre (PMC12401504, CC BY-NC-ND 4.0) ; XML JATS + PDF (14 p.).
- **Nature** : guide pratique de méthode d'examen, **sans recommandations gradées** → `recommendation_grade` = « Guide pratique ISUOG, non gradé ».
- 22 entrées (balayage 1, plans 1 à 20, balayage 2) : repères requis (texte de la section), obtention et mouvements de sonde (Table 2, y compris les sous-plans 7a/7b, 9a/9b, 13a/b, 16a/b, 17a/b), anomalies associées à un aspect anormal (Table 3) ; + Table 1 (65 anomalies, 65 lignes contrôlées).
- 23 chunks, tous VERIFIED. Pathologie EC-02 (lien OB-09).

## Comparaison IMS 2025 ↔ NICE NG23 (2026)
Script `scripts/clinical_kb/add_divergences_ims_ng23.py`, idempotent. La comparaison est rédigée **uniquement à partir des énoncés extraits**, sans ajout de connaissances générales.
- Pour chaque thème, le champ `divergences` est annoté des deux côtés : 53 recommandations concernées.
- Un chunk `divergence` autonome (`DIV-IMS2025-NG23-01` à `-14`) cite mot pour mot les énoncés sources avec leur cotation d'origine.
- Les forces ne sont pas converties d'un système à l'autre : NICE s'exprime en offer/consider, l'IMS en GRADE + A-D, GPP ou KM.

| # | Thème | Type | NICE NG23 | IMS 2025 |
|---|---|---|---|---|
| 1 | Diagnostic de l'IOP (FSH) | Divergence | 1.7.2, 1.7.3 : 2 dosages à 4-6 semaines d'intervalle, jamais un seul, pas de seuil | S22-02, S22-03, S2-06 (GPP) : 4 mois de troubles du cycle et FSH > 25 UI/l ; second dosage si doute (S2-06 parle de valeurs « confirmées ») |
| 2 | Biologie entre 40 et 45 ans | Divergence partielle | 1.3.6 : FSH envisageable pour confirmer | S2-02 (GPP), S2-03 (⨁⨁⨁⨁ A) : diagnostic clinique, hormones seulement en appoint |
| 3 | Âge d'évaluation de la transition | Nuance | 1.3.1 : ≥ 45 ans, bouffées vasomotrices + modification du cycle | S2-05 (⨁⨁⨁◯ A) : > 40 ans, bouffées vasomotrices gênantes même sans modification du cycle |
| 4 | THM et prévention cardiovasculaire | Divergence | 1.6.4 : ne pas proposer pour la prévention | S9-02 (⨁⨁⨁⨁ A), S9-04 (GPP) : bénéfice coronaire et sur la mortalité à intégrer avant 60 ans ; THM en prévention seule = « off label » |
| 5 | THM et démence | Divergence (IOP) | 1.6.5 : ne pas proposer pour prévenir la démence | S19-07 (⨁⨁⨁⨁ A) : sauf IOP ou ménopause précoce ; S11-02 (non coté) |
| 6 | Testostérone | Divergence | 1.5.25 : envisager si baisse du désir et THM seul inefficace | S20-03, S20-04, S5-41 (⨁⨁⨁⨁ A) : HSDD diagnostiqué, évaluation biopsychosociale, voie transdermique, dose physiologique |
| 7 | MTEV et voie d'administration | Divergence | 1.5.28 : envisager la voie transdermique ; 1.5.29 : avis d'hématologue si haut risque | S10-03 (A), S10-04 et S10-05 (B) : voie orale non recommandée ; voie transdermique recommandée, même avec thrombophilie |
| 8 | Antagonistes neurokinine | Nuance | 1.5.3 : fézolinétant si THM inadapté | S4b-03 (KM), S4b-04, S4b-05 (A) : option non hormonale à privilégier ; inclut l'élinzanétant |
| 9 | Cimicifuga, isoflavones | Divergence (sécurité) | 1.4.6, 1.4.7 : sécurité incertaine | S24-11, S24-14 (C) : envisageables ; S24-12 (⨁⨁◯◯ A) : sûr à court terme |
| 10 | TCC | Concordance | 1.5.2 : consider | S23-01 (⨁⨁⨁⨁ A) |
| 11 | Syndrome génito-urinaire après cancer du sein | Concordance (nuance) | 1.5.14-1.5.16 | S5-53, S5-54 (GPP), S12-23 (B), S12-24 (C) ; l'IMS cite aussi DHEA et ospémifène |
| 12 | Laser vaginal | Concordance | 1.5.20 | S5-56 (C) |
| 13 | Traitement hormonal de l'IOP | Concordance (nuance) | 1.7.6, 1.7.7 | S22-12 (A), S22-15 (B : doses plus élevées) |
| 14 | Définition de la ménopause précoce | Concordance | 1.2.7 | S2-07 (GPP) |

Limite : seuls les thèmes repérés par mots-clés communs ont été comparés ; les sections IMS sans équivalent NG23 (sarcopénie, ostéoporose détaillée, cancers non mammaires, contraception, médias/industrie/éthique) ne sont pas mises en regard.

---

## Extension du 19/11/2026 – lot NICE n° 1 (pathologies du référentiel sans contenu clinique)

Objectif : couvrir les pathologies du référentiel qui n'avaient pas encore de contenu clinique (124 fiches, dont 42 en priorité P1). Ce premier lot porte sur les **guidelines NICE citées par le référentiel** pour ces fiches. Les PDF NICE sont en texte, et le pipeline NICE générique est déjà validé. Les PDF ont été téléchargés depuis nice.org.uk le 16/11/2026 et sont archivés dans `data/clinical_kb/sources/_nice_batch1/` (empreintes dans `MANIFEST.json`).

| Document | Version | Recommandations | Chunks | Fiches du référentiel |
|---|---|---|---|---|
| NG126 Grossesse extra-utérine et fausse couche | 2019, mise à jour 17/06/2026 | 97 | 23 | OB-14, OB-16 (lien OB-56) |
| NG25 Travail et naissance prématurés | 2015, mise à jour 10/06/2022 | 69 | 16 | OB-57, OB-58, OB-59, OB-60 (liens OB-47, OB-64) |
| NG235 Soins pendant le travail | 2023, mise à jour 09/06/2026 | 295 | 62 | OB-61, OB-72, OB-73, OB-77 (liens OB-59, OB-62, OB-67, OB-70, OB-74) |
| NG207 Déclenchement du travail | 2021 | 69 | 15 | OB-63 (lien OB-54) |
| NG229 Surveillance fœtale pendant le travail | 2022, mise à jour 25/03/2026 | 98 | 21 | OB-64 (lien OB-61) |
| NG192 Césarienne | 2021, mise à jour 10/06/2025 | 142 | 20 | OB-68, OB-69 |
| NG88 Ménorragies | 2018, mise à jour 07/07/2026 | 62 | 9 | GY-01 (lien GY-11) |
| NG123 Incontinence urinaire et prolapsus | 2019 | 173 | 31 | GY-36, GY-37 |
| NG73 Endométriose | 2017, mise à jour 11/11/2024 | 55 | 12 | GY-16 |
| NG201 Suivi de grossesse | 2021 | 101 | 14 | OB-02 |
| CG192 Santé mentale périnatale | 2014, mise à jour 11/02/2020 | 111 | 25 | OB-37 |
| NG194 Soins postnatals | 2021, mise à jour 09/06/2026 | 88 | 16 | OB-77, OB-78 (lien OB-79) |
| **Total du lot** | | **1 360** | **264** | 38 fiches nouvellement couvertes |

**Méthode**
- Pages de recommandations analysées (début-fin) : CG192 6-36, NG123 6-71, NG126 8-45, NG192 6-37, NG194 7-35, NG201 6-61, NG207 6-26, NG229 5-31, NG235 9-93, NG25 6-21, NG73 6-19, NG88 5-18.
- Enchaînement des scripts :
  1. `parse_nice_guideline.py` ;
  2. `make_configs_nice_batch1.py` : titre, dates et pages lus dans le PDF ; correspondance des sections avec les fiches du référentiel ;
  3. `build_nice_guideline.py` ;
  4. `build_nice_html_tables.py`.
- **Deux améliorations du parseur générique**, sans régression : NG23 et NG257 ressortent strictement identiques.
  1. **Guidelines sans balise d'année (NG201)** : la section est déduite du numéro de la recommandation ; une recommandation se termine à la section suivante ou à un encadré.
  2. **Encadrés de justification placés dans le texte** (« Why the committee made these / the 2019 recommendations », « How the recommendations might affect practice ») : ils sont reconnus et ignorés, et ne sont plus pris pour des tableaux. Les renvois aux evidence reviews qu'ils contiennent restent rattachés.
- **Tableaux** : 14 tableaux (NG235 T1-T12, NG207 T1, NG123 T1) sont restructurés depuis les pages HTML NICE.
  - **333/333 cellules** sont retrouvées d'un seul tenant dans le texte du PDF.
  - Témoin négatif : 264 au lieu de 246, 600 µg au lieu de 800 µg, 1 414 au lieu de 1 144 sont bien rejetés.
  - Exemple : le tableau 12 de NG235 (choix des utérotoniques dans l'HPP par atonie) est maintenant structuré ligne par ligne.
- **Contrôle qualité global** : aucun champ manquant, aucun doublon, couverture chunk ↔ recommandation complète, aucun pied de page ni encadré recopié.
- Aucun élément partiel pour ce lot.

**Moteur** : évaluation clinique étendue à 47 questions, dont 15 sur ce lot : **46/47**.
- Le lexique de recherche a été enrichi de 120 termes d'obstétrique et de gynécologie.
- La couverture d'une question pondère désormais chaque mot par sa rareté dans la base (IDF), et les mots de demande sont pondérés à la baisse.
- 8 éléments au plus par réponse.
- 83 tests unitaires OK. Le témoin « paracétamol » a été remplacé par « colchicine », car la base contient maintenant des recommandations sur le paracétamol.

---

## Extension du 19/11/2026 – lot RCOG (Green-top Guidelines citées par le référentiel)

Les GTG ont été téléchargées depuis rcog.org.uk le 19/11/2026 et sont archivées dans `data/clinical_kb/sources/_cngof_rcog_batch/`, avec les pages web RCOG et leur historique de version (`rcog_version_history.json`).

| Document | Version | Recommandations | Chunks | Fiches |
|---|---|---|---|---|
| GTG 13 Varicelle et grossesse | 2015, mise à jour mineure 2024 (PEP UKHSA) | 34 | 10 | OB-42 |
| GTG 29 Déchirures périnéales du 3e et 4e degré | 2015 | 38 | 15 | OB-70, GY-40 |
| GTG 34 Kystes ovariens après la ménopause | 2016, mise à jour mineure de déc. 2025 | 40 | 19 | GY-19 |
| GTG 41 Douleur pelvienne chronique (prise en charge initiale) | 2012 | 27 | 14 | GY-17 |
| GTG 50 Procidence du cordon | 2014 (revue 2024 : pas de mise à jour) | 46 | 14 | OB-71 |
| GTG 53 Mutilations sexuelles féminines | 2015 | 42 | 17 | GY-31 |
| GTG 62 Masses ovariennes avant la ménopause (RCOG/BSGE) | 2011 | 21 | 15 | GY-19 |
| GTG 63 Hémorragie antepartum | 2011 | 55 | 24 | OB-51 |
| GTG 67 Hyperplasie de l'endomètre (RCOG/BSGE) | 2016 | 54 | 16 | GY-13 |
| **Total du lot** | | **357** | **144** | 9 fiches nouvellement couvertes |

Plusieurs GTG sont anciennes, et le site RCOG indique pour plusieurs d'entre elles qu'une mise à jour est en préparation (GTG 29, 34, 41, 53, 62, 63, 67). L'historique de version est recopié dans `source_documents.jsonl` (`rcog_version_history`).

**Méthode** : `parse_rcog_gtg.py` (pdfplumber) → `build_rcog_gtg.py`.
- **Lecture dans la géométrie de la page.** Chaque recommandation RCOG est un bloc en gras, avec son grade dans une case en marge (A, B, C, D, ou ✓ = point de bonne pratique).
  - La case est centrée sur le bloc ; chaque case est donc rattachée au bloc en gras le plus proche.
  - Une recommandation coupée par un saut de page est recousue.
  - Les titres (question clinique, section) donnent le contexte.
- **Vérification indépendante du texte** : chaque texte est retrouvé à l'identique dans pdftotext. C'est le cas des 357 recommandations.
  - Témoin négatif rejeté : « should » → « should not », chiffre modifié, « women » → « men ».
- **Vérification indépendante des grades** : sur chaque page, les lettres de grade extraites par pdftotext correspondent à celles du parseur, sur les 111 pages concernées (pages de légende exclues).
  - Ce contrôle a révélé un cas dans la GTG 67 : deux recommandations identiques mot pour mot, dans deux sections différentes (hyperplasie sans atypie et hyperplasie atypique). Les deux sont maintenant conservées, chacune avec sa section.
- **Résumé exécutif et corps du texte** : le résumé reprend les recommandations du corps du texte. Un seul enregistrement est gardé, avec le texte du corps et les deux pages. Quand le résumé est formulé autrement (12 cas), sa formulation est conservée telle quelle dans `document_remark`.
- **Grades** : le grade RCOG est une force de recommandation, définie à partir du niveau des études qui la soutiennent.
  - Les définitions A–D sont recopiées de chaque PDF (`strength_convention`, `grade_definition`).
  - Dans les GTG 29 et 53, ces définitions sont en image : seule la définition du point de bonne pratique est reprise.
  - Le niveau de preuve d'une recommandation n'est pas imprimé avec elle : `evidence_level` reste vide. Le grade n'est jamais présenté comme un niveau de preuve.
- **Cas relus sur le rendu des pages** :
  - GTG 34 : l'encadré modifié en décembre 2025 (p. 4 et p. 19) est superposé dans le PDF, et l'ordre de ses caractères est brouillé dans la géométrie. Son texte est repris de pdftotext et a été comparé au rendu des pages ; grade D lu dans la case.
  - GTG 34 : les lettres grecques α-FP et β-hCG (police symbole) ont été lues sur le rendu de la page 10.
- **Non transcrits** : les algorithmes cliniques et les figures (une entrée PARTIALLY_VERIFIED par GTG dans `failed_extractions.jsonl`).

**GTG non obtenues** : les GTG suivantes, citées par le référentiel, sont publiées dans BJOG (Wiley). Le site de l'éditeur présente une vérification anti-robot, qui n'a pas été contournée, et elles ne sont pas en libre accès dans PMC : GTG 5, 17, 20a, 20b, 21, 27a, 27b, 31, 38, 42, 43, 48, 52, 55, 64, 69. Elles pourront être ingérées si leurs PDF sont déposés dans `data/clinical_kb/sources/_cngof_rcog_batch/` (`gtgNN.pdf`).

**Moteur** : 12 questions d'évaluation ajoutées sur ce lot ; résultat **58/59**. Lexique de recherche : 53 termes ajoutés (procidence, varicelle, OASIS, MSF, hyperplasie, kystes, douleur pelvienne, délai, catégorie, première intention…). 83 tests unitaires OK.

---

## Extension du 19/11/2026 – lot CNGOF (RPC citées par le référentiel)

Les PDF ont été téléchargés depuis les liens de cngof.fr/rpc le 19/11/2026. Ils sont archivés dans `data/clinical_kb/sources/_cngof_batch2/` (`urls.txt`, `sha256.txt`).

| Document | Format | Enregistrements | Chunks | Fiches |
|---|---|---|---|---|
| Dystocie des épaules 2015 | texte court | 86 (68 recos, 18 énoncés NP) | 10 | OB-66 |
| Retard de croissance intra-utérin 2013 | texte court | 124 (92, 32) | 16 | OB-52 |
| Présentation du siège 2020 | texte court | 86 (53, 33) | 10 | OB-65 |
| Prévention et protection périnéale 2018 | texte court + 1 tableau | 99 (48, 51) | 14 | OB-70, OB-80 |
| Contraception 2018 | texte court + 1 tableau | 254 (147, 107) | 24 | GY-25, GY-26, GY-27 |
| Infections génitales hautes 2018 (CNGOF-SPILF) | texte court + 2 tableaux | 65 (42, 23) | 10 | GY-21 (*) |
| Examen pelvien 2023 | GOFS, GRADE | 40 (27 recos, 13 absences de reco) | 40 | GY-41 |
| Mort fœtale 2024 (CFE) | GOFS, GRADE + avis d'experts | 87 (78, 9) | 56 | OB-83 |
| Les femmes ménopausées 2021 (CNGOF-GEMVi) | GOFS, texte court | 201 (67, 134) | 32 | GY-32, GY-33, GY-07, ON-15 |
| Imagerie de l'endométriose 2025 (HAS) | HAS | 72 recos | 46 | GY-16, EC-08 |
| **Total du lot** | | **1 114** | **258** | 19 fiches nouvellement couvertes |

(*) Le référentiel ne cite pas nommément cette RPC pour GY-21 ; c'est la RPC CNGOF sur le sujet de la fiche, listée sur cngof.fr/rpc.

**Non ingérés**
- *Cytologie cervico-utérine anormale 2025* : arbres décisionnels intégrés ensuite (voir la section suivante).
- *RFE du 20/04/2026* : il s'agit en fait de la gestion des anticoagulants avant une procédure invasive (GIHP/SFAR), hors sujet. Non ingéré.
- *Syphilis et grossesse 2025* (OB-44) et *Urgences vitales maternelles 2025* (OB-48, OB-76) : absentes de cngof.fr/rpc, enregistrées NOT_FOUND.

**Méthode – textes courts classiques (2013-2020)** : `parse_cngof_rpc_classic.py` → `build_cngof_classic.py`.
- **Unité extraite** : chaque phrase du corps du texte portant une mention imprimée.
  - Une phrase portant un grade (« grade A/B/C », « accord professionnel », « AP ») est une recommandation.
  - Une phrase portant seulement « NP1 à NP4 » est un énoncé de niveau de preuve.
- **Grade et niveau de preuve** sont stockés dans des champs séparés.
  - Quand une phrase porte plusieurs mentions, chacune reste à sa place dans le texte.
  - Quand une phrase commence par un pronom ou un connecteur (« Elle », « Cependant »…), la phrase précédente est conservée comme contexte.
- **Résumé** : non utilisé, car il reprend le corps du texte.
- **Comptage de contrôle** : toutes les mentions de grade du corps du texte sont captées, document par document (par exemple 285/285 pour la contraception).
- **Tableaux** : ils sont retirés du texte courant et extraits cellule par cellule avec pdfplumber. Chaque ligne de cellule est retrouvée dans pdftotext.
  - Exemple : les protocoles d'antibiothérapie des IGH (tableaux 1 et 2), notes comprises.
- **Figures** (algorithmes) : non transcrites.

**Méthode – articles GOFS et document HAS** : `pdf_text_gofs.py` → `parse_cngof_gofs.py` (modes `boxed` et `sentences`) → `build_cngof_gofs.py`.
- **Accents.** Dans ces PDF, les accents sont des glyphes séparés. Le texte est donc reconstruit avec pdfplumber : chaque accent est rattaché à sa lettre, les colonnes sont lues séparément, et les tableaux réglés sont exclus.
- **Polices symboles lues sur le rendu des pages** (deux occurrences chacune) : µ, ≥, ≤, ±, −, ©, ®, °, ainsi que les puces.
  - **Point critique** : le µ de la police symbole sort comme « m » de tous les extracteurs.
  - Sans cette lecture, « acide folique 400 µg/j » ou « misoprostol 400 µg toutes les 4 h » seraient devenus des doses en mg.
- **Filigrane de téléchargement de l'éditeur** : jamais recopié, et aucun n'est présent dans la base (contrôle).
- **Recommandations GRADE (examen pelvien, mort fœtale)** : une unité par « Recommandation N » ou « Proposition N ».
  - L'encadré est recopié tel quel, coquilles de la source comprises (« RECOMANDATION », « QUALITÈ DE PREUVE »).
  - La force (forte, faible, absence de recommandation, avis d'experts, accord professionnel) et la qualité de la preuve vont dans des champs séparés.
  - La question clinique n'est retenue que si son numéro correspond à celui de la recommandation.
- **Vérification indépendante** : chaque texte est retrouvé dans pdftotext, en ignorant les accents.
  - Les symboles sont acceptés sous la forme que pdftotext leur donne, mesurée par alignement : − → « a », ® → « 1 », ° → « 8 », ▪ → « b ».
  - Cinq phrases sont coupées dans pdftotext par la ligne du journal ou un tableau. Elles sont vérifiées par segments contigus, et l'écart doit être exclusivement de la mise en page (motif complet).
  - **Témoin négatif** : 374 altérations de ces 5 phrases ont été testées (mot ajouté, mot supprimé, chiffre changé, « recommandé » → « déconseillé »). Seules sont acceptées la suppression du premier ou du dernier mot (limite commune à toute vérification par sous-chaîne) et celle d'un « ; ».
- **Tableaux** (8) et figures : non transcrits, listés dans `failed_extractions.jsonl`.

**Correction d'un défaut ancien** : deux propositions du CFE diabète antérieur 2025 (P2.7.2, P5.2) se terminaient par la ligne de copyright de l'éditeur.
- Le filtre de `build_cngof_diabete_2025.py` a été élargi et le document relancé.
- Seuls ces 2 textes et leurs 2 chunks ont changé (comparaison complète avant/après).

**Moteur** : 12 questions d'évaluation ajoutées sur ce lot ; résultat **70/71**. Lexique : DIU → contraception intra-utérine. 83 tests unitaires OK. Contrôle manuel : la question sur le misoprostol en cas de mort fœtale cite « 400 µg toutes les 4 h ».

---

## Extension du 19/11/2026 – arbres décisionnels du CFE « cytologie cervico-utérine anormale » 2025 (ON-01, ON-02)

Les recommandations du CFE (GOFS 2025;53:54-75) sont 17 arbres décisionnels imprimés en image (pages 6 à 22 du PDF), sans texte vectoriel. Ils sont transcrits et intégrés : **66 chemins de décision** (un enregistrement par chemin, de la situation initiale jusqu'à l'étape finale) et **17 chunks**, un par arbre complet avec ses notes.

**Méthode** : `cngof_col_2025_trees_transcription.txt` → `build_cngof_col_trees_2025.py`.
- **Transcription** : lecture visuelle des pages rendues à 3 600 px de large. La notation (boîtes, conditions, options en pointillés, renvois, repères M12/M24…, encadrés, notes) est décrite en tête du fichier. Le texte est recopié tel qu'imprimé, coquilles comprises (« à 1 ans », « initale »).
- **Second lecteur indépendant : l'OCR de Windows** (fr-FR, `tools/ocr_windows.ps1`, sorties dans `sources/_cngof_batch2/col_trees/`). Pour chaque arbre :
  - tous les mots transcrits sont retrouvés par l'OCR, et tous les mots lus par l'OCR sont transcrits ;
  - les nombres sont identiques ;
  - résultat : 17/17.
- **Désaccords entre l'OCR et ma lecture** : chacun a été tranché sur une vignette de l'image (`col_trees/adjudication*.png`).
  - Erreurs de l'OCR : « ian » pour « 1 an », « onction » pour « jonction », « istologiqu », « p161nk4a », « H PV » coupé ; mots non lus (M6, RCP, éliminer) ; un trait pointillé lu comme « 1 ».
  - **Une erreur de transcription corrigée** : le titre de l'arbre 2 porte « reflexe », sans accent.
- **Témoin négatif** : une transcription altérée est rejetée. Cinq cas testés : durée « 5 ans » → « 3 ans », M72 → M62, condition « Négatif » → « Positif », « anormale » → « normale », « Arbres 14 à 17 » → « 14 à 16 ».
- **Agrément Delphi de chaque arbre** (Tableau 2 de l'article, en texte) : agrément en %, validité et clarté médianes (min–max). Les 17 lignes sont vérifiées dans pdftotext, et le témoin (87 → 78) est rejeté.
- **Limite** : le contrôle OCR porte sur les mots, pas sur les branches. Le sens des flèches n'a été lu que par moi.
  - Les 66 chemins et les 17 chunks restent donc **PARTIALLY_VERIFIED**, jusqu'à validation par le relecteur clinique dans `clinical_review.json`.
  - Le moteur affiche désormais ce statut pour les chunks comme pour les recommandations.
- Le constructeur GOFS ne gère plus ce document.

**Moteur** : 4 questions d'évaluation ajoutées ; résultat **74/75**. 83 tests unitaires OK.

**Validation clinique (19/11/2026)** : le relecteur clinique a validé la structure des branches des 17 arbres (réponse « Oui, valider »).
- La décision est consignée dans `clinical_review.json` avec les identifiants des 66 chemins et des 17 chunks.
- Le statut d'extraction reste PARTIALLY_VERIFIED, selon la règle de ce fichier : la validation clinique est un attribut distinct du statut de vérification sur la source.
- Le moteur affiche les deux informations sous chaque élément : « Statut d'extraction : PARTIALLY_VERIFIED » et « Validation clinique : structure validée par le relecteur clinique ».

---

## Extension du 19/11/2026 – lot OMS / FIGO / ACOG (n° 1)

Sources archivées dans `data/clinical_kb/sources/_who_figo_batch/` (`urls.txt`). Les PDF de l'OMS ont été obtenus par l'API publique de l'archive IRIS (DSpace) ; le XML JATS de FIGO vient d'Europe PMC.

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Treatment of Treponema pallidum (syphilis), 2016 | 14 énoncés (10 recommandations + 4 alternatives) | 6 | OB-44 (lien GY-22) |
| OMS – Prevention of mother-to-child transmission of HBV, 2020 | 4 (2 nouvelles recommandations + 2 existantes citées) | 3 | OB-46 |
| FIGO Cancer Report 2025 – vulve | sections et 2 tableaux (stadification FIGO 2021) | 38 | ON-08 |
| FIGO Cancer Report 2025 – vagin | sections et 1 tableau | 37 | ON-08 |
| FIGO Cancer Report 2025 – maladie trophoblastique gestationnelle | sections et 3 tableaux (stadification, score OMS modifié FIGO, EMA-CO) | 33 | ON-09 |
| FIGO 2026 – stadification des néoplasies trophoblastiques gestationnelles | sections et 7 tableaux | 26 | ON-09 |

**OMS**
- **Grade** : la force (forte ou conditionnelle) et la qualité des preuves GRADE sont stockées dans des champs séparés.
- **Syphilis** : extraite du chapitre 4. Les « Remarks » sont conservées telles quelles.
- **Hépatite B** : extraite des encadrés du résumé. « log10 » est reconstitué : l'indice 10 est imprimé à part.
- **Vérification** : 18 énoncés sur 18, avec plusieurs extracteurs.
  - pdfplumber, page entière ou par colonnes ;
  - pdfplumber sur la colonne de texte découpée, quand la colonne des grades est imprimée sur les mêmes lignes ;
  - pdftotext -layout, dans 1 cas où pdfplumber ne lit pas l'indice (même moteur, autre mode ; le cas est indiqué dans `verification_method`) ;
  - lecture du rendu de la page pour la recommandation 6 de la syphilis, que tous les extracteurs mélangent à la colonne voisine.
- **Témoin négatif** : la dose modifiée, la voie modifiée et la négation ajoutée sont bien rejetées.

**FIGO Cancer Reports**
- Ce sont des revues de synthèse, sans recommandations gradées. Elles sont intégrées uniquement en chunks (sections de texte et tableaux cellule par cellule), sans enregistrement de recommandation.
- Le texte est copié du XML JATS de l'éditeur. Les appels de références bibliographiques sont retirés ; les appels de note de tableau sont conservés.
- Les versions 2025 et 2026 sont retenues, plus récentes que les versions 2018 et 2021 citées par le référentiel.

**Non obtenus** (`failed_extractions.jsonl`, INACCESSIBLE)
- **ACOG, 21 entrées** (OB-03, 04, 06, 07, 08, 10, 18, 28, 40, 43, 53 ; GY-02, 03, 15, 18, 20, 28, 30, 42 ; ON-10 ; EC-04).
  - Sur acog.org, le texte intégral est réservé aux membres.
  - La revue (LWW) présente une vérification anti-robot, non contournée.
- **FIGO placenta accreta 2018** (OB-50) : non déposé dans PMC, et le site Wiley présente une vérification anti-robot.
- **FIGO croissance fœtale 2021** (EC-03) : le XML est en libre accès, mais les encadrés de recommandations sont des images. Le PDF de PMC est derrière un défi anti-robot, et les images renvoient 403.

**Téléchargés mais pas encore ingérés** : OMS Abortion care guideline 2022 (GY-29), Guidelines for symptomatic STIs 2021 (GY-22), Haemoglobin cutoffs 2024 (OB-28).

**Moteur** :
- 5 questions d'évaluation ajoutées ; résultat **79/80**.
- Lexique : stade, stadification, score pronostique, néoplasie trophoblastique, syphilis, hépatite B…
- « moment » et « prendre » sont désormais des mots de demande, pondérés à la baisse : la question sur l'aspirine du RCIU passait sous le seuil de 0,6 à cause du changement des poids IDF.
- 83 tests unitaires OK.

---

## Extension du 19/11/2026 – lot OMS n° 2 (anémie, IST)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Guideline on haemoglobin cutoffs to define anaemia, 2024 | 9 énoncés normatifs | 14 (dont 5 tableaux) | OB-28 |
| OMS – Guidelines for the management of symptomatic STIs, 2021 | 24 énoncés du résumé (recommandations GRADE et « good practice statements ») | 13 (dont 6 tableaux de traitement) | GY-22, GY-20, GY-21 |

**Hémoglobine 2024**
- Les 9 « normative statements » ne sont pas des recommandations GRADE ; ce statut est indiqué dans `recommendation_grade`. Les « Remarks » sont conservées telles quelles.
- **Tableaux 2 à 6** (seuils d'anémie, sévérité, corrections pour l'altitude et le tabac, signification en santé publique) : ils n'ont pas de filets.
  - Leurs cellules sont recopiées de pdftotext dans `scripts/clinical_kb/who_hb_2024_tables.json`, et chaque cellule est retrouvée par pdfplumber.
  - Chaque tableau a été comparé au rendu de sa page. L'ordre des trimestres de grossesse est confirmé : « <105 » au deuxième trimestre.
  - La coquille de la source « Adults, 15–65, years men » est conservée.
- **Témoin négatif** : des valeurs absentes de la page sont rejetées. Limite : la présence d'une cellule ne prouve pas son appariement, qui a été contrôlé visuellement.

**IST 2021**
- **Chapitre 1** : une unité correspond au texte situé entre deux cellules de grade. Les listes qui se poursuivent après un saut de page sont rattachées à leur unité.
- **Vérification** : chaque puce et chaque phrase est retrouvée par pdfplumber, page entière ou colonne découpée (24 unités sur 24). Le témoin négatif est rejeté.
- **Tableaux de traitement 3 à 8** : ils sont réglés. L'appariement des cellules vient de leur géométrie dans pdfplumber, et chaque ligne de cellule est retrouvée dans pdftotext.
- **Coquille de la source** : « Azithromycin 500 gram » (*M. genitalium*, tableau 5) est conservée, avec une note visible renvoyant à la posologie du tableau 3.

**Moteur**
- **Seuil de confiance** : la couverture est comparée après arrondi (`round(cov, 6) >= 0.6`). Un artefact de calcul (0,5999…) faisait échouer des questions pourtant couvertes.
- **Lexique** : deuxième/premier/troisième, seuil, définit, hémoglobine, anémie, syndromique, cervicite, pertes vaginales…
- **Page source vide** : elle apparaissait comme « None » dans la réponse, qui était alors bloquée par le contrôle d'ancrage. Le constructeur IST s'arrête désormais si une page est introuvable.
- **Évaluation** : 6 questions ajoutées ; résultat **85/86**. 83 tests unitaires OK.


---

## Extension du 20/11/2026 – OMS Abortion care guideline 2022 (GY-29)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Abortion care guideline, mars 2022 | 49 lignes du tableau récapitulatif (recommandations 1 à 54) | 44 (dont 28 chunks pour les 24 matrices par type de professionnel ; 16 chunks de regroupement) | GY-29 |

- **Source** : le tableau réglé du résumé (« executive summary », pages 27 à 37). Une ligne correspond à un enregistrement. Les lignes qui regroupent plusieurs recommandations gardent leur numéro groupé (R11-14, R15-16, R35-36). La recommandation 49 est la seule « best practice statement ».
- **Force** : déduite de la convention de rédaction de l'OMS (« We recommend » = forte, « We suggest » = conditionnelle, « We recommend against » = forte contre). R41 (contraception après IVG, catégories MEC) et R54 (préservatifs) n'emploient aucune de ces formulations : force « non déterminée par la formulation », non complétée. Le niveau de preuve n'est pas indiqué dans ce tableau : `evidence_level` reste vide et n'a pas été complété.
- **Matrices « health worker »** (qui peut réaliser chaque acte) : chunks de type tableau, découpés entre deux lignes (en-tête répété).
- **Extraction** : cellules lues par pdfplumber. Les capitales coupées sont recollées seulement si le mot existe dans le pdftotext de la même page.
- **Vérification** : chaque ligne de cellule est retrouvée dans le pdftotext de la même page. Témoin négatif : des doses modifiées sont rejetées. Contrôle visuel du rendu de la page 32 (R29 : 200 mg de mifépristone, 400 µg de misoprostol).
- **Particularité de la source** : le renvoi de note « ‡ » est encodé « ǂ » ; il est conservé.
- **Moteur** : lexique IVG/avortement, mifépristone, misoprostol, antibioprophylaxie, antalgie, bloc paracervical, échographie, « obligatoire » ; mots faibles « moment », « prendre », « poser ».
- **Évaluation** : 6 questions IVG ajoutées. La question « œstrogènes vaginaux » acceptait seulement 3 identifiants ; NICE NG23 1.5.6 et 1.5.7 et IMS S5-11, qui répondent directement, y sont ajoutés (la réponse citait 8 recommandations pertinentes, 1.5.5 classée 9e à 0,001 près). Résultat : **92/92** ; 83 tests unitaires OK.

---

## Extension du 20/11/2026 – lot ESHRE (et guideline internationale SOPK 2023)

| Document | Enregistrements (comptés, comparés au résumé) | Chunks | Fiches |
|---|---|---|---|
| ESHRE – Recurrent pregnancy loss, mise à jour 2022 (HRO 2023) | 0 (remplacés le 20/11 par la guideline complète, voir ci-dessous) | 2 (tableaux de comparaison 2017/2022) | OB-15 |
| ESHRE – Endometriosis 2022 | 109 (109 / 109) | 35 | GY-16, PM-12 |
| ESHRE – Premature ovarian insufficiency 2024 | 146 (146 lignes / 145 annoncées (un énoncé répété dans 2 sections)) | 10 | GY-07 |
| ESHRE – Unexplained infertility 2023 | 52 (52 / 52) | 15 | PM-03, PM-05, PM-02 |
| ESHRE – Recurrent implantation failure 2023 (bonne pratique) | 33 (33 (pas de total annoncé)) | 29 | PM-10 |
| ESHRE – Add-ons in reproductive medicine 2023 (bonne pratique) | 42 (42 / 42) | 45 | PM-10, PM-08, GY-14 |
| ESHRE – Female fertility preservation 2020 | 78 (78 / 78) | 18 | ON-14, PM-14 |
| ESHRE – MAR in patients with a viral infection/disease 2021 | 90 (90 = 78 recommandations + 12 « Conclusion ») | 28 | PM-17 |
| Guideline internationale SOPK 2023 (Monash, ESHRE, ASRM…) – JCEM | 257 (257 / 254 annoncées (126 « practice points » dans le tableau, 123 annoncés)) | 68 | GY-05, PM-04 |

- **Source** : texte intégral XML JATS de l'éditeur (Europe PMC), en libre accès (licences CC BY-NC 4.0 ; CC BY 4.0 pour l'IOP). Les PDF n'ont pas été récupérés (page PMC à défi anti-robot, non contournée). Script : `scripts/clinical_kb/build_eshre_hro.py`.
- **Une recommandation = une ligne de tableau** : dans ces articles, chaque recommandation est dans un petit tableau, avec sa force et la certitude GRADE dans la cellule voisine.
  - La **force** (`recommendation_grade` : forte, faible/conditionnelle, GPP, research only, GDG statement, conclusion) et la **certitude des preuves** (`evidence_level`, symboles ⊕/○/◯/⨁ recopiés tels quels) sont rangées dans deux champs distincts, sans conversion.
  - Les cellules de grade sont des listes JATS de type « simple » : aucune puce n'est ajoutée.
- **Particularités** :
  - **Fausses couches à répétition** : l'article de 2022 ne publie que les 12 recommandations modifiées ou ajoutées ; il est désormais gardé en 2 chunks de comparaison 2017/2022. Les recommandations viennent de la guideline complète (section suivante).
  - **Échecs d'implantation (RIF)** : la source code chaque recommandation par une couleur (vert = recommandé, orange = à envisager, rouge = non recommandé). Le XML ne contient pas la couleur : `recommendation_grade` le signale, et seule la formulation fait foi.
  - **Add-ons** : la force est l'une des quatre formulations standard définies au tableau 1 de la source, lue dans le texte de l'énoncé. La certitude (efficacité, sécurité) est reprise des tableaux récapitulatifs T2, T4 et T5 quand l'énoncé y est retrouvé (41 sur 42 ; « Microfluidics can be considered » en est absent, sa certitude reste vide). Les 5 tableaux légendés sont aussi stockés en chunks.
  - **SOPK** : la force vient de la légende ❖ du document (tableau T3), le type (EBR, CR, PP) de son tableau T1. Les 13 « practice points » sans numéro reçoivent un identifiant `-PP<k>` rattaché au dernier numéro. Écart de 3 « practice points » avec le résumé (126 contre 123), que la source n'explique pas.
  - **Infections virales** : les 12 « Conclusion » du groupe de travail sont gardées comme énoncés sans gradation (78 recommandations + 12 conclusions).
  - **Endométriose** : le tableau des membres du groupe (noms, affiliations) est exclu.
- **Vérification** :
  - chaque énoncé est retrouvé dans un aplatissement indépendant du texte intégral (819 sur 819) ;
  - le nombre d'énoncés est comparé au nombre annoncé dans le résumé de chaque article (écarts expliqués ci-dessus) ;
  - témoin négatif : des énoncés modifiés (négation retirée, texte inversé) sont rejetés.
- **Moteur** : lexique clomifène, diagnostiquer, utiliser, biomarqueur, sanguin, « jusqu'à » (until), HT (hormone therapy).
  - Le poids d'un mot absent du lexique augmente avec la taille de la base : « Létrozole ou clomifène dans le SOPK ? » est passée sous le seuil jusqu'à l'ajout de « clomiphene ».
- **Évaluation** : 9 questions ESHRE ajoutées ; **101/101** ; 83 tests unitaires OK.
- **Restent pour l'ESHRE** : intégrés le 20/11/2026 (lot ESHRE n° 2, section suivante).

---

## Extension du 20/11/2026 – ESHRE Recurrent Pregnancy Loss, guideline complète (mise à jour 2022)

| Document | Enregistrements | Chunks | Fiche |
|---|---|---|---|
| ESHRE – Recurrent Pregnancy Loss, update 2022 (PDF eshre.eu, version finale janvier 2023 v2) | 81 : 77 recommandations numérotées, la recommandation 10 répétée au chapitre 10, 3 conclusions | 19 (un par chapitre, avec les justifications) | OB-15 |

- **Source** : tableau réglé « List of all recommendations » (pages 8 à 16 du PDF), colonnes chapitre, n°, recommandation, force, qualité des preuves, justification, remarques. Scripts : `parse_eshre_rpl_full.py` (géométrie pdfplumber) puis `build_eshre_rpl_full.py`.
- **Lecture du tableau** :
  - une ligne = la bande entre deux filets de la colonne « Recommendation » ; les bandeaux gris de partie (sans filets propres) servent aussi de limites ;
  - les cellules de justification fusionnées sur plusieurs lignes sont rattachées à chaque ligne qu'elles couvrent ; celles qui n'ont pas de filet du haut ou du bas sont fermées par le premier ou le dernier filet de la page ;
  - une justification coupée par un saut de page (n° 63-64) est recollée ; un texte de recommandation coupé par un saut de page (n° 14, 44, 73) est recollé ;
  - un mot composé coupé en fin de ligne (« colony-stimulating », « HLA-DQB1 », « meta-analysis », « evidence-based ») est recollé sans espace.
  - Contrôle visuel des pages 9, 11, 12, 13 et 15 : les justifications réellement vides (n° 36, 38, 49, 50, 65) le sont aussi sur le rendu.
- **Force et qualité, champs séparés** : force Strong / Conditional / GPP ; conclusions sans gradation. La qualité est imprimée en ⊕ (police Symbol) et en cases vides (glyphe Wingdings 2, affiché comme un petit carré) ; transcrite ⊕/○, nombre de ⊕ tel qu'imprimé, toujours 4 symboles.
- **Contrôle croisé avec l'article HRO 2023** (texte JATS indépendant) : les 12 recommandations modifiées ou ajoutées en 2022 (et la répétition du n° 10) ont la même force et le même nombre de ⊕ dans les deux sources (13/13). Le texte est identique pour 9 ; 4 variantes de rédaction (« 4 » / « four », « 3 » / « three », sigles développés G-CSF et IvIg, « GDG » / « Guideline Development Group ») sont gardées en remarque. La formulation 2017 de chaque recommandation modifiée est reprise de l'article HRO.
- **Vérification** : chaque ligne de cellule est retrouvée dans pdftotext -raw de sa page (81/81) ; mot de force retrouvé sur la page ; témoin négatif : 31 altérations (nombre +1, négation retirée) toutes rejetées.
- **Hors périmètre** : le texte des chapitres (preuves détaillées, tableaux SOF) n'est pas intégré ; seules la liste, ses justifications et ses remarques le sont.
- **Évaluation** : questions RPL mises à jour (nouveaux identifiants) et 3 ajoutées ; **104/104** ; 83 tests unitaires OK.

---

## Extension du 20/11/2026 – lot ESHRE n° 2 (don, PGT, psychosocial, terminologie GEU, classification des malformations)

| Document | Enregistrements | Chunks | Fiche |
|---|---|---|---|
| ESHRE – Information provision for those involved in reproductive donation 2022 (HRO) | 94 puces d'encadrés (91 annoncées : donneurs 35/32, futurs parents 32/32, personnes issues d'un don 26/27, recherche 1) | 28 | PM-15 |
| ESHRE – Managing chromosomal mosaicism 2022 (HRO), tableau 3 | 30 puces | 12 | PM-16 |
| ESHRE – Routine psychosocial care in infertility and MAR 2015 (PDF eshre.eu) | 125 (14 A, 31 B, 51 C, 29 GPP) | 45 | PM-18 |
| ESHRE PGT Consortium 2020 – PGT-SR/PGT-A | 0 (texte suivi, en sections) | 99 | PM-16 |
| ESHRE PGT Consortium 2020 – PGT-M | 0 (texte suivi, en sections) | 76 | PM-16 |
| ESHRE PGT Consortium et SIG Embryology 2020 – biopsie | 0 (texte suivi, en sections) | 53 | PM-16 |
| ESHRE PGT Consortium 2020 – organisation du PGT | 0 (texte suivi, en sections) | 41 | PM-16 |
| ESHRE 2020 – Terminologie échographique des grossesses intra-utérines et extra-utérines | 0 (texte suivi, en sections) | 33 | OB-16 |
| ESHRE/ESGE 2013 – Classification des anomalies congénitales de l'appareil génital féminin | 0 (texte suivi, en sections) | 28 | GY-10 |

- **Sources** : XML JATS Europe PMC (8 articles en libre accès, CC BY-NC 4.0) et PDF du site ESHRE pour le guide psychosocial 2015 (absent de PMC). Script : `scripts/clinical_kb/build_eshre_batch2.py` ; liste psychosociale lue par `parse_eshre_psy2015.py`.
- **Don 2022** : un enregistrement par puce des encadrés « Recommendation(s) ». Deux encadrés ne contiennent que leur titre : la liste qui les suit immédiatement est leur contenu. Recommandations non gradées par la source (indiqué dans `recommendation_grade`). Écart avec le résumé de l'article (94 contre 91, répartition ci-dessus), que la source n'explique pas ; 2 énoncés répétés à l'identique (encadrés 21 et 26) sont signalés dans `document_remark`.
- **Mosaïcisme 2022** : un enregistrement par puce du tableau 3, rubriques reprises des lignes de titre. Les appels de note du tableau sont retirés du texte et la note (« recommandation déjà présente dans les recommandations PGT précédentes ») est mise en remarque ; la vérification porte sur le texte avec ses appels de note.
- **Psychosocial 2015** : liste de toutes les recommandations (p. 12-24), lue par taille de police et position (chapitre, question, sous-titre, tronc, puce). Un énoncé à puce = tronc commun + puce, tous deux recopiés (« Fertility staff should be aware that patients value » + « how staff relate to them. »). Grade A-D ou GPP imprimé après chaque énoncé ; dans ce guide, le grade A-D reflète la force des preuves (p. 10), indiqué dans `recommendation_grade`, `evidence_level` laissé vide. 9 rubriques marquées « - » (« absence of recommendations ») sont listées dans un chunk, sans enregistrement. Les marques de sous-puces (« o ») sont omises, leur texte reste dans la puce.
- **PGT 2020 (4 articles), terminologie GEU 2020, classification 2013** : les recommandations sont rédigées en texte suivi, sans balisage distinct ; elles ne sont **pas découpées en enregistrements** (ce découpage serait une interprétation). Intégrées en chunks : une section = un chunk (coupé aux limites de paragraphe, et de phrase au-delà de 3 000 caractères), un chunk par tableau, un chunk de légendes de figures (images non intégrées). Sections exclues : méthodes, remerciements, financement, conflits, références, avertissement.
- **Vérification** : énoncés et lignes de chunks retrouvés dans l'aplatissement indépendant du texte intégral (XML) ou dans pdftotext -raw de leur page (PDF) : aucun manquant. Témoins négatifs (« should » → « should not », négation retirée) rejetés.
- **Moteur** :
  - lexique : donneur, utilisation, jeter, mosaïque, bas niveau, arrêter, cicatrice, terminologie, cloisonné ; « pourquoi » ajouté aux mots faibles ;
  - bonus d'expression : les mots vides français (de, du, des, la, le, les, sur, en, et…) sont ignorés entre deux mots de la question, pour que « cicatrice de césarienne » corresponde à « caesarean scar ».
- **Évaluation** : 5 questions ajoutées ; **109/109** ; 83 tests unitaires OK. Une question formulée « Classification des malformations utérines : définition de l'utérus cloisonné » est orientée vers les fiches du référentiel (routage voulu pour les questions de type intitulé) ; elle est reformulée en question clinique (« Classe U2 : utérus cloisonné, quel seuil d'indentation fundique ? »).

---

## Extension du 20/11/2026 – lot OMS n° 3 (santé maternelle et périnatale, violences, mutilations)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Antenatal care for a positive pregnancy experience, 2016 | 49 | 48 | OB-02, OB-04 |
| OMS – Intrapartum care for a positive childbirth experience, 2018 | 56 | 51 | OB-61, OB-62 |
| OMS – Maternal and newborn care for a positive postnatal experience, 2022 | 63 | 49 | OB-77 |
| OMS – Care of the preterm or low-birth-weight infant, 2022 | 25 | 21 | OB-60 |
| OMS – Uterotonics for the prevention of PPH, 2018 | 10 | 1 | OB-73 |
| OMS – Prevention and treatment of pre-eclampsia and eclampsia, 2011 | 23 | 2 | OB-20 |
| OMS – Responding to intimate partner violence and sexual violence against women, 2013 | 38 | 13 | OB-38, GY-31 |
| OMS – Management of health complications from female genital mutilation, 2016 | 13 | 4 | GY-31 |
| OMS – Assessment of postpartum blood loss and treatment bundle for PPH, 2023 | 2 | 1 | OB-73 |
| OMS – Induction of labour at or beyond term, 2022 | 2 | 1 | OB-63, OB-54 |
| OMS – Daily iron and folic acid supplementation in pregnant women, 2012 | 1 | 2 | OB-28, OB-04 |

- **Source** : PDF anglais d'IRIS (dépôt institutionnel de l'OMS), dossier `sources/_who_batch3/`.
- **Guidelines « santé maternelle » au format commun** (prénatal, accouchement, post-partum, prématurés, utérotoniques) : `build_who_mca_recs.py`. Chaque recommandation est lue dans le bloc « RECOMMENDATION <n°> » du chapitre 3, de l'intitulé à la catégorie entre parenthèses.
  - Catégories OMS recopiées telles quelles : Recommended, Not recommended, Context-specific recommendation, Context-specific recommendation – research, Research-context recommendation, Recommended with targeted monitoring and evaluation, No recommendation issued. Pour les prématurés : force GRADE (Strong / Conditional) et certitude dans deux champs séparés.
  - Les nombres correspondent aux totaux des guidelines : prénatal 49, accouchement 56, post-partum 63, prématurés 25, utérotoniques 10.
  - La recommandation 1 sur les utérotoniques n'a pas de catégorie dans le corps du texte : elle est lue dans le tableau 1 du résumé, et l'appariement a été contrôlé sur le rendu de la page 10 ; les 9 autres catégories du tableau concordent avec le corps du texte.
  - L'identifiant « B1.4 » (prénatal) est imprimé ainsi dans la source, sans le point.
  - Lignes de titre courant et numéros de page retirés aux sauts de page ; marques de puce isolées remplacées par « • ». Les « Remarks » qui suivent chaque recommandation ne sont pas intégrées.
- **Autres formats** : `build_who_batch3b.py`.
  - **Prééclampsie 2011** : encadrés 1 (recommandé) et 2 (non recommandé), tableau sans filets lu par géométrie ; bornes de colonnes déduites des en-têtes de chaque page. 23 recommandations, comme annoncé ; qualité et force des 23 lignes contrôlées sur le rendu des pages 10 et 11. Les coupures de mot en fin de ligne sont tranchées par la forme la plus fréquente dans le document (« recom-mended » → « recommended », « pre-eclampsia » garde son trait d'union).
  - **Violences conjugales et sexuelles 2013** : tableau récapitulatif p. 13-19, 38 recommandations numérotées ; colonnes différentes sur les pages paires et impaires (bornes lues sur chaque page) ; notes de bas de page, appels de note en exposant et lettres d'onglet latéral exclus. Contrôle visuel de la page 14. Trois lignes ne correspondent à pdftotext qu'après retrait d'un appel de note collé au mot précédent (« decision-makingc ») : cas accepté et listé par le script.
  - **Mutilations sexuelles 2016** : liste récapitulative p. 12, 5 recommandations (R-1 à R-5, force et qualité) et 8 « best practice statements » (BP-1 à BP-8, sans gradation).
  - **HPP 2023** : 2 recommandations du tableau 1 (catégorie « Recommended »).
  - **Déclenchement 2022** : 2 recommandations avec la certitude des preuves ; aucune catégorie OMS n'est imprimée avec elles, la formulation (« is recommended » / « is not recommended ») est indiquée dans `recommendation_grade`.
  - **Fer et acide folique 2012** : 1 recommandation forte ; le tableau 1 (schéma d'administration) et ses remarques sont stockés en chunk.
- **Vérification** : chaque ligne retrouvée dans un second extracteur (pdfplumber pour ce qui vient de pdftotext, et l'inverse) ; catégorie ou grade retrouvé sur la page ; témoins négatifs (nombre modifié, négation ajoutée) rejetés. 282 enregistrements VERIFIED.
- **Moteur** : lexique épisiotomie, systématique, kangourou, accompagnant, choix, nouveau-né(s), faible poids, voie basse, agression sexuelle ; « lors » ajouté aux mots faibles.
- **Évaluation** : 9 questions ajoutées ; **118/118** ; 83 tests unitaires OK.
- **Téléchargés, pas encore intégrés** : dépistage et traitement des lésions précancéreuses du col (OMS 2021, 2e édition) et son complément 2026 sur le génotypage HPV. Le tableau de 2021 met côte à côte deux colonnes de population (générale / femmes vivant avec le VIH, lignes identiques ombrées) ; le texte de 2026 n'a pas de tableau récapitulatif. Ils demandent un traitement à part.
- **Documents OMS cités par le référentiel, non traités dans ce lot** : critères du diabète gestationnel 2013, sepsis maternel 2017, position sur les vaccins HPV 2022, fistules obstétricales 2006, near-miss 2011, liste de contrôle pour un accouchement sans risque 2015, VIH, paludisme, tuberculose, critères de recevabilité pour la contraception, manuel du sperme 2021, glossaire 2017, notes SAGE sur les vaccins.

---

## Extension du 20/11/2026 – lot OMS n° 4 (diabète gestationnel, sepsis, HPV, fistules, near-miss, liste de contrôle)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy, 2013 | 3 | 3 | OB-21 |
| OMS – Statement on maternal sepsis, 2017 | 1 | 2 | OB-48 |
| OMS – Human papillomavirus vaccines: WHO position paper, 2022 | 21 | 12 | GY-23, OB-05 |
| OMS – Duration of bladder catheterization after repair of simple obstetric urinary fistula, 2018 | 1 | 2 | GY-38 |
| OMS – Obstetric fistula: guiding principles for clinical management, 2006 | 0 | 25 | GY-38 |
| OMS – The WHO near-miss approach for maternal health, 2011 | 0 | 6 | OB-76 |
| OMS – WHO Safe Childbirth Checklist (implementation guide), 2015 | 0 | 4 | OB-84 |

- **Source** : PDF anglais d'IRIS (API DSpace), dossier `sources/_who_batch4/` (`urls.txt`) ; script `build_who_batch4.py`.
- **Diabète gestationnel 2013** : les 3 recommandations de la section 4, avec « Quality of evidence » et « Strength of recommendation » dans deux champs (R1 et R2 : not graded / not evaluated ; R3 : very low / weak). Le résumé d'orientation (p. 4-6) les formule autrement (par exemple « should be diagnosed … if one or more of the following criteria are met » pour R3) : la formulation du résumé est citée dans `document_remark`. Coquille de la source recopiée telle quelle (« 2-hplasma glucose », R2).
- **Sepsis maternel 2017** : la définition (encadré 2) ; force « non gradée » (définition issue d'une revue de la littérature et d'une consultation d'experts, p. 2) ; les attributs des critères d'identification sont en chunk (colonne droite de la p. 2, lue sur le rendu). La figure 1 (schéma d'application) n'est pas transcrite.
- **Vaccins HPV 2022** (Relevé épidémiologique hebdomadaire, bilingue) : 21 paragraphes de la section « WHO position », lus dans la colonne anglaise (x < 289) ; intertitres repris comme question ; appels de note retirés du texte (gardés pour la vérification) ; notes de bas de page exclues. La force n'est pas indiquée dans le texte de la note (les tableaux GRADE sont publiés à part, p. 1) : le champ le dit, sans rien compléter. « Research priorities » en chunk.
- **Sondage vésical après réparation de fistule 2018** : la recommandation unique (7 à 10 jours) ; force non imprimée avec l'énoncé ; qualité des preuves « low to moderate for critical outcomes » (p. 19) ; légère différence de formulation avec le résumé d'orientation (citée en remarque) ; les 6 remarques du groupe d'experts en chunk.
- **Chunks seuls** (pas de recommandation gradée) :
  - **Near-miss 2011** : définitions (2.1.1), encadré 1 (critères d'inclusion et critères de near-miss, deux colonnes), encadré 3 (indicateurs), encadré 4 (définitions opérationnelles, soins standard et indicateurs de processus ; tableau sans filets lu par géométrie, note a rattachée), glossaire de l'annexe 1 (colonne des définitions lue sur chaque page). Valeurs recopiées telles qu'imprimées : créatinine « ≥300 µmol/ml » dans l'encadré 1 mais « µmol/l » dans le glossaire.
  - **Liste de contrôle 2015** : les 4 étapes (admission, avant l'expulsion, après la naissance, avant la sortie), texte dans l'ordre de la couche texte du PDF (les pages mêlent colonnes et lignes pleine largeur), cases à cocher rendues par leurs libellés.
  - **Fistules 2006** : chapitre 3 (principes cliniques et chirurgicaux, p. 41-51) découpé sur les intertitres, sous-titres en italique conservés, et annexe A (classifications ; tableau des critères de difficulté lu par géométrie). Bibliographie et chapitres 1-2, 4-6 (programme, soins infirmiers, kinésithérapie, réinsertion) non repris.
- **Vérification** : chaque ligne de chaque enregistrement et de chaque chunk retrouvée dans l'extraction indépendante (pdftotext -raw ou pdfplumber) de sa page ; pour le tableau de l'annexe A, chaque fragment de cellule ; témoins négatifs (nombre +7 ou texte inversé) rejetés pour les 7 documents. 26 enregistrements VERIFIED.
- **Moteur** : lexique sondage (vésical), fistule(s), immunodéprimé(e)(s), VIH, vivant avec le VIH, liste de contrôle, expulsion, sepsis maternel, dysfonction, durée, réparation, schéma, une dose, near-miss, taux ; « partir » (« à partir de ») ajouté aux mots faibles (la question « anémie sévère … à partir de quel taux d'hémoglobine » passait au seuil de couverture et a basculé avec les nouveaux documents).
- **Évaluation** : 10 questions ajoutées ; **128/128** ; tests unitaires OK.
- **Restent** : critères de recevabilité pour la contraception (fiche déjà couverte par d'autres sources), manuel du sperme 2021 et glossaire 2017 (fiches déjà couvertes), notes SAGE sur les autres vaccins.

---

## Extension du 20/11/2026 – OMS dépistage et traitement des lésions précancéreuses du col (2021 et 2026)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| OMS – Guideline for screening and treatment of cervical pre-cancer lesions, 2e édition, 2021 | 30 | 7 | ON-01, ON-02 |
| OMS – Même guideline : use of HPV DNA genotyping, 2026 | 4 | 5 | ON-01, ON-02 |

- **Source** : PDF d'IRIS, dossier `sources/_who_batch3/` (CERVIX2021, CERVIX2026) ; script `build_who_cervix.py`.
- **2021** : les 30 énoncés numérotés de la section 4, lus à la suite dans le texte (et non dans le tableau 1 à deux colonnes du résumé, qui reprend les mêmes énoncés) : 4.1 population générale (n° 1-14), 4.2 femmes vivant avec le VIH (n° 21-34), 4.3 toutes les femmes (n° 41-42). Les numéros manquants sont voulus par l'OMS (note 5 de la source). Comptes conformes au total annoncé : 23 recommandations (3 fortes, 20 conditionnelles) et 7 énoncés de bonne pratique. Force et certainty dans deux champs. Les « Remarks » imprimées avec l'énoncé sont dans `document_remark` ; l'astérisque (énoncé identique pour les deux populations) est conservé et expliqué en remarque. Les notes de bas de page 5 à 7, qui tombaient au milieu de l'énoncé 25 au saut de page, sont retirées avant lecture. Les encadrés « Summary recommendation(s) » des sections 4.1 et 4.2 sont en chunks.
- **Exemple de différence entre populations conservée** : arrêt du dépistage après 50 ans, même énoncé (n° 6 et 26) mais certitude « low » pour la population générale et « very low » pour les femmes vivant avec le VIH, comme imprimé.
- **2026** : 3 recommandations conditionnelles (certitude faible) de la section 3.2 (capacité de suivi élevée, faible, indifférente), comparées au résumé d'orientation (identiques, ponctuation ignorée) ; la note « a » (test à 8 types HPV) est reprise en remarque. La section 3.3 (femmes vivant avec le VIH) déclare toujours valable la recommandation de 2021 sur le triage, mais la reformule avec « limited genotyping » au lieu de « partial genotyping » : enregistrée comme rappel, sans cotation. Le tableau 1.1 (récapitulatif des recommandations en vigueur) et la définition de la capacité de suivi sont en chunks.
- **Lien entre les deux versions** : les énoncés 2021 n° 3 et 23 portent une remarque renvoyant à la mise à jour 2026 (« limited genotyping », ajout de la « dual-stain cytology » parmi les tests de triage). Les textes de 2021 ne sont pas modifiés.
- **Non intégrés** : la recommandation OMS 2021 sur le test ARNm HPV et celle de 2024 sur la « dual-stain cytology » (documents séparés, seulement résumés dans le tableau 1.1 de 2026) ; algorithmes de l'annexe 4 (2021) et logigrammes 3.1-3.3 (2026).
- **Vérification** : chaque ligne retrouvée dans l'extraction pdfplumber de sa page ; cotation retrouvée ; comptes comparés au total annoncé ; témoins négatifs rejetés. 34 enregistrements VERIFIED.
- **Moteur** : lexique autoprélèvement, triage, génotypage, étendu, capacité de suivi, refaire / retester, adénocarcinome in situ, traiter, différer, « stopped » ajouté à arrêt / arrêter.
- **Évaluation** : 8 questions ajoutées ; **136/136** ; tests unitaires OK.

---

## Extension du 20/11/2026 – lot OMS n° 5 (VIH, paludisme, tuberculose : volets grossesse et allaitement)

| Document | Enregistrements (dont énoncés généraux) | Chunks | Fiches |
|---|---|---|---|
| OMS – Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring, 2021 | 62 (32) | 44 | OB-45 |
| OMS – WHO guidelines for malaria, version du 10 septembre 2026 | 11 (0) | 11 | OB-49 |
| OMS – Tuberculose, module 1 : traitement préventif, 2e éd., 2024 | 4 (3) | 3 | OB-34, OB-45 |
| OMS – Tuberculose, module 4 : traitement et soins, 2e éd., 2026 | 49 (49) | 23 | OB-34 |

- **Source** : PDF anglais d'IRIS, dossier `sources/_who_batch5/` (`urls.txt`) ; script `build_who_batch5.py`. Versions les plus récentes trouvées dans IRIS le 20/11/2026 (VIH : guideline consolidée 2021, le document clinique de référence ; paludisme : version vivante du 10/09/2026 ; tuberculose : module 1 2024, module 4 2026).
- **Périmètre (choix explicite)** : ces guidelines font 260 à 590 pages et portent surtout sur d'autres populations. Seuls sont retenus les énoncés du **récapitulatif officiel** de chaque guideline dont le texte (VIH) ou le titre, le texte ou les remarques (paludisme) mentionnent la grossesse, l'allaitement, le post-partum, le suivi prénatal, la mère ou les femmes en âge de procréer. La règle est rappelée dans chaque enregistrement. Les recommandations générales qui s'appliquent aussi aux femmes enceintes sans les nommer (par exemple le schéma antirétroviral de première ligne au dolutégravir) **ne sont pas** reprises.
- **VIH 2021** : récapitulatif (p. 16-44) lu avec pdfplumber : une cellule de tableau = un énoncé ; cotation entre parenthèses en fin d'énoncé ; énoncés sous l'intertitre « Good practice statement(s) » = bonnes pratiques ; puces « Remarks » rattachées à l'énoncé précédent. 30 énoncés : 10 forts, 8 conditionnels, 7 de bonne pratique, 3 sans cotation imprimée dans le récapitulatif (dont le test combiné VIH-syphilis en consultation prénatale), 2 à cotation composite recopiée telle quelle (dépistage VIH, syphilis et AgHBs de toutes les femmes enceintes). Cas particuliers traités : tronc de phrase suivi de puces cotées (4.4 « ART should be initiated … • Pregnant and breastfeeding women ») ; deux énoncés dans une même cellule, séparés après la cotation ; appels de note imprimés à la taille du texte (« HIVb », « HBsAga ») retirés du texte, gardés pour la vérification ; « ≥5%% » recopié tel quel ; énoncés identiques répétés dans plusieurs sections gardés une fois, les autres sections citées en remarque.
- **Paludisme 2026** : récapitulatif (p. 5-26) lu dans pdftotext ; la liste de navigation imprimée en marge, les titres courants et la liste des abréviations sont retirés. **pdfplumber ne lit pas le texte de ces pages** : la vérification indépendante utilise pypdfium2. 11 énoncés : 6 forts « pour », 2 conditionnels « pour », 1 conditionnel « contre » (dihydroartémisinine-pipéraquine en TPI chez les femmes enceintes vivant avec le VIH, nouveau en 2026), 2 bonnes pratiques. Les remarques imprimées (par exemple : SP contre-indiquée sous cotrimoxazole, IPTp-SP pas avant 13 SA ; AS+SP et artésunate-pyronaridine non recommandés au 1er trimestre) sont dans `document_remark`.
- **Tuberculose module 1 (2024)** : la recommandation 1 (traitement préventif des personnes vivant avec le VIH, « y compris les femmes enceintes », forte, certitude élevée) et la sous-section « Pregnancy » (isoniazide, rifampicine, rifapentine) en chunk.
- **Tuberculose module 4 (2026)** : aucun énoncé du tableau récapitulatif C ne nomme la grossesse ; les considérations « Pregnant and breastfeeding women » / « Pregnancy » des schémas de la tuberculose résistante (BPaL/M/C, BDLLfx/C, 9 mois avec linézolide, schémas endTB, schémas longs) et la remarque excluant les femmes enceintes ou allaitantes des schémas BPaLM/BPaL/BPaLC (prétomanide) sont en chunks (notes de bas de page retirées).
- **Vérification** : chaque ligne retrouvée dans un second extracteur de sa page (pdftotext ↔ pdfplumber, ou pypdfium2 pour le paludisme) ; cotation retrouvée sur la page (texte imprimé, appels de note compris) ; témoins négatifs rejetés pour les 4 documents. 42 enregistrements VERIFIED.
- **Moteur** : lexique antirétroviral(aux), traitement antirétroviral, débuter, commencer, tuberculose (multirésistante), mère, prophylaxie, paludisme, hépatite B.
- **Évaluation** : 10 questions ajoutées (lot initial) ; 83 tests unitaires OK. (« Dépistage du VIH, de la syphilis et de l'hépatite B chez toutes les femmes enceintes » renvoie à NICE NG201 et RCOG GTG 53, de même sens ; question non ajoutée.)
- **Restent côté OMS** : positions SAGE sur les autres vaccins (OB-05) ; recommandations OMS ARNm HPV 2021 et « dual-stain » 2024 .
- **Ajout des énoncés généraux (à la demande de l'utilisateur, 20/11/2026)** : 84 énoncés qui ne nomment pas la grossesse ont été ajoutés, chacun portant dans `document_remark` la mention « Énoncé général : la source ne nomme pas la grossesse ou l'allaitement dans cet énoncé ; son application pendant la grossesse n'est ni affirmée ni exclue par ce texte » et la règle de sélection dans `verification_method`.
  - **VIH** : énoncés des chapitres 3 (prévention : préservatifs, réduction des risques, PrEP orale et anneau vaginal à la dapivirine, PEP) et 4 (traitement antirétroviral : quand et comment débuter, schémas de 1re, 2e et 3e ligne, suivi par la charge virale, résistance), sauf ceux réservés aux nourrissons, enfants ou adolescents. Les recommandations à tronc commun et puces par population (4.4, 4.5.2, 4.6.1, 4.6.2) sont enregistrées « tronc + puce » ; seules les puces adultes (ou femmes enceintes et allaitantes, déjà dans les énoncés spécifiques) sont gardées.
  - **Tuberculose module 4** : les lignes du tableau C (lu par géométrie : identifiant, recommandation, force/certitude, statut ; chaque fragment de cellule vérifié dans pdftotext), sauf celles réservées aux enfants : 49 recommandations. Quand la guideline traite la grossesse pour le schéma concerné, l'enregistrement renvoie aux chunks correspondants (BPaL/M/C et prétomanide : non applicable ; BDLLfx/C : recommandé ; 9 mois : linézolide à la place de l'éthionamide ; schémas endTB ; schémas longs ; schéma de 4 mois rifapentine-moxifloxacine : groupes exclus, dont femmes enceintes, allaitantes et en post-partum — nouveau chunk PREG0).
  - **Tuberculose module 1** : options de traitement préventif 19, 20 et 21 ; pour 19 et 20 (rifapentine), citation de la sous-section « Pregnancy » : « precluding use of 3HP and 1HP in pregnancy until more information on the appropriate dosing and safety of these regimens becomes available ».
  - Paludisme : rien d'ajouté (le récapitulatif porte surtout sur la lutte antivectorielle et les traitements de masse ; les énoncés de traitement pertinents nomment déjà la grossesse).
- **Correctifs de lecture faits pendant cet ajout** : appel de note légèrement surélevé fusionné avec la ligne suivante (la ligne n'est plus prise pour une note de bas de page) ; sous-populations sans puce traitées comme des puces ; trait d'union suspendu conservé (« multidrug- or rifampicin-resistant »).
- **Lexique** : dolutégravir, première / deuxième ligne, sensible, tuberculose sensible, charge virale, contrôler, pulmonaire. **Évaluation** : 5 questions de plus ; **151/151** ; 83 tests unitaires OK.

---

## Extension du 21/11/2026 – sources en libre accès, lot n° 1 (fiches sans contenu clinique)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| ISUOG – Practice Guidelines (updated): performance of fetal MRI, 2023 | 5 | 9 | EC-06 (lien OB-11) |
| EULAR – Women's health, family planning, ART, pregnancy and menopause in SLE and/or APS, 2017 | 22 | 14 | OB-27 |
| WPATH – Standards of Care for the Health of Transgender and Gender Diverse People, version 8, 2022 | 149 | 27 | GY-44 |
| Clinical practice guidelines for the care of girls and women with Turner syndrome, 2024 | 141 | 53 | GY-08 |
| MUSA – Consensus on revised definitions of adenomyosis features, 2022 | 0 | 4 | GY-12 (lien EC-07) |
| SAGES – Guidelines for the use of laparoscopy during pregnancy, 2024 | 10 | 5 | OB-35 (lien OB-07) |

- **Choix des sources** : recommandations citées par le référentiel pour les 53 fiches sans contenu, recherchées par titre exact dans PubMed puis disponibles en texte intégral libre dans PMC (XML JATS d'Europe PMC, `sources/_oa_batch1/`, `ids.txt` et `urls.txt`). Script `build_oa_batch1.py`. L'ASH 2021 (maladie de von Willebrand, PMC7805326) n'est pas servi en XML par Europe PMC : non traité dans ce lot.
- **ISUOG IRM fœtale 2023** : 5 « good practice points » (paragraphes terminés par « (GOOD PRACTICE POINT) », doublons gardés une fois) et les tableaux 1 à 4 en chunks.
- **EULAR 2017 (lupus, SAPL)** : tableau 1, 22 sous-énoncés (un par élément de liste, titre du thème lu dans la cellule) ; LoE (1-3) et GoR (A-D) imprimés entre parenthèses conservés dans le texte et reportés dans deux champs quand l'énoncé n'en porte qu'un ; accord des experts (LoA) en remarque ; encadré 1 (surveillance échographique fœtale) et légende du tableau en chunks.
- **WPATH SOC-8 2022** : 149 énoncés numérotés (« 5.1- », « 16.6. »), avec leurs critères lettrés (5.1.a …) rattachés à l'énoncé parent ; les énoncés SOC-8 ne sont pas gradés : seule la formulation (« We recommend » / « We suggest ») est indiquée. Énoncés imprimés deux fois : formulations identiques.
- **Turner 2024** : 141 énoncés « R x.y » des encadrés, comparés au « Summary of recommendations » (140 énoncés ; 109 identiques, les autres formulations citées en remarque). Force selon la convention imprimée par le document (« recommend » = forte, « suggest » = faible ; 3 énoncés mixtes, 5 sans l'un ou l'autre) ; qualité des preuves ⨁/○ telle qu'imprimée ; le document précise que seules les recommandations sur les choix thérapeutiques ont été gradées.
- **MUSA 2022** : définitions consensuelles (procédure Delphi) des tableaux 2 et 3 en chunks (pas de recommandation gradée).
- **SAGES 2024** : les 10 recommandations annoncées dans le résumé (énoncés imprimés directement sous chaque question clé, avant la justification ; tronc « The panel suggests that: » rattaché aux trois énoncés de la question 5) ; 8 conditionnelles, 2 « expert opinion due to low quality of evidence ».
- **Vérification** : texte structuré de l'éditeur ; chaque énoncé retrouvé dans un aplatissement indépendant de l'article ; comptes comparés aux totaux annoncés (SAGES 10, EULAR 12 thèmes, Turner encadrés / résumé) ; témoins négatifs rejetés. 327 enregistrements VERIFIED. Le PDF PMC n'est pas téléchargé (page à défi « proof-of-work », non contournée).
- **Licences** : CC BY (SAGES), CC BY-NC (ISUOG, Turner, EULAR), CC BY-NC-ND (WPATH, MUSA) ; usage commercial sous licence détenue par le projet.
- **Moteur** : lexique lupus, hydroxychloroquine, appendicite, appendicectomie, cholécystite, cholécystectomie, cœlioscopie / cœlioscopique, IRM, transgenre(s), hormone de croissance, contraception hormonale combinée, adénomyose, lithiase biliaire, Turner. **Évaluation** : 8 questions ajoutées ; **159/159** ; 83 tests unitaires OK.
- **Suite prévue (sources en libre accès hors PMC)** : ISUOG (1er et 3e trimestres, Doppler, cœur, système nerveux central, échographie du 2e trimestre), ESGO (sarcomes utérins 2024, cancers gynécologiques pendant la grossesse 2025), EASL 2023 (foie et grossesse), ERC 2025 (réanimation du nouveau-né), Endocrine Society (prolactine, hirsutisme, hyperplasie congénitale des surrénales, aménorrhée hypothalamique, ostéoporose, phéochromocytome), HAS (CMV 2025), ASH (von Willebrand).

---

## Extension du 21/11/2026 – sources en libre accès, lot n° 2 (PDF de sociétés et de dépôts universitaires)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| HAS – Évaluation de la pertinence d'un dépistage systématique du CMV au cours de la grossesse, juin 2025 | 22 | 6 | OB-40 |
| ISUOG – Practice Guidelines (updated): performance of 11-14-week ultrasound scan, 2023 | 10 | 5 | EC-01 (lien OB-08) |
| ESGO/EURACAN/GCIG – Guidelines for the management of patients with uterine sarcomas, 2024 | 126 | 47 | ON-05 |

- **Sources** : `sources/_oa_batch2/` (`urls.txt`) ; script `build_oa_batch2.py`.
  - HAS : PDF du site has-sante.fr.
  - ISUOG : PDF diffusé par l'ISUOG sur isuog.org. C'est un exemplaire Wiley portant un filigrane de téléchargement (« Downloaded from … by Test … ») ; ce filigrane est exclu du texte.
  - ESGO : version publiée déposée dans le dépôt de l'université de Leiden (CC BY-NC).
- **Tentatives sans résultat** :
  - EASL 2023 (foie et grossesse) : le site de l'EASL présente un certificat TLS expiré, que je n'ai pas contourné. La copie trouvée au dépôt de l'université de Pretoria est en réalité la guideline FIGO 2025 sur le foie et la grossesse, non citée par le référentiel : écartée.
  - ERC 2025 (réanimation du nouveau-né) : pas de PDF sur cprguidelines.eu.
  - ESGO/INCIP 2025 (cancers gynécologiques pendant la grossesse) : PDF éditeur en accès restreint dans les dépôts trouvés.
- **HAS CMV 2025** : 22 recommandations de la conclusion (p. 101-103), chacune sous son intertitre imprimé : recommandation, domaines de la réévaluation, modalités de mise en œuvre, accompagnement, études préconisées, seuils de performance des tests d'avidité. Chacune est comparée à la synthèse (p. 10-11) ; les écarts de formulation sont signalés en remarque. Ces recommandations ne sont pas gradées.
- **ISUOG 11-14 SA 2023** : les 10 « good practice points ». Le paragraphe est délimité par la géométrie pdfplumber : première ligne en retrait, ou ligne suivant un intertitre en gras ou en italique, en ignorant les « + » imprimés en police symbole. Le texte vient de pdftotext.
- **ESGO sarcomes utérins 2024** : 126 recommandations (« ► ») lues colonne par colonne, avec les sous-éléments « – » rattachés ; encadrés « Recommendations » et « GENERAL RECOMMENDATIONS ».
  - Tableaux intercalés dans une liste : sautés. Figures : seule la légende est sautée.
  - Espaces dus aux traits d'union conditionnels : tranchés sur pdftotext. Coupures de fin de ligne : tranchées par la forme imprimée ailleurs dans l'article.
  - Niveau de preuve (I-V) et grade (A-E) dans deux champs quand l'énoncé n'en porte qu'un.
  - Contrôle exhaustif : les 148 mentions « (niveau, grade) » du PDF se retrouvent exactement dans les énoncés.
- **Vérification** : chaque ligne ou fragment est retrouvé dans l'extraction indépendante de sa page ; témoins négatifs rejetés. 158 enregistrements VERIFIED.
- **Moteur** : lexique morcellement, myome, sarcome(s), léiomyosarcome, stroma endométrial, chorionicité, CMV, valaciclovir.
- **Évaluation** : 8 questions ajoutées ; **167/167** ; 83 tests unitaires OK. La question « épisiotomie systématique » cite maintenant d'abord l'OMS et NICE, de même sens que le CNGOF ; les identifiants attendus ont été élargis à ces deux énoncés (WHO-INTRAPARTUM-2018-39, NICE-NG235-2026-1.9.16).
- **Restent en libre accès à traiter** : autres guidelines ISUOG (Doppler, cœur, système nerveux central, 2e et 3e trimestres) ; Endocrine Society (prolactine, hirsutisme, hyperplasie congénitale des surrénales, aménorrhée hypothalamique, ostéoporose, phéochromocytome) ; ASH von Willebrand 2021 ; EASL 2023 ; ERC 2025 ; ESGO/INCIP 2025.

---

## Extension du 21/11/2026 – sources en libre accès, lot n° 3 (ISUOG ×5, ASH von Willebrand 2021)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| ISUOG – Practice Guidelines (updated): fetal cardiac screening, 2023 | 9 | 2 | EC-05 (lien OB-11) |
| ISUOG – Practice Guidelines (updated): sonographic examination of the fetal CNS, part 1 (screening), 2020 | 11 | 1 | EC-06 (lien OB-11) |
| ISUOG – Practice Guidelines (updated): fetal CNS, part 2 (targeted neurosonography), 2021 | 9 | 2 | EC-06 (lien OB-11) |
| ISUOG – Practice Guidelines: performance of third-trimester obstetric ultrasound scan, 2024 | 18 | 2 | EC-03 (liens OB-52, OB-53) |
| ISUOG – Practice Guidelines (updated): use of Doppler velocimetry in obstetrics, 2021 | 16 | 7 | EC-04 |
| ASH/ISTH/NHF/WFH – Guidelines on the management of von Willebrand disease, 2021 | 12 | 8 | OB-30 |

- **Sources** : `sources/_oa_batch3/` (`urls.txt`).
  - ISUOG : PDF diffusés par l'ISUOG (exemplaires Wiley ; filigrane de téléchargement exclu). Script `build_oa_batch3.py`.
  - ASH : version publiée (Blood Adv 2021;5(1):301-325) déposée dans le dépôt UCL Discovery ; Europe PMC ne sert pas le XML de cet article. Script `build_ash_vwd_2021.py`.
- **ISUOG (63 énoncés)** : chaque énoncé se termine par « (GOOD PRACTICE POINT) » ou « (GRADE OF RECOMMENDATION: A-D) ». Tous les marqueurs du texte sont retrouvés dans les enregistrements (9 + 11 + 9 + 18 + 16).
  - Le début de chaque paragraphe est lu par la géométrie pdfplumber : puces, y compris le « • » imprimé en police symbole sur sa propre ligne ; premières lignes en retrait ; intertitres en gras ou en italique.
  - En-têtes et pieds de page ignorés. Tableaux imprimés au milieu d'une phrase retirés, jusqu'à la ligne où la phrase reprend.
  - La coquille imprimée « RECOMENDATION » est signalée en remarque.
  - Correctif du 21/11/2026 : deux énoncés commençaient mal. CNS partie 1, R11 : le tableau 2 coupait la phrase. Doppler, R12 : une puce courte était prise pour un intertitre. Les deux sont corrigés ; les 61 autres énoncés sont inchangés (comparaison avant/après).
- **ASH von Willebrand 2021** : les 12 recommandations (1, 2a, 2b, 3, 4a, 4b, 5a, 5b, 6a, 6b, 7, 8), toutes conditionnelles.
  - Champs séparés : force (« conditional recommendation ») et certitude des preuves (⊕/◯ tels qu'imprimés).
  - Remarques et « good practice statements » en remarque de document. Intitulé du thème repris du résumé des recommandations.
  - Chaque énoncé est comparé au résumé (p. 2-5) ; une seule formulation diffère (6a), et c'est signalé.
  - Coquilles imprimées conservées et signalées : « heavy menstrual sleeding » ; parenthèse en trop dans la recommandation 8.
  - **Police symbole** : la couche texte du PDF code faux les signes de comparaison, quel que soit l'extracteur.
    - AdvPS586B : « < » lu « , » ; « > » lu « . » ; « = » lu « 5 » ; « − » lu « 2 ».
    - AdvPS3D56D5 : « ≥ » lu « $ ».
    - Correspondance lue sur le rendu des pages 2, 3 et 9.
    - Seuls les caractères réellement composés dans ces polices sont remplacés, repérés un par un par pdfplumber (14 remplacements dans les enregistrements).
    - Contrôle : plus aucun motif « ,0.x », « $0.x » ou « n5x » dans le texte.
- **Vérification** : chaque ligne est retrouvée dans l'extraction pdfplumber de sa page. Comptes conformes aux totaux annoncés (ASH : 12). Témoins négatifs rejetés (ASH : premier nombre +7, sinon mots inversés). 75 enregistrements VERIFIED.
- **Fiches** : la fiche OB-53 (macrosomie, hydramnios, oligoamnios) cite la guideline ISUOG du 3e trimestre ; le lien a été ajouté. Le décompte des fiches couvertes compte désormais aussi les liens déclarés par les documents sources : MUSA 2022, cité pour EC-07, n'a que des chunks.
- **Moteur** : lexique enrichi (willebrand, acide tranexamique, desmopressine, doppler, artère, cérébrale moyenne, ombilical, troisième trimestre, praevia, vasa praevia, oligoamnios, index amniotique, plus grande citerne, cardiaque, cœur, neurosonographie, atrium, atriale, largeur, mesurer, endroit, réaliser…).
- **Correctif FIGO Cancer Reports 2025** : dans 49 chunks, une ponctuation (« . », « ; » ou « : ») était remplacée par un caractère de contrôle (U+0001). Cause : une référence arrière (barre oblique inverse suivie de 1) altérée dans `build_figo_cancer_reports.py` le 19/11/2026. Ligne corrigée et chunks régénérés. Contrôle : seule cette ponctuation change ; plus aucun caractère de contrôle dans la base.
- **Évaluation** : 13 questions ajoutées ; **180/180** ; 83 tests unitaires OK.
  - Deux questions ont été reformulées, car la recherche est lexicale : « à quel terme » pour le cœur fœtal, et la largeur de l'atrium. Les énoncés attendus ne contiennent ni « fetal » ni « ventricle ».
- **Restent en libre accès, non trouvés ou non accessibles** (ajoutés à `a_deposer/A_DEPOSER.md`) :
  - Endocrine Society : hyperprolactinémie 2011, hirsutisme 2018, hyperplasie congénitale des surrénales 2018, aménorrhée hypothalamique fonctionnelle 2017, ostéoporose 2019, phéochromocytome 2014 ;
  - EASL 2023 ; ERC 2025 ; ESGO/INCIP 2025 ;
  - ISUOG placenta accreta spectrum.

---

## Extension du 21/11/2026 – sources en libre accès, lot n° 4 (XML Europe PMC)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| ESCEO/IOF – European guidance for the diagnosis and management of osteoporosis in postmenopausal women, 2019 | 25 | 7 | GY-34 |
| Manchester International Consensus Group – gynecological cancers in Lynch syndrome, 2019 | 33 | 6 | ON-10 |
| ESHG – Responsible implementation of expanded carrier screening, 2016 | 12 | 12 | OB-10 |
| CDC – Sexually Transmitted Infections Treatment Guidelines, 2021 | 44 | 247 | OB-43, OB-44, GY-20, GY-21, GY-22 |

- **Sources** : `sources/_oa_batch4/` (`urls.txt`, `ids.txt`) ; script `build_oa_batch4.py`.
- **ESCEO/IOF 2019** : 25 énoncés de la liste « Summary of main recommendations », un par élément numéroté, sous l'intertitre imprimé. Non gradés : force et niveau de preuve à null.
- **Manchester 2019 (syndrome de Lynch)** : 33 énoncés des encadrés 1 à 4.
  - La phrase d'introduction terminée par « where » est rattachée à chaque puce qui suit, et c'est signalé en remarque.
  - Force : formulation imprimée (« strongly recommends », « recommends », « does not recommend » : niveaux du tableau 2).
  - Niveau de preuve : « (grade A-C) », selon le tableau 1 « Grading of evidence ».
  - Note « a » des encadrés en remarque ; appel de note retiré du texte. La phrase finale de l'encadré 2, qui n'est pas une recommandation, est typée « note de l'encadré ».
- **ESHG 2016** : les 12 recommandations de la conclusion, sous leur intertitre imprimé (non gradées).
- **CDC IST 2021** : chapitres cités par les fiches : herpès génital (OB-43) ; syphilis (OB-44) ; cervicite et pertes vaginales — vaginose, trichomonase, candidose (GY-20) ; infection génitale haute (GY-21) ; Chlamydia, gonocoque, M. genitalium et dépistage pendant la grossesse (GY-22).
  - 44 schémas thérapeutiques (« Recommended / Alternative Regimen(s) ») : une liste contenant plusieurs schémas est découpée à chaque intitulé. Les notes « * / † » imprimées sous le schéma vont en remarque. Aucune cotation n'est imprimée avec les schémas.
  - Les paragraphes des mêmes chapitres sont en chunks, une sous-section par chunk, coupée sous ~2 500 caractères. Chaque chunk reproduit les schémas de sa sous-section, pour être autonome.
  - Tableaux non ingérés. Licence : domaine public (MMWR).
- **Vérification** : chaque énoncé est retrouvé dans un aplatissement indépendant de l'article ; témoins négatifs rejetés. 114 enregistrements VERIFIED.
- **Non obtenus** :
  - Endocrine Society, hyperplasie congénitale des surrénales 2018 (PMC6456929), et AAN/AES/SMFM, antiépileptiques et grossesse 2024 (PMC11175651) : présents dans PMC mais hors du sous-ensemble en libre accès. Le XML n'est servi ni par Europe PMC ni par l'OAI, et le PDF PMC est derrière une page à défi, non contournée. Statut INACCESSIBLE.
  - RCOG GTG 61 (drépanocytose), 66 (thalassémie) et 30 (herpès) : archivées par le RCOG, qui renvoie vers la BSH (2021 et 2024, site Wiley) et vers la guideline RCOG/BASHH. Statut NOT_FOUND, avec le document de remplacement indiqué.
- **Moteur** :
  - Correctif dans `clinical.py` : quand la force de recommandation est vide, la mention « non précisée par la source » était insérée hors gabarit, et le contrôle d'ancrage bloquait la réponse. Elle a maintenant son propre gabarit fixe (`rec_grade_none`).
  - Lexique : herpès, suppressif, primo-infection, gonococcie, vaginose, trichomonase, candidose, dénosumab, porteurs, dépistage élargi, intramusculaire… ; « systématique » couvre aussi « universal ».
  - « arrêt » et « relais » ont été retirés : ils faisaient régresser la question sur l'arrêt du dépistage du col.
- **Évaluation** : 12 questions ajoutées ; **192/192** ; 83 tests unitaires OK.
  - Identifiants attendus élargis dans 5 cas, quand la réponse citée est juste :
    - pour l'herpès en fin de grossesse, la primo-infection herpétique et Chlamydia pendant la grossesse, le chunk narratif CDC qui contient le schéma ;
    - pour l'infection génitale haute, le CNGOF-SPILF 2018 (S023) ;
    - pour l'âge de l'annexectomie prophylactique dans le syndrome de Lynch, l'ESGO-ESTRO-ESP 2025 (R009 : avant 40 ans, contre 35-40 ans pour le consensus de Manchester).

---

## Extension du 21/11/2026 – sources françaises et RCOG en accès libre, lot n° 1

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| HAS – Arrêt de la consommation de tabac : du dépistage individuel au maintien de l'abstinence en premier recours, 2014 | 120 | 63 | OB-06 |
| SFAR-SPILF – RFE Antibioprophylaxie en chirurgie et médecine interventionnelle, 2024 (V3.0 du 04/05/2026) | 11 | 15 | GY-43 |
| RCOG – Termination of Pregnancy for Fetal Abnormality in England, Scotland and Wales, 2010 | 13 | 3 | OB-13 |

- **Sources** : `sources/_fr_batch1/` (`urls.txt`) ; script `build_fr_batch1.py`.
  - HAS : PDF du site has-sante.fr. La recommandation est toujours en ligne : validée le 15/10/2014, actualisation annoncée par une note de cadrage de 2023.
  - SFAR : RFE SFAR-SPILF 2024, téléchargée depuis la page de la SFAR (version 3.0 du 04/05/2026, adulte et pédiatrique). Elle remplace l'actualisation de 2017 citée par le référentiel ; c'est indiqué dans `source_documents.jsonl`.
  - RCOG : rapport de 2010, PDF de rcog.org. Il n'est pas archivé ; le RCOG prépare une nouvelle version.
- **HAS tabac 2014** : 120 recommandations. Chacune est une ligne de tableau.
  - Grade lu deux fois : couleur de la cellule (A vert, B jaune, C rose, AE bleu) et lettre imprimée. Aucun désaccord : 29 A, 19 B, 3 C, 69 AE.
  - Une cellule sans lettre en haut de page continue la ligne de la page précédente.
  - Question clinique : intertitres numérotés (trois niveaux), plus la ligne en gras qui précède le tableau (« Pour les femmes enceintes », « Au stade de l'intention »…).
  - Une phrase d'introduction imprimée au-dessus des lignes (« Pour ajuster le dosage, il est recommandé : ») est rattachée aux lignes qui commencent par une minuscule, et c'est signalé en remarque.
  - Appels de note en exposant retirés.
  - Puces Wingdings 2 → « • ». Une flèche Wingdings (U+F0E0) → « → », lue sur le rendu de la page 33.
- **SFAR-SPILF 2024** : les 11 recommandations générales du champ 1 (R1.1 à R1.7.3 ; 11 annoncées, 11 lues).
  - GRADE 1 (forte) ou GRADE 2 (optionnelle) selon la convention imprimée, ou avis d'experts. L'accord (« accord FORT ») est en remarque ; le numéro imprimé « R.1.3.2 » est signalé.
  - Le tableau adulte de chirurgie gynécologique, PMA, obstétrique et radiologie interventionnelle (partie 6, p. 64-71) est versé en 10 chunks, page par page, dans sa mise en colonnes. Les cellules sont fusionnées et ni pdfplumber ni pdftotext ne permettent d'associer chaque dose à sa molécule de façon vérifiée : statut **PARTIALLY_VERIFIED**, avec un avertissement dans le chunk.
- **RCOG 2010 (IMG pour anomalie fœtale)** : les 13 recommandations du résumé (non gradées), comparées aux puces « RECOMMENDATIONS » des chapitres. 6 sont reprises mot pour mot ; pour les 7 autres, la remarque signale une formulation différente ou absente.
- **Vérification** : chaque ligne est retrouvée dans une extraction indépendante de sa page (pdftotext pour HAS, pdfplumber pour SFAR et RCOG). Les appels de note collés à un mot dans pdftotext (« scale4 ») sont tolérés. Témoins négatifs rejetés. 144 enregistrements VERIFIED.
- **Non obtenu** : HAS toxoplasmose/rubéole 2009 (OB-41). Les PDF de la synthèse et de l'argumentaire redirigent vers la page de connexion du portail professionnel HAS ; accès non contourné. Statut INACCESSIBLE, à déposer.
- **Moteur** : lexique IMG, fœticide, anomalie fœtale, naissance vivante, substituts nicotiniques (→ TNS), fumer (→ tabac) ; « allaitement » couvre aussi « allaitent » et « chirurgie » couvre aussi « chirurgicale ».
- **Évaluation** : 11 questions ajoutées ; **203/203** ; 83 tests unitaires OK.

---

## Extension du 21/11/2026 – lot n° 5 (infections urinaires ; lien OB-17)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| SPILF – Recommandations pour la prise en charge des infections urinaires communautaires de l'adulte, 2018 | 50 | 22 | GY-39, OB-31 |
| EAU – Guidelines on Urological Infections, limited update March 2026 | 55 | 12 | GY-39, OB-31 |

- **Sources** : `sources/_oa_batch5/` (`urls.txt`) ; script `build_oa_batch5.py`.
  - SPILF 2018 : article de Médecine et maladies infectieuses, PDF diffusé par l'AFU (urofrance.org).
  - EAU : PDF du site de l'EAU, mise à jour limitée de mars 2026 (édition en vigueur).
- **SPILF 2018** : version française seulement (sections 2.1 à 2.7). La section 2.8, infections urinaires masculines, est écartée.
  - Page en deux colonnes lue par la géométrie pdfplumber. Les encadrés « Messages clés » (quatre filets) donnent 10 chunks.
  - Tableaux (de « Tableau n » à la dernière règle), lignes en petit corps (notes, légendes) et figures sont écartés du texte courant. Les algorithmes de traitement (Fig. 1 à 9) sont des images : **non transcrits**.
  - Enregistrements : les 50 phrases qui portent une cotation imprimée, « (I-A) » … « (IV-C) » ou « (accord professionnel) ». Les 62 cotations du texte se retrouvent toutes dans les enregistrements.
  - Niveau de preuve (I à IV) et grade (A à C) dans deux champs séparés, comme imprimés (méthode HAS annoncée par l'article). Une phrase qui porte plusieurs cotations les garde toutes, et c'est signalé en remarque.
  - Section 2.7 (infections urinaires gravidiques) → OB-31 ; le reste → GY-39.
  - Le β de la police MathematicalPi-One était lu « (cid:2) » : corrigé d'après le rendu de la page 25. Les comparateurs ≥, ≤ et ≈ (police MTSY) ont été contrôlés sur rendu.
  - Exposants des ordinaux (« 1re », « 2e ») recollés. Tirets de fin de ligne tranchés par fréquence, sauf après un préfixe usuel.
- **EAU 2026** : tableaux « Recommendations | Strength rating » des chapitres 3.3 à 3.10 : bactériurie asymptomatique, cystite de la femme, cystites récidivantes, pyélonéphrite, IU systémiques, IU sur sonde, urosepsis, urétrites.
  - Prostatite, épididymite, gangrène de Fournier, HPV chez l'homme, herpès, tuberculose et IU fongiques sont écartés.
  - 55 lignes ; contrôle de comptage indépendant sur le texte -layout : 55 cotations dans 11 tableaux. 43 « Strong », 12 « Weak ».
  - Le tableau ne donne que la force ; le niveau de preuve des « summaries of evidence » n'est pas recopié. Une note « * » est rattachée à sa ligne.
  - Une ligne qui mentionne la grossesse, et le chapitre bactériurie asymptomatique, → OB-31.
- **Vérification** : chaque ligne est retrouvée dans une extraction indépendante de sa page ; témoins négatifs rejetés. 105 enregistrements VERIFIED.
- **OB-17** (môle hydatiforme) : la fiche renvoie à ON-09 (« Fiche détaillée : voir ON-09 ») ; ajoutée aux fiches liées des documents FIGO GTD 2025 et stadification 2026. Les chunks sont inchangés (comparaison avant/après).
- **Non obtenus** (INACCESSIBLE, à déposer) :
  - ESGO/ESTRO/ESP col 2023 (ON-13, ON-03) : PMC10176411 sans XML servi, PDF PMC à défi ;
  - Pituitary Society prolactinome 2023 (GY-04) : Nature Reviews Endocrinology, sous abonnement.
- **Moteur** : lexique cystite, pyélonéphrite, bactériurie asymptomatique, ECBU, bandelette urinaire (distincte de « bandelette » = bandelette sous-urétrale), canneberge, gravidique, infection urinaire, « 1re intention ».
- **Évaluation** : 8 questions ajoutées ; **211/211** ; 83 tests unitaires OK. Une question a été reformulée (« Colonisation urinaire gravidique : dépistage par bandelette ou par ECBU ? ») parce que la phrase cotée ne répète pas « femme enceinte ».

---

## Extension du 21/11/2026 – libre accès, lot n° 6 (lichen scléreux, hystéroscopie)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| Evidence- and consensus-based guideline on lichen sclerosus (Kirtschig et al., J Dtsch Dermatol Ges 2026) | 79 | 16 | GY-24 |
| BSGE/ESGE guideline on management of fluid distension media in operative hysteroscopy, 2016 | 35 | 17 | GY-15 |

- **Sources** : XML JATS d'Europe PMC (CC BY), `sources/_oa_batch6/` ; script `build_oa_batch6.py`.
- **Lichen scléreux 2026** : 79 recommandations, une par ligne des tableaux de recommandations.
  - C'est la version actualisée (2026, même premier auteur) de la guideline européenne EDF de 2015 citée par le référentiel. La guideline EDF 2015/2017 et celle de la BAD 2018 ne sont pas en accès libre.
  - Force = symbole imprimé (↑↑, ↑, ⇔, ↓, ↓↓), dont le sens et la formulation sont lus dans le tableau 1 imprimé : 18 ↑↑, 16 ↑, 21 ⇔, 4 ↓, 20 ↓↓. Le contrôle par comptage donne 79 cellules de force pour 79 enregistrements.
  - La base imprimée (« consensus-based », « evidence- and consensus-based ») va dans le champ du niveau de preuve, telle quelle. Le pourcentage de consensus va en remarque ; la cellule de consensus imprimée une fois pour un bloc de lignes s'applique au bloc, et c'est signalé.
  - Notes « * » des tableaux en remarque. Un élément de liste qui continue la ligne précédente est signalé.
  - Le texte distingue femmes, filles, hommes et garçons : énoncés gardés tels quels.
- **BSGE/ESGE hystéroscopie 2016** : 35 énoncés des encadrés de recommandations, grade entre crochets tel qu'imprimé (convention SIGN de l'article) : 1 A, 4 B, 3 C, 10 D, 17 GPP. Les 35 grades du texte se retrouvent dans les enregistrements.
- **Vérification** : texte structuré de l'éditeur ; chaque énoncé est retrouvé dans un aplatissement indépendant de l'article ; témoins négatifs rejetés. 114 enregistrements VERIFIED.
- **Recherches sans résultat exploitable** :
  - ILCOR réanimation néonatale 2025 (OB-81) : Circulation/Resuscitation, pas encore dans PMC.
  - ISSVD vulvodynie 2015 (GY-18), ESGO-SIOPE tumeurs non épithéliales de l'ovaire 2020 (ON-07), ABM mastite 2022 (ON-12), BAD lichen scléreux 2018 : hors PMC.
- **Moteur** : lexique lichen scléreux, pommade, crème, dermocorticoïde(s), hystéroscopie opératoire, déficit liquidien, surcharge.
- **Évaluation** : 5 questions ajoutées ; **216/216** ; 83 tests unitaires OK. Une question a été reformulée en « Lichen scléreux génital chez la femme : quel traitement ? », car le texte source dit « genital LS in women », pas « vulvaire ».

---

## Extension du 21/11/2026 – sources françaises, lot n° 2 (fiches HAS obésité de la femme et stérilisation)

| Document | Enregistrements | Chunks | Fiches |
|---|---|---|---|
| HAS – Surpoids et obésité chez la femme : dépistage et accompagnement (fiche, 2025) | 86 | 51 | OB-36 |
| HAS – Stérilisation à visée contraceptive chez l'homme et chez la femme (fiche mémo 2013, mise à jour 2019) | 28 | 9 | GY-28 |

- **Sources** : PDF has-sante.fr, `sources/_fr_batch2/` ; script `build_fr_batch2.py`.
  - Obésité : fiche validée le 20/02/2025, qui correspond au document cité par le référentiel (surpoids et obésité chez la femme : grossesse, chirurgie bariatrique). Le rapport d'élaboration (même page HAS) n'est pas ingéré.
  - Stérilisation : fiche mémo validée en 2013, mise à jour en juillet 2019.
- **Lecture** : géométrie pdfplumber.
  - Intertitres numérotés en 14 pt, y compris sur deux lignes ; sous-titres en gras.
  - Puces de 1er niveau « ➔ » (Wingdings U+F0E8) avec leurs puces de 2e niveau « • » (U+F0B7) rattachées. Glyphes lus sur le rendu des pages 1 et 11.
  - Paragraphes coupés sur l'écart vertical. Une liste « ‒ » qui suit une phrase terminée par « : » lui est rattachée.
  - Notes de bas de page et pieds de page (moins de 9 pt) écartés ; appels de note retirés. Exposants « 1re » recollés ; « kg/m2 » rendu « kg/m² ».
  - Couverture, préambule, paragraphes d'introduction de section et listes de liens (« Ressources Internet », « Pour en savoir plus ») : chunks de contexte ou écartés, jamais en recommandations. Annexes de la fiche obésité (à partir de la p. 11, tableaux) : non ingérées.
- **Contenu** :
  - Obésité : 86 énoncés dans les 10 sections, dont grossesse, période postnatale, grossesse après chirurgie bariatrique et ménopause.
  - Stérilisation : 28 énoncés (consultations, délai de réflexion de 4 mois, vasectomie, méthodes chez la femme).
  - Fiches mémo HAS non gradées : force et niveau de preuve à null.
- **Vérification** : chaque ligne est retrouvée dans le texte pdftotext de sa page. Les appels de note collés sont tolérés, sauf le « 2 » de « kg/m2 ». Témoins négatifs rejetés. 114 enregistrements VERIFIED.
- **Écartés après examen** :
  - La synthèse TIF parue dans HemaSphere en 2025 n'est qu'une présentation de la 5e édition. Le livre TIF (4e édition, NCBI Bookshelf / site TIF) n'est pas ingéré dans ce lot.
  - ACR Appropriateness Criteria, douleur pelvienne aiguë 2023 : publié dans J Am Coll Radiol (Elsevier), non récupéré.
- **Moteur** : lexique chirurgie bariatrique, stérilisation, vasectomie, délai de réflexion, perdre du poids.
- **Évaluation** : 5 questions ajoutées ; **221/221** ; 83 tests unitaires OK.

---

## Extension du 21/11/2026 – sources françaises, lot n° 3 (ANSM valproate) et sources bloquées

| Document | Enregistrements | Chunks | Fiche |
|---|---|---|---|
| ANSM – Guide « Valproate et dérivés » destiné aux professionnels de santé, version 8 (novembre 2025) | 0 | 21 | OB-33 |

- **Source** : PDF ansm.sante.fr (mis en ligne le 17/12/2025), `sources/_fr_batch3/` ; script `build_fr_batch3.py`.
- **Forme** : document réglementaire de réduction des risques (programme de prévention des grossesses), fait d'encadrés par professionnel et d'un schéma de décision. Il n'est pas découpé en recommandations, ce qui demanderait d'interpréter la mise en page.
  - Les pages 3 à 23 (filles, adolescentes et femmes susceptibles de procréer ; risques pendant la grossesse) sont versées en un chunk par page, texte de pdftotext -raw dans l'ordre du document.
  - Pages écartées : volet adolescents/hommes (p. 24-26), sommaire, bon de commande, références, pages de notes.
- **Vérification** : chaque mot de chaque ligne est retrouvé parmi les mots que pdfplumber lit sur la page ; témoin négatif rejeté.
  - 6 pages simples VERIFIED. Les 15 pages à encadrés ou à schéma sont **PARTIALLY_VERIFIED** : les mots sont vérifiés, pas l'ordre de lecture entre encadrés et flèches. Un avertissement figure dans le chunk.
- **Sources bloquées** (INACCESSIBLE, à déposer) :
  - TIF thalassémie 4e édition : formulaire de téléchargement protégé par reCAPTCHA ; NCBI Bookshelf derrière une page reCAPTCHA. Non contournés.
  - ACR Appropriateness Criteria (douleur pelvienne aiguë 2023, douleur mammaire) : acceptation de conditions d'utilisation demandée sur acsearch.acr.org, non acceptée sans votre accord.
- **Moteur** : lexique « dépakine ».
- **Évaluation** : 2 questions ajoutées ; **223/223** ; 83 tests unitaires OK.

---

## Extension du 21/11/2026 – ACR Appropriateness Criteria (douleur pelvienne aiguë, douleur mammaire)

| Document | Enregistrements | Chunks | Fiche |
|---|---|---|---|
| ACR – Acute Pelvic Pain in the Reproductive Age Group (narratif : mise à jour 2023, JACR 2024) | 48 | 4 | GY-42 |
| ACR – Breast Pain (narratif : JACR 2018) | 24 | 4 | ON-12 |

- **Source** : tableaux « Ratings & Appendix » d'acsearch.acr.org, enregistrés en HTML (`sources/_acr_batch/`) ; script `build_acr_batch.py`. Avec votre accord du 21/11/2026, j'aurais accepté les conditions d'utilisation de l'ACR, mais les tableaux se sont affichés sans en demander. Les narratifs (JACR, Elsevier) ne sont pas ingérés.
- **Contenu** : un enregistrement par examen et par variante clinique (4 variantes chacune).
  - Force : catégorie d'adéquation, cotation et médiane du panel (échelle 1-9).
  - Qualité des preuves (SOE : Strong, Moderate, Limited, Expert Consensus) : champ séparé.
  - Dose relative (RRL) et votes du panel (1 à 9) en remarque.
  - Un chunk-tableau par variante, sans couper de ligne.
- **Vérification** : chaque cellule est retrouvée dans un aplatissement indépendant de la page ; 9 votes par ligne ; comptes de lignes égaux ; témoin négatif rejeté. 72 enregistrements VERIFIED.
- **Moteur** : lexique douleur pelvienne, bêta-hCG, mastodynie, douleur mammaire, imagerie (mammaire).
- **Évaluation** : 2 questions ajoutées ; **225/225** ; 83 tests unitaires OK.

---

## Validation clinique du 22/11/2026

- Le relecteur clinique (gynécologue-obstétricien responsable du projet) a donné sa validation clinique de la base, dans l'état du 22/11/2026 : 128 documents sources.
- Elle est consignée dans `clinical_review.json` : décision datée et entrée « validations ». La mention « licence détenue par le projet » est étendue aux 128 documents.
- Conformément à la règle du projet, les statuts d'extraction ne changent pas : la validation clinique est un attribut distinct.
- Éléments encore PARTIALLY_VERIFIED :
  - 71 recommandations : 66 chemins des arbres du CFE cytologie anormale (structure déjà validée le 19/11), 4 ESGO-ESTRO-ESP 2025, 1 IMS 2025 ;
  - 49 chunks, dont 10 du tableau d'antibioprophylaxie SFAR et 15 pages à encadrés du guide ANSM valproate.
- Relecture sur le PDF, confirmée le 22/11/2026, des 10 chunks du tableau SFAR et des 15 pages ANSM : décision « structure validée par le relecteur clinique » dans `clinical_review.json`. Le moteur l'affiche (constante `REVIEWED_PREFIXES` de `clinical.py`) ; le statut reste PARTIALLY_VERIFIED.

---

## Extension du 04/12/2026 – PDF déposés par le responsable du projet (31 fichiers)

| Document | Enregistrements | Chunks | Fiche(s) |
|---|---|---|---|
| Placenta Praevia and Placenta Accreta: Diagnosis and Management (Green-top Guideline No. 27a) (`RCOG-GTG27A-2018`) | 68 | 31 | OB-50 |
| Vasa Praevia: Diagnosis and Management (Green-top Guideline No. 27b) (`RCOG-GTG27B-2018`) | 13 | 5 | OB-50 |
| Intrahepatic Cholestasis of Pregnancy (Green-top Guideline No. 43) (`RCOG-GTG43-2022`) | 39 | 17 | OB-32, OB-39 |
| Management of Premenstrual Syndrome (Green-top Guideline No. 48) (`RCOG-GTG48-2016`) | 46 | 28 | GY-03 |
| Pheochromocytoma and Paraganglioma: An Endocrine Society Clinical Practice Guideline (`ENDO-PPGL-2014`) | 24 | 6 | OB-24 |
| Diagnosis and Treatment of Hyperprolactinemia: An Endocrine Society Clinical Practice Guideline (`ENDO-HYPERPRL-2011`) | 25 | 6 | GY-04 |
| Diagnosis and management of prolactin-secreting pituitary adenomas: a Pituitary Society international Consensus Statement (`PITUITARY-PRL-2023`) | 153 | 28 | GY-04 |
| Female Sexual Dysfunction (Practice Bulletin No. 213) (`ACOG-PB-213-2019`) | 19 | 3 | GY-30 |
| Placenta Accreta Spectrum (Obstetric Care Consensus No. 7) (`ACOG-SMFM-OCC7-2018`) | 7 | 2 | OB-50 |
| The Initial Reproductive Health Visit (Committee Opinion No. 811, résumé) (`ACOG-CO-811-2020`) | 9 | 1 | GY-09 |
| FIGO consensus guidelines on placenta accreta spectrum disorders: Prenatal diagnosis and screening (`FIGO-PAS-DIAG-2018`) | 6 | 1 | OB-50 |
| ESGO Pocket Guidelines – Management of Patients with Gynecological Cancers During Pregnancy (`ESGO-INCIP-PREG-POCKET-2025`) | 102 | 19 | ON-13 |
| ESGO Pocket Guidelines – Non-Epithelial Ovarian Cancers in Adolescents and Young Adults (`ESGO-SIOPE-AYA-POCKET`) | 108 | 19 | ON-07 |
| 2025 International Liaison Committee on Resuscitation Consensus on Science With Treatment Recommendations – Neonatal Life Support (`ILCOR-NLS-COSTR-2025`) | 73 | 38 | OB-81 |
| Guidelines for the Management of Transfusion-Dependent β-Thalassaemia (TDT), 5th edition (`TIF-TDT-2025`) | 54 | 8 | OB-10, OB-29 |

- **Dépôt** : `data/clinical_kb/a_deposer/` ; copies de travail dans `sources/_rcog_bjog_batch/`, `_endo_batch/`, `_acog_batch3/`, `_lot4_batch/` (+ pdftotext -raw / -layout).
- **RCOG (BJOG)** — `parse_rcog_bjog.py` puis `build_rcog_bjog_batch.py` :
  - GTG 27a (2018) et 48 (2016), mise en page BJOG : texte en gras + grade en marge à hauteur de la 1re ligne ; coche ✓ codée « P » (AdvTT00303875) ou Wingdings2 (cid:2), vérifiée sur le rendu ; filigrane Wiley vertical (x > 560 pt) exclu. Grades comparés page par page aux lettres isolées de pdftotext (seul écart : un « A » de texte courant recollé, p. 23 de la 27a).
  - GTG 43 (2022) : tableaux « Recommendation | Evidence quality | Strength | Rationale » ; **niveau de preuve (SIGN 1++ à 4) et force (A-D, GPP) imprimés séparément** → `evidence_level` et `recommendation_grade` ; justification gardée dans `document_remark`. Espaces parasites superposés au glyphe suivant (« co-m orbidities », « 19– 39 ») et coupures à trait d'union conditionnel traités (vérifiés sur le rendu).
  - GTG 27b : manuscrit final à lignes numérotées (« [B] », « [GPP] » en fin de paragraphe), vérifié dans pdfplumber.
  - Résumé exécutif rapproché du corps (même grade, similarité ≥ 0,80 ; paires < 0,85 listées à l'exécution).
- **Endocrine Society / Pituitary Society** — `build_endo_batch.py` : liste « Summary of recommendations » ; cotation imprimée avec trois polices : chiffre (Sabon-Bold), barre (MathematicalPi-Three cid 2 en 2014, Universal-GreekwithMathPi cid 1 en 2011), cercles OurOwn-CJS « Q » = ⊕ et « E » = ○ ; α et « > » (2014) lus sur le rendu. **Force (1/2) et qualité (⊕) séparées.** Filigrane OUP vertical (police ArialMT) exclu. Pituitary 2023 : 151 énoncés « (strong) »/« (weak) » = 151 cotations de pdftotext ; encadrés (GraphikNaturel) exclus ; indice « β2 » conservé.
- **ACOG / FIGO** — `build_acog_figo_batch3.py` : PB 213 (Level A/B/C = grade, `evidence_level` null), OCC 7 (GRADE « 1B Strong recommendation, moderate-quality evidence » : chiffre → force, lettre → qualité ; coquille « Week recommendation » recopiée), CO 811 (résumé, non gradé ; le référentiel cite un autre titre pour le n° 811 : à vérifier), FIGO PAS partie 1 (Tableau 3 : qualité et force séparées, contexte de ressources dans `population_concerned`).
- **ESGO (pocket guidelines)** — `build_esgo_pockets.py` : grossesse (grade A-E en marge, IDSA-USPHS adapté) ; adolescentes et jeunes adultes (case colorée : rouge + lettre = grade SIGN, orange = ✓, vu sur le rendu). La version de poche n'imprime pas le niveau de preuve.
- **ILCOR 2025 NLS** — `build_ilcor_nls2025.py` : blocs « Treatment Recommendation(s) (année) » ; force et certitude GRADE imprimées entre parenthèses ; constats non cotés du bloc gardés comme énoncés sans cotation ; 1 bloc « Superseded » non extrait.
- **TIF 2025 (5e éd.)** — `build_tif_2025.py` : points clés des chapitres 1 et 7 ; **Grade A-C = niveau de preuve, Class I-III = classe de recommandation** (définitions du document) ; « Class 1 » imprimé en chiffre arabe dans 2 points, recopié tel quel. Remplace l'entrée INACCESSIBLE de la 4e édition.
- **Vérification** : texte retrouvé dans un second extracteur (pdftotext ou pdfplumber selon le document), en entier ou ligne par ligne quand un saut de colonne ou de page coupe l'énoncé ; témoin négatif rejeté pour chaque contrôle (texte, chiffre, cotation, repli ligne par ligne).
- **Non intégrés** : ACOG CO 760 (avis de retrait), Endocrine Society hirsutisme (diapositives Meet-the-Professor ENDO 2018), « ENDO_2019_CAH Guideline » (diapositives de congrès), uog.20246 (article de recherche Cali 2019, pas la guideline ISUOG), INTERGROWTH (non demandé), doublons (pocket « fertility-sparing » ×3, « pregnancy » ×2, même SHA-256).
- **Reportés** : Carel 2009 (analogues de la GnRH, GY-09 déjà couverte) et 6 autres pocket guidelines ESGO (compléments de fiches couvertes).
- **Évaluation** : 16 questions ajoutées ; **253/253** ; 83 tests OK. Lexique : termes des nouveaux documents + « pourquoi » → reasons/why (la question « arrêt du traitement de FIV » régressait après l'ajout de ~700 énoncés).

---

## Extension du 05/12/2026 – second dépôt de PDF

| Document | Enregistrements | Chunks | Fiche |
|---|---|---|---|
| RCOG GTG 27a, 5e édition 2026 – Placenta Praevia and Placenta Accreta Spectrum (`RCOG-GTG27A-2026`, BJOG 2026;133:e93–e128) | 51 | 23 | OB-50 |
| RCOG GTG 27b, version publiée BJOG 2018 (`RCOG-GTG27B-2018`, remplace le manuscrit) | 14 | 6 | OB-50 |
| Réseau de Périnatalité Occitanie – Référentiel « Cardiopathie et grossesse » v1 (`RPO-CARDIO-GROSSESSE-2025`) | 0 | 21 | OB-25 |

- **GTG 27a 2026** : mise en page des tableaux « Recommendation | Evidence quality | Strength | Rationale » (comme la GTG 43) ; intitulés en
  STIXTwoText-Bold ; définitions des grades de l'annexe 1. Niveau de preuve et force en deux champs (la source imprime p. ex. « 4 » / « A »,
  vérifié sur le rendu de la p. 5).
- **GTG 27a 2018 retirée de la base active** : le moteur ne tient pas compte d'un statut « remplacée » ; ses 68 recommandations auraient
  été servies sans avertissement. Sources archivées ; `build_rcog_bjog_batch.py --only 27a` la régénère. Question d'évaluation déplacée
  vers l'édition 2026.
- **GTG 27b** : la version publiée (BJOG, mise en page « marge ») remplace le manuscrit à lignes numérotées (formulations parfois différentes) ;
  même identifiant de document.
- **RPO Cardiopathie et grossesse** : protocole régional non gradé (fondé sur l'ESC 2025), non cité par le référentiel, ajouté à la demande du
  responsable du projet ; 21 pages en chunks (`build_rpo_cardio.py`), 15 PARTIALLY_VERIFIED (tableaux mWHO, encadrés) ; pages 20-25 et 35-40
  en image non transcrites ; pages d'organisation régionale et de contacts non versées.
- **Non intégrés** : FIGO PAS « Introduction » (pas de recommandation), livre des résumés du congrès Pituitary 2023, nouvelles copies de
  documents déjà intégrés (phéochromocytome « jcem1915 », cholestase, SPM, hyperprolactinémie, Pituitary, vasa praevia ×2).
- **Évaluation** : 254/254 ; 83 tests OK.

---

## Synthèse finale et contrôle qualité global

| Document | Statut | Entrées | Chunks |
|---|---|---|---|
| ESHRE OS 2025 | VERIFIED | 124 | 24 |
| NICE NG257 2026 | VERIFIED | 180 | 64 |
| OMS Infertilité 2025 | VERIFIED | 44 | 22 |
| ESHRE IVF Labs 2026 | VERIFIED | 242 | 46 |
| CNGOF-SFD Diabète antérieur 2025 (DG : NOT_FOUND) | VERIFIED | 25 | 9 |
| ISUOG Twins 2025 | VERIFIED | 54 | 28 |
| ESC CVD & grossesse 2025 | VERIFIED (contrôle PDF éditeur 204/204) + 5 tableaux d'information | 204 | 34 |
| ATA Thyroïde 2026 | VERIFIED (contrôle PDF éditeur 96/96) + 6 encadrés | 96 | 32 |
| ESGO/ESTRO/ESP Endomètre 2025 | 114 VERIFIED + 4 PARTIALLY_VERIFIED (vérifié contre la version éditeur) ; groupes de risque structurés | 118 | 35 |
| CNGOF Cancer du col 2025 | VERIFIED | 158 | 28 |
| NICE NG23 2026 | VERIFIED (tableaux THM structurés et contrôlés) | 85 | 37 |
| IMS Ménopause 2025 | 382 VERIFIED + 1 PARTIALLY_VERIFIED | 383 | 47 |
| ISUOG 20 + 2 plans 2025 | VERIFIED | 23 | 23 |
| Comparaison IMS ↔ NG23 (chunks `divergence`) | – | – | 14 |
| Lot NICE n° 1 (12 guidelines, 19/11/2026) | VERIFIED | 1 360 | 264 |
| Lot RCOG (9 GTG, 19/11/2026) | VERIFIED | 357 | 144 |
| Lot CNGOF (10 RPC, 19/11/2026) | VERIFIED | 1 114 | 258 |
| Arbres CFE cytologie anormale 2025 (19/11/2026) | PARTIALLY_VERIFIED + validation clinique de la structure | 66 | 17 |
| Lot OMS/FIGO n° 1 (19/11/2026) | VERIFIED | 18 | 143 |
| Lot OMS n° 2 (19/11/2026) | VERIFIED | 33 | 27 |
| OMS Abortion care 2022 (20/11/2026) | VERIFIED | 49 | 44 |
| Lot ESHRE et SOPK (20/11/2026) | VERIFIED | 807 | 250 |
| ESHRE RPL complète (20/11/2026) | VERIFIED | 81 | 19 |
| Lot ESHRE n° 2 (20/11/2026) | VERIFIED | 249 | 415 |
| Lot OMS n° 3 (20/11/2026) | VERIFIED | 282 | 193 |
| Lot OMS n° 4 (20/11/2026) | VERIFIED | 26 | 54 |
| OMS col 2021 + 2026 (20/11/2026) | VERIFIED | 34 | 12 |
| Lot OMS n° 5 VIH/paludisme/tuberculose (20/11/2026) | VERIFIED | 126 | 81 |
| Libre accès lot n° 1 (21/11/2026) | VERIFIED | 327 | 112 |
| Libre accès lot n° 2 (21/11/2026) | VERIFIED | 158 | 58 |
| Libre accès lot n° 3 (21/11/2026) | VERIFIED | 75 | 22 |
| Libre accès lot n° 4 (21/11/2026) | VERIFIED | 114 | 272 |
| Sources françaises / RCOG lot n° 1 (21/11/2026) | VERIFIED (sauf 10 chunks du tableau SFAR) | 144 | 81 |
| Lot n° 5, infections urinaires (21/11/2026) | VERIFIED | 105 | 34 |
| Libre accès lot n° 6 (21/11/2026) | VERIFIED | 114 | 33 |
| Sources françaises lot n° 2 (21/11/2026) | VERIFIED | 114 | 60 |
| Sources françaises lot n° 3, ANSM valproate (21/11/2026) | chunks (6 VERIFIED, 15 PARTIALLY_VERIFIED) | 0 | 21 |
| ACR Appropriateness Criteria (21/11/2026) | VERIFIED | 72 | 8 |
| PDF déposés le 04/12/2026 (RCOG BJOG, Endocrine/Pituitary, ACOG/FIGO, ESGO, ILCOR, TIF) | recommandations | 746 | 212 |
| Second dépôt du 05/12/2026 (GTG 27a 2026, GTG 27b BJOG, RPO cardiopathie ; GTG 27a 2018 retirée) | recommandations / chunks | 65 | 50 |
| **Total** | | **8 746** | **3 367** |

Contrôles automatiques passés sur l'ensemble : les 33 champs du schéma présents sur toutes les entrées ; aucun identifiant en double (recommandations, chunks) ; chaque recommandation est couverte par au moins un chunk et chaque chunk ne référence que des recommandations existantes ; aucun filigrane nominatif ni pied de page (NICE « notice-of-rights », OUP « Downloaded from ») recopié ; `pathology_name` et `source_page` renseignés sur toutes les entrées et tous les chunks.

Reproductibilité vérifiée le 16/11/2026 : les chaînes NICE NG23 (analyse → construction → tableaux THM → comparaison IMS) et ISUOG ont été reconstruites depuis les sources. Les résultats sont identiques à la base, à trois corrections près, toutes attendues :
- pages ajoutées à 3 chunks NG23 composés uniquement de notes, et aux chunks ISUOG « lecture des grades » (jumeaux, Appendix 1, p. 276) et « Table 1 » (20 + 2 plans, PDF p. 2), qui n'avaient pas de page ;
- le fragment de pied de page NICE est désormais exclu dès l'analyse ;
- l'extrait de 1.7.7 est nettoyé.

### Points d'attention pour la mise en production
1. **Transcriptions d'images** (ESC 2025 : 204 ; ATA 2026 : 96) : désormais contrôlées automatiquement sur le texte des PDF éditeur (100 % identiques après 4 corrections). Ces PDF viennent de copies hébergées par des tiers (NHS, site tiers), à confirmer sur la version de l'éditeur si l'usage l'exige.
2. **Points encore ouverts** (liste tenue à jour, voir aussi `CLAUDE.md`) :
   - ~~Stockage durable des sources~~ : fait le 16/11/2026, `data/clinical_kb/sources/` (201 fichiers, SHA-256 vérifiés, `MANIFEST.json`).
   - ~~Intégration au moteur RAG~~ : faite le 16/11/2026 (`src/hawaemd_rag/clinical.py`, README § 9) ; évaluation clinique 31/32.
   - ~~Arbitrages médicaux~~ : validés par le gynécologue-obstétricien du projet le 16/11/2026 (`clinical_review.json`) ; version éditeur retenue pour les 4 énoncés ESGO.
   - ~~Relecture humaine~~ des comparaisons IMS ↔ NICE NG23 et des résumés : validée le 16/11/2026. Licences : détenues par le projet.
   - **Optionnel** : tableaux ESC 7-10 et 12, Figure 4 ESGO, web appendix ESGO, comparaisons entre autres sociétés savantes (ESHRE / NICE NG257 / OMS, CNGOF / ESC).
   - **Hors de portée sans nouvelle publication** : diabète gestationnel CNGOF 2025 (NOT_FOUND) ; valeurs des figures NG257 (non imprimées).
3. **Corrections à apporter au référentiel** (non modifié, comme demandé) : OMS « 40 recommandations » → 34 recommandations + 9 énoncés de bonne pratique + 1 absence de recommandation ; « CNGOF RPC Diabète et grossesse 2025 » → CFE CNGOF-SFD diabète antérieur à la grossesse (aucun document 2025 sur le diabète gestationnel) ; ISUOG 20 + 2 plans = guide pratique non gradé.
4. **Licences** : seuls l'OMS (CC BY-NC-SA), l'ESHRE Labs (CC BY-NC), l'ISUOG (CC BY / CC BY-NC-ND) le CFE diabète (CC BY) et l'IMS (CC BY-NC-ND) sont sous licence ouverte ; ESHRE OS, NICE, ESC, ATA et CNGOF col nécessitent une autorisation pour un usage commercial (annexe D).


## Extension du 25/11/2026 – ACOG Practice Bulletins 189, 151, 220, 216

PDF fournis par le responsable du projet le 24/11/2026 (`_acog_batch2/`), script `build_acog_pb.py` (lecture géométrique, une puce = une recommandation, second lecteur pdftotext -raw, témoins négatifs).

| Document | Recommandations | Chunks | Fiches |
|---|---|---|---|
| PB 189 (2018) | 9 (A 3, B 2, C 4) | 1 | OB-18 |
| PB 151 (2015) | 11 (A 5, B 5, C 1) | 3 | OB-40, OB-41, OB-42 |
| PB 220 (2020) | 8 (B 4, C 4) | 1 + tableau de doses | OB-43 |
| PB 216 (2020) | 10 (A 3, B 3, C 4) | 1 | OB-53 |

- Total de la base : 7 701 recommandations, 3 090 chunks, 144 documents.
- Divergence enregistrée sur PB 151 R06 (CMV) avec HAS-CMV-2025-R01.
- Level A/B/C = grade imprimé par l'ACOG ; `evidence_level` reste null.
- Non transcrits : texte narratif des quatre bulletins, tableaux et figures des PB 189 et 216 ; erratum du PB 151 signalé mais non retrouvé.
- Réaffirmations : source secondaire (guide de l'Université du Missouri) ; page ACOG non consultée.
- Licence et validation clinique : accordées par le responsable du projet le 25/11/2026, consignées dans `clinical_review.json` ; statuts d’extraction inchangés.
- PB 226 non intégré (remplacé selon une source secondaire) ; PB 233 reçu = fiche ECRI sans recommandations.


## Extension du 29/11/2026 : sources des scores obstétricaux d'Hawae Assist

Téléchargements autorisés par le responsable du projet le 29/11/2026 (`_scores_obst_batch/`, provenance et SHA-256 dans `README.txt`, `sha256.txt` et `MANIFEST.json`). Scripts : `build_rcog_gtg.py --only 37a` (lecture inchangée des autres guidelines) et `build_scores_obst_batch.py`.

| Document | Recommandations | Chunks | Fiches |
|---|---|---|---|
| RCOG GTG 37a (2015, fichier « amended 2023 ») | 79 | 28 | OB-26 |
| RCOG GTG 37a, position statement (PDF du 10/09/2026) | 10 (non gradées) | 2 (annexe I amendée : 28 facteurs et leurs scores ; tableau des doses d'HBPM) | OB-26 |
| FIGO 2021, RCIU (CC BY) | 0 | 7 (encadré 1, tableau 1 et ses 5 lignes) | OB-52 |
| Payne 2014, miniPIERS (CC BY, étude) | 0 | 1 (équation et seuil ≥ 25 %) | OB-20 |
| OMS TRS 894 (2000) | 0 | 1 (tableau 2.1, classes d'IMC) | OB-36 |

- Total de la base : 7 790 recommandations, 3 129 chunks, 149 documents.
- Tout est VERIFIED ; témoins négatifs (énoncés et scores altérés) rejetés.
- Position statement : énoncés retrouvés dans pdftotext ; chaque score lu sur la ligne de son intitulé dans la géométrie de la page (le texte linéaire décale la colonne).
- GTG 37a : « β2-glycoprotein 1 » rétabli (glyphe perdu par l'extraction), relu dans la page.
- OMS TRS 894 : PDF numérisé dont l'OCR décale la colonne des risques ; tableau transcrit et vérifié sur le rendu de la page 9.
- FIGO 2021 n'est plus « INACCESSIBLE » (entrée retirée de `failed_extractions.jsonl`). Ce document ne définit pas de stades I à IV du RCIU.
- Non transcrits (consignés) : algorithmes et tableaux de la GTG 37a, reste des trois autres documents.
- Licences RCOG et OMS : déclarées détenues le 29/11/2026 (`clinical_review.json`, `licences.history`). Validation clinique de ces documents : non encore donnée.


## Extension du 29/11/2026 : biologie de la grossesse (sources françaises)

Téléchargements autorisés par le responsable du projet le 29/11/2026 (`_bio_grossesse_batch/`), script `build_bio_grossesse_batch.py`.

| Document | Recommandations | Chunks | Fiches |
|---|---|---|---|
| HAS, Suivi et orientation des femmes enceintes (mise à jour mai 2016) | 17 (encadrés 4, 6, 8, 10 ; 1re consultation avant 10 SA) | 4 | OB-02 |
| ANAES 2001, prévention anténatale du risque infectieux bactérien (section V, streptocoque B) | 2 | 0 | OB-47 |
| CNGOF-SFD 2010, diabète gestationnel (dépistage et diagnostic) | 7 | 0 | OB-21 |
| CNGOF 2024, allo-immunisation anti-RH1 au 1er trimestre (R1-R3) | 3 | 0 | OB-56 |

- Tout VERIFIED (pdftotext -raw indépendant) ; 5 témoins négatifs rejetés.
- HAS, encadré 8 : croix lues sur le rendu de la page 23 et contrôlées par la géométrie ; le texte linéaire décale les croix d'une ligne.
- CNGOF-SFD 2010 : « ≥ » imprimé en police Symbol (lu « ! »), vérifié sur le rendu de la page 8.
- Divergence notée : fenêtre du prélèvement streptocoque B, 34-38 SA (ANAES 2001) contre 35-38 SA (HAS 2016).
- Non couverts : prophylaxie anti-D systématique à 28 SA (RPC CNGOF 2005 et 2017, non téléchargées) ; synthèse HAS 2009
  toxoplasmose et rubéole (PDF non servi par has-sante.fr, à fournir par le responsable).
- Licences déclarées détenues (29/11/2026) ; validation clinique non encore donnée.


## Extension du 29/11/2026 : lot gynécologie (phase 2), O-RADS US

Téléchargements autorisés le 29/11/2026 (`_gyn_batch/` : OMS MEC 2025, Munro 2018, Van Calster 2014, Andreotti 2020),
script `build_gyn_batch.py` (extraction document par document, à mesure des incréments).

- ACR O-RADS US (Andreotti 2020) : 1 énoncé (six catégories et risque de malignité) et 1 chunk ; VERIFIED ; « < » et « ≥ »
  perdus par les extracteurs, relus sur le rendu de la page 2 ; témoin négatif rejeté. Figure 2 (conduite) non transcrite.
- OMS MEC 2025, FIGO AUB 2018 et ADNEX 2014 : téléchargés, non encore extraits. Les coefficients du modèle ADNEX sont dans
  l'annexe supplémentaire de l'article, non téléchargée.
- Licences déclarées détenues ; validation clinique non encore donnée.


## Extension du 29/11/2026 : HAS 2019, dépistage du col par test HPV

- Synthèse HAS de juillet 2019 : 10 énoncés VERIFIED (rappel du programme national ; 25-30 ans : deux cytologies à un an,
  puis 3 ans ; dès 30 ans : test HPV 3 ans après la dernière cytologie normale, puis tous les 5 ans si négatif ; APV ;
  triage d'un test HPV positif ; p16/Ki67 non recommandé). Témoin négatif rejeté. Rapport complet téléchargé, non extrait.

## Extension du 29/11/2026 : FIGO 2018, saignements utérins anormaux (Munro)

- Manuscrit accepté (Int J Gynaecol Obstet 2018;143:393-408) : 9 énoncés VERIFIED (SUA chronique et aigu ; régularité
  normale selon l'âge ; cycles de 24 à 38 jours habituellement ovulatoires ; PALM-COEIN ; LSM et LO ; types FIGO 0 à 8 des
  léiomyomes ; type 3 ; jeu minimal de données ; AUB-M). Deux témoins négatifs rejetés.
- Non transcrits : figure 1 (bornes de fréquence), figures 5 à 7, table 1 (colonnes mélangées par l'extraction), table 3.

## Extension du 29/11/2026 : OMS MEC 2025 (6e édition), recevabilité contraceptive

- Catégories 1 à 4 (Box 3.1), usage pratique (section 3.2) et notes a et b du tableau : 7 énoncés VERIFIED.
- Tableau récapitulatif (section 5.12, pages 173 à 189 du PDF) : 129 lignes transcrites (`mec_2025_summary.py`). Chaque
  cellule est relue dans son rectangle par deux moteurs indépendants (pdfplumber/pdfminer et PDFium) et doit être identique
  à la transcription ; contrôle d'exhaustivité (aucune valeur du tableau hors d'une ligne transcrite) ; témoin négatif
  (cellule altérée) rejeté. 129/129 lignes confirmées.
- Particularités conservées telles que publiées : case DMPA/NET-EN vide sur la ligne « Pregnancy » ; « 3† » (COC,
  anticonvulsivants inducteurs) sans note dans le tableau récapitulatif.
- Non transcrits : interactions avec les antirétroviraux et PrEP, tables détaillées par méthode, méthodes hors tableau.

## Validation clinique du 30/11/2026 (lot gynécologie)

- ACR-ORADS-US-2020, HAS-HPV-DEPISTAGE-2019, FIGO-AUB-2018 et WHO-MEC-2025 : validation clinique accordée par le responsable
  du projet, telle qu'extraite (clinical_review.json) ; statuts d'extraction inchangés.

## Extension du 30/11/2026 : lot PMA (POSEIDON 2016, OMS 2021 sperme)

Script `build_pma_batch.py`. Téléchargements autorisés le 30/11/2026 (`_pma_batch`, avec README, urls, sha256).
- POSEIDON 2016 (F1000Research) : critères de la stratification (texte) et groupes 1 à 4 avec sous-groupes a/b (figure 1
  en image, transcrite et relue sur le rendu de la page 3 ; seuils corroborés par le texte) ; 5 énoncés VERIFIED.
  Remarque consignée : la figure ne dit pas comment classer des marqueurs discordants (AMH et CFA).
- OMS 2021, manuel du sperme : table 8.3 (5e centile et IC 95 % de 7 paramètres, hommes dont la partenaire a conçu en
  12 mois ou moins) et 4 mises en garde d'interprétation (section 8.1) ; 11 énoncés VERIFIED.
- Trois témoins négatifs rejetés. Istanbul 2025 et RCOG GTG 5 téléchargés, non encore extraits ; Bologne 2011 à fournir.

## Extension du 30/11/2026 : consensus d'Istanbul 2025 (ESHRE/ALPHA)

- 6 points de consensus sur l'évaluation du blastocyste (texte) et table 9, système de Gardner (expansion 1 à 6, ICM et TE
  de A à D ; lignes relues sur le texte mis en page, ordre ICM puis TE vérifié) : 9 énoncés VERIFIED, deux témoins négatifs
  rejetés. Tables 1 à 8 (minutages, ovocytes, zygotes, clivage, morula) non extraites.

## Extension du 30/11/2026 : RCOG Green-top 5 (SHO, 2016)

- Table 3 (gradation : léger, modéré, sévère, critique ; chaque bloc relu dans pdftotext -raw) et 8 recommandations avec
  leur grade (lu en fin de ligne dans pdftotext -layout) : 12 énoncés VERIFIED, deux témoins négatifs rejetés.
- Licence du document RCOG déclarée détenue par le porteur du projet le 30/11/2026 ; validation clinique : non encore donnée.

## Validation clinique du 30/11/2026 (lot PMA)

- POSEIDON-2016, WHO-SEMEN-2021, ISTANBUL-2025 et RCOG-GTG5-2016 : validation clinique accordée par le responsable du
  projet, telle qu'extraite (clinical_review.json) ; statuts d'extraction inchangés.

## BOLOGNA-YOUNIS-2015 (30/11/2026, lot PMA)

- Younis JS, Ben-Ami M, Ben-Shlomo I. The Bologna criteria for poor ovarian response: a contemporary critical appraisal.
  J Ovarian Res 2015;8:76 (CC BY 4.0), PDF fourni par le médecin. Source secondaire : cite le consensus ESHRE de Bologne
  (Ferraretti 2011), non disponible ; acceptée comme telle par le médecin.
- 4 énoncés VERIFIED (critères p. 1, rappel des critères p. 4, fourchettes de CFA et d'AMH p. 3, liste de facteurs de risque
  avant 40 ans p. 4) : texte sur pdftotext -raw normalisé ; symboles ≤, ≥, > et tirets des fourchettes sur le texte PDFium
  (perdus par pdftotext). 4 témoins négatifs rejetés.
- Écart interne de la revue : « >40 years » (p. 1) et « ≥40 years » (p. 4) ; décision du médecin : ≥ 40 ans. Fourchettes du
  test de réserve : bornes hautes appliquées (décision du médecin). La liste de facteurs de risque est celle des auteurs
  (référence 43), hors consensus de 2011.
- Validation clinique : non encore donnée.

## Validation clinique du 30/11/2026 (Bologne)

- BOLOGNA-YOUNIS-2015 : validation clinique accordée par le responsable du projet, telle qu'extraite
  (clinical_review.json) ; statut d'extraction inchangé.


## Extension du 05/12/2026 : lacunes du moteur clinique (NICE NG133, CNGOF HPP 2014, CNGOF pertes de grossesse 2014)

Téléchargements autorisés par le responsable du projet le 05/12/2026 (`_lacunes_batch/`, provenance et SHA-256 dans `README.txt`,
`urls.txt`, `sha256.txt` et `MANIFEST.json`). Script : `python -P -E build_lacunes_batch.py <batch_dir> <out_dir> [--dry]`.

| Document | Énoncés | Fiches |
|---|---|---|
| NICE NG133 (2019, mise à jour 17/04/2023), PDF nice.org.uk | 3 recommandations (1.5.2, 1.5.14, 1.5.15) et 3 définitions (hypertension, HTA sévère, prééclampsie sévère) | OB-20, OB-19 |
| CNGOF RPC 2014 « Les hémorragies du post-partum » (texte court), cngof.asso.fr | 1 (définition et seuil d'intervention, accord professionnel) | OB-73 |
| CNGOF RPC 2014 « Les pertes de grossesse » (texte court), cngof.fr | 6 (définition de la FCP, échographie devant métrorragies ou douleurs, GIU d'évolution incertaine, délais de 14, 11 et 7 jours) | OB-14, OB-16 |

- 13 énoncés VERIFIED : chacun retrouvé dans pdftotext -raw et dans pdfplumber à la page indiquée ; pied et en-tête de page NICE
  retirés avant comparaison (ordre différent selon l'extracteur). 3 témoins négatifs (chiffres altérés) rejetés.
- Coquille de la source conservée : « perte sanguine ≥ 500 m après l'accouchement » (vérifiée sur le rendu de la page 4) ;
  la phrase suivante du même paragraphe écrit « 500 ml ».
- Divergence enregistrée (chunk `NICE-NG133-2023-DIV-SEVHTN`) : HTA sévère « ≥ 160 / ≥ 110 » (ESC 2025, NICE NG201) contre « over 160 /
  over 110 » (NICE NG133) ; NG133 1.5.2 parle de PAS ≥ 160 « sustained ».
- Non transcrits (consignés) : tableau 1 et figures 1 à 5 de la RPC pertes de grossesse (images) ; reste des trois documents.
- Adresse cngof.fr de la RPC HPP en 404 : copie du domaine officiel cngof.asso.fr. Copies HAL : protection anti-robot non contournée.
- Licences : téléchargement autorisé ; licence d'usage dans le produit à confirmer. Validation clinique de ces documents : non encore donnée.
- Total de la base : 8 759 recommandations, 3 381 chunks, 181 documents.


## Extension du 06/12/2026 : sénologie (HAS 2014 et note de cadrage HAS 2026)

Téléchargements autorisés par le responsable du projet le 06/12/2026 (`_senologie_batch/`, provenance et SHA-256 dans `README.txt`,
`urls.txt`, `sha256.txt` et `MANIFEST.json`). Script : `python -P -E build_senologie_batch.py <batch_dir> <out_dir> [--dry]`.

| Document | Énoncés | Fiches |
|---|---|---|
| HAS 2014, dépistage du cancer du sein chez les femmes à haut risque (synthèse, 25 p.) | 19 (programme de dépistage organisé ; section 6 Recommandations) | ON-11, ON-10, ON-12 |
| HAS 2026, note de cadrage sur les bornes d'âge du dépistage organisé | 1 (objet de l'évaluation en cours) | ON-11 |

- 20 énoncés VERIFIED (pdftotext -raw et pdfplumber ; pied de page « HAS/Service évaluation… » retiré avant comparaison) ;
  3 témoins négatifs rejetés.
- Volets 1 et 2 (rapports d'évaluation) non téléchargés. Licences d'usage à confirmer. Validation clinique donnée le 06/12/2026.
- Total de la base : 8 779 recommandations, 3 401 chunks, 183 documents ; évaluation clinique RAG 254/254.


## Addendum du 06/12/2026 : critères diagnostiques du SOPK (guideline internationale 2023)

Script : `python -I build_pcos_addendum.py <eshre_batch_dir> <out_dir> [--dry]`, à relancer après `build_eshre_hro.py`
(écriture par identifiant : les énoncés existants de PCOS-INTL-2023 ne sont pas touchés).

- 3 énoncés VERIFIED de la section Discussion du XML JATS (PMC10505534) : critères diagnostiques (« two of the following »),
  diagnostic simplifié (cycles irréguliers + hyperandrogénie), adolescentes. Retrouvés dans le paragraphe lu par ElementTree et
  dans le texte brut sans balises ; 3 témoins négatifs rejetés. Pas de cotation propre (énoncés de synthèse, `recommendation_grade` null).
- Non repris : note de la figure 1 (causes à exclure), dont la légende précise qu'elle n'est pas couverte par la licence Creative Commons.
- Validation clinique des 3 énoncés donnée le 06/12/2026 (clinical_review.json).
- Total de la base : 8 782 recommandations, 3 404 chunks, 183 documents ; évaluation clinique RAG 254/254.
