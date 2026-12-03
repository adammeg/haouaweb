/**
 * Ménopause (phase 2, incrément 5) : repères IMS 2025 pour la décision de traitement hormonal, vérifiés contre le RAG
 * (tests/workflow-menopause.test.mjs, force publiée recopiée telle quelle). Le dossier sert seulement de contexte :
 * aucun seuil absent de la source n'est appliqué (l'IMS ne chiffre pas l'obésité : l'IMC est affiché, pas classé).
 */
import type { PatientSnapshot } from "@/types/domain";

const GA = "Grade A (force de recommandation IMS, Table 1)";
const GB = "Grade B (force de recommandation IMS, Table 1)";
const KM = "Key message - énoncé d'information, sans force de recommandation";
const GPP = "Good practice point - avis d'experts, non gradé";

export type RepereMeno = { ragId: string; theme: string; texte: string; force: string; contexte?: string };

/** Repères IMS 2025 et contexte tiré du dossier (âge, hystérectomie notée, IMC, statut ménopausique). */
/**
 * Hystérectomie mentionnée dans les antécédents, sans négation devant (« pas d'hystérectomie », « sans hystérectomie »,
 * « aucune hystérectomie », « hystérectomie : non ») : correctif de l'audit du 04/12/2026, la simple présence du mot
 * faisait conclure à une hystérectomie.
 */
export function hysterectomieMentionnee(texte: string): boolean {
  // Négation dans les deux mots qui précèdent (« sans antécédent d'hystérectomie ») ou réponse « non » juste après.
  const NEG = /(?:^|[\s(,;.])(?:pas\s+d['’]\s*|sans\s+|aucune?\s+|ni\s+|non\s+)(?:\S+\s+){0,2}\S*$/i;
  for (const m of texte.matchAll(/hyst[ée]rectomie/gi)) {
    const avant = texte.slice(Math.max(0, m.index! - 40), m.index);
    const apres = texte.slice(m.index! + m[0].length, m.index! + m[0].length + 12);
    if (NEG.test(avant) || /^\s*[:=]?\s*(?:non|0)(?![\p{L}\d])/iu.test(apres)) continue;
    return true;
  }
  return false;
}

export function reperesMenopause(d: PatientSnapshot, age: number | null): RepereMeno[] {
  const hysterectomie = hysterectomieMentionnee(`${d.chir ?? ""} ${d.atcdMed ?? ""}`);
  const imc = String(d.imc ?? "").trim();
  const id = (s: string) => `IMS-MENOPAUSE-2025-${s}`;
  return [
    {
      ragId: id("S4a-02"),
      theme: "Indication",
      texte: "Le THM est le traitement le plus efficace des symptômes vasomoteurs ; à proposer en cas de symptômes gênants, sans contre-indication significative ni réticence de la patiente",
      force: GA,
      contexte: d.g_meno === "oui" ? "Ménopause notée au dossier" : d.g_meno === "peri" ? "Périménopause notée au dossier" : undefined,
    },
    {
      ragId: id("S4a-03"),
      theme: "Fenêtre d'initiation",
      texte: "THM pour symptômes vasomoteurs : habituellement avant 60 ans ou dans les 10 ans suivant la ménopause, après évaluation complète des bénéfices et des risques",
      force: GA,
      contexte: age == null ? undefined : age < 60 ? `${age} ans : critère d'âge rempli` : `${age} ans : vérifier l'ancienneté de la ménopause (moins de 10 ans)`,
    },
    {
      ragId: id("S4a-06"),
      theme: "Schéma",
      texte: "Œstrogène seul sans utérus ; association œstroprogestative si utérus en place",
      force: GA,
      contexte: hysterectomie ? "Hystérectomie mentionnée dans les antécédents" : undefined,
    },
    {
      ragId: id("S10-06"),
      theme: "Schéma",
      texte: "Choix du progestatif : progestérone micronisée, dydrogestérone ou SIU au lévonorgestrel",
      force: GB,
    },
    {
      ragId: id("S10-01"),
      theme: "Risque thromboembolique",
      texte: "Risque accru de MTEV : obésité, thrombophilie héréditaire, antécédent de MTEV",
      force: KM,
      contexte: imc ? `IMC du dossier : ${imc}` : undefined,
    },
    {
      ragId: id("S10-04"),
      theme: "Risque thromboembolique",
      texte: "Contrairement à la voie orale, l'œstrogène transdermique n'augmente pas le risque de MTEV, même avec obésité, thrombophilie ou antécédent de MTEV",
      force: GB,
    },
    {
      ragId: id("S10-05"),
      theme: "Risque thromboembolique",
      texte: "Œstrogène transdermique recommandé chez les femmes à haut risque nécessitant un THM, avec un progestatif adapté si utérus en place",
      force: GB,
    },
    {
      ragId: id("S9-07"),
      theme: "Risque cardiovasculaire",
      texte: "Œstrogène transdermique : option raisonnable si facteurs de risque cardiovasculaire non contrôlés",
      force: GB,
    },
    {
      ragId: id("S6-12"),
      theme: "Os",
      texte: "THM en première ligne pour prévenir la perte osseuse liée à la ménopause ; bénéfice le plus probable avant 60 ans ou dans les 10 ans ; perte osseuse rapide à l'arrêt",
      force: GA,
    },
    {
      ragId: id("S4b-04"),
      theme: "Alternatives non hormonales",
      texte: "Fézolinétant (antagoniste NK3) : efficace dans les essais de phase 3 sur les symptômes vasomoteurs",
      force: GA,
    },
    {
      ragId: id("S4b-05"),
      theme: "Alternatives non hormonales",
      texte: "Élinzanétant (antagoniste NK1 et NK3) : efficace sur les symptômes vasomoteurs, y compris sous hormonothérapie d'un cancer du sein",
      force: GA,
    },
    {
      ragId: id("S5-53"),
      theme: "Cancer du sein",
      texte: "Après un cancer du sein : pas d'œstrogène vaginal, de DHEA ni d'ospémifène en première ligne",
      force: GPP,
    },
  ];
}
