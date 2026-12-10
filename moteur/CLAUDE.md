# CLAUDE.md — HawaeMD RAG

Guide de travail pour Claude Code dans ce dépôt. À lire avant toute modification.

## 0. Moteur partagé avec l'application : synchroniser avant et après (décision du 10/12/2026)

Ce dépôt existe en deux copies : `hawaemd_rag` (branche `feat/kb-sources-scores-obstetrique`) et le dossier `moteur/` de
l'application `haouaweb` (branche `refonte/ui`, `C:\Users\ben khessib iskander\haouaweb\moteur`). Le travail peut se faire
dans l'une ou l'autre, depuis n'importe quelle conversation, à condition de :

1. **avant de modifier** le moteur : `bash scripts/sync_moteur.sh` (récupère les changements de l'autre copie) ;
2. modifier, tester, **commiter** dans la copie où l'on travaille ;
3. **après le commit** : `bash scripts/sync_moteur.sh` (les deux copies redeviennent identiques ; contrôle final du script).
   Pousser `refonte/ui` (`--push`) seulement si l'utilisateur le demande.

Le script fonctionne depuis les deux copies, respecte les fichiers non commités (il s'arrête si un fichier de `moteur/` est
en cours de modification dans `haouaweb`) et s'arrête sur un conflit en laissant la fusion ouverte : résoudre (garder les
deux contenus quand les deux côtés ont ajouté), relancer les contrôles du moteur, commiter, puis relancer le script.
Ne jamais copier des fichiers à la main d'une copie à l'autre, ni utiliser `git push --force`.

## 1. Le projet en deux parties

1. **Moteur RAG « référentiel »** (`src/hawaemd_rag/`, voir `README.md`) : répond uniquement à partir du PDF
   `data/source/HawaeMD_Referentiel_Pathologies_Societes_Savantes_RAG.pdf` (169 pathologies, sociétés savantes,
   documents de référence). Réponses extractives, contrôle d'ancrage, abstention ; aucun contenu clinique.
   Commandes : `PYTHONPATH=src python -m hawaemd_rag build | ask "…" | serve`. Tests dans `tests/`.
2. **Base clinique « mises à jour 2025-2026 »** (`data/clinical_kb/updates_2025_2026/`) : contenu clinique réel
   extrait des nouvelles recommandations marquées dans l'annexe A du référentiel. Construite par les scripts de
   `scripts/clinical_kb/`. Branchée sur le moteur depuis le 16/11/2026 : `src/hawaemd_rag/clinical.py` (recherche,
   rendu extractif), aiguillage dans `service.py` (`ask(..., clinical=True)`), CLI `--clinical` / `--referentiel-seul`,
   lexique de recherche `data/clinical_kb/retrieval_lexicon_fr_en.json`, validation clinique `clinical_review.json`,
   évaluation `python scripts/eval_clinical.py` (jeu `tests/clinical_questions.json`), tests `tests/test_clinical.py`.
3. **Moteur clinique déterministe** (`src/hawaemd_rag/engine/`, données `data/clinical_engine/`, documentation
   `docs/clinical_engine/`, depuis le 05/12/2026) : contexte patient temporel, règles et scores ancrés dans des
   recommandations VERIFIED, validateur indépendant, audit pseudonymisé. Voir la section 9.

## 2. Règles impératives (cahier des charges « extraction clinique »)

- Ne **jamais** compléter une recommandation avec des connaissances générales : tout texte vient du document source.
- Document inaccessible → le signaler (`INACCESSIBLE` / `NOT_FOUND` dans `failed_extractions.jsonl`), ne rien inventer.
- Ne pas modifier les références originales ni écraser la base existante (`data/kb/` reste intacte).
- `VERIFIED` seulement après vérification sur le document source ; sinon `PARTIALLY_VERIFIED`.
- Ne pas confondre force de recommandation et niveau de preuve : deux champs distincts, jamais convertis d'un
  système de cotation à l'autre (GRADE, ESC classe/niveau, NICE offer/consider, IDSA-USPHS, IMS ⨁ + A-D/GPP/KM…).
- Conserver les divergences entre sociétés savantes (champ `divergences`, chunks `divergence`).
- Champ non documenté → `null`. Chunks autonomes : ne jamais couper une ligne de tableau ni un algorithme ; chaque
  chunk porte source, version, page, domaine, pathologie et identifiants de recommandations.
- Valeurs lisibles seulement sur un graphique (courbes sans étiquettes) : **ne pas les estimer** ; statut partiel.

## 3. Fichiers de sortie (`data/clinical_kb/updates_2025_2026/`)

| Fichier | Contenu |
|---|---|
| `recommendations.jsonl` | 1 entrée par recommandation : les 33 champs du schéma + champs propres à la source (`esc_class`, `ata_strength`, `ims_level`…) |
| `clinical_chunks.jsonl` | chunks RAG (types : `recommendation_group`, `recommendation_table`, `information_table`, `information_table_row`, `risk_group_table`, `practical_box`, `divergence`, `methodology`…) |
| `source_documents.jsonl` | 1 ligne par document : version, URL, SHA-256, comptes, `qc_notes` |
| `failed_extractions.jsonl` | éléments `NOT_FOUND` / `INACCESSIBLE` / `PARTIALLY_VERIFIED` avec motif |
| `extraction_report.md` | rapport détaillé par document + synthèse et points ouverts |

Toutes les écritures sont **idempotentes** : chaque script réécrit seulement les lignes de son `source_document_id`
(fonction `upsert`) ou de ses préfixes de chunk. Relancer un script deux fois doit donner le même résultat.

## 4. Les 13 documents et leurs scripts

| ID | Script(s) — ordre d'exécution | Source utilisée |
|---|---|---|
| ESHRE-OS-2025 | `parse_eshre_os_2025.py` → `build_eshre_os_2025.py` | PDF ESHRE |
| NICE-NG257-2026 | `parse_nice_guideline.py` → `build_nice_guideline.py config_nice_ng257.json` | PDF NICE |
| WHO-INF-2025 | `parse_who_infertility_2025.py` → `build_who_infertility_2025.py` | PDF OMS (IRIS) |
| ESHRE-LAB-2026 | `build_eshre_ivf_lab_2026.py` | XML JATS + PDF (PMC) |
| CNGOF-SFD-DIAB-PREEXIST-2025 | `build_cngof_diabete_2025.py` | PDF CNGOF (CFE diabète antérieur) |
| ISUOG-TWIN-2025 | `build_isuog_twin_2025.py` | XML JATS + PDF (PMC) |
| ESC-CVD-PREG-2025 | `build_esc_cvd_pregnancy_2025.py` (transcription `esc_cvd_pregnancy_2025_transcription.txt`) → `verify_esc_2025_pdf.py` → `build_esc_info_tables_2025.py` | images OUP + PDF éditeur (copie NHS) |
| ATA-THYROID-PREG-2026 | `build_ata_thyroid_pregnancy_2026.py` (transcription `ata_thyroid_pregnancy_2026_transcription.txt`) → `verify_ata_2026_pdf.py` → `build_ata_boxes_2026.py` | images SAGE + PDF éditeur (copie tierce) |
| ESGO-ESTRO-ESP-EC-2025 | `build_esgo_ec_2025.py` → `verify_esgo_ec_2025_publisher.py` → `build_esgo_risk_groups_2025.py` | manuscrit accepté (UCL) + PDF éditeur (copie BGCS) |
| CNGOF-COL-2025 | `build_cngof_col_2025.py` | PDF CNGOF |
| NICE-NG23-2026 | `parse_nice_guideline.py` (pages 7-47) → `build_nice_guideline.py config_nice_ng23.json … lay.txt` → `build_nice_ng23_hrt_tables.py` → `add_divergences_ims_ng23.py` | PDF + page web NICE |
| IMS-MENOPAUSE-2025 | `build_ims_menopause_2025.py` (+ correctif 2026) → `add_divergences_ims_ng23.py` | PDF éditeur (dépôt Otago) |
| ISUOG-20PLUS2-2025 | `build_isuog_20plus2_2025.py` | XML JATS + PDF (PMC) |
| NICE lot n° 1 : NG126, NG25, NG235, NG207, NG229, NG192, NG88, NG123, NG73, NG201, CG192, NG194 | `parse_nice_guideline.py` (pages : voir le rapport) → `make_configs_nice_batch1.py` → `build_nice_guideline.py config_nice_<code>.json … <code>.lay.txt` → `build_nice_html_tables.py` (NG235, NG207, NG123) | PDF + pages HTML NICE, `data/clinical_kb/sources/_nice_batch1/` |
| RCOG : GTG 13, 29, 34, 41, 50, 53, 62, 63, 67 | `python -P -E parse_rcog_gtg.py gtgNN.pdf gtgNN.parsed.json` (pour chaque GTG) → `python -I build_rcog_gtg.py <batch_dir> <out_dir>` (`--dry` = vérification sans écriture) | PDF RCOG + pdftotext -raw, `data/clinical_kb/sources/_cngof_rcog_batch/` |
| CNGOF textes courts : dystocie 2015, RCIU 2013, siège 2020, périnée 2018, contraception 2018, IGH 2018 | `parse_cngof_rpc_classic.py <name>.raw.txt <name>.parsed.json` (pdftotext -enc UTF-8 -raw) → `python -P -E build_cngof_classic.py <batch_dir> <out_dir>` | PDF cngof.fr, `data/clinical_kb/sources/_cngof_batch2/` |
| CNGOF/HAS GOFS : examen pelvien 2023, mort fœtale 2024 (`boxed`), ménopause 2021, HAS imagerie endométriose 2025 (`sentences`) | `python -P -E pdf_text_gofs.py <pdf> <name>.gofs.txt` → `parse_cngof_gofs.py <name>.gofs.txt <name>.parsed.json <mode>` → `python -I build_cngof_gofs.py <batch_dir> <out_dir>` ; puis `register_cngof_batch2_not_found.py` | idem |
| CNGOF CFE cytologie anormale 2025 (17 arbres en image) | transcription `cngof_col_2025_trees_transcription.txt` → `python -I build_cngof_col_trees_2025.py <transcription> <batch_dir> <out_dir>` (OCR : `tools/ocr_windows.ps1` sur `col_trees/figNN.png`) | pages rendues + OCR, `sources/_cngof_batch2/col_trees/` |
| OMS syphilis 2016 + hépatite B 2020 | `python -P -E pdf_text_gofs.py <pdf> <name>.cols.txt --keep-tables` (texte de contrôle) → `python -P -E build_who_syphilis_hbv.py <batch_dir> <out_dir>` | PDF IRIS (API DSpace), `sources/_who_figo_batch/` |
| FIGO Cancer Reports 2025 (vulve, vagin, GTD) + stadification GTN 2026 | `python -I build_figo_cancer_reports.py <batch_dir> <out_dir>` (chunks seulement) ; puis `register_who_figo_acog_inaccessible.py` | XML JATS Europe PMC |
| OMS anémie (seuils Hb) 2024 | `python -P -E build_who_hb_2024.py <batch_dir> <out_dir>` (tableaux : `who_hb_2024_tables.json`, transcrits + rendu) | PDF IRIS |
| OMS IST symptomatiques 2021 | `python -P -E build_who_sti_2021.py <batch_dir> <out_dir>` | PDF IRIS |
| OMS Abortion care 2022 | `python -P -E build_who_abortion_2022.py <batch_dir> <out_dir>` (tableau du résumé + matrices) | PDF IRIS |
| OMS lot 3 « RECOMMENDATION n » : prénatal 2016, accouchement 2018, post-partum 2022, prématurés 2022, utérotoniques 2018 | `python -P -E build_who_mca_recs.py <batch_dir> <out_dir>` | PDF IRIS, `_who_batch3/` (+ .raw.txt / .layout.txt pdftotext) |
| OMS lot 3, autres formats : prééclampsie 2011, violences 2013, mutilations 2016, HPP 2023, déclenchement 2022, fer 2012 | `python -P -E build_who_batch3b.py <batch_dir> <out_dir>` (géométrie pdfplumber pour 2011 et 2013) | PDF IRIS, `_who_batch3/` |
| OMS lot 4 : diabète gestationnel 2013, sepsis 2017, vaccins HPV 2022, sondage après fistule 2018 (recommandations) ; near-miss 2011, liste de contrôle 2015, fistules 2006 (chunks) | `python -P -E build_who_batch4.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF IRIS, `_who_batch4/` |
| OMS col : guideline 2021 (2e éd., 30 énoncés de la section 4) + génotypage HPV 2026 | `python -P -E build_who_cervix.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF IRIS, `_who_batch3/` (CERVIX2021, CERVIX2026) |
| OMS lot 5 : VIH 2021, paludisme 2026, tuberculose module 1 (2024) et module 4 (2026) — énoncés du récapitulatif mentionnant la grossesse/l'allaitement + chunks tuberculose | `python -P -E build_who_batch5.py <batch_dir> <out_dir> [--dry [filtre]]` (5-10 min : pdfplumber sur 590 p.) | PDF IRIS, `_who_batch5/` |
| Libre accès lot 1 : ISUOG IRM 2023, EULAR lupus/SAPL 2017, WPATH SOC-8, Turner 2024, MUSA 2022, SAGES 2024 | `python -I build_oa_batch1.py <batch_dir> <out_dir> [--dry [filtre]]` | XML Europe PMC, `_oa_batch1/` |
| Libre accès lot 2 : HAS CMV 2025, ISUOG 11-14 SA 2023, ESGO sarcomes utérins 2024 | `python -P -E build_oa_batch2.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF HAS / isuog.org / dépôt Leiden, `_oa_batch2/` |
| Libre accès lot 3 : ISUOG cœur 2023, SNC 1-2 (2020-2021), 3e trimestre 2024, Doppler 2021 ; ASH von Willebrand 2021 | `python -P -E build_oa_batch3.py <batch_dir> <out_dir> [--dry [filtre]]` ; `python -P -E build_ash_vwd_2021.py <batch_dir> <out_dir> [--dry]` | PDF isuog.org / dépôt UCL, `_oa_batch3/` |
| Libre accès lot 4 : ESCEO/IOF ostéoporose 2019, Manchester Lynch 2019, ESHG porteurs 2016, CDC IST 2021 | `python -I build_oa_batch4.py <batch_dir> <out_dir> [--dry [filtre]]` | XML Europe PMC, `_oa_batch4/` |
| Sources françaises / RCOG lot 1 : HAS tabac 2014, SFAR-SPILF antibioprophylaxie 2024, RCOG IMG 2010 | `python -P -E build_fr_batch1.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF has-sante.fr / sfar.org / rcog.org, `_fr_batch1/` |
| Lot 5, infections urinaires : SPILF 2018 (version française), EAU 2026 | `python -P -E build_oa_batch5.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF urofrance.org / uroweb, `_oa_batch5/` |
| Libre accès lot 6 : lichen scléreux 2026 (JDDG), BSGE/ESGE hystéroscopie 2016 | `python -I build_oa_batch6.py <batch_dir> <out_dir> [--dry [filtre]]` | XML Europe PMC, `_oa_batch6/` |
| Sources françaises lot 2 : HAS obésité de la femme 2025, HAS stérilisation 2013/2019 (fiches) | `python -P -E build_fr_batch2.py <batch_dir> <out_dir> [--dry [filtre]]` | PDF has-sante.fr, `_fr_batch2/` |
| Sources françaises lot 3 : guide ANSM valproate 2025 (chunks par page) | `python -P -E build_fr_batch3.py <batch_dir> <out_dir> [--dry]` | PDF ansm.sante.fr, `_fr_batch3/` |
| ACR Appropriateness Criteria : douleur pelvienne aiguë (âge de procréer), douleur mammaire | `python -I build_acr_batch.py <batch_dir> <out_dir> [--dry]` | HTML « Ratings & Appendix » acsearch.acr.org, `_acr_batch/` |
| ESHRE (8 guidelines HRO/Hum Reprod) + SOPK international 2023 | `python -I build_eshre_hro.py <batch_dir> <out_dir>` (une ligne de tableau = une recommandation) → `python -I build_pcos_addendum.py <batch_dir> <out_dir>` (3 énoncés de la Discussion SOPK, 06/12/2026) | XML Europe PMC |
| ESHRE RPL 2022 complète | `python -P -E parse_eshre_rpl_full.py <pdf> rpl_list.parsed.json` → `python -I build_eshre_rpl_full.py <rpl_full_dir> <RPL2022.xml> <out_dir>` (à lancer après build_eshre_hro.py) | PDF eshre.eu, `_eshre_batch/rpl_full/` |
| ESHRE lot 2 : don 2022, mosaïcisme 2022, PGT 2020 (4), terminologie GEU 2020, classification 2013, psychosocial 2015 | `python -P -E parse_eshre_psy2015.py <pdf> psy_list.parsed.json` → `python -I build_eshre_batch2.py <eshre_batch_dir> <out_dir>` | XML Europe PMC + PDF eshre.eu (`_eshre_batch/psy2015/`) |
| ACOG Practice Bulletins 189, 151, 220, 216 (résumé gradué + tableau de doses du PB 220) | `python -P -E build_acog_pb.py <batch_dir> <out_dir> [--dry] [--selftest]` | PDF fournis par l'utilisateur, `_acog_batch2/` |
| RCOG GTG 37a (2015) | `python -I build_rcog_gtg.py <batch_dir> <out_dir> --only 37a [--dry]` (sans `--only`, les 9 guidelines du lot RCOG) | PDF rcog.org.uk, `_scores_obst_batch/` |
| Sources des scores d'Hawae Assist : position statement RCOG GTG 37a (annexe I amendée, doses d'HBPM), FIGO RCIU 2021, Payne miniPIERS 2014, OMS TRS 894 (classes d'IMC) | `python -P -E build_scores_obst_batch.py <batch_dir> <out_dir> [--dry]` | PDF rcog.org.uk / iris.who.int, XML Europe PMC, `_scores_obst_batch/` |
| PDF déposés le 04/12/2026 : RCOG GTG 27a 2026, 27b (version BJOG), 43, 48 ; la 27a 2018 (remplacée) et le manuscrit 27b sont désactivés (`skip`) | `python -P -E parse_rcog_bjog.py gtgNN.pdf gtgNN.parsed.json` (27a, 48) → `python -P -E build_rcog_bjog_batch.py <batch_dir> <out_dir> [--dry] [--show] [--only …]` | PDF déposés, `_rcog_bjog_batch/` |
| Réseau de Périnatalité Occitanie : référentiel « Cardiopathie et grossesse » 2025 (chunks par page) | `python -P -E build_rpo_cardio.py <batch_dir> <out_dir> [--dry]` | PDF déposé, `_rpo_batch/` |
| Endocrine Society phéochromocytome 2014, hyperprolactinémie 2011 ; Pituitary Society 2023 | `python -P -E build_endo_batch.py <batch_dir> <out_dir> [--dry] [--show]` | PDF déposés, `_endo_batch/` |
| ACOG PB 213, ACOG/SMFM OCC 7, ACOG CO 811 (résumé), FIGO PAS 2018 partie 1 | `python -P -E build_acog_figo_batch3.py <batch_dir> <out_dir> [--dry] [--show]` | PDF déposés, `_acog_batch3/` |
| Sénologie (06/12/2026) : HAS 2014 dépistage du cancer du sein chez les femmes à haut risque (synthèse), note de cadrage HAS 2026 | `python -P -E build_senologie_batch.py <batch_dir> <out_dir> [--dry]` | PDF has-sante.fr, `_senologie_batch/` |
| Lacunes du moteur clinique (05/12/2026) : NICE NG133, CNGOF HPP 2014, CNGOF pertes de grossesse 2014 (extraction ciblée) | `python -P -E build_lacunes_batch.py <batch_dir> <out_dir> [--dry]` | PDF nice.org.uk / cngof.asso.fr / cngof.fr, `_lacunes_batch/` |
| ESGO pocket guidelines (grossesse 2025 ; adolescentes non épithéliaux) ; ILCOR NLS 2025 ; TIF 2025 ch. 1 et 7 | `python -P -E build_esgo_pockets.py …` ; `python -P -E build_ilcor_nls2025.py …` ; `python -P -E build_tif_2025.py …` (`<batch_dir> <out_dir> [--dry] [--show]`) | PDF déposés, `_lot4_batch/` |

**Dépendances d'ordre** : un script `build_*` principal réécrit toutes les lignes de son document. Il faut donc
toujours relancer ensuite les scripts `verify_*` / `build_*_tables` / `build_*_boxes` / `add_divergences_*` de la
même ligne du tableau. Les arguments de chaque script sont dans sa docstring (`Usage:`).

Ressources versionnées : transcriptions d'images (`*_transcription.txt`), mesures de couleurs ESGO
(`scripts/clinical_kb/esgo_fig3/`), outil de rendu PDF Windows (`scripts/clinical_kb/tools/render_pdf_page.ps1`).

## 5. Méthodes de vérification utilisées (à réutiliser)

- **Texte** : comparaison normalisée (minuscules, lettres et chiffres seuls) avec la couche texte du PDF éditeur ;
  seuls les appels de note en exposant et les numéros de référence collés sont tolérés.
- **Cotation** : relue dans le PDF juste avant ou après l'énoncé (ATA « Low Conditional », ESC « I C », ESGO « (IV, B) »).
- **Tableaux** : pdfplumber pour la grille ; chaque cellule retrouvée dans le texte brut de sa page, et les cellules
  d'une ligne dans l'ordre gauche → droite (recherche séquentielle, pour gérer les textes répétés).
- **Information codée par la couleur ou un pictogramme** (ESGO Figure 3, ESC Tableau 13) : page rendue en image,
  couleur dominante mesurée par case, sens donné par la légende imprimée ; classement repris du texte de l'éditeur
  quand il existe.
- **Témoin négatif obligatoire** pour tout nouveau contrôle : altérer une copie (chiffre, cotation, colonne) et
  vérifier que le contrôle la rejette. Ne jamais tester sur les vraies données : copier dans le scratchpad.
- **Contrôle qualité global** après chaque modification : 33 champs présents, aucun doublon d'ID (recommandations
  et chunks), chaque recommandation couverte par un chunk, aucun ID orphelin, `source_page` partout, aucun
  pied de page ou filigrane recopié (« notice-of-rights », « Downloaded from »), taille de chunk < ~3 700 caractères.

## 6. Pièges techniques connus

- **Fichiers téléchargés** : les lire avec `python -I` (n'importe pas de code depuis le dossier courant), sauf
  quand pdfplumber est nécessaire. pdfplumber est dans le site-packages utilisateur : utiliser alors `python -P -E`.
- **Heredocs bash + regex** : les antislashs (`\1`, `\s`, `\f`) y sont souvent altérés (on a obtenu des caractères
  `\x01` ou un saut de page littéral dans le code). Pour modifier un script, utiliser l'outil Edit, ou bien
  `chr(92)` / `lambda m: m.group(1)` au lieu d'une référence arrière. Après modification, chercher `\x01` dans
  `scripts/clinical_kb/*.py`.
- `pdftotext` installé = **xpdf 4.06** (pas de `-bbox`). En mode `-layout`, il perd parfois une lettre doublée
  (« wil », « suficient ») et décale des colonnes ; en mode `-raw`, il colle parfois des mots (« emergenciesduring »).
  Toujours croiser les deux.
- Ligatures `ﬁ`/`ﬂ` à normaliser ; tirets conditionnels `­` à supprimer après avoir rejoint les lignes.
- Les rendus PNG de `render_pdf_page.ps1` ont une largeur dépendant de l'échelle d'affichage : lire la taille réelle
  de l'image, ne pas supposer la largeur demandée.
- Sites éditeurs (OUP, SAGE, Taylor & Francis, Lancet, imsociety.org) : vérification anti-robot. **Ne jamais la
  contourner** ; chercher une copie en libre accès (PMC, dépôt institutionnel, société savante, NHS) et en vérifier
  l'authenticité (DOI et pagination imprimés, SHA-256 consigné).

## 7. Sources

Les PDF, XML, pages HTML et fichiers de travail (textes extraits, rendus d'images, transcriptions) sont archivés dans
`data/clinical_kb/sources/<ID document>/` (s1_ = 1re session, s2_ = 2e session) ; `MANIFEST.json` liste chaque fichier
avec son SHA-256. Les URL d'origine et les empreintes des documents principaux sont aussi dans `source_documents.jsonl`.
Licences : détenues par le projet pour les 13 documents (voir `clinical_review.json`).

## 8. État au 16/11/2026 et suite

- Validation clinique globale de la base donnée le 22/11/2026 (clinical_review.json : décision + « validations », licences étendues aux
  128 documents) ; statuts d'extraction inchangés.
  Chunks SFAR (tableau partie 6) et pages ANSM à encadrés relus sur le PDF par le relecteur (22/11/2026) : décision « structure
  validée par le relecteur clinique » ; préfixes reconnus par le moteur dans `REVIEWED_PREFIXES` (clinical.py).
- Utilisateur : gynécologue-obstétricien, responsable de la validation clinique ; licences des 13 sources détenues par
  le projet (consigné dans `clinical_review.json`). Ne pas redemander ces autorisations.
- 8 746 recommandations (8 675 VERIFIED, 71 PARTIALLY_VERIFIED), 3 367 chunks, 178 documents, 168 fiches sur 169 couvertes (05/12/2026) (recommandations, chunks et liens déclarés par les documents) ;
  85 entrées dans `failed_extractions.jsonl` (NOT_FOUND : CNGOF diabète gestationnel, syphilis 2025, urgences vitales 2025 ;
  figures et tableaux non transcrits ; 17 arbres du CFE cytologie anormale : PARTIALLY_VERIFIED + structure validée
  cliniquement le 19/11/2026, clinical_review.json).
- Sources archivées dans `data/clinical_kb/sources/` (201 fichiers, `MANIFEST.json` avec SHA-256) : relancer les scripts
  depuis ces copies, plus depuis les dossiers temporaires.
- Moteur : couche clinique intégrée ; évaluation clinique 254/254 ; 174 tests OK (05/12/2026, après le lot « lacunes » ; lexique : « fenêtre » -> gate, window). Après toute modification de
  `clinical.py`, `service.py` ou du lexique : `python -W ignore -m unittest discover -s tests` et `python scripts/eval_clinical.py`.
- Extension en cours : 1 fiche(s) encore sans contenu clinique (GY-06 : hirsutisme et HCS, documents reçus non utilisables). Documents à déposer par l'utilisateur (RCOG BJOG, ACOG, FIGO, CNGOF) : liste dans `data/clinical_kb/a_deposer/A_DEPOSER.md`. Sources en libre accès restantes : voir les sections « libre accès lot n° 4 », « sources françaises lot n° 1 », « lot n° 5 », « lot n° 6 » et « sources françaises lot n° 2 » du rapport.
  - RCOG : fait (9 GTG + 37a + GTG 27a, 27b, 43, 48 déposées le 04/12/2026). Les autres GTG publiées dans BJOG (17, 20a, 20b, 21, 31,
    38, 42, 52, 55, 64, 69) sont derrière l'anti-robot Wiley : attendre que l'utilisateur dépose les PDF.
  - Dépôt du 04/12/2026 intégré (voir le rapport) ; reportés : Carel 2009 (GnRH) et 6 pocket guidelines ESGO (compléments).
  - CNGOF : fait (10 RPC + 17 arbres du CFE cytologie anormale ; structure validée par l'utilisateur le 19/11/2026, statut
    d'extraction inchangé selon la règle de clinical_review.json). Restent : syphilis 2025 et urgences vitales 2025 (NOT_FOUND).
  - OMS/FIGO lot 1 : fait (syphilis 2016, HBV 2020, FIGO Cancer Reports). OMS lot 2 fait (anémie 2024, IST 2021, abortion care 2022).
    ACOG (21 docs, membres + anti-robot LWW ; PB 213, OCC 7 et CO 811 reçus et intégrés le 04/12/2026, CO 760 retiré),
    FIGO PAS 2018 (partie 1 intégrée ; parties suivantes à déposer) et FIGO FGR 2021 : INACCESSIBLE, attendre les PDF de l'utilisateur.
  - ESHRE : fait (RPL 2022 complète [PDF eshre.eu ; article HRO gardé en chunks de comparaison], endométriose 2022, IOP 2024, infertilité inexpliquée 2023, RIF 2023,
    add-ons 2023, préservation de fertilité 2020, infections virales 2021) + SOPK international 2023, via XML Europe PMC
    (`_eshre_batch/`). Lot 2 fait (don 2022, mosaïcisme 2022, PGT 2020 en sections,
    psychosocial 2015, terminologie GEU 2020, classification 2013). OMS lot 3 fait (11 guidelines). OMS lot 4 fait (GDM 2013, sepsis 2017,
    HPV 2022, fistules 2006/2018, near-miss 2011, liste de contrôle 2015). OMS col 2021 + 2026 fait (section 4 lue en texte, pas le tableau
    à 2 colonnes). OMS lot 5 fait (VIH 2021, paludisme 2026, TB 2024/2026 : volets
    grossesse + énoncés généraux adultes VIH/TB, marqués « Énoncé général » ; règles dans le rapport). Restent OMS : SAGE ; ARNm HPV 2021 et dual-stain 2024 (seulement résumés).
  - Piège XML JATS : listes « simple » sans puce (ne pas ajouter « • ») ; symboles GRADE ⊕ ou ⨁ selon l'éditeur.
- Figures en image : transcrire puis contrôler par l'OCR Windows (mots dans les deux sens, nombres identiques), trancher
  chaque désaccord sur une vignette, tester un témoin négatif ; les branches n'ont qu'un lecteur → PARTIALLY_VERIFIED ; la
  validation clinique s'ajoute dans clinical_review.json (ids explicites) sans changer le statut ; le moteur l'affiche
  (gabarit `rec_reviewed`, texte fixe : une valeur insérée dans un gabarit est rejetée par le contrôle d'ancrage).
- Pièges moteur : bonus d'expression sans les mots vides français (PHRASE_SKIP, clinical.py) ;
  questions de type intitulé (« définition de … ») orientées vers les fiches du référentiel (voulu).
- Pièges moteur : un champ vide doit avoir son propre gabarit fixe (`rec_grade_none`, `rec_level_none`) ; un mot du lexique
  trop général (« arrêt ») fait régresser d'autres questions : relancer toute l'évaluation après chaque ajout.
- Pièges HAS (PDF à tableaux de recommandations) : grade = couleur de la cellule ET lettre imprimée ; filtrer les caractères
  d'une ligne de tableau AVANT de rogner la page (pdfplumber rogne les boîtes d'une ligne voisine et les garde) ; puces Wingdings 2
  en corps 7 (ne pas les filtrer avec les appels de note) ; intertitres sur 3 niveaux (17, 14, 12 pt) ; PDF HAS anciens derrière
  la connexion au portail (toxoplasmose 2009) : INACCESSIBLE. SFAR : tableaux à cellules fusionnées → chunks PARTIALLY_VERIFIED.
- Pièges SPILF (article Elsevier en 2 colonnes) : encadrés repérés par leurs filets (lines verticales appariées) ; lignes en petit
  corps (< 9 pt) = notes et légendes, mais les exposants « 1re », « 2e » sont aussi en petit corps (les recoller, pas les supprimer) ;
  β de MathematicalPi-One lu « (cid:2) » ; intertitres de niveau 2-4 en italique. Lexique : « bandelette » = bandelette sous-urétrale,
  utiliser « bandelette urinaire » pour la BU.
- Pièges XML à tableaux de recommandations (lot 6) : compter les cellules de force avec ElementTree (une cellule n'est pas
  toujours en gras) ; une cellule de consensus imprimée une fois vaut pour le bloc ; une ligne « *… » est une note.
- Pièges fiches HAS (FR lot 2) : polices nommées F1/F2/F3 (graisse donnée par la liste `bold` du document) ; puces en zone
  privée (U+F0E8 ➔, U+F0B7 •) lues sur rendu ; exposants : lettres recollées, chiffres = appels de note sauf « 2 » après « /m ».
- Pièges documents réglementaires (ANSM) : mise en page en encadrés/schémas → chunks par page, texte pdftotext -raw (pdfplumber
  fusionne les colonnes), contrôle mot à mot contre pdfplumber, pages complexes PARTIALLY_VERIFIED. reCAPTCHA (TIF, NCBI Bookshelf)
  (ne pas contourner) ; ACR : les tableaux « Ratings & Appendix » sont publics (GetAppendix?TopicId=…).
- Pièges des PDF déposés (04/12/2026) : filigranes de téléchargement en texte vertical (Wiley x > 560 pt ; OUP en police ArialMT) à exclure
  par géométrie ; cotations en polices symboles à lire glyphe par glyphe et à vérifier sur le rendu (Endocrine Society : « Q » = ⊕,
  « E » = ○ ; codes cid différents d'un PDF à l'autre) ; espaces parasites superposés au glyphe suivant (BJOG 2022) ; manuscrits à
  lignes numérotées (RCOG 27b, ILCOR) ; énoncés coupés par un saut de colonne ou de page → contrôle ligne par ligne (témoin négatif
  fait) ; fichiers reçus à identifier avant intégration (diapositives de congrès, avis de retrait, article de recherche, doublons).
- Document remplacé par une nouvelle édition : le moteur ignore le statut « remplacée » → retirer l'ancienne édition de la base
  active (option `skip` du script) plutôt que la laisser servie sans avertissement (GTG 27a 2018 → 2026, 05/12/2026).
- Pièges libre accès (suite) : un article PMC hors du sous-ensemble en libre accès n'a pas de XML (Europe PMC 500, OAI
  « cannotDisseminateFormat ») : INACCESSIBLE, demander le PDF ; RCOG GTG 30, 61, 66 archivées (remplacées par BSH / BASHH).
- Pièges moteur : un champ vide affiché « None » ou une valeur insérée dans un gabarit fait bloquer la réponse par le
  contrôle d'ancrage ; seuil de couverture comparé arrondi (0,5999…).
- Pièges OMS lot 3 : tableaux sans filets → géométrie avec bornes lues sur chaque page (pages paires/impaires),
  appels de note collés au mot dans pdftotext, coupures « recom- mended » / « pre- eclampsia » tranchées par fréquence.
- Pièges OMS lot 4 : Relevé épidémiologique bilingue (colonne anglaise x < 289) ; caractères de contrôle (\x07) et puces
  en zone privée (U+F0B7, U+F09F) dans pdftotext ; un titre pleine largeur bloque la recherche de gouttière (borner en y) ;
  coupures de fin de ligne : compter les formes hors coupure, sinon recoller sauf après un préfixe usuel (non-, pre-…).
- Pièges OMS lot 5 : pdfplumber ne lit pas le texte des pages de la guideline paludisme (vérifier avec pypdfium2) ; liste de
  navigation imprimée en marge à retirer ; appels de note à la taille du texte (« HIVb ») ; cellules VIH contenant deux énoncés.
- Pièges libre accès : PDF ISUOG = exemplaire Wiley avec filigrane de téléchargement (à exclure) ; ESGO (IJGC) : traits d'union
  conditionnels (U+00AD) qui font insérer des espaces par pdfplumber, en-tête de page à cheval sur les colonnes, intertitres en petites
  capitales ; certificat TLS expiré sur le site de l'EASL (ne pas désactiver la vérification) ; ASH (Blood Adv) : signes de
  comparaison en police symbole mal codés (« < » lu « , », « ≥ » lu « $ »…) : table par police lue sur le rendu, remplacement
  caractère par caractère via pdfplumber ; ISUOG : tableau au milieu d'une phrase (ses puces ne sont pas des débuts de paragraphe).
- Pièges OMS/PMC : IRIS (DSpace 7) → API `server/api/discover/search/objects?query=<ISBN>` puis bundles ORIGINAL ; le PDF PMC
  (`/pdf/`) est une page à défi « proof-of-work » : ne pas contourner ; les questions qui citent une société (« FIGO ») vont au
  référentiel des sources (comportement voulu).
- Pièges CNGOF/GOFS : accents en glyphes séparés (reconstruire avec `pdf_text_gofs.py`) ; µ des polices symboles lu « m »
  par tous les extracteurs (table `SYMBOL` lue sur le rendu des pages : toute nouvelle police symbole doit être vérifiée de
  même avant usage) ; filigrane nominatif de l'éditeur à ne jamais recopier ; encadrés GRADE avec coquilles de la source.
- Pièges RCOG : le grade est centré sur le bloc, pas sur sa première ligne ; une même recommandation peut figurer mot pour mot
  dans deux sections (garder les deux) ; les encadrés modifiés après publication (GTG 34, déc. 2025) sont superposés.
  Contrôle des grades : comparer, page par page, les lettres isolées de pdftotext.
- Suite possible : plongements denses (point d'extension `dense_embedder`), meilleur départage des recommandations
  quasi ex aequo, tableaux ESC 7-10 et 12, nouvelles comparaisons entre sociétés, interface web.
- Langue : rapports et échanges en français ; textes de recommandations conservés dans leur langue d'origine.

## 9. Moteur clinique déterministe (05/12/2026)

- Commandes : `PYTHONPATH=src python -m hawaemd_rag.engine check | test-rules | assess cas.json | coverage --out
  docs/clinical_engine/COUVERTURE.md | serve`. Tests : `tests/test_engine.py` (162 tests, < 15 s).
- **Ancrage des seuils** : tout seuil numérique d'une règle (`data/clinical_engine/rules/*.json`) porte un `anchor` qui
  doit figurer mot pour mot dans une recommandation ou un chunk VERIFIED cité et contenir le nombre ; sinon la règle est
  refusée au chargement (milliers à la française « 1 500 » reconnus). Ne jamais ajouter un seuil ou une dose sans source de la base.
- Tables de scores (`engine/scores.py`) contrôlées contre le texte des chunks au démarrage ; le validateur
  (`engine/validator.py`) relit les tables dans ce texte et refait les calculs : ne pas lui faire réutiliser les tables
  du moteur.
- Statut : Bologne et POSEIDON validés par le relecteur le 05/12/2026 (registre `scores.REGISTRY`, signature = empreinte
  `score_sha256` du code et des tables : modifier `bologna`, `poseidon` ou leurs tables annule la validation ; ne jamais
  recalculer l'empreinte sans nouvelle validation du relecteur). Les 15 règles, les 4 autres scores et la présentation DDX ont été validés le même jour (validation globale :
  `VALIDATION_ET_FEUILLE_DE_ROUTE.md`). Toute nouvelle règle ou modification repart en `pending_validation`. Seul le relecteur clinique signe
  (`sign-rule <ID> --reviewer …`) ; une modification après signature annule la validation. Ne jamais signer à sa place.
- Donnée absente = `not_documented`, jamais négative ; logique trivalente ; une recommandation médicamenteuse sans
  contre-indication documentée est suspendue (`blocked`), pas masquée ; une urgence n'est jamais masquée.
- Posologies (décision du relecteur, 09/12/2026) : affichées seulement si une source VERIFIED les imprime, citées mot pour
  mot avec leur source (registre `data/clinical_engine/dosing/`, `engine/dosing.py`, signature `sign-rule DOSE-…`) ; jamais
  calculées ni adaptées ; masquées tant que la recommandation est suspendue ; les messages des règles restent sans dose.
- Après toute modification d'une recommandation citée par une règle : relancer `check` puis `test-rules`.
- Questions ouvertes pour le relecteur et lacunes : `docs/clinical_engine/VALIDATION_ET_FEUILLE_DE_ROUTE.md`.
- Architecture cible (phase 2) : `docs/clinical_engine/ARCHITECTURE_CIBLE.md`. Contrats : `engine/contracts.py`
  (schémas du cas, de l'observation, de la règle et de l'évaluation, vérifiés à l'exécution ; protocoles des composants
  à brancher). Après modification d'un schéma : `python -m hawaemd_rag.engine schemas` (export dans
  `docs/clinical_engine/schemas/`, contrôlé par les tests). Une observation `provenance: "llm_extraction"` n'entre dans
  le moteur qu'avec `confirmed_by_clinician: true`.
- Noyau (phase 3) : `depends_on` / `conflicts_with` / `supersedes` / `action_branches`, opérateurs `observed_within`,
  `rising`, `falling` ; `history <ID>`, `assess --rules-rev <commit>` ; non-régression `regression` (relire le diff avant
  `regression --update`) ; activation dynamique des scores (`SCORE_TRIGGERS`).
- Diagnostic différentiel : `engine/differential.py`, `data/clinical_engine/presentations/*.json` ; libellés d'éléments
  ancrés mot pour mot dans leur source, hypothèse « à ne pas manquer » jamais écartée, citation de garde obligatoire ;
  signature `sign-rule DDX-…`. Ne jamais ajouter une hypothèse ou un élément sans source VERIFIED.
- Politique de preuves : `data/clinical_engine/evidence_policy.json` (HAS / CNGOF, autres français, Europe, international,
  autres nationaux dont Tunisie : ordre entièrement décidé par le relecteur le 05/12/2026) ; `engine/evidence.py` ordonne les citations sans en retirer aucune.
- `schema.check` (partagé avec le RAG) accepte aussi number, maximum, maxLength et additionalProperties: false.
