import type { PatientSnapshot } from "@/types/domain";
import { patientAgeYears } from "@/lib/patient-utils";
import { clinicalNumber as num } from "@/lib/clinical/parse";
import {
  EMPTY_IVF_PROFILE,
  type IvfPatientProfile,
} from "@/lib/pma/ivf-types";
import { socleValue } from "@/lib/dossier/socle";

function mapSopk(v?: string): string {
  if (v === "oui") return "oui";
  if (v === "probable") return "probable";
  return "non";
}

function mapEndo(d: PatientSnapshot): string {
  if (d.i_cause_inf === "endometriose" || d.g_endometriose === "oui") {
    if (socleValue(d, "g_dysp") === "prof") return "stade34";
    return "stade12";
  }
  if (socleValue(d, "g_dysp") === "prof") return "stade12";
  return "non";
}

function mapOhss(v?: string): string {
  if (v === "sev" || v === "sévère") return "severe";
  if (v === "mod" || v === "modéré") return "modere";
  if (v === "leger") return "leger";
  return "non";
}

function mapCause(v?: string): string {
  const m: Record<string, string> = {
    tubaire: "tubaire",
    ovulatoire: "ovulatoire",
    uterine: "uterin",
    endometriose: "endometriose",
    masculine: "masculin",
    mixte: "mixte",
    inexpliquee: "idiopathique",
  };
  return v ? m[v] ?? v : "";
}

function mapSpermo(v?: string): string {
  if (!v) return "normal";
  const m: Record<string, string> = {
    normo: "normal",
    oligo: "oligo",
    astheno: "astheno",
    terato: "terato",
    azoo: "azoospermie_sec",
  };
  return m[v] ?? v;
}

/**
 * Pré-remplit le profil IVF depuis le dossier infertilité. Si le dossier du conjoint est lié (phase 3, incrément 2), ses
 * données font foi : âge depuis sa date de naissance (sinon l'âge recopié), catégorie de spermogramme ; à défaut, les
 * champs historiques du dossier de la femme.
 */
export function ivfProfileFromPatient(d: PatientSnapshot, conjoint?: PatientSnapshot | null): IvfPatientProfile {
  const age = patientAgeYears(d.ddn);
  const poids = num(d.ec_poids) ?? num(d.o_poids);
  const taille = num(d.ec_taille);
  const bmi =
    poids && taille ? +(poids / (taille / 100) ** 2).toFixed(1) : num(d.imc);

  let amh = num(d.i_amh_ngml) ?? num(d.bio_amh);
  const pmol = num(d.i_amh_pmol);
  if (amh == null && pmol != null) amh = +(pmol / 7.14).toFixed(2);

  const prevCycles = num(d.i_tentatives_fiv);
  const poor = d.i_mauvaise_reponse === "oui";

  return {
    ...EMPTY_IVF_PROFILE,
    age,
    bmi,
    dureeInf: num(d.i_duree),
    typeInf: d.i_type === "sec" ? "secondaire" : d.i_type === "prim" ? "primaire" : "",
    cause: mapCause(d.i_cause_inf),
    indication: d.motif?.toLowerCase().includes("préservation")
      ? "preservation"
      : "fiv",
    sopk: mapSopk(d.i_sopk),
    endo: mapEndo(d),
    ohssAtcd: mapOhss(d.i_atcd_ohss),
    ageH: (conjoint ? patientAgeYears(conjoint.ddn) ?? num(conjoint.i_age_h) : null) ?? num(d.i_age_h),
    spermo: mapSpermo(conjoint?.i_spermo_res ?? conjoint?.i_spermo ?? d.i_spermo_res ?? d.i_spermo),
    amh,
    afc: num(d.i_cfa) != null ? Math.round(num(d.i_cfa)!) : null,
    prevCycles: prevCycles != null ? Math.max(0, Math.round(prevCycles)) : 0,
    prevOocytes: num(d.i_ovocytes_precedents),
    previousPoorResponse: d.i_mauvaise_reponse ? poor : null,
    historyNotes: d.i_amp ?? d.i_hormones ?? "",
  };
}
