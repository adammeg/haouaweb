import { NextResponse } from "next/server";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { dbError } from "@/lib/api/error-response";
import { getEvaluation, saveAcknowledgment } from "@/lib/db/rules-repository";

export const dynamic = "force-dynamic";

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

/**
 * POST /api/rules/acknowledge
 * Body : { evaluationId: string, alertKey: string, note?: string }
 * Accusé de lecture d'une alerte critique d'une évaluation journalisée du médecin connecté (écriture unique).
 */
export async function POST(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);
  const body = (await req.json().catch(() => null)) as { evaluationId?: unknown; alertKey?: unknown; note?: unknown } | null;
  if (!body || typeof body.evaluationId !== "string" || typeof body.alertKey !== "string") return withCors(jsonError("invalid_body", 400), req);
  const doctorId = auth.doctor.doctorId ?? auth.doctor.sub;
  try {
    const rec = await getEvaluation(doctorId, body.evaluationId);
    if (!rec) return withCors(jsonError("evaluation_not_found", 404), req);
    const alert = rec.alerts.find((a) => a.key === body.alertKey);
    if (!alert) return withCors(jsonError("alert_not_found", 404), req);
    if (!alert.requiresAcknowledgment) return withCors(jsonError("no_acknowledgment_required", 400), req);
    const ack = {
      alertKey: alert.key,
      evaluationId: rec._id,
      by: auth.doctor.sub,
      at: new Date().toISOString(),
      ...(typeof body.note === "string" && body.note.trim() ? { note: body.note.trim().slice(0, 500) } : {}),
    };
    await saveAcknowledgment(doctorId, ack);
    return withCors(NextResponse.json({ ok: true, acknowledgment: ack }), req);
  } catch (e) {
    return withCors(dbError("rules.acknowledge", e), req);
  }
}
