/**
 * Accouchement (§ 6.10) : listes de valeurs, durées calculées, validation vers l'anamnèse commune et facteurs postnatals
 * du score de thrombose (RCOG GTG 37a, annexe I amendée). Schéma validé par le médecin le 29/11/2026.
 * Sources des définitions : NICE NG235 1.12.3 (degrés de lésion périnéale), 1.11.1 (Apgar à 1 et 5 min).
 */
import type { Accouchement, PatientSnapshot } from "@/types/domain";
import { applySocleEvent } from "@/lib/dossier/socle";

type Opt = { value: string; label: string };
const o = (pairs: [string, string][]): Opt[] => pairs.map(([value, label]) => ({ value, label }));

export const OPTIONS_ACCOUCHEMENT = {
  modeEntree: o([["spontane", "Travail spontané"], ["declenche", "Déclenchement"], ["cesarienne_avant_travail", "Césarienne avant travail"]]),
  liquide: o([["clair", "Clair"], ["teinte", "Teinté"], ["meconial", "Méconial"], ["sanglant", "Sanglant"]]),
  analgesie: o([["aucune", "Aucune"], ["peridurale", "Péridurale"], ["rachi", "Rachianesthésie"], ["generale", "Anesthésie générale"], ["autre", "Autre"]]),
  mode: o([["vb_spontanee", "Voie basse spontanée"], ["ventouse", "Ventouse"], ["forceps", "Forceps"], ["spatules", "Spatules"],
    ["cesarienne_travail", "Césarienne pendant le travail"], ["cesarienne_avant_travail", "Césarienne avant travail"]]),
  niveauExtraction: o([["basse", "Partie basse"], ["medio_pelvienne", "Médio-pelvienne"]]),
  delivrance: o([["naturelle", "Naturelle"], ["artificielle", "Artificielle"]]),
  perteMesuree: o([["mesuree", "Mesurée"], ["estimee", "Estimée"]]),
  /** NICE NG235 1.12.3 : 1er degré peau ; 2e muscles du périnée ; 3a < 50 % du sphincter externe ; 3b > 50 % ; 3c sphincter interne ; 4e muqueuse anale ou rectale. */
  perinee: o([["intact", "Intact"], ["d1", "1er degré"], ["d2", "2e degré"], ["d3a", "3e degré (3a)"], ["d3b", "3e degré (3b)"], ["d3c", "3e degré (3c)"], ["d4", "4e degré"]]),
  sexe: o([["F", "Fille"], ["M", "Garçon"], ["indetermine", "Indéterminé"]]),
  transfert: o([["non", "Non"], ["neonatologie", "Néonatologie"], ["reanimation", "Réanimation néonatale"]]),
  complicationsMaternelles: o([["hpp", "Hémorragie du post-partum"], ["transfusion", "Transfusion"], ["hysterectomie", "Hystérectomie"], ["eclampsie", "Éclampsie"],
    ["infection", "Infection, fièvre"], ["thrombose", "Thrombose"], ["reanimation", "Réanimation maternelle"]]),
  complicationsNeonatales: o([["detresse", "Détresse respiratoire"], ["infection", "Infection"], ["hypoglycemie", "Hypoglycémie"], ["traumatisme", "Traumatisme obstétrical"],
    ["anoxie", "Asphyxie, encéphalopathie"], ["malformation", "Malformation"]]),
};

export const SOURCE_PERINEE = { ragId: "NICE-NG235-2026-1.12.3", source: "NICE NG235, 1.12.3" };
export const SOURCE_APGAR = { ragId: "NICE-NG235-2026-1.11.1", source: "NICE NG235, 1.11.1 (Apgar à 1 et 5 min ; 10 min ajouté par le cahier des charges)" };

const heures = (a?: string, b?: string) => {
  const x = a ? Date.parse(a) : NaN, y = b ? Date.parse(b) : NaN;
  return Number.isFinite(x) && Number.isFinite(y) && y >= x ? (y - x) / 3600e3 : null;
};

/** Durées calculées (heures) ; aucune n'est saisie. */
export function dureesAccouchement(a: Accouchement) {
  return {
    travail: heures(a.debutTravail, a.naissance),
    premiereEtape: heures(a.debutTravail, a.dilatationComplete),
    deuxiemeEtape: heures(a.dilatationComplete, a.naissance),
    effortsExpulsifs: heures(a.debutEfforts, a.naissance),
    delivrance: heures(a.naissance, a.delivranceHeure),
  };
}

/** Terme (SA décimales) à la naissance, depuis la date d'origine retenue (o_ddr). */
export function termeNaissance(d: PatientSnapshot, a: Accouchement): number | null {
  const x = d.o_ddr ? Date.parse(d.o_ddr) : NaN, y = a.naissance ? Date.parse(a.naissance) : NaN;
  return Number.isFinite(x) && Number.isFinite(y) ? (y - x) / (7 * 864e5) : null;
}

const CESARIENNES = ["cesarienne_travail", "cesarienne_avant_travail"];

/** Validation : met à jour l'anamnèse commune une seule fois (G/P, césariennes et indication, date du dernier accouchement). */
export function validerAccouchement(d: PatientSnapshot, at = new Date()): Partial<PatientSnapshot> | null {
  const a = d.o_accouchement;
  if (!a?.naissance || !a.mode || a.valideLe) return null;
  const sa = termeNaissance(d, a);
  const voie = CESARIENNES.includes(a.mode) ? "césarienne" : "voie basse";
  const patch = applySocleEvent(d, "accouchement", {
    date: a.naissance.slice(0, 10),
    terme: sa != null ? String(Math.floor(sa)) : undefined,
    voie,
    text: [OPTIONS_ACCOUCHEMENT.mode.find((m) => m.value === a.mode)?.label, a.indication].filter(Boolean).join(", "),
  }, at);
  return { ...patch, o_date_dernier_acc: a.naissance.slice(0, 10), o_accouchement: { ...a, valideLe: at.toISOString() } };
}

/**
 * Facteurs postnatals de l'annexe I amendée du RCOG tirés de l'accouchement (identifiants de FACTEURS_VTE).
 * `null` : accouchement non renseigné.
 */
export function facteursPostnatalsVte(d: PatientSnapshot): string[] | null {
  const a = d.o_accouchement;
  if (!a?.naissance || !a.mode) return null;
  const f: string[] = [];
  if (a.mode === "cesarienne_travail") f.push("cesarienne_travail");
  if (a.mode === "cesarienne_avant_travail") f.push("cesarienne_programmee");
  if (["ventouse", "forceps", "spatules"].includes(a.mode) && (a.niveauExtraction === "medio_pelvienne" || a.rotation === "oui")) f.push("extraction_instrumentale");
  const t = heures(a.debutTravail, a.naissance);
  if (t != null && t > 24) f.push("travail_prolonge");
  const perte = Number((a.perteSanguineMl ?? "").replace(",", "."));
  if ((Number.isFinite(perte) && perte > 1000) || a.transfusion === "oui") f.push("hpp");
  const sa = termeNaissance(d, a);
  if (sa != null && sa < 37) f.push("premature");
  if ((a.nouveauNes ?? []).some((n) => n.mortNe === "oui")) f.push("mort_foetale");
  return f;
}
