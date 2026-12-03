"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { nanoid } from "nanoid";
import "@/styles/pma.css";
import { useHawaeStore } from "@/stores/hawae-store";
import { EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { getPatientDisplayName } from "@/lib/patient-utils";
import { ivfProfileFromPatient } from "@/lib/pma/ivf-profile-mapper";
import {
  EMPTY_IVF_PROFILE,
  type IvfAnalysis,
  type IvfPatientProfile,
} from "@/lib/pma/ivf-types";
import type { IvfProfile, IvfCycleDay } from "@/types/modules";
import type { CalendrierCyclePma } from "@/types/domain";
import { cycleOuvert } from "@/lib/workflow/pma-cycle";
import { usePmaApi } from "@/components/pma/use-pma-api";
import { PmaProfileForm } from "@/components/pma/pma-profile-form";
import { PmaAnalysisPanel } from "@/components/pma/pma-analysis-panel";
import { PmaProtocolGrid } from "@/components/pma/pma-protocol-grid";
import { PmaCalendarPanel } from "@/components/pma/pma-calendar-panel";
import { CalendarDays, FlaskConical, FolderClock, Microscope, Pill, Sparkles, UserRound, type LucideIcon } from "lucide-react";
import { confirmer, informer } from "@/components/ui/dialogue";

const SECTIONS = [
  { id: "profil", label: "Profil" },
  { id: "reserve", label: "Réserve" },
  { id: "hormones", label: "Hormones" },
  { id: "historique", label: "Historique FIV" },
  { id: "analyse", label: "Analyse Hawae" },
  { id: "protocole", label: "Protocole" },
  { id: "calendrier", label: "Calendrier" },
] as const;

type SectionId = (typeof SECTIONS)[number]["id"];

type PmaClientProps = {
  /** Dossier patiente liée (mode intégré infertilité / AMP). */
  patientId?: string;
  /** Masque le sélecteur patient et adapte l'en-tête au dossier ouvert. */
  embedded?: boolean;
};

function calendarToCycleDays(analysis: IvfAnalysis): IvfCycleDay[] {
  return analysis.calendar.map((d, i) => ({
    day: i + 1,
    label: d.day,
    meds: d.title,
    notes: d.detail,
  }));
}

/** Icône de chaque section du module PMA (refonte de l'interface). */
const ICONES_SECTIONS: Record<string, LucideIcon> = {
  profil: UserRound,
  reserve: Microscope,
  hormones: FlaskConical,
  historique: FolderClock,
  analyse: Sparkles,
  protocole: Pill,
  calendrier: CalendarDays,
};

export function PmaClient({ patientId: boundPatientId, embedded = false }: PmaClientProps) {
  const pmaApi = usePmaApi();
  const patientsMap = useHawaeStore((s) => {
    const id = s.currentUserId;
    if (!id) return EMPTY_PATIENTS_MAP;
    return s.patientsByUser[id] ?? EMPTY_PATIENTS_MAP;
  });

  const [patientId, setPatientId] = useState(boundPatientId ?? "");
  const [section, setSection] = useState<SectionId>("profil");
  const [profile, setProfile] = useState<IvfPatientProfile>(EMPTY_IVF_PROFILE);
  const [analysis, setAnalysis] = useState<IvfAnalysis | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [cycles, setCycles] = useState<IvfProfile[]>([]);
  const draft = useHawaeStore((s) => s.draft);
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  // Point de départ du calendrier quand aucun cycle n'est ouvert (non enregistré).
  const [departLocal, setDepartLocal] = useState<CalendrierCyclePma | null>(null);

  useEffect(() => {
    if (boundPatientId) setPatientId(boundPatientId);
  }, [boundPatientId]);

  const patient = patientId ? patientsMap[patientId] : null;
  const patientName = patient ? getPatientDisplayName(patient) : "";
  // Dossier ouvert : le brouillon est la version la plus récente (faits du cycle saisis à l'instant).
  const dossierOuvert = draft && draft.id === patientId ? draft : null;
  const cyclePma = useMemo(() => {
    const snap = dossierOuvert ?? patient;
    return snap ? (cycleOuvert(snap) ?? null) : null;
  }, [dossierOuvert, patient]);
  const departCalendrier = cyclePma?.calendrier ?? departLocal;
  const departPersistant = Boolean(cyclePma && dossierOuvert);

  const changerDepart = useCallback(
    (c: CalendrierCyclePma) => {
      if (cyclePma && dossierOuvert) {
        patchDraft({ pma_cycles: (dossierOuvert.pma_cycles ?? []).map((x) => (x.id === cyclePma.id ? { ...x, calendrier: c } : x)) });
      } else {
        setDepartLocal(c);
      }
    },
    [cyclePma, dossierOuvert, patchDraft],
  );

  const visibleCycles = useMemo(() => {
    if (!embedded || !patientId) return cycles;
    return cycles.filter((c) => c.patientId === patientId);
  }, [cycles, embedded, patientId]);

  const patchProfile = useCallback(
    <K extends keyof IvfPatientProfile>(
      key: K,
      value: IvfPatientProfile[K],
    ) => {
      setProfile((prev) => {
        const next = { ...prev, [key]: value };
        if (patientId) pmaApi.scheduleSaveProfile(patientId, next);
        return next;
      });
    },
    [patientId, pmaApi],
  );

  useEffect(() => {
    if (embedded) return;
    pmaApi.listCycles().then(setCycles).catch(() => setCycles([]));
  }, [pmaApi, embedded]);

  useEffect(() => {
    if (!patientId) {
      setProfile(EMPTY_IVF_PROFILE);
      setAnalysis(null);
      return;
    }
    let cancelled = false;
    pmaApi.loadBundle(patientId, patient).then((bundle) => {
      if (!cancelled) {
        setProfile(bundle.profile);
        setAnalysis(bundle.analysis);
        setCycles(bundle.cycles);
      }
    });
    return () => {
      cancelled = true;
    };
  }, [patientId, patient, pmaApi]);

  const selectedProto = useMemo(() => {
    if (!analysis?.selectedProtocolId) return undefined;
    return analysis.protocols.find((p) => p.id === analysis.selectedProtocolId);
  }, [analysis]);

  async function runAnalysis() {
    if (!patientId) {
      void informer(embedded ? "Enregistrez la fiche patiente avant l'analyse PMA." : "Choisissez une patiente.", "Information manquante");
      return;
    }
    if (profile.age == null) {
      void informer("L'âge est obligatoire pour l'analyse.", "Information manquante");
      return;
    }
    setAnalyzing(true);
    setSection("analyse");
    try {
      const result = await pmaApi.analyze(patientId, profile);
      setAnalysis(result);
    } catch {
      void informer("Erreur lors de l'analyse. Vérifiez la connexion.", "Action impossible");
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleSelectProtocol(id: string) {
    if (!patientId || !analysis) return;
    try {
      const next = await pmaApi.selectProtocol(patientId, id);
      setAnalysis(next);
      setSection("calendrier");
    } catch {
      void informer("Impossible de mettre à jour le protocole.", "Action impossible");
    }
  }

  async function handleReset() {
    if (!patientId) return;
    if (!(await confirmer("Le profil et l'analyse PMA de cette patiente seront effacés.", { titre: "Réinitialiser la PMA", libelleOk: "Réinitialiser", danger: true })))
      return;
    try {
      await pmaApi.reset(patientId);
      if (patient) setProfile(ivfProfileFromPatient(patient));
      else setProfile(EMPTY_IVF_PROFILE);
      setAnalysis(null);
    } catch {
      void informer("Erreur lors de la réinitialisation.", "Action impossible");
    }
  }

  async function saveCycle() {
    if (!patientId || !patient || !analysis || !selectedProto) {
      void informer("Analysez et sélectionnez un protocole avant d'enregistrer le cycle.", "Information manquante");
      return;
    }
    const pr: IvfProfile = {
      id: "ivf_" + nanoid(8),
      patientId,
      patientName: getPatientDisplayName(patient),
      protocol: selectedProto.name,
      startDate: departCalendrier?.date || new Date().toISOString().slice(0, 10),
      poseidonGroup: analysis.poseidon.group == null ? undefined : "G" + analysis.poseidon.group,
      bolognaPor: analysis.bologna.positive,
      days: calendarToCycleDays(analysis),
      updatedAt: new Date().toISOString(),
    };
    try {
      await pmaApi.saveCycle(patientId, pr);
      const list = embedded
        ? (await pmaApi.loadBundle(patientId, patient)).cycles
        : await pmaApi.listCycles();
      setCycles(list);
    } catch {
      void informer("Erreur lors de l'enregistrement du cycle.", "Action impossible");
    }
  }

  async function handleDeleteCycle(cycleId: string, cyclePatientId?: string) {
    const pid = cyclePatientId ?? patientId;
    if (!pid) return;
    try {
      await pmaApi.deleteCycle(pid, cycleId);
      if (embedded && patient) {
        const bundle = await pmaApi.loadBundle(pid, patient);
        setCycles(bundle.cycles);
      } else {
        const list = await pmaApi.listCycles();
        setCycles(list);
      }
    } catch {
      void informer("Erreur lors de la suppression.", "Action impossible");
    }
  }

  if (embedded && !patientId) {
    return (
      <div className="rounded-2xl border border-dashed border-[var(--border)] bg-[var(--cream)] p-8 text-center text-sm text-[var(--muted)]">
        Enregistrez la fiche patiente (nom, prénom) pour activer le module PMA / FIV.
      </div>
    );
  }

  return (
    <div className={`pma-wrap space-y-4${embedded ? " pma-wrap--embedded" : ""}`}>
      <div className="pma-header-card">
        <div>
          {embedded ? (
            <h2 className="pma-header-title">
              PMA / FIV — {patientName || "Patiente"}
            </h2>
          ) : (
            <h1 className="pma-header-title">
              IVF / PMA Engine{" "}
              <span className="pma-engine-tag">Clinical Engine</span>
            </h1>
          )}
          <p className="pma-header-sub">
            {embedded
              ? "Profil, analyse POSEIDON, protocole et calendrier — synchronisé avec le dossier infertilité"
              : patientName ||
                "Sélectionnez une patiente — données synchronisées avec le dossier infertilité"}
          </p>
        </div>
        <div className="pma-header-actions">
          <button
            type="button"
            className="pma-btn secondary"
            disabled={!patientId}
            onClick={handleReset}
          >
            Réinitialiser
          </button>
          <button
            type="button"
            className="pma-btn gold"
            disabled={!patientId || analyzing}
            onClick={runAnalysis}
          >
            {analyzing ? "Analyse…" : "Analyser"}
          </button>
        </div>
      </div>

      {!embedded ? (
        <label className="block max-w-md text-sm">
          <span className="mb-1 block font-semibold">Patiente</span>
          <select
            className="w-full rounded-xl border px-3 py-2"
            value={patientId}
            onChange={(e) => setPatientId(e.target.value)}
          >
            <option value="">— Choisir —</option>
            {Object.values(patientsMap).map((p) => (
              <option key={p.id} value={p.id}>
                {getPatientDisplayName(p)}
              </option>
            ))}
          </select>
        </label>
      ) : null}

      <nav className="pma-subnav" aria-label="Sections PMA">
        {SECTIONS.map((s) => (
          <button
            key={s.id}
            type="button"
            className={"pma-subnav-btn" + (section === s.id ? " active" : "")}
            onClick={() => setSection(s.id)}
          >
            {(() => {
              const Icone = ICONES_SECTIONS[s.id];
              return Icone ? <Icone className="ds-ico" aria-hidden /> : null;
            })()}
            {s.label}
          </button>
        ))}
      </nav>

      {["profil", "reserve", "hormones", "historique"].includes(section) ? (
        <PmaProfileForm section={section} profile={profile} onPatch={patchProfile} />
      ) : null}

      {section === "analyse" ? (
        <div className="pma-section active">
          {analyzing ? (
            <div className="pma-card pma-empty">
              <p>Analyse clinique en cours…</p>
            </div>
          ) : analysis ? (
            <PmaAnalysisPanel analysis={analysis} />
          ) : (
            <div className="pma-card pma-empty">
              <Sparkles className="ds-empty-ico" aria-hidden />
              <p className="font-bold">Aucune analyse disponible</p>
              <p className="mt-2 text-sm text-[var(--muted)]">
                Renseignez le profil (âge, AMH, CFA) puis cliquez sur Analyser.
              </p>
              <button type="button" className="pma-btn primary mt-4" onClick={runAnalysis}>
                Lancer l&apos;analyse Hawae
              </button>
            </div>
          )}
        </div>
      ) : null}

      {section === "protocole" ? (
        <div className="pma-section active">
          {analysis ? (
            <PmaProtocolGrid
              analysis={analysis}
              selectedId={analysis.selectedProtocolId}
              onSelect={handleSelectProtocol}
            />
          ) : (
            <div className="pma-card pma-empty">
              <Pill className="ds-empty-ico" aria-hidden />
              <p className="font-bold">Protocoles non générés</p>
              <button type="button" className="pma-btn primary mt-4" onClick={runAnalysis}>
                Analyser pour générer les protocoles
              </button>
            </div>
          )}
        </div>
      ) : null}

      {section === "calendrier" ? (
        <div className="pma-section active space-y-4">
          {analysis ? (
            <PmaCalendarPanel
              analysis={analysis}
              selectedProto={selectedProto}
              patientName={patientName}
              patientId={patientId}
              patientTel={patient?.tel}
              cycle={cyclePma}
              depart={departCalendrier}
              onDepart={changerDepart}
              persistant={departPersistant}
            />
          ) : (
            <div className="pma-card pma-empty">
              <p className="text-sm text-[var(--muted)]">
                Lancez l&apos;analyse pour générer le calendrier.
              </p>
            </div>
          )}
          {analysis && selectedProto ? (
            <div className="flex flex-wrap items-center justify-end gap-3 text-sm">
              <span className="text-[var(--muted)]">Archiver ce protocole dans la liste des cycles :</span>
              <button
                type="button"
                onClick={saveCycle}
                className="rounded-xl border border-[var(--border)] px-4 py-2 font-semibold"
              >
                Enregistrer le cycle
              </button>
            </div>
          ) : null}
        </div>
      ) : null}

      <section className="mt-8">
        <h2 className="mb-3 font-bold">
          {embedded ? "Cycles de cette patiente" : "Cycles enregistrés"}
        </h2>
        {visibleCycles.length === 0 ? (
          <p className="text-sm text-[var(--muted)]">Aucun cycle enregistré.</p>
        ) : (
          <ul className="space-y-2">
            {visibleCycles.map((pr) => (
              <li
                key={pr.id}
                className="rounded-xl border bg-white px-4 py-3 text-sm"
              >
                {!embedded ? <strong>{pr.patientName}</strong> : null}
                {!embedded ? " — " : null}
                {pr.protocol} · début {pr.startDate}
                {pr.poseidonGroup ? " · POSEIDON " + pr.poseidonGroup : ""}
                {pr.bolognaPor ? " · Bologne POR" : ""}
                <button
                  type="button"
                  className="ml-3 text-xs text-[var(--danger-texte)]"
                  onClick={() => handleDeleteCycle(pr.id, pr.patientId)}
                >
                  Supprimer
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
