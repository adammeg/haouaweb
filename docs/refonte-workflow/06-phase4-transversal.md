# Phase 4 : transversal, finitions, performances (proposition du 30/11/2026, à valider avant tout code)

Cahier des charges : § 9 (transversal), § 10 (ergonomie), « performances ». État relevé dans le code le 30/11/2026.

## 1. État des lieux

| Élément (§ 9, § 10) | Audit initial | Aujourd'hui | Écart restant |
|---|---|---|---|
| Écran « À traiter » | ✗ | ✅ biologie de grossesse, col, PMA, prescriptions, examens sans résultat, rappels | « résultats à valider » absent : un résultat importé (PDF, photo, OCR) n'a pas d'état « validé par le médecin » |
| Alertes avec raison et source | ◐ | ◐ scores d'Assist et repères des phases 1 à 3 passent la porte de source | **les 18 calculateurs de la page « Scores »** (`lib/scores` : Apgar, Bishop, Manning, HPP, RCIU, ROMA, ADNEX, LUS, CTG, GEU, MFMU, RASRM, Flamm, HRP, RPM, sein, ménopause, FIGO) ne passent pas par la porte ; seuils non confrontés au RAG |
| Moteur de scores unique (décision 1A n° 3) | ◐ | ◐ `lib/assist` pour 18 scores ; `lib/scores` reste une seconde implémentation | les calculateurs ne sont pas encore des vues d'Assist |
| Journal d'audit | ✗ | ◐ la double écriture journalise déjà les créations et modifications champ par champ du dossier et de l'épisode en cours, le changement de terme et les doubles vérifications PMA (**corrigé le 30/11/2026** : la première version de ce tableau disait à tort « une seule action ») | clôtures, annulations et consentements datés non journalisés ; aucun écran de lecture |
| Timeline par patiente, filtrable par épisode | ✗ | ✗ épisodes et événements dérivés existent (double écriture) mais aucune vue | vue à créer, sans donnée nouvelle |
| Indicateur de progression d'épisode | ✗ | ◐ terme (obstétrique), cycle ouvert (PMA) dans leurs cartes | pas d'indicateur commun dans l'en-tête du dossier |
| Prochaine action suggérée | ◐ | ◐ bouton « Continuer : … » (navigation entre onglets) | pas reliée aux boucles ouvertes de la patiente |
| Raccourcis clavier | ◐ | ◐ Ctrl+K (palette), flèches dans les onglets du dossier | pas de raccourcis pour les actions fréquentes ni d'aide « ? » |
| Points d'intégration Hawae Bloom | ◐ | ◐ `/api/mobile/calendar`, `/api/mobile/stats` ; plan d'injections imprimable | contrat non écrit pour plan d'injections, rappels, consentements |
| Fichiers joints hors du document unique (décision 1A n° 2, GridFS) | — | ✗ non réalisé | décidé, jamais codé |

## 2. Performances (mesures du build de production du 30/11/2026)

| Mesure | Valeur | Commentaire |
|---|---|---|
| Premier chargement `/dossier` | **354 kB** de JS (118 kB propres à la page) | trois fois les autres écrans (103 à 152 kB) : toutes les cartes (morpho T2, PMA, partogramme, scores) sont chargées d'emblée |
| Base clinique (RAG) | 8,5 Mo, lue côté serveur seulement | non envoyée au navigateur : pas d'action |
| Document `workspaces` (un par médecin) | non mesurable ici (base réelle absente) | limite MongoDB de 16 Mo ; la lecture ne bascule pas encore sur les collections par patiente |
| Double écriture | relit la liste des dossiers à chaque sauvegarde | acceptable ; à mesurer sur la base réelle |
| Reprise `scripts/workflow-reprise.mjs` | jamais lancée sur la base réelle (risque n° 1 de la phase 1B) | à lancer d'abord en simulation, par vous ou avec un accès que vous fournissez |

## 3. Découpage proposé

| Incrément | Contenu | Données |
|---|---|---|
| 1 | **Calculateurs sous la porte de source** : chaque calculateur de la page « Scores » confronté au RAG ; s'il a une source, il devient une vue du score d'Assist (ou reçoit sa source) ; sinon, traitement selon la décision n° 1 | aucune |
| 2 | **Journal d'audit** des décisions et modifications (terme retenu, clôtures, décision PMA, annulations), écrit une seule fois par entrée, et lecture dans le dossier | additif : nouvelles actions dans `journal_audit` |
| 3 | **Timeline** de la patiente filtrable par épisode (épisodes et événements déjà dérivés) | aucune |
| 4 | **En-tête du dossier** : indicateur de progression de l'épisode ouvert et prochaine action suggérée tirée des boucles ouvertes | aucune |
| 5 | **Résultats à valider** dans « À traiter » : un examen importé reste « à valider » jusqu'à la validation du médecin | additif : `valideLe`, `validePar` sur l'examen daté |
| 6 | **Raccourcis clavier** des actions fréquentes et aide « ? » | aucune |
| 7 | **Performances** : chargement à la demande des cartes lourdes du dossier ; mesure avant et après | aucune |
| 8 | **Hawae Bloom** : contrat écrit des points d'intégration (plan d'injections, rappels, consentements), sans développement | aucune |
| 9 | **Fichiers joints hors du document unique** (GridFS, décision 1A) | additif : collection de fichiers ; migration des fichiers existants à proposer à part |

## 4. Décisions attendues

1. **Calculateurs sans source dans le RAG** : les masquer (règle « pas de source, pas d'affichage », mais c'est retirer une
   fonctionnalité), ou les garder affichés avec la mention « non sourcé » comme les scores d'Assist en attente ?
2. Découpage et ordre du § 3.
3. Incrément 5 (`valideLe`, `validePar`) : approuvé ?
4. Incrément 9 (GridFS) : dans cette phase ou plus tard ?

## 5. Décisions du 30/11/2026

1. Calculateurs sans source dans le RAG : **gardés, avec la mention « non sourcé »** visible (rien n'est retiré).
2. Découpage : **les 9 incréments, dans l'ordre**.
3. Incrément 5 (`valideLe`, `validePar` sur l'examen daté) : **approuvé** ; les examens saisis à la main comptent comme
   validés.

## Incrément 1 (30/11/2026) : calculateurs de la page « Scores » sous la porte de source

Aucune évolution de données ; aucun calcul ni texte d'interprétation modifié. Chaque carte affiche désormais l'état de sa
source sous sa description (vert : vérifiée ; orange : partiellement sourcée, avec les écarts ; gris : non sourcée ou hors
RAG). `ScoreShell` exige l'identifiant du calculateur : une nouvelle carte ne peut pas l'omettre.

| État | Calculateurs |
|---|---|
| Source vérifiée | aucun |
| Partiellement sourcé, écarts décrits | Bishop (NICE NG207), CTG (FIGO 2015 absente ; NICE NG229 diffère), GEU (NICE NG126), RPM (NICE NG25) |
| Non sourcé | Apgar, Manning, HPP, HRP, LUS, Flamm, MFMU, rASRM, RCIU (table de Hadlock), ROMA, masse annexielle (IOTA, ROMA, O-RADS), FIGO (col, endomètre, ovaire), sein (TNM), ménopause |
| Hors RAG | ADNEX (renvoi au calculateur IOTA) |

| Fichier | Rôle |
|---|---|
| `src/lib/scores/sources-calculateurs.ts` | État de la source de chaque calculateur, note et unités du RAG citées (configuration) |
| `src/components/scores/score-shell.tsx` | `SourceCalculateur`, affiché par `ScoreShell` (identifiant obligatoire) |
| 19 cartes de `src/components/scores/` | identifiant passé ; FIGO et masse annexielle (hors `ScoreShell`) affichent l'état directement |
| `tests/sources-calculateurs.test.mjs` | chaque carte affiche un état ; aucun calculateur ne se dit « vérifié » ; unités citées présentes ; chiffres des notes confrontés au texte du RAG |

### Écarts à trancher (rien n'est corrigé sans décision)

| Calculateur | Écart avec le RAG |
|---|---|
| Bishop | NICE NG207 : un seul seuil (≤ 6 : prostaglandines ou misoprostol ; > 6 : amniotomie et ocytocine). Le calculateur a 4 paliers (≥ 9, 7-8, 5-6, ≤ 4) et des textes non sourcés (« ocytocine seule suffisante », « risque élevé d'échec ») |
| GEU | expectative : NICE βhCG ≤ 1 000 UI/L, masse < 35 mm, pas d'activité cardiaque, patiente stable ; le calculateur exige une décroissance et ne regarde pas la taille. Méthotrexate : NICE propose le méthotrexate sous 1 500 UI/L, le choix méthotrexate ou chirurgie de 1 500 à 5 000. Posologie (50 mg/m²) sans source |
| RPM | érythromycine 10 jours au plus (NICE) au lieu de 7 jours (CNGOF 2018, absent du RAG) ; amoxicilline et C3G citées sans source |
| CTG | FIGO 2015 absente du RAG ; NICE NG229 (2026), présent, classe autrement |

### Encore à confronter (sources présentes dans le RAG)

HPP (facteurs de risque de NICE NG235, 1.10.29 et 1.10.30) ; partie O-RADS de la carte « masse annexielle » (ACR
O-RADS US 2020 ; la carte cite « ACR 2022 ») ; RPM (sulfate de magnésium, expectative jusqu'à 37 SA).

### Vérifié (incrément 1)

- 342 tests (le fichier `voice-island`, sensible à la charge, a échoué une fois puis réussi seul et en suite complète),
  types, lint, build de production.
- Navigateur (session de démonstration locale, contrôle d'accès restauré) : les 19 onglets de la page « Scores »
  affichent leur état (4 orange, 15 gris), aucune erreur de console.

### Décisions du 30/11/2026 sur les écarts, et réalisation

| Calculateur | Décision | Réalisé |
|---|---|---|
| Bishop | Aligner sur NICE NG207 | Deux issues (≤ 6 / > 6) avec le texte et la force NICE (1.3.7 forte, 1.3.8 conditionnelle, 1.3.9 forte) ; grille de cotation inchangée, signalée sans source |
| GEU | Aligner sur NICE NG126 | Instabilité (1.4.1), grossesse intra-utérine (1.15.1, 1.7.5), localisation indéterminée selon l'évolution de la βhCG à 48 h (1.8.5 à 1.8.9), expectative (1.14.1 à 1.14.3), méthotrexate (1.15.1, 1.15.4), choix méthotrexate ou chirurgie (1.15.3), chirurgie (1.15.2). Deux réglages ajoutés au calculateur (pas au dossier) : douleur (aucune, non significative, significative) et « peut revenir pour le suivi », **non coché par défaut** (sans suivi, NICE propose la chirurgie). Posologie du méthotrexate affichée « non sourcée » |
| RPM | Garder le CNGOF 2018, avec la mention | Mention complétée ; CNGOF 2018 à ajouter au RAG quand le PDF sera fourni |
| CTG | Laisser le choix au médecin | Sélecteur « Référentiel » dans la carte : FIGO 2015 (par défaut, comportement inchangé, « non sourcé ») ou NICE NG229 (« source vérifiée ») : 4 caractéristiques blanches, orange ou rouges (1.4.12, 1.4.15, 1.4.18, 1.4.24), synthèse (1.4.32), conduite (1.5.4 à 1.5.7). Les choix reprennent les catégories de NICE mot pour mot. L'onglet s'appelle désormais « CTG » |

| Fichier | Rôle |
|---|---|
| `src/lib/scores/bishop.ts`, `geu.ts` | Conduites alignées ; seuils en constantes (`BISHOP_SEUIL_NICE`, `GEU_NICE`) |
| `src/lib/scores/ctg-nice.ts` | Catégorisation NICE NG229 |
| `src/components/scores/ctg-score.tsx`, `geu-score.tsx`, `score-tabs.tsx` | Choix du référentiel ; réglages douleur et suivi ; libellé de l'onglet |
| `src/lib/scores/sources-calculateurs.ts` | États mis à jour (`ctg_figo`, `ctg_nice`) |
| `tests/calculateurs-nice.test.mjs` | Seuils confrontés au texte du RAG ; bornes (5 000 et 35 mm inclus) ; chaque issue et sa recommandation |

**Vérifié** : 346 tests, types, lint, build de production. Navigateur (session de démonstration locale, contrôle d'accès
restauré) : CTG par défaut en FIGO 2015, bascule en NICE (bandeau vert), tracé à 140 bpm normal puis pathologique avec
des décélérations tardives (conduite 1.5.7) ; Bishop « Score ≤ 6 » ; GEU à 800 UI/L, masse de 20 mm : chirurgie sans
suivi possible, méthotrexate proposé une fois le suivi coché.

### Fin de l'incrément 1 (30/11/2026) : HPP, O-RADS, RPM

| Calculateur | Constat | Décision | Réalisé |
|---|---|---|---|
| HPP | Niveaux CMQCC absents du RAG ; liste du calculateur différente de NICE NG235 (utérus cicatriciel, macrosomie, coagulation en plus ; anémie à Hb < 10 g/dL au lieu de < 85 g/L ; accreta, prééclampsie, IMC > 35, hémorragie antépartum, hydramnios, fibromes et facteurs du travail absents) | Aligner sur NICE | Liste NICE (10 facteurs avant le travail, 9 pendant, ISRS / IRSNa), sans niveaux ; conduite 1.10.29 à 1.10.32. État : source vérifiée |
| Masse annexielle, O-RADS | Le RAG (ACR 2020) contient les catégories et leur risque, pas l'algorithme d'attribution ; dérivation du calculateur sans source ; O-RADS 1 affiché « < 1 % » au lieu de « physiologique » ; la carte citait « ACR 2022 » | Catégorie choisie par l'échographiste | Sélecteur des catégories 0 à 5 avec l'intitulé et le risque de l'ACR 2020 (comme Assist) ; dérivation retirée de la carte ; étiquette « IOTA · ACR O-RADS 2020 ». IOTA, ROMA et le verdict unifié restent sans source |
| RPM | Sulfate de magnésium : « avant 32 SA » dans le calculateur ; NICE NG25 l'offre de 24+0 à 29+6 SA et l'envisage de 30+0 à 33+6 SA (1.10.2, 1.10.3). Expectative jusqu'à 37 SA : rien dans NICE NG25 | CNGOF 2018 conservé (décision précédente) | Écart ajouté à la mention |

**Retrait de fonctionnalité (validé par la décision O-RADS)** : la dérivation automatique de la catégorie O-RADS dans la
carte « masse annexielle » (type de lésion, composante solide, Doppler, ascite) ; la catégorie vient de l'échographiste.

**Vérifié** : 348 tests (les tests vocaux sensibles à la charge ont échoué une fois puis réussi seuls et en suite
complète), types, lint, build de production. Navigateur (session de démonstration locale, contrôle d'accès restauré) :
HPP en vert, « aucun facteur » puis prééclampsie avec 1.10.29 et 1.10.32 ; masse annexielle, O-RADS 1 « sans pourcentage
de risque », O-RADS 4 « 10 % à < 50 % ».

**Incrément 1 terminé.** Bilan des 19 calculateurs : source vérifiée 2 (HPP, CTG en mode NICE), partiellement sourcés 4
(Bishop, GEU, RPM, masse annexielle), non sourcés 13 (dont CTG en mode FIGO 2015), hors RAG 1 (ADNEX).

## Incrément 2 (30/11/2026) : journal d'audit

Aucune donnée ajoutée au dossier : les décisions déjà datées deviennent des entrées de `journal_audit` (collection
existante, actions existantes `cloture` et `decision`), à identifiant stable, écrites une seule fois et jamais modifiées,
avec l'acteur de la session qui les enregistre.

| Décision | Source dans le dossier | Action |
|---|---|---|
| Clôture de la grossesse | `o_episode_cloture` (date, issue, résumé) | `cloture` |
| Clôture d'un épisode gynécologique | `g_episodes[].closLe` (et résolution) | `cloture` |
| Clôture d'un cycle PMA | `pma_cycles[].closLe`, `issue` | `cloture` |
| Signature des consentements PMA | `pma_cycles[].consentementsSignesLe` | `decision` |
| Annulation d'une prescription | `examensPrescrits[].annuleLe` | `decision` |

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/journal.ts` | Décisions datées en entrées d'audit (sans identité de la patiente) ; libellés lisibles des entrées |
| `src/lib/workflow/derive-core.ts`, `src/lib/db/workflow-repository.ts` | Décisions écrites avec `$setOnInsert` et l'acteur de la session ; `lireJournal` (du plus récent au plus ancien, limité au médecin) |
| `src/app/api/workflow/journal/route.ts` | Lecture seule ; 401 sans session, **403 pour la secrétaire** ; rien du contenu n'est journalisé côté serveur |
| `src/components/dossier/journal-audit-card.tsx`, `dossier-form-view.tsx` | Carte « Journal des décisions et modifications » dans l'onglet Historique, chargée à la demande |
| `tests/journal-audit.test.mjs` | Entrées et identifiants ; aucune identité ; écriture unique avec l'acteur d'origine ; lecture triée et cloisonnée par médecin |

### Vérifié (incrément 2)

- 351 tests, types, lint, build de production.
- Navigateur (session de démonstration locale, contrôle d'accès restauré) : carte présente dans Suivi > Historique ;
  sans base de données, réponse 503 et message « Journal indisponible : serveur ou base de données injoignable ».
  Appel direct de l'API : 403 avec une session de secrétaire fictive, 401 sans session.
- **Non vérifié** : l'affichage d'entrées réelles, faute de MongoDB en démonstration ; la lecture et l'écriture sont
  couvertes par les tests sur une base simulée.

## Incrément 3 (30/11/2026) : chronologie de la patiente

Aucune donnée ajoutée : nouvel onglet **Suivi > Chronologie** qui reprend les événements datés de la double écriture
(examens, consultations, étapes PMA, accouchement, post-partum) et les décisions du journal (clôtures, annulations,
consentements), du plus récent au plus ancien, avec un filtre par épisode (grossesse, épisodes gynécologiques, cycles
PMA) et « hors épisode ».

**Rattachement** : les étapes d'un cycle PMA suivent leur cycle ; une consultation suit l'épisode de sa saisie ; un
examen daté est rangé selon ses dates. Constat : la double écriture range tous les examens dans l'épisode **en cours**,
même antérieurs ; la chronologie ne reprend pas ce rangement (un bilan de 2025 n'apparaît pas dans un cycle de 2026).
La double écriture elle-même n'est pas modifiée.

Les libellés des décisions sont rédigés en français, dates comprises (« Cycle clos le 01/07/2026 », « Motif :
Saignements anormaux »), aussi dans le journal d'audit.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/chronologie.ts` | Épisodes et leurs dates, événements et décisions, rattachement |
| `src/components/dossier/chronologie-card.tsx`, `dossier-form-view.tsx`, `src/lib/dossier/dossier-nav.ts` | Onglet « Chronologie » (14 onglets au lieu de 13) |
| `src/lib/workflow/journal.ts` | Libellés français des champs de décision |
| `tests/chronologie.test.mjs`, `tests/journal-audit.test.mjs`, `tests/dossier-nav.test.mjs` | Épisodes, tri, rattachement par date, libellés |

### Vérifié (incrément 3)

- 356 tests, types, lint, build de production.
- Navigateur (dossier fictif, supprimé ensuite ; session de démonstration locale, contrôle d'accès restauré) : filtres
  « Tout (5) », cycle ICSI (3 : clôture, ponction, échographie), saignements (1), « Hors épisode » (le bilan de 2025).

## Incrément 4 (30/11/2026) : en-tête du dossier, progression et prochaine action

Aucune donnée ajoutée. Sous l'identité de la patiente, une ligne indique :
- **l'épisode en cours et sa progression** : grossesse (terme du jour, DPA, barre rapportée à 40 SA, convention de
  l'application) ; cycle PMA ouvert (7 étapes telles qu'enregistrées : consentements, stimulation, déclenchement,
  ponction, laboratoire, transfert, β-hCG ; l'étape suivante est celle qui suit la dernière saisie) ; épisode
  gynécologique ouvert (motif et date d'ouverture). Jamais sur le dossier du conjoint ;
- **la prochaine action** : la première boucle ouverte de la patiente, dans l'ordre de « À traiter » (urgence, puis
  retard), avec un lien vers cet écran.

Aucun seuil clinique nouveau (pas de trimestres, faute de bornes vérifiées dans le RAG).

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/progression.ts` | Progression de l'épisode et prochaine action |
| `src/components/dossier/patient-banner.tsx`, `src/styles/ux.css` | Affichage dans l'en-tête (thème sombre compris) |
| `tests/progression.test.mjs` | Terme et DPA ; étapes PMA et étape suivante ; épisode gynécologique ; ordre des actions |

### Vérifié (incrément 4)

- 361 tests, types, lint, build de production.
- Navigateur (dossiers fictifs existants ; session de démonstration locale, contrôle d'accès restauré) : grossesse
  « 30 SA + 3 j, DPA 05/02/2027 » avec l'action urgente « Groupe sanguin… (avant 15 SA) » ; cycle ICSI, étape suivante
  « β-hCG » et action « aucune β-hCG reçue ni prescrite » ; épisode « Saignements anormaux » avec la NFS attendue ;
  aucune ligne pour un dossier sans épisode ni boucle. Défaut corrigé pendant la vérification : l'étape suivante
  désignait la première étape non saisie au lieu de celle qui suit la dernière saisie.

## Incrément 5 (30/11/2026) : résultats importés à valider

Évolution de données additive approuvée le 30/11/2026 : `valideLe` et `validePar` sur l'examen daté (`ExamEntry`).
Un examen importé (lecture d'un PDF ou d'une photo, `origin: "import"`) reste « à valider » tant que le médecin n'a pas
validé ses valeurs ; un examen saisi à la main compte comme validé.

- Formulaire d'un examen importé : « Valider et enregistrer » (bouton principal) à côté de « Enregistrer ».
- Liste des examens : pastille « À valider » et bouton « Valider » ; une fois validé, « Valeurs importées validées le …
  par … » (nom de l'utilisateur courant).
- Modifier une valeur, la date ou la conclusion d'un examen importé déjà validé retire la validation (message affiché
  dans le formulaire).
- « À traiter » : nouveau type « Résultat importé à valider » (urgence moyenne, classement d'organisation), échéance =
  date d'import ; visible aussi comme prochaine action dans l'en-tête du dossier.
- Journal d'audit : chaque validation est une décision (« Valeurs importées validées : βhCG du 20/11/2026 (Dr …) ») ;
  une nouvelle validation après modification crée une nouvelle entrée.

| Fichier | Rôle |
|---|---|
| `src/types/domain.ts` | `valideLe`, `validePar` (additifs) |
| `src/lib/dossier/examens.ts` | `resultatAValider`, `validerExamen` |
| `src/lib/workflow/a-traiter.ts`, `src/components/a-traiter/a-traiter-client.tsx` | Boucle et texte d'introduction |
| `src/components/dossier/exams-card.tsx`, `src/styles/ux.css` | Validation dans le formulaire et la liste |
| `src/lib/workflow/journal.ts` | Validation journalisée |
| `tests/resultats-a-valider.test.mjs` | État, validation, boucle, journal |

### Vérifié (incrément 5)

- 365 tests (le fichier vocal sensible à la charge a échoué une fois, puis réussi 3 fois seul et en suite complète),
  types, lint, build de production.
- Navigateur (dossier fictif, supprimé ensuite ; session de démonstration locale, contrôle d'accès restauré) : boucle
  « Résultat importé à valider (1) » dans « À traiter » et dans l'en-tête ; « Valider » → « validées le 30/11/2026 par
  Dr Démo », la boucle disparaît ; valeur modifiée ensuite → de nouveau « À valider ».

## Incrément 6 (30/11/2026) : raccourcis clavier et aide « ? »

Aucune donnée ajoutée. Règles : aucune touche seule n'agit pendant la saisie (champ, liste, zone de texte) ni quand une
fenêtre est ouverte ; pas de Alt + lettre (réservé au navigateur sous Windows) ; la secrétaire n'a que ses écrans.

| Touches | Action |
|---|---|
| `?` | Aide des raccourcis (adaptée au rôle) |
| `Ctrl+K` | Recherche (existant) |
| `g` puis `s`, `a`, `r`, `t`, `d`, `c`, `h`, `b` | Salle d'attente, agenda, rappels, À traiter, dossiers, scores, Hawae, tableau de bord (la séquence expire après 1,5 s) |
| `Ctrl+S` (ou ⌘S) | Enregistrer le dossier ouvert, même pendant la saisie (médecin) |
| `o` | Ordonnance (dossier ouvert) |
| `1` à `4` | Étapes du dossier : Consultation, Décision, Documents, Suivi |

| Fichier | Rôle |
|---|---|
| `src/lib/raccourcis.ts` | Table des raccourcis, interprétation d'une touche, détection de la saisie, aide par rôle |
| `src/components/layout/raccourcis-clavier.tsx`, `app-chrome.tsx`, `src/styles/ux.css` | Écoute globale, navigation, enregistrement, fenêtre d'aide |
| `src/components/dossier/dossier-form-view.tsx` | Ordonnance et étapes par événement |
| `tests/raccourcis.test.mjs` | Séquence « g », saisie, fenêtre ouverte, Alt, Ctrl+S, rôle secrétaire, aide |

### Vérifié (incrément 6)

- 371 tests, types, lint, build de production.
- Navigateur, avec de vraies frappes clavier (session de démonstration locale, contrôle d'accès restauré) : `g` `t` →
  À traiter ; `g` `d` → dossiers ; `4` → étape Suivi ; `o` → ordonnance ; `1` sans effet tant que l'ordonnance est
  ouverte ; `o` tapé dans le motif écrit la lettre sans ouvrir l'ordonnance ; `Ctrl+S` dans ce champ enregistre le
  dossier ; aucune erreur de console.
- **Limite de l'outil de test** : la frappe simulée de « ? » (Maj+/) arrive vide dans le navigateur ; l'aide a été
  vérifiée avec un événement « ? ». Sur un vrai clavier, le navigateur fournit « ? » quelle que soit la disposition
  (Maj+, en AZERTY), et c'est ce caractère que lit le code.

## Incrément 7 (30/11/2026) : performances du dossier

Aucune donnée ni fonctionnalité modifiée : les onglets du dossier autres que l'anamnèse, l'anamnèse propre à chaque
spécialité (gynécologie, obstétrique, PMA : un dossier n'en utilise qu'une), la fenêtre de lecture d'image d'écho et le
module d'export PDF sont chargés à la demande (`next/dynamic`, `import()`), avec un « Chargement… » bref à la première
ouverture d'un onglet.

| Mesure (build de production) | Avant | Après |
|---|---|---|
| `/dossier`, premier chargement | 367 kB | **172 kB** (−53 %) |
| `/dossier`, code propre à la page | 125 kB | 22 kB |
| `/scores`, premier chargement | 130 kB | 136 kB (code autrefois partagé avec le dossier, désormais propre à la page) |

| Fichier | Rôle |
|---|---|
| `src/components/dossier/dossier-form-view.tsx` | 16 composants d'onglets et la fenêtre OCR à la demande (la fenêtre n'est montée qu'à l'ouverture) ; PDF par `import()` au clic |
| `src/components/dossier/anamnese-tab.tsx` | Anamnèse de la spécialité à la demande |

### Vérifié (incrément 7)

- 371 tests, types, lint, build de production (mesures ci-dessus).
- Navigateur (dossiers fictifs de grossesse, gynécologie et PMA ; session de démonstration locale, contrôle d'accès
  restauré) : les 13 onglets de chaque dossier et les sous-onglets d'anamnèse se chargent, aucune erreur de console.
- **Non vérifié dans le navigateur** : l'export PDF (il télécharge un fichier) et la lecture d'image d'écho (accès à la
  caméra) ; seul leur mode de chargement a changé, leur code est identique.
- Non mesurés : le temps de chargement réel sur le réseau du cabinet, et la taille du document `workspaces` sur la base
  réelle (risque de la limite de 16 Mo, voir l'incrément 9).
