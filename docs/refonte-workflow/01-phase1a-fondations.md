# Refonte du workflow, phase 1A : fondations

Date : 29/11/2026. Branche : `refonte/workflow-episodes`. Suite de l'audit (`00-audit.md`).

## 1. Décisions validées le 29/11/2026

1. Stockage : nouvelles collections par patiente et par épisode, en double écriture.
2. Fichiers joints : sortis du document unique (GridFS).
3. Scores : `lib/assist` devient la seule implémentation ; les calculateurs deviennent des vues.
4. Pronostic FIV : retiré de l'affichage dès la phase 1 (**fait**, voir § 2).
5. Terme : DPA à 40 SA (convention actuelle) ; règle de redatation par la LCC à fixer (voir § 6).
6. Consentement de la patiente pour Hawae Predict : à créer (brouillon au § 7).
7. Homme en PMA : dossier patient à part entière, droits séparés.
8. Seuils sans source dans le RAG : ajouter les documents au RAG plutôt que coder des valeurs non sourcées.

## 2. Déjà fait (sans évolution de données)

Retrait du pronostic de succès FIV :

| Fichier | Changement | Conséquence |
|---|---|---|
| `src/lib/assist/run.ts` | `scoreIVFPrognosis` n'est plus exécuté | Le score n'apparaît plus dans le panneau Assist ni dans le contexte envoyé à Hawae |
| `src/lib/assist/scores-pma.ts` | Commentaire « désactivé » sur la fonction, conservée | Réutilisable pour la validation sur données (Hawae Predict), pas avant |
| `src/components/pma/pma-analysis-panel.tsx`, `src/styles/pma.css` | Bloc « Pronostic par cycle » et ses styles retirés | Le bloc ne s'affichait déjà jamais (valeur toujours vide) ; il ne pourra plus revenir par erreur |
| `src/lib/pma/ivf-engine.ts` | Phrase « Pronostic estimé ~X % » retirée de l'explication | Idem |
| `src/lib/ia/versions.ts` | `ASSIST_VERSION` → `assist-v4-sans-pronostic-fiv` | Les réponses de Hawae en cache qui contenaient le pronostic sont invalidées |
| `tests/workflow-securite.test.mjs` | Deux tests : aucun pronostic dans Assist ni dans l'analyse PMA | Empêche une réintroduction |

## 3. Évolutions de données proposées (contrainte 4 : **à valider avant tout code**)

Toutes sont **additives** : aucune collection ni aucun champ existant n'est modifié ou supprimé. Le document
`workspaces` actuel reste la source de lecture tant que la bascule n'est pas validée.

### 3.1 Nouvelles collections MongoDB

```text
patients          { _id, doctorId, patientId (identifiant actuel), sexe: "F" | "M",
                    socle: { <champ>: ValeurChamp }, createdAt, updatedAt, version }
                  index : { doctorId, patientId } unique

couples           { _id, doctorId, femmePatientId, hommePatientId, createdAt }
                  le dossier de l'homme reste un dossier distinct ; ses données ne sont jamais recopiées
                  dans celui de la femme

episodes          { _id: episodeId, doctorId, patientId, coupleId?, type: "obstetrique" | "gynecologie" | "pma",
                    etat: "ouvert" | "clos" | "annule", ouvertLe, closLe?,
                    origine?: { episodeId, motif } (PMA → grossesse → post-partum → gynécologie),
                    terme?: TermeObstetrical  (obstétrique : source de vérité unique, § 3.3),
                    motif?: string            (gynécologie),
                    etape?: string            (PMA : bilan, stimulation, ponction, transfert, attente, clos),
                    donnees: { <champ>: ValeurChamp },
                    issue?: { code, date, details: { <champ>: ValeurChamp } },
                    version }
                  index : { doctorId, patientId, ouvertLe }

episode_evenements { _id, doctorId, patientId, episodeId, type (consultation, bio, echo, accouchement,
                    post_partum, monitorage, ponction, laboratoire, transfert…), date,
                    donnees: { <champ>: ValeurChamp }, auteur, createdAt, version }
                  index : { episodeId, date }

journal_audit     { _id, at, acteur: { doctorId, userId, role }, action (creation, modification, cloture,
                    decision, verification_identite, consultation_sensible), entite: { type, id }, patientId,
                    changements: [{ champ, avant, apres }], motif? }
                  en ajout seul : aucune route de modification ni de suppression

fichiers (GridFS) métadonnées { doctorId, patientId, episodeId?, examenId?, nom, type, taille }
```

Les examens datés (`examens`) et l'anamnèse commune existants seront recopiés dans `episode_evenements` et
`patients.socle` par la double écriture ; ils ne sont pas déplacés.

### 3.2 Valeur d'un champ

```text
ValeurChamp { v: string | number | boolean | null,
              etat: "renseigne" | "non_fait" | "non_applicable" | "inconnu",
              unite?, origine: "saisie" | "import" | "reprise" | "calcul", le, par }
```

« Non fait » et « non applicable » sont des valeurs explicites, distinctes de l'absence de valeur.

### 3.3 Terme obstétrical (source de vérité unique)

```text
TermeObstetrical { ddr?, ddrCertitude: "certaine" | "incertaine" | "inconnue", cyclesReguliers?,
                   conception: "spontanee" | "pma", datePonction?, dateTransfert?, stadeEmbryon?,
                   datation?: { date, lccMm, termeEcho },
                   retenu: "ddr" | "lcc" | "pma", dateDebutGrossesse, dpa, convention: "40SA",
                   historique: [{ le, par, avant, apres, motif }] }
```

Tous les scores et alertes calculent le terme à partir de cet objet, à la date de l'examen. L'actuel `o_terme` (texte
libre) reste alimenté pour la compatibilité, mais n'est plus saisi à la main.

### 3.4 Double écriture et migration

- À chaque sauvegarde du dossier, le serveur met à jour `patients`, `episodes` et `episode_evenements` à partir des
  données actuelles. Lecture inchangée (document `workspaces`) jusqu'à la bascule.
- Script de reprise idempotent, avec mode simulation qui compte les conflits sans rien écrire. Un épisode ouvert est
  créé par dossier selon les données présentes (DDR de grossesse → obstétrique ; profil FIV → PMA ; sinon gynécologie).
- Retour arrière : supprimer les nouvelles collections. Le document `workspaces` n'est jamais modifié par ce processus.

## 4. Contrats de code (sans évolution de données)

### 4.1 Registre des champs (`src/lib/workflow/champs/`)

```text
DefinitionChamp { id (snake_case stable), libelle (vocabulaire actuel), type, unite?, plage?: { min, max },
                  options?, critere: { bloquantPour: [scoreId | "cloture_<type>"], recommandePour: [...] },
                  rag: { domaine, pathologies, scores }, champHistorique? (ex. "o_ddr", pour la double écriture),
                  repriseDerniereValeur?, defautSur? }
```

Construit en étendant `src/lib/assist/questions.ts`, qui porte déjà unité, format, options et « requis pour ».

### 4.2 Suggestions sourcées (`src/lib/workflow/suggestions.ts`)

```text
Suggestion { regle_id, type: "score" | "alerte" | "conduite", libelle, raison (une ligne),
             sources: [{ societe, document, annee, section_ou_page, ragId? }],
             niveau_preuve?, version_referentiel, seuils_utilises: [{ id, valeur, source }] }
```

Une suggestion sans source n'est pas affichée. Les sorties actuelles d'Assist sont converties vers ce format ; leurs
sources sont ajoutées score par score, vérifiées dans le RAG.

### 4.3 Seuils (`src/lib/workflow/seuils/`)

Objets versionnés, chacun avec sa source (document, page, identifiant RAG quand il existe). Les scores lisent les seuils
dans ce registre, plus en dur. Chaque seuil est confronté au RAG au début de la phase qui l'utilise ; un écart est
signalé, jamais tranché seul.

### 4.4 `contexte_clinique` par épisode

```text
ContexteClinique { version, patiente: { age, socle utile }, episode: { type, etat, terme_sa?, motif?, etape? },
                   mesures: { <champ>: { v, etat, unite, date } },
                   manquants: { bloquants: [...], recommandes: [...] } }
```

Le profil actuel d'Assist (`AssistProfile`, environ 110 champs en snake_case) sera produit à partir de ce contexte :
les scores ne changent pas d'entrée. Hawae reçoit ce contexte en JSON au lieu du texte « libellé : valeur ».

### 4.5 Moteur de scores unique

ROMA, ADNEX et RCIU, codés deux fois, passent sur `lib/assist` après un test de parité entre les deux implémentations.
Les autres calculateurs (Bishop, Apgar, Manning, HPP…) rejoignent le moteur au fil des phases qui les utilisent.

## 5. Documents à ajouter au RAG (décision 8)

FIGO 2021 (RCIU, stadification), RCOG Green-top Guideline 37a (thromboprophylaxie), classification de Gardner
(consensus d'Istanbul ESHRE/ALPHA), FIGO PALM-COEIN (saignements utérins anormaux), et une recommandation sur le col court
et la prévention de la prématurité. Travail dans le dépôt `hawaemd_rag`, avec vérification des licences comme pour les
autres documents.

## 6. Règle de redatation par la LCC : à fixer par vous

Le RAG source le principe : « [la datation] repose sur la longueur cranio-caudale entre 11 et 14 SA (grade A) »
(CNGOF, RCIU 2013, p. 9, `CNGOF-RCIU-2013-S043`). Il ne contient pas de seuil d'écart DDR / échographie déclenchant la
redatation. Il faut soit un document source à ajouter au RAG, soit votre règle écrite (par exemple un écart maximal en
jours selon le terme), que je coderai comme seuil sourcé « validation clinique du projet ».

## 7. Consentement de la patiente pour Hawae Predict : brouillon à valider

> J'accepte que les données de mon dossier, une fois rendues anonymes (sans nom, prénom, date de naissance, numéro
> d'identité, téléphone ni adresse), soient utilisées par mon médecin et l'équipe HawaeMD pour améliorer les outils
> d'aide à la décision en gynécologie, obstétrique et assistance médicale à la procréation. Ces données ne servent
> jamais à me contacter ni à me facturer. Je peux retirer mon accord à tout moment auprès de mon médecin ; mes données
> ne seront alors plus utilisées pour les analyses à venir. Mon refus ne change rien à ma prise en charge.

Enregistrement proposé : `{ patientId, version du texte, accord: oui | non, le, recueilliPar }`, consigné au
journal d'audit. Sans accord enregistré, aucun export vers Hawae Predict pour cette patiente, en plus du réglage
existant du médecin. À faire relire au regard de la loi 2004-63 et de l'INPDP.

**Texte validé tel quel par le médecin le 30/11/2026** (version `predict-patiente-2026-11-30`). Relecture juridique (loi
2004-63, INPDP) non faite à ce jour. Mise en œuvre proposée : [05-consentement-predict.md](05-consentement-predict.md).

## 8. Ce qui reste à valider avant de coder la phase 1A

1. Les schémas du § 3 (collections, `ValeurChamp`, `TermeObstetrical`, double écriture).
2. La règle de redatation (§ 6).
3. Le texte du consentement (§ 7).

---

## 9. Rapport de fin de phase 1A (29/11/2026)

Schémas validés le 29/11/2026. Règle de redatation et texte du consentement **toujours en attente** : rien n'a été
codé qui en dépende (le terme ne se redate jamais seul ; aucun export Predict ajouté).

### Fichiers

| Fichier | Rôle | Conséquence |
|---|---|---|
| `src/lib/workflow/types.ts` | Types validés : `ValeurChamp`, `Episode`, `EpisodeEvenement`, `TermeObstetrical`, `Couple`, `EntreeAudit` | Aucune |
| `src/lib/workflow/terme.ts` | Terme unique et historisé : origine DDR / LCC / PMA, DPA à 280 j, écart DDR-LCC calculé mais jamais appliqué seul | Pas encore branché sur l'interface (phase 1B) |
| `src/lib/workflow/champs.ts` | Registre des champs (14 champs obstétricaux pour commencer), plages de saisie, bloquant / recommandé, contrôle de saisie avec correction proposée | Idem |
| `src/lib/workflow/sources.ts`, `seuils.ts`, `suggestions.ts` | Sources reliées au RAG, seuils versionnés et sourcés, contrat de suggestion et porte « pas de source, pas d'affichage » | La porte n'est pas encore appliquée à l'interface (sinon tous les scores sans source disparaîtraient) |
| `src/lib/assist/scores-cross.ts` | Le score de diabète gestationnel lit ses seuils dans le registre (mêmes valeurs) et indique les seuils utilisés | Résultats identiques (testé) |
| `src/lib/workflow/contexte.ts` | `contexte_clinique` structuré par épisode, sans identité directe, manquants bloquants / recommandés | Pas encore transmis à Hawae (phase 1B) |
| `src/lib/workflow/derive.ts` | Dérivation pure du dossier actuel vers patiente, épisode courant et événements datés ; différences pour l'audit | Aucune |
| `src/lib/db/workflow-repository.ts`, `src/lib/db/mongo.ts` | Double écriture : seulement les dossiers modifiés (empreinte), versions, journal d'audit ; index des nouvelles collections | Écritures en plus à chaque sauvegarde, en arrière-plan |
| `src/app/api/workspace/state/route.ts` | Appelle la double écriture après la sauvegarde ; erreur journalisée sans donnée patiente | La réponse de sauvegarde n'attend pas la double écriture |
| `scripts/workflow-reprise.mjs` | Reprise des dossiers existants, simulation par défaut | À lancer d'abord en simulation |
| Retrait du pronostic FIV (§ 2) | Voir § 2 | Voir § 2 |
| 6 fichiers `tests/workflow-*.test.mjs` | 18 tests : terme, sources et seuils (y compris présence du texte exact dans le RAG), dérivation, contexte, contrôle de saisie, synchronisation, sécurité | Aucune |

Deux champs techniques s'ajoutent au schéma validé : `empreinte` (dans `patients`, pour ne réécrire que les dossiers
modifiés) et les clés `h_<ancien champ>` dans `donnees` (champs pas encore décrits dans le registre, recopiés pour ne
rien perdre ; ils seront remplacés par des champs du registre au fil des phases).

### Vérifications

- 221 tests passent (dont 18 nouveaux), contrôle des types, lint, build de production.
- **Pas de MongoDB sur ce poste** : la synchronisation est testée contre une base simulée en mémoire, pas contre une
  vraie base. Le script de reprise se charge correctement et s'arrête à la connexion. À exécuter en simulation sur une
  copie de la base réelle avant tout.
- L'application n'a pas été lancée dans un navigateur : cette phase ne change rien à l'interface, en dehors du bloc de
  pronostic FIV retiré.

### Commandes

```bash
node --import ./scripts/register-ts.mjs --test tests/*.test.mjs
node --import ./scripts/register-ts.mjs scripts/workflow-reprise.mjs            # simulation, avec MONGODB_URI
node --import ./scripts/register-ts.mjs scripts/workflow-reprise.mjs --ecrire   # écriture, après validation
npx tsc --noEmit && npx next build
npm run dev                                                                     # nécessite .env.local
```

### Points de vigilance

- **Écart signalé, non tranché :** l'OMS 2013 (recommandation 2) fixe aussi un diabète avéré à 2 h ≥ 11,1 mmol/L ; le
  moteur ne le distingue pas (au-delà de 8,5 mmol/L à 2 h, il conclut au diabète gestationnel). Comportement inchangé ;
  décision attendue.
- **Facteurs de risque du diabète gestationnel** (IMC ≥ 30, âge ≥ 35, césarienne) : codés sans source dans le moteur ;
  à sourcer en phase 1B.
- **Datation PMA** (transfert − âge de l'embryon − 14 j) : calcul de dates conventionnel, à confirmer en revue clinique.
- **Charge** : la double écriture relit la liste des dossiers du médecin à chaque sauvegarde (une requête), puis ne
  réécrit que les dossiers modifiés.
- **Taille du document actuel** : la limite de 16 Mo du document `workspaces` reste un risque tant que la lecture ne
  bascule pas sur les nouvelles collections.

### Prochaine étape : phase 1B, obstétrique

Interface du terme (DDR et sa certitude, datation, choix de la base retenue, historique), consultation prénatale avec
« normal en un tap », contrôle de saisie, biologie par trimestre, écho T1 datée, module accreta, stratification sourcée
(porte de source appliquée score par score), accouchement, post-partum, clôture et bascule vers la gynécologie ;
`contexte_clinique` transmis à Hawae.
