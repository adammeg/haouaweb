import { NextResponse, after } from "next/server";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { dbError } from "@/lib/api/error-response";
import { loadPatientForRules, parsePosteFacts, runClinicalRules, RulesInputError } from "@/lib/rules/server";
import type { EvaluationResult } from "@/lib/rules/types";
import { executerFantome, fantomeActif } from "@/lib/moteur/fantome-serveur";
import { saveReleveFantome } from "@/lib/db/shadow-repository";
import { affichageActif, evaluerPourAffichage } from "@/lib/moteur/affichage-serveur";
import type { PatientSnapshot } from "@/types/domain";

export const dynamic = "force-dynamic";

const MAX_BROUILLON = 400_000;

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

/**
 * POST /api/moteur/evaluate — affichage du moteur clinique Python (actif dès que le moteur est configuré ; HAWAEMD_ENGINE_DISPLAY=off le coupe).
 * Body : { patientId: string, brouillon?: PatientSnapshot, poste?: {...} }
 * Le dossier doit appartenir à l'espace du médecin (relu côté serveur). Si un brouillon est fourni (même identifiant),
 * c'est lui qui est évalué, pour un affichage en direct comme le moteur TypeScript ; un accusé de lecture, lui, ne
 * porte que sur le dossier ENREGISTRÉ (/api/moteur/acknowledge).
 * Réponse : { actif: false } si l'affichage est désactivé ; sinon { actif: true, ok, vue, anomalies, ecarts, source }
 * ou { actif: true, ok: false, erreur } (moteur indisponible : à afficher, jamais à taire).
 *
 * Variante mode fantôme : { patientId, fantome: true } → le dossier ENREGISTRÉ est évalué par les deux moteurs après la
 * réponse et comparé (`rules_shadow`), que l'affichage soit activé ou non. Le dossier l'envoie une fois par version
 * enregistrée de chaque dossier ouvert (c'était le rôle de /api/rules/evaluate, que plus aucun écran n'appelle).
 */
export async function POST(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);

  const texte = await req.text();
  if (texte.length > MAX_BROUILLON) return withCors(jsonError("body_too_large", 413), req);
  let body: { patientId?: unknown; brouillon?: unknown; poste?: unknown };
  try {
    body = JSON.parse(texte);
  } catch {
    return withCors(jsonError("bad_json", 400), req);
  }
  if (typeof body.patientId !== "string" || !body.patientId.trim() || body.patientId.length > 200) return withCors(jsonError("invalid_patient", 400), req);
  const doctorId = auth.doctor.doctorId ?? auth.doctor.sub;
  if ((body as { fantome?: unknown }).fantome === true) {
    if (!fantomeActif()) return withCors(NextResponse.json({ fantome: false }), req);
    try {
      const { patient, historique } = await loadPatientForRules(doctorId, body.patientId);
      let complet: EvaluationResult | null = null;
      runClinicalRules({ doctorId, patient, historique, observer: (full) => { complet = full; } });
      if (complet) {
        const ts: EvaluationResult = complet;
        after(() => executerFantome({ patient, ts, enregistrer: saveReleveFantome }).then(() => undefined));
      }
      return withCors(NextResponse.json({ fantome: true }), req);
    } catch (e) {
      if (e instanceof RulesInputError) return withCors(jsonError(e.message, e.status), req);
      return withCors(dbError("moteur.fantome", e), req);
    }
  }
  if (!affichageActif()) return withCors(NextResponse.json({ actif: false }), req);
  try {
    const poste = parsePosteFacts(body.poste);
    const { patient } = await loadPatientForRules(doctorId, body.patientId);
    const b = body.brouillon as PatientSnapshot | undefined;
    const brouillon = b && typeof b === "object" && !Array.isArray(b) && b.id === patient.id ? b : null;
    const r = await evaluerPourAffichage(brouillon ?? patient, { poste });
    if (!r.ok) return withCors(NextResponse.json({ actif: true, ok: false, erreur: r.erreur }), req);
    return withCors(NextResponse.json({ actif: true, ok: true, source: brouillon ? "brouillon" : "enregistre", vue: r.vue, anomalies: r.anomalies, ecarts: r.ecarts }), req);
  } catch (e) {
    if (e instanceof RulesInputError) return withCors(jsonError(e.message, e.status), req);
    return withCors(dbError("moteur.evaluate", e), req);
  }
}
