import { NextResponse } from "next/server";
import { withCors, optionsResponse } from "@/lib/api/cors";
import { jsonError, requireDoctor } from "@/lib/api/require-doctor";
import { loadClinicalBundle } from "@/lib/rag/clinical/store";
import { decrireExtraits, idsDemandes, indexerSources } from "@/lib/rag/extraits";
import { SEED_KB } from "@/lib/rag/knowledge-base";

export const dynamic = "force-dynamic";

export function OPTIONS(req: Request) {
  return optionsResponse(req);
}

let index: ReturnType<typeof indexerSources> | undefined;

function sources() {
  if (index) return index;
  let bundle = null;
  try {
    bundle = loadClinicalBundle();
  } catch (e) {
    console.error("[rag] base clinique indisponible pour les extraits :", (e as Error).message);
  }
  index = indexerSources(bundle, SEED_KB);
  return index;
}

/**
 * GET /api/rag/extraits?ids=a,b : fiches des extraits cités par l'analyse Hawae (société, document, page, grade…).
 * Lecture seule, sans donnée patiente ; réservé au médecin connecté. Approuvé le 01/12/2026.
 */
export async function GET(req: Request) {
  const auth = await requireDoctor(req);
  if (auth instanceof NextResponse) return withCors(auth, req);
  if (auth.doctor.role === "secretary") return withCors(jsonError("forbidden", 403), req);
  const ids = idsDemandes(new URL(req.url).searchParams.get("ids"));
  if (!ids.length) return withCors(jsonError("bad_ids", 400), req);
  const extraits = decrireExtraits(ids, sources());
  return withCors(NextResponse.json({ extraits }, { headers: { "Cache-Control": "private, max-age=3600" } }), req);
}
