# Phase 4 : transversal, finitions, performances (proposition du 30/11/2026, à valider avant tout code)

Cahier des charges : § 9 (transversal), § 10 (ergonomie), « performances ». État relevé dans le code le 30/11/2026.

## 1. État des lieux

| Élément (§ 9, § 10) | Audit initial | Aujourd'hui | Écart restant |
|---|---|---|---|
| Écran « À traiter » | ✗ | ✅ biologie de grossesse, col, PMA, prescriptions, examens sans résultat, rappels | « résultats à valider » absent : un résultat importé (PDF, photo, OCR) n'a pas d'état « validé par le médecin » |
| Alertes avec raison et source | ◐ | ◐ scores d'Assist et repères des phases 1 à 3 passent la porte de source | **les 18 calculateurs de la page « Scores »** (`lib/scores` : Apgar, Bishop, Manning, HPP, RCIU, ROMA, ADNEX, LUS, CTG, GEU, MFMU, RASRM, Flamm, HRP, RPM, sein, ménopause, FIGO) ne passent pas par la porte ; seuils non confrontés au RAG |
| Moteur de scores unique (décision 1A n° 3) | ◐ | ◐ `lib/assist` pour 18 scores ; `lib/scores` reste une seconde implémentation | les calculateurs ne sont pas encore des vues d'Assist |
| Journal d'audit | ✗ | ◐ une seule action écrite : `verification_identite` (PMA) | décisions et modifications non journalisées (terme retenu, clôtures d'épisode et de cycle, décision de stratégie PMA, annulation de prescription, consentements) ; aucun écran de lecture |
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
