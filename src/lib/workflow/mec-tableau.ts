// Fichier généré par scripts/gen-mec.mjs depuis le bundle clinique : ne pas modifier à la main.
// Source : OMS, Medical eligibility criteria for contraceptive use, 6e édition (2025), tableau récapitulatif (section 5.12).
// Cellule « { I, C } » : initiation et poursuite distinctes ; absente : case vide dans la source.
export type MethodeMec = "COC" | "CIC" | "POP" | "DMPA" | "IMP" | "CU" | "LNG";
export type CelluleMec = string | { I: string; C: string };
export type LigneMec = { code: string; ragId: string; groupe: string; libelle: string; cellules: Partial<Record<MethodeMec, CelluleMec>>; page: string; parent?: string };
export const MEC_LIGNES: LigneMec[] = [
 {
  "code": "grossesse",
  "ragId": "WHO-MEC-2025-SUMM-grossesse",
  "groupe": "Grossesse",
  "libelle": "Grossesse",
  "cellules": {
   "COC": "NA",
   "CIC": "NA",
   "POP": "NA",
   "IMP": "NA",
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "age",
  "ragId": "WHO-MEC-2025-SUMM-age",
  "groupe": "Âge",
  "libelle": "Âge (catégorie selon l'âge, voir la cellule)",
  "cellules": {
   "COC": "Menarcheto<40=1≥40=2",
   "CIC": "Menarcheto<40=1≥40=2",
   "POP": "Menarcheto<18=118–45=1>45=1",
   "DMPA": "Menarcheto<18=218–45=1>45=2",
   "IMP": "Menarcheto<18=118–45=1>45=1",
   "CU": "Menarcheto<20=2≥20=1",
   "LNG": "Menarcheto<20=2≥20=1"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "nullipare",
  "ragId": "WHO-MEC-2025-SUMM-nullipare",
  "groupe": "Parité",
  "libelle": "Nullipare",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "2"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "multipare",
  "ragId": "WHO-MEC-2025-SUMM-multipare",
  "groupe": "Parité",
  "libelle": "Multipare",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "allait_6s",
  "ragId": "WHO-MEC-2025-SUMM-allait_6s",
  "groupe": "Allaitement",
  "libelle": "< 6 semaines du post-partum",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "allait_6s_6m",
  "ragId": "WHO-MEC-2025-SUMM-allait_6s_6m",
  "groupe": "Allaitement",
  "libelle": "6 semaines à < 6 mois du post-partum (allaitement prédominant)",
  "cellules": {
   "COC": "3",
   "CIC": "3",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "allait_6m",
  "ragId": "WHO-MEC-2025-SUMM-allait_6m",
  "groupe": "Allaitement",
  "libelle": "≥ 6 mois du post-partum",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1"
  },
  "page": "p. 173 (PDF)"
 },
 {
  "code": "pp_nonallait_21",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21",
  "groupe": "Post-partum sans allaitement",
  "libelle": "< 21 jours",
  "cellules": {
   "POP": "1",
   "DMPA": "1",
   "IMP": "1"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_nonallait_21_sans",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21_sans",
  "groupe": "Post-partum sans allaitement",
  "libelle": "< 21 jours, sans autre facteur de risque de MTEV",
  "cellules": {
   "COC": "3a",
   "CIC": "3a"
  },
  "page": "p. 174 (PDF)",
  "parent": "pp_nonallait_21"
 },
 {
  "code": "pp_nonallait_21_avec",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21_avec",
  "groupe": "Post-partum sans allaitement",
  "libelle": "< 21 jours, avec autre facteur de risque de MTEV",
  "cellules": {
   "COC": "4a",
   "CIC": "4a"
  },
  "page": "p. 174 (PDF)",
  "parent": "pp_nonallait_21"
 },
 {
  "code": "pp_nonallait_21_42",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21_42",
  "groupe": "Post-partum sans allaitement",
  "libelle": "21 à 42 jours",
  "cellules": {
   "POP": "1",
   "DMPA": "1",
   "IMP": "1"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_nonallait_21_42_sans",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21_42_sans",
  "groupe": "Post-partum sans allaitement",
  "libelle": "21 à 42 jours, sans autre facteur de risque de MTEV",
  "cellules": {
   "COC": "2a",
   "CIC": "2a"
  },
  "page": "p. 174 (PDF)",
  "parent": "pp_nonallait_21_42"
 },
 {
  "code": "pp_nonallait_21_42_avec",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_21_42_avec",
  "groupe": "Post-partum sans allaitement",
  "libelle": "21 à 42 jours, avec autre facteur de risque de MTEV",
  "cellules": {
   "COC": "3a",
   "CIC": "3a"
  },
  "page": "p. 174 (PDF)",
  "parent": "pp_nonallait_21_42"
 },
 {
  "code": "pp_nonallait_42",
  "ragId": "WHO-MEC-2025-SUMM-pp_nonallait_42",
  "groupe": "Post-partum sans allaitement",
  "libelle": "> 42 jours",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_diu_48h",
  "ragId": "WHO-MEC-2025-SUMM-pp_diu_48h",
  "groupe": "Post-partum (DIU, initiation)",
  "libelle": "< 48 heures, y compris pose juste après la délivrance",
  "cellules": {
   "CU": "1",
   "LNG": "notBF=1;BF=2"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_diu_48h_4s",
  "ragId": "WHO-MEC-2025-SUMM-pp_diu_48h_4s",
  "groupe": "Post-partum (DIU, initiation)",
  "libelle": "48 heures à < 4 semaines",
  "cellules": {
   "CU": "3",
   "LNG": "3"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_diu_4s",
  "ragId": "WHO-MEC-2025-SUMM-pp_diu_4s",
  "groupe": "Post-partum (DIU, initiation)",
  "libelle": "≥ 4 semaines",
  "cellules": {
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "pp_sepsis",
  "ragId": "WHO-MEC-2025-SUMM-pp_sepsis",
  "groupe": "Post-partum (DIU, initiation)",
  "libelle": "Infection puerpérale",
  "cellules": {
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 174 (PDF)"
 },
 {
  "code": "ivg_t1",
  "ragId": "WHO-MEC-2025-SUMM-ivg_t1",
  "groupe": "Après avortement",
  "libelle": "Premier trimestre",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "ivg_t2",
  "ragId": "WHO-MEC-2025-SUMM-ivg_t2",
  "groupe": "Après avortement",
  "libelle": "Deuxième trimestre",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "2"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "ivg_septique",
  "ragId": "WHO-MEC-2025-SUMM-ivg_septique",
  "groupe": "Après avortement",
  "libelle": "Juste après un avortement septique",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "geu_atcd",
  "ragId": "WHO-MEC-2025-SUMM-geu_atcd",
  "groupe": "Antécédent de GEU",
  "libelle": "Antécédent de grossesse extra-utérine",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "2",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "chir_pelvienne",
  "ragId": "WHO-MEC-2025-SUMM-chir_pelvienne",
  "groupe": "Chirurgie pelvienne",
  "libelle": "Antécédent de chirurgie pelvienne (césarienne : voir post-partum)",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "tabac_35",
  "ragId": "WHO-MEC-2025-SUMM-tabac_35",
  "groupe": "Tabac",
  "libelle": "Âge < 35 ans",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "tabac_35p_15",
  "ragId": "WHO-MEC-2025-SUMM-tabac_35p_15",
  "groupe": "Tabac",
  "libelle": "Âge ≥ 35 ans, < 15 cigarettes par jour",
  "cellules": {
   "COC": "3",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "tabac_35p_15p",
  "ragId": "WHO-MEC-2025-SUMM-tabac_35p_15p",
  "groupe": "Tabac",
  "libelle": "Âge ≥ 35 ans, ≥ 15 cigarettes par jour",
  "cellules": {
   "COC": "4",
   "CIC": "3",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "obesite",
  "ragId": "WHO-MEC-2025-SUMM-obesite",
  "groupe": "Obésité",
  "libelle": "IMC ≥ 30 kg/m²",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "obesite_ado",
  "ragId": "WHO-MEC-2025-SUMM-obesite_ado",
  "groupe": "Obésité",
  "libelle": "De la ménarche à < 18 ans et IMC ≥ 30 kg/m²",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "2a",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "ta_inconnue",
  "ragId": "WHO-MEC-2025-SUMM-ta_inconnue",
  "groupe": "Pression artérielle",
  "libelle": "Mesure de la pression artérielle impossible",
  "cellules": {
   "COC": "NA",
   "CIC": "NA",
   "POP": "NA",
   "DMPA": "NA",
   "IMP": "NA",
   "CU": "NA",
   "LNG": "NA"
  },
  "page": "p. 175 (PDF)"
 },
 {
  "code": "fdr_cv_multiples",
  "ragId": "WHO-MEC-2025-SUMM-fdr_cv_multiples",
  "groupe": "Maladie cardiovasculaire",
  "libelle": "Facteurs de risque cardiovasculaire multiples (âge, tabac, diabète, HTA, dyslipidémie connue)",
  "cellules": {
   "COC": "3/4a",
   "CIC": "3/4a",
   "POP": "2a",
   "DMPA": "3a",
   "IMP": "2a",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_non_evaluable",
  "ragId": "WHO-MEC-2025-SUMM-hta_non_evaluable",
  "groupe": "HTA",
  "libelle": "Antécédent d'HTA, pression artérielle non mesurable (y compris HTA gravidique)",
  "cellules": {
   "COC": "3a",
   "CIC": "3a",
   "POP": "2a",
   "DMPA": "2a",
   "IMP": "2a",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_controlee",
  "ragId": "WHO-MEC-2025-SUMM-hta_controlee",
  "groupe": "HTA",
  "libelle": "HTA bien contrôlée, pression artérielle mesurable",
  "cellules": {
   "COC": "3a",
   "CIC": "3a",
   "POP": "1a",
   "DMPA": "2a",
   "IMP": "1a",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_140",
  "ragId": "WHO-MEC-2025-SUMM-hta_140",
  "groupe": "HTA",
  "libelle": "Pression artérielle élevée : systolique 140-159 ou diastolique 90-99 mm Hg",
  "cellules": {
   "COC": "3",
   "CIC": "3",
   "POP": "1",
   "DMPA": "2",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_160",
  "ragId": "WHO-MEC-2025-SUMM-hta_160",
  "groupe": "HTA",
  "libelle": "Pression artérielle élevée : systolique ≥ 160 ou diastolique ≥ 100 mm Hg",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "3",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_vasculaire",
  "ragId": "WHO-MEC-2025-SUMM-hta_vasculaire",
  "groupe": "HTA",
  "libelle": "Atteinte vasculaire",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "3",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 176 (PDF)"
 },
 {
  "code": "hta_grossesse_atcd",
  "ragId": "WHO-MEC-2025-SUMM-hta_grossesse_atcd",
  "groupe": "HTA gravidique",
  "libelle": "Antécédent d'HTA gravidique (pression actuelle mesurable et normale)",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "tvp_atcd",
  "ragId": "WHO-MEC-2025-SUMM-tvp_atcd",
  "groupe": "TVP / EP",
  "libelle": "Antécédent de TVP ou d'EP",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "tvp_aigue",
  "ragId": "WHO-MEC-2025-SUMM-tvp_aigue",
  "groupe": "TVP / EP",
  "libelle": "TVP ou EP aiguë",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "3",
   "DMPA": "3",
   "IMP": "3",
   "CU": "1",
   "LNG": "3"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "tvp_anticoag",
  "ragId": "WHO-MEC-2025-SUMM-tvp_anticoag",
  "groupe": "TVP / EP",
  "libelle": "TVP ou EP sous traitement anticoagulant établi",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "tvp_familiale",
  "ragId": "WHO-MEC-2025-SUMM-tvp_familiale",
  "groupe": "TVP / EP",
  "libelle": "Antécédent familial (premier degré)",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "chir_majeure_immob",
  "ragId": "WHO-MEC-2025-SUMM-chir_majeure_immob",
  "groupe": "TVP / EP",
  "libelle": "Chirurgie majeure avec immobilisation prolongée",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "chir_majeure",
  "ragId": "WHO-MEC-2025-SUMM-chir_majeure",
  "groupe": "TVP / EP",
  "libelle": "Chirurgie majeure sans immobilisation prolongée",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "chir_mineure",
  "ragId": "WHO-MEC-2025-SUMM-chir_mineure",
  "groupe": "TVP / EP",
  "libelle": "Chirurgie mineure sans immobilisation",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 177 (PDF)"
 },
 {
  "code": "thrombophilie",
  "ragId": "WHO-MEC-2025-SUMM-thrombophilie",
  "groupe": "Thrombophilie",
  "libelle": "Mutation thrombogène connue (facteur V Leiden, mutation de la prothrombine, déficits en protéine S, C, antithrombine)",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "varices",
  "ragId": "WHO-MEC-2025-SUMM-varices",
  "groupe": "Veines superficielles",
  "libelle": "Varices",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "tvs",
  "ragId": "WHO-MEC-2025-SUMM-tvs",
  "groupe": "Veines superficielles",
  "libelle": "Thrombose veineuse superficielle",
  "cellules": {
   "COC": "2a",
   "CIC": "2a",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "cardiopathie_isch",
  "ragId": "WHO-MEC-2025-SUMM-cardiopathie_isch",
  "groupe": "Cardiopathie ischémique",
  "libelle": "Cardiopathie ischémique actuelle ou antérieure",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": {
    "I": "2",
    "C": "3"
   },
   "DMPA": "3",
   "IMP": {
    "I": "2",
    "C": "3"
   },
   "CU": "1",
   "LNG": {
    "I": "2",
    "C": "3"
   }
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "avc",
  "ragId": "WHO-MEC-2025-SUMM-avc",
  "groupe": "AVC",
  "libelle": "Antécédent d'accident vasculaire cérébral",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": {
    "I": "2",
    "C": "3"
   },
   "DMPA": "3",
   "IMP": {
    "I": "2",
    "C": "3"
   },
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "dyslipidemie",
  "ragId": "WHO-MEC-2025-SUMM-dyslipidemie",
  "groupe": "Dyslipidémie",
  "libelle": "Dyslipidémie connue sans autre facteur de risque cardiovasculaire",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "valvulopathie",
  "ragId": "WHO-MEC-2025-SUMM-valvulopathie",
  "groupe": "Valvulopathie",
  "libelle": "Non compliquée",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "valvulopathie_comp",
  "ragId": "WHO-MEC-2025-SUMM-valvulopathie_comp",
  "groupe": "Valvulopathie",
  "libelle": "Compliquée (HTAP, risque de fibrillation auriculaire, antécédent d'endocardite)",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2a",
   "LNG": "2a"
  },
  "page": "p. 178 (PDF)"
 },
 {
  "code": "lupus_apl",
  "ragId": "WHO-MEC-2025-SUMM-lupus_apl",
  "groupe": "Lupus",
  "libelle": "Anticorps antiphospholipides positifs (ou inconnus)",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "3",
   "DMPA": {
    "I": "3",
    "C": "3"
   },
   "IMP": "3",
   "CU": {
    "I": "1",
    "C": "1"
   },
   "LNG": "3"
  },
  "page": "p. 179 (PDF)"
 },
 {
  "code": "lupus_thrombopenie",
  "ragId": "WHO-MEC-2025-SUMM-lupus_thrombopenie",
  "groupe": "Lupus",
  "libelle": "Thrombopénie sévère",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": {
    "I": "3",
    "C": "2"
   },
   "IMP": "2",
   "CU": {
    "I": "3a",
    "C": "2a"
   },
   "LNG": "2a"
  },
  "page": "p. 179 (PDF)"
 },
 {
  "code": "lupus_immunosup",
  "ragId": "WHO-MEC-2025-SUMM-lupus_immunosup",
  "groupe": "Lupus",
  "libelle": "Traitement immunosuppresseur",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": {
    "I": "2",
    "C": "2"
   },
   "IMP": "2",
   "CU": {
    "I": "2",
    "C": "1"
   },
   "LNG": "2"
  },
  "page": "p. 179 (PDF)"
 },
 {
  "code": "lupus_autre",
  "ragId": "WHO-MEC-2025-SUMM-lupus_autre",
  "groupe": "Lupus",
  "libelle": "Aucune des situations ci-dessus",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": {
    "I": "2",
    "C": "2"
   },
   "IMP": "2",
   "CU": {
    "I": "1",
    "C": "1"
   },
   "LNG": "2"
  },
  "page": "p. 179 (PDF)"
 },
 {
  "code": "cephalees",
  "ragId": "WHO-MEC-2025-SUMM-cephalees",
  "groupe": "Céphalées",
  "libelle": "Non migraineuses (légères ou sévères)",
  "cellules": {
   "COC": {
    "I": "1",
    "C": "2"
   },
   "CIC": {
    "I": "1",
    "C": "2"
   },
   "POP": {
    "I": "1",
    "C": "1"
   },
   "DMPA": {
    "I": "1",
    "C": "1"
   },
   "IMP": {
    "I": "1",
    "C": "1"
   },
   "CU": "1",
   "LNG": {
    "I": "1",
    "C": "1"
   }
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "migraine_35",
  "ragId": "WHO-MEC-2025-SUMM-migraine_35",
  "groupe": "Céphalées",
  "libelle": "Migraine sans aura, âge < 35 ans",
  "cellules": {
   "COC": {
    "I": "2",
    "C": "3"
   },
   "CIC": {
    "I": "2",
    "C": "3"
   },
   "POP": {
    "I": "1",
    "C": "2"
   },
   "DMPA": {
    "I": "2",
    "C": "2"
   },
   "IMP": {
    "I": "2",
    "C": "2"
   },
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "migraine_35p",
  "ragId": "WHO-MEC-2025-SUMM-migraine_35p",
  "groupe": "Céphalées",
  "libelle": "Migraine sans aura, âge ≥ 35 ans",
  "cellules": {
   "COC": {
    "I": "3",
    "C": "4"
   },
   "CIC": {
    "I": "3",
    "C": "4"
   },
   "POP": {
    "I": "1",
    "C": "2"
   },
   "DMPA": {
    "I": "2",
    "C": "2"
   },
   "IMP": {
    "I": "2",
    "C": "2"
   },
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "migraine_aura",
  "ragId": "WHO-MEC-2025-SUMM-migraine_aura",
  "groupe": "Céphalées",
  "libelle": "Migraine avec aura (quel que soit l'âge)",
  "cellules": {
   "COC": {
    "I": "4",
    "C": "4"
   },
   "CIC": {
    "I": "4",
    "C": "4"
   },
   "POP": {
    "I": "2",
    "C": "3"
   },
   "DMPA": {
    "I": "2",
    "C": "3"
   },
   "IMP": {
    "I": "2",
    "C": "3"
   },
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "epilepsie",
  "ragId": "WHO-MEC-2025-SUMM-epilepsie",
  "groupe": "Épilepsie",
  "libelle": "Épilepsie (traitement : voir interactions)",
  "cellules": {
   "COC": "1a",
   "CIC": "1a",
   "POP": "1a",
   "DMPA": "1a",
   "IMP": "1a",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "depression",
  "ragId": "WHO-MEC-2025-SUMM-depression",
  "groupe": "Dépression",
  "libelle": "Troubles dépressifs",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "saign_irreguliers",
  "ragId": "WHO-MEC-2025-SUMM-saign_irreguliers",
  "groupe": "Profil de saignement",
  "libelle": "Saignements irréguliers non abondants",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": {
    "I": "1",
    "C": "1"
   }
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "saign_abondants",
  "ragId": "WHO-MEC-2025-SUMM-saign_abondants",
  "groupe": "Profil de saignement",
  "libelle": "Saignements abondants ou prolongés (réguliers ou non)",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "2",
   "LNG": {
    "I": "1",
    "C": "2"
   }
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "saign_inexpliques",
  "ragId": "WHO-MEC-2025-SUMM-saign_inexpliques",
  "groupe": "Saignement inexpliqué",
  "libelle": "Saignement vaginal inexpliqué (suspect), avant bilan",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "3",
   "IMP": "3",
   "CU": {
    "I": "4",
    "C": "2"
   },
   "LNG": {
    "I": "4",
    "C": "2"
   }
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "endometriose",
  "ragId": "WHO-MEC-2025-SUMM-endometriose",
  "groupe": "Endométriose",
  "libelle": "Endométriose",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "1"
  },
  "page": "p. 180 (PDF)"
 },
 {
  "code": "kyste_ovaire",
  "ragId": "WHO-MEC-2025-SUMM-kyste_ovaire",
  "groupe": "Tumeur ovarienne bénigne",
  "libelle": "Tumeur ovarienne bénigne (y compris kystes)",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "dysmenorrhee",
  "ragId": "WHO-MEC-2025-SUMM-dysmenorrhee",
  "groupe": "Dysménorrhée",
  "libelle": "Dysménorrhée sévère",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "1"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "mtg_decroissante",
  "ragId": "WHO-MEC-2025-SUMM-mtg_decroissante",
  "groupe": "Maladie trophoblastique",
  "libelle": "β-hCG en décroissance ou indétectable",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "3",
   "LNG": "3"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "mtg_persistante",
  "ragId": "WHO-MEC-2025-SUMM-mtg_persistante",
  "groupe": "Maladie trophoblastique",
  "libelle": "β-hCG élevée persistante ou maladie maligne",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "ectropion",
  "ragId": "WHO-MEC-2025-SUMM-ectropion",
  "groupe": "Col",
  "libelle": "Ectropion",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "cin",
  "ragId": "WHO-MEC-2025-SUMM-cin",
  "groupe": "Col",
  "libelle": "Néoplasie intraépithéliale cervicale (CIN)",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "cancer_col",
  "ragId": "WHO-MEC-2025-SUMM-cancer_col",
  "groupe": "Col",
  "libelle": "Cancer du col",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "2",
   "IMP": "2",
   "CU": {
    "I": "4",
    "C": "2"
   },
   "LNG": {
    "I": "4",
    "C": "2"
   }
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "sein_masse",
  "ragId": "WHO-MEC-2025-SUMM-sein_masse",
  "groupe": "Sein",
  "libelle": "Masse non explorée",
  "cellules": {
   "COC": "2a",
   "CIC": "2a",
   "POP": "2a",
   "DMPA": "2a",
   "IMP": "2a",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "sein_benin",
  "ragId": "WHO-MEC-2025-SUMM-sein_benin",
  "groupe": "Sein",
  "libelle": "Pathologie mammaire bénigne",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "sein_atcd_familial",
  "ragId": "WHO-MEC-2025-SUMM-sein_atcd_familial",
  "groupe": "Sein",
  "libelle": "Antécédent familial de cancer",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "cancer_sein",
  "ragId": "WHO-MEC-2025-SUMM-cancer_sein",
  "groupe": "Sein",
  "libelle": "Cancer du sein actuel",
  "cellules": {
   "COC": "4",
   "CIC": "4",
   "POP": "4",
   "DMPA": "4",
   "IMP": "4",
   "CU": "1",
   "LNG": "4"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "cancer_sein_5ans",
  "ragId": "WHO-MEC-2025-SUMM-cancer_sein_5ans",
  "groupe": "Sein",
  "libelle": "Cancer du sein ancien, sans signe de maladie depuis 5 ans",
  "cellules": {
   "COC": "3",
   "CIC": "3",
   "POP": "3",
   "DMPA": "3",
   "IMP": "3",
   "CU": "1",
   "LNG": "3"
  },
  "page": "p. 181 (PDF)"
 },
 {
  "code": "cancer_endometre",
  "ragId": "WHO-MEC-2025-SUMM-cancer_endometre",
  "groupe": "Utérus",
  "libelle": "Cancer de l'endomètre",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "4",
    "C": "2"
   },
   "LNG": {
    "I": "4",
    "C": "2"
   }
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "cancer_ovaire",
  "ragId": "WHO-MEC-2025-SUMM-cancer_ovaire",
  "groupe": "Ovaire",
  "libelle": "Cancer de l'ovaire",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "3",
    "C": "2"
   },
   "LNG": {
    "I": "3",
    "C": "2"
   }
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "myome",
  "ragId": "WHO-MEC-2025-SUMM-myome",
  "groupe": "Utérus",
  "libelle": "Myome sans déformation de la cavité",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "myome_cavite",
  "ragId": "WHO-MEC-2025-SUMM-myome_cavite",
  "groupe": "Utérus",
  "libelle": "Myome déformant la cavité",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "malformation_cavite",
  "ragId": "WHO-MEC-2025-SUMM-malformation_cavite",
  "groupe": "Utérus",
  "libelle": "Malformation déformant la cavité",
  "cellules": {
   "CU": "4",
   "LNG": "4"
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "malformation",
  "ragId": "WHO-MEC-2025-SUMM-malformation",
  "groupe": "Utérus",
  "libelle": "Malformation ne déformant pas la cavité",
  "cellules": {
   "CU": "2",
   "LNG": "2"
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "ip_grossesse",
  "ragId": "WHO-MEC-2025-SUMM-ip_grossesse",
  "groupe": "Infection génitale haute",
  "libelle": "Antécédent d'IGH (sans facteur de risque actuel d'IST), grossesse ultérieure",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "1",
    "C": "1"
   },
   "LNG": {
    "I": "1",
    "C": "1"
   }
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "ip_sans_grossesse",
  "ragId": "WHO-MEC-2025-SUMM-ip_sans_grossesse",
  "groupe": "Infection génitale haute",
  "libelle": "Antécédent d'IGH (sans facteur de risque actuel d'IST), sans grossesse ultérieure",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "2",
    "C": "2"
   },
   "LNG": {
    "I": "2",
    "C": "2"
   }
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "igh_actuelle",
  "ragId": "WHO-MEC-2025-SUMM-igh_actuelle",
  "groupe": "Infection génitale haute",
  "libelle": "IGH actuelle",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "4",
    "C": "2a"
   },
   "LNG": {
    "I": "4",
    "C": "2a"
   }
  },
  "page": "p. 182 (PDF)"
 },
 {
  "code": "cervicite",
  "ragId": "WHO-MEC-2025-SUMM-cervicite",
  "groupe": "IST",
  "libelle": "Cervicite purulente, chlamydia ou gonocoque actuels",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "4",
    "C": "2a"
   },
   "LNG": {
    "I": "4",
    "C": "2a"
   }
  },
  "page": "p. 183 (PDF)"
 },
 {
  "code": "ist_autres",
  "ragId": "WHO-MEC-2025-SUMM-ist_autres",
  "groupe": "IST",
  "libelle": "Autres IST (hors VIH et hépatites)",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "2",
    "C": "2"
   },
   "LNG": {
    "I": "2",
    "C": "2"
   }
  },
  "page": "p. 183 (PDF)"
 },
 {
  "code": "vaginite",
  "ragId": "WHO-MEC-2025-SUMM-vaginite",
  "groupe": "IST",
  "libelle": "Vaginite (y compris trichomonase et vaginose bactérienne)",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "2",
    "C": "2"
   },
   "LNG": {
    "I": "2",
    "C": "2"
   }
  },
  "page": "p. 183 (PDF)"
 },
 {
  "code": "ist_risque",
  "ragId": "WHO-MEC-2025-SUMM-ist_risque",
  "groupe": "IST",
  "libelle": "Risque accru d'IST",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "2/3a",
    "C": "2"
   },
   "LNG": {
    "I": "2/3a",
    "C": "2"
   }
  },
  "page": "p. 183 (PDF)"
 },
 {
  "code": "vih_risque",
  "ragId": "WHO-MEC-2025-SUMM-vih_risque",
  "groupe": "VIH",
  "libelle": "Risque élevé de VIH",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": {
    "I": "1a",
    "C": "1a"
   },
   "LNG": {
    "I": "1a",
    "C": "1a"
   }
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "vih_stade12",
  "ragId": "WHO-MEC-2025-SUMM-vih_stade12",
  "groupe": "VIH",
  "libelle": "VIH asymptomatique ou peu symptomatique (stade OMS 1 ou 2)",
  "cellules": {
   "COC": "1a",
   "CIC": "1a",
   "POP": "1a",
   "DMPA": "1a",
   "IMP": "1a",
   "CU": {
    "I": "2",
    "C": "2"
   },
   "LNG": {
    "I": "2",
    "C": "2"
   }
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "vih_stade34",
  "ragId": "WHO-MEC-2025-SUMM-vih_stade34",
  "groupe": "VIH",
  "libelle": "VIH sévère ou avancé (stade OMS 3 ou 4)",
  "cellules": {
   "COC": "1a",
   "CIC": "1a",
   "POP": "1a",
   "DMPA": "1a",
   "IMP": "1a",
   "CU": {
    "I": "3",
    "C": "2a"
   },
   "LNG": {
    "I": "3",
    "C": "2a"
   }
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "bilharziose",
  "ragId": "WHO-MEC-2025-SUMM-bilharziose",
  "groupe": "Autres infections",
  "libelle": "Bilharziose non compliquée",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "bilharziose_fibrose",
  "ragId": "WHO-MEC-2025-SUMM-bilharziose_fibrose",
  "groupe": "Autres infections",
  "libelle": "Bilharziose avec fibrose hépatique",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "tb_extra_pelvienne",
  "ragId": "WHO-MEC-2025-SUMM-tb_extra_pelvienne",
  "groupe": "Autres infections",
  "libelle": "Tuberculose non pelvienne (traitement : voir interactions)",
  "cellules": {
   "COC": "1a",
   "CIC": "1a",
   "POP": "1a",
   "DMPA": "1a",
   "IMP": "1a",
   "CU": {
    "I": "1",
    "C": "1"
   },
   "LNG": {
    "I": "1",
    "C": "1"
   }
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "tb_pelvienne",
  "ragId": "WHO-MEC-2025-SUMM-tb_pelvienne",
  "groupe": "Autres infections",
  "libelle": "Tuberculose pelvienne",
  "cellules": {
   "COC": "1a",
   "CIC": "1a",
   "POP": "1a",
   "DMPA": "1a",
   "IMP": "1a",
   "CU": {
    "I": "4",
    "C": "3"
   },
   "LNG": {
    "I": "4",
    "C": "3"
   }
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "paludisme",
  "ragId": "WHO-MEC-2025-SUMM-paludisme",
  "groupe": "Autres infections",
  "libelle": "Paludisme",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 184 (PDF)"
 },
 {
  "code": "diabete_gesta_atcd",
  "ragId": "WHO-MEC-2025-SUMM-diabete_gesta_atcd",
  "groupe": "Diabète",
  "libelle": "Antécédent de diabète gestationnel",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "diabete_ni",
  "ragId": "WHO-MEC-2025-SUMM-diabete_ni",
  "groupe": "Diabète",
  "libelle": "Sans atteinte vasculaire, non insulinodépendant",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "diabete_id",
  "ragId": "WHO-MEC-2025-SUMM-diabete_id",
  "groupe": "Diabète",
  "libelle": "Sans atteinte vasculaire, insulinodépendant",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "diabete_microvasc",
  "ragId": "WHO-MEC-2025-SUMM-diabete_microvasc",
  "groupe": "Diabète",
  "libelle": "Néphropathie, rétinopathie ou neuropathie",
  "cellules": {
   "COC": "3/4a",
   "CIC": "3/4a",
   "POP": "2",
   "DMPA": "3",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "diabete_vasc",
  "ragId": "WHO-MEC-2025-SUMM-diabete_vasc",
  "groupe": "Diabète",
  "libelle": "Autre atteinte vasculaire ou diabète depuis plus de 20 ans",
  "cellules": {
   "COC": "3/4a",
   "CIC": "3/4a",
   "POP": "2",
   "DMPA": "3",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "goitre",
  "ragId": "WHO-MEC-2025-SUMM-goitre",
  "groupe": "Thyroïde",
  "libelle": "Goitre simple",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "hyperthyroidie",
  "ragId": "WHO-MEC-2025-SUMM-hyperthyroidie",
  "groupe": "Thyroïde",
  "libelle": "Hyperthyroïdie",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "hypothyroidie",
  "ragId": "WHO-MEC-2025-SUMM-hypothyroidie",
  "groupe": "Thyroïde",
  "libelle": "Hypothyroïdie",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "lithiase_cholecystectomie",
  "ragId": "WHO-MEC-2025-SUMM-lithiase_cholecystectomie",
  "groupe": "Vésicule biliaire",
  "libelle": "Symptomatique, traitée par cholécystectomie",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "lithiase_medicale",
  "ragId": "WHO-MEC-2025-SUMM-lithiase_medicale",
  "groupe": "Vésicule biliaire",
  "libelle": "Symptomatique, traitement médical",
  "cellules": {
   "COC": "3",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "lithiase_actuelle",
  "ragId": "WHO-MEC-2025-SUMM-lithiase_actuelle",
  "groupe": "Vésicule biliaire",
  "libelle": "Symptomatique, actuelle",
  "cellules": {
   "COC": "3",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "lithiase_asympto",
  "ragId": "WHO-MEC-2025-SUMM-lithiase_asympto",
  "groupe": "Vésicule biliaire",
  "libelle": "Asymptomatique",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 185 (PDF)"
 },
 {
  "code": "cholestase_grossesse",
  "ragId": "WHO-MEC-2025-SUMM-cholestase_grossesse",
  "groupe": "Cholestase",
  "libelle": "Antécédent de cholestase gravidique",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "cholestase_coc",
  "ragId": "WHO-MEC-2025-SUMM-cholestase_coc",
  "groupe": "Cholestase",
  "libelle": "Antécédent de cholestase sous COC",
  "cellules": {
   "COC": "3",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "hepatite_aigue",
  "ragId": "WHO-MEC-2025-SUMM-hepatite_aigue",
  "groupe": "Hépatite virale",
  "libelle": "Aiguë ou poussée",
  "cellules": {
   "COC": {
    "I": "3/4a",
    "C": "2"
   },
   "CIC": {
    "I": "3",
    "C": "2"
   },
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "hepatite_porteur",
  "ragId": "WHO-MEC-2025-SUMM-hepatite_porteur",
  "groupe": "Hépatite virale",
  "libelle": "Portage",
  "cellules": {
   "COC": {
    "I": "1",
    "C": "1"
   },
   "CIC": {
    "I": "1",
    "C": "1"
   },
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "hepatite_chronique",
  "ragId": "WHO-MEC-2025-SUMM-hepatite_chronique",
  "groupe": "Hépatite virale",
  "libelle": "Chronique",
  "cellules": {
   "COC": {
    "I": "1",
    "C": "1"
   },
   "CIC": {
    "I": "1",
    "C": "1"
   },
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "cirrhose",
  "ragId": "WHO-MEC-2025-SUMM-cirrhose",
  "groupe": "Cirrhose",
  "libelle": "Compensée",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "cirrhose_decomp",
  "ragId": "WHO-MEC-2025-SUMM-cirrhose_decomp",
  "groupe": "Cirrhose",
  "libelle": "Décompensée",
  "cellules": {
   "COC": "4",
   "CIC": "3",
   "POP": "3",
   "DMPA": "3",
   "IMP": "3",
   "CU": "1",
   "LNG": "3"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "hnf",
  "ragId": "WHO-MEC-2025-SUMM-hnf",
  "groupe": "Tumeur hépatique",
  "libelle": "Hyperplasie nodulaire focale",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "2",
   "DMPA": "2",
   "IMP": "2",
   "CU": "1",
   "LNG": "2"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "adenome_hepatique",
  "ragId": "WHO-MEC-2025-SUMM-adenome_hepatique",
  "groupe": "Tumeur hépatique",
  "libelle": "Adénome hépatocellulaire",
  "cellules": {
   "COC": "4",
   "CIC": "3",
   "POP": "3",
   "DMPA": "3",
   "IMP": "3",
   "CU": "1",
   "LNG": "3"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "hepatocarcinome",
  "ragId": "WHO-MEC-2025-SUMM-hepatocarcinome",
  "groupe": "Tumeur hépatique",
  "libelle": "Maligne (hépatocarcinome)",
  "cellules": {
   "COC": "4",
   "CIC": "3/4",
   "POP": "3",
   "DMPA": "3",
   "IMP": "3",
   "CU": "1",
   "LNG": "3"
  },
  "page": "p. 186 (PDF)"
 },
 {
  "code": "thalassemie",
  "ragId": "WHO-MEC-2025-SUMM-thalassemie",
  "groupe": "Anémie",
  "libelle": "Thalassémie",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "1"
  },
  "page": "p. 187 (PDF)"
 },
 {
  "code": "drepanocytose",
  "ragId": "WHO-MEC-2025-SUMM-drepanocytose",
  "groupe": "Anémie",
  "libelle": "Drépanocytose",
  "cellules": {
   "COC": "2",
   "CIC": "2",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "1"
  },
  "page": "p. 187 (PDF)"
 },
 {
  "code": "anemie_ferriprive",
  "ragId": "WHO-MEC-2025-SUMM-anemie_ferriprive",
  "groupe": "Anémie",
  "libelle": "Anémie ferriprive",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "2",
   "LNG": "1"
  },
  "page": "p. 187 (PDF)"
 },
 {
  "code": "anticonvulsivants",
  "ragId": "WHO-MEC-2025-SUMM-anticonvulsivants",
  "groupe": "Interactions",
  "libelle": "Anticonvulsivants inducteurs (phénytoïne, carbamazépine, barbituriques, primidone, topiramate, oxcarbazépine)",
  "cellules": {
   "COC": "3†",
   "CIC": "2",
   "POP": "3a",
   "DMPA": "DMPA=1;NET-EN=2a",
   "IMP": "2a",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 },
 {
  "code": "lamotrigine",
  "ragId": "WHO-MEC-2025-SUMM-lamotrigine",
  "groupe": "Interactions",
  "libelle": "Lamotrigine",
  "cellules": {
   "COC": "3a",
   "CIC": "3",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 },
 {
  "code": "antibiotiques",
  "ragId": "WHO-MEC-2025-SUMM-antibiotiques",
  "groupe": "Interactions",
  "libelle": "Antibiotiques à large spectre",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 },
 {
  "code": "antifongiques",
  "ragId": "WHO-MEC-2025-SUMM-antifongiques",
  "groupe": "Interactions",
  "libelle": "Antifongiques",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 },
 {
  "code": "antiparasitaires",
  "ragId": "WHO-MEC-2025-SUMM-antiparasitaires",
  "groupe": "Interactions",
  "libelle": "Antiparasitaires",
  "cellules": {
   "COC": "1",
   "CIC": "1",
   "POP": "1",
   "DMPA": "1",
   "IMP": "1",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 },
 {
  "code": "rifampicine",
  "ragId": "WHO-MEC-2025-SUMM-rifampicine",
  "groupe": "Interactions",
  "libelle": "Rifampicine ou rifabutine",
  "cellules": {
   "COC": "3",
   "CIC": "2a",
   "POP": "3a",
   "DMPA": "DMPA=1;NET-EN=2a",
   "IMP": "2a",
   "CU": "1",
   "LNG": "1"
  },
  "page": "p. 189 (PDF)"
 }
];
