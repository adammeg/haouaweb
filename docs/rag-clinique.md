# Base clinique vérifiée (RAG HawaeMD) dans Hawae

Hawae s'appuie sur la base clinique du dépôt `hawaemd_rag` : 7 701 recommandations et 1 038 passages d'information
extraits de 144 documents (sociétés savantes, OMS, NICE, CNGOF, HAS…), cités tels que publiés, vérifiés sur les sources
et validés par le relecteur clinique du projet (`clinical_review.json`).

## Fonctionnement

- `data/clinical-kb/clinical-kb.json` : base exportée (lue côté serveur uniquement, jamais envoyée au navigateur).
- `src/lib/rag/clinical/` : portage TypeScript du moteur Python (`textnorm.py`, `index.py`, `clinical.py`) :
  recherche hybride BM25 + n-grammes, lexique FR → EN, **porte de confiance** (abstention si le sujet de la question
  n'est pas retrouvé). Le test `tests/clinical-rag.test.mjs` vérifie que le portage sélectionne exactement les mêmes
  éléments que le moteur Python sur les 237 questions de référence (`tests/fixtures/clinical-parity.json`).
- `src/lib/rag/rag-engine.ts`, ordre des preuves transmises au modèle :
  1. ce qui répond à la question : recommandations vérifiées ; à défaut seulement, fiches de synthèse historiques
     (rédigées de mémoire, **non validées**, signalées comme telles au modèle) ;
  2. puis les recommandations vérifiées liées au contexte de la patiente, sans passer devant la question.
  Une relance sans sujet propre (« Et le diagnostic ? ») est cherchée avec le sujet qui la précède.
- Chaque extrait vérifié transmet la société, le document, sa version, la page, le numéro de recommandation, la force de
  recommandation et le niveau de preuve (deux champs distincts, jamais convertis), les divergences et la langue.
- L'index est construit au démarrage du serveur (`src/instrumentation.ts`, environ 3 s, 330 Mo).

## Mettre à jour la base

Après toute modification de la base clinique dans `hawaemd_rag` :

```bash
cd hawaemd_rag
python -P -E scripts/export_web_bundle.py ../../haouaweb   # chemin vers ce dépôt
cd ../../haouaweb
node --import ./scripts/register-ts.mjs --test tests/clinical-rag.test.mjs
```

Le script réécrit `data/clinical-kb/clinical-kb.json`, `tests/fixtures/clinical-parity.json` et
`src/lib/rag/clinical/kb-version.ts`. La version (commit du RAG et empreintes des fichiers) entre dans
`KNOWLEDGE_VERSION` : les réponses de Hawae en cache sont automatiquement invalidées.
