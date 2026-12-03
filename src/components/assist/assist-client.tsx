"use client";

import { useCallback, useMemo, useState } from "react";
import { useHawaeStore } from "@/stores/hawae-store";
import {
  profileFromSnapshot,
  runAssist,
} from "@/lib/assist";
import { PosteScores } from "./poste/poste-scores";
import { getPatientDisplayName } from "@/lib/patient-utils";

/** Objet vide stable : un `{}` neuf à chaque lecture du store relancerait le rendu sans fin. */
const AUCUN_PATIENT: Record<string, never> = {};

export function AssistClient() {
  const currentPatientId = useHawaeStore((s) => s.currentPatientId);
  const draft = useHawaeStore((s) => s.draft);
  const patientsMap = useHawaeStore((s) => {
    const id = s.currentUserId;
    if (!id) return AUCUN_PATIENT;
    return s.patientsByUser[id] ?? AUCUN_PATIENT;
  });
  const openPatient = useHawaeStore((s) => s.openPatient);
  const patchDraft = useHawaeStore((s) => s.patchDraft);

  const [loading, setLoading] = useState(false);

  const patient = draft ?? (currentPatientId ? patientsMap[currentPatientId] : null);

  const profil = useMemo(() => (patient ? profileFromSnapshot(patient) : null), [patient]);
  const result = useMemo(() => (profil ? runAssist(profil) : null), [profil]);

  const run = useCallback(() => {
    if (!patient) return;
    setLoading(true);
      try {
        const profile = profileFromSnapshot(patient);
        const r = runAssist(profile);
        if (useHawaeStore.getState().draft?.id === patient.id) patchDraft({
          hawaeAssistResultJson: JSON.stringify(r),
          hawaeAssistAt: new Date().toISOString(),
        });
      } finally {
        setLoading(false);
      }
  }, [patient, patchDraft]);

  const patientList = Object.values(patientsMap);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold tracking-tight text-[var(--ink)] sm:text-3xl">
            Hawae
          </h1>
          <p className="mt-1.5 text-sm text-[var(--muted)]">
            Évaluations cliniques locales · FGR · ROMA · POSEIDON · VTE
          </p>
        </div>
        <button
          type="button"
          disabled={!patient || loading}
          onClick={run}
          className="inline-flex min-h-[44px] items-center justify-center rounded-xl bg-gradient-to-r from-[var(--teal-deep)] to-[var(--teal-mid)] px-6 py-2.5 text-sm font-bold text-white shadow-md transition-opacity hover:opacity-95 disabled:opacity-50"
        >
          {loading ? "Analyse en cours…" : "Analyser le dossier actif"}
        </button>
      </div>

      <div className="grid gap-4 lg:grid-cols-[280px_1fr]">
        <aside className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
          <p className="mb-3 text-xs font-bold uppercase tracking-wider text-[var(--muted)]">
            Dossier actif
          </p>
          {patient ? (
            <div>
              <p className="font-semibold text-[var(--ink)]">
                {getPatientDisplayName(patient)}
              </p>
              <p className="mt-1 text-xs text-[var(--muted)]">
                {patient.specialite?.toUpperCase() || "—"}
                {patient.hawaeAssistAt
                  ? ` · Analyse ${new Date(patient.hawaeAssistAt).toLocaleString("fr-FR")}`
                  : ""}
              </p>
            </div>
          ) : (
            <p className="text-sm text-[var(--muted)]">
              Ouvrez un dossier depuis la liste ci-dessous ou le module Dossier.
            </p>
          )}
          <p className="mb-2 mt-5 text-xs font-bold uppercase tracking-wider text-[var(--muted)]">
            Autres dossiers
          </p>
          <ul className="max-h-48 space-y-1 overflow-y-auto">
            {patientList.slice(0, 20).map((p) => (
              <li key={p.id}>
                <button
                  type="button"
                  onClick={() => openPatient(p.id)}
                  className={`w-full rounded-lg px-2 py-1.5 text-left text-xs ${
                    p.id === currentPatientId
                      ? "bg-[var(--teal-pale)] font-semibold text-[var(--accent-texte)]"
                      : "hover:bg-[var(--cream)]"
                  }`}
                >
                  {getPatientDisplayName(p)}
                </button>
              </li>
            ))}
          </ul>
        </aside>

        <div className="min-w-0">
          <PosteScores
            profil={profil}
            result={result}
            vide={
              patient
                ? "Aucune analyse enregistrée — cliquez sur Analyser."
                : "Sélectionnez une patiente pour lancer notre assistante clinique Hawae."
            }
          />
        </div>
      </div>
    </div>
  );
}
