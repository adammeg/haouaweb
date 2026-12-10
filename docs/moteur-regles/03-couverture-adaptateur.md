# Couverture de l'adaptateur dossier → moteur clinique Python

Fichier généré par `scripts/moteur-couverture.mjs` : ne pas modifier à la main. Correspondances :
`src/lib/moteur/adaptateur.ts`. Une règle est « complète » quand toutes ses variables (`required_variables` et celles de
ses conditions d'applicabilité et de ses critères) peuvent venir du dossier
(directement ou par une variable que le moteur dérive), « partielle » quand une partie seulement, « aucune » sinon.
Complète ne veut pas dire déclenchable : le moteur reste indéterminé si la donnée n'est pas saisie pour la patiente.

Variables du moteur : 640 · alimentées par le dossier : 68 directement, 8 de plus par dérivation.

## Règles

| Périmètre | Règles | Complètes | Partielles | Aucune |
|---|---|---|---|---|
| Toutes | 323 | 36 (11 %) | 173 | 114 |
| Urgences (`emergency`) | 10 | 9 (90 %) | 0 | 1 |
| Alertes (`alert`) | 39 | 2 (5 %) | 20 | 17 |
| Domaine gynecologie | 102 | 2 (2 %) | 25 | 75 |
| Domaine obstetrique | 182 | 34 (19 %) | 134 | 14 |
| Domaine oncologie | 12 | 0 (0 %) | 3 | 9 |
| Domaine pma | 16 | 0 (0 %) | 6 | 10 |
| Domaine senologie | 11 | 0 (0 %) | 5 | 6 |

## Urgences et alertes

| Règle | Type | Gravité | État | Variables manquantes |
|---|---|---|---|---|
| GY-TORSION-001 Torsion d'annexe suspectée (ACOG CO 783) | emergency | high | complète | — |
| OB-ECLAMP-001 Éclampsie (OMS 2011) | emergency | critical | complète | — |
| OB-GDG-HEMO-001 Début de grossesse : instabilité hémodynamique ou douleur / saignement | emergency | critical | complète | — |
| OB-HAN-COMP-001 Hémorragie anténatale avec retentissement maternel et/ou fœtal (RCOG G | emergency | critical | complète | — |
| OB-HPP-001 Hémorragie du post-partum (NICE NG235, OMS 2023) | emergency | critical | complète | — |
| OB-HTA-001 Hypertension non sévère pendant la grossesse (PA ≥ 140/90 mmHg, < 160/ | alert | high | complète | — |
| OB-HTA-SEV-001 Hypertension sévère pendant la grossesse (PAS ≥ 160 ou PAD ≥ 110 mmHg) | emergency | critical | complète | — |
| OB-HTA-SEV-PP-001 Post-partum : PA répondant à la définition NICE NG133 de l'HTA sévère  | alert | critical | complète | — |
| OB-PE-SEV-001 Prééclampsie sévère : sulfate de magnésium pour prévenir l'éclampsie,  | emergency | critical | complète | — |
| OB-PROCID-001 Procidence du cordon (RCOG GTG 50) | emergency | critical | complète | — |
| OB-SEPSIS-001 Sepsis maternel : infection avec dysfonction d'organe (définition OMS  | emergency | critical | complète | — |
| EC-PRAEVIA-001 Placenta prævia : prævia majeur ou utérus cicatriciel, échographie ver | alert | high | partielle | `placenta_previa`, `vasa_previa_risk` |
| GY-TURNER-PREG-001 Syndrome de Turner et projet de grossesse ou d'AMP : imagerie cardiova | alert | high | partielle | `turner_syndrome`, `pregnancy_or_art_planned` |
| OB-ACR-001 Arrêt cardiaque pendant la grossesse : réanimation standard (compressi | alert | critical | partielle | `maternal_cardiac_arrest` |
| OB-CARDIO-AORTE-001 Aortopathie et grossesse : voie vaginale si aorte < 40 mm ; 40-45 mm,  | alert | high | partielle | `aortopathy` |
| OB-CHIR-001 Appendicite ou pathologie biliaire pendant la grossesse : appendicecto | alert | high | partielle | `acute_appendicitis`, `biliary_disease_type` |
| OB-DECL-CI-001 Déclenchement et situations particulières : pas de déclenchement en ca | alert | high | partielle | `induction_planned`, `fgr_diagnosed`, `breech_presentation` |
| OB-DPG-CETO-001 Diabète antérieur, grossesse : cétonémie capillaire si glycémie ≥ 2 g/ | alert | high | partielle | `blood_glucose_current`, `dka_suggestive_signs` |
| OB-DPG-CORTICO-001 Diabète antérieur : corticothérapie anténatale mêmes indications, surv | alert | moderate | partielle | `antenatal_corticosteroids_given` |
| OB-DPG-PRECONC-TERATO-001 Diabète antérieur, projet de grossesse : statine, IEC/ARA II ou antidi | alert | high | partielle | `preconception_context`, `statin_current`, `acei_or_arb_current`, `other_antidiabetic_current` |
| OB-GEM-STT-001 Syndrome transfuseur-transfusé : laser aux stades II à IV ; stade I :  | alert | high | partielle | `ttts_quintero_stage`, `mc_af_discordance` |
| OB-MFIU-GEM-001 Mort fœtale d'un jumeau : évaluation du jumeau survivant ; monochorial | alert | high | partielle | `twin_single_fetal_death` |
| OB-PALU-001 Paludisme pendant la grossesse : grave, artésunate IV ou IM à tous les | alert | critical | partielle | `malaria_pregnancy` |
| OB-PER-LOSA-REP-001 Lésion du sphincter anal (3e ou 4e degré) : réparation par un opérateu | alert | high | partielle | `perineal_tear_degree` |
| OB-PLI-HCG-003 Grossesse de localisation indéterminée : hCG en baisse de moins de 50  | alert | high | partielle | `pregnancy_unknown_location` |
| OB-PP-ALERTE-001 Signe d'alerte du post-partum : avis médical sans délai (saignement, i | alert | high | partielle | `pp_warning_sign` |
| OB-PP-NN-001 Nouveau-né : signe de gravité, évaluation immédiate en urgence ; absen | alert | high | partielle | `newborn_concern` |
| OB-RCF-BRADY-001 Bradycardie aiguë ou décélération prolongée de 3 minutes ou plus : rev | alert | high | partielle | `prolonged_deceleration_3min` |
| OB-RCF-CTG-001 Enregistrement du RCF pendant le travail : classification NICE (normal | alert | high | partielle | `fhr_baseline_bpm`, `contractions_per_10min`, `ctg_variability_category`, `ctg_deceleration_category` |
| OB-RCIU-URG-001 PAG/RCIU avec symptomatologie vasculaire maternelle ou diastole ombili | alert | high | partielle | `efw_percentile`, `fgr_diagnosed`, `maternal_vascular_symptoms`, `umbilical_artery_doppler`, `ductus_venosus_abnormal`, `efw_g`, `fetal_pathology_associated` |
| OB-SYPH-ECHO-001 Syphilis pendant la grossesse avec signes échographiques de syphilis f | alert | high | partielle | `fetal_syphilis_us_signs` |
| GY-AGRSEX-001 Agression sexuelle : soutien, examen complet ; contraception d'urgence | alert | critical | aucune | `sexual_assault` |
| GY-HYSTERO-FLUID-001 Hystéroscopie opératoire : arrêt immédiat si déficit liquidien ≥ 1 000 | alert | critical | aucune | `hysteroscopy_fluid_deficit_ml`, `hysteroscopy_distension_medium`, `hysteroscopy_high_risk_patient` |
| GY-IGH-COMPL-001 IGH suspectée : éléments évoquant une forme compliquée ou un diagnosti | alert | moderate | aucune | `igh_suspected`, `leukocytosis`, `crp_elevated`, `rectal_syndrome`, `pelvic_collection_on_imaging` |
| GY-IGH-GRAV-001 IGH compliquée avec signes de gravité : prise en charge chirurgicale à | alert | high | aucune | `igh_severity_signs`, `igh_suspected`, `igh_clinically_probable`, `tubo_ovarian_abscess` |
| GY-IST-DAB-ORIENT-001 Douleur abdominale basse chez une femme sexuellement active : situatio | alert | high | aucune | `sexually_active`, `abdominal_or_pelvic_pain`, `missed_or_overdue_period`, `recent_delivery_abortion_or_miscarriage`, `abdominal_guarding_or_rebound`, `abnormal_bleeding_beyond_spotting`, `abdominal_mass`, `suspected_cervical_lesion` |
| GY-THM-SAIGN-001 Saignement non programmé sous THM systémique au-delà des délais attend | alert | high | aucune | `menopause_context`, `systemic_hrt_current`, `total_hysterectomy`, `unscheduled_vaginal_bleeding`, `systemic_hrt_months`, `months_since_hrt_change` |
| GY-VIOL-001 Violences conjugales révélées : soutien de première ligne (écoute sans | alert | high | aucune | `intimate_partner_violence_disclosed` |
| OB-CARDIO-VALVE-001 Valve cardiaque mécanique et grossesse : plan d'anticoagulation écrit, | alert | high | aucune | `mechanical_heart_valve` |
| OB-DE-ACC-001 Dystocie des épaules : prévenir l'obstétricien, McRoberts avec ou sans | alert | critical | aucune | `shoulder_dystocia_current` |
| OB-ENDOM-PP-IMG-001 Endométrite du post-partum sans réponse après 72 heures d'antibiothéra | alert | moderate | aucune | `postpartum_endometritis`, `no_improvement_on_antibiotics`, `antibiotic_duration_hours`, `persistent_fever_on_antibiotics` |
| OB-GEU-SUSP-001 Test de grossesse positif avec sensibilité abdominale, pelvienne ou à  | alert | high | aucune | `pregnancy_test_positive`, `pain_and_abdominal_tenderness`, `pelvic_tenderness`, `cervical_motion_tenderness` |
| OB-PPGL-001 Phéochromocytome ou paragangliome : métanéphrines plasmatiques libres  | alert | high | aucune | `ppgl_suspected_or_known`, `ppgl_biochemically_confirmed` |
| OB-PSY-URGENCE-001 Urgence psychiatrique périnatale : psychose du post-partum suspectée ( | alert | high | aucune | `perinatal_mh_emergency` |
| ON-AJA-001 Masse ovarienne suspecte chez l'adolescente ou la jeune adulte : centr | alert | high | aucune | `aya_ovarian_mass_suspicious` |
| ON-COL-001 Cancer du col de l'utérus : traitement dans les 3 mois ; TEP-TDM à par | alert | high | aucune | `cervical_cancer_figo_stage` |
| ON-SARC-001 Suspicion de sarcome utérin (myome atypique) : IRM ou échographie expe | alert | high | aucune | `fibroid_suspicious_features`, `unexpected_uterine_sarcoma` |
| PM-SHO-CRIT-001 SHO critique : au moins un critère « critical » du tableau 3 RCOG GTG  | emergency | critical | aucune | `ovarian_stimulation_recent`, `haematocrit`, `tense_ascites_or_large_hydrothorax`, `ohss_wcc_critical`, `oliguria_anuria_critical`, `thromboembolism_current`, `ards` |
| PM-SHO-SEV-001 SHO sévère : au moins un critère « severe » du tableau 3 RCOG GTG 5 | alert | high | aucune | `ovarian_stimulation_recent`, `clinical_ascites`, `urine_output_ml_day`, `urine_output_ml_hour`, `haematocrit`, `sodium`, `osmolality`, `potassium`, `albumin` |

## Variables à recueillir en priorité

Classement : nombre de règles qu'une variable rendrait complètes à elle seule, puis nombre d'urgences et d'alertes concernées.

| Variable | Libellé | Débloque seule | Urgences / alertes | Règles concernées |
|---|---|---|---|---|
| `abortion_method` | Interruption volontaire de grossesse envisagée : méthode choisie | 4 | 0 | 4 |
| `perineal_tear_degree` | Lésion périnéale après l'accouchement (classification NICE/RCOG : 1 = peau ; 2 = muscles du périnée ; 3a = moins de 50 % du sphincter externe ; 3b = plus de 50 % ; 3c = sphincter interne ; 4 = muqueuse anale ; épisiotomie suturée comme un 2e degré) | 3 | 1 | 4 |
| `pregnancy_unknown_location` | Grossesse de localisation indéterminée (diagnostic posé par le médecin) | 3 | 1 | 3 |
| `pprom` | Rupture prématurée des membranes avant terme (P-PROM) retenue | 3 | 0 | 6 |
| `fgr_diagnosed` | RCIU retenu par le médecin | 2 | 2 | 6 |
| `gyn_procedure` | Geste gynécologique ou obstétrical prévu | 2 | 0 | 4 |
| `instrumental_vaginal_birth` | Naissance avec forceps, spatules ou ventouse (envisagée ou réalisée) | 2 | 0 | 2 |
| `pcos_diagnosed` | SOPK diagnostiqué (diagnostic posé par le médecin) | 2 | 0 | 2 |
| `abnormal_vaginal_discharge` | Leucorrhées anormales | 2 | 0 | 2 |
| `anogenital_ulcer` | Ulcération anogénitale confirmée à l'examen | 2 | 0 | 2 |
| `syphilis_previously_adequately_treated` | Syphilis antérieure dont le traitement adéquat est documenté dans le dossier, avec décroissance des titres, sans signe de réinfection ni d'échec | 2 | 0 | 2 |
| `unexplained_infertility` | Infertilité inexpliquée après bilan | 2 | 0 | 2 |
| `reflex_cytology_result` | Cytologie réflexe après test HPV positif | 2 | 0 | 2 |
| `prenatal_visit` | Consultation prénatale (1re, 2e, puis mois de grossesse selon le calendrier HAS) | 2 | 0 | 2 |
| `igh_suspected` | Infection génitale haute suspectée (appréciation du médecin) | 1 | 2 | 4 |
| `preconception_context` | Consultation préconceptionnelle (projet de grossesse) | 1 | 1 | 7 |
| `efw_percentile` | Estimation du poids fœtal : percentile (courbe ajustée) | 1 | 1 | 5 |
| `antenatal_corticosteroids_given` | Corticothérapie anténatale administrée | 1 | 1 | 3 |
| `igh_clinically_probable` | Diagnostic clinique d'infection génitale haute probable (appréciation du médecin) | 1 | 1 | 3 |
| `cervical_cancer_figo_stage` | Cancer du col de l'utérus : stade FIGO 2018 | 1 | 1 | 2 |
| `efw_g` | Estimation du poids fœtal (g) | 1 | 1 | 2 |
| `induction_planned` | Déclenchement du travail envisagé ou décidé | 1 | 1 | 2 |
| `postpartum_endometritis` | Endométrite du post-partum diagnostiquée (diagnostic du médecin) | 1 | 1 | 2 |
| `maternal_cardiac_arrest` | Arrêt cardiaque maternel | 1 | 1 | 1 |
| `mechanical_heart_valve` | Valve cardiaque mécanique | 1 | 1 | 1 |
| `aortopathy` | Aortopathie (dilatation aortique, maladie héréditaire de l'aorte, antécédent de dissection) | 1 | 1 | 1 |
| `shoulder_dystocia_current` | Dystocie des épaules en cours ou survenue à l'accouchement | 1 | 1 | 1 |
| `fetal_syphilis_us_signs` | Signes échographiques de syphilis fœtale ou placentaire (hépatomégalie, ascite, anasarque, anémie fœtale, placenta épaissi) | 1 | 1 | 1 |
| `twin_single_fetal_death` | Grossesse gémellaire : mort fœtale d'un des jumeaux, l'autre vivant | 1 | 1 | 1 |
| `malaria_pregnancy` | Paludisme pendant la grossesse (P. falciparum non compliqué ; grave ; P. vivax ou ovale) | 1 | 1 | 1 |
| `pp_warning_sign` | Signe d'alerte du post-partum (saignement brutal, abondant ou qui augmente ; douleur, fièvre, frissons, pertes malodorantes ; jambe gonflée et douloureuse ou essoufflement ; douleur thoracique ; céphalée persistante ou sévère ; sein rouge et gonflé depuis plus de 24 h malgré les mesures simples) | 1 | 1 | 1 |
| `newborn_concern` | Nouveau-né : signe de gravité (« red flag » NICE) ou absence d'émission de méconium à 24 h | 1 | 1 | 1 |
| `prolonged_deceleration_3min` | Bradycardie aiguë ou décélération prolongée unique de 3 minutes ou plus | 1 | 1 | 1 |
| `perinatal_mh_emergency` | Urgence psychiatrique périnatale : symptômes d'apparition brutale évoquant une psychose du post-partum ; risque d'auto-agression ou suicidaire | 1 | 1 | 1 |
| `aya_ovarian_mass_suspicious` | Masse ovarienne suspecte (tumeur non épithéliale possible) chez une adolescente ou une jeune adulte | 1 | 1 | 1 |
| `intimate_partner_violence_disclosed` | Violences conjugales ou intrafamiliales révélées | 1 | 1 | 1 |
| `sexual_assault` | Agression sexuelle | 1 | 1 | 1 |
| `breast_screening_context` | Consultation de prévention ou de dépistage du cancer du sein | 1 | 0 | 10 |
| `preterm_labour_status` | Travail prématuré, terminologie NICE (suspecté : évaluation clinique évocatrice ; diagnostiqué : confirmé par la longueur cervicale ou la fibronectine ; établi) — appréciation du médecin | 1 | 0 | 6 |
| `rhd_sensitised` | Allo-immunisation anti-D (RH1) connue | 1 | 0 | 5 |

## Correspondances actuelles

| Variable du moteur | Champ(s) du dossier | Note |
|---|---|---|
| `pregnant` | `specialite`, `o_accouchement`, `o_episode_cloture` | dossier obstétrical ouvert, sans accouchement validé ni clôture = grossesse (dérivation validée le 04/12/2026) |
| `postpartum` | `o_accouchement.naissance`, `o_episode_cloture` | post-partum = 42 jours après une naissance validée (OMS 2022, période postnatale ; D7 décidé le 10/12/2026) |
| `postpartum_blood_loss_ml` | `o_accouchement.perteSanguineMl`, `o_accouchement.perteMesuree` | perte de l'accouchement validé, datée du jour de la naissance ; mesurée ou estimée (l'estimation visuelle sous-estime : transmise aussi, décision du 10/12/2026) |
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
