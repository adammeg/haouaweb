# Couverture de l'adaptateur dossier → moteur clinique Python

Fichier généré par `scripts/moteur-couverture.mjs` : ne pas modifier à la main. Correspondances :
`src/lib/moteur/adaptateur.ts`. Une règle est « complète » quand toutes ses variables (`required_variables` et celles de
ses conditions d'applicabilité et de ses critères) peuvent venir du dossier
(directement ou par une variable que le moteur dérive), « partielle » quand une partie seulement, « aucune » sinon.
Complète ne veut pas dire déclenchable : le moteur reste indéterminé si la donnée n'est pas saisie pour la patiente.

Variables du moteur : 640 · alimentées par le dossier : 125 directement, 8 de plus par dérivation.

## Règles

| Périmètre | Règles | Complètes | Partielles | Aucune |
|---|---|---|---|---|
| Toutes | 323 | 120 (37 %) | 138 | 65 |
| Urgences (`emergency`) | 10 | 9 (90 %) | 0 | 1 |
| Alertes (`alert`) | 39 | 18 (46 %) | 13 | 8 |
| Domaine gynecologie | 102 | 26 (25 %) | 31 | 45 |
| Domaine obstetrique | 182 | 85 (47 %) | 87 | 10 |
| Domaine oncologie | 12 | 4 (33 %) | 4 | 4 |
| Domaine pma | 16 | 4 (25 %) | 6 | 6 |
| Domaine senologie | 11 | 1 (9 %) | 10 | 0 |

## Urgences et alertes

| Règle | Type | Gravité | État | Variables manquantes |
|---|---|---|---|---|
| GY-AGRSEX-001 Agression sexuelle : soutien, examen complet ; contraception d'urgence | alert | critical | complète | — |
| GY-TORSION-001 Torsion d'annexe suspectée (ACOG CO 783) | emergency | high | complète | — |
| GY-VIOL-001 Violences conjugales révélées : soutien de première ligne (écoute sans | alert | high | complète | — |
| OB-CARDIO-AORTE-001 Aortopathie et grossesse : voie vaginale si aorte < 40 mm ; 40-45 mm,  | alert | high | complète | — |
| OB-CARDIO-VALVE-001 Valve cardiaque mécanique et grossesse : plan d'anticoagulation écrit, | alert | high | complète | — |
| OB-DECL-CI-001 Déclenchement et situations particulières : pas de déclenchement en ca | alert | high | complète | — |
| OB-DPG-CORTICO-001 Diabète antérieur : corticothérapie anténatale mêmes indications, surv | alert | moderate | complète | — |
| OB-ECLAMP-001 Éclampsie (OMS 2011) | emergency | critical | complète | — |
| OB-GDG-HEMO-001 Début de grossesse : instabilité hémodynamique ou douleur / saignement | emergency | critical | complète | — |
| OB-HAN-COMP-001 Hémorragie anténatale avec retentissement maternel et/ou fœtal (RCOG G | emergency | critical | complète | — |
| OB-HPP-001 Hémorragie du post-partum (NICE NG235, OMS 2023) | emergency | critical | complète | — |
| OB-HTA-001 Hypertension non sévère pendant la grossesse (PA ≥ 140/90 mmHg, < 160/ | alert | high | complète | — |
| OB-HTA-SEV-001 Hypertension sévère pendant la grossesse (PAS ≥ 160 ou PAD ≥ 110 mmHg) | emergency | critical | complète | — |
| OB-HTA-SEV-PP-001 Post-partum : PA répondant à la définition NICE NG133 de l'HTA sévère  | alert | critical | complète | — |
| OB-MFIU-GEM-001 Mort fœtale d'un jumeau : évaluation du jumeau survivant ; monochorial | alert | high | complète | — |
| OB-PALU-001 Paludisme pendant la grossesse : grave, artésunate IV ou IM à tous les | alert | critical | complète | — |
| OB-PE-SEV-001 Prééclampsie sévère : sulfate de magnésium pour prévenir l'éclampsie,  | emergency | critical | complète | — |
| OB-PER-LOSA-REP-001 Lésion du sphincter anal (3e ou 4e degré) : réparation par un opérateu | alert | high | complète | — |
| OB-PLI-HCG-003 Grossesse de localisation indéterminée : hCG en baisse de moins de 50  | alert | high | complète | — |
| OB-PP-ALERTE-001 Signe d'alerte du post-partum : avis médical sans délai (saignement, i | alert | high | complète | — |
| OB-PP-NN-001 Nouveau-né : signe de gravité, évaluation immédiate en urgence ; absen | alert | high | complète | — |
| OB-PROCID-001 Procidence du cordon (RCOG GTG 50) | emergency | critical | complète | — |
| OB-PSY-URGENCE-001 Urgence psychiatrique périnatale : psychose du post-partum suspectée ( | alert | high | complète | — |
| OB-SEPSIS-001 Sepsis maternel : infection avec dysfonction d'organe (définition OMS  | emergency | critical | complète | — |
| OB-SYPH-ECHO-001 Syphilis pendant la grossesse avec signes échographiques de syphilis f | alert | high | complète | — |
| ON-AJA-001 Masse ovarienne suspecte chez l'adolescente ou la jeune adulte : centr | alert | high | complète | — |
| ON-COL-001 Cancer du col de l'utérus : traitement dans les 3 mois ; TEP-TDM à par | alert | high | complète | — |
| EC-PRAEVIA-001 Placenta prævia : prævia majeur ou utérus cicatriciel, échographie ver | alert | high | partielle | `placenta_previa`, `vasa_previa_risk` |
| GY-IGH-COMPL-001 IGH suspectée : éléments évoquant une forme compliquée ou un diagnosti | alert | moderate | partielle | `leukocytosis`, `crp_elevated`, `rectal_syndrome`, `pelvic_collection_on_imaging` |
| GY-IGH-GRAV-001 IGH compliquée avec signes de gravité : prise en charge chirurgicale à | alert | high | partielle | `igh_severity_signs`, `tubo_ovarian_abscess` |
| GY-TURNER-PREG-001 Syndrome de Turner et projet de grossesse ou d'AMP : imagerie cardiova | alert | high | partielle | `turner_syndrome`, `pregnancy_or_art_planned` |
| OB-ACR-001 Arrêt cardiaque pendant la grossesse : réanimation standard (compressi | alert | critical | partielle | `maternal_cardiac_arrest` |
| OB-CHIR-001 Appendicite ou pathologie biliaire pendant la grossesse : appendicecto | alert | high | partielle | `acute_appendicitis`, `biliary_disease_type` |
| OB-DPG-CETO-001 Diabète antérieur, grossesse : cétonémie capillaire si glycémie ≥ 2 g/ | alert | high | partielle | `blood_glucose_current`, `dka_suggestive_signs` |
| OB-DPG-PRECONC-TERATO-001 Diabète antérieur, projet de grossesse : statine, IEC/ARA II ou antidi | alert | high | partielle | `statin_current`, `acei_or_arb_current`, `other_antidiabetic_current` |
| OB-ENDOM-PP-IMG-001 Endométrite du post-partum sans réponse après 72 heures d'antibiothéra | alert | moderate | partielle | `no_improvement_on_antibiotics`, `antibiotic_duration_hours`, `persistent_fever_on_antibiotics` |
| OB-GEM-STT-001 Syndrome transfuseur-transfusé : laser aux stades II à IV ; stade I :  | alert | high | partielle | `ttts_quintero_stage`, `mc_af_discordance` |
| OB-RCF-BRADY-001 Bradycardie aiguë ou décélération prolongée de 3 minutes ou plus : rev | alert | high | partielle | `prolonged_deceleration_3min` |
| OB-RCF-CTG-001 Enregistrement du RCF pendant le travail : classification NICE (normal | alert | high | partielle | `fhr_baseline_bpm`, `contractions_per_10min`, `ctg_variability_category`, `ctg_deceleration_category` |
| OB-RCIU-URG-001 PAG/RCIU avec symptomatologie vasculaire maternelle ou diastole ombili | alert | high | partielle | `efw_percentile`, `maternal_vascular_symptoms`, `umbilical_artery_doppler`, `ductus_venosus_abnormal`, `fetal_pathology_associated` |
| GY-HYSTERO-FLUID-001 Hystéroscopie opératoire : arrêt immédiat si déficit liquidien ≥ 1 000 | alert | critical | aucune | `hysteroscopy_fluid_deficit_ml`, `hysteroscopy_distension_medium`, `hysteroscopy_high_risk_patient` |
| GY-IST-DAB-ORIENT-001 Douleur abdominale basse chez une femme sexuellement active : situatio | alert | high | aucune | `sexually_active`, `abdominal_or_pelvic_pain`, `missed_or_overdue_period`, `recent_delivery_abortion_or_miscarriage`, `abdominal_guarding_or_rebound`, `abnormal_bleeding_beyond_spotting`, `abdominal_mass`, `suspected_cervical_lesion` |
| GY-THM-SAIGN-001 Saignement non programmé sous THM systémique au-delà des délais attend | alert | high | aucune | `menopause_context`, `systemic_hrt_current`, `total_hysterectomy`, `unscheduled_vaginal_bleeding`, `systemic_hrt_months`, `months_since_hrt_change` |
| OB-DE-ACC-001 Dystocie des épaules : prévenir l'obstétricien, McRoberts avec ou sans | alert | critical | aucune | `shoulder_dystocia_current` |
| OB-GEU-SUSP-001 Test de grossesse positif avec sensibilité abdominale, pelvienne ou à  | alert | high | aucune | `pregnancy_test_positive`, `pain_and_abdominal_tenderness`, `pelvic_tenderness`, `cervical_motion_tenderness` |
| OB-PPGL-001 Phéochromocytome ou paragangliome : métanéphrines plasmatiques libres  | alert | high | aucune | `ppgl_suspected_or_known`, `ppgl_biochemically_confirmed` |
| ON-SARC-001 Suspicion de sarcome utérin (myome atypique) : IRM ou échographie expe | alert | high | aucune | `fibroid_suspicious_features`, `unexpected_uterine_sarcoma` |
| PM-SHO-CRIT-001 SHO critique : au moins un critère « critical » du tableau 3 RCOG GTG  | emergency | critical | aucune | `ovarian_stimulation_recent`, `haematocrit`, `tense_ascites_or_large_hydrothorax`, `ohss_wcc_critical`, `oliguria_anuria_critical`, `thromboembolism_current`, `ards` |
| PM-SHO-SEV-001 SHO sévère : au moins un critère « severe » du tableau 3 RCOG GTG 5 | alert | high | aucune | `ovarian_stimulation_recent`, `clinical_ascites`, `urine_output_ml_day`, `urine_output_ml_hour`, `haematocrit`, `sodium`, `osmolality`, `potassium`, `albumin` |

## Variables à recueillir en priorité

Classement : nombre de règles qu'une variable rendrait complètes à elle seule, puis nombre d'urgences et d'alertes concernées.

| Variable | Libellé | Débloque seule | Urgences / alertes | Règles concernées |
|---|---|---|---|---|
| `efw_percentile` | Estimation du poids fœtal : percentile (courbe ajustée) | 1 | 1 | 5 |
| `maternal_cardiac_arrest` | Arrêt cardiaque maternel | 1 | 1 | 1 |
| `shoulder_dystocia_current` | Dystocie des épaules en cours ou survenue à l'accouchement | 1 | 1 | 1 |
| `prolonged_deceleration_3min` | Bradycardie aiguë ou décélération prolongée unique de 3 minutes ou plus | 1 | 1 | 1 |
| `history_breast_cancer_or_dcis` | Antécédent personnel de cancer du sein ou de carcinome canalaire in situ | 1 | 0 | 4 |
| `cystitis_suspected` | Cystite suspectée (appréciation du médecin) | 1 | 0 | 3 |
| `wishes_to_conceive` | Projet de grossesse | 1 | 0 | 3 |
| `eisinger_score` | Score d'Eisinger (indication de consultation d'oncogénétique) | 1 | 0 | 3 |
| `icp_diagnosed` | Cholestase intrahépatique gravidique retenue | 1 | 0 | 2 |
| `iud_in_place` | Dispositif intra-utérin en place | 1 | 0 | 2 |
| `urinary_symptoms` | Symptômes urinaires | 1 | 0 | 2 |
| `hmb_finding` | Résultat du bilan des règles abondantes (aucune pathologie ; myome < 3 cm ne déformant pas la cavité ; myome ≥ 3 cm ; myome sous-muqueux ; adénomyose suspectée ou diagnostiquée) | 1 | 0 | 2 |
| `history_atypical_hyperplasia_or_lcis` | Antécédent d'hyperplasie canalaire ou lobulaire atypique ou de carcinome lobulaire in situ | 1 | 0 | 2 |
| `rai_positive` | Recherche d'agglutinines irrégulières (RAI) positive | 1 | 0 | 1 |
| `incomplete_abortion` | Avortement incomplet (spontané ou provoqué) | 1 | 0 | 1 |
| `missed_abortion` | Grossesse arrêtée (rétention) diagnostiquée | 1 | 0 | 1 |
| `fertility_sparing_wished` | Souhait de préservation de la fertilité | 1 | 0 | 1 |
| `ovarian_cancer_history_treated` | Antécédent de cancer épithélial de l'ovaire traité | 1 | 0 | 1 |
| `mwho_class` | Classe de risque mWHO 2.0 de la cardiopathie (ESC 2025) | 1 | 0 | 1 |
| `pruritus_normal_skin` | Prurit sur peau d'aspect normal pendant la grossesse | 1 | 0 | 1 |
| `iud_insertion_planned` | Pose d'un DIU envisagée | 1 | 0 | 1 |
| `hormonal_contraception_initiation` | Début d'une contraception hormonale envisagé | 1 | 0 | 1 |
| `contraception_context` | Consultation de contraception | 1 | 0 | 1 |
| `extraction_considered_before_34` | Extraction fœtale envisagée avant 34 SA | 1 | 0 | 1 |
| `prior_fgr_lt3_birth_lt34` | Antécédent de RCIU sévère (< 3e percentile) ayant entraîné une naissance avant 34 SA | 1 | 0 | 1 |
| `prior_pe_lt34_or_fgr_lt5_vascular` | Antécédent de prééclampsie < 34 SA et/ou de RCIU < 5e percentile d'origine vasculaire probable | 1 | 0 | 1 |
| `uncomplicated_pregnancy` | Grossesse sans complication (appréciation du médecin) | 1 | 0 | 1 |
| `prelabour_rom_term` | Rupture des membranes avant le travail à terme (à partir de 37+0 SA) | 1 | 0 | 1 |
| `carrier_screening_context` | Projet de grossesse ou grossesse : discussion du dépistage des porteurs | 1 | 0 | 1 |
| `gamete_donation_role` | Don de gamètes ou d'embryons : rôle (donneuse ou donneur ; couple ou personne receveuse) | 1 | 0 | 1 |
| `chronic_pelvic_pain` | Douleur pelvienne chronique | 1 | 0 | 1 |
| `suspected_macrosomia` | Suspicion de macrosomie fœtale | 1 | 0 | 1 |
| `recurrent_implantation_failure` | Échecs d'implantation répétés (ESHRE) | 1 | 0 | 1 |
| `art_cycle_planned` | Cycle de FIV/ICSI prévu | 1 | 0 | 1 |
| `second_trimester_scan_planned` | Échographie morphologique du deuxième trimestre prévue | 1 | 0 | 1 |
| `third_trimester_scan_planned` | Échographie du troisième trimestre prévue | 1 | 0 | 1 |
| `lynch_carrier` | Porteuse d'une mutation constitutionnelle du syndrome de Lynch | 1 | 0 | 1 |
| `endometriosis_imaging_stage` | Endométriose : étape du parcours d'imagerie (première intention ; échographie négative ou douteuse après échec du traitement médical ; bilan préopératoire ; discordance entre échographie, IRM et clinique) | 1 | 0 | 1 |
| `pelvic_exam_context` | Motif de consultation (pour l'indication de l'examen pelvien, CNGOF 2023) | 1 | 0 | 1 |
| `obstetric_fistula_repair_done` | Réparation chirurgicale d'une fistule obstétricale urinaire simple | 1 | 0 | 1 |

## Correspondances actuelles

| Variable du moteur | Champ(s) du dossier | Note |
|---|---|---|
| `pregnant` | `specialite`, `o_accouchement`, `o_episode_cloture` | dossier obstétrical ouvert, sans accouchement validé ni clôture = grossesse (dérivation validée le 04/12/2026) |
| `postpartum` | `o_accouchement.naissance`, `o_episode_cloture` | post-partum = 42 jours après une naissance validée (OMS 2022, période postnatale ; D7 décidé le 10/12/2026) |
| `postpartum_blood_loss_ml` | `o_accouchement.perteSanguineMl`, `o_accouchement.perteMesuree` | perte de l'accouchement validé, datée du jour de la naissance ; mesurée ou estimée (l'estimation visuelle sous-estime : transmise aussi, décision du 10/12/2026) |
| `perineal_tear_degree` | `o_accouchement.perinee` | degré NICE NG235 1.12.3 saisi à l'accouchement validé, daté de la naissance |
| `instrumental_vaginal_birth` | `o_accouchement.mode` | ventouse, forceps ou spatules = oui ; autre mode saisi = non |
| `postpartum_haemorrhage` | `o_accouchement.complicationsMaternelles` | « Hémorragie du post-partum » cochée = oui ; non cochée = non transmis (une liste non cochée n'est pas un « non ») |
| `eclampsia` | `o_accouchement.complicationsMaternelles` | « Éclampsie » cochée = oui ; non cochée = non transmis |
| `unexplained_infertility` | `i_cause_inf` | « Inexpliquée » = oui ; autre cause établie = non ; « non établie » = non transmis |
| `intimate_partner_violence_disclosed` | `o_violences` | question posée : oui / non ; « non posée » et « refus de répondre » = non transmis |
| `abnormal_vaginal_discharge` | `g_leuco` | purulentes, malodorantes ou caséeuses = oui ; physiologiques ou absentes = non ; « abondantes » seules = non transmis (abondance possiblement physiologique) |
| `efw_g` | `examen pfe`, `t2_pfe`, `o_pfe` | examen daté d'abord ; sinon échographie du 2e/3e trimestre datée (t2_date) ; sinon champ de consultation |
| `breech_presentation` | `ec_presentation`, `o_pres` | siège = oui ; céphalique ou transverse = non ; « non précisée » = non transmis ; grossesse en cours seulement |
| `breastfeeding` | `o_postpartum.allaitement` | dernier contact postnatal daté : maternel exclusif ou mixte = oui ; artificiel = non |
| `stillbirth_current` | `o_episode_cloture.issue` |  |
| `post_abortion` | `o_episode_cloture.issue` | même durée de 42 jours, par convention (la définition OMS 2022 vise la naissance ; D7 décidé le 10/12/2026) |
| `ga_days` | `o_terme_obst`, `o_terme` |  |
| `birth_date` | `ddn` | âge seulement : date reconstruite (âge révolu à la date de référence), jamais la date de naissance |
| `parity` | `o_par`, `i_par`, `g_par` |  |
| `gravidity` | `o_gest`, `i_gest`, `g_gest` |  |
| `number_of_caesareans` | `o_ncs` |  |
| `previous_caesarean` | `o_ncs`, `o_cicatrice_uterine` |  |
| `prior_uterine_surgery` | `o_cicatrice_uterine` | « césarienne » seule ne dit rien d'une autre chirurgie : non transmise |
| `multiple_pregnancy` | `o_type` |  |
| `twin_pregnancy` | `o_type` |  |
| `twin_chorionicity` | `o_type` |  |
| `art_ivf_current` | `o_concept` |  |
| `bmi_booking` | `imc` |  |
| `smoker` | `tabac` | « sevré » = pas fumeuse actuellement |
| `hypertension_known` | `hta` |  |
| `diabetes_pregestational_type` | `diabete` |  |
| `postmenopausal` | `g_meno` |  |
| `rhd_negative` | `o_grp` |  |
| `vte_previous_major_surgery` | `o_atcd_vte`, `o_vte_atcd_type` |  |
| `vte_previous_non_surgical` | `o_atcd_vte`, `o_vte_atcd_type` |  |
| `thrombophilia_high_risk` | `o_thrombophilie` |  |
| `thrombophilia_low_risk` | `o_thrombophilie` |  |
| `gross_varicose_veins` | `o_vte_varices` |  |
| `medical_comorbidity_vte` | `o_vte_comorbidites` |  |
| `hyperemesis` | `o_hyperemese` |  |
| `ohss` | `o_sho_actuel` |  |
| `sbp` | `o_ta`, `ec_ta` |  |
| `dbp` | `o_ta`, `ec_ta` |  |
| `weight_kg` | `ec_poids`, `o_poids` |  |
| `height_cm` | `ec_taille` |  |
| `heart_rate` | `ec_pouls` |  |
| `temperature_c` | `ec_temp` |  |
| `urine_dipstick_protein` | `o_bandelette` |  |
| `headache_or_visual_changes` | `o_cephalees` |  |
| `chest_pain_or_dyspnoea` | `o_thorax_dyspnee` |  |
| `vaginal_bleeding_with_abdominal_pain` | `o_saignement_douleur` |  |
| `haemoglobin` | `examens.hb`, `o_hb`, `bio_hb` |  |
| `ogtt_75g_fasting` | `examens.hgpo0` | seulement l'examen daté « HGPO à jeun » : la glycémie à jeun isolée n'est pas une HGPO |
| `ogtt_75g_1h` | `examens.hgpo1`, `o_hgpo_t1`, `bio_hgpo1` |  |
| `ogtt_75g_2h` | `examens.hgpo2`, `o_hgpo_t2`, `bio_hgpo2` |  |
| `ogtt_75g_ga_completed_weeks` | `examens.hgpo0/1/2`, `o_terme_obst` |  |
| `plasma_glucose_fasting` | `examens.gly`, `o_gly`, `bio_gly` |  |
| `cervical_length_mm` | `examens.col`, `o_col`, `t2_col` |  |
| `tsh_mu_l` | `examens.tsh`, `bio_tsh` |  |
| `amh` | `examens.amh`, `i_amh_ngml`, `bio_amh` |  |
| `afc` | `i_cfa` |  |
| `toxoplasma_status` | `examens.toxo`, `o_toxo` | « infection active (IgM+) » n'est pas une séroconversion établie : non transmise |
| `hiv_positive` | `examens.vih`, `o_vih` |  |
| `hbsag_positive` | `examens.hbs`, `o_hbv` |  |
| `syphilis_serology_positive` | `examens.syphilis`, `bio_syphilis` |  |
| `serum_hcg` | `examens.bhcg` | tous les dosages datés validés (le moteur calcule la variation à 48 h) |
| `haemodynamically_unstable` | `ec_signes_urgence` | signe d'urgence « Instabilité hémodynamique », réponse horodatée |
| `early_pregnancy_consultation` | `ec_signes_urgence` | signe d'urgence « Consultation pour un problème de début de grossesse », réponse horodatée |
| `significant_pain_or_bleeding_concern` | `ec_signes_urgence` | signe d'urgence « Douleur ou saignement inquiétants », réponse horodatée |
| `antepartum_haemorrhage` | `ec_signes_urgence` | signe d'urgence « Hémorragie anténatale », réponse horodatée |
| `maternal_compromise` | `ec_signes_urgence` | signe d'urgence « Retentissement maternel », réponse horodatée |
| `fetal_compromise` | `ec_signes_urgence` | signe d'urgence « Retentissement fœtal », réponse horodatée |
| `cord_prolapse` | `ec_signes_urgence` | signe d'urgence « Procidence du cordon », réponse horodatée |
| `preeclampsia_severe` | `ec_signes_urgence` | signe d'urgence « Prééclampsie sévère », réponse horodatée |
| `eclampsia` | `ec_signes_urgence` | signe d'urgence « Éclampsie », réponse horodatée |
| `postpartum_haemorrhage` | `ec_signes_urgence` | signe d'urgence « Hémorragie du post-partum », réponse horodatée |
| `infection_suspected_or_confirmed` | `ec_signes_urgence` | signe d'urgence « Infection suspectée ou confirmée », réponse horodatée |
| `organ_dysfunction` | `ec_signes_urgence` | signe d'urgence « Dysfonction d'organe », réponse horodatée |
| `adnexal_torsion_suspected` | `ec_signes_urgence` | signe d'urgence « Torsion d'annexe suspectée », réponse horodatée |
| `prenatal_visit` | `ec_situations` | situation clinique « Consultation prénatale (calendrier HAS) », réponse horodatée |
| `preterm_labour_status` | `ec_situations` | situation clinique « Travail prématuré (terminologie NICE) », réponse horodatée |
| `pprom` | `ec_situations` | situation clinique « Rupture prématurée des membranes avant terme retenue », réponse horodatée |
| `fgr_diagnosed` | `ec_situations` | situation clinique « RCIU retenu », réponse horodatée |
| `antenatal_corticosteroids_given` | `ec_situations` | situation clinique « Corticothérapie anténatale administrée », réponse horodatée |
| `induction_planned` | `ec_situations` | situation clinique « Déclenchement du travail envisagé ou décidé », réponse horodatée |
| `pp_warning_sign` | `ec_situations` | situation clinique « Signe d'alerte du post-partum », réponse horodatée |
| `postpartum_endometritis` | `ec_situations` | situation clinique « Endométrite du post-partum diagnostiquée », réponse horodatée |
| `newborn_concern` | `ec_situations` | situation clinique « Nouveau-né : motif d'inquiétude », réponse horodatée |
| `preconception_context` | `ec_situations` | situation clinique « Consultation préconceptionnelle (projet de grossesse) », réponse horodatée |
| `abortion_method` | `ec_situations` | situation clinique « IVG envisagée : méthode choisie », réponse horodatée |
| `gyn_procedure` | `ec_situations` | situation clinique « Geste gynécologique ou obstétrical prévu », réponse horodatée |
| `igh_suspected` | `ec_situations` | situation clinique « Infection génitale haute suspectée », réponse horodatée |
| `anogenital_ulcer` | `ec_situations` | situation clinique « Ulcération anogénitale confirmée à l'examen », réponse horodatée |
| `sexual_assault` | `ec_situations` | situation clinique « Agression sexuelle », réponse horodatée |
| `pregnancy_unknown_location` | `ec_situations` | situation clinique « Grossesse de localisation indéterminée (diagnostic posé par le médecin) », réponse horodatée |
| `rh_sensitising_event` | `ec_situations` | situation clinique « Situation à risque d'allo-immunisation anti-D », réponse horodatée |
| `pyelonephritis_suspected` | `ec_situations` | situation clinique « Pyélonéphrite suspectée (appréciation du médecin) », réponse horodatée |
| `twin_single_fetal_death` | `ec_situations` | situation clinique « Grossesse gémellaire : mort fœtale d'un jumeau, l'autre vivant », réponse horodatée |
| `fetal_syphilis_us_signs` | `ec_situations` | situation clinique « Signes échographiques de syphilis fœtale ou placentaire », réponse horodatée |
| `labour_analgesia_requested` | `ec_situations` | situation clinique « Analgésie demandée pendant le travail », réponse horodatée |
| `malaria_pregnancy` | `ec_situations` | situation clinique « Paludisme pendant la grossesse », réponse horodatée |
| `perinatal_mh_emergency` | `ec_situations` | situation clinique « Urgence psychiatrique périnatale », réponse horodatée |
| `thyroid_status` | `ec_situations` | situation clinique « Bilan thyroïdien interprété par le médecin (ATA) », réponse horodatée |
| `levothyroxine_treatment` | `ec_situations` | situation clinique « Traitement par lévothyroxine en cours », réponse horodatée |
| `endometriosis_suspected` | `ec_situations` | situation clinique « Endométriose suspectée (appréciation du médecin) », réponse horodatée |
| `endometriosis_surgery_planned` | `ec_situations` | situation clinique « Chirurgie de l'endométriose envisagée », réponse horodatée |
| `heavy_menstrual_bleeding` | `ec_situations` | situation clinique « Règles abondantes (ménorragies) ayant un retentissement pour la femme », réponse horodatée |
| `igh_clinically_probable` | `ec_situations` | situation clinique « Diagnostic clinique d'infection génitale haute probable (appréciation du médecin) », réponse horodatée |
| `breast_screening_context` | `ec_situations` | situation clinique « Consultation de prévention ou de dépistage du cancer du sein », réponse horodatée |
| `urinary_incontinence` | `ec_situations` | situation clinique « Incontinence urinaire », réponse horodatée |
| `fertility_concern` | `ec_situations` | situation clinique « Consultation pour difficulté à concevoir », réponse horodatée |
| `adolescent_reproductive_visit` | `ec_situations` | situation clinique « Consultation de santé reproductive d'une adolescente », réponse horodatée |
| `aya_ovarian_mass_suspicious` | `ec_situations` | situation clinique « Masse ovarienne suspecte chez une adolescente ou une jeune adulte », réponse horodatée |
| `cervical_cancer_figo_stage` | `ec_situations` | situation clinique « Cancer du col : stade FIGO 2018 », réponse horodatée |
| `reflex_cytology_result` | `ec_situations` | situation clinique « Cytologie réflexe après test HPV positif », réponse horodatée |
| `surgical_antibioprophylaxis_planned` | `ec_situations` | situation clinique « Antibioprophylaxie chirurgicale prévue », réponse horodatée |
| `mar_viral_infection` | `ec_situations` | situation clinique « Infection virale chez un partenaire avant AMP », réponse horodatée |
| `rhd_sensitised` | `ec_situations` | situation clinique « Allo-immunisation anti-D (RH1) connue », réponse horodatée |
| `mechanical_heart_valve` | `ec_situations` | situation clinique « Valve cardiaque mécanique », réponse horodatée |
| `aortopathy` | `ec_situations` | situation clinique « Aortopathie (dilatation, maladie héréditaire de l'aorte, antécédent de dissection) », réponse horodatée |
| `icp_history` | `ec_situations` | situation clinique « Antécédent de cholestase intrahépatique gravidique », réponse horodatée |
| `vzv_immunity` | `ec_situations` | situation clinique « Immunité contre la varicelle », réponse horodatée |
| `von_willebrand_disease` | `ec_situations` | situation clinique « Maladie de Willebrand ou taux bas de facteur Willebrand », réponse horodatée |
| `opioid_use_disorder` | `ec_situations` | situation clinique « Trouble de l'usage des opioïdes », réponse horodatée |
| `pcos_diagnosed` | `ec_situations` | situation clinique « SOPK diagnostiqué (diagnostic posé par le médecin) », réponse horodatée |
| `prolactinoma` | `ec_situations` | situation clinique « Prolactinome », réponse horodatée |
| `recurrent_cystitis_history` | `ec_situations` | situation clinique « Antécédent de cystite récidivante », réponse horodatée |
| `syphilis_previously_adequately_treated` | `ec_situations` | situation clinique « Syphilis antérieure traitée de façon adéquate (documentée, titres en baisse) », réponse horodatée |
