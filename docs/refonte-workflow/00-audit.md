# Refonte du workflow HawaeMD : étape 0, audit

Date : 29/11/2026. Branche : `refonte/workflow-episodes`, créée depuis `feat/rag-clinique` (intégration du RAG,
poussée mais pas encore fusionnée dans `main`).
Méthode : lecture du code, recherches ciblées et contrôle de la couverture du RAG. **Aucun code n'a été modifié.**
Statuts : **✅ existe · ◐ partiel · ✗ à créer**. Un « ✅ » signifie que le champ existe ; il ne garantit pas qu'il soit
structuré, sourcé ou relié au moteur comme l'exige le contrat de la section 4.

---

## 1. Synthèse

HawaeMD a déjà beaucoup de matière clinique : des calculateurs (une vingtaine), Hawae Assist (19 scores sur un profil
structuré), un module Morpho T2, le partogramme, une analyse PMA, des examens datés, l'anamnèse commune, l'import de
comptes rendus et le RAG vérifié. Ce qui manque, c'est **la colonne vertébrale du workflow** :

1. **Pas d'épisodes.** Le dossier est une fiche plate unique (environ 320 champs) avec un champ `specialite`. Une
   grossesse, un cycle PMA ou un motif gynécologique ne sont pas des objets : pas d'ouverture, d'issue ni de bascule.
2. **Le stockage ne tiendra pas la refonte.** Chaque médecin a **un seul document MongoDB** (`workspaces`) qui contient
   toutes ses patientes et chaque consultation archivée, chacune étant une copie complète du dossier. Les fichiers joints
   sont aussi dans un document unique par médecin (`doctor_modules`, en base64). MongoDB limite un document à **16 Mo**.
3. **Deux moteurs de scores.** `src/lib/scores/` (calculateurs affichés) et `src/lib/assist/` (Hawae Assist) codent
   chacun ROMA, ADNEX et RCIU de leur côté. Aucun résultat ne porte de source (société, année, section) ni de version de
   référentiel : la règle « pas de source, pas d'affichage » n'est respectée nulle part aujourd'hui.
4. **Un pronostic de succès FIV est affiché** (« ~X % de succès estimé », `pma-analysis-panel.tsx`). Il vient d'un modèle
   logistique maison aux coefficients non sourcés (`scoreIVFPrognosis`), déjà marqué « heuristique » dans le code.
5. **Traçabilité absente.** Pas de journal d'audit, pas de dossier de couple, pas d'identifiant de gamète ou d'embryon,
   pas de double vérification d'identité. Les rappels sont saisis à la main, sans « boucles ouvertes » automatiques.

---

## 2. État des lieux par composant

| Composant | Ce qui existe | Écarts avec le cahier des charges |
|---|---|---|
| **Écrans et navigation** | Pages salle d'attente, agenda, rappels, dossier, PMA, partogramme, scores, courbes, documents, certificats, protocoles, bridge, assist, tableau de bord. Dossier en 4 étapes (Consultation, Décision, Documents, Suivi), bandeau patiente, recherche Ctrl+K, bouton « Continuer : … ». | Pas de timeline par épisode, pas d'écran « À traiter », pas d'indicateur de progression, « prochaine action » limitée au passage d'onglet. |
| **Modèle de données** | `PatientSnapshot` plat (`src/types/domain.ts`), anamnèse commune (socle), examens datés (`examens`), journal du socle. PMA à part : collection `ivf_records` et `ivfProfiles` dans les modules. | Ni épisode, ni couple, ni issue structurée. « Non fait » et « non applicable » ne sont pas distingués de « vide ». Le terme (`o_terme`) est un **texte libre modifiable**, que les scores relisent. |
| **Stockage** | Zustand + localStorage, synchronisé par document entier (`/api/workspace/state`). | Limite de 16 Mo par médecin (patientes, historique) et par médecin pour les fichiers. Pas d'accès par patiente, pas d'historique des modifications. |
| **Moteur de règles / scores** | `lib/assist` : profil normalisé en snake_case (`profile.ts`), 19 scores (FMF T21 et prééclampsie, miniPIERS, CPR, FGR, col, ROMA, ADNEX, POP-Q, PFDI-20, POSEIDON, OHSS, pronostic FIV, IMC, diabète gestationnel, thrombose…), contradictions avec `rule_id`, questions manquantes. `lib/scores` : 20 calculateurs (Bishop, Apgar, Manning, RCF, HPP, HRP, RPM, MFMU, FIGO, rASRM, ménopause, sein, Flamm, GEU…). | Double implémentation. Seuils codés en dur dans le moteur (pas dans une configuration ou le RAG). Sorties sans source ni version. `missing_inputs` existe, mais sans la distinction bloquant / recommandé. |
| **RAG** | Base vérifiée (7 701 recommandations, 144 documents), portage TypeScript fidèle au moteur Python, alimente Hawae (chat et analyse). | Les scores et les alertes n'interrogent pas le RAG. Hawae reçoit le dossier en texte « libellé : valeur », pas un `contexte_clinique` structuré par épisode. |
| **Échographie** | Morpho T2 complète (organes, biométrie, Doppler, placenta, compte rendu IA, PDF). Échographies datées : datation, croissance avec percentiles Salomon, Doppler/BPP, col, pelvienne, infertilité, monitorage. Panneau FMF T1 (conversion en MoM). | Écho T1 pas encore en examen daté (pas de RT, chorionicité, FC, anomalies précoces). Pas de module accreta. Pas de multiples par fœtus. |
| **Import DICOM / OCR** | Bridge : collage d'un **JSON** DICOM SR et OCR (Tesseract) d'une photo d'écran. Import de comptes rendus PDF/photo vers les examens datés, identité masquée avant l'IA. | Pas de lecture de fichier DICOM (pas de parseur). Le Bridge écrit encore dans la Morpho T2, pas dans un examen daté. |
| **PDF** | Dossier, compte rendu opératoire, partogramme, Morpho T2, calendrier obstétrical, certificats (html2pdf). | Pas de synthèse d'épisode (grossesse, cycle PMA) ni de PDF de clôture. |
| **PMA** | Profil FIV, POSEIDON, Bologne, risque OHSS, propositions de protocole, calendrier, suivi de cycle (jour, médicaments, E2, follicules en texte libre). | Pas de couple ni de confidentialité du bilan masculin. Pas de ponction, laboratoire, embryologie (2PN, Gardner, PGT), cryoconservation, transfert, soutien lutéal structurés. Pas de clôture de cycle ni de bascule vers la grossesse. Pronostic de succès affiché. |
| **Rappels / « À traiter »** | Rappels manuels (texte, date, urgence, catégorie, nom de la patiente en texte) et checklists par spécialité. | Pas de génération automatique (examen prescrit sans résultat, frottis en retard, perdue de vue). Rappel non relié à l'identifiant de la patiente. |
| **Journal d'audit** | Seulement le journal de l'anamnèse commune (`socleLog`). | ✗ pour les décisions, le terme, la PMA, les accès. |
| **Hawae Predict** | Pipeline d'entraînement : anonymisation (identité retirée, âge en tranches, identifiant haché), consentement **du médecin**, versionné, collections dédiées. | Pas de consentement **de la patiente**. Les champs PMA de la section 8.10 sont incomplets. Le pronostic est affiché (interdit avant validation). |
| **Hawae Bloom** | Endpoints mobiles `/api/mobile/calendar` et `/api/mobile/stats`, CORS configurable. | Pas d'API patiente (plan d'injections, consentements, rappels). |
| **Journaux serveur** | Erreurs uniquement, sans contenu de dossier. | Risque faible : l'objet d'erreur MongoDB complet est journalisé ; il peut contenir des valeurs en cas d'erreur d'index. À filtrer. |

---

## 3. Champs du cahier des charges

### 3.5 Socle commun
| Champ | Statut | Où / remarque |
|---|---|---|
| Identité, âge, profession | ✅ | anamnèse commune |
| Couverture sociale | ✗ | |
| Médecin traitant | ✗ | |
| Consentements de la patiente | ✗ | seul le consentement du médecin à l'entraînement IA existe |
| HTA, diabète, thyroïde | ✅ | |
| Thrombose / thrombophilie | ✅ | `o_atcd_vte`, `o_thrombophilie` |
| Épilepsie, cardiopathie, néphropathie | ✗ | seulement en texte libre (`atcdMed`) |
| Auto-immun | ◐ | lupus et SAPL seulement |
| ATCD chirurgicaux, allergies, traitements | ✅ / ◐ | texte libre, non structuré (molécule, dose) |
| Familiaux : thrombose, HTA, diabète, sein/ovaire, génétique | ✅ | anamnèse commune |
| Familiaux : col, endomètre, côlon, malformations | ◐ / ✗ | seulement dans « précisions » |
| Tabac | ✅ | |
| Alcool, activité physique | ✗ | |
| Poids, taille, IMC calculé, TA | ✅ | examen clinique |
| Ménarche, cycles (durée, régularité, abondance) | ✅ | |
| Dernier frottis / HPV | ◐ | date et cytologie ; pas de résultat HPV ni de génotype |
| Vaccination HPV | ✗ | |
| Contraception, IST | ✅ | |
| G, P, A | ✅ | nombres saisis, pas calculés |
| Détail par grossesse (issue, terme, mode, poids, complications) | ◐ | texte libre, alimenté par « Nouvel événement » |
| Groupe / Rh | ✅ | |
| Bandeau de risques | ◐ | allergies, groupe, terme ; manquent anticoagulation, alerte Rh négatif, cycle PMA en cours |

### 6. Obstétrique
| Champ | Statut | Où / remarque |
|---|---|---|
| DDR | ✅ | `o_ddr` |
| DDR certaine / incertaine | ✗ | |
| Mode de conception, date de transfert/ponction | ◐ | `o_concept` ; dates ✗ |
| LCC, terme échographique | ◐ | écho de datation ; pas de calcul du terme écho |
| Règle de redatation, DPA | ◐ | DPA = DDR + 280 j (convention 40 SA), codée à deux endroits ; pas de redatation |
| Traçabilité du terme | ✗ | `o_terme` est un texte modifiable |
| ATCD PE, prématurité, césarienne (nombre, indication) | ✅ | anamnèse commune |
| ATCD RCIU, MFIU, HPP, diabète gestationnel ; intervalle césarienne | ✗ / ◐ | texte libre ; « gestationnel » dans diabète |
| Signes sympathiques, symptômes urinaires, vaccinations | ✗ | |
| Dépistage des violences, soutien social | ✗ | |
| Facteurs de risque pour l'aspirine | ◐ | calculés par le score FMF prééclampsie, sans liste explicite |
| Examen : TA, poids, HU, BCF, MAF, œdèmes, contractions, signes de PE | ✅ | |
| Bandelette urinaire (4 paramètres) | ◐ | champ unique |
| Col (toucher / écho) | ✅ | examen clinique + cervicométrie datée |
| Bio T1 (groupe, RAI, NFS, glycémie, TSH, toxo, rubéole, syphilis, VIH, AgHBs, ECBU) | ✅ | bilans datés |
| VHC | ✗ | |
| Marqueurs T1 PAPP-A, βhCG libre, PlGF en MoM | ✅ | panneau FMF |
| HGPO 75 g (seuils IADPSG) | ✅ | seuils codés en mmol/L dans `scores-cross.ts` |
| Bio T3 : NFS, ferritine, RAI, strepto B | ✅ | bilans datés |
| Prophylaxie anti-D (protocole) | ✗ | mention dans le calendrier seulement |
| Écho T1 : LCC, CN, os nasal, DV, artères utérines | ✅ | réparti entre écho de datation et sous-onglet T1/FMF |
| Écho T1 : nombre de fœtus, localisation du sac | ◐ | écho de datation |
| Écho T1 : chorionicité, FC, régurgitation tricuspide, anomalies précoces, col, annexes | ✗ | |
| Risque combiné FMF, risque PE FMF, conseil aspirine | ✅ / ◐ | scores Assist ; conseil non sourcé |
| Écho T2 : biométrie, PFE + percentile, LA, placenta, organes, col, Doppler | ✅ | Morpho T2 |
| Écho T2 : statut « non vu » par organe, anomalie structurée + conduite | ◐ | détection d'anomalies, conduite non sourcée |
| Écho T3 : biométrie et percentiles, PFE, présentation, LA, placenta, IP ombilical, ACM | ✅ | Écho T3 datée |
| Écho T3 : CPR, ductus venosus | ◐ | CPR calculé par Assist ; DV absent de l'écho T3 |
| Bloc RCIU, stades FIGO 2021 et surveillance | ◐ | `scoreFGR` et calculateur RCIU, marqués heuristiques |
| Module placenta accreta | ✗ | simple mention dans le score HPP |
| Stratification PE, RCIU, DG, thrombose, HPP | ✅ | sans source affichée |
| Stratification prématurité | ◐ | longueur du col seulement |
| Partogramme, RCF classifié, Apgar | ✅ | module partogramme, calculateurs |
| Entrée en travail, mode et indication d'accouchement | ◐ | compte rendu opératoire |
| pH / lactates au cordon, déchirures (grade), délivrance, perte sanguine | ✗ / ◐ | |
| Mensurations et transfert du nouveau-né | ✗ | |
| Post-partum (TA, saignements, allaitement, EPDS, contraception, visite 6-8 sem.) | ✗ | |
| Clôture d'épisode et bascule vers la gynécologie | ✗ | |

### 7. Gynécologie
| Champ | Statut | Où / remarque |
|---|---|---|
| Entrée par motif | ◐ | liste de motifs, mais aucun parcours propre à chaque motif |
| Cycle actuel (DDR, jour du cycle, retard, abondance, symptômes, EVA) | ✅ | cycle actuel enrichi |
| Score PBAC | ✗ | |
| Saignements post-ménopausiques | ◐ | |
| Classification PALM-COEIN | ✗ | **absente du RAG** |
| Écho pelvienne (endomètre, myomes, ovaires, masse, O-RADS) | ✅ | écho pelvienne datée, compte rendu, clichés |
| Myomes classés FIGO, adénomyose | ◐ / ✗ | texte libre |
| Biopsie d'endomètre / hystéroscopie | ✗ | |
| Masse : IOTA, ADNEX, O-RADS, ROMA | ✅ | calculateurs + Assist (doublons) |
| Masse : AFP, hCG, LDH chez la femme jeune | ✗ | |
| Endométriose : dysménorrhée, dyspareunie, rASRM | ✅ | |
| Endométriose : dyschésie, dysurie cyclique, #Enzian | ✗ | |
| Prolapsus : POP-Q, PFDI-20 | ✅ | Assist |
| Prolapsus : test de toux, résidu post-mictionnel | ✗ | |
| Sein : BI-RADS, microbiopsie | ✗ | il existe un score de risque mammaire |
| Col : génotype HPV, colposcopie, biopsie, conduite, prochaine échéance | ✗ / ◐ | les arbres CNGOF 2025 sont dans le RAG ; checklist « FCV daté » |
| Contraception : critères d'éligibilité | ✗ | CNGOF 2018 dans le RAG |
| Ménopause : scores | ✅ | |
| Ménopause : contre-indications au THS | ✗ | IMS 2025 / NICE NG23 dans le RAG |
| Infections : prélèvement, partenaire traité, contrôle | ◐ | |
| Oncologie : stadification FIGO | ✅ | calculateur |
| Oncologie : passage en RCP, suivi | ✗ | |
| Boucles ouvertes, écran « À traiter » | ✗ | |

### 8. PMA
| Champ | Statut | Où / remarque |
|---|---|---|
| Dossier de couple lié, droits séparés | ✗ | âge du conjoint et spermogramme sont dans le dossier de la femme, donc non confidentiels |
| Durée d'infertilité, type, tentatives antérieures | ✅ / ◐ | |
| Bilan femme : questions, hormones J2-J3, AMH, sérologies | ✅ | bilans datés + profil FIV |
| CFA par ovaire, volumes ovariens | ✅ | écho d'infertilité + profil FIV |
| HSG, hystéroscopie, cœlioscopie | ✅ | |
| Caryotype | ✗ | |
| Bilan homme : questions (varicocèle, cryptorchidie…) | ✗ | |
| Spermogramme détaillé (valeurs OMS 2021) | ◐ | concentration, mobilité, morphologie, DFI dans le profil FIV ; volume, total et vitalité ✗ |
| Classification étiologique, POSEIDON | ✅ | |
| Stratégie proposée avec sources ; décision et justification tracées | ◐ / ✗ | propositions de protocole non sourcées ; décision non tracée |
| Consentements signés avant stimulation | ✗ | |
| Protocole, gonadotrophine, dose initiale | ✅ | |
| Monitorage (follicules ≥10/14/18 mm par ovaire, endomètre, E2, LH, P4) | ◐ | texte libre dans le cycle ; monitorage daté sans structure par taille |
| Courbe folliculaire et hormonale | ✗ | |
| Plan d'injections envoyé à la patiente | ◐ | calendrier généré, non envoyé |
| Alertes OHSS et mauvaise réponse | ✅ | |
| Déclenchement : produit, dose, heure exacte, ponction à 34-36 h | ◐ | |
| Ponction, ovocytes (MII/MI/GV), FIV/ICSI, origine du sperme | ✗ | |
| Fécondation 2PN, clivage, blastocystes Gardner, PGT-A | ✗ | **Gardner absent du RAG** |
| Cryoconservation (nombre, stade, support, localisation) | ✗ | |
| Identifiant unique par gamète et embryon, double vérification journalisée | ✗ | |
| Transfert (préparation, endomètre, embryons, difficulté, soutien lutéal) | ✗ | |
| βhCG J12-14, écho à 7 SA | ✅ | bilan βhCG, écho de datation |
| Complications (OHSS gradé, ponction, GEU, torsion) | ✗ | |
| Clôture obligatoire du cycle, bascule vers la grossesse | ✗ | |
| Export vers Hawae Predict | ◐ | pipeline existant ; consentement de la patiente ✗ ; pronostic affiché à retirer |

### 9. Transversal
| Élément | Statut | Remarque |
|---|---|---|
| Timeline par patiente, filtrable par épisode | ✗ | historique des consultations + liste d'examens |
| Écran « À traiter » | ✗ | |
| Alertes avec raison et source | ◐ | alertes présentes, sans source |
| Moteur de scores unique, testé une fois | ◐ | deux moteurs |
| Journal d'audit | ✗ | |
| Points d'intégration Hawae Bloom | ◐ | endpoints mobiles calendrier et statistiques |
| Raccourcis clavier | ◐ | Ctrl+K |
| Prochaine action suggérée | ◐ | bouton « Continuer : … » |
| Indicateur de progression d'épisode | ✗ | |

---

## 4. Seuils confrontés au RAG

Test de couverture : chaque thème a été posé au moteur clinique (`retrieveVerifiedEvidence`). Un « oui » signifie
seulement que des passages passent la porte de confiance ; **les valeurs numériques n'ont pas encore été vérifiées**.
Elles le seront, thème par thème, au début de chaque phase.

| Thème | Couverture RAG | Remarque |
|---|---|---|
| HGPO (IADPSG) et glycémie à jeun T1 | Oui | OMS diagnostic DG 2013, CNGOF-SFD 2025 ; un document hors sujet remonte en premier |
| Spermogramme OMS (5e percentile) | Oui | OMS infertilité 2025 ; les valeurs du manuel OMS 2021 sont à confirmer |
| RCIU : définition, stades | Oui | CNGOF RCIU 2013 ; **la stadification FIGO 2021 n'est pas dans le RAG** |
| Aspirine / prééclampsie | Oui | OMS 2011, ESC 2025, ACOG |
| Anti-D | Oui | OMS 2016, NICE NG126 |
| Streptocoque B | Oui | NICE NG201, CDC 2021 |
| Thrombose | Oui | ESC 2025 ; **le RCOG GTG 37a, cité par le score « VTE_RCOG », n'est pas dans le RAG** |
| Accreta | Oui | NICE NG192 |
| OHSS, déclenchement | Oui | ESHRE OS 2025 |
| Transfert d'embryon unique | Oui | NICE NG257 |
| Masse annexielle | Oui | RCOG GTG 62 |
| Col (HPV) | Oui | OMS 2021 ; arbres CNGOF 2025 |
| Contraception, ménopause | Oui | CNGOF 2018 ; IMS 2025, NICE NG23 |
| EPDS | Faible | le passage remonté vient d'un document hors sujet |
| **Col court / prématurité** | **Non** | |
| **Gardner** | **Non** | |
| **PALM-COEIN** | **Non** | |

---

## 5. Risques de régression

- **Migration vers des épisodes :** les champs plats (`o_*`, `g_*`, `i_*`) sont lus par les scores, les alertes, Hawae,
  les PDF, les checklists, l'analyse épidémiologique et l'export d'entraînement. Ils devront rester alimentés pendant la
  transition.
- **Synchronisation hors ligne :** la sauvegarde envoie un document entier. Un découpage par patiente change les
  conflits possibles entre deux postes.
- **Clé de cache des réponses de Hawae :** tout changement du contexte transmis doit faire évoluer les versions.
- **Scores :** unifier les deux moteurs peut changer des résultats affichés. Il faut un test de parité avant fusion.
- **Pronostic FIV :** le retirer de l'affichage change un écran déjà utilisé.

---

## 6. Plan proposé

Le cahier des charges fixe 4 phases. Je propose d'ouvrir la phase 1 par des **fondations communes**, sans lesquelles
l'obstétrique serait à refaire.

**Phase 1A, fondations (additives uniquement, chaque point à valider) :**
1. **Registre des champs** (`src/lib/workflow/fields/`) : identifiant snake_case, type, unité, plage plausible, caractère
   bloquant / recommandé / optionnel, clé RAG. Valeurs explicites « non fait » et « non applicable ».
2. **Modèle d'épisode** : type, dates, état, issue structurée, liens (PMA → grossesse → post-partum). Les champs plats
   restent alimentés.
3. **Stockage** : nouvelles collections par patiente et par épisode, plus un journal d'audit, à côté du document actuel,
   avec double écriture pendant la transition.
4. **Contrat des suggestions** : chaque score ou alerte porte `regle_id`, source, niveau de preuve et version ; affichage
   bloqué sans source. Seuils déplacés dans une configuration versionnée.
5. **`contexte_clinique` structuré par épisode**, transmis au moteur, au RAG et à Hawae.

**Phase 1B, obstétrique :** terme unique et tracé, premier entretien, consultation type « normal en un tap », biologie par
trimestre, écho T1 datée, accreta, stratification sourcée, accouchement, post-partum, clôture et bascule.

**Phase 2, gynécologie · Phase 3, PMA · Phase 4, transversal :** comme dans le cahier des charges. Je propose aussi de
**retirer l'affichage du pronostic FIV dès la phase 1**, puisque c'est une exigence de sécurité.

---

## 7. Décisions attendues avant tout code

1. **Stockage :** ajouter des collections par patiente et par épisode (additif, double écriture), ou rester sur le
   document unique par médecin malgré la limite de 16 Mo ?
2. **Fichiers joints :** les sortir du document unique (GridFS ou stockage objet) ?
3. **Moteur de scores unique :** garder `lib/assist` comme seule implémentation, les calculateurs devenant des vues ?
4. **Pronostic FIV :** le retirer de l'affichage dès la phase 1 ?
5. **Convention de terme :** DPA à 40 SA (actuelle) ou 41 SA ? Quelle règle de redatation par la LCC ?
6. **Consentement de la patiente** pour l'export vers Hawae Predict : à créer, avec quel texte ?
7. **Dossier de l'homme en PMA :** un dossier patient à part entière (droits séparés) ?
8. **Seuils sans source dans le RAG** (FIGO 2021 RCIU, RCOG thrombose, Gardner, PALM-COEIN, col court) : ajouter ces
   documents au RAG, ou valider une source que vous fournissez ?

## 8. Commandes

```bash
npm run dev                                                    # nécessite .env.local (AUTH_SECRET, MONGODB_URI)
node --import ./scripts/register-ts.mjs --test tests/*.test.mjs  # 203 tests au 28/11/2026
npx tsc --noEmit
npx next build
```
