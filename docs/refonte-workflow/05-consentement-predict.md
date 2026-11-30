# Consentement de la patiente pour Hawae Predict (proposition du 30/11/2026, à valider avant tout code)

Texte validé par le médecin le 30/11/2026 (phase 1A, § 7), version `predict-patiente-2026-11-30`.

**Statut (30/11/2026)** : mise en œuvre non retenue pour l'instant, à la demande du médecin. Rien n'est codé ; en attendant,
seul le réglage du médecin contrôle l'apprentissage, comme avant.

## 1. Existant

Trois chemins font entrer des données de dossier dans l'apprentissage, tous soumis aujourd'hui au seul réglage **du
médecin** (`doctor_settings`, version `2026-05-v2-full`) :

| Chemin | Déclenché par | Stockage |
|---|---|---|
| Ingestion complète (`ingestAllFullTrainingData`) | sauvegarde du dossier, des modules, du bundle clinique, synchro manuelle | `full_training_records` (anonymisé) |
| Ingestion d'un dossier (`ingestSinglePatientFullTraining`) | sauvegarde du profil FIV | `full_training_records` |
| Apprentissage d'Hawae (`prepareLearningPlan`, `captureLearningGeneration`) | analyse IA d'un dossier : capture du cas, et cas d'autres patientes relus utilisés comme exemples | `ai_learning` |

Plus l'export administrateur (`/api/admin/training/export`) qui lit `full_training_records`.

## 2. Évolution de données proposée (additive)

| Champ | Où | Contenu |
|---|---|---|
| `consentementsPredict?: ConsentementPredict[]` | dossier (`PatientSnapshot`) | historique, jamais modifié ni supprimé : `{ id, version, accord: boolean, le, recueilliPar }` ; l'état courant est la dernière entrée |
| Entrée du journal d'audit | `journal_audit` (double écriture) | action `consentement_predict`, identifiant stable, écrite une seule fois (`$setOnInsert`), comme les doubles vérifications PMA |

Le texte et sa version vivent dans un module de configuration (`src/lib/workflow/consentement-predict.ts`). Un accord
donné pour une version antérieure du texte ne compte pas : il faut le recueillir à nouveau.

## 3. Règle

Une patiente entre dans l'apprentissage seulement si **les deux** accords existent : réglage du médecin (inchangé) et
dernier consentement de la patiente = accord, version courante.

| Chemin | Sans accord de la patiente |
|---|---|
| Ingestion complète et ingestion d'un dossier | dossier ignoré, compté à part (`sansAccordPatiente`) |
| Capture d'un cas par Hawae | aucune capture ; l'aide clinique reste identique |
| Cas d'autres patientes servant d'exemples | seuls ceux dont la patiente a un accord courant sont proposés |
| Export administrateur | enregistrements des patientes sans accord courant exclus |

**Retrait** : un refus ou un retrait s'applique dès son enregistrement à tout ce qui vient ensuite (exports, exemples,
captures).

## 4. Interface

Carte « Consentement Hawae Predict » dans l'anamnèse commune (toutes spécialités, dossier du conjoint compris) : texte
intégral, boutons « Accord recueilli », « Refus », « Retirer l'accord », historique daté avec la personne qui a
recueilli. Rien n'est pré-coché ; sans réponse, la patiente est traitée comme sans accord.

## 5. Décision à part : les données déjà ingérées

Des enregistrements ont pu entrer dans `full_training_records` et `ai_learning` avant ce consentement. Proposition :
**les exclure** (filtre ci-dessus), **sans les supprimer**. Une purge est une suppression de données : elle ne sera faite
que sur votre décision écrite.

## 6. Hors périmètre

Relecture juridique du texte (loi 2004-63, INPDP) ; consentement recueilli par la patiente elle-même (Hawae Bloom).
