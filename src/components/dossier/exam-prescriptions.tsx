"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { annulerPrescription, prescrire, statutPrescription } from "@/lib/workflow/prescriptions";

const today = () => new Date().toISOString().slice(0, 10);
const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};

/**
 * Examens prescrits d'une carte d'examens : prescription datée, date de résultat attendue choisie par le médecin,
 * statut (en attente, en retard, reçu). Une prescription reçue se ferme d'elle-même quand l'examen daté est saisi.
 */
export function ExamPrescriptions({
  draft,
  patchDraft,
  kind,
  panels,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
  kind: "bio" | "echo";
  panels: { id: string; label: string }[];
}) {
  const [ouvert, setOuvert] = useState(false);
  const [panel, setPanel] = useState(panels[0]?.id ?? "");
  const [prescritLe, setPrescritLe] = useState(today());
  const [attenduLe, setAttenduLe] = useState("");
  const [erreur, setErreur] = useState("");
  const ids = new Set(panels.map((p) => p.id));
  const liste = (draft.examensPrescrits ?? []).filter((p) => p.kind === kind && ids.has(p.panel));
  const visibles = liste.filter((p) => {
    const s = statutPrescription(draft, p);
    return s.etat === "en_attente" || s.etat === "en_retard";
  });
  const label = (id: string) => panels.find((p) => p.id === id)?.label ?? id;

  const valider = () => {
    const patch = prescrire(draft, { kind, panel, prescritLe, ...(attenduLe ? { attenduLe } : {}) });
    if (!patch) {
      setErreur("Vérifiez les dates : le résultat attendu ne peut pas précéder la prescription.");
      return;
    }
    patchDraft(patch);
    setOuvert(false);
    setAttenduLe("");
    setErreur("");
  };

  if (!panels.length) return null;
  return (
    <div className="rx-bloc">
      <div className="rx-tete">
        <span className="rx-titre">Prescrits en attente de résultat ({visibles.length})</span>
        <button type="button" className="pb-btn" aria-expanded={ouvert} onClick={() => setOuvert((v) => !v)}>
          Prescrire
        </button>
      </div>
      {ouvert ? (
        <div className="rx-form">
          <label>
            Examen
            <select value={panel} onChange={(e) => setPanel(e.target.value)}>
              {panels.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Prescrit le
            <input type="date" value={prescritLe} onChange={(e) => setPrescritLe(e.target.value)} />
          </label>
          <label>
            Résultat attendu le (facultatif)
            <input type="date" value={attenduLe} min={prescritLe} onChange={(e) => setAttenduLe(e.target.value)} />
          </label>
          <button type="button" className="pb-btn primary" onClick={valider}>
            Enregistrer la prescription
          </button>
          {erreur ? <p className="rx-erreur">{erreur}</p> : null}
        </div>
      ) : null}
      {visibles.length ? (
        <ul className="rx-liste">
          {visibles.map((p) => {
            const s = statutPrescription(draft, p);
            return (
              <li key={p.id}>
                <span>
                  {label(p.panel)} · prescrit le {frDate(p.prescritLe)}
                  {p.attenduLe ? ` · attendu le ${frDate(p.attenduLe)}` : ""}
                </span>
                <span className={`rx-etat ${s.etat}`}>{s.etat === "en_retard" ? `En retard de ${s.retardJours} j` : "En attente"}</span>
                <button
                  type="button"
                  className="pb-btn"
                  onClick={() => {
                    const patch = annulerPrescription(draft, p.id);
                    if (patch) patchDraft(patch);
                  }}
                >
                  Annuler
                </button>
              </li>
            );
          })}
        </ul>
      ) : null}
    </div>
  );
}
