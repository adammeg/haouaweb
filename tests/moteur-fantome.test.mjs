// Mode fantôme : comparaison moteur TypeScript / moteur Python, relevé sans donnée de patiente. Dossiers SYNTHÉTIQUES.
import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { RuleRegistry, RULE_CATALOG, buildFactSnapshot, evaluateRules } from "../src/lib/rules/index.ts";
import { GOVERNANCE_DECISIONS } from "../src/lib/rules/governance-decisions.ts";
import { PAIRES, comparer, releve, synthese } from "../src/lib/moteur/fantome.ts";
import { executerFantome, fantomeActif } from "../src/lib/moteur/fantome-serveur.ts";

const reg = new RuleRegistry(RULE_CATALOG, GOVERNANCE_DECISIONS);
const terme = (o) => ({ ddrCertitude: "certaine", conception: "spontanee", retenu: "ddr", ddr: o, dateOrigineSA: o, dpa: "2027-05-01", convention: "40SA", historique: [] });
const obst = (x = {}) => ({ id: "synth-fantome", nom: "SyntheticSurname", specialite: "obst", o_terme_obst: terme("2026-07-25"), updatedAt: "2026-12-10T08:00:00Z", ...x });
const at = new Date("2026-12-10T09:00:00Z");
const tsEval = (d) => evaluateRules(buildFactSnapshot(d, { now: at }), reg, { at });
const SHA = "b".repeat(64);
const py = (rules, scores = [], alerts = []) => ({ engine: { version: "0.1.0", ruleset_sha256: SHA, mode: "strict", pending_rules_used: [] }, reference_date: "2026-12-10", alerts, rules, scores, recommendations: [], missing_information: [], contradictions: [], differential: [], disclaimer: "x".repeat(30), assessment_sha256: SHA });
const verdictDe = (cs, id) => cs.find((c) => c.paire === id).verdict;

test("same conclusion = agreement; opposite conclusions = disagreement; one side without data = data gap", () => {
  const ts = tsEval(obst({ o_ta: "165/112" }));
  assert.equal(verdictDe(comparer(ts, py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "met", missing: [], used: [] }])), "hta-severe"), "accord");
  assert.equal(verdictDe(comparer(ts, py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "not_met", missing: [], used: [] }])), "hta-severe"), "desaccord");
  assert.equal(verdictDe(comparer(ts, py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "indeterminate", missing: ["sbp"], used: [] }])), "hta-severe"), "ecart_donnees");
  const normal = tsEval(obst({ o_ta: "118/70" }));
  assert.equal(verdictDe(comparer(normal, py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "not_met", missing: [], used: [] }])), "hta-severe"), "accord", "deux négatifs");
  // Dossier non obstétrical : seuil atteint, grossesse non documentée. TS « indéterminé, critère rempli », Python « possible ».
  const gyn = tsEval({ id: "g", specialite: "gyn", ec_ta: "172/104", updatedAt: "2026-12-10T08:00:00Z" });
  const c = comparer(gyn, py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "possible", missing: ["pregnant"], used: [] }])).find((x) => x.paire === "hta-severe");
  assert.deepEqual([c.ts, c.py, c.verdict], ["a_confirmer", "a_confirmer", "accord"]);
});

test("anaemia is compared with the Python score: classification, abstention", () => {
  const ts = tsEval(obst({ examens: [{ id: "e", date: "2026-12-08", kind: "bio", values: { hb: "8,9" }, origin: "saisie" }] }));
  const avec = (s) => verdictDe(comparer(ts, py([], [s])), "anemie");
  assert.equal(avec({ score_id: "who_anaemia_2024", source_refs: [], status: "computed", classification: "anémie modérée" }), "accord");
  assert.equal(avec({ score_id: "who_anaemia_2024", source_refs: [], status: "computed", classification: "pas d'anémie" }), "desaccord");
  assert.equal(avec({ score_id: "who_anaemia_2024", source_refs: [], status: "abstention", reason: "trimestre non saisi" }), "ecart_donnees");
});

test("the record holds rule ids and outcomes only: no identity, no clinical value", () => {
  const ts = tsEval(obst({ o_ta: "165/112" }));
  const r = releve({ ts, py: py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "met", missing: [], used: [{ var: "sbp", value: 165 }] }], [], [{ alert_id: "a", rule_id: "OB-HTA-SEV-001" }, { alert_id: "b", rule_id: "OB-PE-SEV-001" }]), ecartsAdaptateur: ["smoker"], at });
  const json = JSON.stringify(r);
  for (const interdit of ["SyntheticSurname", "synth-fantome", "165", "112"]) assert.ok(!json.includes(interdit), interdit);
  assert.deepEqual(r.pyAlertesHorsPaires, ["OB-PE-SEV-001"]);
  assert.equal(r.comparaisons.length, PAIRES.length);
  const s = synthese([r, releve({ ts, py: null, erreur: "injoignable", at })]);
  assert.equal(s.releves, 2);
  assert.deepEqual(s.erreurs, { injoignable: 1 });
  assert.equal(s.parPaire["hta-severe"].accord, 1);
});

test("ported hCG rules are compared with their Python equivalents (no TS-only rule left)", () => {
  const d = obst({ examens: [
    { id: "h1", date: "2026-12-06", kind: "bio", values: { bhcg: "1000" }, origin: "saisie" },
    { id: "h2", date: "2026-12-08", kind: "bio", values: { bhcg: "1100" }, origin: "saisie" },
  ] });
  // Grossesse de localisation indéterminée : donnée saisie au poste (liste fermée de la route).
  const ts = evaluateRules(buildFactSnapshot(d, { now: at, extra: { pregnancy_unknown_location: { value: true } } }), reg, { at });
  const met = py([{ rule_id: "OB-PLI-HCG-003", version: "1", outcome: "met", missing: [], used: [] }, { rule_id: "OB-PLI-HCG-001", version: "1", outcome: "not_met", missing: [], used: [] }]);
  const r = releve({ ts, py: met, at });
  assert.deepEqual(r.tsSansEquivalent, []);
  assert.equal(verdictDe(r.comparaisons, "hcg-intermediaire"), "accord");
  assert.equal(verdictDe(r.comparaisons, "hcg-hausse"), "accord");
  // Moteur Python en mode strict : règle non signée absente → écart de population, jamais un faux accord.
  assert.equal(verdictDe(releve({ ts, py: py([]), at }).comparaisons, "hcg-intermediaire"), "ecart_population");
});

test("shadow run: off without configuration; engine down = error record; engine up = comparisons, case without identity", async () => {
  const ts = tsEval(obst({ o_ta: "165/112" }));
  const saved = [];
  const enregistrer = async (r) => { saved.push(r); };
  assert.equal(fantomeActif({}), false);
  assert.equal(await executerFantome({ patient: obst(), ts, env: {}, enregistrer }), null);
  assert.equal(saved.length, 0);
  const token = "t".repeat(40);
  assert.equal(fantomeActif({ HAWAEMD_ENGINE_URL: "http://127.0.0.1:1", HAWAEMD_ENGINE_TOKEN: token, HAWAEMD_ENGINE_SHADOW: "off" }), false);

  let recu = null;
  const srv = http.createServer((req, res) => {
    let b = ""; req.on("data", (c) => (b += c));
    req.on("end", () => { recu = JSON.parse(b); res.writeHead(200, { "Content-Type": "application/json" }); res.end(JSON.stringify(py([{ rule_id: "OB-HTA-SEV-001", version: "1", outcome: "met", missing: [], used: [] }]))); });
  });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  const env = { HAWAEMD_ENGINE_URL: `http://127.0.0.1:${srv.address().port}`, HAWAEMD_ENGINE_TOKEN: token };
  try {
    const r = await executerFantome({ patient: obst({ o_ta: "165/112" }), ts, env, at, enregistrer });
    assert.equal(r.erreur, null);
    assert.equal(verdictDe(r.comparaisons, "hta-severe"), "accord");
    assert.ok(!JSON.stringify(recu).includes("SyntheticSurname"), "le cas envoyé ne contient pas le nom");
    assert.ok(recu.observations.some((o) => o.var === "sbp" && o.value === 165));
  } finally {
    srv.closeAllConnections?.(); await new Promise((r) => srv.close(r));
  }
  const panne = await executerFantome({ patient: obst(), ts, env, at, enregistrer });
  assert.equal(panne.erreur, "injoignable");
  assert.deepEqual(panne.comparaisons, []);
  assert.equal(saved.length, 2);
});
