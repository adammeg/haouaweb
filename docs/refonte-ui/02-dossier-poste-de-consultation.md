# Refonte de l'interface, étape 2 : le dossier en « poste de consultation » (01/12/2026)

Aucune donnée ni fonctionnalité retirée ; vocabulaire inchangé.

| Élément | Avant | Après |
|---|---|---|
| Mise en page (écran ≥ 1280 px) | Tout empilé : en-tête patiente, alertes, étapes, onglets, contenu | **Deux colonnes** : à gauche, la patiente (identité, allergies, groupe, traitements, actions, épisode et prochaine action, alertes), fixe pendant le défilement et défilant seule si elle dépasse l'écran ; à droite, les étapes, les onglets et la saisie, en haut de l'écran |
| Mise en page (< 1280 px) | — | Inchangée : tout empilé, l'en-tête patiente reste collé en haut pendant le défilement |
| Alertes | Une grande carte par alerte, avec emoji (jusqu'à 4 cartes au-dessus des étapes) | **Bande compacte** : les alertes de danger restent toujours affichées ; les avertissements et informations sont regroupés sous « N points à compléter » (titres résumés sur la ligne), qu'un clic déplie ; icônes Lucide par niveau (octogone, triangle, information) |
| Sous-onglets d'anamnèse | Emoji en tête du libellé | Icône Lucide par sous-onglet (motif, cycle, échographie, col, saignements, contraception, ménopause, grossesse, calendrier, partogramme, accouchement, post-partum, T1, morpho, écho T3, consultation, bilan, facteur masculin, PMA) |
| Titres des cartes d'anamnèse | Emoji en tête | Emoji retiré à l'affichage (le texte d'origine n'est pas modifié) |

| Fichier | Rôle |
|---|---|
| `src/components/dossier/dossier-form-view.tsx` | Colonne patiente et zone de travail |
| `src/components/dossier/dossier-alerts-bar.tsx` | Bande d'alertes compacte |
| `src/components/dossier/anamnese-shared.tsx`, `src/lib/ui/sans-emoji.ts` | Icônes des sous-onglets, titres sans emoji |
| `src/styles/design-system.css` | Styles des alertes, des deux colonnes, des sous-onglets |
| `tests/sans-emoji.test.mjs` | Le retrait de l'emoji garde le libellé (« Facteur ♂ », « βhCG ») |

## Vérifié

- 372 tests, types, lint, build de production (dossier 176 kB au premier chargement, +4 kB pour les icônes).
- Navigateur (session de démonstration locale, contrôle d'accès restauré) : à 1440 px, deux colonnes (340 px et le
  reste), alertes résumées puis dépliées, sous-onglets avec icônes ; à 1024 px, tout empilé, en-tête patiente collé en
  haut pendant le défilement (défaut corrigé pendant la vérification) ; à 375 px, aucun défilement horizontal.

## Suite proposée

Étape 3 : écrans de liste (salle d'attente, agenda, À traiter, liste des dossiers), puis scores, PMA, documents,
paramètres, et remplacement des emojis restants.
