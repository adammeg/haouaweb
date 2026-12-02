/**
 * Journal d'audit des décisions (phase 4, incrément 2). Les décisions datées du dossier deviennent des entrées de
 * `journal_audit` à identifiant stable, écrites une seule fois et jamais modifiées (comme les doubles vérifications
 * PMA). Rien n'est ajouté au dossier : les dates existent déjà (clôtures, annulation, consentements).
 * Les créations et modifications champ par champ du dossier et de l'épisode sont déjà journalisées par la double
 * écriture (`synchroniserWorkflow`).
 */
import type { PatientSnapshot } from "@/types/domain";
import type { ActionAudit, EntreeAudit } from "./types";
import { panelById } from "@/lib/dossier/examens";
import { motifGyn } from "./gyn-episodes";

export type EntreeJournal = EntreeAudit & { _id: string };

const ISSUES_PMA: Record<string, string> = {
  grossesse: "grossesse",
  pas_de_grossesse: "pas de grossesse",
  sans_transfert: "pas de transfert",
  annule: "cycle annulé",
  abandon: "abandon",
};

/** Décisions datées du dossier, en entrées d'audit (l'acteur est celui de la session qui les enregistre). */
export function decisionsAudit(doctorId: string, d: PatientSnapshot): EntreeJournal[] {
  const out: EntreeJournal[] = [];
  const acteur = { doctorId };
  const patient = { type: "patient" as const, id: `${doctorId}:${d.id}` };
  const c = d.o_episode_cloture;
  if (c?.date) {
    out.push({
      _id: `audit-cloture-grossesse-${d.id}-${c.date}`,
      at: c.le || c.date,
      acteur,
      action: "cloture",
      entite: patient,
      patientId: d.id,
      changements: [
        { champ: "grossesse.cloture", avant: null, apres: c.date },
        { champ: "grossesse.issue", avant: null, apres: c.issue },
      ],
      ...(c.resume ? { motif: c.resume } : {}),
    });
  }
  for (const g of d.g_episodes ?? []) {
    if (!g.closLe) continue;
    out.push({
      _id: `audit-cloture-gyn-${d.id}-${g.motif}-${g.ouvertLe}`,
      at: g.closLe,
      acteur,
      action: "cloture",
      entite: patient,
      patientId: d.id,
      changements: [
        { champ: "gynecologie.motif", avant: null, apres: g.motif },
        { champ: "gynecologie.cloture", avant: null, apres: g.closLe },
      ],
      ...(g.resolution ? { motif: g.resolution } : {}),
    });
  }
  for (const cy of d.pma_cycles ?? []) {
    const ep = { type: "episode" as const, id: `ep-${d.id}-pma-${cy.id}` };
    if (cy.consentementsSignesLe) {
      out.push({
        _id: `audit-consentements-${cy.id}`,
        at: cy.consentementsSignesLe,
        acteur,
        action: "decision",
        entite: ep,
        patientId: d.id,
        changements: [{ champ: "pma.consentements_signes", avant: null, apres: cy.consentementsSignesLe }],
      });
    }
    if (cy.closLe && cy.issue) {
      out.push({
        _id: `audit-cloture-${cy.id}`,
        at: cy.closLe,
        acteur,
        action: "cloture",
        entite: ep,
        patientId: d.id,
        changements: [
          { champ: "pma.cloture", avant: null, apres: cy.closLe },
          { champ: "pma.issue", avant: null, apres: cy.issue.code },
        ],
        ...(cy.issue.resume ? { motif: cy.issue.resume } : {}),
      });
    }
  }
  for (const e of d.examens ?? []) {
    if (e.origin !== "import" || !e.valideLe) continue;
    out.push({
      _id: `audit-validation-${e.id}-${e.valideLe}`,
      at: e.valideLe,
      acteur,
      action: "decision",
      entite: patient,
      patientId: d.id,
      changements: [{ champ: "examen.valide", avant: `${e.kind}:${e.panel ?? ""}:${e.date}`, apres: e.validePar ?? null }],
    });
  }
  for (const p of d.examensPrescrits ?? []) {
    if (!p.annuleLe) continue;
    out.push({
      _id: `audit-annulation-${p.id}`,
      at: p.annuleLe,
      acteur,
      action: "decision",
      entite: patient,
      patientId: d.id,
      changements: [{ champ: "prescription.annulee", avant: `${p.kind}:${p.panel}`, apres: p.annuleLe }],
    });
  }
  return out;
}

export const LIBELLES_ACTIONS: Record<ActionAudit, string> = {
  creation: "Création",
  modification: "Modification",
  cloture: "Clôture",
  decision: "Décision",
  verification_identite: "Double vérification",
  consultation_sensible: "Consultation d'une donnée sensible",
};

const court = (v: unknown): string => {
  if (v == null || v === "") return "vide";
  if (Array.isArray(v)) return v.map(court).join(", ");
  if (typeof v === "object") {
    const o = v as Record<string, unknown>;
    return "v" in o ? court(o.v) : JSON.stringify(v);
  }
  const s = String(v);
  return s.length > 80 ? `${s.slice(0, 77)}…` : s;
};

const CHAMPS_DECISIONS: Record<string, string> = {
  "grossesse.cloture": "Grossesse close le",
  "grossesse.issue": "Issue de la grossesse",
  "gynecologie.motif": "Motif",
  "gynecologie.cloture": "Épisode clos le",
  "pma.cloture": "Cycle clos le",
  "pma.consentements_signes": "Consentements signés le",
};
const dateFr = (v: unknown) => {
  const s = String(v ?? "");
  if (!/^\d{4}-\d{2}-\d{2}/.test(s)) return court(v);
  const t = new Date(`${s.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? s : t.toLocaleDateString("fr-FR");
};

/** Résumé lisible d'une entrée : une ligne par changement. */
export function lignesEntree(e: Pick<EntreeAudit, "changements">): string[] {
  return e.changements.map(({ champ, avant, apres }) => {
    if (champ === "pma.issue") return `Issue du cycle : ${ISSUES_PMA[String(apres)] ?? court(apres)}`;
    if (champ === "examen.valide") {
      const [, panel, date] = String(avant).split(":");
      return `Valeurs importées validées : ${panelById(panel)?.label ?? "examen"} du ${dateFr(date)}${apres ? ` (${court(apres)})` : ""}`;
    }
    if (champ === "prescription.annulee") {
      const panel = String(avant).split(":")[1] ?? "";
      return `Prescription annulée : ${panelById(panel)?.label ?? panel}`;
    }
    if (champ === "gynecologie.motif") return `Motif : ${motifGyn(String(apres))?.libelle ?? court(apres)}`;
    if (champ === "grossesse.issue") return `${CHAMPS_DECISIONS[champ]} : ${court(apres)}`;
    if (champ in CHAMPS_DECISIONS) return `${CHAMPS_DECISIONS[champ]} ${dateFr(apres)}`;
    return avant == null ? `${champ} : ${court(apres)}` : `${champ} : ${court(avant)} → ${court(apres)}`;
  });
}
