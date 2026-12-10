"""OMS, Medical eligibility criteria for contraceptive use, 6e édition (2025) : tableau récapitulatif (section 5.12, p. 159-175
du document, pages 173-189 du PDF). Transcription ligne par ligne, chaque cellule revérifiée par deux moteurs indépendants
(pdfplumber/pdfminer et PDFium) dans le rectangle de la cellule, plus un contrôle d'exhaustivité (aucune valeur du tableau
hors d'une ligne transcrite, sauf zones exclues) et un témoin négatif.

Colonnes : COC/P/CVR, CIC, POP, DMPA/NET-EN, implant LNG/ETG, DIU au cuivre, DIU au LNG. Une cellule « I:x|C:y » distingue
initiation et poursuite ; « » = case vide dans la source. Le suffixe « a » renvoie à une précision de la table de la méthode.

Exclu volontairement (hors pratique gynécologique courante, documenté dans failed_extractions) : interactions avec les
antirétroviraux (p. 173-174 du document) et prophylaxie pré-exposition au VIH.
"""
import re

METHODES = ["COC", "CIC", "POP", "DMPA", "IMP", "CU", "LNG"]
METHODES_EN = ["COC/P/CVR", "CIC", "POP", "DMPA/NET-EN", "LNG/ETG implant", "Cu-IUD", "LNG-IUD"]
CENTRE = [186, 239, 293, 347, 401, 455, 509]
BORNES = [(160, 212), (212, 266), (266, 320), (320, 374), (374, 428), (428, 482), (482, 545)]
EXCLUS = {187: (290, 715), 188: (185, 612)}

# (code, page PDF, y ou (haut, bas), groupe EN, libellé EN, groupe FR, libellé FR, cellules, parent)
_ = None
ROWS = [
    ("grossesse", 173, 450, "Pregnancy", "Pregnancy", "Grossesse", "Grossesse", ["NA", "NA", "NA", "", "NA", "4", "4"], _),
    ("age", 173, (470, 521), "Age", "Age", "Âge", "Âge (catégorie selon l'âge, voir la cellule)",
     ["Menarcheto<40=1≥40=2", "Menarcheto<40=1≥40=2", "Menarcheto<18=118–45=1>45=1", "Menarcheto<18=218–45=1>45=2",
      "Menarcheto<18=118–45=1>45=1", "Menarcheto<20=2≥20=1", "Menarcheto<20=2≥20=1"], _),
    ("nullipare", 173, 555, "Parity", "Nulliparous", "Parité", "Nullipare", ["1", "1", "1", "1", "1", "2", "2"], _),
    ("multipare", 173, 579, "Parity", "Parous", "Parité", "Multipare", ["1", "1", "1", "1", "1", "1", "1"], _),
    ("allait_6s", 173, 636, "Breastfeeding", "< 6 weeks postpartum", "Allaitement", "< 6 semaines du post-partum", ["4", "4", "2", "2", "2", "", ""], _),
    ("allait_6s_6m", 173, 672, "Breastfeeding", "6 weeks to < 6 months postpartum (primarily BF)", "Allaitement",
     "6 semaines à < 6 mois du post-partum (allaitement prédominant)", ["3", "3", "1", "1", "1", "", ""], _),
    ("allait_6m", 173, 717, "Breastfeeding", "≥ 6 months postpartum", "Allaitement", "≥ 6 mois du post-partum", ["2", "2", "1", "1", "1", "", ""], _),
    ("pp_nonallait_21", 174, 276, "Postpartum (non-BF women)", "< 21 days", "Post-partum sans allaitement", "< 21 jours", ["", "", "1", "1", "1", "", ""], _),
    ("pp_nonallait_21_sans", 174, 300, "Postpartum (non-BF women)", "< 21 days, without other risk factors for VTE", "Post-partum sans allaitement",
     "< 21 jours, sans autre facteur de risque de MTEV", ["3a", "3a", "", "", "", "", ""], "pp_nonallait_21"),
    ("pp_nonallait_21_avec", 174, 357, "Postpartum (non-BF women)", "< 21 days, with other risk factors for VTE", "Post-partum sans allaitement",
     "< 21 jours, avec autre facteur de risque de MTEV", ["4a", "4a", "", "", "", "", ""], "pp_nonallait_21"),
    ("pp_nonallait_21_42", 174, 393, "Postpartum (non-BF women)", "≥ 21 days to 42 days", "Post-partum sans allaitement", "21 à 42 jours", ["", "", "1", "1", "1", "", ""], _),
    ("pp_nonallait_21_42_sans", 174, 426, "Postpartum (non-BF women)", "≥ 21 days to 42 days, without other risk factors for VTE",
     "Post-partum sans allaitement", "21 à 42 jours, sans autre facteur de risque de MTEV", ["2a", "2a", "", "", "", "", ""], "pp_nonallait_21_42"),
    ("pp_nonallait_21_42_avec", 174, 462, "Postpartum (non-BF women)", "≥ 21 days to 42 days, with other risk factors for VTE",
     "Post-partum sans allaitement", "21 à 42 jours, avec autre facteur de risque de MTEV", ["3a", "3a", "", "", "", "", ""], "pp_nonallait_21_42"),
    ("pp_nonallait_42", 174, 495, "Postpartum (non-BF women)", "> 42 days", "Post-partum sans allaitement", "> 42 jours", ["1", "1", "1", "1", "1", "", ""], _),
    ("pp_diu_48h", 174, (572, 603), "Postpartum (BF or non-BF women, including after caesarean section)", "< 48 hours including insertion immediately after delivery of the placenta (initiation)",
     "Post-partum (DIU, initiation)", "< 48 heures, y compris pose juste après la délivrance", ["", "", "", "", "", "1", "notBF=1;BF=2"], _),
    ("pp_diu_48h_4s", 174, 645, "Postpartum (BF or non-BF women, including after caesarean section)", "≥ 48 hours to < 4 weeks (initiation)",
     "Post-partum (DIU, initiation)", "48 heures à < 4 semaines", ["", "", "", "", "", "3", "3"], _),
    ("pp_diu_4s", 174, 681, "Postpartum (BF or non-BF women, including after caesarean section)", "≥ 4 weeks (initiation)",
     "Post-partum (DIU, initiation)", "≥ 4 semaines", ["", "", "", "", "", "1", "1"], _),
    ("pp_sepsis", 174, 705, "Postpartum (BF or non-BF women, including after caesarean section)", "Puerperal sepsis (initiation)",
     "Post-partum (DIU, initiation)", "Infection puerpérale", ["", "", "", "", "", "4", "4"], _),
    ("ivg_t1", 175, 264, "Post-abortion", "First trimester", "Après avortement", "Premier trimestre", ["1", "1", "1", "1", "1", "1", "1"], _),
    ("ivg_t2", 175, 288, "Post-abortion", "Second trimester", "Après avortement", "Deuxième trimestre", ["1", "1", "1", "1", "1", "2", "2"], _),
    ("ivg_septique", 175, 312, "Post-abortion", "Immediate post-septic abortion", "Après avortement", "Juste après un avortement septique", ["1", "1", "1", "1", "1", "4", "4"], _),
    ("geu_atcd", 175, 357, "Past ectopic pregnancy", "Past ectopic pregnancy", "Antécédent de GEU", "Antécédent de grossesse extra-utérine", ["1", "1", "2", "1", "1", "1", "1"], _),
    ("chir_pelvienne", 175, 393, "History of pelvic surgery", "History of pelvic surgery", "Chirurgie pelvienne", "Antécédent de chirurgie pelvienne (césarienne : voir post-partum)", ["1"] * 7, _),
    ("tabac_35", 175, 486, "Smoking", "Age < 35 years", "Tabac", "Âge < 35 ans", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("tabac_35p_15", 175, 531, "Smoking", "Age ≥ 35 years, < 15 cigarettes/day", "Tabac", "Âge ≥ 35 ans, < 15 cigarettes par jour", ["3", "2", "1", "1", "1", "1", "1"], _),
    ("tabac_35p_15p", 175, 555, "Smoking", "Age ≥ 35 years, ≥ 15 cigarettes/day", "Tabac", "Âge ≥ 35 ans, ≥ 15 cigarettes par jour", ["4", "3", "1", "1", "1", "1", "1"], _),
    ("obesite", 175, 600, "Obesity", "≥ 30 kg/m2 BMI", "Obésité", "IMC ≥ 30 kg/m²", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("obesite_ado", 175, 624, "Obesity", "Menarche to < 18 years and ≥ 30 kg/m2 BMI", "Obésité", "De la ménarche à < 18 ans et IMC ≥ 30 kg/m²", ["2", "2", "1", "2a", "1", "1", "1"], _),
    ("ta_inconnue", 175, 669, "Blood pressure measurement unavailable", "Blood pressure measurement unavailable", "Pression artérielle", "Mesure de la pression artérielle impossible", ["NA"] * 7, _),
    ("fdr_cv_multiples", 176, 210, "Cardiovascular disease (CVD)", "Multiple risk factors (e.g. older age, smoking, diabetes, hypertension and known dyslipidemias)",
     "Maladie cardiovasculaire", "Facteurs de risque cardiovasculaire multiples (âge, tabac, diabète, HTA, dyslipidémie connue)", ["3/4a", "3/4a", "2a", "3a", "2a", "1", "2"], _),
    ("hta_non_evaluable", 176, 318, "Hypertension", "History of hypertension where blood pressure CANNOT be evaluated (including hypertension during pregnancy)",
     "HTA", "Antécédent d'HTA, pression artérielle non mesurable (y compris HTA gravidique)", ["3a", "3a", "2a", "2a", "2a", "1", "2"], _),
    ("hta_controlee", 176, 423, "Hypertension", "Adequately controlled hypertension, where blood pressure CAN be evaluated", "HTA",
     "HTA bien contrôlée, pression artérielle mesurable", ["3a", "3a", "1a", "2a", "1a", "1", "1"], _),
    ("hta_140", 176, 561, "Hypertension", "Elevated blood pressure levels: systolic 140–159 or diastolic 90–99 mm Hg", "HTA",
     "Pression artérielle élevée : systolique 140-159 ou diastolique 90-99 mm Hg", ["3", "3", "1", "2", "1", "1", "1"], _),
    ("hta_160", 176, 609, "Hypertension", "Elevated blood pressure levels: systolic ≥ 160 or diastolic ≥ 100 mm Hg", "HTA",
     "Pression artérielle élevée : systolique ≥ 160 ou diastolique ≥ 100 mm Hg", ["4", "4", "2", "3", "2", "1", "2"], _),
    ("hta_vasculaire", 176, 654, "Hypertension", "Vascular disease", "HTA", "Atteinte vasculaire", ["4", "4", "2", "3", "2", "1", "2"], _),
    ("hta_grossesse_atcd", 177, 189, "History of high blood pressure during pregnancy", "History of high blood pressure during pregnancy (where current blood pressure is measurable and normal)",
     "HTA gravidique", "Antécédent d'HTA gravidique (pression actuelle mesurable et normale)", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("tvp_atcd", 177, 339, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "History of DVT/PE", "TVP / EP", "Antécédent de TVP ou d'EP", ["4", "4", "2", "2", "2", "1", "2"], _),
    ("tvp_aigue", 177, 360, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "Acute DVT/PE", "TVP / EP", "TVP ou EP aiguë", ["4", "4", "3", "3", "3", "1", "3"], _),
    ("tvp_anticoag", 177, 384, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "DVT/PE and established on anticoagulant therapy", "TVP / EP",
     "TVP ou EP sous traitement anticoagulant établi", ["4", "4", "2", "2", "2", "1", "2"], _),
    ("tvp_familiale", 177, 441, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "Family history (first-degree relatives)", "TVP / EP",
     "Antécédent familial (premier degré)", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("chir_majeure_immob", 177, 513, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "Major surgery with prolonged immobilization", "TVP / EP",
     "Chirurgie majeure avec immobilisation prolongée", ["4", "4", "2", "2", "2", "1", "2"], _),
    ("chir_majeure", 177, 546, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "Major surgery without prolonged immobilization", "TVP / EP",
     "Chirurgie majeure sans immobilisation prolongée", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("chir_mineure", 177, 582, "Deep vein thrombosis (DVT)/pulmonary embolism (PE)", "Minor surgery without immobilization", "TVP / EP",
     "Chirurgie mineure sans immobilisation", ["1"] * 7, _),
    ("thrombophilie", 178, 189, "Known thrombogenic mutations", "Known thrombogenic mutations (e.g. factor V Leiden; prothrombin mutation; protein S, protein C and antithrombin deficiencies)",
     "Thrombophilie", "Mutation thrombogène connue (facteur V Leiden, mutation de la prothrombine, déficits en protéine S, C, antithrombine)", ["4", "4", "2", "2", "2", "1", "2"], _),
    ("varices", 178, 330, "Superficial venous disorders", "Varicose veins", "Veines superficielles", "Varices", ["1"] * 7, _),
    ("tvs", 178, 354, "Superficial venous disorders", "Superficial venous thrombosis (SVT)", "Veines superficielles", "Thrombose veineuse superficielle", ["2a", "2a", "1", "1", "1", "1", "1"], _),
    ("cardiopathie_isch", 178, 411, "Current and history of ischaemic heart disease", "Current and history of ischaemic heart disease", "Cardiopathie ischémique",
     "Cardiopathie ischémique actuelle ou antérieure", ["4", "4", "I:2|C:3", "3", "I:2|C:3", "1", "I:2|C:3"], _),
    ("avc", 178, 459, "Stroke", "Stroke (history of cerebrovascular accident)", "AVC", "Antécédent d'accident vasculaire cérébral", ["4", "4", "I:2|C:3", "3", "I:2|C:3", "1", "2"], _),
    ("dyslipidemie", 178, 489, "Known dyslipidaemias", "Known dyslipidaemias without other cardiovascular risk factors", "Dyslipidémie",
     "Dyslipidémie connue sans autre facteur de risque cardiovasculaire", ["2", "2", "2", "2", "2", "1", "2"], _),
    ("valvulopathie", 178, 600, "Valvular heart disease", "Uncomplicated", "Valvulopathie", "Non compliquée", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("valvulopathie_comp", 178, 624, "Valvular heart disease", "Complicated (pulmonary hypertension, risk of atrial fibrillation, history of subacute bacterial endocarditis)",
     "Valvulopathie", "Compliquée (HTAP, risque de fibrillation auriculaire, antécédent d'endocardite)", ["4", "4", "1", "1", "1", "2a", "2a"], _),
    ("lupus_apl", 179, 252, "Systemic lupus erythematosus (SLE)", "Positive (or unknown) antiphospholipid antibodies", "Lupus",
     "Anticorps antiphospholipides positifs (ou inconnus)", ["4", "4", "3", "I:3|C:3", "3", "I:1|C:1", "3"], _),
    ("lupus_thrombopenie", 179, 312, "Systemic lupus erythematosus (SLE)", "Severe thrombocytopenia", "Lupus", "Thrombopénie sévère",
     ["2", "2", "2", "I:3|C:2", "2", "I:3a|C:2a", "2a"], _),
    ("lupus_immunosup", 179, 351, "Systemic lupus erythematosus (SLE)", "Immunosuppressive treatment", "Lupus", "Traitement immunosuppresseur",
     ["2", "2", "2", "I:2|C:2", "2", "I:2|C:1", "2"], _),
    ("lupus_autre", 179, 399, "Systemic lupus erythematosus (SLE)", "None of the above", "Lupus", "Aucune des situations ci-dessus",
     ["2", "2", "2", "I:2|C:2", "2", "I:1|C:1", "2"], _),
    ("cephalees", 180, 234, "Headaches", "Non-migrainous (mild or severe)", "Céphalées", "Non migraineuses (légères ou sévères)",
     ["I:1|C:2", "I:1|C:2", "I:1|C:1", "I:1|C:1", "I:1|C:1", "1", "I:1|C:1"], _),
    ("migraine_35", 180, 315, "Headaches", "Migraine without aura, age < 35 years", "Céphalées", "Migraine sans aura, âge < 35 ans",
     ["I:2|C:3", "I:2|C:3", "I:1|C:2", "I:2|C:2", "I:2|C:2", "1", "2"], _),
    ("migraine_35p", 180, 339, "Headaches", "Migraine without aura, age ≥ 35 years", "Céphalées", "Migraine sans aura, âge ≥ 35 ans",
     ["I:3|C:4", "I:3|C:4", "I:1|C:2", "I:2|C:2", "I:2|C:2", "1", "2"], _),
    ("migraine_aura", 180, 363, "Headaches", "Migraine with aura (at any age)", "Céphalées", "Migraine avec aura (quel que soit l'âge)",
     ["I:4|C:4", "I:4|C:4", "I:2|C:3", "I:2|C:3", "I:2|C:3", "1", "2"], _),
    ("epilepsie", 180, (380, 400), "Epilepsy", "Epilepsy", "Épilepsie", "Épilepsie (traitement : voir interactions)", ["1a", "1a", "1a", "1a", "1a", "1", "1"], _),
    ("depression", 180, 450, "Depressive disorders", "Depressive disorders", "Dépression", "Troubles dépressifs", ["1"] * 7, _),
    ("saign_irreguliers", 180, 531, "Vaginal bleeding patterns", "Irregular pattern without heavy bleeding", "Profil de saignement",
     "Saignements irréguliers non abondants", ["1", "1", "2", "2", "2", "1", "I:1|C:1"], _),
    ("saign_abondants", 180, 579, "Vaginal bleeding patterns", "Heavy or prolonged bleeding (includes regular and irregular patterns)", "Profil de saignement",
     "Saignements abondants ou prolongés (réguliers ou non)", ["1", "1", "2", "2", "2", "2", "I:1|C:2"], _),
    ("saign_inexpliques", 180, 705, "Unexplained vaginal bleeding (suspicious for serious condition)", "Before evaluation", "Saignement inexpliqué",
     "Saignement vaginal inexpliqué (suspect), avant bilan", ["2", "2", "2", "3", "3", "I:4|C:2", "I:4|C:2"], _),
    ("endometriose", 180, 729, "Endometriosis", "Endometriosis", "Endométriose", "Endométriose", ["1", "1", "1", "1", "1", "2", "1"], _),
    ("kyste_ovaire", 181, 189, "Benign ovarian tumours", "Benign ovarian tumours (including cysts)", "Tumeur ovarienne bénigne",
     "Tumeur ovarienne bénigne (y compris kystes)", ["1"] * 7, _),
    ("dysmenorrhee", 181, 234, "Severe dysmenorrhoea", "Severe dysmenorrhoea", "Dysménorrhée", "Dysménorrhée sévère", ["1", "1", "1", "1", "1", "2", "1"], _),
    ("mtg_decroissante", 181, 303, "Gestational trophoblastic disease", "Decreasing or undetectable β-hCG levels", "Maladie trophoblastique",
     "β-hCG en décroissance ou indétectable", ["1", "1", "1", "1", "1", "3", "3"], _),
    ("mtg_persistante", 181, 351, "Gestational trophoblastic disease", "Persistently elevated β-hCG levels or malignant disease", "Maladie trophoblastique",
     "β-hCG élevée persistante ou maladie maligne", ["1", "1", "1", "1", "1", "4", "4"], _),
    ("ectropion", 181, 408, "Cervical ectropion", "Cervical ectropion", "Col", "Ectropion", ["1"] * 7, _),
    ("cin", 181, 432, "Cervical intraepithelial neoplasia (CIN)", "Cervical intraepithelial neoplasia (CIN)", "Col", "Néoplasie intraépithéliale cervicale (CIN)",
     ["2", "2", "1", "2", "2", "1", "2"], _),
    ("cancer_col", 181, 501, "Cervical cancer", "Cervical cancer", "Col", "Cancer du col", ["2", "2", "1", "2", "2", "I:4|C:2", "I:4|C:2"], _),
    ("sein_masse", 181, (542, 562), "Breast disease", "Undiagnosed mass", "Sein", "Masse non explorée", ["2a", "2a", "2a", "2a", "2a", "1", "2"], _),
    ("sein_benin", 181, 570, "Breast disease", "Benign breast disease", "Sein", "Pathologie mammaire bénigne", ["1"] * 7, _),
    ("sein_atcd_familial", 181, 606, "Breast disease", "Family history of cancer", "Sein", "Antécédent familial de cancer", ["1"] * 7, _),
    ("cancer_sein", 181, 663, "Breast disease", "Breast cancer: current", "Sein", "Cancer du sein actuel", ["4", "4", "4", "4", "4", "1", "4"], _),
    ("cancer_sein_5ans", 181, 687, "Breast disease", "Breast cancer: past and no evidence of current disease for 5 years", "Sein",
     "Cancer du sein ancien, sans signe de maladie depuis 5 ans", ["3", "3", "3", "3", "3", "1", "3"], _),
    ("cancer_endometre", 182, 213, "Endometrial cancer", "Endometrial cancer", "Utérus", "Cancer de l'endomètre", ["1", "1", "1", "1", "1", "I:4|C:2", "I:4|C:2"], _),
    ("cancer_ovaire", 182, 234, "Ovarian cancer", "Ovarian cancer", "Ovaire", "Cancer de l'ovaire", ["1", "1", "1", "1", "1", "I:3|C:2", "I:3|C:2"], _),
    ("myome", 182, 282, "Uterine fibroids", "Without distortion of the uterine cavity", "Utérus", "Myome sans déformation de la cavité", ["1"] * 7, _),
    ("myome_cavite", 182, 327, "Uterine fibroids", "With distortion of the uterine cavity", "Utérus", "Myome déformant la cavité", ["1", "1", "1", "1", "1", "4", "4"], _),
    ("malformation_cavite", 182, 408, "Anatomical abnormalities", "That distort the uterine cavity", "Utérus", "Malformation déformant la cavité", ["", "", "", "", "", "4", "4"], _),
    ("malformation", 182, 444, "Anatomical abnormalities", "That do not distort the uterine cavity", "Utérus", "Malformation ne déformant pas la cavité", ["", "", "", "", "", "2", "2"], _),
    ("ip_grossesse", 182, 570, "Pelvic inflammatory disease (PID)", "Past PID (assuming no current risk factors for STIs) with subsequent pregnancy", "Infection génitale haute",
     "Antécédent d'IGH (sans facteur de risque actuel d'IST), grossesse ultérieure", ["1", "1", "1", "1", "1", "I:1|C:1", "I:1|C:1"], _),
    ("ip_sans_grossesse", 182, 606, "Pelvic inflammatory disease (PID)", "Past PID (assuming no current risk factors for STIs) without subsequent pregnancy", "Infection génitale haute",
     "Antécédent d'IGH (sans facteur de risque actuel d'IST), sans grossesse ultérieure", ["1", "1", "1", "1", "1", "I:2|C:2", "I:2|C:2"], _),
    ("igh_actuelle", 182, 651, "Pelvic inflammatory disease (PID)", "Current PID", "Infection génitale haute", "IGH actuelle", ["1", "1", "1", "1", "1", "I:4|C:2a", "I:4|C:2a"], _),
    ("cervicite", 183, 222, "Sexually transmitted infections (STIs)", "Current purulent cervicitis or chlamydial infection or gonorrhoea", "IST",
     "Cervicite purulente, chlamydia ou gonocoque actuels", ["1", "1", "1", "1", "1", "I:4|C:2a", "I:4|C:2a"], _),
    ("ist_autres", 183, 294, "Sexually transmitted infections (STIs)", "Other STIs (excluding HIV and hepatitis)", "IST", "Autres IST (hors VIH et hépatites)",
     ["1", "1", "1", "1", "1", "I:2|C:2", "I:2|C:2"], _),
    ("vaginite", 183, 339, "Sexually transmitted infections (STIs)", "Vaginitis (including Trichomonas vaginalis and bacterial vaginosis)", "IST",
     "Vaginite (y compris trichomonase et vaginose bactérienne)", ["1", "1", "1", "1", "1", "I:2|C:2", "I:2|C:2"], _),
    ("ist_risque", 183, 396, "Sexually transmitted infections (STIs)", "Increased risk of STIs", "IST", "Risque accru d'IST",
     ["1", "1", "1", "1", "1", "I:2/3a|C:2", "I:2/3a|C:2"], _),
    ("vih_risque", 184, 234, "HIV/AIDS", "High risk of HIV", "VIH", "Risque élevé de VIH", ["1", "1", "1", "1", "1", "I:1a|C:1a", "I:1a|C:1a"], _),
    ("vih_stade12", 184, 258, "HIV/AIDS", "Asymptomatic or mild HIV clinical disease (WHO stage 1 or 2)", "VIH", "VIH asymptomatique ou peu symptomatique (stade OMS 1 ou 2)",
     ["1a", "1a", "1a", "1a", "1a", "I:2|C:2", "I:2|C:2"], _),
    ("vih_stade34", 184, 315, "HIV/AIDS", "Severe or advanced HIV clinical disease (WHO stage 3 or 4)", "VIH", "VIH sévère ou avancé (stade OMS 3 ou 4)",
     ["1a", "1a", "1a", "1a", "1a", "I:3|C:2a", "I:3|C:2a"], _),
    ("bilharziose", 184, 408, "Schistosomiasis", "Uncomplicated", "Autres infections", "Bilharziose non compliquée", ["1"] * 7, _),
    ("bilharziose_fibrose", 184, 432, "Schistosomiasis", "Fibrosis of the liver", "Autres infections", "Bilharziose avec fibrose hépatique", ["1"] * 7, _),
    ("tb_extra_pelvienne", 184, (473, 493), "Tuberculosis", "Non-pelvic", "Autres infections", "Tuberculose non pelvienne (traitement : voir interactions)",
     ["1a", "1a", "1a", "1a", "1a", "I:1|C:1", "I:1|C:1"], _),
    ("tb_pelvienne", 184, 501, "Tuberculosis", "Pelvic", "Autres infections", "Tuberculose pelvienne", ["1a", "1a", "1a", "1a", "1a", "I:4|C:3", "I:4|C:3"], _),
    ("paludisme", 184, 543, "Malaria", "Malaria", "Autres infections", "Paludisme", ["1"] * 7, _),
    ("diabete_gesta_atcd", 185, 234, "Diabetes", "History of gestational disease", "Diabète", "Antécédent de diabète gestationnel", ["1"] * 7, _),
    ("diabete_ni", 185, 306, "Diabetes", "Non-vascular disease: non-insulin-dependent", "Diabète", "Sans atteinte vasculaire, non insulinodépendant", ["2", "2", "2", "2", "2", "1", "2"], _),
    ("diabete_id", 185, 339, "Diabetes", "Non-vascular disease: insulin-dependent", "Diabète", "Sans atteinte vasculaire, insulinodépendant", ["2", "2", "2", "2", "2", "1", "2"], _),
    ("diabete_microvasc", 185, 375, "Diabetes", "Nephropathy/retinopathy/neuropathy", "Diabète", "Néphropathie, rétinopathie ou neuropathie", ["3/4a", "3/4a", "2", "3", "2", "1", "2"], _),
    ("diabete_vasc", 185, 420, "Diabetes", "Other vascular disease or diabetes of > 20 years' duration", "Diabète", "Autre atteinte vasculaire ou diabète depuis plus de 20 ans",
     ["3/4a", "3/4a", "2", "3", "2", "1", "2"], _),
    ("goitre", 185, 501, "Thyroid disorders", "Simple goitre", "Thyroïde", "Goitre simple", ["1"] * 7, _),
    ("hyperthyroidie", 185, 525, "Thyroid disorders", "Hyperthyroid", "Thyroïde", "Hyperthyroïdie", ["1"] * 7, _),
    ("hypothyroidie", 185, 549, "Thyroid disorders", "Hypothyroid", "Thyroïde", "Hypothyroïdie", ["1"] * 7, _),
    ("lithiase_cholecystectomie", 185, 642, "Gall bladder disease", "Symptomatic: treated by cholecystectomy", "Vésicule biliaire", "Symptomatique, traitée par cholécystectomie",
     ["2", "2", "2", "2", "2", "1", "2"], _),
    ("lithiase_medicale", 185, 678, "Gall bladder disease", "Symptomatic: medically treated", "Vésicule biliaire", "Symptomatique, traitement médical", ["3", "2", "2", "2", "2", "1", "2"], _),
    ("lithiase_actuelle", 185, 699, "Gall bladder disease", "Symptomatic: current", "Vésicule biliaire", "Symptomatique, actuelle", ["3", "2", "2", "2", "2", "1", "2"], _),
    ("lithiase_asympto", 185, 723, "Gall bladder disease", "Asymptomatic", "Vésicule biliaire", "Asymptomatique", ["2", "2", "2", "2", "2", "1", "2"], _),
    ("cholestase_grossesse", 186, 213, "History of cholestasis", "Pregnancy-related", "Cholestase", "Antécédent de cholestase gravidique", ["2", "2", "1", "1", "1", "1", "1"], _),
    ("cholestase_coc", 186, 234, "History of cholestasis", "Past-COC-related", "Cholestase", "Antécédent de cholestase sous COC", ["3", "2", "2", "2", "2", "1", "2"], _),
    ("hepatite_aigue", 186, 282, "Viral hepatitis", "Acute or flare", "Hépatite virale", "Aiguë ou poussée", ["I:3/4a|C:2", "I:3|C:2", "1", "1", "1", "1", "1"], _),
    ("hepatite_porteur", 186, 306, "Viral hepatitis", "Carrier", "Hépatite virale", "Portage", ["I:1|C:1", "I:1|C:1", "1", "1", "1", "1", "1"], _),
    ("hepatite_chronique", 186, 327, "Viral hepatitis", "Chronic", "Hépatite virale", "Chronique", ["I:1|C:1", "I:1|C:1", "1", "1", "1", "1", "1"], _),
    ("cirrhose", 186, 375, "Cirrhosis", "Mild (compensated)", "Cirrhose", "Compensée", ["1"] * 7, _),
    ("cirrhose_decomp", 186, 408, "Cirrhosis", "Severe (decompensated)", "Cirrhose", "Décompensée", ["4", "3", "3", "3", "3", "1", "3"], _),
    ("hnf", 186, 492, "Liver tumours", "Benign: focal nodular hyperplasia", "Tumeur hépatique", "Hyperplasie nodulaire focale", ["2", "2", "2", "2", "2", "1", "2"], _),
    ("adenome_hepatique", 186, 525, "Liver tumours", "Benign: hepatocellular adenoma", "Tumeur hépatique", "Adénome hépatocellulaire", ["4", "3", "3", "3", "3", "1", "3"], _),
    ("hepatocarcinome", 186, 561, "Liver tumours", "Malignant (hepatoma)", "Tumeur hépatique", "Maligne (hépatocarcinome)", ["4", "3/4", "3", "3", "3", "1", "3"], _),
    ("thalassemie", 187, 213, "Anaemias", "Thalassaemia", "Anémie", "Thalassémie", ["1", "1", "1", "1", "1", "2", "1"], _),
    ("drepanocytose", 187, 234, "Anaemias", "Sickle cell disease", "Anémie", "Drépanocytose", ["2", "2", "1", "1", "1", "2", "1"], _),
    ("anemie_ferriprive", 187, 258, "Anaemias", "Iron-deficiency anaemia", "Anémie", "Anémie ferriprive", ["1", "1", "1", "1", "1", "2", "1"], _),
    ("anticonvulsivants", 189, (206, 235), "Anticonvulsant therapy", "Certain anticonvulsants (phenytoin, carbamazepine, barbiturates, primidone, topiramate, oxcarbazepine)",
     "Interactions", "Anticonvulsivants inducteurs (phénytoïne, carbamazépine, barbituriques, primidone, topiramate, oxcarbazépine)",
     ["3†", "2", "3a", "DMPA=1;NET-EN=2a", "2a", "1", "1"], _),
    ("lamotrigine", 189, 318, "Anticonvulsant therapy", "Lamotrigine", "Interactions", "Lamotrigine", ["3a", "3", "1", "1", "1", "1", "1"], _),
    ("antibiotiques", 189, 375, "Antimicrobial therapy", "Broad-spectrum antibiotics", "Interactions", "Antibiotiques à large spectre", ["1"] * 7, _),
    ("antifongiques", 189, 411, "Antimicrobial therapy", "Antifungals", "Interactions", "Antifongiques", ["1"] * 7, _),
    ("antiparasitaires", 189, 435, "Antimicrobial therapy", "Antiparasitics", "Interactions", "Antiparasitaires", ["1"] * 7, _),
    ("rifampicine", 189, (452, 481), "Antimicrobial therapy", "Rifampicin or rifabutin therapy", "Interactions", "Rifampicine ou rifabutine",
     ["3", "2a", "3a", "DMPA=1;NET-EN=2a", "2a", "1", "1"], _),
]


def fenetre(y):
    return y if isinstance(y, tuple) else (y - 4, y + 13)


def rectangles(i, cell):
    """Rectangles (x0, x1) et valeur attendue pour la cellule de la colonne i."""
    lo, hi = BORNES[i]
    if cell.startswith("I:"):
        a, c = cell[2:].split("|C:")
        return [(lo, CENTRE[i], a), (CENTRE[i], hi, c)]
    return [(lo, hi, cell)]


class Lecteurs:
    def __init__(self, pdf_path):
        import pdfplumber
        import pypdfium2 as pdfium
        self.plumb = pdfplumber.open(pdf_path)
        self.fium = pdfium.PdfDocument(pdf_path)
        self._tp = {}

    def plumber(self, page, x0, x1, t0, t1):
        return re.sub(r"\s", "", self.plumb.pages[page - 1].within_bbox((x0, t0, x1, t1)).extract_text() or "")

    def pdfium(self, page, x0, x1, t0, t1):
        if page not in self._tp:
            pg = self.fium[page - 1]
            self._tp[page] = (pg.get_height(), pg.get_textpage())
        h, tp = self._tp[page]
        return re.sub(r"\s", "", tp.get_text_bounded(left=x0, bottom=h - t1, right=x1, top=h - t0))


def verifier(lect, rows=ROWS):
    """Retourne (anomalies, ok_par_code). Chaque cellule doit être lue à l'identique par les deux moteurs."""
    anomalies, ok = [], {}
    for code, page, y, *_r, cells, _p in rows:
        t0, t1 = fenetre(y)
        bon = True
        for i, cell in enumerate(cells):
            for x0, x1, attendu in rectangles(i, cell):
                a = lect.plumber(page, x0, x1, t0, t1)
                b = lect.pdfium(page, x0, x1, t0, t1)
                if not (a == b == attendu):
                    bon = False
                    anomalies.append((code, METHODES[i], attendu, a, b))
        ok[code] = bon
    return anomalies, ok


VAL = re.compile(r"^(NA|[0-9].*|DMPA.*|NET-EN.*|Menarche|to|<|≥|>|=|not|BF|a|1;)$")


def exhaustivite(lect, rows=ROWS):
    """Valeurs du tableau (x ≥ 160) hors de toute ligne transcrite, zones exclues et notes de bas de page mises à part."""
    orphelins = []
    for page in range(173, 190):
        pg = lect.plumb.pages[page - 1]
        words = pg.extract_words()
        lignes = {}
        for w in words:
            lignes.setdefault(round(w["top"] / 3), []).append(w)
        fin = 800
        debut = min(w["top"] for w in words if w["text"].startswith("continuationb")) + 8
        for k, ws in lignes.items():
            ws = sorted(ws, key=lambda w: w["x0"])
            t = ws[0]["text"]
            if ws[0]["x0"] < 70 and (t in ("a", "b") or re.match(r"^[A-Z][A-Za-z/-]*:$", t)):
                fin = min(fin, ws[0]["top"])
        zones = [fenetre(y) for _c, p, y, *_r in rows if p == page]
        for w in words:
            if w["x0"] < 160 or w["top"] < debut or w["top"] >= fin - 1 or not VAL.match(w["text"]):
                continue
            if page in EXCLUS and EXCLUS[page][0] <= w["top"] <= EXCLUS[page][1]:
                continue
            if not any(t0 <= w["top"] and w["bottom"] <= t1 for t0, t1 in zones):
                orphelins.append((page, round(w["top"]), round(w["x0"]), w["text"]))
    return orphelins


def texte_ligne(row):
    code, page, y, g_en, l_en, g_fr, l_fr, cells, parent = row
    parts = []
    for i, c in enumerate(cells):
        if not c:
            continue
        v = c.replace("I:", "I ").replace("|C:", ", C ") if c.startswith("I:") else c
        parts.append(f"{METHODES_EN[i]} {v}")
    titre = l_en if l_en.startswith(g_en) else f"{g_en} – {l_en}"
    return f"WHO MEC 2025 summary table – {titre}: " + "; ".join(parts) + "."
