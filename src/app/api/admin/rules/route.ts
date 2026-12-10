import { NextResponse } from "next/server";
import { getSessionFromRequest } from "@/lib/auth/session";
import { isDoctorActive } from "@/lib/auth/require-active";
import { evaluationStats } from "@/lib/db/rules-repository";
import { rulesAdminReport } from "@/lib/rules/server";
import { listRelevesFantome } from "@/lib/db/shadow-repository";
import { PAIRES, synthese } from "@/lib/moteur/fantome";
import { fantomeActif } from "@/lib/moteur/fantome-serveur";

export const dynamic = "force-dynamic";

/**
 * GET /api/admin/rules — administrateur de la plateforme uniquement. LECTURE SEULE : le catalogue et les décisions
 * de gouvernance sont versionnés avec le code ; aucune route ne modifie une règle clinique.
 */
export async function GET(req: Request) {
  const session = await getSessionFromRequest(req);
  if (!session) return NextResponse.json({ error: "unauthorized" }, { status: 401 });
  if (session.role !== "app_admin" || !(await isDoctorActive(session.sub))) return NextResponse.json({ error: "forbidden" }, { status: 403 });
  const report = rulesAdminReport();
  let usage: Awaited<ReturnType<typeof evaluationStats>> | null = null;
  try {
    usage = await evaluationStats(new Date(Date.now() - 30 * 86400000).toISOString());
  } catch (e) {
    console.error("[admin.rules] statistiques indisponibles :", (e as Error).message);
  }
  // Mode fantôme : comparaison avec le moteur Python sur 30 jours (identifiants de règles et résultats seulement).
  let fantome: (ReturnType<typeof synthese> & { actif: boolean; paires: typeof PAIRES }) | null = null;
  try {
    fantome = { actif: fantomeActif(), paires: PAIRES, ...synthese(await listRelevesFantome(new Date(Date.now() - 30 * 86400000).toISOString())) };
  } catch (e) {
    console.error("[admin.rules] relevés du mode fantôme indisponibles :", (e as Error).message);
  }
  return NextResponse.json({ ...report, usage30d: usage, fantome30j: fantome });
}
