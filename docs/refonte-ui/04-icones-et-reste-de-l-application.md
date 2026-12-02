# Refonte de l'interface, étape 4 : emojis remplacés dans le reste de l'application (01/12/2026)

Point de départ : 462 emojis dans 100 fichiers (composants, bibliothèques, magasins, modèles de documents).

## Méthode

| Origine | Traitement |
|---|---|
| Libellés et titres d'interface commençant par un emoji (« 🔄 Réinitialiser », « 📈 Partogramme OMS ») | Emoji retiré automatiquement dans 63 composants (212 libellés) ; un symbole qui porte un sens au milieu d'un libellé est gardé (« Facteur ♂ ») ; vérifié qu'aucune de ces chaînes ne sert à une comparaison |
| Navigation | Icône Lucide pour chaque onglet des scores (19), section du module PMA (7), filtre des rappels (5), élément de la chronologie, choix de spécialité, type de compte rendu opératoire, niveau de risque d'Assist |
| Icônes isolées et états vides | Icônes Lucide (fermer, modifier, supprimer, rechercher, téléphone, notes, documents, états vides) |
| Textes d'interprétation des bibliothèques (« Normal ✅ », « 🔴 Col court (18 mm) », titres des statistiques) | Emoji retiré à la source dans 78 lignes (`src/lib`, `src/stores`) ; texte inchangé par ailleurs ; ces textes alimentent aussi les PDF et le contexte d'Hawae |
| Champs d'icône des données (catégories de rendez-vous, motifs, calendrier obstétrical, protocoles PMA, modèles de documents) | Données **non modifiées** ; un composant `IconeEmoji` affiche l'icône Lucide correspondante à l'écran |
| Modèles de documents (`src/data`) | Aucun emoji dans le texte des documents produits (seulement des champs d'icône) : rien n'est modifié |
| Page d'accueil publique | Laissée telle quelle (coches typographiques ✓ et ✦) |
| Résumé du rapport d'Assist | L'emoji de niveau de risque en tête de phrase est retiré (le niveau est déjà affiché avec son icône) |

## Défauts d'accessibilité corrigés au passage

Six boutons n'avaient ni libellé ni info-bulle (un lecteur d'écran les annonçait comme « bouton ») : supprimer ou modifier
une mesure de croissance, effacer la recherche des statistiques, fermer le compte rendu opératoire, retirer une ligne
d'ordonnance, supprimer un rappel, supprimer une observation du partogramme. Ils ont désormais un libellé.

## Vérifié

- 372 tests, types, lint, build de production (dossier 181 kB, scores 140 kB).
- Navigateur à 1440 px (session de démonstration locale, contrôle d'accès restauré) : aucun emoji affiché sur les écrans
  scores, rappels, documents, tableau de bord, partogramme, certificats, courbes, protocoles, paramètres, salle d'attente,
  À traiter, ni dans le dossier (module PMA : 7 icônes ; calendrier obstétrical : 11 icônes).

## Reste

Écrans non vérifiés un à un dans le navigateur : console d'administration, clinique, Bridge écho, Hawae (assistant).
