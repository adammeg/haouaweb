import { poseidonClassification } from "@/lib/clinical/poseidon";
import { Norm } from "./norm";
import { insufficient, scoreOut } from "./helpers";
import type { AssistProfile } from "./types";
import { DOMAIN, RISK } from "./types";
import { AVANT_STIMULATION, CONDUITES_FORTE_REPONSE } from "@/lib/pma/eshre-os-2025";

export function scorePOSEIDON(p: AssistProfile) {
  if (!p.is_infertility) return null;
  const amhNgml = p.amh_normalized_pmol != null ? Norm.amhPmolToNgml(p.amh_normalized_pmol) : p.amh_ngml;
  const pos = poseidonClassification({ age: p.age, amhNgml, afc: p.afc, previousPoorResponse: p.previous_poor_response, previousOocytes: p.previous_oocytes });
  if (p.age == null || (!pos.lowReserve && (amhNgml == null || p.afc == null))) {
    return insufficient("POSEIDON", DOMAIN.PMA, [p.age == null && "age", amhNgml == null && "amh_ngml", p.afc == null && "afc"].filter((v): v is string => !!v));
  }
  if (pos.group == null) return scoreOut("POSEIDON", DOMAIN.PMA, null, RISK.UNKNOWN,
    "Réserve préservée : groupe POSEIDON non établi sans réponse observée à la stimulation", "low", [], ["previous_oocytes"], { group: null });
  return scoreOut("POSEIDON", DOMAIN.PMA, "Groupe " + (pos.subgroup ?? pos.group), pos.lowReserve ? RISK.HIGH : RISK.INTERMEDIATE,
    "POSEIDON " + (pos.subgroup ?? pos.group) + (pos.lowReserve ? " — réserve diminuée" : " — réponse diminuée inattendue"),
    "moderate", ["Discuter la stratégie de stimulation avec le spécialiste AMP"], [], { ...pos },
    "Classification de réserve et de réponse, sans prédiction individuelle de naissance vivante.");
}

/**
 * Risque de forte réponse et de SHO (phase 3, incrément 1) : le score à points du prototype (seuils non sourcés) est
 * remplacé par le repère ESHRE 2025 R121 (évaluer le risque avant la stimulation) et les conduites sourcées en cas de
 * forte réponse attendue. La catégorie de réponse attendue est choisie par le médecin dans le module PMA.
 */
export function scoreOHSS(p: AssistProfile) {
  if (!p.is_infertility) return null;
  const conduites = CONDUITES_FORTE_REPONSE.map((c) => `${c.texte} (${c.ragId.replace("ESHRE-OS-2025-", "")})`);
  return scoreOut(
    "OHSS_Risk",
    DOMAIN.PMA,
    null,
    RISK.UNKNOWN,
    `${AVANT_STIMULATION.texte} (ESHRE 2025, R121).` + (p.previous_ohss ? " Antécédent de SHO noté au dossier." : ""),
    "moderate",
    ["Si forte réponse attendue : " + conduites.join(" ; ")],
    [],
    { sources: [AVANT_STIMULATION, ...CONDUITES_FORTE_REPONSE].map((c) => c.ragId) },
    "Aucun score chiffré : la catégorie de réponse attendue (AMH, CFA) est choisie par le médecin.",
  );
}

/**
 * DÉSACTIVÉ (refonte du workflow, décision du 29/11/2026) : modèle logistique maison aux coefficients non sourcés.
 * Aucune probabilité de succès n'est affichée ni transmise à Hawae avant validation sur les données du projet
 * (Hawae Predict). Conservé pour cette validation ; ne pas le rebrancher dans run.ts sans elle.
 */
export function scoreIVFPrognosis(p: AssistProfile) {
  if (!p.is_infertility || p.age == null) return null;
  const missing: string[] = (["infertility_cause", "sperm_quality", "previous_ivf_attempts", "bmi"] as const).filter((f) => p[f] == null);
  if (p.amh_normalized_pmol == null && p.afc == null) missing.push("amh_normalized_pmol");
  if (missing.length) return insufficient("HAWAE_IVF_Prognosis", DOMAIN.PMA, [...missing]);
  const amh = p.amh_normalized_pmol;
  const bmi = p.bmi_computed ?? p.bmi;
  let logit = 1.05;
  logit += -0.075 * (p.age - 30);
  if (p.age > 35) logit += -0.07 * (p.age - 35);
  if (p.age > 40) logit += -0.12 * (p.age - 40);
  if (amh) logit += 0.285 * Math.log(Math.max(0.1, amh));
  else if (p.afc) logit += 0.04 * Math.min(20, p.afc);
  const causeBonus: Record<string, number> = {
    unexplained: 0.28,
    male: 0.32,
    tubal: -0.12,
    endo: -0.15,
    other: 0,
  };
  logit += causeBonus[p.infertility_cause || "other"] || 0;
  const att = p.previous_ivf_attempts || 0;
  if (att === 1) logit -= 0.22;
  else if (att === 2) logit -= 0.44;
  else if (att >= 3) logit -= 0.75;
  const spermP: Record<string, number> = { mild: -0.1, severe: -0.55 };
  logit += spermP[p.sperm_quality || "normal"] || 0;
  if (bmi) {
    if (bmi > 35) logit -= 0.25;
    else if (bmi > 30) logit -= 0.12;
    else if (bmi < 18.5) logit -= 0.1;
  }
  const lbrProb = 1 / (1 + Math.exp(-logit));
  const lbr = +Math.max(2, Math.min(62, lbrProb * 100)).toFixed(1);
  if (lbr >= 35)
    return scoreOut(
      "HAWAE_IVF_Prognosis",
      DOMAIN.PMA,
      `Estimation heuristique ~${lbr}%/cycle`,
      RISK.LOW,
      `Estimation locale FIV — LBR ~${lbr}% (heuristique non calibrée)`,
      "moderate",
      ["Protocole FIV standard", "SET recommandé"],
    );
  if (lbr >= 18)
    return scoreOut(
      "HAWAE_IVF_Prognosis",
      DOMAIN.PMA,
      `Estimation heuristique ~${lbr}%/cycle`,
      RISK.INTERMEDIATE,
      `Pronostic intermédiaire — LBR ~${lbr}%`,
      "moderate",
      ["Optimiser protocole", "Counseling réaliste 2–3 cycles"],
    );
  return scoreOut(
    "HAWAE_IVF_Prognosis",
    DOMAIN.PMA,
    `Estimation heuristique ~${lbr}%/cycle`,
    RISK.HIGH,
    `Pronostic réservé — LBR ~${lbr}%`,
    "moderate",
    ["Don d'ovocytes si âge>40+RO basse", "Accompagnement psychologique"],
  );
}
