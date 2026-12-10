# Rapport de qualité — HawaeMD RAG

## 1. Source ingérée

| Élément | Valeur |
|---|---|
| Document | Référentiel des pathologies et des sociétés savantes sources du RAG |
| Version / date indiquées par le document | 1.0 / 27 octobre 2026 |
| Fichier | `HawaeMD_Referentiel_Pathologies_Societes_Savantes_RAG.pdf` (42 pages) |
| Empreinte SHA-256 | `604af2c90a619a9bb9bd11a840da154c757c48bf61174f3d6b9681bce770832d` |

## 2. Effectifs extraits et effectifs déclarés par le document

| Élément | Extrait | Déclaré par le document |
|---|---:|---:|
| Pathologies (fiches) | 169 | 169 |
| Sociétés et organismes (glossaire) | 162 | 162 |
| Sections | 22 | 22 |
| Parties | 5 | 5 |
| Règles de version (annexe A) | 25 | — |
| Champs de métadonnées (annexe C) | 18 | — |
| Sources transversales (annexe E) | 12 | — |
| Notes et encadrés | 42 | — |
| Unités de recherche indexées | 450 | — |

## 3. Validation de l'ingestion

**Succès** — 57 contrôles, 0 erreur(s), 3 avertissement(s).

Principes : chaque effectif est comparé à celui que le document déclare lui-même (sommaire, couverture, légende, glossaire) ; chaque champ extrait est retrouvé tel quel dans une seconde extraction du texte, indépendante de la première ; aucun mot des tableaux n'est omis ni mal affecté.

| # | Gravité | Résultat | Contrôle |
|---:|---|---|---|
| 1 | erreur | réussi | effectif_pathologies = déclaré (sommaire) |
| 2 | erreur | réussi | effectif_pathologies = déclaré (couverture) |
| 3 | erreur | réussi | effectif_sociétés = déclaré (glossaire) |
| 4 | erreur | réussi | identifiants uniques |
| 5 | erreur | réussi | sociétés uniques |
| 6 | erreur | réussi | partie 1 : effectif et continuité des identifiants |
| 7 | erreur | réussi | partie 2 : effectif et continuité des identifiants |
| 8 | erreur | réussi | partie 3 : effectif et continuité des identifiants |
| 9 | erreur | réussi | partie 4 : effectif et continuité des identifiants |
| 10 | erreur | réussi | partie 5 : effectif et continuité des identifiants |
| 11 | erreur | réussi | sections : 22 au sommaire, toutes retrouvées |
| 12 | erreur | réussi | section OB-A : effectif et page de début |
| 13 | erreur | réussi | section OB-B : effectif et page de début |
| 14 | erreur | réussi | section OB-C : effectif et page de début |
| 15 | erreur | réussi | section OB-D : effectif et page de début |
| 16 | erreur | réussi | section OB-E : effectif et page de début |
| 17 | erreur | réussi | section OB-F : effectif et page de début |
| 18 | erreur | réussi | section OB-G : effectif et page de début |
| 19 | erreur | réussi | section OB-H : effectif et page de début |
| 20 | erreur | réussi | section OB-I : effectif et page de début |
| 21 | erreur | réussi | section OB-J : effectif et page de début |
| 22 | erreur | réussi | section GY-A : effectif et page de début |
| 23 | erreur | réussi | section GY-B : effectif et page de début |
| 24 | erreur | réussi | section GY-C : effectif et page de début |
| 25 | erreur | réussi | section GY-D : effectif et page de début |
| 26 | erreur | réussi | section GY-E : effectif et page de début |
| 27 | erreur | réussi | section GY-F : effectif et page de début |
| 28 | erreur | réussi | section GY-G : effectif et page de début |
| 29 | erreur | réussi | section ON-A : effectif et page de début |
| 30 | erreur | réussi | section ON-B : effectif et page de début |
| 31 | erreur | réussi | section ON-C : effectif et page de début |
| 32 | erreur | réussi | section PM : effectif et page de début |
| 33 | erreur | réussi | section EC : effectif et page de début |
| 34 | erreur | réussi | préfixe d'identifiant cohérent avec la section |
| 35 | erreur | réussi | bandeaux de section = lignes du sommaire (titre, pivots) |
| 36 | erreur | réussi | priorité P1 = légende |
| 37 | erreur | réussi | priorité P2 = légende |
| 38 | erreur | réussi | priorité P3 = légende |
| 39 | erreur | réussi | documents ▲ = légende |
| 40 | erreur | réussi | schéma JSON normalisé respecté par toutes les fiches et toutes les sociétés |
| 41 | erreur | réussi | champs obligatoires renseignés (titre, périmètre, source principale, documents, priorité) |
| 42 | erreur | réussi | chaque document a un texte non vide |
| 43 | erreur | réussi | toute société citée est définie dans le glossaire |
| 44 | erreur | réussi | toute société du glossaire est citée au moins une fois |
| 45 | avertissement | **à signaler** | pivots des sections : acronymes définis dans le glossaire |
| 46 | erreur | réussi | références croisées entre fiches (ex. « voir ON-09 ») valides |
| 47 | erreur | réussi | aucune ligne illisible à l'extraction |
| 48 | avertissement | **à signaler** | marqueurs résiduels « ^ » dans le texte du document |
| 49 | avertissement | **à signaler** | aucune page sans contenu dans le document |
| 50 | erreur | réussi | glossaire : portée de chaque ligne = bandeau de portée |
| 51 | avertissement | réussi | annexe A : 25 règles de version |
| 52 | erreur | réussi | annexe A : statut lisible pour chaque règle |
| 53 | erreur | réussi | traçabilité : chaque champ d'une pathologie est retrouvé tel quel dans la page du PDF (extraction indépendante) |
| 54 | erreur | réussi | traçabilité : chaque ligne du glossaire est retrouvée dans la page du PDF |
| 55 | erreur | réussi | traçabilité : lignes d'annexes retrouvées dans la page du PDF |
| 56 | erreur | réussi | traçabilité : notes et encadrés retrouvés dans la page du PDF |
| 57 | erreur | réussi | complétude : aucun mot des tableaux de pathologies n'est omis ou mal affecté |

### Défauts constatés dans le PDF lui-même (avertissements)

Ils ne proviennent pas du moteur. Le RAG les conserve tels quels et les signale ; il ne les corrige pas.

- **pivots des sections : acronymes définis dans le glossaire** — non définis dans le glossaire (incohérence du document) : ['ACR']
- **marqueurs résiduels « ^ » dans le texte du document** — 4 occurrences : [('GY-16', 19), ('PM-03', 27), ('PM-13', 28)]
- **aucune page sans contenu dans le document** — pages vides : [23]

Détail des marqueurs « ^ » : la version nettoyée est dans le champ `text`, la version brute dans `text_raw` (anomalie `residual_caret`).

- fiche GY-16, page 19 — « CNGOF – RPC Imagerie de l’endométriose (2025) ; ^RPC Douleurs associées à l’endométriose (2025) »
- fiche GY-16, page 19 — « ACOG – Diagnosis of Endometriosis (2026) ; ^SOGC – Clinical management of endometriosis (2026) »
- fiche PM-03, page 27 — « NICE NG257 (2026) ; ^OMS (2025) »
- fiche PM-13, page 28 — « NICE NG257 (2026) ; ^OMS (2025) »

## 4. Évaluation des réponses

### Jeu de référence (126 questions) : 126/126 (100.0 %)

Ce jeu a servi au réglage du moteur ; il mesure l'absence de régression.

| Type de question | Réussies | Total |
|---|---:|---:|
| abbreviation | 4 | 4 |
| abstain | 9 | 9 |
| clinical | 5 | 5 |
| clinical_abstain | 2 | 2 |
| count | 6 | 6 |
| documents | 7 | 7 |
| english | 2 | 2 |
| entry_id | 4 | 4 |
| legend | 4 | 4 |
| license | 1 | 1 |
| list | 3 | 3 |
| metadata | 1 | 1 |
| multi | 2 | 2 |
| notes | 4 | 4 |
| priority | 4 | 4 |
| society_coverage | 3 | 3 |
| society_definition | 8 | 8 |
| society_role | 2 | 2 |
| society_scope | 7 | 7 |
| sources | 40 | 40 |
| transversal | 2 | 2 |
| unknown_org | 1 | 1 |
| version | 5 | 5 |

### Jeu hors réglage (53 questions) : 50/53 (94.3 %)

Rédigé après le réglage : c'est la mesure à retenir pour la généralisation.

| Type de question | Réussies | Total |
|---|---:|---:|
| abstain | 6 | 6 |
| clinical | 1 | 2 |
| count | 1 | 1 |
| documents | 3 | 3 |
| license | 1 | 1 |
| metadata | 1 | 1 |
| multi | 1 | 1 |
| priority | 2 | 2 |
| society_coverage | 1 | 1 |
| society_definition | 4 | 4 |
| society_role | 1 | 1 |
| sources | 27 | 29 |
| version | 1 | 1 |

Échecs : tous sont des abstentions (le moteur ne répond pas), aucun n'est une réponse erronée :

- « Quelle société pour les kystes de l'ovaire ? » — statut abstain attendu ['ok']; première fiche [] attendue GY-19; texte absent : IOTA · ACRad · ESGO · ISUOG · CNGOF
- « Quelle société pour la lactation et le sein douloureux ? » — statut abstain attendu ['ok']; première fiche [] attendue ON-12; texte absent : SFSPM · CNGOF
- « Posologie du méthotrexate dans la GEU » — statut out_of_scope attendu ['ok']; première fiche [] attendue OB-16

