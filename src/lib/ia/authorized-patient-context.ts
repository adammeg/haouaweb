import { getWorkspaceByDoctorId } from "@/lib/db/workspace-repository";
import { buildDossierContextForIa } from "@/lib/ia/build-dossier-context";
import { retrieveRagEvidence, type RagHit } from "@/lib/rag/rag-engine";
import { clinicalRevision } from "./clinical-revision";
import { affichageActif, evaluerPourAffichage } from "@/lib/moteur/affichage-serveur";
import { blocContexteMoteur } from "@/lib/moteur/affichage";
import { buildRulesContextBlock } from "@/lib/rules/context-block";
import type { PatientSnapshot } from "@/types/domain";

export class AiPatientContextError extends Error {
  constructor(
    message: string,
    readonly status: 400 | 404 | 409,
  ) {
    super(message);
    this.name = "AiPatientContextError";
  }
}

function findPatient(
  patientsByUser: Record<string, Record<string, PatientSnapshot>>,
  patientId: string,
): PatientSnapshot | null {
  for (const patients of Object.values(patientsByUser)) {
    const patient = patients && Object.prototype.hasOwnProperty.call(patients, patientId) ? patients[patientId] : null;
    if (patient) return patient;
  }
  return null;
}

function ragQueryFor(patient: PatientSnapshot, question: string): string {
  return [
    patient.specialite,
    patient.motif?.slice(0, 300),
    patient.symptomes?.slice(0, 300),
    patient.o_terme && `grossesse ${patient.o_terme} SA`,
    patient.g_patho,
    patient.o_complic,
    patient.ec_conclusion,
    patient.i_cause_inf,
    patient.o_atcd_pe === "oui" && "prééclampsie",
    patient.o_atcd_vte === "oui" && "thrombose VTE",
    patient.i_atcd_ohss && patient.i_atcd_ohss !== "non" && "OHSS",
    question.slice(0, 400),
  ]
    .filter(Boolean)
    .join(" ")
    .slice(0, 1_500);
}

export async function loadAuthorizedAiPatient(doctorId: string, requestedPatientId: string): Promise<PatientSnapshot> {
  const patientId = requestedPatientId.trim();
  if (!patientId) throw new AiPatientContextError("Dossier manquant", 400);

  const workspace = await getWorkspaceByDoctorId(doctorId);
  const patient = workspace
    ? findPatient(workspace.workspace.patientsByUser, patientId)
    : null;
  if (!patient) {
    throw new AiPatientContextError(
      "Dossier introuvable ou non autorisé. Sauvegardez-le avant l'analyse IA.",
      404,
    );
  }
  return patient;
}

export async function buildAuthorizedAiContext(input: {
  doctorId: string;
  patientId: string;
  question?: string;
  expectedRevision?: string;
}): Promise<{ patient: PatientSnapshot; context: string; evidence: RagHit[]; revision: string; rulesSource: "python" | "typescript" }> {
  const patient = await loadAuthorizedAiPatient(input.doctorId, input.patientId);

  const revision = await clinicalRevision(patient);
  if (!input.expectedRevision || input.expectedRevision !== revision) {
    throw new AiPatientContextError("Le dossier enregistré a changé. Sauvegardez et relancez l'analyse.", 409);
  }
  // Phase 4 : règles du moteur clinique Python si l'affichage est activé (mêmes alertes que le dossier) ; en cas de
  // panne, règles du moteur TypeScript, avec la panne signalée au modèle.
  let blocRegles: string | undefined;
  let scoresAssistCouverts: string[] = [];
  let rulesSource: "python" | "typescript" = "typescript";
  if (affichageActif()) {
    const r = await evaluerPourAffichage(patient);
    if (r.ok) rulesSource = "python";
    if (r.ok) scoresAssistCouverts = r.vue.scores.flatMap((s) => (s.doublonAssist ? [s.doublonAssist] : []));
    blocRegles = r.ok ? blocContexteMoteur(r.vue, r.anomalies)
      : `${buildRulesContextBlock(patient)}\nMoteur clinique indisponible (${r.erreur}) : règles ci-dessus issues du moteur de secours.`;
  }
  const clinicalContext = buildDossierContextForIa(patient, { blocRegles, scoresAssistCouverts });
  const evidence = retrieveRagEvidence(input.question ?? "", ragQueryFor(patient, ""));
  return {
    patient,
    context: clinicalContext,
    evidence,
    revision,
    rulesSource,
  };
}
