/**
 * Calendrier de stimulation daté (03/12/2026).
 *
 * Point de départ choisi par le médecin (premier jour des règles ou premier jour d'injection), délais du centre (voir
 * `delais-centre.ts`, décision du médecin du 03/12/2026 en attendant des sources), puis recalcul automatique à partir des
 * faits saisis dans le cycle ouvert : premier jour d'injection, échographies, heure du déclenchement, ponction, transfert.
 *
 * Chaque date porte son statut (réelle, prévue, estimée) et ses origines (saisie, délai du centre, repère ESHRE sourcé).
 * Aucune posologie de produit n'est ajoutée : la seule dose affichée est la fourchette ESHRE du protocole choisi.
 */
import type { CalendrierCyclePma, CyclePma } from "@/types/domain";
import type { DelaisCentrePma } from "./delais-centre";
import {
  DECLENCHEMENT,
  MONITORAGE,
  PROTOCOLES_ESHRE,
  SOUTIEN_LUTEAL,
  SOUTIEN_LUTEAL_DEBUT,
  SOUTIEN_LUTEAL_DUREE,
  type RepereEshre,
} from "./eshre-os-2025";

export type StatutEvenement = "reel" | "prevu" | "estime";
export type TypeEvenement = "regles" | "injection" | "echo" | "declenchement" | "ponction" | "transfert" | "labo" | "soutien";
export type OrigineEvenement =
  | { kind: "saisi" }
  | { kind: "depart" }
  | { kind: "centre"; libelle: string }
  | { kind: "eshre"; ragId: string; texte: string };

/** Type de rendez-vous d'agenda proposé pour l'événement (null : pas de rendez-vous, par exemple une injection à domicile). */
export type RdvPma = "echo" | "chirurgie" | "bilan" | null;

export type EvenementCalendrier = {
  cle: string;
  /** AAAA-MM-JJ */
  date: string;
  /** HH:MM quand l'heure compte (déclenchement, ponction). */
  heure?: string;
  /** Dernier jour d'un traitement quotidien (AAAA-MM-JJ). */
  fin?: string;
  type: TypeEvenement;
  titre: string;
  detail?: string;
  statut: StatutEvenement;
  origines: OrigineEvenement[];
  jourStim?: number;
  jourCycle?: number;
  rdv: RdvPma;
};

export type EntreeCalendrier = {
  protocoleId: string;
  /** Dose ESHRE du protocole (texte déjà sourcé par le moteur). */
  dose?: string;
  freezeAll: boolean;
  forteReponse: boolean;
  depart?: CalendrierCyclePma | null;
  cycle?: CyclePma | null;
  delais: DelaisCentrePma;
};

export type ResumeCalendrier = {
  debutStim?: EvenementCalendrier;
  declenchement?: EvenementCalendrier;
  ponction?: EvenementCalendrier;
  transfert?: EvenementCalendrier;
  bhcg?: EvenementCalendrier;
};

export type CalendrierStimulation = {
  evenements: EvenementCalendrier[];
  resume: ResumeCalendrier;
  /** Étapes sans date (transfert d'embryon congelé, par exemple). */
  aProgrammer: string[];
  avertissements: string[];
  declenchementAgoniste: boolean;
  freezeAll: boolean;
};

// --- Dates (chaînes AAAA-MM-JJ, calcul en UTC pour ignorer les changements d'heure) ---

const RE_DATE = /^\d{4}-\d{2}-\d{2}$/;
export const dateValide = (s?: string | null): s is string => !!s && RE_DATE.test(s) && !Number.isNaN(Date.parse(s + "T00:00:00Z"));

export function ajouterJours(date: string, n: number): string {
  const t = Date.parse(date + "T00:00:00Z") + n * 86_400_000;
  return new Date(t).toISOString().slice(0, 10);
}

export function ecartJours(de: string, a: string): number {
  return Math.round((Date.parse(a + "T00:00:00Z") - Date.parse(de + "T00:00:00Z")) / 86_400_000);
}

/** Ajoute des heures à une date et une heure locales (HH:MM), sans fuseau. */
export function ajouterHeures(date: string, heure: string, h: number): { date: string; heure: string } {
  const [hh, mm] = heure.split(":").map(Number);
  const minutes = hh! * 60 + mm! + h * 60;
  const jours = Math.floor(minutes / 1440);
  const reste = ((minutes % 1440) + 1440) % 1440;
  return { date: ajouterJours(date, jours), heure: `${String(Math.floor(reste / 60)).padStart(2, "0")}:${String(reste % 60).padStart(2, "0")}` };
}

const centre = (libelle: string): OrigineEvenement => ({ kind: "centre", libelle });
const eshre = (r: RepereEshre): OrigineEvenement => ({ kind: "eshre", ragId: r.ragId, texte: r.texte });
const court = (id: string) => id.replace("ESHRE-OS-2025-", "");

const LIBELLE_PROTOCOLE: Record<string, string> = {
  antagoniste: "Protocole antagoniste",
  ppos: "Blocage par progestatif (PPOS)",
  long: "Protocole long agoniste",
  duostim: "Double stimulation (DuoStim)",
  naturel: "Cycle naturel modifié",
};

export function libelleProtocole(id: string): string {
  return LIBELLE_PROTOCOLE[id] ?? id;
}

/** Calendrier daté du protocole choisi. Sans point de départ ni fait saisi : aucun événement. */
export function calculerCalendrier(e: EntreeCalendrier): CalendrierStimulation {
  const d = e.delais;
  const p = e.protocoleId;
  const naturel = p === "naturel";
  const long = p === "long";
  const freezeAll = e.freezeAll || e.forteReponse || p === "ppos" || p === "duostim";
  // Sous agoniste (protocole long), le déclenchement par agoniste est impossible : hCG (R120 si forte réponse).
  const declenchementAgoniste = !long && (e.forteReponse || p === "ppos" || p === "duostim");
  const evts: EvenementCalendrier[] = [];
  const avertissements: string[] = [];
  const aProgrammer: string[] = [];
  const cycle = e.cycle ?? null;
  const depart = e.depart && dateValide(e.depart.date) ? e.depart : null;
  const vide: CalendrierStimulation = { evenements: [], resume: {}, aProgrammer, avertissements, declenchementAgoniste, freezeAll };

  const joursReels = [...(cycle?.jours ?? [])].filter((j) => dateValide(j.date)).sort((a, b) => a.date.localeCompare(b.date));
  const debutReel = joursReels[0]?.date;

  // Premier jour des règles (J1), s'il est connu.
  let regles: string | undefined;
  if (depart?.depart === "regles") regles = depart.date;
  if (naturel && depart?.depart === "stimulation") {
    regles = depart.date;
    avertissements.push("Cycle naturel modifié : la date de départ est lue comme le premier jour des règles.");
  }

  // Premier jour des gonadotrophines.
  let debut: string | undefined;
  let debutStatut: StatutEvenement = "prevu";
  let debutOrigines: OrigineEvenement[] = [];
  if (!naturel) {
    if (debutReel) {
      debut = debutReel;
      debutStatut = "reel";
      debutOrigines = [{ kind: "saisi" }];
    } else if (depart?.depart === "stimulation") {
      debut = depart.date;
      debutOrigines = [{ kind: "depart" }];
    } else if (regles) {
      debut = long
        ? ajouterJours(regles, d.longAgonisteJourCycle - 1 + d.longDesensibilisationJours)
        : ajouterJours(regles, d.stimDebutJourCycle - 1);
      debutOrigines = [
        long
          ? centre(`agoniste à J${d.longAgonisteJourCycle} du cycle précédent, ${d.longDesensibilisationJours} j de désensibilisation`)
          : centre(`gonadotrophines à J${d.stimDebutJourCycle} du cycle`),
      ];
    }
    if (!debut) return vide;
    if (debutReel && depart && depart.depart === "stimulation" && depart.date !== debutReel) {
      avertissements.push(`Premier jour d'injection saisi le ${fr(debutReel)} : le calendrier suit la date réelle.`);
    }
  } else if (!regles) {
    return vide;
  }

  const jourStim = (date: string) => (debut ? ecartJours(debut, date) + 1 : undefined);
  const jourCycle = (date: string) => {
    if (!regles || long) return undefined;
    const n = ecartJours(regles, date) + 1;
    return n >= 1 && n <= 40 ? n : undefined;
  };

  // Déclenchement : heure réelle saisie, sinon estimation.
  let trig: { date: string; heure: string };
  let trigStatut: StatutEvenement;
  const trigOrigines: OrigineEvenement[] = [];
  if (cycle?.declenchement && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(cycle.declenchement.heure)) {
    trig = { date: cycle.declenchement.heure.slice(0, 10), heure: cycle.declenchement.heure.slice(11, 16) };
    trigStatut = "reel";
    trigOrigines.push({ kind: "saisi" });
  } else {
    trig = {
      date: naturel ? ajouterJours(regles!, d.naturelDeclenchementJourCycle - 1) : ajouterJours(debut!, d.declenchementJourStimEstime - 1),
      heure: d.heureDeclenchement,
    };
    trigStatut = "estime";
    trigOrigines.push(
      centre(naturel ? `estimé à J${d.naturelDeclenchementJourCycle} du cycle` : `estimé à J${d.declenchementJourStimEstime} de stimulation, à ${d.heureDeclenchement}`),
    );
  }
  trigOrigines.push(eshre(DECLENCHEMENT.taille));
  if (debut && trig.date < debut) avertissements.push("Le déclenchement saisi précède le début de la stimulation : vérifiez les dates.");
  // Une date calculée à partir d'une estimation reste une estimation.
  const suit = (s: StatutEvenement): StatutEvenement => (s === "estime" ? "estime" : "prevu");

  // Règles.
  if (regles) {
    evts.push({
      cle: "regles",
      date: regles,
      type: "regles",
      titre: long ? "Règles du cycle précédent (J1)" : "Premier jour des règles (J1)",
      statut: "reel",
      origines: [{ kind: "depart" }],
      jourCycle: long ? undefined : 1,
      rdv: null,
    });
  }

  // Protocole long : désensibilisation puis contrôle.
  if (long && debut) {
    const debutAgoniste =
      depart?.depart === "regles" && regles ? ajouterJours(regles, d.longAgonisteJourCycle - 1) : ajouterJours(debut, -d.longDesensibilisationJours);
    evts.push({
      cle: "agoniste",
      date: debutAgoniste,
      fin: trig.date,
      type: "injection",
      titre: "Agoniste de la GnRH (désensibilisation)",
      detail: "Chaque jour jusqu'au déclenchement.",
      statut: "prevu",
      origines: [centre(`J${d.longAgonisteJourCycle} du cycle précédent`), eshre(PROTOCOLES_ESHRE.long![0]!)],
      rdv: null,
    });
    evts.push({
      cle: "controle-desensibilisation",
      date: ajouterJours(debutAgoniste, d.longDesensibilisationJours),
      type: "echo",
      titre: "Contrôle de la désensibilisation",
      detail: "Échographie avant le début des gonadotrophines.",
      statut: "prevu",
      origines: [centre(`${d.longDesensibilisationJours} j après le début de l'agoniste`)],
      rdv: "echo",
    });
  }

  // Gonadotrophines.
  if (!naturel && debut) {
    evts.push({
      cle: "gonadotrophines",
      date: debut,
      fin: trig.date,
      type: "injection",
      titre: "Gonadotrophines : début de la stimulation",
      detail: (e.dose ? `${e.dose}. ` : "") + "Chaque jour jusqu'au déclenchement.",
      statut: debutStatut,
      origines: debutOrigines,
      jourStim: 1,
      jourCycle: jourCycle(debut),
      rdv: null,
    });
  }

  // Blocage hypophysaire.
  if ((p === "antagoniste" || p === "duostim") && debut) {
    const date = ajouterJours(debut, d.antagonisteJourStim - 1);
    evts.push({
      cle: "antagoniste",
      date,
      fin: trig.date,
      type: "injection",
      titre: "Antagoniste de la GnRH",
      detail: "Protocole fixe, chaque jour jusqu'au déclenchement.",
      statut: debutStatut === "reel" ? "prevu" : debutStatut,
      origines: [centre(`J${d.antagonisteJourStim} de stimulation`), eshre(PROTOCOLES_ESHRE.antagoniste![1]!)],
      jourStim: d.antagonisteJourStim,
      jourCycle: jourCycle(date),
      rdv: null,
    });
  }
  if (p === "ppos" && debut) {
    evts.push({
      cle: "progestatif",
      date: debut,
      fin: trig.date,
      type: "injection",
      titre: "Progestatif oral (blocage hypophysaire)",
      detail: "Avec les gonadotrophines, chaque jour jusqu'au déclenchement.",
      statut: debutStatut,
      origines: [eshre(PROTOCOLES_ESHRE.ppos![0]!)],
      jourStim: 1,
      jourCycle: jourCycle(debut),
      rdv: null,
    });
  }

  // Échographies de monitorage : réelles, puis prévues jusqu'au déclenchement.
  const echosReels = [...(cycle?.monitorages ?? [])].filter((m) => dateValide(m.date)).map((m) => m.date).sort();
  for (const [i, date] of echosReels.entries()) {
    evts.push({
      cle: `echo-${i + 1}`,
      date,
      type: "echo",
      titre: "Échographie de monitorage (faite)",
      statut: "reel",
      origines: [{ kind: "saisi" }],
      jourStim: naturel ? undefined : jourStim(date),
      jourCycle: jourCycle(date),
      rdv: null,
    });
  }
  const premiereEcho = naturel ? ajouterJours(regles!, d.naturelEchoJourCycle - 1) : ajouterJours(debut!, d.echoPremierJourStim - 1);
  const derniereReelle = echosReels.at(-1);
  let echo = derniereReelle && derniereReelle >= premiereEcho ? ajouterJours(derniereReelle, d.echoIntervalleJours) : premiereEcho;
  let n = 0;
  const monitorageTexte = `Taille et nombre des follicules par ovaire. ${MONITORAGE.slice(0, 2).map((m) => `${m.texte} (${court(m.ragId)})`).join(". ")}.`;
  while (echo < trig.date && n < 12) {
    evts.push({
      // Numéro d'ordre stable (échographies faites comprises) : l'agenda met à jour le même rendez-vous quand les dates bougent.
      cle: `echo-${echosReels.length + n + 1}`,
      date: echo,
      type: "echo",
      titre: "Échographie de monitorage",
      detail: monitorageTexte,
      statut: "prevu",
      origines: [
        centre(
          n === 0 && !derniereReelle
            ? naturel
              ? `première à J${d.naturelEchoJourCycle} du cycle`
              : `première à J${d.echoPremierJourStim} de stimulation`
            : `tous les ${d.echoIntervalleJours} j`,
        ),
        eshre(MONITORAGE[0]!),
      ],
      jourStim: naturel ? undefined : jourStim(echo),
      jourCycle: jourCycle(echo),
      rdv: "echo",
    });
    echo = ajouterJours(echo, d.echoIntervalleJours);
    n++;
  }

  // Déclenchement.
  const produit = declenchementAgoniste ? DECLENCHEMENT.triptoreline : DECLENCHEMENT.hcg;
  evts.push({
    cle: "declenchement",
    date: trig.date,
    heure: trig.heure,
    type: "declenchement",
    titre: `Déclenchement : ${declenchementAgoniste ? "agoniste de la GnRH" : "hCG"}`,
    detail:
      `${DECLENCHEMENT.taille.texte} (${court(DECLENCHEMENT.taille.ragId)}). ${produit.texte} (${court(produit.ragId)}). ` +
      `${MONITORAGE[2]!.texte} (${court(MONITORAGE[2]!.ragId)}).` +
      (trigStatut === "estime" ? " Date fixée à l'échographie : estimation à confirmer." : ""),
    statut: trigStatut,
    origines: [...trigOrigines, eshre(produit)],
    jourStim: naturel ? undefined : jourStim(trig.date),
    jourCycle: jourCycle(trig.date),
    rdv: null,
  });

  // Ponction.
  let ponction: { date: string; heure?: string };
  let ponctionStatut: StatutEvenement;
  let ponctionOrigines: OrigineEvenement[];
  if (cycle?.ponction && dateValide(cycle.ponction.date)) {
    ponction = { date: cycle.ponction.date };
    ponctionStatut = "reel";
    ponctionOrigines = [{ kind: "saisi" }];
  } else {
    ponction = ajouterHeures(trig.date, trig.heure, d.ponctionHeuresApresDeclenchement);
    ponctionStatut = suit(trigStatut);
    ponctionOrigines = [centre(`${d.ponctionHeuresApresDeclenchement} h après le déclenchement`)];
  }
  evts.push({
    cle: "ponction",
    date: ponction.date,
    heure: ponction.heure,
    type: "ponction",
    titre: "Ponction ovocytaire",
    detail: freezeAll ? "Freeze-all : vitrification, transfert sur un cycle ultérieur (R114, R120)." : "Transfert frais possible.",
    statut: ponctionStatut,
    origines: ponctionOrigines,
    jourCycle: jourCycle(ponction.date),
    rdv: ponctionStatut === "reel" ? null : "chirurgie",
  });

  const resume: ResumeCalendrier = {};

  // DuoStim : deuxième stimulation en phase lutéale (estimations uniquement).
  if (p === "duostim") {
    const s2 = ajouterJours(ponction.date, d.duostimDeuxiemeDebutJours);
    const t2 = { date: ajouterJours(s2, d.declenchementJourStimEstime - 1), heure: d.heureDeclenchement };
    const p2 = ajouterHeures(t2.date, t2.heure, d.ponctionHeuresApresDeclenchement);
    evts.push(
      {
        cle: "duostim-gonadotrophines",
        date: s2,
        fin: t2.date,
        type: "injection",
        titre: "Deuxième stimulation (phase lutéale)",
        detail: (e.dose ? `${e.dose}. ` : "") + "Chaque jour jusqu'au deuxième déclenchement.",
        statut: "estime",
        origines: [centre(`${d.duostimDeuxiemeDebutJours} j après la première ponction`), eshre(PROTOCOLES_ESHRE.duostim![0]!)],
        rdv: null,
      },
      {
        cle: "duostim-declenchement",
        date: t2.date,
        heure: t2.heure,
        type: "declenchement",
        titre: "Deuxième déclenchement : agoniste de la GnRH",
        detail: `${DECLENCHEMENT.taille.texte} (${court(DECLENCHEMENT.taille.ragId)}). Date fixée à l'échographie.`,
        statut: "estime",
        origines: [centre(`estimé à J${d.declenchementJourStimEstime} de la deuxième stimulation`), eshre(DECLENCHEMENT.triptoreline)],
        rdv: null,
      },
      {
        cle: "duostim-ponction",
        date: p2.date,
        heure: p2.heure,
        type: "ponction",
        titre: "Deuxième ponction ovocytaire",
        detail: "Freeze-all.",
        statut: "estime",
        origines: [centre(`${d.ponctionHeuresApresDeclenchement} h après le déclenchement`)],
        rdv: "chirurgie",
      },
    );
  }

  // Transfert, soutien lutéal, β-hCG.
  if (freezeAll) {
    aProgrammer.push("Transfert d'embryon congelé sur un cycle ultérieur (freeze-all) : à programmer, avec son propre soutien lutéal et sa β-hCG.");
  } else {
    const stade = e.depart?.transfertJour ?? d.transfertJour;
    let transfert: string;
    let transfertStatut: StatutEvenement;
    let transfertOrigines: OrigineEvenement[];
    if (cycle?.transfert && dateValide(cycle.transfert.date)) {
      transfert = cycle.transfert.date;
      transfertStatut = "reel";
      transfertOrigines = [{ kind: "saisi" }];
    } else {
      transfert = ajouterJours(ponction.date, stade);
      transfertStatut = suit(ponctionStatut);
      transfertOrigines = [centre(`transfert à J${stade}`)];
    }
    const bhcg = ajouterJours(ponction.date, d.bhcgJoursApresPonction);
    const bhcgStatut = suit(ponctionStatut);
    const debutProg = ajouterJours(ponction.date, d.soutienLutealDebutJours);
    evts.push({
      cle: "soutien-luteal",
      date: debutProg,
      fin: bhcg,
      type: "soutien",
      titre: "Progestérone : soutien lutéal",
      detail:
        `${d.soutienLutealDebutJours === 0 ? "Dès le soir de la ponction" : `À partir de J${d.soutienLutealDebutJours} après la ponction`}, ` +
        `au moins jusqu'au test de grossesse. ${SOUTIEN_LUTEAL.texte} (${court(SOUTIEN_LUTEAL.ragId)}) ; posologies usuelles : R105.`,
      statut: suit(ponctionStatut),
      origines: [centre(`J${d.soutienLutealDebutJours} après la ponction`), eshre(SOUTIEN_LUTEAL_DEBUT), eshre(SOUTIEN_LUTEAL_DUREE)],
      rdv: null,
    });
    evts.push({
      cle: "transfert",
      date: transfert,
      type: "transfert",
      titre: `Transfert embryonnaire frais (J${transfertStatut === "reel" ? ecartJours(ponction.date, transfert) : stade})`,
      statut: transfertStatut,
      origines: transfertOrigines,
      rdv: transfertStatut === "reel" ? null : "chirurgie",
    });
    evts.push({
      cle: "bhcg",
      date: bhcg,
      type: "labo",
      titre: "β-hCG plasmatique",
      detail: "Test de grossesse ; la progestérone se poursuit au moins jusqu'à ce jour (R107).",
      statut: bhcgStatut,
      origines: [centre(`${d.bhcgJoursApresPonction} j après la ponction`)],
      rdv: "bilan",
    });
    if (bhcg <= transfert) avertissements.push("La β-hCG tombe avant ou le jour du transfert : vérifiez les délais du centre.");
    resume.transfert = evts.find((x) => x.cle === "transfert");
    resume.bhcg = evts.find((x) => x.cle === "bhcg");
  }

  // Ordre chronologique (à date égale : ordre de construction).
  const ordonnes = evts.map((x, i) => ({ x, i })).sort((a, b) => a.x.date.localeCompare(b.x.date) || a.i - b.i).map((o) => o.x);
  resume.debutStim = ordonnes.find((x) => x.cle === "gonadotrophines");
  resume.declenchement = ordonnes.find((x) => x.cle === "declenchement");
  resume.ponction = ordonnes.find((x) => x.cle === "ponction");
  return { evenements: ordonnes, resume, aProgrammer, avertissements, declenchementAgoniste, freezeAll };
}

const MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
const JOURS = ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."];

/** « 14/12/2026 » */
export function fr(date: string): string {
  return `${date.slice(8, 10)}/${date.slice(5, 7)}/${date.slice(0, 4)}`;
}

/** « lun. 14 déc. » */
export function frCourt(date: string): string {
  const t = new Date(date + "T00:00:00Z");
  return `${JOURS[t.getUTCDay()]} ${t.getUTCDate()} ${MOIS[t.getUTCMonth()]}`;
}

/** Jours du mois (grille du lundi au dimanche) couvrant le mois de `date`. */
export function grilleMois(date: string): { mois: string; cases: (string | null)[] } {
  const premier = date.slice(0, 8) + "01";
  const t = new Date(premier + "T00:00:00Z");
  const decalage = (t.getUTCDay() + 6) % 7;
  const nb = new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth() + 1, 0)).getUTCDate();
  const cases: (string | null)[] = Array.from({ length: decalage }, () => null);
  for (let i = 0; i < nb; i++) cases.push(ajouterJours(premier, i));
  while (cases.length % 7) cases.push(null);
  const nomMois = t.toLocaleDateString("fr-FR", { month: "long", year: "numeric", timeZone: "UTC" });
  return { mois: nomMois.charAt(0).toUpperCase() + nomMois.slice(1), cases };
}

/** Événements présents un jour donné (traitements quotidiens compris). */
export function evenementsDuJour(evts: EvenementCalendrier[], date: string): EvenementCalendrier[] {
  return evts.filter((x) => x.date === date || (x.fin && x.date <= date && date <= x.fin));
}
