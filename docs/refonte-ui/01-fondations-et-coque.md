# Refonte de l'interface, étape 1 : fondations et coque (30/11/2026)

Demande du médecin : refaire l'interface en **gardant les couleurs**, avec des animations ; feu vert pour le reste.
Contraintes de la refonte du workflow toujours valables : pas de changement de données, vocabulaire de l'interface
conservé, arabe de droite à gauche, rien n'est retiré sans accord. Branche `refonte/ui`.

## Direction

| Sujet | Choix |
|---|---|
| Couleurs | Inchangées : sarcelle `#0a5c5c`, or `#c9a84c`, rose poudré `#f4d6da`, crème `#f7f5f0`, encre `#1a2e2e`, thème sombre |
| Typographie | Une seule famille, **IBM Plex Sans**, et **IBM Plex Sans Arabic** dessinée pour l'accompagner (remplacent Poppins, DM Sans et Noto Naskh Arabic) ; chiffres à chasse fixe dans les champs et les valeurs |
| Icônes | **Lucide** (`lucide-react` 1.84.0, licence ISC, installation autorisée le 30/11/2026) à la place des emojis ; 305 emojis dans 77 composants, remplacés écran par écran |
| Mouvement | Bref et utile : il accompagne une action ou un changement d'état ; réglage « réduire les animations » du système respecté |

## Réalisé

| Élément | Avant | Après |
|---|---|---|
| Barre latérale | Icônes dessinées à la main et emojis, halos décoratifs | Icônes Lucide, filet or qui se dessine sur la page active, pastille de la salle d'attente animée ; **mode rail** (icônes seules, libellés en info-bulle), mémorisé sur le poste |
| Compte | Bloc de quatre lignes | Une ligne (compte et bouton de déconnexion), icône seule en mode rail |
| En-tête | Bordure rose et dégradé | Filet discret ; recherche avec touche `Ctrl K` dessinée ; bouton « Sauvegarder » avec icône et rappel `Ctrl S` |
| Étapes du dossier | Fond qui change d'un coup | Contrôle segmenté dont le curseur glisse vers l'étape choisie |
| Onglets du dossier | Fond actif | Soulignement qui se dessine ; le panneau apparaît en fondu à chaque changement |
| Fenêtres | Apparition sèche | Ouverture en douceur, fond voilé |
| En-tête de l'épisode | Barre fixe | La barre de progression se remplit à l'affichage |
| Assistant vocal | Pastille noire ; avis « français local non installé » permanent | Pastille sarcelle ; avis **refermable** (bouton ×), mémorisé pour la session du navigateur, réaffiché si le problème change |
| Navigation mobile | Icônes dessinées à la main | Icônes Lucide |

| Fichier | Rôle |
|---|---|
| `src/styles/design-system.css` | Jetons (mouvement, rayons, filets), typographie, coque, boutons, étapes, onglets, fenêtres, animations, thème sombre |
| `src/app/layout.tsx` | Polices IBM Plex Sans et Plex Sans Arabic |
| `src/components/layout/app-chrome.tsx`, `tools-nav-groups.tsx`, `mobile-bottom-nav.tsx`, `nav-types.ts` | Barre latérale, mode rail, icônes |
| `src/components/auth/logout-control.tsx` | Compte et déconnexion compacts |
| `src/components/dossier/dossier-form-view.tsx` | Position du curseur des étapes ; fondu du panneau |
| `src/components/voice/voice-assistant.tsx` | Avis refermable |

Rien n'est retiré : la recherche d'outils et les groupes repliables de la barre latérale restent (masqués seulement en
mode rail).

## Vérifié

- 371 tests, types, lint, build de production (2 avertissements anciens au lieu de 3 : l'icône inutilisée a disparu) ;
  poids des pages inchangé (dossier 172 kB, À traiter 144 kB).
- Navigateur (session de démonstration locale, contrôle d'accès restauré) : « À traiter » et le dossier en barre dépliée
  puis en rail ; curseur des étapes sur « Décision » ; avis vocal refermé ; thème sombre ; largeur téléphone (navigation du
  bas).

## Étapes suivantes proposées

1. **Dossier, « poste de consultation »** : alertes regroupées en une bande compacte (aujourd'hui jusqu'à quatre grandes
   cartes jaunes au-dessus des étapes), en-tête de la patiente resserré, sous-onglets d'anamnèse avec icônes Lucide.
2. Écrans de liste : salle d'attente, agenda, À traiter, dossiers (cartes, filtres, états vides).
3. Scores, PMA, documents, paramètres ; remplacement des emojis restants.
