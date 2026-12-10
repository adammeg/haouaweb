import { NextResponse } from "next/server";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { dbError } from "@/lib/api/error-response";
import { saveEvaluation, toRecord } from "@/lib/db/rules-repository";
import { loadPatientForRules, parsePosteFacts, runClinicalRules, RulesInputError } from "@/lib/rules/server";

export const dynamic = "force-dynamic";

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

/**
 * POST /api/rules/evaluate
 * Body : { patientId: string, mode?: "production" | "review", detail?: "standard" | "academic",
 *          poste?: { haemodynamic_instability?: boolean, in_labour?: boolean, gestational_hypertension?: boolean } }
 * Le dossier est relu côté serveur (jamais pris du corps de la requête) ; seules trois données du poste, en liste
 * fermée, peuvent être ajoutées. L'évaluation est journalisée (`rules_evaluations`).
 * Utilisée par la section « Règles cliniques » (moteur de secours) pour l'accusé de lecture. Le mode fantôme est
 * déclenché par le dossier via /api/moteur/evaluate (une demande par version enregistrée), plus ici.
 */
export async function POST(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);

  let body: { patientId?: unknown; mode?: unknown; detail?: unknown; poste?: unknown };
  try {
    body = await req.json();
  } catch {
    return withCors(jsonError("bad_json", 400), req);
  }
  if (typeof body.patientId !== "string" || !body.patientId.trim() || body.patientId.length > 200) return withCors(jsonError("invalid_patient", 400), req);
  const mode = body.mode === "review" ? "review" : "production";
  const detail = body.detail === "academic" ? "academic" : "standard";

  const doctorId = auth.doctor.doctorId ?? auth.doctor.sub;
  let payload;
  try {
    const poste = parsePosteFacts(body.poste);
    const { patient, historique } = await loadPatientForRules(doctorId, body.patientId);
    payload = runClinicalRules({ doctorId, patient, historique, poste, mode, detail });
  } catch (e) {
    if (e instanceof RulesInputError) return withCors(jsonError(e.message, e.status), req);
    return withCors(dbError("rules.evaluate", e), req);
  }
  try {
    await saveEvaluation(toRecord(doctorId, body.patientId, payload.result));
  } catch (e) {
    // L'historique est un journal : son échec ne bloque pas l'affichage, mais il est signalé.
    console.error("[rules] journalisation de l'évaluation impossible :", (e as Error).message);
    return withCors(NextResponse.json({ ok: true, journalised: false, ...payload }), req);
  }
  return withCors(NextResponse.json({ ok: true, journalised: true, ...payload }), req);
}
