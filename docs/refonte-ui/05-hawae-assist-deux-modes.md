# Hawae Assist : mode Clinique et mode Académique (01/12/2026)

## 1. Audit de l'existant

### Écrans et composants

| Point d'entrée | Composant | Contenu |
|---|---|---|
| Dossier, Décision > Hawae | `src/components/ia/hawae-unified-panel.tsx` (620 lignes) | Scores locaux (`AssistPanel`), analyse IA structurée, question complémentaire, évaluation des réponses (`AiLearningFeedback`), aperçu du contexte pseudonymisé |
| Page `/assist` | `src/components/assist/assist-client.tsx` | Scores locaux d'une patiente choisie |
| Tiroir du dossier | `src/components/dossier/dossier-assist-drawer.tsx` | Scores locaux |
| Carte « Consulter Hawae » (anamnèse) | `anamnese-tab.tsx` | Ouvre l'onglet Hawae |
| Assistant vocal | `voice-assistant.tsx` | Questions vocales, même historique |

### Moteur et données produites

| Élément | Origine | Données |
|---|---|---|
| Moteur de scores déterministe (« Assist v2.2 ») | `src/lib/assist` (`runAssist`), calculé dans le navigateur | `AssistRunResult` : scores exécutés (`ScoreOutput` : valeur, niveau de risque, interprétation, confiance, actions recommandées, entrées manquantes, métadonnées), alertes, contradictions, questions à poser, risque global, rapport |
| Sources des scores | `src/lib/workflow/sources.ts` | Référence par score (société, document, année, section, force, niveau de preuve) ; état « source vérifiée / écart / hors RAG / aucune » ; règle « pas de source, pas d'affichage » |
| Analyse IA | `POST /api/ia` (mode « diagnostic » ou « question ») | `ClinicalAiAnalysis` : synthèse, hypothèses (confiance déclarée, éléments pour et contre, citations), signaux d'alerte (urgence, justification, citations), informations manquantes, examens, suivi, références, limites ; métadonnées (fournisseur, modèle, version du prompt, révision du dossier, extraits du RAG utilisés) |
| RAG | `src/lib/rag/clinical` (serveur) | 162 documents ; chaque citation de l'IA est **refusée si elle ne correspond pas à un extrait réellement fourni** (`validateClinicalAiAnalysis`) |

### Validation et traçabilité existantes

| Mécanisme | Où |
|---|---|
| Contradictions entre données et scores | `src/lib/assist/contradictions.ts` (déterministe) |
| Données manquantes par score et questions à poser | `missing_inputs`, `questions_needed` |
| Vérification des citations de l'IA contre le RAG | `validateClinicalAiAnalysis` |
| Révision du dossier : la réponse doit correspondre à la version envoyée | `preparePatientAiRequest`, en-tête `X-Hawae-Patient-Revision` |
| Porte de source des scores | `estAffichable`, `ETAT_SOURCES` |
| **Validateur indépendant (second contrôle par une autre IA)** | **Absent** : il ne sera pas simulé ; le mode Académique l'indique |

### Sauvegarde

Chaque analyse et chaque réponse sont ajoutées au dossier (`hawaeIaHistory`, 60 dernières, avec l'analyse structurée) ;
le résultat des scores est enregistré (`hawaeAssistResultJson`). Préférences d'affichage : `localStorage` du poste.

## 2. Architecture retenue

- **Une seule source de données** pour les deux modes : un modèle de présentation calculé une fois
  (`src/lib/assist/presentation.ts`, fonctions pures) à partir des scores déjà calculés et de l'analyse déjà reçue. Le
  changement de mode ne déclenche ni recalcul, ni appel à l'IA : il change seulement le composant d'affichage.
- **Poste Hawae Assist** (`src/components/assist/poste/`) : un conteneur unique garde l'analyse, la question
  complémentaire, l'historique et l'évaluation ; il affiche `VueClinique` ou `VueAcademique`, construites avec les mêmes
  composants (sections repliables, jauge de risque, recommandation, références).
- **Préférence** : champ additif `modeAssist` du profil utilisateur (synchronisé avec le serveur), approuvé le
  01/12/2026.
- **Références** : route de lecture seule `GET /api/rag/extraits?ids=…` (médecin connecté, aucune donnée patient),
  approuvée le 01/12/2026, pour afficher société, document, page et grade des extraits cités.
- Rien n'est affiché comme validé s'il ne l'est pas : grade et niveau de preuve seulement s'ils sont dans la source ;
  confiance des hypothèses présentée comme « déclarée par le modèle ».

## 3. Réalisation

### Fichiers créés

| Fichier | Rôle |
|---|---|
| `src/lib/assist/presentation.ts` | Modèle de présentation pur commun aux deux modes : aperçu patiente, risque global, alertes (moteur + IA, triées), scores avec leur source, recommandations (scores + IA), hypothèses, cohérence, traçabilité, identifiants cités ; recherche dans les recommandations ; exports texte clinique et académique |
| `src/lib/rag/extraits.ts` | Fiche d'un extrait cité (base vérifiée, fiche de synthèse, ou introuvable) ; aucun champ complété |
| `src/app/api/rag/extraits/route.ts` | `GET /api/rag/extraits?ids=…` : médecin connecté, secrétaire refusée, 40 identifiants au plus, aucune donnée patiente |
| `src/components/assist/poste/primitives.tsx` | Section repliable ancrée, navigation rapide, jauge de risque, badge, ligne de source, bouton copier, infobulles (glossaire de méthode), squelette |
| `src/components/assist/poste/vue-clinique.tsx` | Mode Clinique : alertes, patiente, synthèse, risque, recommandations, compléments repliés, « Voir le raisonnement scientifique » |
| `src/components/assist/poste/vue-academique.tsx` | Mode Académique : évaluation globale, raisonnement diagnostique, risque détaillé par score (valeur, jauge, confiance du calcul, seuils, entrées manquantes, source), recommandations avec source, cohérence et validation, traçabilité, références numérotées |
| `src/components/assist/poste/references.tsx` | Chargement des fiches citées (cache de session) et liste des références |
| `src/components/assist/poste/mode-switch.tsx` | Préférence `modeAssist` et sélecteur [Clinique] [Académique] (flèches au clavier) |
| `src/components/assist/poste/poste-scores.tsx` | Les deux modes pour les scores seuls (page Assist, tiroir du dossier) |
| `src/styles/assist-poste.css` | Styles du poste (couleurs de la charte, requêtes de conteneur, mouvement réduit, impression) |
| `tests/assist-presentation.test.mjs`, `tests/rag-extraits.test.mjs` | 11 tests |

### Fichiers modifiés

- `src/components/ia/hawae-unified-panel.tsx` : logique inchangée (analyse, révision, sauvegarde dans `hawaeIaHistory`,
  question complémentaire, évaluation des réponses, aperçu du contexte) ; l'affichage passe par les deux vues. Ajouts :
  métadonnées de l'analyse courante, historique consultable en lecture seule, réaffichage sans appel de la dernière
  analyse générée sur la même version du dossier (usage prévu par `contextKeyAtGeneration`).
- `src/components/assist/assist-client.tsx`, `src/components/dossier/dossier-assist-drawer.tsx` : `PosteScores` à la
  place d'`AssistPanel`.
- `src/types/domain.ts` : champ additif `modeAssist?` du profil utilisateur.
- `src/app/layout.tsx` : feuille de style du poste.

`src/components/assist/assist-panel.tsx` n'est plus utilisé ; il est conservé en attendant votre accord pour le retirer
(tout son contenu est repris par les deux vues).

### Garanties

- Le changement de mode ne déclenche ni calcul ni appel : le modèle de présentation ne dépend pas du mode.
- Grade, niveau de preuve et confiance : affichés seulement s'ils existent dans la source ou dans la réponse du modèle,
  avec leur libellé d'origine ; la confiance des hypothèses est « déclarée par le modèle ».
- Fiches de synthèse marquées « non vérifiée » ; identifiant inconnu marqué « introuvable ».
- Validateur indépendant affiché « Absent ».
- Exports sans données d'identité (âge, terme, IMC, contextes seulement).

## 4. Vérifications (01/12/2026)

Tests automatiques : 383 sur 383 ; types et lint sans erreur ; build de production réussi (deux avertissements anciens).
Premier chargement du dossier : 181 kB (172 kB avant).

Navigateur, serveur local de démonstration (base injoignable, accès temporaire retiré ensuite), trois dossiers
**synthétiques** (obstétrique à risque, PMA, gynécologie sans données) :

| Vérification | Résultat |
|---|---|
| Mêmes scores, niveaux, valeurs et recommandations dans les deux modes (3 dossiers, onglet Hawae et page Assist) | Identiques |
| Appel à `/api/ia` lors du changement de mode | Aucun |
| Horodatage du calcul des scores (`hawaeAssistAt`) après changement de mode | Inchangé |
| Analyse affichée conservée en passant d'un mode à l'autre | Oui |
| Préférence conservée après rechargement | Oui (localement ; la synchronisation serveur n'a pas pu être testée, base injoignable) |
| Historique : analyse ancienne affichée en lecture seule, signalée « dossier modifié » | Oui |
| Références : fiche de synthèse « non vérifiée », recommandation ESHRE « publiée » avec société, version, numéro, page | Oui |
| « Voir le raisonnement scientifique » | Bascule et défile jusqu'au raisonnement |
| Exports clinique et académique | Fichiers produits, contenu conforme |
| Sélecteur au clavier (flèches) | Oui |

**Non vérifié** : une vraie analyse IA de bout en bout (aucun fournisseur en démonstration ; l'analyse testée est une
entrée d'historique synthétique), le tiroir du dossier dans le navigateur, le thème sombre, l'impression.

## 5. Reste à faire

- Retrait d'`assist-panel.tsx` (sur accord).
- Vérifier une analyse IA réelle dans les deux modes sur l'environnement connecté.
- Le validateur indépendant n'existe pas : s'il est souhaité, il demande une décision séparée (source, coût, protocole).
