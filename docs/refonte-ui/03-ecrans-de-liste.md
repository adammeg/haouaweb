# Refonte de l'interface, étape 3 : écrans de liste (01/12/2026)

Aucune donnée ni fonctionnalité retirée ; vocabulaire inchangé.

| Écran | Changements |
|---|---|
| Liste des dossiers | Chaque carte affiche, en plus du nom, de l'âge et du motif : **l'épisode en cours** (par exemple « Grossesse : 30 SA + 4 j », « Saignements anormaux »), **l'urgence de la prochaine action** (Urgent, À faire, À prévoir ; le libellé complet en info-bulle) et la **date de mise à jour** — mêmes calculs que l'en-tête du dossier et « À traiter » ; cartes pleines avec élévation au survol ; entrée en cascade ; icônes Lucide (titre, recherche, nouvelle patiente, état vide) |
| Liste des dossiers (défaut corrigé) | Les filtres « Gynécologie / Obstétrique / Infertilité » non sélectionnés étaient **illisibles** (texte blanc sur fond blanc : style prévu pour la barre latérale sombre) ; étiquettes de spécialité en capitales de 9 px peu contrastées : désormais lisibles, couleurs de la palette (rose, sarcelle, or) |
| À traiter | Icône par type de tâche (biologie, col, PMA, prescription, examen sans résultat, résultat à valider, rappel) ; filtres en pastilles, ceux à zéro atténués (toujours cliquables) ; entrée en cascade ; état vide avec icône |
| Salle d'attente | 12 emojis remplacés par des icônes Lucide (file du jour, agenda, rendez-vous, actions rapides, faire entrer, terminer, retirer, état vide) ; les messages de confirmation n'ont plus d'emoji ; boutons « Retirer » et « Supprimer le rendez-vous » dotés d'un libellé accessible |
| Agenda | Bouton de fermeture de la fenêtre de rendez-vous en icône ; le reste hérite déjà de la typographie et des boutons de l'étape 1 |

| Fichier | Rôle |
|---|---|
| `src/components/dossier/dossier-list-view.tsx` | Cartes enrichies, icônes |
| `src/components/a-traiter/a-traiter-client.tsx` | Icônes par type, filtres, état vide, cascade |
| `src/components/salle-attente/salle-attente-client.tsx`, `waiting-room-rdv-sidebar.tsx`, `src/components/agenda/rdv-modal.tsx` | Icônes, libellés accessibles |
| `src/styles/design-system.css` | Icônes dans le texte, états vides, cartes, pastilles, filtres et étiquettes lisibles, thème sombre |

## Vérifié

- 372 tests, types, lint, build de production (dossier 177 kB, À traiter 148 kB, salle d'attente 141 kB, agenda 135 kB).
- Navigateur à 1440 px (session de démonstration locale, contrôle d'accès restauré) : liste des dossiers (épisodes, urgences,
  dates, filtres lisibles), À traiter (icônes, animation terminée en moins d'une demi-seconde), salle d'attente, agenda.
- Les captures « délavées » observées pendant la vérification venaient de la compilation à la volée du serveur de
  développement (page pas encore active), pas de l'interface.

## Suite proposée

Étape 4 : scores, PMA, documents, certificats, paramètres, tableau de bord ; remplacement des emojis restants (environ
270 dans le reste de l'application).
