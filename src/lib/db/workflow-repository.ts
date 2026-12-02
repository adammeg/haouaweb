/**
 * Double écriture vers les collections du workflow par épisodes (refonte, phase 1A).
 * - Lecture inchangée : le document `workspaces` reste la source ; il n'est jamais modifié ici.
 * - Seuls les dossiers dont l'empreinte a changé sont réécrits.
 * - Chaque création ou modification est consignée dans `journal_audit` (collection en ajout seul).
 * - Retour arrière : supprimer les collections patients, episodes, episode_evenements, couples, journal_audit.
 */
import type { Db } from "mongodb";
import { getDb } from "./mongo";
import type { WorkspacePersisted } from "./workspace-repository";
import { deriver, differences } from "@/lib/workflow/derive";
import type { EntreeAudit } from "@/lib/workflow/types";

export type BilanSynchro = { dossiers: number; inchanges: number; ecrits: number; evenements: number; audit: number };

type DocPatient = { _id: string; doctorId: string; patientId: string; socle?: Record<string, never>; version?: number; empreinte?: string };

const idPatient = (doctorId: string, patientId: string) => `${doctorId}:${patientId}`;

/**
 * Synchronise les dossiers d'un médecin. `simulation` : calcule tout, n'écrit rien (script de reprise).
 */
export async function synchroniserWorkflow(
  doctorId: string,
  workspace: Pick<WorkspacePersisted, "patientsByUser" | "historyByUser">,
  acteur: EntreeAudit["acteur"],
  options: { simulation?: boolean; db?: Db } = {},
): Promise<BilanSynchro> {
  const db = options.db ?? (await getDb());
  const bilan: BilanSynchro = { dossiers: 0, inchanges: 0, ecrits: 0, evenements: 0, audit: 0 };
  const existants = new Map(
    (await db
      .collection<DocPatient>("patients")
      .find({ doctorId }, { projection: { _id: 1, patientId: 1, empreinte: 1 } })
      .toArray()).map((p) => [p.patientId, p.empreinte]),
  );
  const now = new Date().toISOString();
  for (const [userId, patients] of Object.entries(workspace.patientsByUser ?? {})) {
    for (const dossier of Object.values(patients ?? {})) {
      if (!dossier?.id) continue;
      bilan.dossiers++;
      const historique = workspace.historyByUser?.[userId]?.[dossier.id] ?? [];
      const r = deriver(doctorId, dossier, historique);
      if (existants.get(dossier.id) === r.empreinte) {
        bilan.inchanges++;
        continue;
      }
      const pid = idPatient(doctorId, dossier.id);
      const [ancienPatient, ancienEpisode] = await Promise.all([
        db.collection("patients").findOne({ _id: pid as never }),
        db.collection("episodes").findOne({ _id: r.episode._id as never }),
      ]);
      const audit: EntreeAudit[] = [];
      const diffSocle = differences(ancienPatient?.socle, r.patient.socle);
      if (!ancienPatient || diffSocle.length) {
        audit.push({ at: now, acteur, action: ancienPatient ? "modification" : "creation", entite: { type: "patient", id: pid }, patientId: dossier.id, changements: diffSocle });
      }
      const diffEpisode = differences(ancienEpisode?.donnees, r.episode.donnees);
      const termeChange = JSON.stringify(ancienEpisode?.terme?.dateOrigineSA ?? null) !== JSON.stringify(r.episode.terme?.dateOrigineSA ?? null);
      if (termeChange) diffEpisode.push({ champ: "terme.dateOrigineSA", avant: ancienEpisode?.terme?.dateOrigineSA ?? null, apres: r.episode.terme?.dateOrigineSA ?? null });
      if (!ancienEpisode || diffEpisode.length) {
        audit.push({ at: now, acteur, action: ancienEpisode ? "modification" : "creation", entite: { type: "episode", id: r.episode._id }, patientId: dossier.id, changements: diffEpisode });
      }
      bilan.ecrits++;
      bilan.evenements += r.evenements.length;
      bilan.audit += audit.length;
      if (options.simulation) continue;

      // Le terme garde son historique : une reprise ne réécrit pas un terme déjà modifié par le médecin.
      const terme = r.termeSource === "dossier"
        ? r.episode.terme
        : ancienEpisode?.terme && ancienEpisode.terme.historique?.some((h: { par: string }) => h.par !== "reprise")
          ? ancienEpisode.terme
          : r.episode.terme;
      await db.collection("patients").updateOne(
        { _id: pid as never },
        { $set: { ...r.patient, empreinte: r.empreinte }, $inc: { version: 1 } },
        { upsert: true },
      );
      const { _id: episodeId, ...episodeSansId } = r.episode;
      await db.collection("episodes").updateOne(
        { _id: episodeId as never },
        { $set: { ...episodeSansId, ...(terme ? { terme } : {}) }, $inc: { version: 1 } },
        { upsert: true },
      );
      if (r.evenements.length) {
        await db.collection("episode_evenements").bulkWrite(
          r.evenements.map(({ _id, ...e }) => ({
            updateOne: { filter: { _id: _id as never }, update: { $set: e, $inc: { version: 1 } }, upsert: true },
          })),
          { ordered: false },
        );
      }
      if (r.verifications?.length) {
        // Journal en ajout seul : une vérification n'est écrite qu'une fois (identifiant stable), jamais modifiée.
        await db.collection("journal_audit").bulkWrite(
          r.verifications.map(({ _id, ...v }) => ({ updateOne: { filter: { _id: _id as never }, update: { $setOnInsert: v }, upsert: true } })),
          { ordered: false },
        );
      }
      if (r.decisions?.length) {
        // Décisions datées (clôtures, annulations, consentements) : écrites une seule fois, avec l'acteur de la session.
        await db.collection("journal_audit").bulkWrite(
          r.decisions.map(({ _id, ...v }) => ({ updateOne: { filter: { _id: _id as never }, update: { $setOnInsert: { ...v, acteur } }, upsert: true } })),
          { ordered: false },
        );
      }
      if (r.couple) {
        const { _id: coupleId, ...coupleSansId } = r.couple;
        await db.collection("couples").updateOne({ _id: coupleId as never }, { $set: coupleSansId }, { upsert: true });
      }
      if (audit.length) await db.collection("journal_audit").insertMany(audit);
    }
  }
  return bilan;
}

/** Journal d'audit d'une patiente, du plus récent au plus ancien, limité aux entrées de ce médecin. */
export async function lireJournal(doctorId: string, patientId: string, limite = 200, db?: Db): Promise<EntreeAudit[]> {
  const base = db ?? (await getDb());
  const lignes = await base
    .collection("journal_audit")
    .find({ patientId, "acteur.doctorId": doctorId }, { projection: { _id: 0 } })
    .sort({ at: -1 })
    .limit(limite)
    .toArray();
  return lignes as unknown as EntreeAudit[];
}
