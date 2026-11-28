/**
 * Reprise des dossiers existants dans les collections du workflow par épisodes (refonte, phase 1A).
 *
 *   node --import ./scripts/register-ts.mjs scripts/workflow-reprise.mjs            # simulation : n'écrit rien
 *   node --import ./scripts/register-ts.mjs scripts/workflow-reprise.mjs --ecrire   # écriture
 *
 * Idempotent : un dossier dont l'empreinte n'a pas changé n'est pas réécrit. Le document `workspaces` n'est jamais
 * modifié. Nécessite MONGODB_URI (et MONGODB_DB_NAME si besoin). N'affiche que des comptes, aucune donnée patiente.
 */
import { getDb } from "../src/lib/db/mongo.ts";
import { synchroniserWorkflow } from "../src/lib/db/workflow-repository.ts";

const ecrire = process.argv.includes("--ecrire");
const db = await getDb();
const total = { medecins: 0, dossiers: 0, inchanges: 0, ecrits: 0, evenements: 0, audit: 0, erreurs: 0 };
const cursor = db.collection("workspaces").find({}, { projection: { doctorId: 1, patientsByUser: 1, historyByUser: 1 } });
for await (const w of cursor) {
  total.medecins++;
  try {
    const b = await synchroniserWorkflow(w.doctorId, w, { doctorId: w.doctorId, role: "reprise" }, { simulation: !ecrire, db });
    for (const k of ["dossiers", "inchanges", "ecrits", "evenements", "audit"]) total[k] += b[k];
  } catch (e) {
    total.erreurs++;
    console.error(`[reprise] médecin n° ${total.medecins} : ${e.message}`);
  }
}
console.log(`${ecrire ? "ÉCRITURE" : "SIMULATION (rien n'est écrit)"} :`, JSON.stringify(total));
process.exit(total.erreurs ? 1 : 0);
