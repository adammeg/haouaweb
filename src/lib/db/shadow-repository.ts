/**
 * Relevés du mode fantôme (moteur clinique Python évalué en parallèle du moteur TypeScript, sans affichage).
 * Collection en ajout seul `rules_shadow`. Aucune identité ni valeur clinique : identifiants de règles, résultats
 * normalisés, identifiant de l'évaluation TypeScript. Retour arrière : supprimer la collection.
 * Index recommandé : `{ at: 1 }`.
 */
import { getDb } from "./mongo";
import type { ReleveFantome } from "@/lib/moteur/fantome";

export async function saveReleveFantome(r: ReleveFantome): Promise<void> {
  const db = await getDb();
  await db.collection<ReleveFantome>("rules_shadow").updateOne({ _id: r._id }, { $setOnInsert: r }, { upsert: true });
}

export async function listRelevesFantome(sinceIso: string, limit = 20_000): Promise<ReleveFantome[]> {
  const db = await getDb();
  return db.collection<ReleveFantome>("rules_shadow")
    .find({ at: { $gte: sinceIso } }, { projection: { evaluationId: 0 } })
    .sort({ at: -1 })
    .limit(limit)
    .toArray();
}
