// Phase 4 : affichage du moteur clinique Python (vue, bande d'alertes, contexte du chat, interrupteur, pannes).
// Évaluations et dossiers SYNTHÉTIQUES uniquement.
import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { alertesBande, blocContexteMoteur, vueDepuisEvaluation } from "../src/lib/moteur/affichage.ts";
import { affichageActif, evaluerPourAffichage } from "../src/lib/moteur/affichage-serveur.ts";
import { computeMLAlerts } from "../src/lib/dossier/ml-alerts.ts";
import { buildDossierContextForIa } from "../src/lib/ia/build-dossier-context.ts";

const SHA = "c".repeat(64);
const Q = { ref: "ESC-CVD-PREG-2025-RT13-02", source_society: "ESC", document_title: "ESC 2025 CVD in pregnancy", source_page: "p. 40", recommendation_grade: "I", evidence_level: "C", quote: "Systolic BP ≥160 mmHg", source_url: null };
const evaluation = (x = {}) => ({
  engine: { version: "0.2.0", ruleset_sha256: "f".repeat(64), mode: "strict", pending_rules_used: [] },
  reference_date: "2026-12-10",
  rules: [
    { rule_id: "OB-HTA-SEV-001", title: "Hypertension sévère pendant la grossesse", outcome: "met" },
    { rule_id: "OB-AGE-001", title: "Âge maternel ≥ 35 ans", outcome: "met" },
    { rule_id: "OB-TABAC-001", title: "Tabac", outcome: "met" },
  ],
  alerts: [
    { alert_id: "OB-TABAC-001:aa", rule_id: "OB-TABAC-001", kind: "alert", severity: "moderate", outcome: "met", message: "Tabac.", quotes: [], possible_only: false },
    { alert_id: "OB-HTA-SEV-001:bb", rule_id: "OB-HTA-SEV-001", kind: "emergency", severity: "critical", outcome: "met", message: "URGENCE : HTA sévère.", quotes: [Q], possible_only: false },
  ],
  recommendations: [{ rule_id: "OB-AGE-001", message: "Âge maternel : conseil.", quotes: [Q], outcome: "met" }],
  diagnostic_criteria_met: [],
  scores: [],
  contradictions: [{ type: "dating", detail: "Datations discordantes." }],
  missing_information: [{ var: "smoker", label: "Tabac", level: "mandatory", needed_for: ["x"] }, { var: "x", label: "Facultatif", level: "recommended", needed_for: [] }],
  differential: [],
  abstentions: [],
  disclaimer: "Aide à la décision : la décision appartient au médecin.",
  assessment_sha256: SHA,
  ...x,
});

test("view: emergencies first, titles from the rules, citations kept, only mandatory missing data", () => {
  const v = vueDepuisEvaluation(evaluation());
  assert.deepEqual(v.alertes.map((a) => a.regle), ["OB-HTA-SEV-001", "OB-TABAC-001"]);
  assert.equal(v.alertes[0].titre, "Hypertension sévère pendant la grossesse");
  assert.equal(v.alertes[0].type, "urgence");
  assert.equal(v.alertes[0].citations[0].extrait, "Systolic BP ≥160 mmHg");
  assert.equal(v.recommandations[0].titre, "Âge maternel ≥ 35 ans");
  assert.deepEqual(v.manquantes.map((m) => m.variable), ["smoker"]);
  assert.deepEqual(v.contradictions, ["Datations discordantes."]);
  assert.equal(v.moteur.jeuDeRegles, "ffffffffffff");
});

test("banner: engine alerts replace the TypeScript rule alerts, other dossier alerts stay, adapter anomalies stay visible", () => {
  const d = { id: "synth", specialite: "obst", o_ta: "16/11" };
  const tsSeules = computeMLAlerts(d).map((a) => a.title);
  assert.ok(tsSeules.some((t) => /confirmer/.test(t)), "le moteur TypeScript signale la PA en cmHg");
  const bande = alertesBande(vueDepuisEvaluation(evaluation()), ["PA saisie « 16/11 » : notation en cmHg probable (160/110 mmHg)."]);
  const avec = computeMLAlerts(d, bande);
  assert.ok(avec.some((a) => a.title.startsWith("Urgence : Hypertension sévère") && a.level === "danger"));
  assert.ok(avec.some((a) => a.title === "Donnée à vérifier" && a.level === "danger" && /cmHg/.test(a.sub)), "l'anomalie de saisie reste une alerte de danger");
  assert.ok(avec.some((a) => a.title === "Motif non renseigné"), "les alertes hors règles sont conservées");
  assert.equal(avec.filter((a) => /PA ≥ 160\/110/.test(a.title)).length, 0, "pas de doublon avec le moteur TypeScript");
});

test("chat context: the engine block replaces the TypeScript block under the same title (the prompt rule applies)", () => {
  const bloc = blocContexteMoteur(vueDepuisEvaluation(evaluation()), ["PA en cmHg probable."]);
  assert.match(bloc, /^--- Règles cliniques HawaeMD \(moteur clinique 0\.2\.0/);
  assert.match(bloc, /\[CRITICAL\] OB-HTA-SEV-001/);
  assert.match(bloc, /Données à vérifier/);
  const ctx = buildDossierContextForIa({ id: "s", specialite: "obst", o_ta: "120/80", nom: "SyntheticSurname" }, { blocRegles: bloc });
  assert.ok(ctx.includes("OB-HTA-SEV-001") && !ctx.includes("OBS-HTA-001"));
  assert.ok(!ctx.includes("SyntheticSurname"));
  assert.match(buildDossierContextForIa({ id: "s", specialite: "obst", o_ta: "120/80" }), /Règles cliniques HawaeMD \(moteur déterministe/, "sans bloc fourni : moteur TypeScript");
});

test("switch (phase 5): the Python engine is the display source as soon as it is configured; =off goes back to TypeScript", () => {
  const cfg = { HAWAEMD_ENGINE_URL: "http://127.0.0.1:8766", HAWAEMD_ENGINE_TOKEN: "t".repeat(40) };
  assert.equal(affichageActif({}), false, "moteur non configuré : moteur TypeScript");
  assert.equal(affichageActif(cfg), true, "moteur configuré : moteur Python par défaut");
  assert.equal(affichageActif({ ...cfg, HAWAEMD_ENGINE_DISPLAY: "off" }), false);
  assert.equal(affichageActif({ ...cfg, HAWAEMD_ENGINE_DISPLAY: " OFF " }), false);
  assert.equal(affichageActif({ HAWAEMD_ENGINE_DISPLAY: "on" }), false, "affichage demandé mais moteur non configuré");
});

test("evaluation for display: engine answer → view; engine down → explicit error, never an empty view", async () => {
  const srv = http.createServer((req, res) => { req.resume(); req.on("end", () => { res.writeHead(200, { "Content-Type": "application/json" }); res.end(JSON.stringify(evaluation())); }); });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  const env = { HAWAEMD_ENGINE_URL: `http://127.0.0.1:${srv.address().port}`, HAWAEMD_ENGINE_TOKEN: "t".repeat(40) };
  const d = { id: "synth", specialite: "obst", o_ta: "16/11" };
  try {
    const r = await evaluerPourAffichage(d, { env });
    assert.equal(r.ok, true);
    assert.equal(r.vue.alertes[0].regle, "OB-HTA-SEV-001");
    assert.ok(r.anomalies.some((m) => /cmHg/.test(m)), "anomalies de l'adaptateur transmises à l'affichage");
  } finally {
    srv.closeAllConnections?.(); await new Promise((r) => srv.close(r));
  }
  const panne = await evaluerPourAffichage(d, { env });
  assert.deepEqual(panne, { ok: false, erreur: "injoignable" });
});
