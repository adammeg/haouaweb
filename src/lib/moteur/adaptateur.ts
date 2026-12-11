/**
 * Adaptateur dossier → cas du moteur clinique Python (`moteur/docs/clinical_engine/schemas/case.schema.json`).
 *
 * Règles (invariants du moteur, docs/moteur-regles/02-plan-branchement-moteur-python.md § 4, phase 2) :
 * - un champ vide n'est jamais envoyé : le moteur le classe `not_documented` ; aucun « non » par défaut ;
 * - une valeur hors du vocabulaire attendu n'est pas devinée : elle n'est pas envoyée et l'écart est listé ;
 * - les mesures partent avec la valeur et l'unité saisies (le moteur ne convertit pas : `by_unit`) ;
 * - une valeur importée d'un document et non validée n'est pas envoyée (le moteur n'a pas de statut « suspecté ») ;
 * - chaque observation garde sa date : date de l'examen daté ; pour un champ plat de consultation, date de la dernière
 *   sauvegarde du dossier, marquée `date_approximate` (D8, décidé le 10/12/2026 : le moteur le signale ; à terme, dater la
 *   consultation) ;
 * - aucune donnée d'identité : `patient_ref` = identifiant interne ; la date de naissance n'est pas transmise, seulement
 *   une date reconstruite donnant l'âge en années révolues à la date de référence.
 *
 * Réutilise la lecture des mesures du moteur TypeScript (`buildFactSnapshot`) pour la PA, l'hémoglobine, la
 * glycémie, le col, le terme : mêmes conventions d'unités, mêmes anomalies signalées.
 */
import type { ExamEntry, PatientSnapshot } from "@/types/domain";
import { ageYears, clinicalBoolean, clinicalInteger, clinicalNumber } from "@/lib/clinical/parse";
import { socleValue } from "@/lib/dossier/socle";
import { sansResultatsNonValides } from "@/lib/dossier/examens";
import { termeA } from "@/lib/workflow/terme";
import { SIGNES_URGENCE, jourDe } from "@/lib/workflow/signes-urgence";
import { SITUATION_PAR_ID, valeurAdmise } from "@/lib/workflow/situations-cliniques";
import { buildFactSnapshot } from "@/lib/rules/facts";
import type { Fact } from "@/lib/rules/types";
import type { MoteurCase, MoteurObservation } from "./types";

export type EcartAdaptateur = { var: string; champ: string; raison: string };

type Ctx = {
  d: PatientSnapshot;
  asOf: string;
  /** Date de la dernière sauvegarde du dossier (date attribuée aux champs plats de consultation). */
  saisie: string;
  facts: Record<string, Fact>;
  ecarts: EcartAdaptateur[];
};

type Lecture = Omit<MoteurObservation, "var"> | null;

/** Une correspondance : variable du moteur ← champ(s) du dossier. `champs` sert aussi à la matrice de couverture. */
export type Correspondance = { var: string; champs: string[]; note?: string; lire: (c: Ctx) => Lecture | Lecture[] };

const vide = (v: unknown) => v == null || (typeof v === "string" && !v.trim());
const txt = (v: unknown) => (vide(v) ? "" : String(v).trim());

function oui(c: Ctx, champ: keyof PatientSnapshot & string, varId: string, valeur = txt(c.d[champ])): Lecture {
  if (!valeur) return null;
  const b = clinicalBoolean(valeur);
  if (b == null) { c.ecarts.push({ var: varId, champ, raison: `valeur « ${valeur} » non reconnue (oui / non attendu)` }); return null; }
  return { value: b };
}

/** Correspondance par table de valeurs ; une valeur hors table n'est pas envoyée (et la valeur « inconnu » non plus, sans écart). */
function table(c: Ctx, champ: string, varId: string, valeur: string, t: Record<string, unknown>, ignorer: string[] = []): Lecture {
  if (!valeur || ignorer.includes(valeur)) return null;
  if (!(valeur in t)) { c.ecarts.push({ var: varId, champ, raison: `valeur « ${valeur} » sans correspondance` }); return null; }
  const v = t[valeur];
  return v === undefined ? null : { value: v as MoteurObservation["value"] };
}

const datee = (l: Lecture, date: string, source: string): Lecture => (l ? { ...l, observed_at: date, source } : null);

/** Mesure lue par le moteur TypeScript : valeur et unité d'origine (aucune conversion), date de l'examen ou de la saisie. */
function mesure(c: Ctx, factId: string, varId: string): Lecture {
  const f = c.facts[factId];
  if (!f || f.status === "not_assessed") return null;
  if (f.status === "unknown" || !f.validated || f.status === "suspected") {
    c.ecarts.push({ var: varId, champ: f.source.ref, raison: f.status === "suspected" || !f.validated ? "valeur importée non validée : non transmise" : "valeur illisible ou d'unité ambiguë : non transmise" });
    return null;
  }
  const raw = f.original?.raw != null ? clinicalNumber(String(f.original.raw).replace(",", ".")) : null;
  const unit = f.original?.unit ?? f.unit;
  const value = raw != null && f.original?.unit ? raw : (f.value as number);
  const date = f.observedAt ?? c.saisie;
  return { value, unit, observed_at: date, source: f.source.kind === "exam" ? f.source.ref : `champ ${f.source.ref} (date de sauvegarde du dossier)` };
}

/** Dernier examen daté validé qui renseigne une analyse. */
function examen(c: Ctx, cle: string): { e: ExamEntry; raw: string } | null {
  const list = ((c.d.examens ?? []) as ExamEntry[])
    .filter((e) => !vide(e.values?.[cle]) && e.date <= c.asOf)
    .sort((a, b) => a.date.localeCompare(b.date));
  const e = list.at(-1);
  if (!e) return null;
  if (e.origin === "import" && !e.valideLe) { c.ecarts.push({ var: cle, champ: `examen ${e.id}`, raison: "examen importé non validé : non transmis" }); return null; }
  return { e, raw: e.values[cle]! };
}

/** Valeur numérique : examen daté d'abord, sinon champ plat daté de la sauvegarde. */
function nombre(c: Ctx, varId: string, cleExamen: string | null, champs: (keyof PatientSnapshot & string)[], unit: string, min: number, max: number): Lecture {
  const ex = cleExamen ? examen(c, cleExamen) : null;
  const raw = ex ? ex.raw : champs.map((k) => txt(c.d[k])).find(Boolean) ?? "";
  if (!raw) return null;
  const n = clinicalNumber(raw.replace(",", "."), min, max);
  if (n == null) { c.ecarts.push({ var: varId, champ: ex ? `examen ${ex.e.id}` : champs.join("/"), raison: `valeur « ${raw} » illisible ou hors bornes` }); return null; }
  return { value: n, unit, observed_at: ex ? ex.e.date : c.saisie, source: ex ? `examen ${ex.e.id}` : `champ ${champs.join("/")} (date de sauvegarde du dossier)` };
}

const SEROLOGIE: Record<string, boolean> = { pos: true, neg: false };
const OBSTETRICAL = (c: Ctx) => c.d.specialite === "obst";
/** Durée du post-partum : 42 jours (D7, décidé le 10/12/2026). Source : OMS 2022, soins postnatals, résumé p. 8 (chunk
 * WHO-POSTNATAL-2022-DEF01) : « extending up to six weeks (42 days) ». Après un avortement : même durée, par convention. */
export const POSTPARTUM_JOURS = 42;
/** Date de naissance de l'enfant, seulement si l'accouchement est validé (sinon la grossesse reste en cours). */
const naissance = (c: Ctx): string | null => {
  const a = c.d.o_accouchement;
  const n = a?.valideLe && a.naissance ? a.naissance.slice(0, 10) : null;
  return n && /^\d{4}-\d{2}-\d{2}$/.test(n) && n <= c.asOf ? n : null;
};

export const CORRESPONDANCES: Correspondance[] = [
  // ── Situation et terme ──────────────────────────────────────────────────────────────
  { var: "pregnant", champs: ["specialite", "o_accouchement", "o_episode_cloture"], note: "dossier obstétrical ouvert, sans accouchement validé ni clôture = grossesse (dérivation validée le 04/12/2026)",
    lire: (c) => {
      if (!OBSTETRICAL(c)) return null;
      const fin = naissance(c) ?? c.d.o_episode_cloture?.date ?? null;
      return { value: !fin, observed_at: fin ?? c.asOf, source: "dossier obstétrical" };
    } },
  { var: "postpartum", champs: ["o_accouchement.naissance", "o_episode_cloture"], note: `post-partum = ${POSTPARTUM_JOURS} jours après une naissance validée (OMS 2022, période postnatale ; D7 décidé le 10/12/2026)`,
    lire: (c) => {
      if (!OBSTETRICAL(c)) return null;
      const n = naissance(c);
      if (!n) return c.d.o_episode_cloture ? null : { value: false, observed_at: c.asOf, source: "grossesse en cours" };
      const jours = Math.round((Date.parse(`${c.asOf}T00:00:00Z`) - Date.parse(`${n}T00:00:00Z`)) / 864e5);
      return jours < 0 ? null : { value: jours <= POSTPARTUM_JOURS, observed_at: c.asOf, source: `naissance du ${n}` };
    } },
  { var: "postpartum_blood_loss_ml", champs: ["o_accouchement.perteSanguineMl", "o_accouchement.perteMesuree"],
    note: "perte de l'accouchement validé, datée du jour de la naissance ; mesurée ou estimée (l'estimation visuelle sous-estime : transmise aussi, décision du 10/12/2026)",
    lire: (c) => {
      const n = naissance(c);
      const ml = clinicalNumber(txt(c.d.o_accouchement?.perteSanguineMl), 0, 20000);
      if (!n || ml == null) return null;
      const mode = c.d.o_accouchement?.perteMesuree === "mesuree" ? "mesurée" : c.d.o_accouchement?.perteMesuree === "estimee" ? "estimée" : "mode non précisé";
      return { value: ml, unit: "mL", observed_at: n, source: `accouchement du ${n} (perte ${mode})` };
    } },
  // ── Données déjà saisies, transmises depuis le 11/12/2026 (aucun champ ajouté) ─────────────────────────────────────
  { var: "perineal_tear_degree", champs: ["o_accouchement.perinee"], note: "degré NICE NG235 1.12.3 saisi à l'accouchement validé, daté de la naissance",
    lire: (c) => {
      const n = naissance(c);
      if (!n) return null;
      const l = table(c, "o_accouchement.perinee", "perineal_tear_degree", txt(c.d.o_accouchement?.perinee),
        { intact: "aucune", d1: "1", d2: "2", d3a: "3a", d3b: "3b", d3c: "3c", d4: "4" });
      return datee(l, n, `accouchement du ${n}`);
    } },
  { var: "instrumental_vaginal_birth", champs: ["o_accouchement.mode"], note: "ventouse, forceps ou spatules = oui ; autre mode saisi = non",
    lire: (c) => {
      const n = naissance(c);
      if (!n) return null;
      const l = table(c, "o_accouchement.mode", "instrumental_vaginal_birth", txt(c.d.o_accouchement?.mode),
        { ventouse: true, forceps: true, spatules: true, vb_spontanee: false, cesarienne_travail: false, cesarienne_avant_travail: false });
      return datee(l, n, `accouchement du ${n}`);
    } },
  { var: "postpartum_haemorrhage", champs: ["o_accouchement.complicationsMaternelles"], note: "« Hémorragie du post-partum » cochée = oui ; non cochée = non transmis (une liste non cochée n'est pas un « non »)",
    lire: (c) => {
      const n = naissance(c);
      // La carte « Signes d'urgence » fait foi si elle est renseignée : deux sources contradictoires le même jour
      // rendraient la donnée « en conflit » et masqueraient l'urgence.
      if (c.d.ec_signes_urgence?.["postpartum_haemorrhage"]) return null;
      return n && c.d.o_accouchement?.complicationsMaternelles?.includes("hpp") ? { value: true, observed_at: n, source: `accouchement du ${n} (complication cochée)` } : null;
    } },
  { var: "eclampsia", champs: ["o_accouchement.complicationsMaternelles"], note: "« Éclampsie » cochée = oui ; non cochée = non transmis",
    lire: (c) => {
      const n = naissance(c);
      // La carte « Signes d'urgence » fait foi si elle est renseignée : deux sources contradictoires le même jour
      // rendraient la donnée « en conflit » et masqueraient l'urgence.
      if (c.d.ec_signes_urgence?.["eclampsia"]) return null;
      return n && c.d.o_accouchement?.complicationsMaternelles?.includes("eclampsie") ? { value: true, observed_at: n, source: `accouchement du ${n} (complication cochée)` } : null;
    } },
  { var: "unexplained_infertility", champs: ["i_cause_inf"], note: "« Inexpliquée » = oui ; autre cause établie = non ; « non établie » = non transmis",
    lire: (c) => datee(table(c, "i_cause_inf", "unexplained_infertility", txt(c.d.i_cause_inf),
      { inexpliquee: true, tubaire: false, ovulatoire: false, uterine: false, endometriose: false, masculine: false, mixte: false }), c.saisie, "champ i_cause_inf") },
  { var: "intimate_partner_violence_disclosed", champs: ["o_violences"], note: "question posée : oui / non ; « non posée » et « refus de répondre » = non transmis",
    lire: (c) => datee(table(c, "o_violences", "intimate_partner_violence_disclosed", txt(c.d.o_violences), { oui: true, non: false }, ["non_posee", "refus"]), c.saisie, "champ o_violences") },
  { var: "abnormal_vaginal_discharge", champs: ["g_leuco"], note: "purulentes, malodorantes ou caséeuses = oui ; physiologiques ou absentes = non ; « abondantes » seules = non transmis (abondance possiblement physiologique)",
    lire: (c) => datee(table(c, "g_leuco", "abnormal_vaginal_discharge", txt(c.d.g_leuco),
      { Purulentes: true, Malodorantes: true, "Caséeuses (mycose)": true, Physiologiques: false, Absentes: false }, ["Abondantes"]), c.saisie, "champ g_leuco") },
  { var: "efw_g", champs: ["examen pfe", "t2_pfe", "o_pfe"], note: "examen daté d'abord ; sinon échographie du 2e/3e trimestre datée (t2_date) ; sinon champ de consultation",
    lire: (c) => {
      if (examen(c, "pfe")) return nombre(c, "efw_g", "pfe", [], "g", 50, 7000);
      const t2 = txt(c.d.t2_pfe), d2 = txt(c.d.t2_date).slice(0, 10);
      if (t2 && /^\d{4}-\d{2}-\d{2}$/.test(d2) && d2 <= c.asOf) {
        const v = clinicalNumber(t2.replace(",", "."), 50, 7000);
        if (v == null) { c.ecarts.push({ var: "efw_g", champ: "t2_pfe", raison: `valeur « ${t2} » illisible ou hors bornes` }); return null; }
        return { value: v, unit: "g", observed_at: d2, source: `échographie du ${d2}` };
      }
      return nombre(c, "efw_g", null, ["o_pfe"], "g", 50, 7000);
    } },
  { var: "breech_presentation", champs: ["ec_presentation", "o_pres"], note: "siège = oui ; céphalique ou transverse = non ; « non précisée » = non transmis ; grossesse en cours seulement",
    lire: (c) => {
      if (!OBSTETRICAL(c) || naissance(c) || c.d.o_episode_cloture) return null;
      const ec = txt(c.d.ec_presentation), op = txt(c.d.o_pres);
      if (ec) return datee(table(c, "ec_presentation", "breech_presentation", ec, { Siège: true, Céphalique: false, Transverse: false }, ["Non précisée"]), c.saisie, "champ ec_presentation");
      return datee(table(c, "o_pres", "breech_presentation", op, { "Siège complet": true, "Siège décomplété": true, Céphalique: false, Transverse: false }, ["Non précisée"]), c.saisie, "champ o_pres");
    } },
  { var: "breastfeeding", champs: ["o_postpartum.allaitement"], note: "dernier contact postnatal daté : maternel exclusif ou mixte = oui ; artificiel = non",
    lire: (c) => {
      const k = [...(c.d.o_postpartum ?? [])].filter((x) => txt(x.allaitement) && /^\d{4}-\d{2}-\d{2}/.test(x.date) && x.date.slice(0, 10) <= c.asOf)
        .sort((a, b) => a.date.localeCompare(b.date)).at(-1);
      if (!k) return null;
      return datee(table(c, "o_postpartum.allaitement", "breastfeeding", txt(k.allaitement), { exclusif: true, mixte: true, artificiel: false }), k.date.slice(0, 10), `contact postnatal du ${k.date.slice(0, 10)}`);
    } },
  { var: "stillbirth_current", champs: ["o_episode_cloture.issue"], lire: (c) => {
    const i = c.d.o_episode_cloture?.issue;
    return i === "mort_foetale" ? { value: true, observed_at: c.d.o_episode_cloture!.date, source: "issue de grossesse" }
      : i === "naissance_vivante" ? { value: false, observed_at: c.d.o_episode_cloture!.date, source: "issue de grossesse" } : null;
  } },
  { var: "post_abortion", champs: ["o_episode_cloture.issue"], note: `même durée de ${POSTPARTUM_JOURS} jours, par convention (la définition OMS 2022 vise la naissance ; D7 décidé le 10/12/2026)`, lire: (c) => {
    const e = c.d.o_episode_cloture;
    if (!e || !["fausse_couche", "ivg", "img"].includes(e.issue)) return null;
    const jours = Math.round((Date.parse(`${c.asOf}T00:00:00Z`) - Date.parse(`${e.date.slice(0, 10)}T00:00:00Z`)) / 864e5);
    return jours < 0 ? null : { value: jours <= POSTPARTUM_JOURS, observed_at: c.asOf, source: `issue « ${e.issue} » du ${e.date.slice(0, 10)}` };
  } },
  { var: "ga_days", champs: ["o_terme_obst", "o_terme"], lire: (c) => {
    if (!OBSTETRICAL(c) || c.d.o_episode_cloture || naissance(c)) return null;
    const o = c.d.o_terme_obst?.dateOrigineSA;
    const t = o ? termeA(o, c.asOf) : null;
    if (t) return { value: t.jours, observed_at: c.asOf, source: `terme tracé (${c.d.o_terme_obst?.retenu ?? "origine"})`, dating_reference: true };
    const f = c.facts.ga_days;
    // Terme saisi sans datation : daté du jour de la sauvegarde, le moteur le vieillit jusqu'à la date de référence.
    return f && typeof f.value === "number" ? { value: f.value, observed_at: c.saisie, source: "champ o_terme (date de sauvegarde du dossier)" } : null;
  } },
  { var: "birth_date", champs: ["ddn"], note: "âge seulement : date reconstruite (âge révolu à la date de référence), jamais la date de naissance",
    lire: (c) => {
      const age = ageYears(txt(c.d.ddn).slice(0, 10), new Date(`${c.asOf}T00:00:00Z`));
      if (age == null) return null;
      const [y, m, j] = c.asOf.split("-").map(Number) as [number, number, number];
      const mois = String(m).padStart(2, "0");
      const jour = m === 2 && j === 29 ? "28" : String(j).padStart(2, "0");
      return { value: `${y - age}-${mois}-${jour}`, source: "âge révolu (date de naissance non transmise)" };
    } },
  { var: "parity", champs: ["o_par", "i_par", "g_par"], lire: (c) => { const n = clinicalInteger(txt(c.d.o_par) || txt(c.d.i_par) || txt(c.d.g_par), 0, 30); return n == null ? null : { value: n }; } },
  { var: "gravidity", champs: ["o_gest", "i_gest", "g_gest"], lire: (c) => { const n = clinicalInteger(txt(c.d.o_gest) || txt(c.d.i_gest) || txt(c.d.g_gest), 0, 40); return n == null ? null : { value: n }; } },
  { var: "number_of_caesareans", champs: ["o_ncs"], lire: (c) => { const n = clinicalInteger(txt(c.d.o_ncs), 0, 10); return n == null ? null : { value: n }; } },
  { var: "previous_caesarean", champs: ["o_ncs", "o_cicatrice_uterine"], lire: (c) => {
    const n = clinicalInteger(txt(c.d.o_ncs), 0, 10);
    if (n != null) return { value: n > 0 };
    return socleValue(c.d, "o_cicatrice_uterine") === "cesarienne" ? { value: true } : null;
  } },
  { var: "prior_uterine_surgery", champs: ["o_cicatrice_uterine"], note: "« césarienne » seule ne dit rien d'une autre chirurgie : non transmise",
    lire: (c) => table(c, "o_cicatrice_uterine", "prior_uterine_surgery", socleValue(c.d, "o_cicatrice_uterine"), { aucune: false, myomectomie: true, autre: true, cesarienne: undefined }) },
  { var: "multiple_pregnancy", champs: ["o_type"], lire: (c) => table(c, "o_type", "multiple_pregnancy", txt(c.d.o_type), { Singleton: false, "Gémellaire BCBA": true, "Gémellaire MCBA": true, "Gémellaire MCMA": true, "Triplets et +": true }) },
  { var: "twin_pregnancy", champs: ["o_type"], lire: (c) => table(c, "o_type", "twin_pregnancy", txt(c.d.o_type), { Singleton: false, "Gémellaire BCBA": true, "Gémellaire MCBA": true, "Gémellaire MCMA": true, "Triplets et +": false }) },
  { var: "twin_chorionicity", champs: ["o_type"], lire: (c) => table(c, "o_type", "twin_chorionicity", txt(c.d.o_type), { Singleton: undefined, "Triplets et +": undefined, "Gémellaire BCBA": "bichoriale", "Gémellaire MCBA": "monochoriale_biamniotique", "Gémellaire MCMA": "monochoriale_monoamniotique" }) },
  { var: "art_ivf_current", champs: ["o_concept"], lire: (c) => (OBSTETRICAL(c) ? table(c, "o_concept", "art_ivf_current", txt(c.d.o_concept), { "Spontanée": false, "Clomifène": false, "FIV / ICSI": true, "IAC / IAD": false }) : null) },
  { var: "bmi_booking", champs: ["imc"], lire: (c) => { if (!OBSTETRICAL(c)) return null; const n = clinicalNumber(txt(c.d.imc).replace(",", "."), 8, 150); return n == null ? null : { value: n, unit: "kg/m2" }; } },

  // ── Antécédents et terrain ──────────────────────────────────────────────────────────
  { var: "smoker", champs: ["tabac"], note: "« sevré » = pas fumeuse actuellement", lire: (c) => datee(table(c, "tabac", "smoker", socleValue(c.d, "tabac"), { oui: true, non: false, "sevré": false }), c.saisie, "anamnèse") },
  { var: "hypertension_known", champs: ["hta"], lire: (c) => datee(table(c, "hta", "hypertension_known", socleValue(c.d, "hta"), { oui: true, traite: true, non: false }), c.saisie, "anamnèse") },
  { var: "diabetes_pregestational_type", champs: ["diabete"], lire: (c) => table(c, "diabete", "diabetes_pregestational_type", socleValue(c.d, "diabete"), { t1: "type_1", t2: "type_2", non: undefined, gesta: undefined }) },
  { var: "postmenopausal", champs: ["g_meno"], lire: (c) => table(c, "g_meno", "postmenopausal", socleValue(c.d, "g_meno"), { oui: true, non: false, peri: false }) },
  { var: "rhd_negative", champs: ["o_grp"], lire: (c) => {
    const g = socleValue(c.d, "o_grp");
    if (!g || g === "Inconnu") return null;
    if (/^(A|B|AB|O)[+-]$/.test(g)) return { value: g.endsWith("-") };
    c.ecarts.push({ var: "rhd_negative", champ: "o_grp", raison: `groupe « ${g} » non reconnu` });
    return null;
  } },
  { var: "vte_previous_major_surgery", champs: ["o_atcd_vte", "o_vte_atcd_type"], lire: (c) => {
    const a = clinicalBoolean(txt(c.d.o_atcd_vte));
    if (a == null) return null;
    if (!a) return { value: false };
    const t = txt(c.d.o_vte_atcd_type);
    return t === "chirurgie" ? { value: true } : t === "autre" ? { value: false } : null;
  } },
  { var: "vte_previous_non_surgical", champs: ["o_atcd_vte", "o_vte_atcd_type"], lire: (c) => {
    const a = clinicalBoolean(txt(c.d.o_atcd_vte));
    if (a == null) return null;
    if (!a) return { value: false };
    const t = txt(c.d.o_vte_atcd_type);
    return t === "autre" ? { value: true } : t === "chirurgie" ? { value: false } : null;
  } },
  { var: "thrombophilia_high_risk", champs: ["o_thrombophilie"], lire: (c) => table(c, "o_thrombophilie", "thrombophilia_high_risk", txt(c.d.o_thrombophilie), { haute: true, basse: false, non: false }) },
  { var: "thrombophilia_low_risk", champs: ["o_thrombophilie"], lire: (c) => table(c, "o_thrombophilie", "thrombophilia_low_risk", txt(c.d.o_thrombophilie), { basse: true, haute: false, non: false }) },
  { var: "gross_varicose_veins", champs: ["o_vte_varices"], lire: (c) => oui(c, "o_vte_varices", "gross_varicose_veins") },
  { var: "medical_comorbidity_vte", champs: ["o_vte_comorbidites"], lire: (c) => oui(c, "o_vte_comorbidites", "medical_comorbidity_vte") },
  { var: "hyperemesis", champs: ["o_hyperemese"], lire: (c) => oui(c, "o_hyperemese", "hyperemesis") },
  { var: "ohss", champs: ["o_sho_actuel"], lire: (c) => oui(c, "o_sho_actuel", "ohss") },

  // ── Consultation (validité courte : datées de la sauvegarde du dossier) ─────────────
  { var: "sbp", champs: ["o_ta", "ec_ta"], lire: (c) => mesure(c, "sbp", "sbp") },
  { var: "dbp", champs: ["o_ta", "ec_ta"], lire: (c) => mesure(c, "dbp", "dbp") },
  { var: "weight_kg", champs: ["ec_poids", "o_poids"], lire: (c) => nombre(c, "weight_kg", null, ["ec_poids", "o_poids"], "kg", 20, 400) },
  { var: "height_cm", champs: ["ec_taille"], lire: (c) => { const n = clinicalNumber(txt(c.d.ec_taille).replace(",", "."), 100, 250); return n == null ? null : { value: n, unit: "cm" }; } },
  { var: "heart_rate", champs: ["ec_pouls"], lire: (c) => nombre(c, "heart_rate", null, ["ec_pouls"], "bpm", 20, 250) },
  { var: "temperature_c", champs: ["ec_temp"], lire: (c) => nombre(c, "temperature_c", null, ["ec_temp"], "°C", 30, 45) },
  { var: "urine_dipstick_protein", champs: ["o_bandelette"], lire: (c) => datee(table(c, "o_bandelette", "urine_dipstick_protein", txt(c.d.o_bandelette), { Neg: "negative", Traces: "trace", "1+": "1+", "2+": "2+", "3+": "3+" }), c.saisie, "bandelette (date de sauvegarde du dossier)") },
  { var: "headache_or_visual_changes", champs: ["o_cephalees"], lire: (c) => datee(oui(c, "o_cephalees", "headache_or_visual_changes"), c.saisie, "consultation") },
  { var: "chest_pain_or_dyspnoea", champs: ["o_thorax_dyspnee"], lire: (c) => datee(oui(c, "o_thorax_dyspnee", "chest_pain_or_dyspnoea"), c.saisie, "consultation") },
  { var: "vaginal_bleeding_with_abdominal_pain", champs: ["o_saignement_douleur"], lire: (c) => datee(oui(c, "o_saignement_douleur", "vaginal_bleeding_with_abdominal_pain"), c.saisie, "consultation") },

  // ── Biologie et échographie (examens datés d'abord) ─────────────────────────────────
  { var: "haemoglobin", champs: ["examens.hb", "o_hb", "bio_hb"], lire: (c) => mesure(c, "hb", "haemoglobin") },
  { var: "ogtt_75g_fasting", champs: ["examens.hgpo0"], note: "seulement l'examen daté « HGPO à jeun » : la glycémie à jeun isolée n'est pas une HGPO",
    lire: (c) => { const e = examen(c, "hgpo0"); return e ? nombreBrut(c, "ogtt_75g_fasting", e, "g/L") : null; } },
  { var: "ogtt_75g_1h", champs: ["examens.hgpo1", "o_hgpo_t1", "bio_hgpo1"], lire: (c) => nombre(c, "ogtt_75g_1h", "hgpo1", ["o_hgpo_t1", "bio_hgpo1"], "g/L", 0.1, 10) },
  { var: "ogtt_75g_2h", champs: ["examens.hgpo2", "o_hgpo_t2", "bio_hgpo2"], lire: (c) => nombre(c, "ogtt_75g_2h", "hgpo2", ["o_hgpo_t2", "bio_hgpo2"], "g/L", 0.1, 10) },
  { var: "ogtt_75g_ga_completed_weeks", champs: ["examens.hgpo0/1/2", "o_terme_obst"], lire: (c) => {
    const e = examen(c, "hgpo2") ?? examen(c, "hgpo1") ?? examen(c, "hgpo0");
    const o = c.d.o_terme_obst?.dateOrigineSA;
    const t = e && o ? termeA(o, e.e.date) : null;
    return t ? { value: t.sa, unit: "weeks", observed_at: e!.e.date, source: `examen ${e!.e.id}` } : null;
  } },
  { var: "plasma_glucose_fasting", champs: ["examens.gly", "o_gly", "bio_gly"], lire: (c) => nombre(c, "plasma_glucose_fasting", "gly", ["bio_gly", "o_gly"], "g/L", 0.1, 10) },
  { var: "cervical_length_mm", champs: ["examens.col", "o_col", "t2_col"], lire: (c) => mesure(c, "cervical_length", "cervical_length_mm") },
  { var: "tsh_mu_l", champs: ["examens.tsh", "bio_tsh"], lire: (c) => nombre(c, "tsh_mu_l", "tsh", ["bio_tsh"], "mU/L", 0, 200) },
  { var: "amh", champs: ["examens.amh", "i_amh_ngml", "bio_amh"], lire: (c) => nombre(c, "amh", "amh", ["i_amh_ngml", "bio_amh"], "ng/mL", 0, 40) },
  { var: "afc", champs: ["i_cfa"], lire: (c) => { const n = clinicalInteger(txt(c.d.i_cfa), 0, 150); return n == null ? null : { value: n, observed_at: c.saisie, source: "champ i_cfa (date de sauvegarde du dossier)" }; } },
  { var: "toxoplasma_status", champs: ["examens.toxo", "o_toxo"], note: "« infection active (IgM+) » n'est pas une séroconversion établie : non transmise",
    lire: (c) => {
      const e = examen(c, "toxo");
      const v = e ? e.raw : socleValue(c.d, "o_toxo");
      return datee(table(c, "o_toxo", "toxoplasma_status", v, { Immune: "immune", "Non immune": "non_immune", "Infection active (IgM+)": undefined }, ["Inconnu"]), e ? e.e.date : c.saisie, e ? `examen ${e.e.id}` : "socle");
    } },
  { var: "hiv_positive", champs: ["examens.vih", "o_vih"], lire: (c) => serologie(c, "vih", "o_vih", "hiv_positive") },
  { var: "hbsag_positive", champs: ["examens.hbs", "o_hbv"], lire: (c) => serologie(c, "hbs", "o_hbv", "hbsag_positive") },
  { var: "syphilis_serology_positive", champs: ["examens.syphilis", "bio_syphilis"], lire: (c) => serologie(c, "syphilis", "bio_syphilis", "syphilis_serology_positive") },
  { var: "serum_hcg", champs: ["examens.bhcg"], note: "tous les dosages datés validés (le moteur calcule la variation à 48 h)",
    lire: (c) => {
      const out: Lecture[] = [];
      for (const e of ((c.d.examens ?? []) as ExamEntry[]).filter((x) => !vide(x.values?.bhcg) && x.date <= c.asOf).sort((a, b) => a.date.localeCompare(b.date))) {
        if (e.origin === "import" && !e.valideLe) { c.ecarts.push({ var: "serum_hcg", champ: `examen ${e.id}`, raison: "examen importé non validé : non transmis" }); continue; }
        const n = clinicalNumber(String(e.values.bhcg).replace(/\s/g, "").replace(",", "."), 0, 1e7);
        if (n == null) { c.ecarts.push({ var: "serum_hcg", champ: `examen ${e.id}`, raison: `valeur « ${e.values.bhcg} » illisible ou hors bornes` }); continue; }
        out.push({ value: n, unit: "IU/L", observed_at: e.date, source: `examen ${e.id}` });
      }
      return out;
    } },
];

/**
 * Données saisies au poste (liste fermée de /api/rules/evaluate) → variables du moteur, seulement quand le sens est le
 * même. « Travail établi » et « HTA gravidique » n'ont pas d'équivalent exact dans le moteur : non transmises.
 */
export const POSTE_VERS_MOTEUR: Record<string, string> = {
  pregnancy_unknown_location: "pregnancy_unknown_location",
  haemodynamic_instability: "haemodynamically_unstable",
};

function nombreBrut(c: Ctx, varId: string, e: { e: ExamEntry; raw: string }, unit: string): Lecture {
  const n = clinicalNumber(e.raw.replace(",", "."), 0.1, 10);
  if (n == null) { c.ecarts.push({ var: varId, champ: `examen ${e.e.id}`, raison: `valeur « ${e.raw} » illisible ou hors bornes` }); return null; }
  return { value: n, unit, observed_at: e.e.date, source: `examen ${e.e.id}` };
}

function serologie(c: Ctx, cle: string, champ: keyof PatientSnapshot & string, varId: string): Lecture {
  const e = examen(c, cle);
  const v = e ? e.raw : txt(c.d[champ]);
  const l = table(c, champ, varId, v, SEROLOGIE, ["nd"]);
  return l ? { ...l, ...(e ? { observed_at: e.e.date, source: `examen ${e.e.id}` } : { source: `champ ${champ}` }) } : null;
}

/** Cas du moteur à partir du dossier. Fonction pure : n'écrit rien, n'envoie rien. */
export function casDepuisDossier(
  d: PatientSnapshot,
  opts: { asOf?: string; now?: Date; poste?: Record<string, { value: boolean }> } = {},
): { cas: MoteurCase; ecarts: EcartAdaptateur[]; anomalies: string[] } {
  // Un résultat importé non validé n'est jamais transmis, même s'il a été recopié dans un champ (dossiers anciens).
  d = sansResultatsNonValides(d);
  const asOf = (opts.asOf ?? (opts.now ?? new Date()).toISOString()).slice(0, 10);
  const saisieBrute = (d.updatedAt ?? d.lastSaved ?? "").slice(0, 10);
  const saisie = /^\d{4}-\d{2}-\d{2}$/.test(saisieBrute) && saisieBrute <= asOf ? saisieBrute : asOf;
  const snap = buildFactSnapshot(d, { asOf, now: opts.now });
  const ctx: Ctx = { d, asOf, saisie, facts: snap.facts, ecarts: [] };
  const observations: MoteurObservation[] = [];
  for (const m of CORRESPONDANCES) {
    let lus: Lecture | Lecture[];
    try {
      lus = m.lire(ctx);
    } catch {
      ctx.ecarts.push({ var: m.var, champ: m.champs.join("/"), raison: "lecture impossible" });
      continue;
    }
    for (const l of Array.isArray(lus) ? lus : [lus]) {
      if (l && l.value !== undefined && l.value !== null) {
        // D8 : un champ plat (source « champ … ») est daté par la sauvegarde du dossier, pas par la mesure.
        const approx = typeof l.source === "string" && l.source.startsWith("champ ");
        observations.push({ var: m.var, ...l, ...(approx ? { date_approximate: true } : {}) });
      }
    }
  }
  // Signes d'urgence du dossier : réponse datée de sa saisie (le moteur applique la durée de validité de 1 jour).
  for (const s of SIGNES_URGENCE) {
    const r = d.ec_signes_urgence?.[s.id];
    if (!r || (r.v !== "oui" && r.v !== "non") || !/^\d{4}-\d{2}-\d{2}/.test(r.le) || jourDe(r.le) > asOf) continue;
    observations.push({ var: s.id, value: r.v === "oui", observed_at: jourDe(r.le), source: "signe d'urgence saisi au dossier" });
  }
  // Situations cliniques retenues : réponse datée de sa saisie ; le moteur applique la durée de validité de la variable.
  for (const [id, r] of Object.entries(d.ec_situations ?? {})) {
    const s = SITUATION_PAR_ID.get(id);
    if (!s || !r || !valeurAdmise(s, r.v) || !/^\d{4}-\d{2}-\d{2}/.test(r.le) || jourDe(r.le) > asOf) continue;
    // Saisie au poste prioritaire pour la même variable (grossesse de localisation indéterminée) : pas de doublon.
    if (Object.entries(POSTE_VERS_MOTEUR).some(([fait, v]) => v === id && typeof opts.poste?.[fait]?.value === "boolean")) continue;
    observations.push({ var: id, value: s.type === "booleen" ? r.v === "oui" : r.v, observed_at: jourDe(r.le), source: "situation clinique saisie au dossier" });
  }
  for (const [fait, saisie] of Object.entries(opts.poste ?? {})) {
    const v = POSTE_VERS_MOTEUR[fait];
    if (v && typeof saisie?.value === "boolean") observations.push({ var: v, value: saisie.value, observed_at: asOf, source: "saisie au poste" });
  }
  return {
    cas: { patient_ref: d.id, reference_date: asOf, observations },
    ecarts: ctx.ecarts,
    // Anomalies déjà détectées par la lecture des mesures (PA en cmHg, unité ambiguë…) : à afficher avec l'évaluation.
    anomalies: snap.issues.map((i) => i.message),
  };
}
