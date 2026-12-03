/**
 * Calendrier de la grossesse, aligné le 03/12/2026 sur les extraits du RAG : HAS 2016 (suivi de grossesse, encadrés 4 à
 * 10), NICE NG201 (soins prénatals), NICE NG207 (terme dépassé), CNGOF 2024 (mort fœtale). Chaque ligne cite son extrait ;
 * une ligne sans extrait porte « non sourcé ». Les identifiants de `ragIds` sont vérifiés par les tests.
 */

import { JOURS_DPA, ajouterJours, joursEntre } from "@/lib/workflow/terme";

export type CalEventType = "consult" | "echo" | "alerte";

export type CalPlanningItem = {
  sa: [number, number];
  trim: 1 | 2 | 3;
  type: CalEventType;
  icon: string;
  titre: string;
  examens: string[];
  vaccins: string[];
  note: string;
  /** Extraits du RAG qui fondent les lignes de l'étape. */
  ragIds: string[];
};

export const CAL_PLANNING: CalPlanningItem[] = [
  {
    sa: [6, 10],
    trim: 1,
    type: "consult",
    icon: "🩺",
    titre: "1ère consultation prénatale — avant 10 SA",
    examens: [
      "Groupe sanguin ABO, phénotypes rhésus complet et Kell",
      "Recherche d'agglutinines irrégulières (RAI)",
      "Toxoplasmose et rubéole",
      "Syphilis",
      "Antigène HBs",
      "Glycosurie et protéinurie",
      "Sérologie VIH 1 et 2 (à proposer)",
      "Éventuellement : ECBU, hémogramme si facteurs de risque d'anémie, frottis s'il date de plus de 2 à 3 ans",
      "Facteurs de risque de diabète gestationnel à évaluer",
    ],
    vaccins: [],
    note: "Première consultation avant 10 SA (HAS 2016, R4). Examens : HAS 2016, encadré 4 ; diabète gestationnel : NICE NG201, 1.2.21.",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-R4", "HAS-SUIVI-GROSSESSE-2016-E4-1", "HAS-SUIVI-GROSSESSE-2016-E4-2", "HAS-SUIVI-GROSSESSE-2016-E4-3", "NICE-NG201-2021-1.2.21"],
  },
  {
    sa: [11, 13],
    trim: 1,
    type: "echo",
    icon: "🔬",
    titre: "Échographie T1 — 11 SA à 13 SA + 6 j",
    examens: [
      "Échographie du 1er trimestre (datation, clarté nucale)",
      "Dépistage combiné de la trisomie 21 si la patiente le souhaite",
    ],
    vaccins: [],
    note: "Échographie à proposer systématiquement entre 11 et 13 SA + 6 j (HAS 2016, encadré 4).",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E4-2"],
  },
  {
    sa: [15, 18],
    trim: 2,
    type: "consult",
    icon: "🩺",
    titre: "Consultation du 4e mois",
    examens: [
      "Glycosurie et protéinurie",
      "Toxoplasmose si négative auparavant",
      "Rubéole si négative auparavant (jusqu'à 18 SA)",
      "Bandelette urinaire (infection urinaire asymptomatique)",
    ],
    vaccins: [],
    note: "HAS 2016, encadrés 6 et 8.",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E6-1", "HAS-SUIVI-GROSSESSE-2016-E8-09"],
  },
  {
    sa: [20, 25],
    trim: 2,
    type: "echo",
    icon: "🔬",
    titre: "Échographie T2 — 20 à 25 SA",
    examens: [
      "Morphologie fœtale",
      "Biométries (BIP, PC, PA, LF)",
      "Localisation placentaire",
    ],
    vaccins: [],
    note: "2e échographie à proposer systématiquement entre 20 et 25 SA (HAS 2016, encadré 8).",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E8-06"],
  },
  {
    sa: [24, 28],
    trim: 2,
    type: "consult",
    icon: "🩺",
    titre: "Consultation du 6e mois — 24 à 28 SA",
    examens: [
      "Hémogramme",
      "RAI si rhésus D négatif (et si rhésus D positif avec passé transfusionnel)",
      "Glycosurie et protéinurie",
      "Toxoplasmose si négative",
      "HGPO entre 24+0 et 28+0 SA si facteur de risque de diabète gestationnel",
      "Anti-D à 28 SA : femme rhésus D négatif non immunisée",
    ],
    vaccins: ["Vaccin contre la grippe en période épidémique"],
    note: "HAS 2016, encadré 8 ; HGPO : NICE NG201, 1.2.22 ; anti-D à 28 SA : NICE NG201, 1.2.16 ; grippe : CNGOF 2024, R2.2.5.",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E8-05", "HAS-SUIVI-GROSSESSE-2016-E8-03", "HAS-SUIVI-GROSSESSE-2016-E8-01", "HAS-SUIVI-GROSSESSE-2016-E8-04", "NICE-NG201-2021-1.2.22", "NICE-NG201-2021-1.2.16", "CNGOF-MORT-FOETALE-2024-R2.2.5"],
  },
  {
    sa: [29, 32],
    trim: 3,
    type: "consult",
    icon: "🩺",
    titre: "Consultation du 7e mois",
    examens: [
      "Glycosurie et protéinurie",
      "Toxoplasmose si négative",
      "Bandelette urinaire (infection urinaire asymptomatique)",
    ],
    vaccins: [],
    note: "HAS 2016, encadré 8.",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E8-01", "HAS-SUIVI-GROSSESSE-2016-E8-04", "HAS-SUIVI-GROSSESSE-2016-E8-09"],
  },
  {
    sa: [30, 35],
    trim: 3,
    type: "echo",
    icon: "🔬",
    titre: "Échographie T3 — 30 à 35 SA",
    examens: [
      "Biométries fœtales (croissance)",
      "Quantité de liquide amniotique",
      "Présentation et localisation placentaire",
    ],
    vaccins: [],
    note: "3e échographie à proposer systématiquement entre 30 et 35 SA (HAS 2016, encadré 8). Le score de Manning n'est pas un examen de routine : même devant une diminution des mouvements fœtaux, il n'est pas nécessaire (CNGOF 2024, P3.2.2).",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E8-07", "CNGOF-MORT-FOETALE-2024-P3.2.2"],
  },
  {
    sa: [33, 37],
    trim: 3,
    type: "consult",
    icon: "🩺",
    titre: "Consultation du 8e mois",
    examens: [
      "2e détermination du groupe sanguin (si non faite)",
      "RAI si rhésus D négatif, sauf injection anti-D faite à 28 SA",
      "Prélèvement vaginal : streptocoque B (35 à 38 SA)",
      "Glycosurie et protéinurie",
      "Toxoplasmose si négative",
    ],
    vaccins: [],
    note: "HAS 2016, encadré 8. À partir de 38 SA, parler du terme dépassé et des options (NICE NG201, 1.3.17).",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E8-02", "HAS-SUIVI-GROSSESSE-2016-E8-03", "HAS-SUIVI-GROSSESSE-2016-E8-08", "HAS-SUIVI-GROSSESSE-2016-E8-01", "HAS-SUIVI-GROSSESSE-2016-E8-04", "NICE-NG201-2021-1.3.17"],
  },
  {
    sa: [38, 40],
    trim: 3,
    type: "consult",
    icon: "🩺",
    titre: "Consultation du 9e mois",
    examens: [
      "Glycosurie et protéinurie",
      "Toxoplasmose si négative",
      "Éventuellement : ECBU si antécédents ou diabète",
    ],
    vaccins: [],
    note: "HAS 2016, encadré 10. Discuter du terme dépassé et de ses options (NICE NG201, 1.3.17).",
    ragIds: ["HAS-SUIVI-GROSSESSE-2016-E10-1", "HAS-SUIVI-GROSSESSE-2016-E10-2", "NICE-NG201-2021-1.3.17"],
  },
  {
    sa: [41, 41],
    trim: 3,
    type: "alerte",
    icon: "⚠️",
    titre: "41 SA — terme dépassé",
    examens: [
      "Informer : au-delà de 41+0 SA, certains risques augmentent (césarienne, admission en néonatologie, mort fœtale et néonatale)",
      "Discuter un déclenchement à partir de 41+0 SA",
    ],
    vaccins: [],
    note: "Le travail débute habituellement avant 42+0 SA (NICE NG207, 1.2.2) ; risques au-delà de 41+0 SA (1.2.3) ; le déclenchement à partir de 41+0 SA peut les réduire (1.2.4).",
    ragIds: ["NICE-NG207-2021-1.2.2", "NICE-NG207-2021-1.2.3", "NICE-NG207-2021-1.2.4"],
  },
];

export type CalEventStatus = "past" | "current" | "future";

export type CalTimelineEvent = CalPlanningItem & {
  saCible: number;
  dateEvt: Date;
  dateLimite: Date;
  status: CalEventStatus;
};

export type ObstCalendarSummary = {
  ddr: Date;
  dpa: Date;
  saCurrent: number;
  trimLabel: string;
  daysUntilDpa: number;
};

const TRIM_NAMES: Record<1 | 2 | 3, string> = {
  1: "1er Trimestre — S1 à S14",
  2: "2ème Trimestre — S15 à S28",
  3: "3ème Trimestre — S29 à S41",
};

export function parseTermeSa(terme?: string): number | null {
  if (!terme) return null;
  const m = terme.match(/(\d+)\s*SA/i);
  return m ? parseInt(m[1]!, 10) : null;
}

export function calcDdrFromSa(sa: number, ref = new Date()): string {
  const today = new Date(ref);
  today.setHours(0, 0, 0, 0);
  const ddr = new Date(today.getTime() - sa * 7 * 86400000);
  return ddr.toISOString().split("T")[0] ?? "";
}

export function buildObstCalendar(ddrIso: string): {
  summary: ObstCalendarSummary | null;
  events: CalTimelineEvent[];
} {
  if (!ddrIso) return { summary: null, events: [] };

  const origine = ddrIso.slice(0, 10);
  const ddr = new Date(origine + "T00:00:00");
  if (Number.isNaN(ddr.getTime())) return { summary: null, events: [] };

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const aujourdhui = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;

  // Même convention et même calcul en jours entiers que le terme du dossier (`workflow/terme.ts`) : pas de décalage
  // d'un jour au changement d'heure.
  const dpaIso = ajouterJours(origine, JOURS_DPA);
  const dpa = new Date(dpaIso + "T00:00:00");
  const saCurrent = Math.floor(joursEntre(origine, aujourdhui) / 7);
  const daysUntilDpa = joursEntre(aujourdhui, dpaIso);

  const trimLabel =
    saCurrent <= 14
      ? "1er Trimestre"
      : saCurrent <= 28
        ? "2ème Trimestre"
        : "3ème Trimestre";

  const summary: ObstCalendarSummary = {
    ddr,
    dpa,
    saCurrent: Math.max(0, saCurrent),
    trimLabel,
    daysUntilDpa,
  };

  const events: CalTimelineEvent[] = CAL_PLANNING.map((item) => {
    const saCible = item.sa[0];
    const dateEvt = new Date(ajouterJours(origine, saCible * 7) + "T00:00:00");
    const dateLimite = new Date(ajouterJours(origine, item.sa[1] * 7) + "T00:00:00");
    const isPast = dateEvt < today && saCurrent > item.sa[1];
    const isCurrent = saCurrent >= item.sa[0] && saCurrent <= item.sa[1];
    const status: CalEventStatus = isPast ? "past" : isCurrent ? "current" : "future";

    return { ...item, saCible, dateEvt, dateLimite, status };
  });

  return { summary, events };
}

export function trimSeparatorLabel(trim: 1 | 2 | 3): string {
  return TRIM_NAMES[trim];
}

export function formatCalDate(d: Date): string {
  return d.toLocaleDateString("fr-FR", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

export const CAL_TYPE_LABELS: Record<CalEventType, string> = {
  consult: "Consultation",
  echo: "Échographie",
  alerte: "Alerte",
};
