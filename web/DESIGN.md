# Interface web HawaeMD — plan de design

Note de travail : plan, revue, et ce qui a été changé après revue. Le code suit la version révisée.

## Brief retenu

Le brief n'était pas fourni. `CLAUDE.md` (état au 16/11/2026) liste l'**interface web** comme suite
possible ; c'est l'indice utilisé. Proposition de sujet, à corriger par le client :

- **Sujet** : HawaeMD, interface du référentiel des 169 pathologies et des 162 sociétés savantes.
- **Public** : gynécologue-obstétricien francophone, pressé, sceptique, qui doit savoir *quoi lire* avant
  de décider. Il n'utilisera pas un outil qui a l'air d'un tableau de bord commercial.
- **Tâche principale** : pour une pathologie, obtenir la société savante source, les documents à
  consulter, la priorité — et la preuve (page, section). Et lire un refus quand le référentiel ne couvre pas.

## Ce que le sujet impose au design

Le document est un *référentiel imprimé*, pas une base clinique. Il porte trois choses exploitables :

1. des **codes** (OB-20, GY-16) et des **sections** (OB-D) — un appareil d'index ;
2. deux **glyphes de statut** déjà imprimés : ▲ (document 2024-2026 vérifié) et ● (référence classique à
   reconfirmer) ;
3. une **phrase de refus** : « Ce document ne contient aucune recommandation clinique. »

L'identité de l'outil est donc la **provenance** et l'**abstention**, pas la réponse. C'est là que doit
aller l'audace, et nulle part ailleurs.

## Plan (jetons)

### Couleur — 6 valeurs nommées

| Nom | Valeur | Rôle |
|---|---|---|
| souche | `#E4E7E1` | fond, gris-vert froid de papier non couché |
| feuille | `#FDFDFB` | la fiche, seule surface claire |
| encre | `#1A2430` | texte, bleu-noir (pas de noir teinté `#111`) |
| verdigris | `#2C6B5F` | ▲ document vérifié 2024-2026 |
| ocre | `#7A5A2C` | ● référence classique à reconfirmer |
| grise | `#58605C` | notes marginales, index, texte secondaire |

La couleur ne sert **qu'aux deux statuts du document**. Aucun accent décoratif, aucune teinte de fond
décorative, aucune gamme dégradée.

### Typographie — deux familles, franchement distinctes

- **Spectral** (Production Type) — la question, les titres de fiche, les citations. Serif d'écran,
  dessiné pour le texte long ; c'est la voix du document.
- **Archivo** — codes, index, notes marginales, chiffres tabulaires. La voix de l'appareil.

Échelle 1,25 sur base 16 px : 12,5 / 14 / 16 / 20 / 25 / 31 / 39 / 48,8. Interlignage 1,62 pour le serif,
1,45 pour le grotesque. Justification : **tout à gauche**, fer à droite, jamais centré, jamais justifié.
Largeur de ligne < 78 caractères.

### Mise en page — codex à deux zones

```
┌──────────────────────────────────────────────────────────────────────┐
│ HawaeMD                            version 1.0     27 octobre 2026   │
├───────────────────┬──────────────────────────────────────────────────┤
│ INDEX             │  Quelle société savante pour                    │
│ 169 entrées       │  ⟨ la prééclampsie ⟩ ?                           │
│                   │                                                  │
│ OB-D              │ ┌──────────────────────────────┬───────────────┐ │
│ Grossesse et…     │ │ Prééclampsie, éclampsie      │ page 8        │ │
│  OB-19 HTA…       │ │ et HELLP syndrome            │ section OB-D  │ │
│  OB-20 Prééclamp… │ │ OB-20  Obstétrique           │ priorité 1    │ │
│  OB-21 Diabète…   │ │                              │ cœur de base  │ │
│                   │ │ Sources principales          │               │ │
│ GY-B              │ │ ISSHP, CNGOF, SFAR, FIGO     │               │ │
│  GY-16 Endométri… │ │                              │               │ │
│                   │ │ Documents de référence       │               │ │
│ (défile)          │ │ 1. ▲ ISSHP – 2021 …          │               │ │
│                   │ │ 2. ● ACOG PB 222 – …         │               │ │
│                   │ └──────────────────────────────┴───────────────┘ │
└───────────────────┴──────────────────────────────────────────────────┘
```

La colonne de marge n'est pas un encart : c'est la marge d'une **édition critique**. La provenance
(page, section, priorité) y vit en permanence, elle n'est jamais une note de bas de page qu'on déplie.

### Principes

1. **La citation est le design.** La provenance a sa marge, à hauteur de lecture.
2. **Le refus est un résultat pleine page.** L'abstention garde la même feuille, la même typographie —
   et *pas* de marge, parce qu'il n'y a rien à citer. L'absence de marge est le signal.
3. **Deux couleurs, deux statuts.** Rien d'autre n'est coloré.
4. **Un seul moment audacieux** : la phrase-question, avec le champ de saisie à la place du blanc.
   Tout le reste est calme et discipliné.
5. **La priorité par la graisse, pas par la couleur.** « priorité 1 — cœur de base » est du texte.

## Revue du plan contre le brief (avant d'écrire le code)

J'ai comparé le plan aux défauts de génération listés dans la consigne.

- **Crème chaude + serif d'affichage + terracotta** — évité délibérément : souche *froide* (gris-vert),
  pas de terracotta, et les deux accents sont *sémantiques*, pas décoratifs.
- **Fond près du noir + accent acide** — évité.
- **Presse/quotidien : filets fins, rayon zéro, colonnes denses** — **risque réel, conservé en partie.**
  Les filets restent, mais ils séparent la marge du corps : c'est de l'information, pas de la décoration.
  Il n'y a qu'une feuille, pas une grille de colonnes denses.
- **Kit SaaS : cartes arrondies identiques, ombre douce** — évité : une seule feuille, aucune ombre,
  aucune grille de cartes.
- **Habillage de gabarit** (sur-titre en capitales espacées, points médians, « MOT — fragment », noir
  teinté, monospace pour les petites données, flèche « → » collée aux liens) — évité et **vérifié dans
  le balisage** : aucun sur-titre, pas de point médian, codes en Archivo (pas en monospace), pas de flèche.

**Trois éléments retirés après revue :**

1. Une **bande de légende** sous la question (▲ / ● en capitales espacées) : c'était de l'habillage de
   gabarit. La légende n'apparaît plus que dans la fiche, en deux lignes de phrase, là où elle sert.
2. **Trois pastilles d'exemples** sous le champ : gadgets. Remplacées par l'index réel des 169 entrées,
   qui est du contenu et pas une décoration.
3. Une **apparition en fondu** de la fiche à chaque recherche : mouvement générique sur chaque section.
   Remplacée par un seul geste : le filet de marge se tire de haut en bas quand une fiche *différente*
   arrive, ce qui montre que la preuve est nouvelle.

## Limites assumées

- Les polices sont chargées depuis Google Fonts. Pour un outil clinique, il faudra les héberger
  localement : une requête vers un tiers à chaque ouverture n'est pas acceptable en contexte médical.
- Seules les significations de priorité **P1** sont documentées dans le corpus ; P2 et P3 s'affichent
  sans glose plutôt qu'avec une glose inventée.
- Rien n'est branché sur `service.py` : la recherche est locale, sur les données de `data/kb/`.

## Critique après construction (captures + navigateur)

Trois défauts trouvés aux captures, tous corrigés :

1. Le champ de saisie **coupait le texte** (« OB-2 »). La largeur était estimée en `ch`, unité fausse
   pour du serif ; et le bouton d'effacement natif de `type=search` volait la fin de la ligne.
   Corrigé en mesurant le texte dans un miroir hors écran, bouton natif masqué.
2. L'index était **trié par identifiant** (donc commençait à EC, échographie) alors que le document
   suit un ordre raisonné (OB, GY, ON, PM, EC). L'ordre du document est rétabli.
3. Sur mobile, l'index en hauteur fixe **coupait une ligne en deux**. Remplacé par un index replié
   par défaut, sans hauteur maximale : plus de coupe, et la question remonte en premier écran.

Deux manques trouvés en pilotant la page au navigateur :

4. Cliquer une entrée de l'index ne mettait pas l'adresse à jour, alors que les liens profonds
   (`#OB-20`) existent. `history.replaceState` ajouté.
5. Les glyphes ▲ et ● étaient muets à l'oral. Ils portent désormais un `aria-label` (« Référence
   classique, à reconfirmer »), vérifié dans l'arbre d'accessibilité.

Vérifié dans Chrome : aucun débordement horizontal (`scrollWidth` = `clientWidth`), les deux polices
se chargent, la recherche est insensible aux accents (« diabete » trouve « Diabète »), l'abstention se
rend comme une fiche, et aucune erreur console.

## Régénérer

```bash
python web/build_index.py     # relit data/kb/ et réécrit web/index.html
```

Ouvrir `web/index.html` directement, ou `python -m http.server` depuis `web/`.
