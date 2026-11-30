import { poseidonClassification } from "@/lib/clinical/poseidon";
/**
 * Moteur PMA. Phase 3, incrément 1 (30/11/2026) : mis en conformité avec ESHRE 2025 (ovarian stimulation), voir
 * docs/refonte-workflow/04-phase3-pma.md. Plus de réponse chiffrée « AMH × 5,4 », plus de correction par l'âge ou l'IMC
 * (R002), plus de dosage d'E2 au monitorage (R079), plus d'ajustement de dose en cours de stimulation (R043), plus de
 * protocole court agoniste (R021) ; la dose suit la catégorie de réponse attendue choisie par le médecin (R013, R016,
 * R020) ; le score SHO à points est remplacé par les conduites sourcées en cas de forte réponse attendue (R121, R014,
 * R013, R114, R119, R120). Aucune posologie de produit n'est affichée sans source dans le RAG.
 */
import type {
  BolognaResult,
  IvfAnalysis,
  IvfCalendarDay,
  IvfPatientProfile,
  IvfProtocolOption,
  OhssRiskResult,
  OvarianResponseResult,
  PoseidonResult,
} from "./ivf-types";
import {
  AVANT_STIMULATION,
  CONDUITES_FORTE_REPONSE,
  DECLENCHEMENT,
  DOSE_PAR_REPONSE,
  LIBELLE_REPONSE,
  MONITORAGE,
  PRESERVATION_MEDICALE,
  PROTOCOLES_ESHRE,
  SOUTIEN_LUTEAL,
  type RepereEshre,
} from "./eshre-os-2025";

/** Version du moteur inscrite dans chaque analyse : une analyse plus ancienne est recalculée à l'affichage. */
export const VERSION_MOTEUR_PMA = "eshre-os-2025";

export function classifyPoseidon(p: IvfPatientProfile): PoseidonResult {
  const result = poseidonClassification({ age: p.age, amhNgml: p.amh, afc: p.afc, previousOocytes: p.prevCycles > 0 ? p.prevOocytes : null, previousPoorResponse: p.previousPoorResponse });
  return { ...result, desc: result.group == null ? "Groupe non etabli : reserve ou reponse observee incomplete" : result.lowReserve ? "Reserve ovarienne diminuee" : "Reponse diminuee inattendue" };
}

export function classifyBologna(p: IvfPatientProfile): BolognaResult {
  let c = 0;
  const d: string[] = [];
  const risk = p.chirOv !== "non" || p.endo === "stade34";
  if ((p.age != null && p.age >= 40) || risk) {
    c++;
    if (p.age != null && p.age >= 40) d.push("Âge ≥ 40 ans");
    if (p.chirOv !== "non") d.push("Chirurgie ovarienne");
    if (p.endo === "stade34") d.push("Endométriose III–IV");
  }
  if (p.prevCycles > 0 && p.prevOocytes !== null && p.prevOocytes <= 3) {
    c++;
    d.push("Réponse pauvre antérieure (≤3 ovocytes)");
  }
  const abnOrt =
    (p.amh !== null && p.amh < 1.1) || (p.afc !== null && p.afc < 7);
  if (abnOrt) {
    c++;
    if (p.amh !== null && p.amh < 1.1) d.push("AMH < 1.1 ng/mL");
    if (p.afc !== null && p.afc < 7) d.push("AFC < 7");
  }
  return {
    positive: c >= 2,
    criteria: c,
    details: d,
    extremePor: c >= 2 && p.amh !== null && p.amh < 0.5,
  };
}

export function classifyOvarianResponse(p: IvfPatientProfile): OvarianResponseResult {
  const cat = p.reponseAttendue || null;
  return {
    responseType: cat ? `${LIBELLE_REPONSE[cat]} (choix du médecin)` : "Catégorie de réponse attendue à choisir (AMH, CFA)",
    // Aucun nombre d'ovocytes attendu : pas de modèle sourcé (l'âge et l'IMC ne prédisent pas la réponse, R002).
    expectedOocytes: null,
    ohssRisk: cat === "forte" ? "high" : cat ? "low" : "unknown",
    prognosis: null,
  };
}

/** Fourchette de dose ESHRE 2025 pour la catégorie de réponse attendue ; null si la catégorie n'est pas choisie. */
export function doseEshre(p: IvfPatientProfile): RepereEshre | null {
  return p.reponseAttendue ? DOSE_PAR_REPONSE[p.reponseAttendue] : null;
}

/**
 * Risque de forte réponse (et donc de SHO) : évalué par le médecin avant la stimulation (R121) ; en cas de forte réponse
 * attendue, conduites sourcées. Les antécédents de SHO et le SOPK sont rappelés au médecin sans être cotés.
 */
export function evaluerForteReponse(p: IvfPatientProfile): OhssRiskResult {
  const factors: string[] = [];
  if (p.ohssAtcd === "modere" || p.ohssAtcd === "severe") factors.push(`Antécédent de SHO ${p.ohssAtcd === "severe" ? "sévère" : "modéré"}`);
  if (p.sopk === "oui" || p.sopk === "probable") factors.push(`SOPK ${p.sopk === "oui" ? "connu" : "probable"}`);
  if (p.reponseAttendue === "forte") {
    return {
      level: "high",
      label: "Forte réponse attendue",
      strategy: CONDUITES_FORTE_REPONSE.map((c) => c.texte).join(" ; "),
      factors,
      sources: [AVANT_STIMULATION, ...CONDUITES_FORTE_REPONSE],
    };
  }
  return {
    level: p.reponseAttendue ? "low" : "unknown",
    label: p.reponseAttendue ? "Pas de forte réponse attendue" : "Risque de forte réponse à évaluer",
    strategy: AVANT_STIMULATION.texte,
    factors,
    sources: [AVANT_STIMULATION],
  };
}

const court = (id: string) => id.replace("ESHRE-OS-2025-", "");

const doseTexte = (p: IvfPatientProfile) => {
  const d = doseEshre(p);
  return d ? `${d.texte} (ESHRE 2025, ${court(d.ragId)})` : "Dose selon la catégorie de réponse attendue (à choisir)";
};

export function generateProtocols(
  p: IvfPatientProfile,
  _poseidon: PoseidonResult,
  _bologna: BolognaResult,
  response: OvarianResponseResult,
): IvfProtocolOption[] {
  const forte = response.ohssRisk === "high";
  const preservation = p.indication === "preservation";
  const dose = doseTexte(p);
  const trigger = forte
    ? `Agoniste de la GnRH (triptoréline 0,1 à 0,4 mg, ${court(DECLENCHEMENT.triptoreline.ragId)}) et freeze-all (R114)`
    : "hCG recombinante ou urinaire (R096)";
  const protos: IvfProtocolOption[] = [
    {
      id: "antagoniste",
      icon: "⚡",
      name: "Protocole antagoniste de la GnRH",
      type: "Première intention",
      dose,
      trigger,
      strategy: "Gonadotrophines dès le début du cycle ; antagoniste selon un protocole fixe (R023)",
      meds: ["Gonadotrophines : " + dose, "Antagoniste de la GnRH", "Déclenchement : " + trigger],
      pros: "Efficacité comparable aux protocoles agonistes, meilleure sécurité (R022)",
      cons: "",
      indication: forte
        ? "Forte réponse attendue : protocole antagoniste recommandé (R014)"
        : preservation
          ? "Préservation de fertilité pour raison médicale : protocole antagoniste (R063)"
          : "Population générale FIV/ICSI (R022)",
      freezeAll: forte,
      ohssStrategy: forte ? "Déclenchement par agoniste et freeze-all (R114, R120)" : null,
      sources: [...PROTOCOLES_ESHRE.antagoniste!, ...(forte ? CONDUITES_FORTE_REPONSE : []), ...(preservation ? [PRESERVATION_MEDICALE] : [])],
    },
    {
      id: "ppos",
      icon: "💊",
      name: "Blocage par progestatif (PPOS)",
      type: "Si freeze-all prévu",
      dose,
      trigger: "Déclenchement par agoniste de la GnRH ; freeze-all",
      strategy: "Gonadotrophines et progestatif oral pour le blocage hypophysaire ; pas de transfert frais",
      meds: ["Gonadotrophines : " + dose, "Progestatif oral", "Déclenchement par agoniste de la GnRH"],
      pros: "Aussi recommandé que les analogues de la GnRH quand un freeze-all est prévu (R024)",
      cons: "Freeze-all : pas de transfert frais",
      indication: "Option quand un freeze-all est prévu (R024)",
      freezeAll: true,
      ohssStrategy: null,
      sources: PROTOCOLES_ESHRE.ppos!,
    },
    {
      id: "long",
      icon: "⏳",
      name: "Protocole long agoniste de la GnRH",
      type: "Si un agoniste est choisi",
      dose,
      trigger: forte
        ? "hCG seulement (déclenchement par agoniste impossible sous agoniste) ; freeze-all (R120)"
        : "hCG recombinante ou urinaire (R096)",
      strategy: "Désensibilisation par agoniste avant la stimulation",
      meds: ["Agoniste de la GnRH (désensibilisation)", "Gonadotrophines : " + dose, "Déclenchement par hCG"],
      pros: "Si un agoniste est utilisé, protocole long plutôt que court ou ultracourt (R021)",
      cons: "Antagoniste préféré en population générale (R022)",
      indication: forte ? "Forte réponse attendue : antagoniste préféré (R014)" : "Option si un agoniste est choisi (R021)",
      freezeAll: forte,
      ohssStrategy: forte ? "Sous agoniste avec hCG : freeze-all (R120)" : null,
      sources: PROTOCOLES_ESHRE.long!,
    },
    {
      id: "duostim",
      icon: "🔁",
      name: "Double stimulation (DuoStim)",
      type: "Accumulation, sans transfert frais",
      dose,
      trigger: "Deux déclenchements et deux ponctions ; freeze-all",
      strategy: "Stimulation en phase folliculaire puis en phase lutéale du même cycle",
      meds: ["Gonadotrophines : " + dose, "Blocage hypophysaire", "Deux déclenchements"],
      pros: "Accumuler ovocytes ou embryons quand un transfert frais n'est pas prévu (R061)",
      cons: "Freeze-all",
      indication: preservation ? "Préservation de fertilité urgente (R060)" : "Accumulation sans transfert frais (R061)",
      freezeAll: true,
      ohssStrategy: null,
      sources: PROTOCOLES_ESHRE.duostim!,
    },
    {
      id: "naturel",
      icon: "🌱",
      name: "Cycle naturel modifié",
      type: "Réserve ovarienne très basse, au choix du clinicien",
      dose: "Cycle naturel modifié",
      trigger: "hCG recombinante ou urinaire (R096)",
      strategy: "Suivi du follicule dominant",
      meds: ["Déclenchement selon le follicule dominant"],
      pros: "Possible en cas de réserve très basse (R019)",
      cons: "Probablement pas en routine chez les faibles répondeuses (R018)",
      indication:
        p.reponseAttendue === "faible"
          ? "Réponse faible attendue : option au choix du clinicien (R018, R019)"
          : "Réserve ovarienne très basse (R019)",
      freezeAll: false,
      ohssStrategy: null,
      sources: PROTOCOLES_ESHRE.naturel!,
    },
  ];
  // Protocole mis en avant : antagoniste (R022 ; R014 si forte réponse ; R063 en préservation médicale).
  protos.forEach((pt) => {
    pt.recommended = pt.id === "antagoniste";
  });
  return protos;
}

export function generateCalendar(proto: IvfProtocolOption, _p: IvfPatientProfile, ohss: OhssRiskResult): IvfCalendarDay[] {
  const forte = ohss.level === "high";
  const sousAgoniste = proto.id === "long";
  const declenchementAgoniste = !sousAgoniste && (forte || proto.id === "ppos" || proto.id === "duostim");
  const freezeAll = proto.freezeAll || forte;
  const days: IvfCalendarDay[] = [];
  if (sousAgoniste) {
    days.push({ day: "Cycle précédent", type: "injection", title: "Désensibilisation par agoniste de la GnRH", detail: "Protocole long (R021)", tags: ["injection"] });
  }
  if (proto.id === "naturel") {
    days.push({ day: "Début de cycle", type: "monitoring", title: "Suivi du follicule dominant", detail: "Cycle naturel modifié (R019)", tags: ["echo"] });
  } else {
    days.push({ day: "Début de stimulation", type: "key", title: "Gonadotrophines", detail: proto.dose, tags: ["injection"] });
  }
  if (proto.id === "antagoniste" || proto.id === "duostim") {
    days.push({
      day: "Stimulation",
      type: "injection",
      title: "Antagoniste de la GnRH",
      detail: `Protocole fixe probablement préférable au flexible (${court(PROTOCOLES_ESHRE.antagoniste![1]!.ragId)})`,
      tags: ["injection"],
    });
  }
  if (proto.id === "ppos") {
    days.push({
      day: "Stimulation",
      type: "injection",
      title: "Progestatif oral (blocage hypophysaire)",
      detail: `Freeze-all prévu (${court(PROTOCOLES_ESHRE.ppos![0]!.ragId)})`,
      tags: ["injection"],
    });
  }
  days.push({
    day: "Stimulation",
    type: "monitoring",
    title: "Monitorage échographique",
    detail: `Taille et nombre des follicules par ovaire. ${MONITORAGE.map((m) => `${m.texte} (${court(m.ragId)})`).join(". ")}.`,
    tags: ["echo"],
  });
  days.push({
    day: "Déclenchement",
    type: "trigger",
    title: "🎯 Déclenchement : " + (declenchementAgoniste ? "agoniste de la GnRH" : "hCG"),
    detail:
      `${DECLENCHEMENT.taille.texte} (${court(DECLENCHEMENT.taille.ragId)}). ` +
      (declenchementAgoniste
        ? `${DECLENCHEMENT.triptoreline.texte} (${court(DECLENCHEMENT.triptoreline.ragId)}).`
        : `${DECLENCHEMENT.hcg.texte} (${court(DECLENCHEMENT.hcg.ragId)}).`) +
      " Heure exacte à noter ; intervalle jusqu'à la ponction : source en attente dans le RAG.",
    tags: ["trigger"],
  });
  days.push({
    day: "Ponction",
    type: "ponction",
    title: "🥚 Ponction ovocytaire",
    detail: freezeAll ? "Freeze-all : vitrification, transfert différé (R114, R120)" : "Transfert frais possible",
    tags: ["ponction"],
  });
  if (proto.id === "duostim") {
    days.push({ day: "Phase lutéale", type: "key", title: "Deuxième stimulation (DuoStim)", detail: "Deuxième déclenchement et deuxième ponction (R061)", tags: ["injection"] });
  }
  days.push({
    day: freezeAll ? "Cycle ultérieur" : "Après la ponction",
    type: "monitoring",
    title: freezeAll ? "🧊 Transfert d'embryon congelé" : "🤝 Transfert embryonnaire frais",
    detail: `${SOUTIEN_LUTEAL.texte} (${court(SOUTIEN_LUTEAL.ragId)}) ; posologies usuelles : R105.`,
    tags: ["echo"],
  });
  days.push({ day: "Après le transfert", type: "monitoring", title: "β-hCG plasmatique", detail: "Délai du dosage : source en attente dans le RAG.", tags: ["labo"] });
  return days;
}

function buildExplanation(p: IvfPatientProfile, pos: PoseidonResult, bol: BolognaResult, resp: OvarianResponseResult, ohss: OhssRiskResult): string {
  const pts: string[] = [];
  pts.push(`Patiente de ${p.age ?? "?"} ans. ` + (pos.group == null ? `POSEIDON : ${pos.desc}.` : `POSEIDON groupe ${pos.group} (${pos.desc}).`));
  if (p.amh !== null) pts.push(`AMH ${p.amh} ng/mL.`);
  if (p.afc !== null) pts.push(`CFA ${p.afc} follicules.`);
  pts.push("AMH ou CFA pour prédire la réponse (ESHRE 2025, R001) ; ni l'âge ni l'IMC (R002).");
  if (bol.positive) pts.push(`Critères de Bologne remplis (${bol.criteria}/3) : ${bol.details.join(", ")}.`);
  if (p.endo === "stade34") pts.push("Endométriose sévère : pas de protocole de stimulation dont la supériorité soit démontrée (ESHRE).");
  pts.push(`${resp.responseType}. ${ohss.label} : ${ohss.strategy}.`);
  return pts.join(" ");
}

export function analyzeIVF(profile: IvfPatientProfile, patientId: string): IvfAnalysis {
  const pos = classifyPoseidon(profile);
  const bol = classifyBologna(profile);
  const resp = classifyOvarianResponse(profile);
  const ohss = evaluerForteReponse(profile);
  const protos = generateProtocols(profile, pos, bol, resp);
  const rec = protos.find((x) => x.recommended) ?? protos[0]!;
  return {
    id: "ivf_" + Date.now(),
    patientId,
    poseidon: pos,
    bologna: bol,
    response: resp,
    ohss,
    protocols: protos,
    calendar: generateCalendar(rec, profile, ohss),
    explanation: buildExplanation(profile, pos, bol, resp, ohss),
    selectedProtocolId: rec.id,
    createdAt: new Date().toISOString(),
    version: VERSION_MOTEUR_PMA,
  };
}

export function selectProtocol(analysis: IvfAnalysis, protocolId: string, profile: IvfPatientProfile): IvfAnalysis {
  const proto = analysis.protocols.find((x) => x.id === protocolId);
  if (!proto) return analysis;
  return { ...analysis, selectedProtocolId: protocolId, calendar: generateCalendar(proto, profile, analysis.ohss) };
}

/** Analyse à jour : une analyse enregistrée par une version antérieure du moteur est recalculée (sans être réécrite). */
export function analyseAJour(analysis: IvfAnalysis | null, profile: IvfPatientProfile | null, patientId: string): IvfAnalysis | null {
  if (!analysis || analysis.version === VERSION_MOTEUR_PMA || !profile || profile.age == null) return analysis;
  const neuve = analyzeIVF(profile, patientId);
  const choisi = neuve.protocols.find((x) => x.id === analysis.selectedProtocolId);
  return choisi ? selectProtocol(neuve, choisi.id, profile) : neuve;
}
