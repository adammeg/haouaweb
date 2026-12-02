/**
 * Partie pure de la dérivation (aucune dépendance Node) : utilisable côté navigateur, par exemple pour construire le
 * contexte clinique transmis à Hawae. L'empreinte (sha256) est ajoutée par `derive.ts`, côté serveur.
 */
/**
 * Double écriture (transition) : dérive, à partir du dossier plat actuel, la patiente, son épisode courant et ses
 * événements datés, dans le modèle validé. Fonction pure : aucune écriture, aucun effet de bord. Le dossier actuel
 * reste la source de lecture tant que la bascule n'est pas validée.
 *
 * Champs non encore décrits dans le registre : recopiés tels quels sous la clé « h_<ancien champ> », origine
 * « reprise », pour qu'aucune donnée ne manque dans les nouvelles collections. Le registre les remplace phase par phase.
 */
import type { ConsultationEntry, ExamEntry, PatientSnapshot } from "@/types/domain";
import { SOCLE_KEYS } from "@/lib/dossier/socle";
import { CHAMPS, type DefinitionChamp } from "./champs";
import { creerTerme } from "./terme";
import { motifCourant } from "./gyn-episodes";
import { gradeSho } from "./pma-transfert";
import type { Couple, Donnees, EntreeAudit, Episode, EpisodeEvenement, PatientWorkflow, TypeEpisode, ValeurChamp } from "./types";
import { decisionsAudit } from "./journal";

/** Champs techniques ou d'affichage qui ne sont pas des données cliniques. */
const IGNORES = new Set<string>([
  "id", "lastSaved", "updatedAt", "createdAt", "socleLog", "socleConfirmedAt", "socleMigrated", "examens",
  "hawaeIaHistory", "hawaeAssistResultJson", "hawaeAssistAt", "ordonnanceLines", "ordonnanceNote", "ordonnanceValidite",
  "o_terme_obst", "etatsChamps",
  // Examens prescrits : documents datés suivis comme les examens (pas une valeur de champ).
  "examensPrescrits",
  // Objets structurés écrits comme événements ou issue de l'épisode (voir plus bas), pas comme champs h_.
  "o_accouchement", "o_postpartum", "o_episode_cloture",
  // Gynécologie : motif structuré et épisodes par motif (identifiant et état de l'épisode).
  "g_motif_code", "g_episodes",
  // PMA : sexe du dossier, lien de couple et cycles (identifiant, état et issue de l'épisode ; collection couples).
  "sexe", "couple", "pma_cycles",
]);

/** Objet plat → données d'événement (une valeur par clé non vide ; tableaux et objets en JSON). */
function donneesObjet(o: Record<string, unknown>, le: string): Donnees {
  const out: Donnees = {};
  for (const [k, v] of Object.entries(o)) if (!vide(v)) out[k] = valeur(typeof v === "object" ? JSON.stringify(v) : v, le);
  return out;
}

const vide = (v: unknown) => v === undefined || v === null || (typeof v === "string" && !v.trim()) || (Array.isArray(v) && !v.length);

function valeur(v: unknown, le: string, unite?: string): ValeurChamp {
  const scalaire = typeof v === "number" || typeof v === "boolean" ? v : typeof v === "string" ? v.trim() : JSON.stringify(v);
  return { v: scalaire, etat: "renseigne", ...(unite ? { unite } : {}), origine: "reprise", le, par: "reprise" };
}

/** TA saisie « 120/80 » : composante systolique ou diastolique. */
function lireChampHistorique(def: DefinitionChamp, d: PatientSnapshot): unknown {
  for (const k of def.champsHistoriques ?? []) {
    const raw = d[k];
    if (vide(raw)) continue;
    if (def.id === "ta_systolique" || def.id === "ta_diastolique") {
      const m = String(raw).match(/(\d{2,3})\s*[/-]\s*(\d{2,3})/);
      if (!m) continue;
      return Number(def.id === "ta_systolique" ? m[1] : m[2]);
    }
    if (def.type === "nombre") {
      const n = Number(String(raw).replace(",", "."));
      if (Number.isFinite(n)) return n;
      continue;
    }
    return raw;
  }
  return undefined;
}

/** Cycle PMA courant : le cycle ouvert, sinon le dernier cycle. */
const cyclePmaCourant = (d: PatientSnapshot) => (d.pma_cycles ?? []).find((c) => !c.closLe) ?? (d.pma_cycles ?? []).at(-1);

/**
 * Identifiant de l'épisode : un par motif en gynécologie (`ep-<id>-gyn-<motif>`), un par cycle en PMA
 * (`ep-<id>-pma-<cycle>`), sinon un par type.
 */
export function idEpisode(d: PatientSnapshot, type: TypeEpisode = typeEpisode(d)): string {
  const code = type === "gynecologie" ? motifCourant(d) : undefined;
  if (code) return `ep-${d.id}-gyn-${code}`;
  const cycle = type === "pma" ? cyclePmaCourant(d) : undefined;
  return cycle ? `ep-${d.id}-pma-${cycle.id}` : `ep-${d.id}-${type}`;
}

export function typeEpisode(d: PatientSnapshot): TypeEpisode {
  if (d.specialite === "obst" || !vide(d.o_ddr)) return "obstetrique";
  if (d.specialite === "inf") return "pma";
  return "gynecologie";
}

function donneesEpisode(d: PatientSnapshot, type: TypeEpisode, le: string): Donnees {
  const out: Donnees = {};
  const couverts = new Set<string>();
  for (const def of CHAMPS) {
    for (const k of def.champsHistoriques ?? []) couverts.add(k);
    if (def.episode !== type) continue;
    const v = lireChampHistorique(def, d);
    if (v !== undefined) out[def.id] = valeur(v, le, def.unite);
    else {
      // « Non fait » / « non applicable » : valeur explicite, distincte de l'absence de valeur.
      const etat = d.etatsChamps?.[def.id];
      if (etat && etat !== "renseigne") out[def.id] = { v: null, etat, origine: "saisie", le, par: "dossier" };
    }
  }
  const socle = new Set<string>(SOCLE_KEYS);
  for (const [k, v] of Object.entries(d)) {
    if (IGNORES.has(k) || socle.has(k) || couverts.has(k) || vide(v)) continue;
    out[`h_${k}`] = valeur(v, le);
  }
  return out;
}

function donneesSocle(d: PatientSnapshot, le: string): Donnees {
  const out: Donnees = {};
  for (const k of SOCLE_KEYS) if (!vide(d[k])) out[k] = valeur(d[k], le);
  return out;
}

const dateDe = (d: PatientSnapshot) => d.updatedAt ?? d.lastSaved ?? d.createdAt ?? new Date(0).toISOString();

export type Derivation = {
  patient: Omit<PatientWorkflow, "_id" | "version">;
  episode: Omit<Episode, "version">;
  evenements: Omit<EpisodeEvenement, "version">[];
  /** Empreinte du dossier source : la double écriture ne réécrit que ce qui a changé. */
  empreinte: string;
  /** « dossier » : terme tracé saisi par le médecin (fait foi) ; « reprise » : terme déduit de l'ancienne DDR. */
  termeSource: "dossier" | "reprise" | null;
  /** Lien de couple (PMA), porté par le dossier de la femme. */
  couple?: Couple;
  /** Doubles vérifications du laboratoire PMA, pour le journal d'audit (identifiant stable, écriture unique). */
  verifications?: (EntreeAudit & { _id: string })[];
  /** Décisions datées du dossier (clôtures, annulations, consentements), pour le journal d'audit (écriture unique). */
  decisions?: (EntreeAudit & { _id: string })[];
};

export function deriverSansEmpreinte(doctorId: string, d: PatientSnapshot, historique: ConsultationEntry[] = []): Omit<Derivation, "empreinte"> {
  const le = dateDe(d);
  const type = typeEpisode(d);
  const episodeId = idEpisode(d, type);
  const episode: Omit<Episode, "version"> = {
    _id: episodeId,
    doctorId,
    patientId: d.id,
    type,
    etat: "ouvert",
    ouvertLe: d.createdAt ?? le,
    ...(d.couple ? { coupleId: d.couple.coupleId } : {}),
    donnees: donneesEpisode(d, type, le),
    ...(type === "gynecologie" && (motifCourant(d) || d.motif) ? { motif: motifCourant(d) ?? d.motif } : {}),
  };
  if (type === "gynecologie") {
    // Épisode du motif : clos quand le médecin a clos ce motif et qu'aucun épisode n'est rouvert pour lui.
    const code = motifCourant(d);
    const eps = (d.g_episodes ?? []).filter((e) => e.motif === code);
    const courant = eps.find((e) => !e.closLe) ?? eps.at(-1);
    if (courant) {
      episode.ouvertLe = courant.ouvertLe;
      if (courant.closLe) {
        episode.etat = "clos";
        episode.closLe = courant.closLe;
        if (courant.resolution) episode.issue = { code: "resolu", date: courant.closLe, details: { resolution: valeur(courant.resolution, courant.closLe) } };
      }
      // Catégories PALM-COEIN retenues sur l'épisode du motif : données de l'épisode dérivé.
      if (courant.palmCoein?.length) episode.donnees = { ...episode.donnees, g_palm_coein: valeur(courant.palmCoein.join(", "), courant.ouvertLe) };
    }
  }
  let termeSource: Derivation["termeSource"] = null;
  if (type === "obstetrique" && d.o_terme_obst) {
    // Terme tracé saisi dans le dossier : il fait foi.
    episode.terme = d.o_terme_obst;
    termeSource = "dossier";
  } else if (type === "obstetrique" && !vide(d.o_ddr)) {
    termeSource = "reprise";
    // Reprise : terme sur la DDR saisie ; certitude inconnue tant que le médecin ne l'a pas précisée.
    episode.terme = creerTerme(
      { ddr: String(d.o_ddr), ddrCertitude: "inconnue", conception: /fiv|icsi|iac|iad/i.test(d.o_concept ?? "") ? "pma" : "spontanee", retenu: "ddr" },
      "reprise",
      le,
    );
  }
  const evenements: Omit<EpisodeEvenement, "version">[] = [];
  for (const e of (d.examens ?? []) as ExamEntry[]) {
    const donnees: Donnees = {};
    for (const [k, v] of Object.entries(e.values)) if (!vide(v)) donnees[k] = valeur(v, e.date);
    if (e.conclusion) donnees.commentaire = valeur(e.conclusion, e.date);
    if (e.panel) donnees.panel = valeur(e.panel, e.date);
    evenements.push({ _id: `ev-${e.id}`, doctorId, patientId: d.id, episodeId, type: e.kind === "echo" ? "echo" : "bio", date: e.date, donnees, auteur: "reprise", createdAt: e.createdAt ?? e.date });
  }
  for (const c of historique) {
    const t = typeEpisode(c.data);
    evenements.push({
      _id: `ev-${c.id}`, doctorId, patientId: d.id, episodeId: idEpisode(c.data, t), type: "consultation", date: c.date,
      donnees: donneesEpisode(c.data, t, c.date), auteur: "reprise", createdAt: c.date,
    });
  }
  // PMA : stimulation, monitorages, déclenchement, ponction et laboratoire de chaque cycle, rattachés à l'épisode du cycle ;
  // doubles vérifications : entrées du journal d'audit (vérification d'identité), écrites une seule fois.
  const verifications: (EntreeAudit & { _id: string })[] = [];
  for (const c of d.pma_cycles ?? []) {
    const ep = `ep-${d.id}-pma-${c.id}`;
    for (const j of c.jours ?? []) {
      evenements.push({ _id: `ev-${j.id}`, doctorId, patientId: d.id, episodeId: ep, type: "stimulation", date: j.date,
        donnees: donneesObjet({ gonadotrophine: j.gonadotrophine, dose_ui: j.doseUI, autres: j.autres }, j.date), auteur: "dossier", createdAt: j.date });
    }
    for (const m of c.monitorages ?? []) {
      evenements.push({ _id: `ev-${m.id}`, doctorId, patientId: d.id, episodeId: ep, type: "monitorage", date: m.date,
        donnees: donneesObjet({ follicules_d_mm: m.folliculesD, follicules_g_mm: m.folliculesG, note: m.note }, m.date), auteur: "dossier", createdAt: m.date });
    }
    if (c.declenchement) {
      const t = c.declenchement;
      evenements.push({ _id: `ev-${c.id}-declenchement`, doctorId, patientId: d.id, episodeId: ep, type: "declenchement", date: t.heure.slice(0, 10),
        donnees: donneesObjet({ produit: t.produit, dose: t.dose, heure: t.heure, endometre_mm: t.endometreMm }, t.heure.slice(0, 10)), auteur: "dossier", createdAt: t.heure });
    }
    if (c.ponction) {
      const p = c.ponction;
      evenements.push({ _id: `ev-${c.id}-ponction`, doctorId, patientId: d.id, episodeId: ep, type: "ponction", date: p.date,
        donnees: donneesObjet(p as Record<string, unknown>, p.date), auteur: "dossier", createdAt: p.date });
    }
    if (c.fecondation) {
      const f = c.fecondation;
      evenements.push({ _id: `ev-${c.id}-fecondation`, doctorId, patientId: d.id, episodeId: ep, type: "laboratoire", date: f.date,
        donnees: donneesObjet({ etape: "fecondation", ...f }, f.date), auteur: "dossier", createdAt: f.date });
    }
    for (const e of c.embryons ?? []) {
      const date = e.devenir?.date ?? e.observations.at(-1)?.date ?? c.fecondation?.date ?? c.ouvertLe;
      evenements.push({ _id: `ev-${e.id}`, doctorId, patientId: d.id, episodeId: ep, type: "laboratoire", date,
        donnees: donneesObjet({ etape: "embryon", embryon_id: e.id, rang: e.rang, pn: e.pn, observations: e.observations.length ? e.observations : undefined, devenir: e.devenir }, date),
        auteur: "dossier", createdAt: date });
    }
    if (c.transfert) {
      const t = c.transfert;
      evenements.push({ _id: `ev-${c.id}-transfert`, doctorId, patientId: d.id, episodeId: ep, type: "transfert", date: t.date,
        donnees: donneesObjet(t as Record<string, unknown>, t.date), auteur: "dossier", createdAt: t.date });
    }
    for (const x of c.complications ?? []) {
      evenements.push({ _id: `ev-${x.id}`, doctorId, patientId: d.id, episodeId: ep, type: "complication", date: x.date,
        donnees: donneesObjet({ type: x.type, signes_sho: x.signesSho, grade_sho: x.signesSho ? gradeSho(x.signesSho)?.code : undefined, note: x.note }, x.date),
        auteur: "dossier", createdAt: x.date });
    }
    if (type === "pma" && c.soutienLuteal && c.id === cyclePmaCourant(d)?.id) {
      episode.donnees = { ...episode.donnees, pma_soutien_luteal: valeur(JSON.stringify(c.soutienLuteal), c.soutienLuteal.debutLe) };
    }
    for (const v of c.verifications ?? []) {
      verifications.push({
        _id: `audit-${v.id}`,
        at: v.le,
        acteur: { doctorId, role: "laboratoire" },
        action: "verification_identite",
        entite: { type: "episode", id: ep },
        patientId: d.id,
        changements: [
          { champ: "etape", avant: null, apres: v.etape },
          { champ: "operateurs", avant: null, apres: [v.operateur1, v.operateur2] },
          { champ: "embryons", avant: null, apres: v.embryons ?? [] },
          { champ: "concordant", avant: null, apres: v.concordant },
        ],
        ...(v.note ? { motif: v.note } : {}),
      });
    }
    if (type === "pma" && c.consentementsSignesLe && c.id === cyclePmaCourant(d)?.id) {
      episode.donnees = { ...episode.donnees, pma_consentements_signes_le: valeur(c.consentementsSignesLe, c.consentementsSignesLe) };
    }
  }
  if (type === "obstetrique" && d.o_accouchement?.naissance) {
    const a = d.o_accouchement;
    const date = a.naissance!.slice(0, 10);
    evenements.push({ _id: `ev-${d.id}-accouchement`, doctorId, patientId: d.id, episodeId, type: "accouchement", date,
      donnees: donneesObjet(a as Record<string, unknown>, date), auteur: "dossier", createdAt: a.valideLe ?? le });
  }
  if (type === "obstetrique") for (const c of d.o_postpartum ?? []) {
    evenements.push({ _id: `ev-${c.id}`, doctorId, patientId: d.id, episodeId, type: "post_partum", date: c.date,
      donnees: donneesObjet(c as Record<string, unknown>, c.date), auteur: "dossier", createdAt: c.date });
  }
  if (type === "pma") {
    // Épisode du cycle PMA courant : ouvert à l'ouverture du cycle, clos avec son issue.
    const c = cyclePmaCourant(d);
    if (c) {
      episode.ouvertLe = c.ouvertLe;
      if (c.technique) episode.donnees = { ...episode.donnees, pma_technique: valeur(c.technique, c.ouvertLe) };
      if (c.closLe && c.issue) {
        episode.etat = "clos";
        episode.closLe = c.closLe;
        episode.issue = { code: c.issue.code, date: c.issue.date, details: c.issue.resume ? { resume: valeur(c.issue.resume, c.issue.date) } : {} };
      }
    }
  }
  if (type === "obstetrique" && d.o_episode_cloture) {
    const c = d.o_episode_cloture;
    episode.etat = "clos";
    episode.closLe = c.le;
    episode.issue = { code: c.issue, date: c.date, details: c.resume ? { resume: valeur(c.resume, c.date) } : {} };
  }
  const patient = { doctorId, patientId: d.id, sexe: d.sexe === "M" ? ("M" as const) : ("F" as const), socle: donneesSocle(d, le), createdAt: d.createdAt ?? le, updatedAt: le };
  // Couple : écrit depuis le dossier de la femme (un document par couple).
  const couple = d.couple?.role === "femme"
    ? { _id: d.couple.coupleId, doctorId, femmePatientId: d.id, hommePatientId: d.couple.conjointId, createdAt: d.couple.lieLe }
    : undefined;
  const decisions = decisionsAudit(doctorId, d);
  return { patient, episode, evenements, termeSource, ...(couple ? { couple } : {}), ...(verifications.length ? { verifications } : {}), ...(decisions.length ? { decisions } : {}) };
}

/** Différences de valeurs entre deux versions (la date et l'auteur de reprise ne sont pas des changements). */
export function differences(avant: Donnees | undefined, apres: Donnees): { champ: string; avant: unknown; apres: unknown }[] {
  const out: { champ: string; avant: unknown; apres: unknown }[] = [];
  const cles = new Set([...Object.keys(avant ?? {}), ...Object.keys(apres)]);
  for (const k of cles) {
    const a = avant?.[k];
    const b = apres[k];
    if (a?.v === b?.v && a?.etat === b?.etat) continue;
    out.push({ champ: k, avant: a ? (a.etat === "renseigne" ? a.v : a.etat) : null, apres: b ? (b.etat === "renseigne" ? b.v : b.etat) : null });
  }
  return out.sort((x, y) => x.champ.localeCompare(y.champ));
}
