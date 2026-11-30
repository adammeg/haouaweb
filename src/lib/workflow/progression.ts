/**
 * Progression de l'épisode en cours et prochaine action suggérée, pour l'en-tête du dossier (phase 4, incrément 4).
 * Aucun seuil clinique nouveau : terme en SA (convention de l'application, DPA à 40 SA), étapes du cycle PMA telles
 * qu'enregistrées, épisode gynécologique et sa date d'ouverture. La prochaine action est la première boucle ouverte de
 * la patiente, dans l'ordre de l'écran « À traiter » (urgence, puis retard).
 */
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { bouclesPatiente, type Boucle } from "./a-traiter";
import { termeA, JOURS_DPA } from "./terme";
import { cycleOuvert, TECHNIQUES_PMA } from "./pma-cycle";
import { bhcgApresTransfert } from "./pma-transfert";
import { episodeOuvert, motifCourant, motifGyn } from "./gyn-episodes";

export type EtapeProgression = { libelle: string; faite: boolean };
export type Progression = {
  type: "obstetrique" | "pma" | "gynecologie";
  titre: string;
  detail?: string;
  /** Avancement de 0 à 1 (terme rapporté à la DPA, ou étapes faites du cycle). */
  ratio?: number;
  etapes?: EtapeProgression[];
};

const fr = (iso: string) => {
  const t = new Date(`${iso.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? iso : t.toLocaleDateString("fr-FR");
};

/** « Déclenchement » → « déclenchement » ; « β-hCG » reste tel quel. */
const initialeMinuscule = (s: string) => (/^[A-ZÉ][a-zé]/.test(s) ? s[0]!.toLowerCase() + s.slice(1) : s);

export function progressionEpisode(d: PatientSnapshot, aujourdhui = new Date().toISOString().slice(0, 10)): Progression | null {
  const t = d.o_terme_obst;
  if (t?.dateOrigineSA && !d.o_episode_cloture) {
    const terme = termeA(t.dateOrigineSA, aujourdhui);
    if (terme) {
      return {
        type: "obstetrique",
        titre: `Grossesse : ${terme.libelle}`,
        detail: `DPA ${fr(t.dpa)}`,
        ratio: Math.min(1, terme.jours / JOURS_DPA),
      };
    }
  }
  const c = cycleOuvert(d);
  if (c && d.sexe !== "M") {
    const bhcg = bhcgApresTransfert(d, c.transfert);
    const etapes: EtapeProgression[] = [
      { libelle: "Consentements", faite: !!c.consentementsSignesLe },
      { libelle: "Stimulation", faite: !!c.jours?.length },
      { libelle: "Déclenchement", faite: !!c.declenchement },
      { libelle: "Ponction", faite: !!c.ponction },
      { libelle: "Laboratoire", faite: !!c.fecondation || !!c.embryons?.length },
      { libelle: "Transfert", faite: !!c.transfert },
      { libelle: "β-hCG", faite: bhcg.length > 0 },
    ];
    const faites = etapes.filter((e) => e.faite).length;
    // Étape suivante : celle qui suit la dernière étape faite (des étapes antérieures peuvent ne pas avoir été saisies).
    const derniere = etapes.map((e) => e.faite).lastIndexOf(true);
    const enCours = etapes[derniere + 1];
    const technique = TECHNIQUES_PMA.find((x) => x.value === c.technique)?.label;
    return {
      type: "pma",
      titre: `Cycle PMA${technique ? ` (${technique})` : ""} ouvert le ${fr(c.ouvertLe)}`,
      detail: enCours ? `Étape suivante : ${initialeMinuscule(enCours.libelle)}${c.jours?.length && !c.declenchement ? ` (J${c.jours.length} de stimulation)` : ""}` : "Toutes les étapes sont saisies : clôturer le cycle avec son issue",
      ratio: faites / etapes.length,
      etapes,
    };
  }
  const code = motifCourant(d);
  const g = code ? episodeOuvert(d, code) : undefined;
  if (g) {
    return { type: "gynecologie", titre: `${motifGyn(g.motif)?.libelle ?? g.motif}`, detail: `Épisode ouvert le ${fr(g.ouvertLe)}` };
  }
  return null;
}

const RANG = { haute: 0, moyenne: 1, basse: 2 } as const;

/** Première boucle ouverte de la patiente (même ordre que « À traiter »), ou null. */
export function prochaineAction(d: PatientSnapshot, historique: ConsultationEntry[] = [], aujourdhui = new Date().toISOString().slice(0, 10)): Boucle | null {
  const b = bouclesPatiente(d, historique, aujourdhui).sort((x, y) => RANG[x.urgence] - RANG[y.urgence] || y.retardJours - x.retardJours);
  return b[0] ?? null;
}
