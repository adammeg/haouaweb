# HawaeMD RAG — moteur de recherche documentaire médical, ancré dans un seul document

Ce moteur répond **uniquement** à partir du PDF « Référentiel des pathologies et des sociétés savantes sources du RAG »
(version 1.0, 27 octobre 2026, 42 pages). Il n'utilise aucune autre source, aucun modèle de langage par défaut, aucune
connaissance extérieure. Quand le document ne contient pas l'information, il le dit et s'abstient.

## 1. Ce que le moteur sait faire, et ce qu'il ne fait pas

**Ce que contient le PDF** : 169 pathologies (obstétrique, gynécologie, oncologie gynécologique et sénologie, PMA,
échographie), et pour chacune les sociétés savantes sources, les documents à consulter, un périmètre et une priorité ;
un glossaire de 162 sociétés et organismes ; les règles de version, de hiérarchie des sources, de métadonnées et de
licences (annexes A à F).

**Ce que le PDF ne contient pas** : aucun contenu clinique. Il le dit lui-même (p. 4) : « Ce document ne contient aucune
recommandation clinique et n'a pas vocation à remplacer la lecture des documents sources. »

**Conséquence** : le moteur répond à des questions du type *quelle société savante, quels documents, quelle priorité,
quelle version privilégier, que signifie tel sigle, quelles règles de licence*. Il ne répond pas à *quelle dose*,
*quel traitement*, *quels critères*. Face à une question clinique, il renvoie la fiche du référentiel (sociétés et
documents à consulter) accompagnée d'une mention de périmètre, sans jamais donner de dose ni de conduite à tenir.

**Mise à jour du 16/11/2026 — base clinique** : les recommandations elles-mêmes (13 documents 2025-2026 de l'annexe A,
licences détenues par le projet) sont désormais ingérées dans `data/clinical_kb/updates_2025_2026/`. Le moteur y répond
aux questions cliniques en **citant les recommandations telles que publiées**, avec le même contrôle d'ancrage. Le
comportement ci-dessus reste celui du mode `--referentiel-seul`. Voir le § 9.

## 2. Garanties contre l'hallucination

| Mécanisme | Effet |
|---|---|
| Réponses **extractives** par gabarits | Le moteur recopie des champs du document (titres, sigles, documents, pages). Il ne rédige pas librement. |
| **Contrôle d'ancrage** sur chaque réponse | Chaque mot de la réponse doit provenir des preuves citées ou d'un gabarit fixe. Sinon la réponse est bloquée et remplacée par une abstention. |
| **Abstention explicite** | « Je ne trouve pas cette information dans le document… », avec les termes de la question absents du document. |
| **Citations vérifiables** | Chaque réponse porte l'identifiant, la page, le champ et la citation exacte, retrouvable dans le PDF. |
| **Mention de périmètre clinique** | Toute question clinique reçoit la phrase du document sur l'absence de contenu clinique, et aucune dose n'est jamais produite. |
| **LLM facultatif, désactivé par défaut** | S'il est branché, sa sortie doit passer `verify_llm_answer` (identifiants existants, citations exactes, nombres et sigles présents dans les preuves, aucun mot de contenu hors source). Sinon repli sur la réponse extractive. |
| **Alias facultatifs, désactivés par défaut** | Un fichier d'abréviations (GEU, MAP, RCIU…) peut aider la recherche. Toute réponse qui l'utilise le signale : « Terme interprété (alias configuré, hors document) ». |

## 3. Installation

- Python (testé avec 3.13).
- `pip install -r requirements.txt` : `pdfplumber` n'est nécessaire que pour **construire** la base à partir du PDF.
  Répondre aux questions n'utilise que la bibliothèque standard.
- La validation compare l'extraction à une seconde extraction indépendante (`pdftotext` de poppler si présent,
  sinon `pypdf`).

## 4. Utilisation

Depuis la racine du projet :

```bash
# 1. Construire la base depuis le PDF et la valider (écrit data/kb/ et reports/validation_ingestion.json)
PYTHONPATH=src python3 -m hawaemd_rag build

# 2. Poser une question
PYTHONPATH=src python3 -m hawaemd_rag ask "Quelle société savante pour le diabète gestationnel ?"
PYTHONPATH=src python3 -m hawaemd_rag ask "OB-20" --json

# 3. Démarrer l'API HTTP locale (bibliothèque standard)
PYTHONPATH=src python3 -m hawaemd_rag serve --port 8765
curl -s localhost:8765/ask -d '{"question": "Quels documents pour la prééclampsie ?"}'
curl -s localhost:8765/entries/OB-20
curl -s localhost:8765/societies/ESHRE
curl -s localhost:8765/stats

# 4. Évaluer et tester
PYTHONPATH=src python3 -m hawaemd_rag eval                                           # jeu de référence
PYTHONPATH=src python3 -m hawaemd_rag eval --golden tests/heldout_questions.json     # jeu hors réglage
python3 -W ignore -m unittest discover -s tests                                      # 75 tests
```

En Python :

```python
import sys; sys.path.insert(0, "src")
from hawaemd_rag.service import RagService

svc = RagService.from_dir("data/kb")
r = svc.ask("Quelles sociétés tunisiennes sont citées ?")
r["text"]          # réponse prête à afficher
r["status"]        # "ok", "abstain" ou "out_of_scope"
r["citations"]     # [{ref_id, kind, page, field, quote}, ...]
r["guardrails"]    # {"grounded": True, "ungrounded_tokens": [], ...}
```

Types de questions comprises : source d'une pathologie, documents à consulter, priorité, fiche par identifiant
(OB-20), section (OB-D), partie (« en PMA »), définition d'un sigle, pathologies couvertes par une société,
sociétés par portée (« tunisiennes », « françaises »), sigle non défini (« GEU »), version à privilégier, légende (▲ ●, P1 P2 P3), licences,
métadonnées, sources transversales, dénombrements, listes filtrées, questions à plusieurs sujets, questions en anglais.
Des exemples réels figurent dans `examples/exemples_questions_reponses.md`.

**Alias facultatifs** : copier `data/aliases.example.json` vers `data/kb/aliases.json` pour que « GEU » soit lu comme
« grossesse extra-utérine ». Ces correspondances sont les vôtres, pas celles du document, et chaque réponse qui s'en
sert l'indique. Vérifiez-les avant usage.

**LLM facultatif** : `RagService(kb, llm=OpenAICompatLLM(base_url, model))` puis `svc.ask(q, use_llm=True)`.
Prévu pour un serveur compatible OpenAI (Ollama, llama.cpp, vLLM) ; ici, il n'a été testé qu'avec un faux serveur local.
Non utilisé par défaut.

## 5. Données produites (`data/kb/`)

| Fichier | Contenu |
|---|---|
| `pathologies.jsonl` | 169 fiches : id, titre, périmètre, sources principales et complémentaires, documents (texte, texte brut, ▲/●), priorité, page, section, partie |
| `societes.jsonl` | 162 sociétés : sigle, dénomination, portée, usage, page |
| `sections.jsonl` | 22 sections : code, titre, sociétés pivots, effectif, page |
| `versions.jsonl` | 25 règles de l'annexe A : thème, ancienne référence, référence à privilégier, statut |
| `metadonnees.jsonl` | 18 champs de métadonnées de l'annexe C |
| `sources_transversales.jsonl` | 12 sources de l'annexe E |
| `notes.jsonl` | 42 notes et encadrés (objet, mode d'emploi, légende, licences…) |
| `chunks.jsonl` | 450 unités de recherche |
| `schema_pathologie.json`, `manifest.json` | schémas JSON ; effectifs, empreinte SHA-256 de la source, rapport de validation |

## 6. Validation et résultats mesurés

Le détail complet figure dans `reports/RAPPORT_QUALITE.md`.

- **Ingestion** : 169 pathologies et 162 sociétés extraites, soit les effectifs que le document déclare lui-même ;
  **57 contrôles, 0 erreur, 3 avertissements**. Chaque champ extrait est retrouvé tel quel dans une seconde extraction
  indépendante du PDF ; aucun mot des tableaux n'est omis ni mal affecté. Des tests de mutation vérifient que le
  validateur détecte une fiche supprimée, un titre altéré, une priorité modifiée, un document inventé.
- **Jeu de référence** : 126 questions, 126 réussies. Il a servi au réglage, il mesure l'absence de régression.
- **Jeu hors réglage** : 53 questions rédigées après le réglage, **50 réussies (94,3 %)**. Les 3 échecs sont des
  abstentions, jamais une réponse fausse : « kystes de l'ovaire » (le document écrit « kystes ovariens »), « lactation et
  sein douloureux », « posologie du méthotrexate dans la GEU » (le document n'explicite jamais le sigle « GEU »).
- **Robustesse** : 600 questions aléatoires, dont des mots étrangers au document : aucune erreur, et toutes les réponses
  passent le contrôle d'ancrage (une abstention ne reprend que les mots de la question).
- **Performances** (processeur seul) : ingestion du PDF environ 4 s, médiane de réponse environ 5 ms.

### Défauts relevés dans le PDF lui-même

Le validateur les signale ; le moteur ne les corrige pas et ne les masque pas.

1. **Marqueurs « ^ » résiduels** dans 4 lignes de documents : GY-16 (p. 19, deux lignes), PM-03 (p. 27), PM-13 (p. 28).
   Le texte nettoyé est dans `text`, le texte brut dans `text_raw`, avec `anomaly: residual_caret`.
2. **« ACR » non défini** dans le glossaire : il apparaît parmi les sociétés pivots de ON-B et EC et en tête de 9 lignes
   de documents, alors que le glossaire définit « ACRad » et « ACRheum ». Le moteur répond « n'est pas défini dans le
   glossaire du document » et liste ces 9 documents.
3. **Page 23 sans contenu.**

## 7. Limites connues

- **Aucun contenu clinique** : voir le paragraphe 1.
- **Vocabulaire du document uniquement** : un synonyme absent du PDF (« kystes de l'ovaire » pour « kystes ovariens »)
  n'est pas compris sans fichier d'alias ; le moteur s'abstient, il ne devine pas.
- **Sigles que le document n'explicite jamais** : le PDF emploie des sigles sans les définir (GEU, HPP, RCIU, THM, SAPL…).
  Le moteur ne devine pas leur sens. Il répond que le sigle n'est défini ni au glossaire ni dans un titre de fiche, et
  cite les passages où le document l'emploie. Les sigles doivent être saisis en majuscules. Pour qu'un sigle soit lu
  comme son développé, utilisez le fichier d'alias (§ 4) : il sort du cadre « document seul », et chaque réponse le signale.
- **Fiabilité des documents listés** : le moteur restitue ce que le PDF indique. Les documents marqués ● sont, d'après le
  PDF, « à reconfirmer » (version en vigueur, remplacement éventuel). Vérifiez-les à la source avant de les ingérer.
- **Portée des adjectifs** : « sociétés françaises pour la ménopause » ajoute à la fiche la liste des sociétés de portée
  « France » citées par cette fiche ; il ne supprime pas les autres sociétés de la fiche.
- **`src/hawaemd_rag/api_fastapi.py`** : enveloppe FastAPI facultative, non testée (FastAPI n'était pas installé dans
  l'environnement de construction). L'API livrée et testée est `serve` (bibliothèque standard).
- **Plongements vectoriels** : un point d'extension existe (`dense_embedder`), il n'est pas branché par défaut. La
  recherche combine BM25 pondéré par champ et similarité de n-grammes de caractères.

## 8. Structure du projet

```
src/hawaemd_rag/    ingest (PDF -> JSON), validate, kb, index (BM25 + n-grammes), intents, answer, grounding,
                    llm (facultatif), service, server (HTTP), cli, evalrun, schema, textnorm, pdfgeom
data/source/        le PDF source
data/kb/            la base JSONL produite par `build`
tests/              75 tests, jeu de référence et jeu hors réglage (JSON), générateurs make_golden.py / make_heldout.py
reports/            validation_ingestion.json, evaluation_*.json, RAPPORT_QUALITE.md
scripts/            benchmark.py, make_report.py, make_examples.py
examples/           exemples réels de questions et de réponses
```

Régénérer le rapport et les exemples après un nouveau `build` :
`python3 scripts/make_report.py && python3 scripts/make_examples.py`.

## 9. Base clinique : recommandations 2025-2026

**Contenu** (`data/clinical_kb/updates_2025_2026/`, au 05/12/2026) : 8 746 recommandations et 3 367 chunks issus de 178 documents, couvrant 168 fiches du référentiel sur 169 (OMS syphilis 2016 et hépatite B 2020 ; FIGO Cancer Reports 2025 vulve, vagin, maladie trophoblastique et stadification 2026, OMS anémie 2024, IST 2021, Abortion care 2022 et 11 guidelines OMS de santé maternelle et périnatale, violences et mutilations (lot 3), 7 documents OMS du lot 4 (diabète gestationnel 2013, sepsis maternel 2017, vaccins HPV 2022, fistules 2006 et 2018, near-miss 2011, liste de contrôle pour l'accouchement 2015), dépistage et traitement des lésions précancéreuses du col (OMS 2021 et génotypage HPV 2026), volets grossesse et allaitement des guidelines OMS VIH 2021, paludisme 2026 et tuberculose 2024/2026 (plus les énoncés généraux adultes VIH et tuberculose), 6 recommandations en libre accès (ISUOG IRM fœtale 2023, EULAR lupus/SAPL 2017, WPATH SOC-8, syndrome de Turner 2024, MUSA 2022, SAGES cœlioscopie et grossesse 2024), HAS dépistage du CMV 2025, ISUOG 11-14 SA 2023, ESGO sarcomes utérins 2024, ISUOG cœur fœtal 2023, système nerveux central 2020-2021, 3e trimestre 2024, Doppler 2021, ASH von Willebrand 2021, ESCEO/IOF ostéoporose 2019, consensus de Manchester (syndrome de Lynch) 2019, ESHG dépistage des porteurs 2016, CDC IST 2021, HAS arrêt du tabac 2014, RFE SFAR-SPILF antibioprophylaxie 2024, RCOG IMG pour anomalie fœtale 2010, SPILF infections urinaires 2018, EAU infections urologiques 2026, guideline lichen scléreux 2026, BSGE/ESGE hystéroscopie 2016, HAS obésité de la femme 2025, HAS stérilisation à visée contraceptive (2013, mise à jour 2019), guide ANSM valproate 2025 (chunks), ACR Appropriateness Criteria douleur pelvienne aiguë et douleur mammaire, 17 documents ESHRE (dont la guideline complète des fausses couches à répétition 2022, le don, le PGT, le guide psychosocial 2015, la terminologie de la GEU et la classification ESHRE/ESGE des malformations), et la guideline internationale SOPK 2023 compris) (dont les 17 arbres décisionnels du CFE CNGOF 2025 sur la cytologie cervico-utérine anormale, structure validée cliniquement). Ce sont les 13 documents de l'annexe A, plus 12 guidelines NICE citées par le référentiel : NG126 GEU et fausse couche, NG25 prématurité, NG235 travail, NG207 déclenchement, NG229 monitoring fœtal, NG192 césarienne, NG88 ménorragies, NG123 incontinence et prolapsus, NG73 endométriose, NG201 suivi de grossesse, CG192 santé mentale périnatale, NG194 post-partum. S'y ajoutent 9 Green-top Guidelines RCOG : GTG 13 varicelle, 29 déchirures périnéales, 34 et 62 masses ovariennes, 41 douleur pelvienne chronique, 50 procidence du cordon, 53 mutilations sexuelles, 63 hémorragie antepartum, 67 hyperplasie de l'endomètre. Et 10 RPC du CNGOF ou de la HAS : dystocie des épaules 2015, RCIU 2013, siège 2020, prévention périnéale 2018, contraception 2018, infections génitales hautes 2018, examen pelvien 2023, mort fœtale 2024, femmes ménopausées 2021, imagerie de l'endométriose 2025 (HAS). Les 13 documents de l'annexe A sont
(ESHRE stimulation ovarienne et laboratoires de FIV, NICE NG257 et NG23, OMS infertilité, CNGOF-SFD diabète antérieur à
la grossesse, CNGOF col, ISUOG jumeaux et 20 + 2 plans, ESC cardiopathies et grossesse, ATA thyroïde et grossesse, ESGO
endomètre, IMS ménopause). Chaque recommandation garde sa force et son niveau de preuve **séparés**, sa source, sa page,
son statut d'extraction (1 731 VERIFIED, 5 PARTIALLY_VERIFIED) et les divergences enregistrées entre sociétés. Le détail
des extractions et de leurs vérifications est dans `extraction_report.md` ; les sources sont archivées dans
`data/clinical_kb/sources/` (avec `MANIFEST.json` et leurs SHA-256).

**Utilisation** : la base clinique est active par défaut dans `ask`, `serve` et `stats`.

```bash
PYTHONPATH=src python -m hawaemd_rag ask "Quelle dose d'aspirine pour prévenir la prééclampsie ?"
PYTHONPATH=src python -m hawaemd_rag ask "OB-20" --referentiel-seul          # référentiel seul (comportement d'origine)
python scripts/eval_clinical.py                                              # évaluation de la couche clinique
```

En Python : `RagService.from_dir("data/kb", clinical_dir="data/clinical_kb/updates_2025_2026")`, puis
`svc.ask(question)` (ou `svc.ask(question, clinical=False)`). La réponse porte `intent = "clinical"`,
`clinical_sources`, `pathology_ids` et `guardrails.clinical_items`.

**Aiguillage** : une question sur les sources, documents, versions, sigles, licences ou une fiche (OB-20…) reste au
référentiel. Une question clinique reçoit les recommandations retrouvées, suivies de la fiche du référentiel
correspondante. Si aucune recommandation ne franchit la porte de confiance, le moteur le dit et retombe sur le
comportement du référentiel.

**Garanties** : réponse extractive, chaque recommandation est citée mot pour mot dans sa langue d'origine ; le texte
ajouté n'est que du gabarit fixe ; le contrôle d'ancrage s'applique à toute la réponse, et une réponse clinique non
ancrée est bloquée (test de falsification dans `tests/test_clinical.py`). Pour les 4 énoncés ESGO modifiés par l'éditeur,
la version publiée est affichée, le texte du manuscrit restant en note, conformément à la validation clinique consignée
dans `clinical_review.json`.

**Recherche en français** : la plupart des recommandations sont en anglais. Un lexique de recherche français → anglais
(`data/clinical_kb/retrieval_lexicon_fr_en.json`, environ 260 entrées) sert uniquement à retrouver les passages ; il
n'apparaît jamais dans une réponse. Les accords et pluriels sont reconnus, ainsi que l'inversion nom-adjectif.

**Résultats mesurés** (05/12/2026) : jeu clinique de 254 questions en français (`tests/clinical_questions.json`, réponses attendues tirées des données) : **254/254**, toutes les réponses ancrées. 83 tests unitaires passent.

**Limites** : recherche lexicale (pas de plongements) ; une question formulée avec un vocabulaire absent du lexique et
des recommandations peut ne rien retrouver, et le moteur s'abstient ; au plus 6 éléments par réponse ; les tableaux ESC
7-10 et 12, la figure 4 ESGO et les figures NG257 ne sont pas dans la base.

## 10. Moteur clinique déterministe (prototype ; contenu validé par le relecteur clinique le 05/12/2026)

Paquet `src/hawaemd_rag/engine/`, indépendant du RAG et du LLM : à partir d'observations datées d'une patiente (JSON), il
applique des règles et des scores dont chaque seuil est retrouvé mot pour mot dans une recommandation VERIFIED de la base
clinique, puis un validateur indépendant refait les calculs à partir du texte des sources. Il signale des critères, des
urgences, des données manquantes et des contradictions ; il ne pose pas de diagnostic et ne propose aucune dose.

```bash
PYTHONPATH=src python -m hawaemd_rag.engine check            # règles chargées, ancrage, tables des scores
PYTHONPATH=src python -m hawaemd_rag.engine assess examples/clinical_engine/cas_prééclampsie_sévère.json
PYTHONPATH=src python -m hawaemd_rag.engine serve --port 8766 # POST /engine/assess (+ routes RAG)
```

Couverture actuelle : 15 règles (dont 9 urgences et 2 alertes : HTA sévère, début de grossesse instable, suspicion de GEU, procidence, hémorragie anténatale, HPP, sepsis maternel, éclampsie, torsion d'annexe, SHO sévère et critique) et 6 scores (RCOG MTEV 2026, OMS IMC, miniPIERS, O-RADS, Bologne, POSEIDON), tous validés par le relecteur clinique
le 05/12/2026 (prototype : pas encore d'usage clinique réel, voir `docs/clinical_engine/SECURITE.md`). Documentation : `docs/clinical_engine/` (audit, architecture, sécurité, statut de
validation et feuille de route, couverture par fiche).
