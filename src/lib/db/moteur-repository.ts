/**
 * Accusés de lecture des alertes du moteur clinique Python (phase 4). Collection en ajout seul `moteur_acknowledgments`,
 * sous l'identifiant du médecin (même cloisonnement que le dossier). Aucune valeur clinique : identifiants d'alerte, de
 * règle et du dossier, empreinte de l'évaluation, auteur et date. Index recommandé : `{ doctorId: 1, patientId: 1 }`.
 */
import { getDb } from "./mongo";

export type AccuseMoteur = { _id: string; doctorId: string; patientId: string; alertId: string; ruleId: string; assessmentSha256: string; by: string; at: string; note?: string };

export async function saveAccuseMoteur(a: AccuseMoteur): Promise<AccuseMoteur> {
  const db = await getDb();
  await db.collection<AccuseMoteur>("moteur_acknowledgments").updateOne({ _id: a._id }, { $setOnInsert: a }, { upsert: true });
  return (await db.collection<AccuseMoteur>("moteur_acknowledgments").findOne({ _id: a._id })) ?? a;
}

export async function listAccusesMoteur(doctorId: string, patientId: string): Promise<AccuseMoteur[]> {
  const db = await getDb();
  return db.collection<AccuseMoteur>("moteur_acknowledgments").find({ doctorId, patientId }).toArray();
}
