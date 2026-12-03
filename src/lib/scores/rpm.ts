import type { ScoreResult } from "./types";

/**
 * Rupture prématurée des membranes. Diagnostic aligné le 03/12/2026 sur NICE NG25 : écoulement de liquide vu au spéculum
 * = RPM sans autre test (1.3.1) ; sinon test IGFBP-1 ou PAMG-1 (1.3.1 à 1.3.3) ; jamais la nitrazine (1.3.4).
 * Infection intra-utérine : association de la clinique et des examens, aucun isolément (NG25 1.5.1, 1.5.2) ; critères
 * de suspicion de l'ACOG CO 712 repris de la fiche « Streptocoque B et infection intra-utérine » de la base de
 * connaissances. Conduite selon le terme : CNGOF 2018 (décision du médecin du 30/11/2026).
 */

export type RpmTest = "positif" | "negatif" | "nonfait";
/** Écoulement de liquide amniotique au spéculum : vu, non vu, ou examen non fait. */
export type RpmSpeculum = "vu" | "nonvu" | "nonfait";
/** Quantité de liquide amniotique à l'échographie ; "absent" = non évaluée. */
export type RpmLa = "absent" | "normal" | "oligo" | "anhydr";

export interface RPMInput {
  sa: number;
  speculum: RpmSpeculum;
  /** Test biochimique IGFBP-1 ou PAMG-1. */
  testBio: RpmTest;
  la: RpmLa;
  /** Température maternelle ; 0 = non saisie. */
  temp: number;
  tachyFetal: boolean;
  hyperleucocytose: boolean;
  liquidePurulent: boolean;
  crpElevee: boolean;
}

export const RPM_DEFAULT: RPMInput = {
  sa: 0,
  speculum: "nonfait",
  testBio: "nonfait",
  la: "absent",
  temp: 0,
  tachyFetal: false,
  hyperleucocytose: false,
  liquidePurulent: false,
  crpElevee: false,
};

function conduite(sa: number): string {
  if (sa < 24) {
    return `RPM avant 24 SA (${sa} SA) : pronostic réservé, prise en charge individualisée après information du couple, en lien avec un centre de niveau adapté.`;
  }
  if (sa < 34) {
    return `RPM à ${sa} SA : hospitalisation initiale, antibioprophylaxie (amoxicilline, céphalosporine de 3e génération ou érythromycine, 7 jours — CNGOF 2018 ; pas d'amoxicilline-acide clavulanique), corticothérapie anténatale, sulfate de magnésium si naissance imminente avant 32 SA, transfert in utero si nécessaire. Expectative en l'absence d'infection, de travail ou d'anomalie du RCF. Surveillance clinique, biologique et du RCF.`;
  }
  if (sa < 37) {
    return `RPM à ${sa} SA : antibioprophylaxie ; expectative jusqu'à 37 SA en l'absence d'infection ou de complication (CNGOF 2018), naissance sans délai en cas d'infection intra-utérine, d'anomalie du RCF ou d'HRP.`;
  }
  return `RPM à terme (${sa} SA) : expectative courte ou déclenchement selon le protocole du service ; antibioprophylaxie en cas de portage de streptocoque B ou de rupture prolongée.`;
}

export function calcRPM(input: RPMInput): ScoreResult | null {
  const { sa } = input;
  if (!sa || sa < 1) return null;

  const laDiminue = input.la === "oligo" || input.la === "anhydr";
  const statut: "confirmee" | "probable" | "peu_probable" | "a_confirmer" =
    input.speculum === "vu"
      ? "confirmee"
      : input.testBio === "positif"
        ? "probable"
        : input.speculum === "nonvu" && input.testBio === "negatif"
          ? "peu_probable"
          : "a_confirmer";

  // ACOG CO 712 : fièvre ≥ 39 °C, ou 38 à 38,9 °C avec tachycardie fœtale, hyperleucocytose ou liquide purulent.
  const temp = input.temp > 0 ? input.temp : null;
  const signesAssocies = [
    input.tachyFetal && "tachycardie fœtale",
    input.hyperleucocytose && "hyperleucocytose maternelle",
    input.liquidePurulent && "liquide purulent",
  ].filter((s): s is string => !!s);
  const infection = temp != null && (temp >= 39 || (temp >= 38 && signesAssocies.length > 0));
  const fievreIsolee = temp != null && temp >= 38 && !infection;
  const elementsIsoles = !infection && (signesAssocies.length > 0 || input.crpElevee);

  let interpretation: string;
  if (statut === "confirmee") {
    interpretation = `Écoulement de liquide vu au spéculum : prise en charge d'une RPM, sans autre test diagnostique (NICE NG25, 1.3.1). ${conduite(sa)}`;
  } else if (statut === "probable") {
    interpretation = `Test IGFBP-1 ou PAMG-1 positif : ne pas décider sur ce seul résultat ; selon la clinique, les antécédents et le terme, prendre en charge comme une RPM ou réévaluer plus tard (NICE NG25, 1.3.2). ${conduite(sa)}`;
  } else if (statut === "peu_probable") {
    interpretation =
      "Pas de liquide au spéculum et test IGFBP-1 ou PAMG-1 négatif : RPM peu probable, pas d'antibioprophylaxie ; revoir la patiente si les symptômes réapparaissent (NICE NG25, 1.3.3).";
  } else {
    interpretation = `${laDiminue ? "Liquide amniotique diminué : RPM possible mais non établie. " : ""}Examen au spéculum à la recherche d'un écoulement de liquide ; s'il n'est pas vu, test IGFBP-1 ou PAMG-1. Ne pas utiliser la nitrazine (NICE NG25, 1.3.1 et 1.3.4).`;
  }

  if (infection) {
    const motif = temp! >= 39 ? `fièvre ${temp} °C` : `fièvre ${temp} °C + ${signesAssocies.join(", ")}`;
    interpretation = `Infection intra-utérine suspectée (${motif}, critères ACOG CO 712) : antibiothérapie IV à large spectre sans délai et naissance ; l'infection n'est pas à elle seule une indication de césarienne. Confirmer par l'association de la clinique et des examens : CRP, leucocytes, RCF (NICE NG25, 1.5.1). ${interpretation}`;
  } else if (fievreIsolee) {
    interpretation = `Fièvre ${temp} °C sans autre signe : rechercher une infection intra-utérine en associant clinique et examens (CRP, leucocytes, RCF ; NICE NG25, 1.5.1). ${interpretation}`;
  } else if (elementsIsoles) {
    interpretation = `Aucun élément ne confirme ni n'exclut à lui seul une infection intra-utérine (NICE NG25, 1.5.2) : associer clinique et examens, les répéter si discordants (1.5.3). ${interpretation}`;
  }

  const level: ScoreResult["level"] = infection
    ? "critical"
    : statut === "confirmee" || statut === "probable"
      ? sa < 34
        ? "high"
        : "medium"
      : statut === "a_confirmer" && (laDiminue || fievreIsolee)
        ? "medium"
        : "low";

  const value = { confirmee: "RPM confirmée", probable: "RPM probable", peu_probable: "RPM peu probable", a_confirmer: "RPM à confirmer" }[statut];

  return {
    value,
    raw: (temp != null && temp >= 38 ? 1 : 0) + signesAssocies.length,
    max: 4,
    level,
    label: infection ? "Infection intra-utérine suspectée" : value,
    interpretation,
    details: [
      { label: "Spéculum", value: { vu: "Liquide vu", nonvu: "Pas de liquide vu", nonfait: "Non fait" }[input.speculum] },
      { label: "IGFBP-1 / PAMG-1", value: { positif: "Positif", negatif: "Négatif", nonfait: "Non fait" }[input.testBio] },
      { label: "Signes infectieux", value: temp != null ? `${temp} °C${signesAssocies.length ? ` + ${signesAssocies.join(", ")}` : ""}` : "Température non saisie" },
    ],
  };
}
