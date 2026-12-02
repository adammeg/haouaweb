# Audit UX et UI de HawaeMD (02/12/2026)

## 1. Périmètre et méthode

- **Écrans parcourus**, en serveur local de démonstration avec 14 dossiers **fictifs** :
  - salle d'attente, agenda, liste des dossiers, dossier (Consultation, Décision > Scores et Hawae, Documents, Suivi) ;
  - À traiter, rappels, tableau de bord, scores, partogramme, certificats, courbes, PMA, protocoles, bridge écho, paramètres, page Assist.
- **Largeurs** : 1440 px, 1024 px et 375 px (téléphone) ; thème clair et thème sombre.
- **Mesures** :
  - une sonde automatique sur chaque page : textes de moins de 12 px, champs sans libellé associé, cibles de moins de 24 px, débordements ;
  - contrastes calculés sur les couleurs réelles de la charte ;
  - comptages dans le code.
- **Non couvert** :
  - console admin, page clinique, rôle secrétaire ;
  - lecteur d'écran réel, impression ;
  - analyse IA réelle, comportement avec plusieurs centaines de dossiers ;
  - agenda et salle d'attente remplis (vides dans la démonstration).

## 2. Synthèse

**Points forts.**
- Identité visuelle cohérente depuis la refonte : charte, icônes Lucide, typographie IBM Plex.
- Poste de consultation en deux colonnes.
- Saisie rapide par choix Oui / Non, avec des libellés correctement associés.
- États vides explicites, avec l'action à mener.
- Sources affichées à côté des scores.
- Palette de commandes (Ctrl K) et raccourcis clavier.
- Bandeau patiente avec progression et prochaine action.
- Hawae Assist en deux modes.

**Les cinq priorités.**
1. Le thème sombre rend illisibles l'étape active du dossier, le titre de Hawae Assist et le mode sélectionné.
2. Deux surcouches flottantes masquent du contenu sur chaque page, et jusqu'à un quart de l'écran sur téléphone.
3. Plusieurs outils font ressaisir ce que le dossier sait déjà (âge, IMC, identité). C'est une perte de temps et un risque d'erreur de patiente.
4. 49 champs de formulaire n'ont pas de libellé associé.
5. Le blanc sur or et le blanc sur rose de la charte n'atteignent pas le contraste minimal.

## 3. Constats

Priorités :
- **P0** : à corriger avant la mise en service (lisibilité, sécurité de saisie, accessibilité majeure) ;
- **P1** : gêne réelle dans le travail quotidien ;
- **P2** : dette et finitions.

### P0

#### 1. Thème sombre : texte foncé sur fond foncé

- **Constat.** `--teal-deep` (#073d3d) n'est pas redéfini en thème sombre. Il sert de couleur de texte à 26 endroits des feuilles de style. Le contraste mesuré est d'environ 1,4 (minimum requis : 4,5).
- **Où.** Étape active du dossier (Consultation / Décision…), titre « Hawae Assist », mode sélectionné du sélecteur Clinique / Académique, valeurs de scores et autres libellés. Une partie vient de la refonte récente.
- **Recommandation.** Redéfinir `--teal-deep` (et vérifier `--teal`) sous `[data-theme="dark"]` avec une teinte claire de la charte. Ensuite, repasser la sonde de contraste en thème sombre.
- **Effort.** Faible.

#### 2. Surcouches flottantes qui masquent le contenu

- **Constat.**
  - Le message « Le français local n'est pas installé… » s'affiche sur chaque page. L'îlot « Configurer Assist » reste en permanence en bas à droite.
  - Au bureau, ils recouvrent les boutons et le contenu du bas à droite.
  - Sur téléphone, ils couvrent environ un quart de l'écran, juste au-dessus de la barre de navigation.
- **Recommandation.**
  - Afficher le message une seule fois, puis le ranger dans les réglages de l'assistant ; mémoriser la fermeture durablement.
  - Rendre l'îlot réductible en simple bouton rond.
  - Sur téléphone, le placer dans la barre du bas.
- **Effort.** Faible.

#### 3. Ressaisie de données déjà connues

- **Constat.**
  - Dans Décision > Scores, le calculateur AVAC affiche « Âge maternel 0 » et « IMC 0 » alors que le dossier indique 31 ans.
  - Le partogramme et les courbes de croissance demandent nom, prénom, âge, parité et terme dans des champs libres, sans lien avec le dossier actif.
- **Impact.** Double saisie, et risque d'attribuer un tracé ou une courbe à la mauvaise patiente.
- **Recommandation.**
  - Préremplir chaque calculateur depuis le dossier actif, en signalant les valeurs reprises et en laissant la possibilité de les modifier.
  - Lier partogramme et courbes au dossier actif, avec le bandeau patiente. La saisie libre resterait possible en mode « hors dossier » explicitement signalé.
- **Effort.** Moyen.

#### 4. Champs sans libellé associé

- **Constat.** 49 champs ont pour seul repère un texte voisin ou un texte indicatif dans le champ :
  - partogramme : 22 ;
  - courbes : 13 ;
  - paramètres : 6 ;
  - salle d'attente (formulaire d'arrivée) : 5 ;
  - bridge : 2 ;
  - tableau de bord : 1.
- **Impact.** Champs muets pour un lecteur d'écran. Le clic sur le libellé ne place pas le curseur. Le repère disparaît dès qu'on tape.
- **Recommandation.** Un `<label htmlFor>` visible par champ. Le texte indicatif ne sert qu'aux exemples.
- **Effort.** Faible.

#### 5. Contrastes de la charte

| Association | Contraste | Minimum |
|---|---|---|
| Blanc sur or (#c9a84c) | 2,29 | 4,5 |
| Blanc sur rose (#e8b0ba) | 1,85 | 4,5 |
| Blanc sur teal clair (#1a9a9a) | 3,42 | 4,5 |
| Or utilisé comme couleur de texte (7 endroits) | 2,29 | 4,5 |

Les associations du tableau servent notamment aux initiales des cartes de dossiers (gynécologie en rose, infertilité en or).

- **Recommandation.** Garder les couleurs en fond ou en filet, mais écrire en encre (#1a2e2e) ou en teal foncé dessus. Pour le texte doré, utiliser une variante assombrie (environ #8a6514, contraste supérieur à 4,5).
- **Effort.** Faible.

### P1

#### 6. Navigation redondante et incohérente

- **Constat.**
  - Les mêmes destinations apparaissent à trois endroits : barre latérale, « Actions rapides » (salle d'attente, tableau de bord) et boutons d'en-tête du tableau de bord.
  - La palette de commandes propose « PMA / FIV », qui renvoie sans explication vers la liste des dossiers.
  - Hawae (`/assist`) est dans la palette mais pas dans la barre latérale.
  - « Backup » figure deux fois (Outils, et Documents « Galerie & backup »).
  - Trois notions se recouvrent : Rappels, À traiter, et Suivi > Rappels dans le dossier.
  - À 900 px de hauteur, la barre latérale doit défiler pour atteindre les outils.
- **Recommandation.**
  - Une seule carte de navigation : espaces de travail, outils rangés par usage, Paramètres en bas.
  - Retirer « PMA / FIV » de la palette, ou la faire ouvrir le parcours PMA du dossier actif.
  - Clarifier Rappels (appels aux patientes) et À traiter (boucles cliniques ouvertes) dans les libellés.
- **Effort.** Moyen.

#### 7. « À traiter » : répétitif et sans action sur place

- **Constat.**
  - Chaque examen en retard produit sa propre carte : 10 cartes pour une même patiente enceinte.
  - Aucune action n'est possible depuis la liste : il faut ouvrir le dossier.
  - Des codes techniques sont affichés, par exemple « (HAS-SUIVI-GROSSESSE-2016-E4-1) ».
- **Recommandation.**
  - Grouper par patiente, avec le nombre d'éléments et le plus urgent en tête.
  - Ajouter des actions directes : « Fait », « Patiente contactée », « Reporter ».
  - Afficher la source en clair (« HAS 2016, encadré 4 ») et garder le code en infobulle.
- **Effort.** Moyen.

#### 8. Scores dans le dossier : 22 puces à plat

- **Constat.**
  - Pour une grossesse, la liste contient aussi ménopause, cancer du sein et FIGO ovaire.
  - Le calculateur ouvert par défaut est l'AVAC, alors que la patiente est G0P0 (sans césarienne).
  - La page Scores, elle, range les scores par domaine : les deux écrans ne se comportent pas de la même façon.
- **Recommandation.** Reprendre le rangement par domaine. Mettre en tête les scores pertinents pour le parcours en cours, et ouvrir par défaut le premier pertinent.
- **Effort.** Faible à moyen.

#### 9. Agenda à 1024 px

- **Constat.**
  - Seuls trois jours et demi sont visibles ; le reste demande un défilement horizontal, à cause de la colonne « Aujourd'hui / Prochains RDV ».
  - L'aide repose sur le double-clic, qui ne se découvre pas seul.
- **Recommandation.**
  - En dessous de 1280 px, passer la colonne latérale sous la grille.
  - Ajouter un bouton « Ouvrir le dossier » dans la fiche du rendez-vous.
- **Effort.** Faible.

#### 10. Salle d'attente : formulaire d'arrivée

- **Constat.**
  - Nom, prénom et téléphone se saisissent librement, sans recherche dans les dossiers existants (risque de doublons).
  - L'ouverture du formulaire fait déborder la page de 11 px : la colonne de droite est coupée.
- **Recommandation.**
  - Un champ unique « Patiente » avec autocomplétion sur les dossiers, et « Nouvelle patiente » si elle est inconnue.
  - Corriger la largeur de la grille.
- **Effort.** Moyen.

#### 11. Dossier sur téléphone

- **Constat.**
  - Le bandeau patiente (identité, allergies, terme, Ordonnance / Actions, progression, synchronisation) occupe tout le premier écran ; les étapes commencent en dessous.
  - Il y a deux champs de recherche (barre du haut et liste des dossiers).
  - Le contenu déborde de 5 px.
- **Recommandation.**
  - Sur téléphone, un bandeau compact (nom, terme, allergies) qui se déplie au toucher.
  - Une seule recherche par écran.
- **Effort.** Moyen.

#### 12. Tableau de bord

- **Constat.**
  - La courbe « Consultations / Dossiers modifiés » relie deux points seulement (novembre → décembre). La droite suggère une tendance qui n'existe pas.
  - Le donut et la pyramide des âges n'affichent aucune valeur.
- **Recommandation.**
  - Afficher des barres ou des valeurs tant qu'il y a moins de quatre périodes.
  - Ajouter les effectifs et pourcentages sur les segments.
  - Supprimer les actions rapides déjà présentes dans la barre latérale.
- **Effort.** Faible.

#### 13. Textes trop petits

- **Constat.**
  - Textes de moins de 12 px par page :
    - tableau de bord : 44 ;
    - agenda : 28 ;
    - scores : 25 ;
    - liste des dossiers : 18 ;
    - partogramme et courbes : 12 à 14 ;
    - salle d'attente : compteurs en 10 px.
  - Dans le code : 55 classes `text-[9px]` / `text-[10px]` et 48 tailles inférieures à 11 px dans les feuilles de style.
- **Recommandation.** Plancher à 12 px pour le texte courant, 11 px pour les seules légendes de graphiques. Moins de majuscules espacées (60 usages) : la casse normale se lit plus vite.
- **Effort.** Faible, mais réparti sur de nombreux fichiers.

#### 14. Titres de pages

- **Constat.**
  - La salle d'attente et la liste des dossiers n'ont pas de titre principal (`h1`).
  - Plusieurs pages ont le titre d'onglet générique « HawaeMD — Intelligence clinique… » : dossier, partogramme, certificats, courbes, bridge, protocoles, tableau de bord. Onglets et historique du navigateur deviennent indiscernables.
- **Recommandation.** Un `h1` par page et un titre d'onglet propre à chaque écran. Pour le dossier, éviter le nom de la patiente dans le titre d'onglet (confidentialité à l'écran partagé) et préférer « Dossier — HawaeMD ».
- **Effort.** Faible.

#### 15. Jargon technique visible

- **Constat.**
  - Textes visibles qui relèvent du développement ou de la configuration :
    - « parité HawaeMD v51 » (page Scores) ;
    - « Export JSON backup / Import JSON » dans les documents du dossier ;
    - « Mapping : BPD→o2_bip… » (bridge) ;
    - « Votre Établissement » (salle d'attente, non configuré).
  - Le partogramme propose un « Mode simulation » (travail normal, dystocie, précipité) à côté des vraies données.
  - Le partogramme s'ouvre par défaut sur un référentiel que l'écran lui-même signale « non conforme à l'OMS 2018 ».
- **Recommandation.**
  - Déplacer import et export dans Documents > Sauvegarde.
  - Masquer la table de correspondance du bridge derrière « Détails techniques ».
  - Réserver la simulation au mode enseignement.
  - Proposer par défaut le référentiel conforme. C'est une décision clinique à valider par vous.
- **Effort.** Faible.

#### 16. Deux chemins pour les certificats

- **Constat.**
  - Le dossier propose Documents > Documents (avec un filtre Certificats) et Documents > Certificat.
  - La page Certificats affiche la galerie de modèles au-dessus de son propre titre, puis un second formulaire libre.
- **Recommandation.** Un seul parcours : choisir un modèle, préremplir depuis le dossier, prévisualiser, générer.
- **Effort.** Moyen.

#### 17. Chronologie vide

- **Constat.**
  - La chronologie d'une grossesse à 30 SA est vide (« Aucun événement daté »), alors que DDR, terme et examens attendus sont connus.
  - « Chronologie » et « Historique » se recouvrent.
- **Recommandation.** Alimenter la chronologie avec les jalons du parcours (DDR, échographies, bilans attendus et faits), ou fusionner les deux onglets.
- **Effort.** Moyen.

#### 18. Fenêtres natives du navigateur

- **Constat.** 24 appels à `alert` / `confirm` / `prompt` : PMA 9, partogramme 3, changement d'utilisateur 2, examens 2, etc. Ils bloquent la page, ne suivent pas la charte et ne permettent pas d'annuler proprement.
- **Recommandation.** Une boîte de dialogue de l'application pour les confirmations, et un message discret avec « Annuler » pour les suppressions réversibles.
- **Effort.** Moyen.

### P2 (dette et finitions)

- **19. Cohérence du code d'interface.**
  - Constat :
    - 121 styles en ligne et 123 couleurs hexadécimales en dur dans les composants ;
    - 108 couleurs Tailwind hors charte (rouge, ambre, bleu, gris…) et 171 `!important` ;
    - 12 boutons sans `type` : console admin 9, panneau secrétaire 3, avec risque d'envoi involontaire d'un formulaire ;
    - `assist-panel.tsx` n'est plus utilisé.
  - Recommandation : passer progressivement aux jetons de la charte, au fil des écrans retouchés.
- **20. Liste des dossiers.**
  - Constat : affichage en cartes seulement, sans tri ni pagination ; peu dense au-delà de quelques dizaines de dossiers. Le motif apparaît deux fois sur certaines cartes (« Saignements » puis « Saignements anormaux »).
  - Recommandation : ajouter une vue en liste triable (nom, date, parcours, urgence).
- **21. Animations d'entrée.**
  - Constat : les cartes des listes apparaissent en fondu échelonné. À l'ouverture d'une liste longue, les dernières restent pâles un instant.
  - Recommandation : limiter l'échelonnement aux 6 premiers éléments.
- **22. Couleur d'accent personnalisable** (Paramètres, 8 couleurs).
  - Constat : elle peut faire sortir l'interface de la charte (violet, rose vif).
  - Recommandation : limiter le choix aux teintes de la charte, ou retirer l'option.

## 4. Plan proposé

| Lot | Contenu | Constats |
|---|---|---|
| 1. Lisibilité et accessibilité | Thème sombre, surcouches, libellés, contrastes, tailles de texte, titres de pages, types de boutons | 1, 2, 4, 5, 13, 14, 19 (boutons) |
| 2. Moins de saisie, moins de risque | Préremplissage des calculateurs, partogramme et courbes liés au dossier, arrivée en salle d'attente avec recherche, scores filtrés par parcours | 3, 8, 10 |
| 3. Parcours et navigation | Carte de navigation unique, À traiter groupé avec actions, certificats unifiés, chronologie, dialogues de l'application, agenda et mobile, tableau de bord | 6, 7, 9, 11, 12, 15, 16, 17, 18 |

Le lot 1 change peu de comportements. Les lots 2 et 3 modifient des parcours : chaque changement vous sera présenté avant réalisation, et le choix du référentiel du partogramme (constat 15) reste une décision clinique.

## 5. Avancement

| Lot | État | Commits |
|---|---|---|
| 1. Lisibilité et accessibilité | Fait le 02/12/2026 ; en plus, police du corps de texte rétablie (IBM Plex ne s'appliquait pas) | 64c657a, a9efbdb |
| 2. Moins de saisie, moins de risque | Fait le 02/12/2026, validé tel que proposé (4 changements) | voir ci-dessous |
| 3. Parcours et navigation | Fait le 02/12/2026, 8 changements validés | voir ci-dessous |

Lot 2, vérifié dans le navigateur sur dossiers fictifs :
- Calculateurs du dossier (AVAC, Flamm, ADNEX, croissance fœtale, RPM) : âge, IMC et terme repris, mention « Repris du
  dossier », valeurs modifiables, dossier non modifié (`src/components/scores/contexte-dossier.tsx`).
- Partogramme et courbes : rattachés au dossier ouvert avec bandeau et bouton « Saisie hors dossier »
  (`src/components/patient/lien-dossier.tsx`). Le dossier ouvert est gardé en navigation dans l'application, pas après
  un rechargement complet de la page (comportement existant).
- Arrivée en salle d'attente : dossiers existants proposés dès 2 lettres (sans accents ni casse), dossier choisi
  utilisé directement, annonce « un nouveau dossier sera créé » sinon ; débordement de 11 px corrigé.
- Scores du dossier : rangés par domaine, celui du parcours en tête, scores liés à une césarienne en fin de domaine si
  la patiente est nullipare ou sans césarienne ; aucun score masqué (`src/lib/scores/ordre-dossier.ts`).

Lot 3, vérifié dans le navigateur sur dossiers fictifs :
- Partogramme (décision du 02/12/2026 : « garder les deux et laisser le médecin choisir ») : aucun référentiel imposé ;
  à la première ouverture, choix entre classique et OMS 2018 avec leur source, mémorisé sur le poste et modifiable ;
  grille et alertes affichées seulement après le choix.
- À traiter : une carte par patiente (12 examens en retard = 1 carte), source en clair et code en infobulle, boutons
  « Ouvrir le dossier » et « Planifier un rappel » (formulaire de rappel prérempli ; rien n'est marqué fait depuis la
  liste) — `grouperParPatiente` dans `src/lib/workflow/a-traiter.ts`.
- Navigation : Hawae Assist dans la barre latérale ; « PMA / FIV » retiré de la palette ; sous-titres « Appels aux
  patientes » et « Boucles cliniques ouvertes » ; « Actions rapides » du tableau de bord retirées ; dans la salle
  d'attente, seul le raccourci vers le tableau de bord est retiré (la secrétaire garde « Nouveau dossier » et
  « Dossier actif », absents de sa barre latérale).
- Agenda : colonne latérale sous la grille en dessous de 1280 px. Tableau de bord : barres chiffrées tant qu'il y a
  moins de 4 périodes, effectifs et pourcentages du donut, effectifs de la pyramide des âges.
- Dossier sur téléphone : bandeau compact (nom, allergies, terme, alertes) avec « Plus de détails » ; les étapes
  apparaissent dès le premier écran.
- Jargon : mention de version retirée ; sauvegarde du cabinet (« Exporter la sauvegarde », « Importer une
  sauvegarde ») seulement sur la page Documents ; correspondance du bridge sous « Détails techniques » ; simulation du
  partogramme sous « Enseignement », avec confirmation car elle remplace les observations saisies.
- Certificats : titre en haut, modèles, puis « Certificat libre ».
- Chronologie : origine du terme, DPA et bilans attendus non faits, marqués « prévu » (`jalonsGrossesse`).
- Fenêtres natives : les 22 appels alert / confirm / prompt remplacés par la boîte de dialogue de l'application
  (`src/components/ui/dialogue.tsx`), suppressions en rouge, Annuler toujours disponible ; l'îlot Assist se masque
  pendant une fenêtre modale.

Vérifié ensuite dans le navigateur (02/12/2026), réponses du serveur simulées avec des données fictives (base
injoignable en démonstration) :
- Import de sauvegarde : confirmation ; « Annuler » ne change rien, « Importer » ajoute le dossier et ferme la fenêtre.
- PMA : erreur d'analyse et confirmation de réinitialisation dans la boîte de l'application ; titres corrigés
  (« Action impossible », « Information manquante » au lieu de « Information »).
- Panneau secrétaire : suppression envoyée seulement après confirmation ; ajout de compte envoyé normalement.
- Console admin : suppression d'un médecin, d'une clinique et d'un protocole confirmée ; « Annuler » n'envoie rien ;
  les onglets fonctionnent toujours.

Console admin : les codes d'erreur des routes (dont « db_error ») sont affichés en phrases lisibles (1f7db06).

Finitions P2 (02/12/2026, choix validés : vue tableau + doublon, teintes de la charte, suppression de
`assist-panel.tsx`, passe complète des couleurs) :
- Liste des dossiers : choix Cartes / Tableau mémorisé sur le poste ; tableau triable (patiente, âge, parcours,
  prochaine action, mise à jour), valeurs manquantes toujours en fin ; motif non répété quand l'épisode le reprend
  (`src/lib/dossier/liste.ts`). Cascade d'apparition limitée aux 6 premiers éléments.
- Couleur d'accent : trois teintes de la charte (teal charte, teal vif, teal profond) ; un ancien choix hors charte
  n'est plus appliqué (`src/lib/preferences/accents.ts`). Encre et anthracite écartées : en thème sombre, les
  boutons pleins se confondaient avec le fond.
- `assist-panel.tsx` supprimé (plus importé).
- Couleurs : jetons de statut danger / alerte / succès et `--rose-texte`, mêmes teintes en clair, lisibles en
  sombre ; 106 classes Tailwind hors charte et les couleurs hexadécimales d'interface remplacées ; graphiques et
  canvas lisent la charte à l'exécution (`useCouleursCharte`). Gardées : couleurs des séries de données (courbes
  biologiques, partogramme, réponse PMA) et documents imprimés.
- Défauts corrigés au passage en thème sombre : boutons secondaires blancs à texte clair (tableau de bord), fonds
  blancs en dur de `dossier.css` et `dashboard.css`, états vides ; texte rose pâle illisible en thème clair
  (contraste ≈ 1,3:1) sur 4 styles.
- `!important` : 53 retirés sur 171. Méthode : dans le navigateur, styles calculés de chaque élément comparés avec et
  sans ces déclarations, sur 15 pages et le dossier ouvert (étapes et onglets), en clair et en sombre, sur bureau
  et téléphone : aucune différence. Les 118 restants sont gardés : 36 indispensables (leur retrait change
  l'affichage), 17 liés au survol ou au focus, 12 animations ou impression, 47 non vérifiables sur les écrans
  parcourus, et 6 qui doivent rester tant que leurs concurrents restent marqués.
- Non vérifié : survol et focus des déclarations retirées, écrans non parcourus (console admin, PMA, landing).

Restes des lots (02/12/2026), vérifiés dans le navigateur sur données fictives :
- À traiter (choix validé : « Patiente contactée » et « Reporter », pas de « Fait ») : le contact et le report sont
  enregistrés dans le dossier (champ additif `suiviBoucles`, conservé à la nouvelle consultation). Report de 7 ou
  14 jours ; la carte revient seule à la date, ou dès qu'une nouvelle ligne apparaît ; section « Afficher les
  reportées » avec « Annuler le report ». Une ligne ne disparaît que quand le résultat est saisi dans le dossier.
  L'alerte « Aucun contact depuis l'échéance » se retire une fois un contact noté. (Correction : la barre latérale et
  le tableau de bord n'ont pas de compteur « À traiter » ; seuls les filtres de la page en ont, voir ci-dessous.)
- Agenda : bouton « Ouvrir le dossier » dans la fiche du rendez-vous ; texte d'aide sans double-clic. Correction de
  sécurité : le double-clic ouvrait le premier dossier dont le nom contenait le premier mot du rendez-vous (risque
  d'ouvrir le dossier d'une autre patiente) ; le dossier n'est maintenant retrouvé que par nom exact et unique
  (`src/lib/agenda/dossier-du-rdv.ts`), sinon un message l'explique.
- Salle d'attente : le nom de l'établissement vient du profil praticien ; sans nom, l'heure s'affiche seule.
- Constat en passant : les champs du profil praticien (Paramètres) n'ont pas de libellé associé pour les lecteurs
  d'écran.

Corrections suivantes (02/12/2026), vérifiées dans le navigateur :
- Profil praticien (Paramètres) : chaque libellé est relié à son champ (htmlFor / id) ; logo et signature forment
  des groupes nommés.
- Fenêtres en position fixe : les animations d'entrée de page laissaient un `transform` actif, si bien que la
  fiche de rendez-vous (et les autres fenêtres rendues dans la page) se calaient sur la page et non sur l'écran ;
  page défilée, la fenêtre pouvait s'ouvrir hors de vue. Animations en `backwards` finissant sur `transform: none`.
  La fiche de rendez-vous héritait aussi d'une marge de 24 px (espacement du conteneur) : marge annulée sur les
  9 fenêtres plein écran. Vérifié à 1024 × 560, page défilée de 600 px : fenêtre calée sur l'écran et défilable.
- À traiter : les compteurs des filtres (« Tout », par type) ne comptent plus les cartes reportées.

