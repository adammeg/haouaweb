"use client";

import dynamic from "next/dynamic";
import { useRouter } from "next/navigation";
import { revelerOnglet } from "@/lib/ui/reveler-onglet";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useHawaeStore } from "@/stores/hawae-store";
import { EVENEMENT_DOSSIER } from "@/lib/raccourcis";
import { useModulesStore, useModulesWorkspace } from "@/stores/modules-store";
import { EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { addPatientToWaitingQueue } from "@/lib/waiting-room/register-arrival";
import { todayIso } from "@/lib/waiting-room/utils";
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { dossierStages, type DossierTabId } from "@/lib/dossier/dossier-nav";
import { PatientBanner } from "@/components/dossier/patient-banner";
import { DossierAlertsBar } from "@/components/dossier/dossier-alerts-bar";
import { AnamneseTab } from "@/components/dossier/anamnese-tab";
import { confirmer } from "@/components/ui/dialogue";
import { usePractitionerStore } from "@/stores/practitioner-store";

/**
 * Onglets et outils chargés à la demande (phase 4, incrément 7) : seule l'anamnèse, onglet d'ouverture, est dans le
 * premier chargement du dossier.
 */
function Chargement() {
  return <p className="socle-empty">Chargement…</p>;
}
const BioCurvesPanel = dynamic(() => import("@/components/dossier/bio-curves-panel").then((m) => m.BioCurvesPanel), { loading: Chargement });
const DossierChecklistTab = dynamic(() => import("@/components/dossier/dossier-checklist-tab").then((m) => m.DossierChecklistTab), { loading: Chargement });
const OcrCameraModal = dynamic(() => import("@/components/echo/ocr-camera-modal").then((m) => m.OcrCameraModal), { loading: () => null });
const HawaeUnifiedPanel = dynamic(() => import("@/components/ia/hawae-unified-panel").then((m) => m.HawaeUnifiedPanel), { loading: Chargement });
const ExamenCliniqueTab = dynamic(() => import("@/components/dossier/examen-clinique-tab").then((m) => m.ExamenCliniqueTab), { loading: Chargement });
const SignesUrgenceCard = dynamic(() => import("@/components/dossier/signes-urgence-card").then((m) => m.SignesUrgenceCard), { loading: Chargement });
const SituationsCliniquesCard = dynamic(() => import("@/components/dossier/situations-cliniques-card").then((m) => m.SituationsCliniquesCard), { loading: Chargement });
const ExamensBilansTab = dynamic(() => import("@/components/dossier/examens-bilans-tab").then((m) => m.ExamensBilansTab), { loading: Chargement });
const PmaClient = dynamic(() => import("@/components/pma/pma-client").then((m) => m.PmaClient), { loading: Chargement });
const ProtocolesClient = dynamic(() => import("@/components/protocoles/protocoles-client").then((m) => m.ProtocolesClient), { loading: Chargement });
const RappelsClient = dynamic(() => import("@/components/rappels/rappels-client").then((m) => m.RappelsClient), { loading: Chargement });
const DocumentsHub = dynamic(() => import("@/components/documents/documents-hub").then((m) => m.DocumentsHub), { loading: Chargement });
const DocumentsClient = dynamic(() => import("@/components/documents/documents-client").then((m) => m.DocumentsClient), { loading: Chargement });
const DossierScoresTab = dynamic(() => import("@/components/scores/dossier-scores-tab").then((m) => m.DossierScoresTab), { loading: Chargement });
const DossierHistoriqueTab = dynamic(() => import("@/components/dossier/dossier-tab-panels").then((m) => m.DossierHistoriqueTab), { loading: Chargement });
const JournalAuditCard = dynamic(() => import("@/components/dossier/journal-audit-card").then((m) => m.JournalAuditCard), { loading: Chargement });
const ChronologieCard = dynamic(() => import("@/components/dossier/chronologie-card").then((m) => m.ChronologieCard), { loading: Chargement });

type Props = {
  draft: PatientSnapshot;
  tab: DossierTabId;
  onTab: (t: DossierTabId) => void;
  onField: (p: Record<string, string | undefined>) => void;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
  onClose: () => void;
  onTerminer: () => void;
  onNewConsultation: () => void;
  history: ConsultationEntry[];
  onLoadConsultation: (id: string) => void;
  onDeleteConsultation: (id: string) => void;
  saveStatus: "saved" | "saving" | "idle";
  onOpenOrdonnance?: () => void;
  onOpenCrOp?: () => void;
};

export function DossierFormView({
  draft,
  tab,
  onTab,
  onField,
  patchDraft,
  onClose,
  onTerminer,
  onNewConsultation,
  history,
  onLoadConsultation,
  onDeleteConsultation,
  saveStatus,
  onOpenOrdonnance,
  onOpenCrOp,
}: Props) {
  const router = useRouter();
  const [ocrOpen, setOcrOpen] = useState(false);
  const [pdfBusy, setPdfBusy] = useState(false);
  const [wrToast, setWrToast] = useState<string | null>(null);

  const patientsMap = useHawaeStore((s) => {
    const id = s.currentUserId;
    if (!id) return EMPTY_PATIENTS_MAP;
    return s.patientsByUser[id] ?? EMPTY_PATIENTS_MAP;
  });
  const saveDraft = useHawaeStore((s) => s.saveDraft);
  const ws = useModulesWorkspace();
  const addWaiting = useModulesStore((s) => s.addWaiting);

  const queueToday = useMemo(
    () => ws.waitingQueue.filter((e) => e.date === todayIso()),
    [ws.waitingQueue],
  );

  const stages = useMemo(() => dossierStages(draft.specialite), [draft.specialite]);
  const stage = stages.find((s) => s.tabs.some((t) => t.id === tab)) ?? stages[0]!;
  const position = stage.tabs.findIndex((t) => t.id === tab);
  const nextTab = stage.tabs[position + 1];
  const lastTabs = useRef<Record<string, DossierTabId>>({});
  useEffect(() => {
    lastTabs.current[stage.id] = tab;
  }, [stage.id, tab]);

  // Sur mobile, l'onglet actif est ramené dans la rangée visible (sinon il peut rester caché hors de l'écran).
  useEffect(() => {
    revelerOnglet(document.getElementById(`dossier-tab-${tab}`));
  }, [tab]);

  function openStage(id: string) {
    const target = stages.find((s) => s.id === id)!;
    const last = lastTabs.current[id];
    onTab(target.tabs.some((t) => t.id === last) ? last! : target.tabs[0]!.id);
  }

  // Raccourcis clavier du dossier (phase 4, incrément 6) : « o » ordonnance, « 1 » à « 4 » étapes.
  const raccourci = useRef<(c: string) => void>(() => undefined);
  raccourci.current = (c: string) => {
    if (c === "ordonnance") onOpenOrdonnance?.();
    const n = /^etape-(\d)$/.exec(c);
    if (n) {
      const cible = stages[Number(n[1]) - 1];
      if (cible) openStage(cible.id);
    }
  };
  useEffect(() => {
    const ecoute = (e: Event) => raccourci.current((e as CustomEvent<string>).detail);
    window.addEventListener(EVENEMENT_DOSSIER, ecoute);
    return () => window.removeEventListener(EVENEMENT_DOSSIER, ecoute);
  }, []);

  function moveTab(e: React.KeyboardEvent) {
    const n = stage.tabs.length;
    const to =
      e.key === "ArrowRight" ? (position + 1) % n
      : e.key === "ArrowLeft" ? (position + n - 1) % n
      : e.key === "Home" ? 0
      : e.key === "End" ? n - 1
      : -1;
    if (to < 0) return;
    e.preventDefault();
    onTab(stage.tabs[to]!.id);
    document.getElementById(`dossier-tab-${stage.tabs[to]!.id}`)?.focus();
  }

  const exportPdf = useCallback(() => {
    setPdfBusy(true);
    void import("@/lib/dossier/dossier-pdf").then((m) => m.generateDossierCompletPdf(draft, usePractitionerStore.getState().profile)).finally(() => setPdfBusy(false));
  }, [draft]);

  const sendToWaiting = useCallback(() => {
    saveDraft();
    const result = addPatientToWaitingQueue(
      draft.id,
      patientsMap,
      queueToday,
      addWaiting,
    );
    if (!result.ok) {
      setWrToast(result.error);
      setTimeout(() => setWrToast(null), 3000);
      if (result.error.includes("Déjà")) {
        router.push("/salle-attente");
      }
      return;
    }
    router.push("/salle-attente");
  }, [saveDraft, draft.id, patientsMap, queueToday, addWaiting, router]);

  return (
    <>
      {wrToast ? (
        <div className="fixed bottom-6 left-1/2 z-[200] -translate-x-1/2 rounded-lg border border-[var(--alerte-bord)] bg-[var(--alerte-fond)] px-4 py-2 text-sm font-medium text-[var(--alerte-texte-fort)] shadow-lg">
          {wrToast}
        </div>
      ) : null}

      <div className="dossier-app-body dossier-app-body--solo">
        <main className="dossier-main-content dossier-poste">
          <aside className="dossier-poste-patient" aria-label="Patiente">
          <PatientBanner
            draft={draft}
            history={history}
            saving={saveStatus === "saving"}
            pdfBusy={pdfBusy}
            onClose={onClose}
            onTerminer={onTerminer}
            onNewConsultation={onNewConsultation}
            onOrdonnance={onOpenOrdonnance}
            onCrOp={onOpenCrOp}
            onWaiting={sendToWaiting}
            onPdf={exportPdf}
            onEcho={() => setOcrOpen(true)}
          />

          <DossierAlertsBar draft={draft} />
          </aside>

          <div className="dossier-poste-travail">
          <nav
            className="stage-nav"
            aria-label="Étapes du dossier"
            style={{ "--n": stages.length, "--i": Math.max(0, stages.findIndex((s) => s.id === stage.id)) } as React.CSSProperties}
          >
            {stages.map((s) => (
              <button
                key={s.id}
                type="button"
                aria-current={s.id === stage.id ? "true" : undefined}
                onClick={() => openStage(s.id)}
              >
                {s.label}
              </button>
            ))}
          </nav>
          <div
            className="dossier-tabs stage-tabs"
            role="tablist"
            aria-label={`Sections : ${stage.label}`}
            onKeyDown={moveTab}
          >
            {stage.tabs.map((t) => (
              <button
                key={t.id}
                id={`dossier-tab-${t.id}`}
                type="button"
                role="tab"
                aria-selected={tab === t.id}
                aria-controls="dossier-panel"
                tabIndex={tab === t.id ? 0 : -1}
                className={`dossier-tab ${tab === t.id ? "active" : ""}`}
                onClick={() => onTab(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>

          <div
            key={tab}
            className="dossier-tab-panel"
            id="dossier-panel"
            role="tabpanel"
            aria-labelledby={`dossier-tab-${tab}`}
          >
            {tab === "anamnese" && (
              <AnamneseTab
                draft={draft}
                onField={onField}
                onNavigateTab={onTab}
                patchDraft={patchDraft}
              />
            )}
            {tab === "examen" && (
              <>
                <SignesUrgenceCard draft={draft} patchDraft={patchDraft} />
                <SituationsCliniquesCard draft={draft} patchDraft={patchDraft} />
                <ExamenCliniqueTab draft={draft} onField={onField} />
              </>
            )}
            {tab === "bilans" && <ExamensBilansTab draft={draft} onField={onField} patchDraft={patchDraft} />}
            {tab === "pma" && <PmaClient patientId={draft.id} embedded />}
            {tab === "scores" && <DossierScoresTab draft={draft} />}
            {tab === "hawae" && <HawaeUnifiedPanel draft={draft} />}
            {tab === "checklist" && <DossierChecklistTab draft={draft} />}
            {tab === "chronologie" && <ChronologieCard draft={draft} historique={history} />}
            {tab === "historique" && (
              <div className="space-y-6">
                <BioCurvesPanel entries={history} draft={draft} />
                <DossierHistoriqueTab
                  entries={history}
                  onLoad={async (id) => {
                    if (!(await confirmer("Ouvrir cette consultation remplace la consultation en cours dans le dossier. Les allergies actuelles sont conservées.", { titre: "Ouvrir une consultation", libelleOk: "Ouvrir" }))) return;
                    onLoadConsultation(id);
                    onTab("anamnese");
                  }}
                  onDelete={onDeleteConsultation}
                />
                <JournalAuditCard patientId={draft.id} />
              </div>
            )}
            {tab === "docs" && (
              <div className="space-y-8">
                <DocumentsHub
                  draft={draft}
                  onOpenOrdonnance={onOpenOrdonnance}
                  onOpenCrOp={onOpenCrOp}
                />
                <DocumentsClient embedded patientId={draft.id} />
              </div>
            )}
            {tab === "certificat" && (
              <DocumentsHub draft={draft} />
            )}
            {tab === "protocoles" && <ProtocolesClient />}
            {tab === "rappels" && <RappelsClient />}
            {nextTab && stage.id === "consultation" ? (
              <div className="stage-next">
                <button
                  type="button"
                  className="pb-btn primary"
                  onClick={() => {
                    onTab(nextTab.id);
                    window.scrollTo({ top: 0 });
                  }}
                >
                  Continuer : {nextTab.label}
                </button>
              </div>
            ) : null}
          </div>
          </div>
        </main>
      </div>

      {ocrOpen ? (
        <OcrCameraModal
          open={ocrOpen}
          onClose={() => setOcrOpen(false)}
          onApply={(patch) => {
            onField(patch);
            setOcrOpen(false);
          }}
        />
      ) : null}

    </>
  );
}
