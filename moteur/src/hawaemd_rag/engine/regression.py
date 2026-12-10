# -*- coding: utf-8 -*-
"""Suite de non-régression : cas de référence et résumé attendu de leur évaluation (tests/engine_regression.json).

Le résumé ne retient que ce qui a un sens clinique (alertes, résultats des règles, conclusions des scores, ordre du
différentiel, types de contradictions, statuts de validation) : une modification de texte ou de documentation ne
fait pas échouer la suite, un changement de comportement clinique si. Mise à jour délibérée :
`python -m hawaemd_rag.engine regression --update`, puis relecture du diff avant commit.
"""
import json
import os
from typing import List

from .context import DEFAULT_DIR

ROOT = os.path.abspath(os.path.join(DEFAULT_DIR, "..", ".."))
REGRESSION_FILE = os.path.join(ROOT, "tests", "engine_regression.json")
REF = "2026-12-05"


def _o(**kw):
    out = []
    for k, v in kw.items():
        o = dict(v) if isinstance(v, dict) else {"value": v}
        o.setdefault("observed_at", REF)
        o["var"] = k
        out.append(o)
    return {"reference_date": REF, "observations": out}


U = lambda v, u: {"value": v, "unit": u}  # noqa: E731
CASES = {
    "vide": _o(),
    "hta_severe_grossesse": _o(pregnant=True, sbp=U(168, "mmHg"), dbp=U(104, "mmHg")),
    "hta_grossesse_statut_inconnu": _o(dbp=U(112, "mmHg")),
    "hgpo_positive_26sa": _o(pregnant=True, ogtt_75g_ga_completed_weeks=26, ogtt_75g_fasting=U(0.95, "g/L"),
                             ogtt_75g_1h=U(1.5, "g/L"), ogtt_75g_2h=U(1.2, "g/L")),
    "mtev_anténatal_complet_4": dict(_o(pregnant=True, postpartum=False, parity=1, bmi_booking=U(22, "kg/m2"),
                                         age_years=U(30, "years"), bleeding_risk_identified=False,
                                         vte_previous_non_surgical=True),
                                     **{}),
    "hpp": _o(postpartum=True, pregnant=False, postpartum_haemorrhage=True),
    "sho_critique": _o(ovarian_stimulation_recent=True, haematocrit=U(0.57, "L/L")),
    "sepsis_indetermine": _o(postpartum=True, infection_suspected_or_confirmed=True),
    "douleur_hcg_positif": _o(pregnant=True, early_pregnancy_consultation=True, pregnancy_test_positive=True,
                              abdominal_or_pelvic_pain=True, cervical_motion_tenderness=True, heart_rate=U(112, "bpm")),
    "pma_bologne_poseidon": _o(age_years=U(38, "years"), afc=4, amh=U(0.8, "ng/mL"), previous_conventional_stimulation=True,
                               previous_stimulation_oocytes=3),
    "contradictions": _o(pregnant=True, postpartum=False, postpartum_haemorrhage=True, parity=3, gravidity=2),
    "gtn_complet": _o(gtn_diagnosed=True, gtn_age_years=U(41, "years"), gtn_antecedent_pregnancy="term_pregnancy",
                      gtn_interval_months=13, gtn_pretreatment_hcg=U(150000, "mIU/mL"), gtn_largest_tumor_cm=U(6, "cm"),
                      gtn_metastasis_site="brain_liver", gtn_metastasis_count=9),
    "depistage_col_hpv_positif": _o(cervical_screening_context=True, age_years=U(45, "years"), hpv_test_positive=True,
                                    reflex_cytology_result="négative"),
    "endometre_esgo": _o(ec_histologically_confirmed=True, ec_figo_2023_stage="IIC", ec_molecular_class="MMRd",
                         ec_iic_feature="substantial lymphovascular space invasion"),
    "douleur_mammaire_focale_35ans": _o(breast_pain=True, breast_pain_focal_noncyclical=True, age_years=U(35, "years")),
    "depistage_sein_52ans": _o(breast_screening_context=True, age_years=U(52, "years"), history_breast_cancer_or_dcis=False,
                               history_high_dose_thoracic_irradiation=False, history_atypical_hyperplasia_or_lcis=False,
                               eisinger_score=U(1, "points")),
    "anemie_grossesse_t2": _o(haemoglobin=U(102, "g/L"), pregnant=True, pregnancy_trimester="2", smoker=False),
    "contraception_mec": _o(contraception_context=True, mec_conditions=["migraine_aura", "tvp_familiale"], smoker=True,
                            age_years=U(37, "years"), cigarettes_per_day=U(20, "count")),
    "menopause_53ans": _o(menopause_context=True, otherwise_healthy=True, menopausal_symptoms=True, age_years=U(53, "years"),
                          months_since_last_period=U(14, "months"), hormonal_contraception_current=False, hrt_wished=True,
                          total_hysterectomy=False, breast_cancer_history_or_high_risk=False, bmi=U(32, "kg/m2")),
    "sopk_adulte": _o(pcos_context=True, adolescent=False, other_aetiologies_excluded=True, hyperandrogenism=True,
                      ovulatory_dysfunction=False, fnpo_max=U(24, "count"), pcom_ultrasound=True,
                      years_since_menarche=U(10, "years"), cycle_shortest_days=U(26, "days"), cycle_longest_days=U(32, "days"),
                      cycles_per_year=U(12, "count")),
    "sopk_adolescente": _o(pcos_context=True, adolescent=True, other_aetiologies_excluded=True, hyperandrogenism=True,
                           years_since_menarche=U(2, "years"), cycle_shortest_days=U(30, "days"),
                           cycle_longest_days=U(60, "days"), ovulatory_dysfunction=True, amh_pcom=True),
    "endometriose_adulte": _o(dysmenorrhoea=True, dyschezia=True, endometriosis_suspected=True, adolescent=False,
                              imaging_negative_endometriosis=True),
    "igh_externe": _o(abdominal_or_pelvic_pain=True, pregnant=False, adnexal_tenderness=True, fever=True,
                      igh_suspected=True, igh_clinically_probable=True, microbiological_samples_taken=True,
                      antibiotic_allergy_history=False, iud_in_place=True, igh_complicated=False,
                      no_improvement_on_antibiotics=False, leukocytosis=True, crp_elevated=True),
    "ato_4cm": _o(igh_suspected=True, tubo_ovarian_abscess=True, tubo_ovarian_abscess_size_cm=U(4, "cm"),
                  pelvic_collection_on_imaging=True, igh_severity_signs=False),
    "endometrite_post_partum": _o(postpartum=True, pregnant=False, foul_lochia=True, uterine_tenderness=True,
                                  temperature_c=U(38.4, "°C")),
    "leucorrhees_sans_taan": _o(abnormal_vaginal_discharge=True, vaginal_discharge_type="tenace_ou_fluide",
                                naat_same_day_available=False, cervicitis_on_speculum=False,
                                antibiotic_allergy_history=False),
    "ulceration_genitale": _o(anogenital_ulcer=True, ulcer_recurrent_or_vesicular=True, syphilis_treated_last_3_months=False),
    "diu_moins_25_ans": _o(gyn_procedure="pose_diu", age_years=U(22, "years"), sti_risk=True),
    "endometriose_ttt_2e_intention": _o(endometriosis_confirmed=True, adolescent=False, endometriosis_associated_pain=True,
                                        hormonal_treatment_contraindication=False, first_line_hormonal_failed=True,
                                        pain_refractory_medical_surgical=False, deep_endometriosis=True),
    "endometriose_adolescente": _o(adolescent=True, endometriosis_suspected=True, severe_dysmenorrhoea=True,
                                   hormonal_treatment_contraindication=False),
    "diabete_t1_preconception": _o(preconception_context=True, pregnant=False, postpartum=False,
                                   diabetes_pregestational_type="type_1", hba1c=U(7.1, "%"),
                                   acei_or_arb_current=True, statin_current=False),
    "diabete_t2_grossesse_37sa": _o(pregnant=True, diabetes_pregestational_type="type_2", ga_days="37+2",
                                    plasma_glucose_fasting=U(1.0, "g/L"), efw_g=U(4300, "g"), hypertension_known=True,
                                    sbp=U(138, "mmHg"), dbp=U(88, "mmHg")),
    "rciu_31sa_reverse": _o(pregnant=True, ga_days="31+0", efw_percentile=U(2, "percentile"), efw_g=U(1350, "g"),
                            umbilical_artery_doppler="reverse_flow", fgr_diagnosed=True, growth_arrest_or_decline=True,
                            extraction_considered_before_34=True, antenatal_treatment_contraindication=False),
    "pag_isole_37sa": _o(pregnant=True, ga_days="37+0", efw_percentile=U(8, "percentile"),
                         umbilical_artery_doppler="normal", growth_arrest_or_decline=False),
    "endometrite_traitement": _o(postpartum=True, pregnant=False, postpartum_endometritis=True,
                                 antibiotic_allergy_history=False, severe_penicillin_allergy=False),
    "iu_cystite_gravidique": _o(pregnant=True, ga_days="22+0", cystitis_suspected=True, pyelonephritis_suspected=False,
                                urinary_symptoms=True, antibiotic_allergy_history=False, known_uropathy=False,
                                diabetes_any=False, recurrent_cystitis_history=False),
    "iu_pna_gravidique_grave": _o(pregnant=True, ga_days="28+0", pyelonephritis_suspected=True, antibiotic_allergy_history=False,
                                  qsofa_score=U(2, "points"), septic_shock=False),
    "syphilis_tardive_allergie": _o(pregnant=True, ga_days="22+0", syphilis_serology_positive=True,
                                    syphilis_previously_adequately_treated=False, syphilis_stage="inconnu",
                                    penicillin_allergy=True, hbsag_positive=False, fetal_syphilis_us_signs=False),
    "vhb_adn_eleve": _o(pregnant=True, ga_days="24+0", syphilis_serology_positive=False, hbsag_positive=True,
                        hbv_dna_log10=U(6.2, "log10 UI/mL")),
    "map_32sa_col_court": _o(pregnant=True, ga_days="32+0", preterm_labour_status="suspecte", pprom=False,
                             cervical_length_mm=U(12, "mm"), nifedipine_contraindicated=False,
                             antenatal_corticosteroids_given=False, antenatal_treatment_contraindication=False),
    "rpm_28sa": _o(pregnant=True, ga_days="28+0", pprom=True, preterm_labour_status="aucun", antibiotic_allergy_history=False,
                   erythromycin_contraindicated=False, antenatal_corticosteroids_given=False,
                   antenatal_treatment_contraindication=False),
    "thyroide_hypo_infraclinique_t1": _o(pregnant=True, ga_days="10+0", thyroid_status="hypothyroidie_infraclinique",
                                         tsh_mu_l=U(5.4, "mU/L"), thyroid_dx_first_trimester=True,
                                         levothyroxine_treatment=False, thyroid_antibodies_positive=True),
    "basedow_trab_eleves": _o(pregnant=True, ga_days="12+0", graves_history=True, antithyroid_drug="aucun",
                              trab_x_uln=U(4.2, "x LSN"), thyroid_status="euthyroidie"),
    "terme_41sa_bishop_bas": _o(pregnant=True, ga_days="41+2", uncomplicated_pregnancy=True, induction_planned=True,
                                bishop_score=U(4, "points"), previous_caesarean=False, breech_presentation=False,
                                fgr_diagnosed=False),
    "rpm_terme_sgb": _o(pregnant=True, ga_days="38+4", prelabour_rom_term=True, gbs_positive_pregnancy=True),
    "mfiu_uterus_cicatriciel": _o(pregnant=True, ga_days="29+0", stillbirth_current=True, previous_caesarean=True,
                                  placental_abruption=False, hdp_diagnosis=False, maternal_sepsis=False,
                                  maternal_vital_risk=False, membranes_ruptured=False, intrauterine_infection_signs=False,
                                  vaginal_bleeding=False),
    "jumeau_mfiu_monochoriale": _o(pregnant=True, ga_days="26+0", twin_single_fetal_death=True,
                                   twin_chorionicity="monochoriale_biamniotique"),
    "losa_3c_post_partum": _o(pregnant=False, postpartum=True, vaginal_birth_current=True, perineal_tear_degree="3c",
                              instrumental_vaginal_birth=True, penicillin_allergy=False, antibiotic_allergy_history=False),
    "atcd_losa_grossesse": _o(pregnant=True, ga_days="32+0", previous_oasis=True, oasis_sequelae=True),
    "rhd_neg_hemorragie_32sa": _o(pregnant=True, ga_days="32+0", rhd_negative=True, rhd_sensitised=False,
                                  anti_d_28_given=True, rh_sensitising_event="metrorragies"),
    "rhd_neg_fcs_9sa": _o(pregnant=False, ga_days="9+2", rhd_negative=True,
                          rh_sensitising_event="fausse_couche_ivg_grossesse_arretee"),
    "jumeaux_mcda_stt_2": _o(pregnant=True, ga_days="19+0", twin_pregnancy=True,
                             twin_chorionicity="monochoriale_biamniotique", ttts_quintero_stage="II"),
    "jumeaux_bichoriaux_col_court": _o(pregnant=True, ga_days="21+0", twin_pregnancy=True, twin_chorionicity="bichoriale",
                                       cervical_length_mm=U(22, "mm"), twin_efw_discordance_pct=U(12, "%"),
                                       twin_smaller_efw_percentile=U(35, "percentile")),
    "contraception_urgence_96h": _o(pregnant=False, unprotected_sex=True, hours_since_unprotected_sex=U(96, "hours"),
                                    hormonal_contraception_current=False, weight_kg=U(70, "kg"), height_cm=U(165, "cm")),
    "diu_grossesse": _o(pregnant=True, ga_days="6+3", iud_in_place=True, iud_complication="grossesse"),
    "ivg_medicamenteuse_7sa": _o(pregnant=True, ga_days="7+0", abortion_method="medicamenteuse", rhd_negative=True,
                                 rh_sensitising_event="fausse_couche_ivg_grossesse_arretee"),
    "avortement_incomplet": _o(pregnant=False, post_abortion=True, incomplete_abortion=True, uterine_size_lt_14_weeks=True,
                               septic_abortion=False),
    "menorragies_myome_4cm": _o(pregnant=False, heavy_menstrual_bleeding=True, hmb_related_symptoms=True,
                                hmb_finding="myome_3cm_ou_plus", fibroid_surgery_uae_not_option=True, liver_injury=False,
                                haemoglobin=U(98, "g/L")),
    "sgum_apres_cancer_sein_re_pos": _o(pregnant=False, postmenopausal=True, gsm_symptoms=True,
                                        history_breast_cancer_or_dcis=True, aromatase_inhibitor_current=False,
                                        breast_cancer_er_status="positif", recurrent_cystitis_history=False,
                                        urinary_symptoms=False),
    "incontinence_mixte_prolapsus": _o(pregnant=False, urinary_incontinence=True, ui_type="mixte_effort",
                                       pelvic_organ_prolapse=True, pop_q_stage="2"),
    "post_partum_cephalee_sortie": _o(pregnant=False, postpartum=True, maternity_discharge_planned=True,
                                      pp_warning_sign="cephalee"),
    "grossesse_lithium_atcd_bipolaire": _o(pregnant=True, ga_days="10+0", psychotropic_drug="lithium",
                                           severe_mental_illness_history=True, whooley_positive=False,
                                           gad2_score=U(1, "points")),
    "macroprolactinome_grossesse": _o(pregnant=True, ga_days="8+0", prolactinoma="macro",
                                      hyperprolactinemia_symptomatic=True, cabergoline_mg_week=U(1.5, "mg/week")),
    "cholestase_moderee_34sa": _o(pregnant=True, ga_days="34+0", pruritus_normal_skin=True, icp_diagnosed=True,
                                  bile_acids_peak_umol_l=U(62, "µmol/L")),
    "fcs_repetees_sapl": _o(pregnant=False, rpl_losses="trois_ou_plus", rpl_finding="sapl"),
    "varicelle_26sa": _o(pregnant=True, ga_days="26+0", chickenpox_current=True, chickenpox_severe=False,
                         hours_since_rash_onset=U(10, "hours"), cmv_serostatus="immunite_ancienne"),
    "herpes_antecedent_37sa": _o(pregnant=True, ga_days="37+0", hsv_situation="antecedent_herpes_genital",
                                 hsv_lesions_or_prodrome_at_labour=False, hsv_nongenital_lesions_only=False),
    "rcf_suspect_travail": _o(pregnant=True, ga_days="39+5", fhr_baseline_bpm=U(150, "bpm"), fhr_baseline_rise_20=False,
                              contractions_per_10min=U(5, "/10 min"), uterine_hypertonus=False, second_stage_active=False,
                              ctg_variability_category="blanc", ctg_deceleration_category="blanc"),
    "infertilite_37ans_oligospermie": _o(pregnant=False, fertility_concern=True, age_years=U(37, "years"),
                                         ttc_duration_years=U(1.5, "years"), infertility_known_cause=False,
                                         pelvic_comorbidity_known=False, irregular_cycles=False, semen_analysis_done=True,
                                         azoospermia=False, sperm_concentration_m_ml=U(3, "M/mL")),
    "valve_mecanique_avk_30sa": _o(pregnant=True, ga_days="30+0", mechanical_heart_valve=True, anticoagulant_current="avk",
                                   mwho_class="III"),
    "hyperemesis_deshydratation": _o(pregnant=True, ga_days="9+2", hyperemesis=True, cannot_tolerate_oral_or_dehydrated=True),
    "macrosomie_diabete_4600": _o(pregnant=True, ga_days="39+1", suspected_macrosomia=True, diabetes_any=True,
                                  efw_g=U(4600, "g")),
    "vih_grossesse_cd4_200": _o(pregnant=True, ga_days="24+0", hiv_positive=True, hiv_test_done_pregnancy=True,
                                cd4_count=U(200, "cells/mm3"), toxoplasma_status="non_immune"),
    "deuxieme_stade_multipare_1h": _o(pregnant=True, ga_days="40+2", second_stage_active=True, parity=2,
                                      active_pushing_hours=U(1, "hours")),
    "thm_saignement_cc_6mm": _o(pregnant=False, menopause_context=True, systemic_hrt_current=True, total_hysterectomy=False,
                                unscheduled_vaginal_bleeding=True, mht_regimen="continu_combine",
                                endometrial_thickness_mm=U(6, "mm")),
    "willebrand_grossesse_vwf_04": _o(pregnant=True, ga_days="36+0", von_willebrand_disease=True,
                                      vwf_activity_iu_ml=U(0.4, "IU/mL"), previous_caesarean=True, number_of_caesareans=1),
    "delivrance_dirigee_35min": _o(pregnant=False, postpartum=True, third_stage_management="active",
                                   placenta_delivered=False, minutes_since_birth=U(35, "min"), excessive_bleeding_now=False),
    "thalassemie_grossesse_41ans": _o(pregnant=True, ga_days="14+0", age_years=U(41, "years"), thalassaemia_tdt=True,
                                      splenectomy=True),
    "osteoporose_fracture_70ans": _o(pregnant=False, postmenopausal=True, prior_fragility_fracture=True,
                                     age_years=U(70, "years"), dxa_category="osteoporose"),
    "cystites_recidivantes_menopause": _o(pregnant=False, postmenopausal=True, recurrent_cystitis_history=True,
                                          non_antibiotic_prevention_failed=True, cystitis_suspected=True,
                                          cystitis_complication_risk=False),
    "sterilisation_2mois": _o(pregnant=False, sterilisation_method_requested="vasectomie",
                              months_since_sterilisation_request=2),
    "peridurale_travail": _o(pregnant=True, ga_days="40+0", labour_analgesia_requested="peridurale"),
    "tabac_grossesse_appendicite": _o(pregnant=True, ga_days="22+0", smoker=True, acute_appendicitis=True,
                                      uterine_fundus_above_umbilicus=True),
    "spm_severe_dpc": _o(pregnant=False, premenstrual_syndrome=True, pms_severe=True, symptom_diary_two_cycles=True,
                         chronic_pelvic_pain=True, pelvic_pain_cyclical=True),
    "agression_sexuelle_48h": _o(pregnant=False, sexual_assault=True, hours_since_unprotected_sex=48,
                                 intimate_partner_violence_disclosed=True),
    "hpv_12ans_lichen": _o(pregnant=False, hpv_vaccinated=False, age_years=U(12, "years"), lichen_sclerosus_genital=True,
                           patient_is_child=True),
    "preservation_fertilite_amh_04": _o(pregnant=False, gonadotoxic_treatment_planned=True, poi_diagnosed=False,
                                        amh=U(0.4, "ng/mL")),
    "grossesse_12sa_cafeine_jumeaux": _o(pregnant=True, ga_days="12+2", multiple_pregnancy=True,
                                         caffeine_mg_day=U(400, "mg/day"), low_dietary_calcium_intake=True),
    "sopk_infertilite_hirsutisme": _o(pregnant=False, pcos_diagnosed=True, hirsutism=True, bmi=U(31, "kg/m2"),
                                      pcos_anovulatory_infertility=True, oral_ovulation_induction_failed=False),
    "hyperplasie_sans_atypie_examen": _o(pregnant=False, endometrial_hyperplasia="sans_atypie",
                                         pelvic_exam_context="saignements_chroniques"),
    "cancer_col_ib1_fertilite": _o(pregnant=False, cervical_cancer_figo_stage="IB1", cervical_cancer_low_risk_ib1=True,
                                   cervical_cancer_lvsi=False, fertility_sparing_wished=True),
    "amp_vih_homme": _o(pregnant=False, mar_viral_infection="vih", mar_infected_partner="homme"),
    "turner_projet_asi_22": _o(pregnant=False, turner_syndrome=True, pregnancy_or_art_planned=True,
                               aortic_size_index=U(2.2, "cm/m2"), turner_dissection_risk_factor=False,
                               menarche_occurred=True),
    "hysteroscopie_isotonique_2500": _o(pregnant=False, hysteroscopy_distension_medium="isotonique",
                                        hysteroscopy_fluid_deficit_ml=U(2500, "mL"), hysteroscopy_high_risk_patient=False),
    "myome_atypique_abp": _o(pregnant=False, fibroid_suspicious_features=True, unexpected_uterine_sarcoma=False,
                             surgical_antibioprophylaxis_planned=True, betalactam_allergy=True),
    "dyspareunie_sgum_vulvodynie": _o(pregnant=False, sexual_dysfunction_type="dyspareunie_sgum", vulvodynia=True),
    "paludisme_grave_scanner": _o(pregnant=True, ga_days="20+0", malaria_pregnancy="grave",
                                  pregnancy_imaging_modality="irradiante"),
    "chirurgie_necessaire_28sa": _o(pregnant=True, ga_days="28+0", nonobstetric_surgery="necessaire", fetus_viable=True),
    "praevia_cicatrice_32sa": _o(pregnant=True, ga_days="32+0", placenta_previa="majeur", previous_caesarean=True,
                                 third_trimester_scan_planned=True),
    "img_23sa_non_letale": _o(pregnant=True, ga_days="23+0", fetal_anomaly_diagnosed=True,
                              termination_for_fetal_anomaly_decided=True, fetal_anomaly_lethal=False),
    "consultation_8e_mois_36sa": _o(pregnant=True, ga_days="36+2", prenatal_visit="mois_8"),
    "travail_stagnation_6cm": _o(pregnant=True, ga_days="40+1", labour_first_stage=True, cervical_dilatation_cm=U(6, "cm"),
                                 dilatation_gain_4h_cm=U(1, "cm")),
    "cancer_col_grossesse_20sa": _o(pregnant=True, ga_days="20+0", gyn_cancer_in_pregnancy=True,
                                    chemotherapy_schedule="toutes_3_semaines"),
    "masse_ovarienne_aja_bilaterale": _o(pregnant=False, aya_ovarian_mass_suspicious=True, ovarian_tumour_bilateral=True),
    "don_receveurs_mosaique": _o(pregnant=False, gamete_donation_role="receveurs", pgt_mosaic_result="bas_niveau"),
    "atteinte_tubaire_33ans": _o(pregnant=False, tubal_disease_grade="leger_modere", hydrosalpinx=False,
                                 proximal_tubal_obstruction=False, age_years=U(33, "years")),
    "arret_cardiaque_30sa": _o(pregnant=True, ga_days="30+0", maternal_cardiac_arrest=True),
    "atrium_12mm_22sa": _o(pregnant=True, ga_days="22+0", fetal_atrial_width_mm=U(12, "mm"),
                           fetal_cardiac_screening_planned=True),
    "endometriose_bilan_preop": _o(pregnant=False, endometriosis_imaging_stage="bilan_preoperatoire"),
    "personne_trans_testosterone": _o(pregnant=False, gender_diverse_person=True, gender_affirming_testosterone=True,
                                      fertility_treatment_ongoing=True, psychosocial_risk_identified=True),
    "hta_gravidique_36sa": _o(pregnant=True, ga_days="36+2", sbp=U(150, "mmHg"), dbp=U(95, "mmHg"),
                              preeclampsia_current=False),
    "preeclampsie_severe_34sa": _o(pregnant=True, ga_days="34+0", sbp=U(172, "mmHg"), dbp=U(114, "mmHg"),
                                   preeclampsia_current=True, preeclampsia_severe=True, fetus_viable=True),
    "risque_preeclampsie_14sa": _o(pregnant=True, ga_days="14+0", preeclampsia_risk_high=True,
                                   aspirin_contraindication=False),
    "cystite_simple_dysurie": _o(pregnant=False, age_years=U(30, "years"), cystitis_suspected=True,
                                 cystitis_complication_risk=False, dysuria=True),
    "minipiers": _o(pregnant=True, hdp_diagnosis=True, parity=1, ga_days="30+0", sbp=U(165, "mmHg"),
                    urine_dipstick_protein="4+", vaginal_bleeding_with_abdominal_pain=False,
                    headache_or_visual_changes=True, chest_pain_or_dyspnoea=True),
}


def _fill_vte_negatives(case: dict) -> dict:
    from .scores import VTE_FACTORS
    have = {o["var"] for o in case["observations"]}
    for var, _, _ in VTE_FACTORS:
        if not var.startswith("@") and var not in have:
            case["observations"].append({"var": var, "value": False, "observed_at": REF})
    return case


def cases() -> dict:
    c = json.loads(json.dumps(CASES))
    _fill_vte_negatives(c["mtev_anténatal_complet_4"])
    return c


def summarize(a: dict) -> dict:
    sc = {}
    for s in a["scores"]:
        keep = {k: s.get(k) for k in ("status", "min", "max", "classification", "positive_test", "conclusion", "group",
                                      "subgroup", "category", "validation_status", "risk_group") if k in s}
        if "probability" in s:
            keep["probability"] = round(s["probability"], 4)
        keep["conclusions"] = [c.get("recommendation_id") or c.get("status") for c in s.get("conclusions", [])]
        if "most_restrictive" in s:
            keep["most_restrictive"] = {m: v["max"] for m, v in s["most_restrictive"].items()}
        if isinstance(s.get("risk_group"), dict):
            keep["risk_group"] = s["risk_group"].get("risk_group") or s["risk_group"].get("status")
        sc[s["score_id"]] = keep
    return {
        "alerts": [[x["rule_id"], x["outcome"], x["severity"], x.get("branch")] for x in a["alerts"]],
        "rules": {r["rule_id"]: r["outcome"] for r in a["rules"] if r["outcome"] != "not_triggered"},
        "rule_status": sorted({r["validation_status"] for r in a["rules"]}),
        "recommendations": [[r["rule_id"], bool(r.get("blocked")), r.get("branch")] for r in a["recommendations"]],
        "cited_dosing": sorted(d["dose_id"] for blk in a["alerts"] + a["recommendations"] for d in blk.get("cited_dosing", [])),
        "diagnostic_criteria": [r["rule_id"] for r in a["diagnostic_criteria_met"]],
        "scores": sc,
        "differential": [[d["presentation_id"], [h["id"] for h in d.get("hypotheses", [])]] for d in a["differential"]],
        "contradictions": sorted(c["type"] for c in a["contradictions"]),
        "input_errors": len(a["input_errors"]),
    }


def update(engine) -> int:
    out = {"_comment": __doc__.strip().splitlines()[0], "cases": {}}
    for name, c in cases().items():
        out["cases"][name] = {"case": c, "expected": summarize(engine.assess(c))}
    with open(REGRESSION_FILE, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    return len(out["cases"])


def run(engine) -> List[dict]:
    with open(REGRESSION_FILE, encoding="utf-8") as f:
        ref = json.load(f)["cases"]
    diffs = []
    for name, item in sorted(ref.items()):
        got = summarize(engine.assess(item["case"]))
        if got != item["expected"]:
            diffs.append({"case": name, "diff": {k: {"attendu": item["expected"].get(k), "obtenu": got.get(k)}
                                                 for k in set(got) | set(item["expected"])
                                                 if got.get(k) != item["expected"].get(k)}})
    return diffs
