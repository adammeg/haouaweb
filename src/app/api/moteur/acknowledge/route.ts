import { NextResponse } from "next/server";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { dbError } from "@/lib/api/error-response";
import { loadPatientForRules, RulesInputError } from "@/lib/rules/server";
import { affichageActif, evaluerPourAffichage } from "@/lib/moteur/affichage-serveur";
import { accuserReception } from "@/lib/moteur/client";
import { saveAccuseMoteur } from "@/lib/db/moteur-repository";

export const dynamic = "force-dynamic";

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

/**
 * POST /api/moteur/acknowledge — phase 4. Body : { patientId: string, alertId: string, note?: string }
 * Le serveur réévalue le dossier ENREGISTRÉ ; l'accusé n'est accepté que si la même alerte (même identifiant, donc mêmes
 * données) y figure : un brouillon non enregistré ne peut pas être acquitté. L'accusé est journalisé dans le moteur
 * (audit pseudonymisé) et dans `moteur_acknowledgments` (écriture unique).
 */
export async function POST(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);
  if (!affichageActif()) return withCors(jsonError("moteur_display_off", 404), req);
  const body = (await req.json().catch(() => null)) as { patientId?: unknown; alertId?: unknown; note?: unknown } | null;
  if (!body || typeof body.patientId !== "string" || typeof body.alertId !== "string" || body.alertId.length > 200) return withCors(jsonError("invalid_body", 400), req);
  const doctorId = auth.doctor.doctorId ?? auth.doctor.sub;
  try {
    const { patient } = await loadPatientForRules(doctorId, body.patientId);
    const r = await evaluerPourAffichage(patient);
    if (!r.ok) return withCors(NextResponse.json({ ok: false, erreur: r.erreur }, { status: 503 }), req);
    const alerte = r.vue.alertes.find((a) => a.id === body.alertId);
    if (!alerte) return withCors(jsonError("alert_not_in_saved_record", 409), req);
    await accuserReception(alerte.id);
    const at = new Date().toISOString();
    const accuse = await saveAccuseMoteur({
      _id: `${doctorId}:${patient.id}:${alerte.id}`, doctorId, patientId: patient.id, alertId: alerte.id, ruleId: alerte.regle,
      assessmentSha256: r.vue.empreinte, by: auth.doctor.sub, at,
      ...(typeof body.note === "string" && body.note.trim() ? { note: body.note.trim().slice(0, 500) } : {}),
    });
    return withCors(NextResponse.json({ ok: true, accuse: { alertId: accuse.alertId, at: accuse.at } }), req);
  } catch (e) {
    if (e instanceof RulesInputError) return withCors(jsonError(e.message, e.status), req);
    return withCors(dbError("moteur.acknowledge", e), req);
  }
}
