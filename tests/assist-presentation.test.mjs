import test from "node:test";
import assert from "node:assert/strict";
import { runAssist } from "../src/lib/assist/run.ts";
import { profileFromSnapshot } from "../src/lib/assist/profile.ts";
import { construirePresentation, exporterTexte, filtrerRecommandations, LIBELLE_RISQUE } from "../src/lib/assist/presentation.ts";

// Dossiers SYNTHÉTIQUES (aucune donnée réelle) : obstétrique à risque, PMA, gynécologie, dossier vide.
const DOSSIERS = {
  obst: { id: "s1", specialite: "obst", ddn: "1986-03-01", o_atcd_pe: "oui", o_hta_chronique: "oui", o_ta: "150/95", imc: "33", o_parite: "1", o_gestite: "2", o_terme: "14 SA" },
  pma: { id: "s2", specialite: "inf", ddn: "1984-01-01", i_duree: "36", i_amh_ngml: "0.8", i_cfa: "5", imc: "24" },
  gyn: { id: "s3", specialite: "gyn", ddn: "1960-05-05", imc: "29" },
  vide: { id: "s4", specialite: "obst" },
};

const ANALYSE = {
  schemaVersion: "clinical-analysis-v1",
  summary: ["Patiente à risque de prééclampsie."],
  hypotheses: [{ label: "Prééclampsie à surveiller", confidence: "plausible", supportingFacts: ["ATCD de PE"], limitingFacts: ["Pas de protéinurie connue"], citations: [{ chunkId: "ESHRE-OS-2025-R001", source: "ESHRE", year: 2025, title: "t" }] }],
  redFlags: [{ label: "TA élevée", urgency: "rapid", rationale: "150/95", citations: [] }],
  missingInformation: ["Protéinurie"],
  suggestedInvestigations: ["Rapport protéinurie/créatininurie"],
  followUp: ["Contrôle tensionnel à 1 semaine"],
  citations: [],
  limitations: ["Analyse sur données déclarées"],
};

for (const [nom, d] of Object.entries(DOSSIERS)) {
  test(`${nom} : la présentation reprend exactement le moteur, sans recalcul ni ajout`, () => {
    const profil = profileFromSnapshot(d);
    const r = runAssist(profil);
    const avant = JSON.stringify(r);
    const p = construirePresentation({ profil, scores: r });
    assert.equal(JSON.stringify(r), avant, "le résultat du moteur n'est pas modifié");
    assert.deepEqual(construirePresentation({ profil, scores: r }), p, "construction déterministe");
    assert.equal(p.scores.length, r.executed.length);
    for (const s of r.executed) {
      const ps = p.scores.find((x) => x.id === s.score_name);
      assert.equal(ps.risque, s.risk_level);
      assert.equal(ps.valeur, s.value == null ? "—" : String(s.value));
      assert.deepEqual(ps.actions, s.recommended_actions);
    }
    const actions = r.executed.flatMap((s) => s.recommended_actions);
    assert.equal(p.recommandations.filter((x) => x.origine === "score").length, actions.length);
    assert.equal(p.alertes.length, r.alerts.length);
    assert.equal(p.risque.niveau, r.meta_risk.overall);
    assert.equal(p.tracabilite.validateurIndependant, "absent");
    // Les deux exports partagent le même niveau de risque et les mêmes recommandations.
    const c = exporterTexte(p, "clinique");
    const a = exporterTexte(p, "academique");
    assert.ok(c.includes(LIBELLE_RISQUE[r.meta_risk.overall]) && a.includes(LIBELLE_RISQUE[r.meta_risk.overall]));
    for (const x of p.recommandations) assert.ok(c.includes(x.texte) && a.includes(x.texte), x.texte);
  });
}

test("un score sans source vérifiée n'est jamais présenté comme vérifié", () => {
  for (const d of Object.values(DOSSIERS)) {
    const p = construirePresentation({ scores: runAssist(profileFromSnapshot(d)) });
    for (const s of p.scores) {
      if (s.source.etat === "verifiee") assert.ok(s.source.references.length > 0);
      else assert.equal(s.source.references.length, 0);
    }
  }
});

test("l'analyse IA s'ajoute sans modifier les scores ; confiance et urgence restent celles du modèle", () => {
  const profil = profileFromSnapshot(DOSSIERS.obst);
  const r = runAssist(profil);
  const seul = construirePresentation({ profil, scores: r });
  const p = construirePresentation({ profil, scores: r, analyse: { analysis: ANALYSE, meta: { evidenceIds: ["X1"], contextKeyAtGeneration: "k1" } }, cleDossier: "k1" });
  assert.deepEqual(p.scores, seul.scores);
  assert.equal(p.ia.hypotheses[0].confianceLibelle, "Plausible");
  assert.ok(p.alertes.some((x) => x.origine === "ia" && x.niveauLibelle === "Évaluation rapide"));
  assert.deepEqual(p.citationIds, ["ESHRE-OS-2025-R001", "X1"]);
  assert.equal(p.ia.perimee, false);
  assert.ok(p.recommandations.some((x) => x.origine === "ia_examen" && x.source === undefined));
  const perimee = construirePresentation({ profil, scores: r, analyse: { analysis: ANALYSE, meta: { contextKeyAtGeneration: "k1" } }, cleDossier: "k2" });
  assert.equal(perimee.ia.perimee, true);
  assert.match(exporterTexte(perimee, "clinique"), /modifié depuis cette analyse/);
  const acad = exporterTexte(p, "academique", [{ id: "X1", nature: "synthese", verifie: false, societe: "CNGOF" }]);
  assert.match(acad, /Validateur indépendant : absent/);
  assert.match(acad, /\[X1\] CNGOF — fiche de synthèse non vérifiée/);
  assert.match(acad, /confiance déclarée par le modèle/);
});

test("recherche dans les recommandations insensible aux accents et à la casse", () => {
  const recos = [
    { id: "1", texte: "Contrôle tensionnel", contexte: "Suivi", origine: "ia_suivi", rang: 0 },
    { id: "2", texte: "Aspirine 150 mg", contexte: "FMF PE", origine: "score", rang: 3 },
  ];
  assert.deepEqual(filtrerRecommandations(recos, "CONTROLE").map((x) => x.id), ["1"]);
  assert.deepEqual(filtrerRecommandations(recos, "aspirine fmf").map((x) => x.id), ["2"]);
  assert.equal(filtrerRecommandations(recos, "  ").length, 2);
});
