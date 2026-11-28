# Refonte du workflow, phase 1B : obstétrique (en cours)

Branche `refonte/workflow-episodes`. Phase 1A commitée (`df2a62e`).

## Incrément 1 (29/11/2026) : terme tracé et consultation prénatale

### Fait

| Fichier | Rôle |
|---|---|
| `src/components/dossier/obst-terme-card.tsx` | Carte « Terme de la grossesse » (sous-onglet Grossesse) : DDR et sa certitude, conception (transfert et âge de l'embryon, ou ponction), datation par écho (LCC + terme échographique saisi), tableau des bases avec terme du jour et début, écart DDR / LCC affiché, choix de la base retenue avec **motif obligatoire**, historique |
| `src/lib/workflow/terme-dossier.ts` | Pont terme tracé ↔ champs historiques : `o_ddr` reçoit la date d'origine **retenue** (la DDR réelle reste dans le terme tracé), `o_terme` et `o_dpa` sont recalculés. Reprend la DDR d'un dossier existant |
| `src/stores/hawae-store.ts` | À l'ouverture d'un dossier, le terme et les champs qui en dépendent sont recalculés pour le jour : le terme ne vieillit plus (Assist, bandeau, documents, Hawae lisent `o_terme`) |
| `src/components/dossier/obst-consultation-card.tsx`, `src/lib/workflow/consultation-obst.ts` | Sous-onglet « Consultation » (ex-Surveillance) : **aucune pastille préremplie** (avant : BCF « positif » et MAF « bien perçus » s'affichaient sans saisie), bouton « Examen normal » (constatations seulement, jamais TA, poids, HU ni bandelette), contrôle de la TA et des mesures avec correction en un tap (« 13/8 » → « 130/80 »), « Non fait » explicite pour TA, poids, HU, bandelette |
| `src/lib/workflow/champs.ts` | Registre aligné sur les vraies valeurs (BCF et MAF qualitatifs, bandelette, contractions, œdèmes, deux signes de miniPIERS) |
| `src/lib/workflow/derive.ts`, `src/lib/db/workflow-repository.ts` | Double écriture : le terme tracé du dossier fait foi ; « non fait » arrive dans l'épisode comme état explicite |
| `src/lib/dossier/examens.ts` | Écho de datation : champ « Terme échographique (SA + j) » (saisi, aucune formule codée) |
| `src/types/domain.ts` | Champs additifs `o_terme_obst` et `etatsChamps` |
| `tests/workflow-obst.test.mjs` | 9 tests |

### Vérifié

- 230 tests, contrôle des types, lint, build de production.
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré ensuite) : ancien dossier avec
  `o_terme` figé à « 20 SA » → bandeau à jour ; certitude de la DDR ; datation écho (écart +4 j affiché) ; changement de
  base bloqué sans motif puis appliqué (terme, DPA et bandeau suivent) ; historique ; consultation (aucune valeur par
  défaut, examen normal, correction de la TA, non fait) ; mobile sans débordement.
- Non vérifié : base MongoDB réelle (double écriture testée sur base simulée), dark mode.

### Choix à valider

- `o_ddr` contient désormais la date d'origine **retenue** (équivalent DDR) pour que tous les calculs existants suivent
  une redatation. La DDR réelle est conservée dans le terme tracé et affichée dans la carte.

## Reste à faire dans la phase 1B

1. Premier entretien structuré (§ 6.2) : ATCD obstétricaux à risque, signes, dépistage des violences, facteurs
   aspirine.
2. Biologie par trimestre (§ 6.4) : rappels selon le terme, anti-D, streptocoque B ; VHC.
3. Écho T1 datée (§ 6.5) : chorionicité, FC, régurgitation tricuspide, anomalies précoces ; risque combiné.
4. Module accreta (§ 6.8).
5. Stratification sourcée (§ 6.9) : sources de miniPIERS, FMF, RCIU, thrombose, prématurité, HPP vérifiées dans le RAG ;
   la porte « pas de source, pas d'affichage » appliquée score par score. **Plusieurs de ces sources ne sont pas dans le
   RAG** (voir l'audit) : décision attendue score par score.
6. Accouchement (§ 6.10) et post-partum (§ 6.11), clôture de l'épisode et bascule vers la gynécologie.
7. `contexte_clinique` transmis à Hawae.

Toujours en attente : règle de redatation par la LCC (le terme ne se redate jamais seul), texte du consentement.
