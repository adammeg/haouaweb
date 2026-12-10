# Analyse de la batterie de cas cliniques (10/12/2026)

Batterie : 30 dossiers complets (obstétrique, travail et post-partum, urgences du début de grossesse, gynécologie,
ménopause, PMA, oncologie, cardiopathie et grossesse), fichier `tests/vignettes/batterie_cas_cliniques.json`.
Exécution : `PYTHONPATH=src python scripts/batterie_cas_cliniques.py` ; rapport détaillé par cas :
`docs/clinical_engine/BATTERIE_CAS_CLINIQUES.md`.

Résultat brut : 94 éléments affichés (11 alertes), 2 attendus non déclenchés, 31 déclenchements non attendus, aucune
erreur de saisie. Les cas ont d'abord été passés avec des dossiers incomplets (MAP, GEU, IGH, rhésus) : les règles
concernées restaient « indéterminées » faute de données, comportement voulu (donnée absente ≠ négative). Les dossiers ont
été complétés pour séparer ces manques de saisie des vrais défauts du moteur, listés ci-dessous.

## 1. Défauts du moteur, par gravité

### D1 — majeur : message général masqué quand une branche est retenue (corrigé le 10/12/2026)

Quand une règle a des branches (`action_branches`) et qu'une branche s'applique, le moteur affiche **seulement** le
message et les citations de la branche (`engine.py`, comportement de la phase 3). Or 195 règles sur 315 ont des branches
et, dans les lots des 06 au 10/12, le message général porte la conduite commune (précautions, contre-indications,
renvois) et la branche ne fait que la compléter. Dans la batterie, **42 des 94 éléments affichés** perdent ainsi leur
message général. Exemples :

- `GY-AGRSEX-001` (agression sexuelle à 24 h) : seule la prophylaxie VIH est affichée ; la contraception d'urgence, la
  prophylaxie des IST, la vaccination contre l'hépatite B et le suivi psychologique ne le sont pas.
- `OB-T1-001` (stagnation du travail) : la surveillance générale du premier stade n'est pas affichée.
- `OB-CARDIO-VALVE-001` (valve mécanique sous AVK) : le relais à 36 SA et la césarienne si travail sous AVK ne sont pas
  affichés.

Correction proposée (à décider par le relecteur) : afficher le message général **puis** le message de la branche, avec
les citations des deux. Le contenu des règles signées ne change pas (les empreintes restent valides) ; seule la
présentation change. Les règles des 05 et 06/12 dont la branche était conçue comme un message complet de remplacement
devront être relues pour éviter les redites.

**Correction (10/12/2026, décision du relecteur « Oui, corrige »)** : `engine.py` affiche désormais « message général —
message de la branche », avec les citations de la branche en tête puis celles du message général ; la sortie porte aussi
`general_message` et `branch_message`. Aucune règle modifiée, empreintes et signatures inchangées ; non-régression sans
écart, 374 tests OK, évaluation clinique 254/254 ; la batterie ne compte plus aucun message général masqué.

Redites possibles à relire (le message de la branche reprend en partie le message général ; contenu inchangé tant que le
relecteur ne demande pas de modification, qui annulerait la signature) : `OB-HPP-001` (branche « HPP sévère » après
l'en-tête « URGENCE : hémorragie du post-partum »), `GY-ATO-DRAIN-001`, `OB-DPG-NAISS-001`, `GY-IST-LEUCO-001`,
`GY-IST-LEUCO-TTT-001`, `GY-ENDO-TTT-L2-001`. Dans les autres règles à branches, le message général est un intitulé ou
une conduite commune que la branche précise.

### D2 — important : hypertension gravidique non sévère non couverte

V03 (150/95 mmHg à 36 SA) : aucune règle ne réagit. Seule l'HTA sévère (≥ 160/110) est encodée. Les sources sont dans
la base (NICE NG133 2023 : 6 énoncés ; NICE NG201 1.2.26 : adressage sous 24 h pour une première HTA ≥ 140/90 après
20 SA ; OMS prééclampsie 2011 : 23 énoncés). Lot à coder.

### D3 — important : prééclampsie sévère et HPP limitées à l'alerte

- V04 (prééclampsie sévère) : seule l'alerte `OB-HTA-SEV-001` s'affiche ; ni sulfate de magnésium, ni conduite pour la
  naissance (OMS 2011, NICE NG133, ESC 2025 RT13 dans la base).
- V11 (HPP de 1 200 mL) : l'alerte `OB-HPP-001` ne cite aucune posologie, alors que NICE NG235 1.10.35 imprime l'acide
  tranexamique (« 1 g by intravenous injection over 10 minutes ») ; posologie à ajouter au registre, sous signature.

### D4 — modéré : rappels systématiques affichés dans les situations urgentes (corrigé et validé le 10/12/2026)

`OB-IU-DEP-001` (bandelette mensuelle) et `OB-SYPH-VHB-DEP-001` (sérologies non documentées) s'affichent dans 13 et
12 cas de grossesse, y compris la prééclampsie sévère, le travail et la valve mécanique. Proposition : les classer en
« rappels » affichés après les alertes et recommandations, ou les limiter aux consultations prénatales.

### D5 — modéré : variables proches qui ne se relaient pas (corrigé et validé le 10/12/2026)

- L'agression sexuelle (`sexual_assault`) n'active pas la règle de contraception d'urgence `GY-CU-001`, qui attend
  `unprotected_sex` (V28).
- La douleur pelvienne est portée par plusieurs variables (`abdominal_or_pelvic_pain`, `pain_and_abdominal_tenderness`,
  `significant_pain_or_bleeding_concern`, `pelvic_tenderness`) : une saisie sur la « mauvaise » variable laisse une
  urgence non déclenchée (V14 dans sa première version : aucune alerte de GEU).
  Proposition : relations d'implication déclarées dans `variables.json` (par exemple agression sexuelle ⇒ rapport non
  protégé) et regroupement des variables de douleur dans l'interface de saisie.

### D6 — mineur : déclenchements discutables (GY-ENDO-SUSP-001 corrigée le 10/12/2026 ; les deux autres laissées telles quelles)

`GY-ENDO-SUSP-001` déclenchée par une cystite simple (dysurie, V21) ; `OB-DECL-RPM-PRET-001` à côté de la conduite de la
RPM (V06) ; `OB-PER-EXAM-001` affichée au cours de l'HPP (V11). Conformes aux sources, à arbitrer pour l'affichage.

## 2. Ce qui se comporte comme attendu

- Alertes : HTA sévère, HPP, RCF suspect (classification NICE), GEU et orientation directe vers les urgences, valve
  mécanique, sarcome, hystéroscopie : déclenchées avec la bonne branche.
- Posologies : affichées seulement quand la situation correspond (péridurale, lévonorgestrel après agression, progestatifs),
  jamais quand la recommandation est suspendue.
- Données manquantes : les règles restent « indéterminées » ou affichent l'action générale avec la mention « branche
  indéterminée », sans conclure à tort.
- Divergences entre sociétés affichées (HTA sévère, HPP, RPM).

## 3. Prochaines étapes proposées

1. D1 corrigé le 10/12/2026 ; relire les quelques redites listées ci-dessus.
2. Lot HTA gravidique et prééclampsie (D2, D3) ; posologie de l'acide tranexamique (D3).
3. Rappels et implications entre variables (D4, D5).
4. Relecture par le médecin du rapport détaillé, cas par cas, et ajout de nouveaux dossiers à la batterie.
