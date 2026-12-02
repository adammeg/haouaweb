import { NextResponse } from "next/server";
import { dbError } from "@/lib/api/error-response";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { lireJournal } from "@/lib/db/workflow-repository";

export const dynamic = "force-dynamic";

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

/**
 * GET /api/workflow/journal?patientId=… : journal d'audit d'une patiente (phase 4, incrément 2), en lecture seule.
 * Réservé au médecin : la secrétaire n'y a pas accès. Rien du contenu n'est journalisé côté serveur.
 */
export async function GET(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);
  const patientId = new URL(req.url).searchParams.get("patientId") ?? "";
  if (!/^[\w-]{1,80}$/.test(patientId)) return withCors(jsonError("bad_patient", 400), req);
  try {
    const entrees = await lireJournal(auth.doctor.sub, patientId);
    return withCors(NextResponse.json({ entrees }), req);
  } catch (e) {
    return withCors(dbError("workflow.journal.GET", e), req);
  }
}
