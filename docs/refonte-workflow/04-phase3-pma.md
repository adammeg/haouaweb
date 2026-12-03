# Phase 3 : PMA (proposition du 30/11/2026, à valider avant tout code)

Objet (cahier des charges, audit § 8) : un **cycle PMA = un épisode**, du bilan du couple à la clôture obligatoire et à la
bascule vers la grossesse ; dossier de l'homme séparé ; stimulation, monitorage, déclenchement, ponction, laboratoire
(gamètes et embryons identifiés et tracés), transfert, issue ; stratégie proposée avec sources, décision tracée.

## 1. Existant

| Élément | Où | État |
|---|---|---|
| Profil FIV (âge, IMC, AMH, CFA, SOPK, endométriose, spermogramme, antécédents de cycles) | `src/lib/pma/ivf-types.ts`, `pma-profile-form.tsx`, collection `ivf_records` | Données de l'homme (âge, spermogramme) dans le dossier de la femme |
| Classements POSEIDON et Bologne | `src/lib/clinical/poseidon.ts`, `ivf-engine.ts` | Règles codées, **aucune source dans le RAG** (POSEIDON absent ; Bologne cité une fois par ESHRE FP 2020) |
| Réponse attendue (ovocytes = AMH × 5,4, corrigée par l'âge et le SOPK) | `ivf-engine.ts` `classifyOvarianResponse` | **Sans source** |
| Dose de départ (paliers d'AMH, âge, IMC × 1,15 ou × 0,9) | `calcStartDose` | **Partiellement sourcée** (voir § 2) |
| Score SHO à points (CFA, AMH, âge, SOPK, antécédent, IMC) et stratégie par palier | `calcOhssRisk` | **Sans source** |
| 7 protocoles proposés (antagoniste, PPOS, long, DuoStim, court agoniste, cycle naturel modifié, mini-FIV) | `generateProtocols` | Partiellement sourcé (§ 2) |
| Calendrier de stimulation (dont contrôles d'E2) | `generateCalendar` | Contrôles d'E2 contraires à ESHRE 2025 (§ 2) |
| Suivi de cycle (jour, médicaments, E2, follicules en texte libre) | `IvfProfile.days` (modules) | Non structuré, pas d'épisode |
| Couple | `Couple` dans `src/lib/workflow/types.ts`, index `couples` dans `mongo.ts` | **Type et index seulement** : décision 7 de la phase 1A (dossier de l'homme séparé) non réalisée |
| Ponction, laboratoire, embryons, cryoconservation, transfert, clôture, consentements | — | ✗ |
| Pronostic de succès FIV | — | Retiré en phase 1A |

## 2. Moteur PMA confronté au RAG (ESHRE ovarian stimulation 2025, déjà dans le RAG)

| Règle du moteur | Source du RAG | Verdict |
|---|---|---|
| Prédire la réponse par CFA ou AMH | ESHRE-OS-2025-R001 (forte) | Conforme |
| Corriger la réponse attendue par l'âge ; ajuster la dose par l'IMC | R002 (forte) : âge, IMC, FSH, inhibine, E2, P4, LH **non recommandés** pour prédire la réponse | **Écart** |
| Nombre d'ovocytes attendu = AMH × 5,4 | aucune | **Sans source** |
| Forte réponse attendue : dose réduite | R013 : 100 à < 150 UI (conditionnelle) ; R014 : antagoniste (forte) | Conforme sur le principe ; **seuils d'AMH ou de CFA définissant une forte réponse : absents du RAG** |
| Réponse normale : dose | R016 : dose conventionnelle 150-225 UI, ni réduite ni augmentée (conditionnelle) | **Écart** : le moteur monte à 250-300 UI selon l'âge |
| Faible réponse : ≤ 300 UI | R020 (forte) | Conforme |
| Antagoniste en première intention | R022 (forte) | Conforme |
| Protocole court agoniste (flare-up) proposé | R021 (forte) : si agoniste, **long plutôt que court ou ultracourt** | **Écart** |
| PPOS si freeze-all | R024 (conditionnelle) | Conforme |
| DuoStim | R061 (forte) si pas de transfert frais ; R060 (GPP) préservation urgente | Conforme sous condition |
| Cycle naturel modifié pour très faible réserve | R018 (pas en routine) ; R019 (GPP, possible) | Conforme sous condition |
| Contrôles d'E2 (calendrier, « surveillance E2 rapprochée ») | R079, R080 (conditionnelles) : E2 ou panel hormonal en plus de l'écho **probablement non recommandés** ; R085, R089 | **Écart** |
| Score SHO à points et stratégie par palier | R121 (GPP) : évaluer le risque de forte réponse avant la stimulation ; terminologie : forte réponse ≈ > 18 follicules ≥ 11 mm ou 18 ovocytes ; R094 : ≥ 19 follicules ≥ 11 mm sous agoniste ; R114, R117, R119, R120 : déclenchement agoniste, freeze-all, agoniste dopaminergique | **Score sans source** ; conduites sourcées disponibles |
| Déclencheur : triptoréline 0,2 mg, hCG recombinante 250 µg | R100 (GPP) : 0,1 à 0,4 mg ; R096 : hCG recombinante ou urinaire | Conforme |
| Ponction 34 à 36 h après le déclenchement | aucune | **Sans source** |
| Soutien lutéal par progestérone | R103 (forte), posologies R105 (GPP) | Disponible |
| Identification unique des gamètes et embryons, double vérification | ESHRE-LAB-2026 T04, T11, T12 | Disponible |
| Endomètre : une mesure le jour du déclenchement ou de la ponction | R081, R082 | Disponible |
| Endomètre < 5 mm au transfert | NICE NG257 1.49.3 | Disponible |
| Spermogramme : valeurs de référence | WHO-INF-2025 renvoie aux « valeurs de référence OMS » **sans les donner** | **Valeurs absentes** |
| Classement des blastocystes (Gardner) et des embryons | aucune | **Absent** |
| Gradation du SHO (léger, modéré, sévère, critique) | aucune (ESHRE OS 2025 exclut le traitement du SHO) | **Absente** |

## 3. Sources à ajouter au RAG (téléchargement à autoriser un par un)

| Source | Usage | Accès présumé |
|---|---|---|
| Humaidan et al., POSEIDON, F1000Research 2016 (et Alviggi, Fertil Steril 2016) | groupes POSEIDON | F1000Research en accès libre ; Fertil Steril payant |
| Ferraretti et al., critères de Bologne, Hum Reprod 2011 | mauvaise répondeuse | à vérifier |
| OMS, manuel d'analyse du sperme, 6e édition 2021 | valeurs de référence du spermogramme | libre (OMS) |
| ESHRE/ALPHA, consensus d'Istanbul (2011) et sa mise à jour (2025) | évaluation des ovocytes et des embryons | à vérifier |
| RCOG Green-top 5, syndrome d'hyperstimulation ovarienne (2016) | gradation du SHO, conduite | libre (RCOG) |
| Source de l'intervalle déclenchement-ponction | planning de ponction | à trouver |

Tant qu'une source manque, la règle correspondante n'est pas affichée (« Pas de source, pas d'affichage »).

## 4. Découpage proposé (dans cet ordre)

1. **Mise en conformité du moteur, sans nouvelle donnée** : retirer la réponse attendue « AMH × 5,4 », la correction par
   l'âge et l'IMC, les contrôles d'E2 du calendrier et le protocole court agoniste ; doses par catégorie de réponse
   attendue (R013, R016, R020) ; score SHO remplacé par l'évaluation du risque de forte réponse et les conduites sourcées
   (R094, R114, R117, R119, R120, R121) ; chaque proposition affiche sa source et sa force.
2. **Épisode PMA et couple** : un cycle = un épisode `pma` (ouverture, clôture obligatoire avec issue, bascule vers la
   grossesse avec l'origine du terme « PMA » déjà prévue) ; lien de couple vers le dossier de l'homme, distinct, droits
   séparés.
3. **Bilan du couple** : bilan masculin (questions, spermogramme complet avec valeurs OMS 2021 une fois la source
   ajoutée), caryotype, classification étiologique ; POSEIDON et Bologne affichés seulement une fois sourcés.
4. **Cycle de stimulation structuré** : consentements signés avant la stimulation, protocole, dose, jours de
   stimulation, monitorage écho par ovaire et par taille de follicule (≥ 10, ≥ 14, ≥ 18 mm), courbe folliculaire, une
   mesure d'endomètre, déclenchement (produit, dose, heure exacte), plan d'injections imprimable.
5. **Laboratoire** : ponction (ovocytes MII, MI, GV), FIV ou ICSI, origine du sperme, fécondation (2PN), développement,
   classement des embryons (une fois sourcé), cryoconservation (nombre, stade, support, localisation) ; identifiant
   unique par gamète et embryon ; double vérification journalisée (ESHRE LAB 2026).
6. **Transfert et issue** : préparation, endomètre, embryons transférés, difficulté, soutien lutéal (R103, R105), βhCG,
   écho de datation, complications (SHO gradé une fois sourcé, ponction, GEU, torsion), clôture et bascule.
7. **Suivi et « À traiter »** : boucles ouvertes du cycle (βhCG non revenue, cycle non clôturé, embryons congelés sans
   décision), intégration au tableau « À traiter ».

## 5. Évolutions de données (additives, à approuver)

- Épisode `pma` (structure déjà prévue en phase 1A) et objet `CyclePma` daté : stimulation, monitorage, déclenchement,
  ponction, laboratoire, transfert, issue.
- Collection `couples` utilisée (lien femme-homme), dossier patient de l'homme.
- Les profils FIV existants (`ivf_records`, `ivfProfiles`) et les champs `i_*` actuels restent lus ; rien n'est
  supprimé.

## 6. Décisions attendues

1. Découpage et ordre du § 4.
2. Données de l'homme déjà saisies dans le dossier de la femme (`i_age_h`, `i_spermo`, profil FIV) : les laisser en place
   et saisir désormais dans le dossier de l'homme, ou les recopier vers son dossier quand le couple est créé (copie,
   jamais suppression) ?
3. Dose de départ : la catégorie de réponse attendue (faible, normale, forte) est-elle choisie par le médecin au vu de
   l'AMH et de la CFA (aucun seuil chiffré de forte réponse dans le RAG), ou attend-on une source pour ces seuils ?
4. Téléchargements du § 3.
5. Consentement de la patiente pour Hawae Predict (décision 6 de la phase 1A, texte encore à valider) : le traiter dans
   cette phase ?

## 7. Décisions du 30/11/2026

1. Découpage et ordre du § 4 : **validés**.
2. Données de l'homme saisies dans le dossier de la femme : **recopiées vers son dossier à la création du couple** (copie,
   jamais suppression) ; les saisies suivantes se font dans son dossier.
3. Dose de départ : **le médecin choisit la catégorie de réponse attendue** (faible, normale, forte) au vu de l'AMH et de
   la CFA ; l'application donne la fourchette ESHRE 2025 de cette catégorie.
4. Sources à chercher : POSEIDON et Bologne, manuel OMS 2021 du sperme, consensus d'Istanbul, RCOG GTG 5 (SHO) et une
   source de l'intervalle déclenchement-ponction ; chaque téléchargement sera proposé avec fichier, source et taille.
5. Consentement Hawae Predict : non tranché.

## Incrément 1 (30/11/2026) : moteur PMA mis en conformité avec ESHRE 2025

| Fichier | Changement |
|---|---|
| `src/lib/pma/eshre-os-2025.ts` | Repères ESHRE 2025 utilisés, chacun avec son identifiant RAG et sa force exacte |
| `src/lib/pma/ivf-engine.ts` | Plus de nombre d'ovocytes attendu (« AMH × 5,4 ») ni de correction par l'âge ou l'IMC (R002) ; dose = fourchette de la catégorie de réponse attendue choisie par le médecin (R013 : 100 à < 150 UI ; R016 : 150 à 225 UI ; R020 : pas plus de 300 UI) ; score SHO à points remplacé par R121 et les conduites en cas de forte réponse (R014, R013, R114, R120, R119), antécédent de SHO et SOPK rappelés sans cotation ; protocoles : antagoniste en première intention (R022, R014, R063), PPOS si freeze-all (R024), long agoniste si agoniste (R021), DuoStim (R061, R060), cycle naturel modifié (R018, R019) ; **retirés** : protocole court agoniste (R021) et mini-FIV (aucune source) ; calendrier sans dosage d'E2 (R079), sans ajustement de dose (R043), avec une seule mesure d'endomètre (R082), taille de déclenchement 16 à 22 mm le plus souvent (R084), triptoréline 0,1 à 0,4 mg (R100), progestérone pour le soutien lutéal (R103) ; aucune posologie de produit sans source ; intervalle déclenchement-ponction et délai de la β-hCG marqués « source en attente » |
| `src/lib/pma/ivf-types.ts`, `ivf-api-service.ts` | Champ additif `reponseAttendue` du profil FIV ; version du moteur dans l'analyse ; une analyse enregistrée par l'ancien moteur est recalculée à l'affichage, sans être réécrite |
| `pma-profile-form.tsx`, `pma-analysis-panel.tsx`, `pma-protocol-grid.tsx` | Choix de la réponse attendue avec les fourchettes ESHRE ; indications AMH/CFA non sourcées retirées ; ligne « Adaptation » (dose selon E2, step-up) retirée ; sources affichées sur chaque protocole |
| `src/lib/assist/scores-pma.ts`, `helpers.ts`, `src/lib/workflow/sources.ts` | Assist : score OHSS à points remplacé par le repère R121 et les conduites, sans valeur chiffrée ; source enregistrée (le repère passe la porte d'affichage) |
| `tests/pma-eshre-os.test.mjs` | Chaque repère confronté au RAG (texte et force) ; dose identique quels que soient l'âge et l'IMC ; aucun protocole court ; aucun E2, ajustement ou posologie non sourcée dans protocoles et calendriers ; analyse ancienne recalculée sans réécriture ; Assist sans score chiffré |

**Toujours à traiter** : POSEIDON et Bologne (seuils d'AMH et de CFA du formulaire et des classements) restent en place
jusqu'à l'ajout de leurs sources (incrément 3) ; les jours indicatifs du calendrier (« J5–J6 ») ont disparu avec les
posologies : le calendrier structuré daté arrive à l'incrément 4.

### Vérifié (incrément 1)

- 311 tests (le test de réponses vocales en flux, sensible à la charge, a échoué une fois puis réussi), types, lint, build
  de production (3 avertissements antérieurs).
- Navigateur (dossier fictif, session de démonstration locale, contrôle d'accès restauré) : choix « Réponse attendue »
  avec les fourchettes et références ESHRE, indications AMH/CFA retirées.
- **Non vérifié dans le navigateur** : l'analyse complète, calculée et enregistrée côté serveur (MongoDB absente en
  démonstration locale) ; couverte par les tests unitaires.

## Incrément 2 (30/11/2026) : épisode PMA et couple

Évolutions de données additives (rien n'est supprimé ni renommé) :

| Champ | Rôle |
|---|---|
| `sexe?: "F" \| "M"` | Sexe du dossier ; le dossier du conjoint est « M » (absent : dossier féminin, comme avant) |
| `couple?: LienCouple` | Lien porté par les deux dossiers : identifiant de couple, conjoint, rôle, date du lien, date de la copie |
| `pma_cycles?: CyclePma[]` | Un cycle = un épisode `pma` : ouverture (date, technique : FIV, ICSI, IIU, TEC, préservation), clôture obligatoire avec issue (grossesse, pas de grossesse, pas de transfert, annulé, abandon) |

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/pma-couple.ts`, `pma-couple-card.tsx` | Création du dossier du conjoint depuis le dossier de la femme (sous-onglet « Facteur ♂ ») : son propre dossier, sexe M, spécialité PMA ; **copie** des champs masculins déjà saisis (`i_age_h`, `i_spermo`, `i_spermo_res`, `i_homme_note`), qui restent aussi dans le dossier de la femme ; lien dans les deux sens et bouton pour ouvrir l'autre dossier |
| `src/lib/workflow/pma-cycle.ts`, `pma-cycle-card.tsx` | Sous-onglet « PMA / FIV » : un seul cycle ouvert à la fois, jamais sur le dossier du conjoint ; clôture refusée sans issue ou sans date, ou avec une date antérieure à l'ouverture ; issue « grossesse » : bascule vers le suivi de grossesse avec un terme tracé d'origine PMA (date de transfert et âge de l'embryon, ou date de ponction ; calcul existant), spécialité obstétricale, conception « FIV / ICSI » ou « IAC / IAD » |
| `src/lib/workflow/derive-core.ts`, `src/lib/db/workflow-repository.ts` | Double écriture : un épisode par cycle (`ep-<id>-pma-<cycle>`), ouvert ou clos avec son issue, technique dans les données ; `coupleId` sur l'épisode ; sexe du dossier ; document `couples` écrit depuis le dossier de la femme |
| `tests/pma-couple-cycle.test.mjs` | Création, lien et copie sans suppression ; cycle unique, clôture obligatoire ; bascule (origine = transfert − (âge de l'embryon + 14) jours) ; dérivation par cycle et document de couple |

**Reste à faire** : les valeurs masculines saisies directement dans le profil FIV (concentration, mobilité, morphologie,
fragmentation de l'ADN) seront copiées avec le spermogramme structuré de l'incrément 3.

### Vérifié (incrément 2)

- 315 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (dossier fictif ; session de démonstration locale, contrôle d'accès restauré ensuite) : dossier du conjoint
  créé (sexe M, lien dans les deux sens, âge et spermogramme copiés, toujours présents dans le dossier de la femme) ;
  cycle FIV ouvert ; clôture sans issue refusée ; clôture « grossesse » ; bascule avec transfert J5 le 18/11/2026 :
  origine des SA le 30/10/2026, DPA le 06/08/2027, vue obstétricale.
- Non vérifié : écriture réelle dans MongoDB (absente en démonstration) ; couverte par les tests de dérivation.

### Recherche des sources de la phase 3 (30/11/2026)

| Source | Fichier trouvé | Taille | Accès |
|---|---|---|---|
| POSEIDON (Humaidan, Alviggi, Fischer, Esteves, F1000Research 2016;5:2911) | PDF éditeur, f1000research.com | 1,4 Mo | CC BY |
| Critères de Bologne (Ferraretti, Hum Reprod 2011;26:1616) | — | — | refus d'accès automatique (OUP) : PDF à fournir |
| OMS, manuel du sperme, 6e éd. 2021 | PDF anglais, WHO IRIS | 7,6 Mo | CC BY-NC-SA 3.0 IGO |
| Consensus d'Istanbul mis à jour (Hum Reprod 2025;40:989) | PDF éditeur, dépôt de l'université du Kent | 4,4 Mo | CC BY-NC 4.0 |
| RCOG Green-top 5, SHO (2016) | PDF à l'adresse rcog.org.uk (titre à confirmer au téléchargement) | 0,4 Mo | RCOG |
| Intervalle déclenchement-ponction | aucune recommandation trouvée (études primaires seulement, 32 à 40 h) | — | reste « source en attente » |

## Incrément 3 (30/11/2026) : bilan du couple, POSEIDON et spermogramme OMS 2021

**RAG** (commit `c7ec07e`, 159 documents, 83 tests, évaluation 237/237) : script `build_pma_batch.py`.
- POSEIDON 2016 : critères (texte) et groupes 1 à 4 avec sous-groupes (figure 1 en image, relue sur le rendu de la page 3 ;
  seuils corroborés par le texte) ; 5 énoncés VERIFIED.
- OMS 2021, manuel du sperme : table 8.3 (5e centile et IC 95 % de 7 paramètres) et 4 mises en garde (section 8.1) ;
  11 énoncés VERIFIED. Trois témoins négatifs rejetés. Validation clinique : non encore donnée.

| Fichier | Rôle |
|---|---|
| `src/lib/clinical/poseidon.ts`, `src/lib/workflow/sources.ts` | Seuils du code conformes à la figure 1 (AMH 1,2 ng/mL, CFA 5, 35 ans, < 4 et 4 à 9 ovocytes) ; source enregistrée : le score POSEIDON d'Assist passe désormais la porte d'affichage |
| `src/lib/workflow/spermogramme.ts`, `src/lib/dossier/examens.ts` | Examen daté « Spermogramme (OMS 2021) » (volume, concentration, nombre total, mobilité totale et progressive, vitalité, formes typiques) et « Caryotype » ; chaque valeur comparée au 5e centile, signalée « sous le 5e centile de référence », sans conclusion diagnostique, avec la mise en garde de l'OMS |
| `src/components/dossier/pma-sperme-card.tsx`, `anamnese-inf.tsx` | Sous-onglet « Facteur ♂ » : dans le dossier de l'homme, saisie datée et comparaison ; dans celui de la femme, dernier spermogramme du conjoint en lecture seule et caryotype |
| `src/lib/pma/ivf-profile-mapper.ts`, `ivf-api-service.ts` | Profil FIV : âge et spermogramme du conjoint lu dans son dossier quand le couple est lié (repli sur les champs historiques) |
| `tests/pma-bilan-couple.test.mjs` | Valeurs OMS confrontées au RAG ; comparaison (égal au 5e centile = non inférieur) ; seuils POSEIDON confrontés à la figure ; profil FIV du couple |

**Marqueurs discordants** : la figure POSEIDON joint AMH et CFA par « ; » sans dire comment classer des marqueurs
discordants (AMH basse et CFA ≥ 5, ou l'inverse). **Décision du médecin du 30/11/2026 : réserve basse si l'un des deux
est bas** (comportement conservé).

**Bologne** : inchangé, toujours sans source (PDF attendu).

**Copie du profil FIV** : le formulaire FIV n'a pas de champs propres de concentration, mobilité ou morphologie ; les
données masculines du profil viennent des champs du dossier, déjà copiés à l'incrément 2. Rien d'autre à copier.

### Vérifié (incrément 3)

- 319 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (couple fictif ; session de démonstration locale, contrôle d'accès restauré) : dossier de l'homme, 5 valeurs
  comparées, 3 signalées sous le 5e centile (concentration 12, nombre total 30, formes typiques 3) avec la mise en garde ;
  dossier de la femme, spermogramme du conjoint en lecture seule et caryotype ; aucune erreur de console.
- Non vérifié : profil FIV calculé côté serveur avec le conjoint (MongoDB absente en démonstration) ; couvert par les tests.

## Incrément 4 (30/11/2026) : cycle de stimulation structuré

Évolutions de données additives, dans le cycle PMA (`CyclePma`) : `consentementsSignesLe`, `protocole`, `jours`
(date, gonadotrophine, dose en UI, autres produits), `monitorages` (diamètres des follicules par ovaire en mm),
`declenchement` (produit, dose, date et heure exactes, épaisseur de l'endomètre ce jour). Deux types d'événement
ajoutés à l'union `TypeEvenement` : `stimulation`, `declenchement`.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/pma-stimulation.ts` | Consentements exigés avant le premier jour de stimulation (et pas de jour antérieur à la signature ni à l'ouverture) ; un jour par date ; diamètres « 18, 16, 12 » (virgule entre deux chiffres = décimale) ; nombre de follicules ≥ 10, ≥ 14, ≥ 18 mm par ovaire et au total (simple comptage) ; déclenchement : produit, dose, heure exacte obligatoires, une mesure de l'endomètre (R082) ; plan d'injections |
| `src/components/dossier/pma-stimulation-card.tsx`, `anamnese-inf.tsx`, `src/styles/ux.css` | Sous-onglet « PMA / FIV », cycle ouvert : consentements, jours, monitorages (tableau par ovaire et courbe folliculaire), déclenchement, plan d'injections imprimable (valeurs échappées) ; rappels ESHRE R079, R043, R082 |
| `src/lib/workflow/derive-core.ts`, `types.ts` | Double écriture : chaque jour, monitorage et déclenchement devient un événement daté de l'épisode de son cycle ; date de signature des consentements dans les données de l'épisode PMA |
| `tests/pma-stimulation.test.mjs` | Consentements, tri et remplacement des jours, comptes par ovaire, lecture des diamètres, déclenchement, plan, événements dérivés |

Aucune dose ni taille n'est proposée par l'application : les valeurs sont celles saisies par le médecin ; les repères
ESHRE restent ceux du moteur PMA (incrément 1).

### Vérifié (incrément 4)

- 323 tests (le test vocal sensible à la charge a échoué une fois puis réussi), types, lint, build de production.
- Navigateur (dossier fictif ; session de démonstration locale, contrôle d'accès restauré) : jour refusé sans
  consentements, signature, jour ajouté (FSH 150 UI), trois monitorages (comptes par ovaire, courbe), déclenchement
  (agoniste 0,2 mg, 30/11/2026 à 21:30), bouton du plan ; aucune erreur de console.
- Non vérifié : impression réelle du plan (fenêtre d'impression), écriture dans MongoDB.

## Incrément 5 (30/11/2026) : laboratoire, embryons et traçabilité

**RAG** (commit `ee9d196`, 160 documents, 83 tests, évaluation 237/237) : consensus d'Istanbul 2025, 6 points de consensus
sur le blastocyste et table 9 (système de Gardner : expansion 1 à 6, ICM et TE de A à D ; D pour un blastocyste non
viable) ; 9 énoncés VERIFIED, deux témoins négatifs rejetés. Validation clinique : non encore donnée.

Évolutions de données additives, dans le cycle PMA : `ponction` (date, ovocytes, MII, MI, GV, dégénérés),
`fecondation` (date, FIV, ICSI ou les deux, origine du sperme), `embryons` (identifiant unique dossier-cycle-rang,
statut PN, observations par jour, devenir), `verifications` (étape, date et heure, deux personnes, embryons, concordance).

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/pma-labo.ts` | Ponction après le déclenchement, MII + MI + GV + dégénérés ≤ ovocytes, entiers ; fécondation après la ponction ; embryons jamais plus nombreux que les ovocytes, identifiants uniques et stables ; observations de J1 à J7 (cellules, fragmentation, expansion, ICM, TE ; grades seulement avec le stade d'expansion) ; score de Gardner affiché (« 4AB ») ; vitrification refusée sans support ni localisation ; double vérification par deux personnes distinctes (ESHRE LAB 2026, T12-02), discordance conservée et signalée (T12-03) ; récapitulatif |
| `src/components/dossier/pma-labo-card.tsx`, `anamnese-inf.tsx` | Carte « Laboratoire » du cycle ouvert : ponction, fécondation, création des embryons, tableau, saisie par embryon (observation, devenir), double vérification, alerte de discordance, récapitulatif |
| `src/lib/workflow/derive-core.ts`, `src/lib/db/workflow-repository.ts` | Événements « ponction » et « laboratoire » (fécondation, un par embryon) dans l'épisode du cycle ; chaque double vérification devient une entrée du journal d'audit (« vérification d'identité », identifiant stable, écrite une seule fois, jamais modifiée) |
| `tests/pma-labo.test.mjs` | Sources (Istanbul, ESHRE LAB), cohérence de la ponction et de la fécondation, identifiants, score de Gardner, devenir, double vérification, événements et audit dérivés |

L'application n'attribue aucun score : elle enregistre ceux de l'embryologiste et contrôle leur cohérence. Les
classements du clivage (J2-J3) et de la morula du consensus ne sont pas encore extraits : seuls le nombre de cellules et
la fragmentation sont enregistrés.

### Vérifié (incrément 5)

- 327 tests (le fichier `voice-island`, sensible à la charge, a échoué une fois puis réussi 3 fois seul et en suite
  complète), types, lint, build de production.
- Navigateur (dossier fictif ; session de démonstration locale, contrôle d'accès restauré) : ponction 8 ovocytes dont 6
  MII, fécondation ICSI, deux embryons `p_demo_labo-cl1-E01` et `E02`, observation J5 « 4AB », vitrification refusée sans
  localisation, vérification discordante consignée avec l'alerte ESHRE T12-03 ; aucune erreur de console.
- Non vérifié : écriture des événements et du journal d'audit dans MongoDB (absente en démonstration) ; couverte par les
  tests de dérivation.

## Incrément 6 (30/11/2026) : transfert, soutien lutéal, issue et complications

**RAG** (commit `38801cc`, 161 documents, 83 tests, évaluation 237/237) : RCOG Green-top 5 (SHO, 2016), table 3
(gradation léger, modéré, sévère, critique) et 8 recommandations avec leur grade (lu en fin de ligne) ; 12 énoncés
VERIFIED, deux témoins négatifs rejetés. Licence du document RCOG déclarée détenue le 30/11/2026 (commit RAG `295d266`) ; validation clinique non encore donnée.

Évolutions de données additives, dans le cycle PMA : `transfert` (date, frais ou congelé, embryons, échoguidé,
endomètre, difficile), `soutienLuteal` (produit, voie, dose, début), `complications` (date, type, signes de SHO). Type
d'événement ajouté : `complication`.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/pma-transfert.ts` | Transfert frais : embryons du cycle, passés à « transféré », pas avant la ponction ; transfert congelé : embryons vitrifiés d'un cycle antérieur, sans modifier ce cycle clos ; alerte si endomètre < 5 mm (NICE NG257 1.49.3) ; rappel du transfert échoguidé (1.49.2) ; soutien lutéal (ESHRE 2025 R103, posologies usuelles R105) ; β-hCG lues dans les examens datés après le transfert ; SHO : signes de la table 3, catégorie = la plus grave ayant au moins un signe (note de la table 3), conduites RCOG par catégorie avec leur grade |
| `src/components/dossier/pma-transfert-card.tsx`, `anamnese-inf.tsx` | Carte « Transfert, soutien lutéal et issue » du cycle ouvert |
| `src/lib/workflow/derive-core.ts`, `types.ts` | Événements « transfert » et « complication » (avec la catégorie de SHO) ; soutien lutéal dans les données de l'épisode |
| `tests/pma-transfert.test.mjs` | Repères et forces confrontés au RAG ; signes et règle de gradation ; transferts frais et congelé ; β-hCG ; dérivation |

Toujours sans source : délai du dosage de la β-hCG après le transfert, nombre d'embryons à transférer (recommandation
ESHRE sur le transfert d'un seul embryon non présente dans le RAG) ; rien n'est proposé à leur place.

### Vérifié (incrément 6)

- 331 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (dossier fictif ; session de démonstration locale, contrôle d'accès restauré) : transfert frais de l'embryon
  E01 avec endomètre 4,5 mm et alerte NICE ; SHO avec nausées, ascite à l'échographie et hématocrite > 0,45 classé
  « sévère » avec les 4 conduites RCOG et leur grade ; aucune erreur de console.
- Non vérifié : écriture dans MongoDB (absente en démonstration).

## Incrément 7 (30/11/2026) : parcours PMA dans « À traiter »

Aucune évolution de données. Une boucle s'ouvre seulement à partir d'un fait du dossier ; aucun délai n'est supposé
(délai de la β-hCG toujours sans source).

| Boucle | Ouverte quand | Fermée quand | Urgence |
|---|---|---|---|
| Vérification discordante | une double vérification du cycle ouvert est discordante (ESHRE LAB 2026, T12-03, affichée) | une vérification concordante postérieure de la même étape | haute |
| Transfert sans suivi | transfert enregistré, aucune β-hCG datée après lui ni bilan « grossesse » prescrit depuis l'ouverture | β-hCG reçue ou prescrite (une prescription non revenue a déjà sa propre boucle) | moyenne |
| Clôture attendue | β-hCG reçue après le transfert, ou tous les embryons ont un devenir sans transfert | cycle clos avec son issue | moyenne |
| Embryons conservés | aucun cycle ouvert, dernier cycle clos sans grossesse, embryons vitrifiés jamais transférés depuis | nouveau cycle ouvert ou embryons transférés | basse |

Jamais sur le dossier du conjoint.

| Fichier | Rôle |
|---|---|
| `src/lib/workflow/pma-boucles.ts` | Calcul des quatre boucles |
| `src/lib/workflow/a-traiter.ts`, `src/components/a-traiter/a-traiter-client.tsx` | Type « Parcours PMA », filtre, texte d'introduction |
| `src/lib/workflow/pma-labo.ts`, `pma-labo-card.tsx` | Libellés des étapes de vérification partagés (« fécondation » et non le code interne) |
| `tests/pma-boucles.test.mjs` | Ouverture et fermeture de chaque boucle, source ESHRE confrontée au RAG, dossier du conjoint exclu, intégration à « À traiter » |

### Vérifié (incrément 7)

- 335 tests, types, lint, build de production (3 avertissements antérieurs).
- Navigateur (trois dossiers fictifs ; session de démonstration locale, contrôle d'accès restauré) : filtre « Parcours
  PMA (5) » ; discordance de vitrification en urgence haute avec la référence ESHRE ; transfert du 19/11 sans β-hCG en
  urgence moyenne ; un embryon conservé après un cycle clos sans transfert en urgence basse.
- Non vérifié : rien de propre à cet incrément (calcul uniquement côté client).

## Rapport de fin de phase 3 (30/11/2026)

### Livré

| Incrément | Commit | Contenu |
|---|---|---|
| 1 | `6a26b58` | Moteur PMA conforme à ESHRE 2025 (dose par catégorie de réponse choisie par le médecin, repères sourcés avec leur force) |
| 2 | `6b43228` | Un épisode par cycle, dossier du conjoint lié (copie sans suppression), bascule vers la grossesse |
| 3 | `a32e38d`, `f3664ad` | POSEIDON sourcé (marqueurs discordants : décision du médecin), spermogramme daté comparé à l'OMS 2021, caryotype |
| 4 | `b951129` | Stimulation structurée : consentements, jours, monitorage par ovaire, courbe, déclenchement, plan |
| 5 | `ca664d2` | Laboratoire : ponction, fécondation, embryons identifiés, Gardner, devenir, double vérification au journal d'audit |
| 6 | `23560b0`, `a33e254` | Transfert, soutien lutéal, β-hCG, complications, gradation du SHO (RCOG) |
| 7 | (ce commit) | Parcours PMA dans « À traiter » |

RAG (`hawaemd_rag`, sans dépôt distant) : `c7ec07e` (POSEIDON, OMS 2021), `ee9d196` (Istanbul 2025), `38801cc` (RCOG GTG 5),
`295d266` (licence RCOG) ; 161 documents, 83 tests, évaluation 237/237.

### Données (toutes additives)

`sexe`, `couple`, `pma_cycles` (ouverture, clôture et issue, consentements, protocole, jours, monitorages,
déclenchement, ponction, fécondation, embryons, vérifications, transfert, soutien lutéal, complications) ; champ
`reponseAttendue` du profil FIV ; types d'événement `stimulation`, `declenchement`, `complication`. Rien n'a été
supprimé ni renommé ; les champs `i_*` et les profils FIV existants restent lus.

### Retraits de fonctionnalités (justifiés, proposition validée)

Incrément 1 : protocole court agoniste (ESHRE 2025 R021 le déconseille), mini-FIV (aucune source), nombre d'ovocytes
attendu « AMH × 5,4 » et correction de dose par l'âge ou l'IMC (R002), score SHO à points (remplacé par R121), ligne
d'adaptation de dose selon l'E2 (R079, R043). Les analyses enregistrées par l'ancien moteur sont recalculées à
l'affichage, jamais réécrites.

### En attente

- **Validation clinique** des documents RAG POSEIDON-2016, WHO-SEMEN-2021, ISTANBUL-2025, RCOG-GTG5-2016.
- **Sources** : critères de Bologne (PDF à fournir) ; intervalle déclenchement-ponction ; délai de la β-hCG après
  transfert ; nombre d'embryons à transférer ; classements du clivage et de la morula (Istanbul, non extraits). Rien
  n'est affiché à leur place.
- **Décision** : consentement de la patiente pour Hawae Predict.
- **Non vérifié** : écritures réelles dans MongoDB (absente en démonstration locale) ; couvertes par les tests de
  dérivation. Impression réelle du plan d'injections.
- Poussé sur `refonte/workflow-episodes` après validation.

### Validation (30/11/2026)

Phase 3 validée par le médecin ; poussée sur `refonte/workflow-episodes`. La validation clinique des 4 documents RAG
de la phase (POSEIDON-2016, WHO-SEMEN-2021, ISTANBUL-2025, RCOG-GTG5-2016) reste distincte et en attente.

## Après la validation de la phase : validation clinique et critères de Bologne (30/11/2026)

**Validation clinique** des 4 documents RAG du lot PMA (POSEIDON-2016, WHO-SEMEN-2021, ISTANBUL-2025, RCOG-GTG5-2016)
donnée par le médecin et consignée (commit RAG `2b65d68`).

**Bologne** : le PDF fourni est une revue, pas le consensus original : Younis, Ben-Ami, Ben-Shlomo, J Ovarian Res
2015;8:76 (CC BY 4.0), qui cite les critères de l'ESHRE (Ferraretti 2011). Commit RAG `bd18878`, 162 documents : 4 énoncés
VERIFIED (texte sur pdftotext ; symboles ≤, ≥, > vérifiés sur PDFium, car pdftotext les perd), 4 témoins négatifs
rejetés. Validation clinique donnée par le médecin le 30/11/2026 (commit RAG `4449190`).

Écarts soumis au médecin et décisions du 30/11/2026 :

| Écart | Décision |
|---|---|
| Source secondaire (consensus de 2011 non disponible) | Acceptée, affichée comme telle |
| Seuils en fourchette dans la source (CFA < 5 à 7, AMH < 0,5 à 1,1 ng/mL) ; le code prenait les bornes hautes | Bornes hautes conservées ; la fourchette est affichée |
| Âge : « >40 » p. 1 et « ≥40 » p. 4 de la revue | ≥ 40 ans (comportement conservé) |
| « Autre facteur de risque » non défini par le consensus ; le code déduisait chirurgie ovarienne et endométriose III-IV | Case cochée par le médecin, avec la liste de la revue en rappel ; plus aucune déduction automatique |

Évolution de données additive : `facteurRisquePor?: boolean` dans le profil FIV.

| Fichier | Rôle |
|---|---|
| `src/lib/clinical/bologna.ts` | Seuils, fourchettes et identifiants RAG (configuration, hors interface) ; classification 2 critères sur 3 |
| `src/lib/pma/ivf-engine.ts`, `ivf-types.ts` | `classifyBologna` délègue à la configuration ; version du moteur `eshre-os-2025-bologne` : une analyse enregistrée par l'ancien moteur est recalculée à l'affichage, sans être réécrite |
| `src/components/pma/pma-profile-form.tsx`, `pma-analysis-panel.tsx` | Case « Facteur de risque de mauvaise réponse » avec la liste en rappel ; source et fourchettes affichées sous le résultat de Bologne |
| `tests/pma-bologne.test.mjs` | Seuils confrontés au RAG ; bornes (≥ 40, ≤ 3, < strict) ; facteur de risque seulement coché ; recalcul d'une analyse ancienne |

**Changement de comportement à noter** : une patiente qui était « Bologne + » seulement grâce à une chirurgie ovarienne ou
une endométriose III-IV n'a plus ce critère tant que le médecin n'a pas coché la case.

**Hors source, conservé** : le champ calculé `extremePor` (AMH < 0,5 ng/mL), affiché nulle part, est laissé en place
(décision du médecin du 30/11/2026).

### Vérifié

- 339 tests, types, lint, build de production (3 avertissements antérieurs ; un premier essai a échoué au téléchargement
  des polices Google par `next/font`, le second a réussi). RAG : 83 tests (une erreur au premier passage, non reproduite
  aux deux suivants), évaluation 237/237.
- Navigateur (dossier fictif ; session de démonstration locale, contrôle d'accès restauré) : case et rappel affichés dans
  « Antécédents pertinents », cochée puis décochée.
- Non vérifié : le panneau d'analyse (calculé côté serveur, MongoDB absente en démonstration) ; couvert par les tests.

## Calendrier de stimulation daté (03/12/2026)

**Décision du médecin du 03/12/2026** : en attendant des sources dans le RAG, les délais nécessaires aux dates sont
ceux du centre. Valeurs usuelles proposées par défaut, à valider dans Paramètres (« Délais PMA du centre ») ; toute
modification retire la validation. Chaque date qui en dépend porte la mention « délai du centre », à part des repères
ESHRE sourcés. Point de départ au choix du médecin (premier jour des règles, ou premier jour d'injection) ; recalcul
automatique à partir des faits saisis dans le cycle ouvert.

| Délai du centre (défaut) | Valeur |
|---|---|
| Gonadotrophines | J2 du cycle |
| Antagoniste (protocole fixe, R023) | J6 de stimulation |
| Protocole long : agoniste, désensibilisation | J21 du cycle précédent, 14 j |
| Échographies de monitorage | à partir de J6 de stimulation, tous les 2 j |
| Déclenchement estimé | J11 de stimulation, 21 h (remplacé par l'heure réelle saisie) |
| Ponction | 36 h après le déclenchement |
| Transfert frais | J5 (J2, J3 ou J5 au choix) |
| β-hCG | 14 j après la ponction |
| Début de la progestérone | soir de la ponction (borné à la fenêtre ESHRE 2025 R106 : 0 à 3 j) |
| Cycle naturel modifié | première écho J8, déclenchement estimé J13 du cycle |
| DuoStim | deuxième stimulation 5 j après la première ponction |

Sources ajoutées : ESHRE 2025 R106 (début du soutien lutéal entre le soir de la ponction et J3) et R107 (au moins
jusqu'au test de grossesse), confrontées au RAG avec leur force. Restent sans source, affichés comme délais du centre :
intervalle déclenchement-ponction, délai de la β-hCG, jours de début des traitements.

| Fichier | Rôle |
|---|---|
| `src/lib/pma/delais-centre.ts` | Délais par défaut, bornes de saisie, délais effectifs |
| `src/lib/pma/calendrier-stimulation.ts` | Calcul daté par protocole (antagoniste, PPOS, long, DuoStim, naturel modifié) ; statut saisi, prévu ou estimé ; origine de chaque date |
| `src/lib/pma/calendrier-agenda.ts` | Rendez-vous d'agenda (échographies, contrôle de désensibilisation, ponction, transfert, β-hCG), étiquette stable : un nouvel envoi met à jour au lieu de dupliquer |
| `src/lib/pma/calendrier-impression.ts` | Plan imprimable pour la patiente, sans référence technique ni posologie ; dates estimées « à confirmer » |
| `src/components/pma/pma-calendar-panel.tsx` | Point de départ, résumé, vue liste, vue mois, plan patiente, agenda |
| `src/components/settings/delais-pma-panel.tsx` | Section « Délais PMA du centre » de Paramètres |
| `src/types/domain.ts`, `src/types/practitioner.ts` | Additifs : `CyclePma.calendrier` (point de départ, stade du transfert) ; `delaisPma`, `delaisPmaValidesLe` du profil praticien |
| `tests/pma-calendrier.test.mjs` | Dates par protocole, recalcul depuis les faits saisis, freeze-all, origine de chaque date, bornes, agenda sans doublon, plan patiente |

### Vérifié

- 414 tests, types, lint.
- Navigateur (dossier fictif ; session de démonstration locale, API PMA simulée dans la page faute de base ;
  contrôle d'accès restauré ensuite) : règles le 01/12/2026, protocole antagoniste → stimulation le 02/12, déclenchement
  estimé le 12/12 à 21 h, ponction le 14/12 à 9 h, transfert J5 le 19/12, β-hCG le 28/12 ; déclenchement réel saisi
  le 13/12 à 22 h → ponction 15/12 à 10 h, transfert 20/12, β-hCG 29/12 ; point de départ enregistré dans le cycle ;
  6 rendez-vous ajoutés à l'agenda ; plan patiente rendu ; vue mois et section Paramètres affichées.
- Non vérifié : impression réelle sur papier ; écriture dans MongoDB (absente en démonstration).
- Le service worker de l'application garde en cache les anciens fichiers en développement : le désinscrire pour voir
  une modification.
