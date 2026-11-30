/**
 * Boucles ouvertes du parcours PMA (phase 3, incrément 7), pour l'écran « À traiter ». Aucune règle ne repose sur un
 * délai inventé : chaque boucle part d'un fait du dossier (discordance de vérification, transfert sans suivi prévu,
 * issue connue mais cycle non clôturé, embryons conservés après un cycle clos sans grossesse).
 */
import type { CyclePma, PatientSnapshot } from "@/types/domain";
import { statutPrescription } from "./prescriptions";
import { bhcgApresTransfert } from "./pma-transfert";
import { ETAPES_VERIFICATION } from "./pma-labo";

export type BouclePma = {
  code: "discordance" | "suivi_transfert" | "cloture" | "embryons_conserves";
  libelle: string;
  echeance: string;
  urgence: "haute" | "moyenne" | "basse";
  source: string;
  ragId?: string;
};

const max = (dates: (string | undefined)[]) => dates.filter((x): x is string => !!x).sort().at(-1);

/** Discordances non suivies d'une vérification concordante de la même étape (ESHRE LAB 2026, T12-03). */
function discordancesOuvertes(c: CyclePma) {
  const v = [...(c.verifications ?? [])].sort((a, b) => (a.le < b.le ? -1 : 1));
  return v.filter((x, i) => !x.concordant && !v.slice(i + 1).some((y) => y.concordant && y.etape === x.etape));
}

export function bouclesPma(d: PatientSnapshot): BouclePma[] {
  if (d.sexe === "M") return [];
  const cycles = d.pma_cycles ?? [];
  const out: BouclePma[] = [];
  const ouvert = cycles.find((c) => !c.closLe);

  if (ouvert) {
    for (const v of discordancesOuvertes(ouvert)) {
      out.push({
        code: "discordance",
        libelle: `Vérification discordante (${(ETAPES_VERIFICATION.find((x) => x.value === v.etape)?.label ?? v.etape).toLowerCase()}) du ${v.le.slice(0, 10)} : arrêter, documenter, faire revoir par un responsable`,
        echeance: v.le.slice(0, 10),
        urgence: "haute",
        source: "ESHRE LAB 2026, T12-03",
        ragId: "ESHRE-LAB-2026-T12-03",
      });
    }
    const t = ouvert.transfert;
    if (t) {
      const bhcg = bhcgApresTransfert(d, t);
      const bhcgPrescrite = (d.examensPrescrits ?? []).some(
        (p) => p.kind === "bio" && p.panel === "grossesse" && p.prescritLe >= ouvert.ouvertLe && statutPrescription(d, p).etat !== "annulee",
      );
      if (!bhcg.length && !bhcgPrescrite) {
        out.push({
          code: "suivi_transfert",
          libelle: `Transfert du ${t.date} : aucune β-hCG reçue ni prescrite`,
          echeance: t.date,
          urgence: "moyenne",
          source: "Cycle PMA du dossier",
        });
      }
      if (bhcg.length) {
        out.push({
          code: "cloture",
          libelle: `β-hCG reçue le ${bhcg.at(-1)!.date} après le transfert : clôturer le cycle avec son issue`,
          echeance: bhcg.at(-1)!.date,
          urgence: "moyenne",
          source: "Cycle PMA du dossier",
        });
      }
    } else if (ouvert.ponction && (ouvert.embryons ?? []).length && (ouvert.embryons ?? []).every((e) => e.devenir && e.devenir.statut !== "en_culture")) {
      // Tous les embryons ont un devenir, sans transfert : issue connue (pas de transfert).
      out.push({
        code: "cloture",
        libelle: "Tous les embryons ont un devenir, sans transfert : clôturer le cycle (issue « pas de transfert »)",
        echeance: max((ouvert.embryons ?? []).map((e) => e.devenir?.date)) ?? ouvert.ouvertLe,
        urgence: "moyenne",
        source: "Cycle PMA du dossier",
      });
    }
  } else {
    const dernier = cycles.at(-1);
    const transferes = new Set(cycles.flatMap((c) => c.transfert?.embryons ?? []));
    const conserves = cycles.flatMap((c) => (c.embryons ?? []).filter((e) => e.devenir?.statut === "vitrifie" && !transferes.has(e.id)));
    if (dernier?.closLe && dernier.issue && dernier.issue.code !== "grossesse" && conserves.length) {
      out.push({
        code: "embryons_conserves",
        libelle: `${conserves.length} embryon${conserves.length > 1 ? "s" : ""} conservé${conserves.length > 1 ? "s" : ""} après un cycle clos sans grossesse : prochaine étape à décider`,
        echeance: dernier.closLe,
        urgence: "basse",
        source: "Cycle PMA du dossier",
      });
    }
  }
  return out;
}
