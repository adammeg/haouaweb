import {
  SPECIALTY_LABELS,
  type PatientSnapshot,
  type Specialty,
} from "@/types/domain";
import { buildAssistContextBlock } from "@/lib/assist/context-block";
import { profileFromSnapshot } from "@/lib/assist/profile";
import { runAssist } from "@/lib/assist/run";
import { resultatsEnAttente, sansResultatsNonValides } from "@/lib/dossier/examens";
import { retirerDoublonsMoteur } from "@/lib/assist/sans-doublons";
import { buildRulesContextBlock } from "@/lib/rules/context-block";
import { ageYears as parsedAge } from "@/lib/clinical/parse";
import { clinicalProjection } from "./clinical-revision";
import { contexteDepuisDossier, VERSION_CONTEXTE } from "@/lib/workflow/contexte";
import { socleValue } from "@/lib/dossier/socle";
export { stableClinicalDataKey } from "./clinical-revision";
import { stableClinicalDataKey } from "./clinical-revision";

function add(label: string, value: string | undefined): string | null {
  const v = (value ?? "").trim();
  if (!v) return null;
  return `${label}: ${v.length > 600 ? v.slice(0, 600) + " [champ tronqué]" : v}`;
}

function formatOrdonnanceBlock(d: PatientSnapshot): string {
  const lines = d.ordonnanceLines?.filter(
    (l) =>
      (l.dci ?? "").trim() ||
      (l.posologie ?? "").trim() ||
      (l.dose ?? "").trim(),
  );
  if (!lines?.length && !(d.ordonnanceNote ?? "").trim()) {
    return "";
  }
  const parts: string[] = ["--- Ordonnance enregistrée dans le dossier ---"];
  for (const l of lines ?? []) {
    const row = [
      l.dci,
      l.dose && `dose ${l.dose}`,
      l.posologie,
      l.duree && `durée ${l.duree}`,
    ]
      .filter(Boolean)
      .join(" · ");
    if (row.trim()) parts.push(row);
  }
  if ((d.ordonnanceNote ?? "").trim()) {
    parts.push(`Note: ${d.ordonnanceNote!.trim()}`);
  }
  if ((d.ordonnanceValidite ?? "").trim()) {
    parts.push(`Validité: ${d.ordonnanceValidite!.trim()}`);
  }
  return parts.join("\n");
}

function ageYears(ddn?: string): string | undefined {
  const age = parsedAge(ddn);
  return age == null ? undefined : String(age);
}

/**
 * Export structuré du dossier pour l’IA : données cliniques, ordonnance, historique Hawae.
 */
/**
 * `opts.blocRegles` (phase 4) : bloc des règles déjà calculé par le moteur clinique Python côté serveur ; à défaut,
 * règles du moteur TypeScript.
 */
export function buildDossierContextForIa(d: PatientSnapshot | null, opts: { blocRegles?: string; scoresAssistCouverts?: string[] } = {}): string {
  if (!d) return "";
  // Résultats importés non validés : signalés au modèle, jamais donnés comme des valeurs du dossier.
  const enAttente = resultatsEnAttente(d);
  d = sansResultatsNonValides(d);

  const spec = d.specialite
    ? SPECIALTY_LABELS[d.specialite as Specialty] ?? d.specialite
    : "";

  const s = (k: Parameters<typeof socleValue>[1]) => socleValue(d, k);
  const lines = [
    "--- Profil clinique pseudonymisé ---",
    `Référence dossier: ${d.id}`,
    add("Spécialité dossier", spec || undefined),
    add("Âge", ageYears(d.ddn)),
    add("Profession", d.profession),
    "--- Motif & terrain ---",
    add("Motif de consultation", d.motif),
    add("Symptômes", d.symptomes),
    add("Début des symptômes", d.debut),
    add("HTA", d.hta),
    add("Diabète", d.diabete),
    add("Thyroïde", d.thyroide),
    add("ATCD médicaux", d.atcdMed),
    add("Chirurgie", d.chir),
    add("Tabac", d.tabac),
    add("Traitements en cours", d.traitements),
    add("IMC", d.imc),
    add("Allergies", d.allergies),
    add("EVA douleur", d.eva),
    "--- Gynécologie ---",
    add("DDR", d.g_ddr),
    add("Dernières règles : durée (j)", d.g_regles_act_duree),
    add("Dernières règles : abondance", d.g_regles_act_abond),
    add("Signes associés aux leucorrhées", d.g_leuco_signes),
    add("Grossesse possible", d.g_grossesse_possible),
    add("Symptômes du cycle", d.g_symptomes_cycle),
    add("Cycle", s("g_cycle")),
    add("Règles", s("g_regles")),
    add("Régularité", s("g_reg")),
    add("Dysménorrhée", s("g_dysmen")),
    add("Abondance", s("g_abond")),
    add("Métrorragies", d.g_metro),
    add("Leucorrhée", d.g_leuco),
    add("Ménarche", s("g_menarche")),
    add("Ménopause", s("g_meno")),
    add("Activité sexuelle", d.g_sex),
    add("Dyspareunie", s("g_dysp")),
    add("Contraception", s("g_contra")),
    add("FCV / frottis", s("g_fcv")),
    add("Résultat FCV", s("g_fcv_res")),
    add("IST", s("g_ist")),
    add("Pathologies gynécologiques", s("g_patho")),
    add("Contraceptions antérieures", s("i_contra")),
    add("Endométriose confirmée", s("g_endometriose")),
    add("Prolapsus génital", s("g_prolapsus")),
    add("Contexte oncologique", s("g_oncologie")),
    "--- Antécédents vasculaires et familiaux ---",
    add("Thrombose (TVP/EP)", s("o_atcd_vte")),
    add("Thrombophilie", s("o_thrombophilie")),
    add("Lupus", s("o_led")),
    add("SAPL", s("o_apl")),
    add("Familial cancer sein/ovaire", s("fam_sein_ovaire")),
    add("Familial diabète", s("fam_diabete")),
    add("Familial HTA/cardio", s("fam_hta")),
    add("Familial thrombose", s("fam_thrombose")),
    add("Familial maladie génétique", s("fam_genetique")),
    add("Antécédents familiaux (précisions)", s("fam_details")),
    "--- Obstétrique ---",
    add("Gestité / parité / avortements", s("o_gest") || s("o_par") ? `G${s("o_gest") || "?"}P${s("o_par") || "?"}A${s("o_abort") || "0"}` : ""),
    add("ATCD pré-éclampsie", s("o_atcd_pe")),
    add("ATCD prématurité", s("o_atcd_prematurite")),
    add("ATCD HTA gravidique", s("o_atcd_hta_gross")),
    add("ATCD RCIU", s("o_atcd_rciu")),
    add("ATCD MFIU", s("o_atcd_mfiu")),
    add("ATCD hémorragie du post-partum", s("o_atcd_hpp")),
    add("ATCD diabète gestationnel", s("o_atcd_dg")),
    add("Dernier accouchement", s("o_date_dernier_acc")),
    add("Prééclampsie familiale", s("fam_pe")),
    add("Alcool", s("alcool")),
    // Premier entretien. Le dépistage des violences (o_violences) n'est jamais transmis.
    add("Grossesse désirée", d.o_desir),
    add("Grossesse planifiée", d.o_planifiee),
    add("Signes sympathiques", d.o_signes_sympa),
    add("Saignements (début de grossesse)", d.o_saignements_debut),
    add("Douleurs (début de grossesse)", d.o_douleurs_debut),
    add("Symptômes urinaires", d.o_sympt_urinaires),
    add("Vaccinations", d.o_vaccins),
    add("Soutien social", d.o_soutien_social),
    add("DDR (grossesse)", d.o_ddr),
    add("Terme", d.o_terme),
    add("DPA", d.o_dpa),
    add("Type de grossesse", d.o_type),
    add("Conception / FIV", d.o_concept),
    add("Suivi grossesse", d.o_suivi),
    add("Groupe sanguin", s("o_grp")),
    add("RAI", d.o_rai),
    add("Toxoplasmose", s("o_toxo")),
    add("Rubéole", s("o_rubeo")),
    add("VIH", d.o_vih),
    add("Hépatite B", d.o_hbv),
    add("ECBU", d.o_ecbu),
    add("Hb", d.o_hb),
    add("Glycémie", d.o_gly),
    add("Hauteur utérine", d.o_hu),
    add("Présentation", d.o_pres),
    add("BCF", d.o_bcf),
    add("TA grossesse", d.o_ta),
    add("Poids (suivi)", d.o_poids),
    add("Césariennes antérieures", s("o_ncs")),
    add("Indications / projet", s("o_indcs")),
    add("ATCD obstétricaux", s("o_atcd_gross")),
    add("Complications", s("o_complic")),
    "--- Infertilité / AMP ---",
    add("Durée infertilité", d.i_duree),
    add("Type / bilan", d.i_type),
    add("DDR (bilan)", d.i_ddr),
    "--- Examen clinique (dernière saisie) ---",
    add("TA", d.ec_ta),
    add("Pouls", d.ec_pouls),
    add("Température", d.ec_temp),
    add("Poids", d.ec_poids),
    add("Taille", d.ec_taille),
    add("HU", d.ec_hu),
    add("Présentation", d.ec_presentation),
    add("BCF", d.ec_bcf),
    add("Dilatation", d.ec_dil),
    add("Effacement", d.ec_eff),
    add("Consistance", d.ec_cons),
    add("Hauteur présentation", d.ec_hpres),
    add("Conclusion examen", d.ec_conclusion),
    d.ec_chips
      ? `Sémiologie examen (puces): ${(() => {
          try {
            const arr = JSON.parse(d.ec_chips) as string[];
            return Array.isArray(arr) ? arr.join(", ") : d.ec_chips;
          } catch {
            return d.ec_chips;
          }
        })()}`
      : null,
    add("Imagerie / écho", d.bio_imagerie),
    add("Hb", d.bio_hb),
    add("Plaquettes", d.bio_plq),
    add("AMH", d.bio_amh),
    add("βhCG", d.bio_bhcg),
    add("Glycémie jeûn", d.bio_gly),
    add("HGPO T1", d.bio_hgpo1),
    add("HGPO T2", d.bio_hgpo2),
  ].filter((x): x is string => x != null && x.length > 0);

  // Never trust persisted/client-generated score JSON for inference.
  const profile = profileFromSnapshot(d);
  // Phase 6 : les scores déjà donnés par le moteur clinique Python (opts.scoresAssistCouverts) ne sont pas répétés par Assist.
  const assistBlock = buildAssistContextBlock(retirerDoublonsMoteur(runAssist(profile), opts.scoresAssistCouverts ?? []));
  const rulesBlock = opts.blocRegles ?? buildRulesContextBlock(d);

  const clinical = lines.join("\n");
  const ordo = formatOrdonnanceBlock(d);
  const normalized = `--- Mesures normalisées (mmHg, mm, g, AMH ng/mL ou pmol/L, glucose mmol/L ; null = inconnu) ---\n${JSON.stringify(profile)}`;
  const rawFields = Object.entries(clinicalProjection(d)).map(([key, value]) => {
    const entry = JSON.stringify(value, (_k, v) => typeof v === "string" && v.length > 400 ? v.slice(0, 400) + " [champ tronqué]" : v);
    return `${key}: ${entry}`;
  });
  const raw: string[] = [];
  let remaining = 6000;
  for (const line of rawFields) {
    if (line.length + 1 > remaining) { raw.push("[autres données complémentaires omises]"); break; }
    raw.push(line); remaining -= line.length + 1;
  }
  // Contexte clinique structuré par épisode (phase 1B) : terme tracé, mesures avec leur état explicite, manquants,
  // accouchement, post-partum, issue. Budget propre ; une erreur de dérivation ne bloque jamais le reste du contexte.
  let structure = "";
  try {
    const ctx = JSON.stringify(contexteDepuisDossier(d));
    structure = `--- Contexte clinique structuré (${VERSION_CONTEXTE}) ---
${ctx.length > 8000 ? ctx.slice(0, 8000) + " [contexte tronqué]" : ctx}`;
  } catch {
    structure = "";
  }
  // Reserve independent budgets: a long narrative cannot remove scores/allergies/medications.
  const safety = `Allergies: ${(d.allergies ?? "inconnues").slice(0, 1000)}\nTraitements: ${(d.traitements ?? "inconnus").slice(0, 1500)}`;
  const attente = enAttente.length
    ? `--- Résultats importés EN ATTENTE DE VALIDATION par le médecin (non pris en compte, ne pas les utiliser comme des valeurs du dossier) ---\n${enAttente.slice(0, 40).join("\n")}`
    : "";
  let text = [safety, rulesBlock, attente, structure, normalized, assistBlock, ordo.length > 3000 ? ordo.slice(0, 3000) + " [ordonnance tronquée]" : ordo, clinical.length > 7000 ? clinical.slice(0, 7000) + " [export descriptif tronqué]" : clinical, `--- Autres données saisies ---\n${raw.join("\n")}`].filter(Boolean).join("\n\n");
  // Remove known identity strings even if they were pasted into narrative fields.
  for (const identifier of [d.nom, d.prenom, d.cin, d.tel, d.ddn]) {
    if (identifier && identifier.trim().length >= 3) text = text.replace(new RegExp(identifier.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), "[identité retirée]");
  }
  return text;
}

/** @deprecated préférer stableClinicalDataKey — alias historique */
export function dossierContextFingerprint(d: PatientSnapshot | null): string {
  return stableClinicalDataKey(d);
}
