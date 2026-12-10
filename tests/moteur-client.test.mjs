// Client du moteur clinique Python : configuration, jeton, délais, erreurs explicites. Faux service local, aucune donnée réelle.
import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { MoteurIndisponible, accuserReception, etatMoteur, evaluerCas, moteurConfig } from "../src/lib/moteur/client.ts";

const TOKEN = "t".repeat(40);
const SHA = "a".repeat(64);
const CAS = { patient_ref: "synth-1", reference_date: "2026-12-10", observations: [{ var: "sbp", value: 170, unit: "mmHg" }] };
const EVAL = { engine: { version: "0.1.0", ruleset_sha256: SHA, mode: "strict", pending_rules_used: [] }, reference_date: "2026-12-10", alerts: [], rules: [], scores: [], recommendations: [], missing_information: [], contradictions: [], differential: [], disclaimer: "Décision du médecin.".padEnd(30, "."), assessment_sha256: SHA };

async function fauxMoteur(handler) {
  const seen = [];
  const srv = http.createServer((req, res) => {
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", () => {
      seen.push({ method: req.method, url: req.url, auth: req.headers.authorization, body });
      handler(req, res, body);
    });
  });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  const env = { HAWAEMD_ENGINE_URL: `http://127.0.0.1:${srv.address().port}`, HAWAEMD_ENGINE_TOKEN: TOKEN, HAWAEMD_ENGINE_TIMEOUT_MS: "300" };
  return { env, seen, close: () => new Promise((r) => { srv.closeAllConnections?.(); srv.close(r); }) };
}
const json = (res, code, obj) => { res.writeHead(code, { "Content-Type": "application/json" }); res.end(JSON.stringify(obj)); };
const code = async (p) => { try { await p; } catch (e) { assert.ok(e instanceof MoteurIndisponible, String(e)); return e.code; } assert.fail("aucune erreur levée"); };

test("configuration: missing URL or short token = not configured; plain HTTP only to this machine", () => {
  assert.equal(moteurConfig({}), null);
  assert.equal(moteurConfig({ HAWAEMD_ENGINE_URL: "http://127.0.0.1:8766", HAWAEMD_ENGINE_TOKEN: "court" }), null);
  assert.equal(moteurConfig({ HAWAEMD_ENGINE_URL: "http://10.0.0.5:8766", HAWAEMD_ENGINE_TOKEN: TOKEN }), null);
  assert.equal(moteurConfig({ HAWAEMD_ENGINE_URL: "http://127.0.0.1:8766/", HAWAEMD_ENGINE_TOKEN: TOKEN }).url, "http://127.0.0.1:8766");
  assert.equal(moteurConfig({ HAWAEMD_ENGINE_URL: "https://moteur.interne", HAWAEMD_ENGINE_TOKEN: TOKEN }).timeoutMs, 2000);
});

test("not configured: explicit error, no network call", async () => {
  assert.equal(await code(evaluerCas(CAS, {})), "non_configure");
});

test("assessment: bearer token sent, case sent as-is, valid answer returned", async () => {
  const m = await fauxMoteur((req, res) => json(res, 200, EVAL));
  try {
    const r = await evaluerCas(CAS, m.env);
    assert.equal(r.assessment_sha256, SHA);
    assert.equal(m.seen[0].url, "/engine/assess");
    assert.equal(m.seen[0].auth, `Bearer ${TOKEN}`);
    assert.deepEqual(JSON.parse(m.seen[0].body), CAS);
    await accuserReception("alerte-1", m.env);
    assert.deepEqual(JSON.parse(m.seen[1].body), { alert_id: "alerte-1" });
    await etatMoteur(m.env);
    assert.equal(m.seen[2].method, "GET");
  } finally { await m.close(); }
});

test("every failure is a typed, explicit error (never an empty assessment)", async () => {
  for (const [status, attendu] of [[401, "jeton_refuse"], [400, "cas_refuse"], [500, "erreur_moteur"]]) {
    const m = await fauxMoteur((req, res) => json(res, status, { error: "x" }));
    try { assert.equal(await code(evaluerCas(CAS, m.env)), attendu); } finally { await m.close(); }
  }
  const tronquee = await fauxMoteur((req, res) => json(res, 200, { ...EVAL, alerts: undefined }));
  try { assert.equal(await code(evaluerCas(CAS, tronquee.env)), "reponse_invalide"); } finally { await tronquee.close(); }
  const lent = await fauxMoteur((req, res) => setTimeout(() => json(res, 200, EVAL), 1500));
  try { assert.equal(await code(evaluerCas(CAS, lent.env)), "delai_depasse"); } finally { await lent.close(); }
  const ferme = await fauxMoteur(() => {});
  const env = ferme.env;
  await ferme.close();
  assert.equal(await code(evaluerCas(CAS, env)), "injoignable");
});
