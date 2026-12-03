# Vérification des documents et PDF (03/12/2026)

Chaque document a été généré dans le navigateur avec des patientes et un praticien fictifs. Les impressions et les
téléchargements ont été interceptés : rien n'a été imprimé ni enregistré sur le poste. Pour simuler le papier, les
fonds ont été retirés, comme le fait l'impression par défaut de Chrome (option « Graphiques d'arrière-plan » décochée).

## Corrigé dans ce passage

| Défaut | Documents touchés | Correction |
|---|---|---|
| PDF entièrement blanc (3 Ko, aucune image) : html2pdf.js 0.14 recopie le style du bloc caché (`position: fixed; left: -9999px`), la copie reste hors champ et le conteneur photographié fait 0 px | Dossier complet, certificat libre, partogramme, écho T2 | Bloc caché par un hôte hors écran, sans position propre (`src/lib/pdf/html2pdf-export.ts`) |
| Texte coupé à droite : bloc de 210 mm dans une zone imprimable de 190 mm | Les 4 PDF | Le bloc prend la largeur imprimable |
| Schéma fœtal absent du compte rendu T2 dès qu'une valeur est anormale : « < 5e » et « Col court (< 25 mm) » non échappés rendaient le SVG invalide | Écho T2 | Textes échappés ; « 5ee » corrigé en « 5e » (`src/lib/t2-echo/fetus-svg.ts`, test `t2-schema-svg`) |

## Corrigé ensuite (03/12/2026, demande « corrige tout »), vérifié dans le navigateur

Socle commun `src/lib/print/document-commun.ts` (en-tête du praticien avec n° d'ordre, « Fait à …, le … », signature
et cachet, dates en français, règle d'impression des fonds) ; tests `documents-impression`.

- Fonds imprimés : règle `print-color-adjust: exact` sur ordonnance, compte rendu opératoire, calendrier, modèles de
  documents et plan d'injections.
- Ordonnance : date, signature et cachet, n° d'ordre et adresse, colonne « Boîtes ».
- Certificats (modèles) : champ « Patiente » quand aucun dossier n'est ouvert, pointillés à compléter sinon ; terme
  en SA calculé depuis la DDR ; valeurs du dossier et du praticien échappées.
- Certificat libre (PDF) : en-tête du praticien, lieu, date, signature et cachet.
- Compte rendu opératoire : sections vides non imprimées, libellés alignés, signature datée ; fenêtre de saisie
  au-dessus de la barre latérale.
- Calendrier de grossesse : en-tête du praticien et date d'édition, sans emoji, « Groupe sanguin (si inconnu) »
  retiré quand le groupe est connu, cartes non coupées entre deux pages.
- Dossier complet (PDF) : allergies (« Non renseignées » si absentes), traitements, groupe sanguin, antécédents et
  ordonnance en cours ; parcours en clair ; dates en français ; aucune ligne ni section vide ; en-tête du praticien.
- PDF (tous) : typographie de la page neutralisée (espaces irréguliers entre les mots) ; pas de coupure au milieu
  d'une image, d'une ligne de tableau ou d'un titre.
- Partogramme : titres des zones dans leur zone sur fond clair, espaces agrandis, « Zone normale » à droite ;
  accents rétablis ; graphique entier sous le résumé en page 1.
- Écho T2 : mesures imprimées sans âge gestationnel (titre « percentiles : âge gestationnel non saisi ») ; titre et
  libellés accentués ; ligne « Opérateur » sans éléments vides ; « Vigilance : col court (< 25 mm) » quand le col
  mesure moins de 25 mm (même seuil que le schéma). Plus d'âge gestationnel supposé (22 SA par défaut, ou terme du
  jour) : le schéma, le compte rendu et le texte envoyé à l'IA n'affichent des percentiles qu'avec l'âge saisi pour
  l'écho, comme le moteur d'alertes ; « SA » n'est plus doublé.
- Plan d'injections PMA : en-tête du centre, date d'édition, dates en français, consigne sur l'heure du
  déclenchement (seule heure du plan), téléphone du centre.

Non revérifié dans le navigateur : plan d'injections PMA (relu dans le code, types et lint au vert).

## Constats initiaux

### Communs aux documents imprimés
- **Fonds non imprimés** : aucun document ne force l'impression des fonds. Sur papier, le texte blanc sur bandeau
  teal disparaît : en-tête du compte rendu opératoire (type d'intervention, date, médecin), bloc DDR / terme / DPA et
  étiquettes du calendrier de grossesse, en-tête du tableau de l'ordonnance.

### Ordonnance
- Pas de date de prescription, pas de zone signature / cachet (le tampon du profil n'est pas repris), pas de
  numéro d'ordre ni d'adresse du cabinet.
- Nombre de boîtes saisi mais non imprimé.

### Certificats
- Certificat de grossesse (modèle) : nom de la patiente absent (« examiné ce jour , et… ») ; terme en SA vide alors
  que la DDR est saisie (la DPA, elle, est calculée).
- Certificat libre (PDF) : ni en-tête du praticien, ni lieu et date, ni signature.

### Compte rendu opératoire
- Section « Technique opératoire » imprimée vide quand rien n'est saisi ; libellé « Saignement post-opératoire »
  collé à sa valeur.
- Écran : la fenêtre de saisie passe sous la barre latérale (partie gauche masquée).

### Calendrier de grossesse
- Pas d'en-tête praticien ; icônes en emoji ; « Groupe sanguin (si inconnu) » proposé alors qu'il est connu.

### Dossier complet (PDF)
- Allergies, traitements, groupe sanguin et ordonnance absents.
- Spécialité en code brut (« obst »), dates au format AAAA-MM-JJ, sections vides imprimées (écho T2, biologie).
- Pas d'en-tête praticien.

### Partogramme (PDF)
- Titre du graphique sur la courbe ; étiquette « FCF » recouverte par l'axe des contractions ; axe du temps coupé
  sur la page 2.

### Écho T2 (PDF)
- Sans âge gestationnel saisi, BIP / PC / CA / LF ne sont pas imprimés du tout.
- « Compte-rendu echographie » sans accent ; « Opérateur : Médecin · — ».
- Encadré « Morphologie normale » affiché avec un col à 20 mm (à vérifier côté règle clinique).

### PMA
- Plan d'injections : dates au format AAAA-MM-JJ, « Respectez les heures indiquées » sans colonne d'heure, ni
  en-tête du centre ni date d'édition.
- Plan patiente (calendrier de stimulation) : correct ; seules les barres de couleur disparaissent sur papier.

## Toujours non vérifié
- Impression de la page entière du partogramme et des courbes de croissance (`window.print()` de l'écran) : le
  rendu dépend des règles d'impression de la page, non simulables ici.
- Rendu sur une vraie imprimante.
