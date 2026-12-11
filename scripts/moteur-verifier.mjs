// Vérification après déploiement du moteur clinique Python (aucune donnée de patiente : cas synthétique).
// Usage : node scripts/moteur-verifier.mjs   (lit HAWAEMD_ENGINE_URL et HAWAEMD_ENGINE_TOKEN dans l'environnement, .env.local ou .env)
// Contrôles : /health ; /engine/status (règles chargées, aucune refusée, aucune erreur de source de score) ; un mauvais jeton
// est refusé ; un cas synthétique d'HTA sévère produit l'urgence OB-HTA-SEV-001. Code de sortie 1 au premier échec.
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
function lireEnv(nom) {
  if (process.env[nom]) return process.env[nom];
  for (const f of [".env.local", ".env"]) {
    const p = resolve(root, f);
    if (!existsSync(p)) continue;
    const m = readFileSync(p, "utf8").match(new RegExp(`^\\s*${nom}\\s*=\\s*["']?([^"'\\r\\n]*)`, "m"));
    if (m) return m[1].trim();
  }
  return "";
}
const url = (lireEnv("HAWAEMD_ENGINE_URL") || "http://127.0.0.1:8766").replace(/\/$/, "");
const token = lireEnv("HAWAEMD_ENGINE_TOKEN");
let echec = false;
const ok = (cond, msg) => { console.log(`${cond ? "OK   " : "ÉCHEC"} ${msg}`); if (!cond) echec = true; return cond; };
const appel = async (path, { body, jeton = token } = {}) => {
  const res = await fetch(url + path, { method: body ? "POST" : "GET", signal: AbortSignal.timeout(10000),
    headers: { ...(jeton ? { Authorization: `Bearer ${jeton}` } : {}), ...(body ? { "Content-Type": "application/json" } : {}) },
    body: body ? JSON.stringify(body) : undefined });
  return { status: res.status, json: await res.json().catch(() => null) };
};

try {
  ok(token.length >= 32, "jeton de service défini (32 caractères au moins)");
  ok((await appel("/health")).status === 200, `moteur joignable (${url}/health)`);
  const st = await appel("/engine/status");
  if (ok(st.status === 200, "statut du moteur lisible avec le jeton")) {
    const j = st.json ?? {};
    ok(j.rules_loaded > 0, `règles chargées : ${j.rules_loaded}`);
    ok(Array.isArray(j.rules_rejected) && j.rules_rejected.length === 0, "aucune règle refusée au chargement");
    ok(!j.score_source_errors || j.score_source_errors.length === 0, "tables des scores conformes aux sources");
    console.log(`      empreinte des règles : ${j.ruleset_sha256 ?? "?"}`);
  }
  ok((await appel("/engine/status", { jeton: "x".repeat(40) })).status === 401, "mauvais jeton refusé (401)");
  const jour = new Date().toISOString().slice(0, 10);
  const cas = { patient_ref: "verification-deploiement", reference_date: jour, observations: [
    { var: "pregnant", value: true, observed_at: jour },
    { var: "sbp", value: 170, unit: "mmHg", observed_at: jour }, { var: "dbp", value: 100, unit: "mmHg", observed_at: jour }] };
  const ev = await appel("/engine/assess", { body: cas });
  ok(ev.status === 200 && (ev.json?.alerts ?? []).some((a) => a.rule_id === "OB-HTA-SEV-001"), "cas synthétique d'HTA sévère : urgence OB-HTA-SEV-001");
} catch (e) {
  ok(false, `moteur injoignable ou réponse invalide : ${e instanceof Error ? e.message : e}`);
}
process.exit(echec ? 1 : 0);
