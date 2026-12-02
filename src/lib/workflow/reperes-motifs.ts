/**
 * Repères sourcés par motif gynécologique (phase 2, incrément 6) : endométriose, prolapsus et incontinence, sein,
 * infections, suspicion de cancer. Chaque repère résume un énoncé du RAG ; `force` recopie la force publiée telle quelle
 * (« Non gradé dans la source » quand le RAG n'en porte pas). Vérifiés par tests/workflow-reperes-motifs.test.mjs.
 * Absents du RAG et donc non affichés : BI-RADS (ACR), #Enzian (reporté), stades POP-Q (Bump 1996), test à la toux.
 */
import type { PatientSnapshot } from "@/types/domain";

export const NON_GRADE = "Non gradé dans la source";

export type RepereMotif = { ragId: string; theme: string; texte: string; force: string; contexte?: string };
export type ReperesMotif = { titre: string; reperes: RepereMotif[]; absent?: string };

const NG_DECL = "Recommandation NICE - verbe « énoncé déclaratif (should/must) » (force non qualifiée par la convention offer/consider)";

export function reperesMotif(code: string | undefined, d: PatientSnapshot, age: number | null): ReperesMotif | null {
  switch (code) {
    case "douleur_endometriose":
      return {
        titre: "Endométriose (ESHRE 2022, HAS-CNGOF 2025)",
        absent: "Classification #Enzian : non encore dans le RAG (reportée).",
        reperes: [
          {
            ragId: "ESHRE-ENDO-2022-T1.1",
            theme: "Évoquer le diagnostic",
            texte: "Penser à l'endométriose devant : dysménorrhée, dyspareunie profonde, dysurie, dyschésie, rectorragies ou hématurie douloureuses, douleur scapulaire, signes thoraciques cataméniaux, cicatrice douloureuse cyclique, fatigue, infertilité",
            force: "GPP (good practice point, sans gradation)",
            contexte: d.g_dysmen && d.g_dysmen !== "Absente" ? `Dysménorrhée notée : ${d.g_dysmen}` : undefined,
          },
          { ragId: "ESHRE-ENDO-2022-T2.2", theme: "Évoquer le diagnostic", texte: "Poursuivre les explorations, dont l'imagerie, même si l'examen clinique est normal", force: "forte" },
          { ragId: "ESHRE-ENDO-2022-T3.1", theme: "Examens", texte: "Pas de biomarqueur (tissu, sang, sang menstruel, liquide utérin) pour poser le diagnostic", force: "forte" },
          { ragId: "HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S001", theme: "Imagerie", texte: "Échographie endovaginale en première intention pour les lésions annexielles ou profondes", force: "Grade A" },
          { ragId: "HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S002", theme: "Imagerie", texte: "Une échographie endovaginale normale n'exclut pas une endométriose superficielle", force: "Grade B" },
          { ragId: "HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S003", theme: "Imagerie", texte: "IRM pelvienne en seconde intention si échographie négative ou douteuse après échec du traitement médical", force: "Grade A" },
          { ragId: "HAS-CNGOF-ENDOMETRIOSE-IMAGERIE-2025-S004", theme: "Imagerie", texte: "IRM pelvienne dans le bilan préopératoire (cartographie, planification, risque de complications)", force: "Grade B" },
          { ragId: "ESHRE-ENDO-2022-T3.3", theme: "Chirurgie", texte: "Cœlioscopie diagnostique et thérapeutique à discuter si imagerie négative ou échec ou inadéquation du traitement empirique", force: "GPP (good practice point, sans gradation)" },
        ],
      };
    case "prolapsus_incontinence":
      return {
        titre: "Prolapsus et incontinence urinaire (NICE NG123)",
        absent: "Définition des points et stades POP-Q (Bump 1996), PFDI-20 et test à la toux : non disponibles dans le RAG.",
        reperes: [
          { ragId: "NICE-NG123-2019-1.3.5", theme: "Incontinence : bilan", texte: "Bandelette urinaire chez toute femme consultant pour incontinence (sang, glucose, protéines, leucocytes, nitrites)", force: "Recommandation NICE - verbe « undertake » (force non qualifiée par la convention offer/consider)" },
          { ragId: "NICE-NG123-2019-1.3.10", theme: "Incontinence : bilan", texte: "Mesurer le résidu post-mictionnel (échographie vésicale ou sondage) en cas de symptômes de dysurie ou d'infections urinaires récidivantes", force: "Recommandation NICE - verbe « measure » (force non qualifiée par la convention offer/consider)" },
          { ragId: "NICE-NG123-2019-1.3.19", theme: "Incontinence : bilan", texte: "Pas d'imagerie de routine ; échographie seulement pour le résidu", force: "Négative - formulation NICE « do not use »" },
          { ragId: "NICE-NG123-2019-1.4.4", theme: "Incontinence : traitement", texte: "Rééducation périnéale supervisée d'au moins 3 mois en première ligne de l'incontinence d'effort ou mixte", force: "Forte - formulation NICE « offer » (preuve claire et solide de bénéfice)" },
          { ragId: "NICE-NG123-2019-1.3.20", theme: "Incontinence : orientation", texte: "Avis spécialisé à envisager : douleur vésicale ou urétrale persistante, globe après miction, masse pelvienne bénigne, incontinence fécale associée, maladie neurologique, dysurie, fistule, antécédent de chirurgie de l'incontinence, de chirurgie ou de radiothérapie pelvienne pour cancer", force: NG_DECL },
          { ragId: "NICE-NG123-2019-1.6.3", theme: "Prolapsus : examen", texte: "Examen spécialisé : degré de prolapsus de chaque compartiment selon le système POP-Q, tonicité du périnée, trophicité vaginale, élimination d'une masse pelvienne", force: NG_DECL },
          { ragId: "NICE-NG123-2019-1.6.5", theme: "Prolapsus : examen", texte: "Pas d'imagerie de routine si le prolapsus est vu à l'examen", force: "Négative - formulation NICE « do not »" },
          { ragId: "NICE-NG123-2019-1.7.5", theme: "Prolapsus : traitement", texte: "Rééducation périnéale supervisée d'au moins 16 semaines en première option pour un prolapsus symptomatique de stade POP-Q 1 ou 2", force: "Conditionnelle - formulation NICE « consider » (bénéfice moins certain)" },
          { ragId: "NICE-NG123-2019-1.7.6", theme: "Prolapsus : traitement", texte: "Pessaire pour un prolapsus symptomatique, seul ou avec la rééducation", force: "Conditionnelle - formulation NICE « consider » (bénéfice moins certain)" },
        ],
      };
    case "sein": {
      const tranche = age == null ? null : age < 30 ? "V2" : age < 40 ? "V3" : "V4";
      return {
        titre: "Sein : imagerie d'une mastodynie (ACR Appropriateness Criteria)",
        absent: "Classification BI-RADS (ACR) : non disponible dans le RAG ; aucune catégorie ni conduite BI-RADS n'est proposée.",
        reperes: [
          {
            ragId: "ACR-AC-BREAST-PAIN-V1-03",
            theme: "Douleur non significative",
            texte: "Douleur mammaire diffuse, non focale ou cyclique, sans autre signe suspect : imagerie habituellement non indiquée, quel que soit l'âge (mammographie, échographie, IRM)",
            force: "Usually not appropriate (cotation 1, médiane 1 ; échelle ACR 1-9)",
          },
          {
            ragId: "ACR-AC-BREAST-PAIN-V2-07",
            theme: "Douleur focale non cyclique",
            texte: "Avant 30 ans : échographie mammaire",
            force: "Usually appropriate (cotation 7, médiane 7 ; échelle ACR 1-9)",
            contexte: tranche === "V2" ? `${age} ans : tranche concernée` : undefined,
          },
          {
            ragId: "ACR-AC-BREAST-PAIN-V3-15",
            theme: "Douleur focale non cyclique",
            texte: "De 30 à 39 ans : mammographie diagnostique ou tomosynthèse (cotation 9), échographie (cotation 7)",
            force: "Usually appropriate (cotation 9, médiane 9 ; échelle ACR 1-9)",
            contexte: tranche === "V3" ? `${age} ans : tranche concernée` : undefined,
          },
          {
            ragId: "ACR-AC-BREAST-PAIN-V4-21",
            theme: "Douleur focale non cyclique",
            texte: "À partir de 40 ans : mammographie diagnostique ou tomosynthèse (cotation 9), échographie (cotation 7)",
            force: "Usually appropriate (cotation 9, médiane 9 ; échelle ACR 1-9)",
            contexte: tranche === "V4" ? `${age} ans : tranche concernée` : undefined,
          },
        ],
      };
    }
    case "infections":
      return {
        titre: "Infections génitales et IST (CDC 2021, CNGOF-SPILF 2018)",
        reperes: [
          { ragId: "CDC-STI-2021-K142", theme: "Chlamydia", texte: "Abstinence 7 jours après une dose unique ou jusqu'à la fin d'un traitement de 7 jours, et jusqu'au traitement de tous les partenaires ; dépister VIH, gonocoque et syphilis", force: NON_GRADE },
          { ragId: "CDC-STI-2021-K144", theme: "Chlamydia", texte: "Partenaires des 60 jours précédant les symptômes ou le diagnostic : évaluation, dépistage et traitement présomptif ; le dernier partenaire même au-delà de 60 jours", force: NON_GRADE },
          { ragId: "CDC-STI-2021-K143", theme: "Chlamydia", texte: "Pas de test de contrôle de guérison hors grossesse, sauf doute sur l'observance, symptômes persistants ou réinfection suspectée ; pas de TAAN moins de 4 semaines après le traitement", force: NON_GRADE },
          { ragId: "CNGOF-SPILF-IGH-2018-S031", theme: "Infection génitale haute", texte: "Le ou les partenaires reçoivent une antibiothérapie adaptée à l'IST identifiée", force: "Grade B (CNGOF, gradation HAS)" },
          { ragId: "CNGOF-SPILF-IGH-2018-S043", theme: "Infection génitale haute", texte: "Absence de réponse après 72 heures d'antibiothérapie adaptée : imagerie à la recherche d'une complication", force: "Grade B (CNGOF, gradation HAS)" },
          { ragId: "CNGOF-SPILF-IGH-2018-S056", theme: "Infection génitale haute", texte: "Femmes à risque d'IST : dépistage proposé avant ou au moment de la pose d'un DIU", force: "Grade B (CNGOF, gradation HAS)" },
        ],
      };
    case "suspicion_cancer":
      return {
        titre: "Suspicion de cancer : réunion de concertation pluridisciplinaire",
        reperes: [
          { ragId: "RCOG-GTG34-2025-R020", theme: "Masse ovarienne", texte: "Suspicion de malignité (clinique, échographie, marqueurs) : scanner abdomino-pelvien et adressage à une équipe pluridisciplinaire d'oncologie gynécologique", force: "Grade B (RCOG)" },
          { ragId: "ESGO-ESTRO-ESP-EC-2025-R001", theme: "Endomètre", texte: "Bilan d'extension et traitement décidés en concertation pluridisciplinaire (réunion de concertation)", force: "Grade A - preuves solides d'efficacité avec bénéfice clinique substantiel, fortement recommandé" },
          { ragId: "ESGO-SARC-2024-R002", theme: "Sarcome utérin", texte: "Plan de traitement pluridisciplinaire, en réunion de concertation", force: "grade A (A-E)" },
        ],
      };
    default:
      return null;
  }
}
