# Moteur de règles cliniques : phase 1, audit d'architecture et analyse des écarts (04/12/2026)

Audit fait dans le code avant toute écriture. Rien d'existant n'a été remplacé ni modifié dans son calcul.

## 1. Ce qui existe

HAWAE MD est réparti sur deux dépôts.

| Dépôt | Rôle | Pile | Tests (04/12/2026) |
|---|---|---|---|
| `hawaemd_rag` (OneDrive\Desktop\hawaemd) | Base clinique vérifiée (8 746 recommandations, 178 documents), moteur RAG extractif Python, scripts d'extraction | Python 3, bibliothèque standard ; pdfplumber pour la construction | 83 tests, évaluation clinique 254/254 (d'après CLAUDE.md) |
| `haouaweb` | Application médecin : dossiers, consultations, HAWAE Assist, scores, partogramme, PMA, IA, administration | Next.js 15, React 19, TypeScript strict, MongoDB, zustand ; tests `node:test` + `scripts/register-ts.mjs` | **440/440** avant modification |

### 1.1 Composants de décision clinique déjà présents dans `haouaweb`

| Composant | Fichiers | Ce qu'il fait | Remarques d'audit |
|---|---|---|---|
| HAWAE Assist (moteur de scores) | `src/lib/assist/` (run, scores-obst/gyn/pma/cross, contradictions, questions, presentation) | 17 calculateurs sur un profil unifié ; méta-risque ; questions pour données manquantes ; contradictions R01-R07 | Le « moteur de décision » existant. Registre de sources `ETAT_SOURCES` honnête (sources vérifiées, écarts, non sourcé). Le profil convertit une absence en `null`, mais certaines données passent à `false` par construction (`is_pregnant = specialite === "obst"`) et l'ethnie vaut « caucasian » par défaut : absence interprétée comme une valeur. |
| Calculateurs de la page Scores | `src/lib/scores/` (19), `sources-calculateurs.ts` | Bishop, Apgar, Manning, CTG, GEU, RCIU, ROMA, FIGO, sein… | Seconde implémentation à côté d'Assist (déjà relevé en phase 4 de la refonte) ; état de source affiché sous chaque carte. |
| Registre des seuils | `src/lib/workflow/seuils.ts`, `sources.ts` | Seuils versionnés avec `SourceRef` (ragId, force, niveau) ; porte `estAffichable` (« pas de source, pas d'affichage ») | Bonne base : **réutilisée** par le moteur de règles (pas de seconde copie des seuils du diabète gestationnel). |
| Alertes du dossier | `src/lib/dossier/ml-alerts.ts`, `dossier-alerts-bar.tsx` | Alertes HTA, Rh négatif, BCF absents, anémie, FCV, PMA | Seuils écrits en dur, sans référence ni version ; pas d'accusé de lecture. Convertit silencieusement « 16/11 » en 160/110 alors que `clinical/parse.bloodPressure` (utilisé par Assist) rejette la même saisie : **deux lectures divergentes de la même donnée**. |
| Partogramme | `src/lib/partogram/alerts.ts`, `analysis.ts`, `rules.ts` | Alertes en direct | Deux moteurs (déjà relevé dans l'audit précédent). Non modifié ici. |
| RAG dans l'application | `src/lib/rag/clinical/` (portage TS du moteur Python, parité testée), `data/clinical-kb/clinical-kb.json`, `rag-engine.ts` | Recherche hybride, porte de confiance, preuves transmises au modèle | **Version de la base en retard** : `kb-version.ts` = commit `4449190` (30/11) ; `hawaemd_rag` est à `dc11ed4` (intégration des PDF des 04-05/12). Relancer `export_web_bundle.py`. |
| IA | `src/lib/ia/` | Analyse LLM du dossier, contrôle des citations, révision du dossier (409) | Le moteur de règles n'appelle aucun modèle. |
| Données datées et validation | `lib/dossier/examens.ts` (`resultatAValider`), `lib/clinical/parse.ts`, `lib/workflow/terme.ts`, `types.ts` (`EtatValeur` : renseigné / non fait / non applicable / inconnu) | Examens datés, validation des imports, terme tracé, états explicites | Réutilisés : les faits du moteur viennent des examens datés et du terme tracé. |
| Traçabilité | `lib/workflow/journal.ts`, `workflow-repository.ts` (`journal_audit`) | Journal des modifications et décisions du dossier | Modèle repris pour l'historique des évaluations (collections en ajout seul). |
| Sécurité | `lib/api/require-doctor.ts`, `auth/session.ts` (rôles doctor, secretary, clinic_admin, app_admin), routes admin | Authentification, comptes actifs, rôle administrateur | Réutilisés tels quels. |

## 2. Écarts par rapport au cahier des charges

| Exigence | Existant | Écart |
|---|---|---|
| Modèle de règle structuré (identifiant, version, critères, seuils, sources, tests, statut…) | Aucun : règles éparses dans le code (scores, alertes, contradictions) | **Manquant** |
| Logique à trois valeurs, « absent ≠ négatif » | États explicites dans le workflow ; pas dans Assist ni dans les alertes | Partiel |
| Seuils sourcés mot pour mot | `seuils.ts` (4 seuils) ; `ml-alerts` en dur | Partiel |
| Gouvernance (brouillon → revue → approuvée → active, suspension, retrait) | Aucune | **Manquant** |
| Sécurité : alertes critiques non rétrogradables, accusé de lecture, escalade | Aucun accusé, aucune escalade | **Manquant** |
| Conflits entre recommandations | R01-R07 (incohérences de saisie entre scores) | Partiel (pas de divergence entre sociétés, pas de subsomption justifiée) |
| Validation des données (unités, dates, terme, statut de grossesse) | Parseurs stricts, validation des imports | Partiel (rien sur les unités ambiguës, le terme incohérent, parité/gestité) |
| Raisonnement temporel (terme à la date d'évaluation et à la date de la mesure, séries) | Terme tracé, examens datés | Partiel (non exploité par les alertes) |
| Historique d'exécution, performances | Aucun | **Manquant** |
| Administration des règles | Onglet « Scores » statique | **Manquant** |

## 3. Décisions d'architecture

1. **Emplacement** : `haouaweb/src/lib/rules/`, en TypeScript, dans la même pile ; fonctions pures (utilisables côté navigateur comme Assist) + `server.ts` pour ce qui lit MongoDB et la base clinique. Aucun nouveau service, aucune dépendance ajoutée.
2. **Règles déclaratives versionnées avec le code** (pas en base) : une règle clinique ne peut changer que par une revue de code, et sa mise en service par une décision consignée (`governance-decisions.ts`). Rien n'est modifiable par l'API ou l'interface : c'est la protection la plus forte contre une modification non autorisée.
3. **Le RAG fournit les sources, les règles la logique** : chaque règle et chaque seuil citent une unité VERIFIED du RAG ; les tests revérifient l'extrait mot pour mot, la force et le niveau de preuve (copiés, jamais convertis). Un texte retrouvé par le RAG n'est jamais exécuté.
4. **Coexistence** : Assist, les calculateurs et `ml-alerts` restent inchangés. Un pont (`assist-bridge.ts`) signale les désaccords entre le moteur de règles et Assist sans les trancher.
5. **Aucune règle active à la livraison** : les 9 règles sont `UNDER_REVIEW`. La sévérité, l'urgence et la priorité sont des propositions de l'auteur à valider.

## 4. Points relevés hors périmètre (non modifiés)

- Lecture divergente des PA en cmHg entre `ml-alerts.ts` (conversion silencieuse) et `clinical/parse.ts` (rejet silencieux). **Corrigé dans la bande d'alertes le 04/12/2026** : ses alertes de PA viennent du moteur, qui signale la saisie au lieu de la convertir. `clinical/parse.ts` (Assist) rejette toujours en silence : à traiter dans Assist.
- `profileFromSnapshot` : `ethnicity` par défaut « caucasian », `is_pregnant` faux hors dossier obstétrical : à revoir dans Assist (une absence devient une valeur).
- Base clinique de l'application en retard d'un commit du RAG (voir § 1.1).
- Les dossiers temporaires `hawaemd_kb_*` laissés par les tests Python dans `%TEMP%` (plus de 150) : nettoyage à prévoir dans ces tests.
