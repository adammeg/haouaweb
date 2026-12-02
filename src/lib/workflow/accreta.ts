/**
 * Module placenta accreta (§ 6.8). Déclenchement et conduites sourcés NICE NG192 (2025) et ISUOG 3e trimestre (2024),
 * vérifiés contre le RAG par `tests/workflow-accreta.test.mjs`. Aucun score : aucun score accreta validé n'est dans le
 * RAG (« pas de source, pas d'affichage » ; Rac 2015 et Tovbin 2016 en attente des PDF).
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";

export type ConduiteAccreta = { id: string; texte: string; ragId: string; source: string };

export const CONDUITES_ACCRETA: ConduiteAccreta[] = [
  { id: "echo_ciblee", texte: "Écho de gris avec Doppler couleur ciblée sur l'accreta, vers 28 SA et au plus tard à 29 SA, par un senior expert", ragId: "NICE-NG192-2025-1.2.7", source: "NICE NG192, 1.2.7" },
  { id: "potentiel", texte: "Praevia et cicatrice utérine : accreta potentiel quel que soit le résultat de l'écho ; prise en charge dans un centre expérimenté", ragId: "ISUOG-T3-2024-R07", source: "ISUOG 2024, point de bonne pratique" },
  { id: "centre", texte: "Accreta suspecté : adresser à un centre expert du placenta accreta", ragId: "NICE-NG192-2025-1.2.8", source: "NICE NG192, 1.2.8" },
  { id: "irm", texte: "IRM à envisager en complément de l'écho (placenta postérieur, écho non concluante, forme sévère)", ragId: "NICE-NG192-2025-1.2.9", source: "NICE NG192, 1.2.9 ; ISUOG 2024" },
  { id: "senior", texte: "Discussion des modalités de naissance par un obstétricien senior (terme, hystérectomie possible, transfusion)", ragId: "NICE-NG192-2025-1.2.10", source: "NICE NG192, 1.2.10" },
];

/** Fenêtre de l'écho ciblée (NICE NG192 1.2.7 : « around 28 weeks, but no later than 29 weeks »). */
export const FENETRE_ECHO_CIBLEE = { debutSa: 28, finSa: 29 } as const;

const BAS = /praevia|pr[ée]via|bas[- ]ins[ée]r|recouvr/i;

export type EvalAccreta = {
  declenche: boolean;
  raisonPlacenta: string | null;
  raisonCicatrice: string | null;
  echoCiblee: { etat: "faite" | "a_faire" | "en_retard" | "a_venir"; date?: string; conclusion?: string };
  irm?: { date: string; conclusion?: string };
  suspecte: boolean;
};

/** Placenta bas : Morpho T2, écho ciblée ou mention « praevia / bas inséré » dans la localisation d'une écho datée. */
function placentaBas(d: PatientSnapshot, examens: ExamEntry[]): string | null {
  if (d.t2_placenta_loc === "praevia" || d.t2_placenta_loc === "bas") return `Morpho T2 : ${d.t2_placenta_loc === "praevia" ? "praevia" : "bas inséré"}`;
  for (const e of [...examens].sort((a, b) => (a.date < b.date ? 1 : -1))) {
    const v = e.values ?? {};
    if (v.placenta_pas && v.placenta_pas !== "normal") return `Écho du ${e.date} : ${v.placenta_pas.replace("_", " ")}`;
    if (v.placenta && BAS.test(v.placenta)) return `Écho du ${e.date} : ${v.placenta}`;
  }
  return null;
}

function cicatrice(d: PatientSnapshot): string | null {
  const ncs = Number(d.o_ncs ?? 0);
  if (Number.isFinite(ncs) && ncs > 0) return `${ncs} césarienne${ncs > 1 ? "s" : ""}`;
  const c = d.o_cicatrice_uterine;
  if (c && c !== "aucune") return c === "cesarienne" ? "césarienne" : c === "myomectomie" ? "myomectomie" : "chirurgie utérine";
  return null;
}

export function evaluerAccreta(d: PatientSnapshot, saActuel: number | null, examens: ExamEntry[] = d.examens ?? []): EvalAccreta {
  const raisonPlacenta = placentaBas(d, examens);
  const raisonCicatrice = cicatrice(d);
  const ciblees = examens.filter((e) => e.panel === "echo_pas").sort((a, b) => (a.date < b.date ? 1 : -1));
  const irms = examens.filter((e) => e.panel === "irm_pas").sort((a, b) => (a.date < b.date ? 1 : -1));
  const derniere = ciblees[0];
  const F = FENETRE_ECHO_CIBLEE;
  const echoCiblee: EvalAccreta["echoCiblee"] = derniere
    ? { etat: "faite", date: derniere.date, conclusion: derniere.values?.pas_conclusion }
    : saActuel == null || saActuel < F.debutSa ? { etat: "a_venir" } : saActuel > F.finSa ? { etat: "en_retard" } : { etat: "a_faire" };
  const irm = irms[0] ? { date: irms[0].date, conclusion: irms[0].values?.irm_conclusion } : undefined;
  return {
    declenche: !!(raisonPlacenta && raisonCicatrice),
    raisonPlacenta,
    raisonCicatrice,
    echoCiblee,
    irm,
    suspecte: echoCiblee.conclusion === "suspecte" || irm?.conclusion === "suspecte",
  };
}
