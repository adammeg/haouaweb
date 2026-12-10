/**
 * Client du moteur clinique Python (`moteur/`, `python -m hawaemd_rag.engine serve`), sur la même machine que Next.js.
 * Serveur uniquement : le jeton de service ne doit jamais atteindre le navigateur, et le navigateur n'appelle jamais
 * le moteur (le service n'envoie aucun en-tête CORS).
 *
 * Contrat d'échec : toute impossibilité (non configuré, injoignable, délai dépassé, jeton refusé, réponse invalide)
 * lève `MoteurIndisponible`, que l'appelant doit afficher comme une alerte explicite, jamais taire. Une seule tentative :
 * une évaluation clinique n'est pas rejouée en aveugle.
 *
 * Configuration : HAWAEMD_ENGINE_URL (ex. http://127.0.0.1:8766), HAWAEMD_ENGINE_TOKEN (32 caractères au moins, le
 * même que celui du service), HAWAEMD_ENGINE_TIMEOUT_MS (2000 par défaut).
 */
import type { MoteurAssessment, MoteurCase, MoteurStatus } from "./types";

export type MoteurErreur = "non_configure" | "injoignable" | "delai_depasse" | "jeton_refuse" | "cas_refuse" | "erreur_moteur" | "reponse_invalide";

export class MoteurIndisponible extends Error {
  constructor(readonly code: MoteurErreur, readonly status?: number) {
    super(`Moteur clinique indisponible (${code}${status ? ` ${status}` : ""})`);
    this.name = "MoteurIndisponible";
  }
}

const DEFAULT_TIMEOUT_MS = 2000;

type Config = { url: string; token: string; timeoutMs: number };

export function moteurConfig(env: Record<string, string | undefined> = process.env): Config | null {
  const url = (env.HAWAEMD_ENGINE_URL ?? "").trim().replace(/\/+$/, "");
  const token = (env.HAWAEMD_ENGINE_TOKEN ?? "").trim();
  if (!url || token.length < 32) return null;
  // Le moteur reçoit des données de santé : jamais au-delà de la machine en clair.
  const host = new URL(url).hostname;
  if (!url.startsWith("https://") && !["127.0.0.1", "localhost", "[::1]", "::1"].includes(host)) return null;
  const t = Number(env.HAWAEMD_ENGINE_TIMEOUT_MS);
  return { url, token, timeoutMs: Number.isFinite(t) && t > 0 ? Math.min(t, 10_000) : DEFAULT_TIMEOUT_MS };
}

async function appel<T>(path: string, body: unknown | undefined, env?: Record<string, string | undefined>): Promise<T> {
  if (typeof window !== "undefined") throw new Error("Le client du moteur clinique est réservé au serveur.");
  const cfg = moteurConfig(env);
  if (!cfg) throw new MoteurIndisponible("non_configure");
  let res: Response;
  try {
    res = await fetch(cfg.url + path, {
      method: body === undefined ? "GET" : "POST",
      headers: { Authorization: `Bearer ${cfg.token}`, ...(body === undefined ? {} : { "Content-Type": "application/json" }) },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(cfg.timeoutMs),
      cache: "no-store",
    });
  } catch (e) {
    const name = (e as Error)?.name;
    throw new MoteurIndisponible(name === "TimeoutError" || name === "AbortError" ? "delai_depasse" : "injoignable");
  }
  if (res.status === 401 || res.status === 403) throw new MoteurIndisponible("jeton_refuse", res.status);
  if (res.status === 400 || res.status === 413) throw new MoteurIndisponible("cas_refuse", res.status);
  if (!res.ok) throw new MoteurIndisponible("erreur_moteur", res.status);
  try {
    return (await res.json()) as T;
  } catch {
    throw new MoteurIndisponible("reponse_invalide", res.status);
  }
}

const SHA256 = /^[0-9a-f]{64}$/;

/** Évalue un cas. La réponse est contrôlée a minima (empreinte, listes) : une évaluation tronquée n'est jamais affichée comme complète. */
export async function evaluerCas(cas: MoteurCase, env?: Record<string, string | undefined>): Promise<MoteurAssessment> {
  const r = await appel<MoteurAssessment>("/engine/assess", cas, env);
  if (!r || !SHA256.test(String(r.assessment_sha256)) || !Array.isArray(r.alerts) || !Array.isArray(r.rules) || !Array.isArray(r.missing_information)) {
    throw new MoteurIndisponible("reponse_invalide");
  }
  return r;
}

export async function accuserReception(alertId: string, env?: Record<string, string | undefined>): Promise<unknown> {
  if (!alertId || alertId.length > 200) throw new MoteurIndisponible("cas_refuse");
  return appel("/engine/acknowledge", { alert_id: alertId }, env);
}

export function etatMoteur(env?: Record<string, string | undefined>): Promise<MoteurStatus> {
  return appel<MoteurStatus>("/engine/status", undefined, env);
}
