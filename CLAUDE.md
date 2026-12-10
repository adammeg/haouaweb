# CLAUDE.md — haouaweb

## Moteur clinique partagé (`moteur/`) : synchroniser avant et après (décision du 10/12/2026)

Le dossier `moteur/` est le moteur clinique Python HawaeMD. Il existe aussi comme dépôt séparé,
`C:\Users\ben khessib iskander\OneDrive\Desktop\hawaemd\hawaemd_rag` (branche `feat/kb-sources-scores-obstetrique`). On peut
le modifier dans l'une ou l'autre copie, depuis n'importe quelle conversation, à condition de :

1. **avant de modifier** un fichier de `moteur/` : `bash moteur/scripts/sync_moteur.sh` (récupère les changements faits
   dans hawaemd_rag) ;
2. modifier, tester (`cd moteur && PYTHONPATH=src python -m hawaemd_rag.engine check`, `test-rules`, `regression`),
   **commiter** sur `refonte/ui` ;
3. **après le commit** : `bash moteur/scripts/sync_moteur.sh` (les deux copies redeviennent identiques ; le script le vérifie).
   `--push` pousse `refonte/ui`, seulement si l'utilisateur le demande.

Le script respecte les fichiers non commités (il s'arrête si un fichier de `moteur/` est en cours de modification) et
s'arrête sur un conflit en laissant la fusion ouverte : résoudre, relancer les contrôles du moteur, commiter, relancer.
Ne jamais copier de fichiers à la main entre les deux copies. Les règles du moteur (signatures du relecteur clinique,
ancrage des seuils, posologies citées) sont décrites dans `moteur/CLAUDE.md` : à lire avant toute modification du moteur.
