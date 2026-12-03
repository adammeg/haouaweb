"use client";

import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";
import { prochaineAction, progressionEpisode } from "@/lib/workflow/progression";
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { computeCompleteness, patientAgeYears } from "@/lib/patient-utils";
import { ChevronDown, ChevronLeft, TriangleExclamationPoint } from "lucide-react";
import { buildPatientSubtitle, dossierDisplayName } from "@/lib/dossier/patient-meta";
import { knownAllergies } from "@/lib/dossier/dossier-nav";
import { useSyncStatus } from "@/stores/sync-status";
import { planSocleMigration, socleValue } from "@/lib/dossier/socle";

const URGENCE: Record<string, string> = { haute: "Urgent", moyenne: "À faire", basse: "À prévoir" };

/** Progression de l'épisode en cours et prochaine action suggérée (phase 4, incrément 4). */
function EpisodeEnCours({ draft, history }: { draft: PatientSnapshot; history: ConsultationEntry[] }) {
  const prog = useMemo(() => progressionEpisode(draft), [draft]);
  const action = useMemo(() => prochaineAction(draft, history), [draft, history]);
  if (!prog && !action) return null;
  return (
    <div className="pb-episode">
      {prog ? (
        <div className="pb-progress">
          <div className="pb-progress-head">
            <strong>{prog.titre}</strong>
            {prog.detail ? <span>{prog.detail}</span> : null}
          </div>
          {prog.ratio != null ? (
            <div className="pb-progress-bar" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(prog.ratio * 100)} aria-label={prog.titre}>
              <span style={{ width: `${Math.round(prog.ratio * 100)}%` }} />
            </div>
          ) : null}
          {prog.etapes ? (
            <ol className="pb-steps">
              {prog.etapes.map((e) => (
                <li key={e.libelle} className={e.faite ? "done" : ""}>
                  {e.libelle}
                </li>
              ))}
            </ol>
          ) : null}
        </div>
      ) : null}
      {action ? (
        <p className={`pb-next ${action.urgence}`}>
          <span className="pb-next-tag">{URGENCE[action.urgence]}</span> Prochaine action : {action.libelle}{" "}
          <Link href="/a-traiter">Voir « À traiter »</Link>
        </p>
      ) : null}
    </div>
  );
}

/** Conclusion de la dernière consultation terminée, rappelée à la suivante (02/12/2026). */
function DerniereConclusion({ history }: { history: ConsultationEntry[] }) {
  const c = history.find((h) => h.cloture);
  if (!c?.cloture) return null;
  const date = new Date(c.cloture.le).toLocaleDateString("fr-FR");
  const attente = c.cloture.statut === "attente";
  return (
    <p className={`pb-derniere${attente ? " attente" : ""}`}>
      <span className="pb-derniere-tag">
        {attente ? "En attente de complément" : "Dernier diagnostic"} · consultation du {date}
      </span>
      {c.cloture.texte}
    </p>
  );
}

type Props = {
  draft: PatientSnapshot;
  history: ConsultationEntry[];
  saving: boolean;
  pdfBusy: boolean;
  onClose: () => void;
  onTerminer: () => void;
  onNewConsultation: () => void;
  onOrdonnance?: () => void;
  onCrOp?: () => void;
  onWaiting: () => void;
  onPdf: () => void;
  onEcho: () => void;
};

function SaveState({ saving }: { saving: boolean }) {
  const sync = useSyncStatus((s) => s.state);
  if (!saving && sync === "error") {
    return (
      <span className="pb-save error" role="alert">
        Non synchronisé : conservé sur ce poste
      </span>
    );
  }
  const busy = saving || sync === "pending" || sync === "idle";
  return (
    <span className={`pb-save ${busy ? "" : "ok"}`} role="status">
      {saving || sync === "pending"
        ? "Enregistrement…"
        : sync === "saved"
          ? "Enregistré sur le serveur"
          : "Conservé sur ce poste"}
    </span>
  );
}

/** Alerte de synchronisation seule, gardée visible sur la ligne fine : un dossier non envoyé au serveur se signale. */
function AlerteSynchro({ saving }: { saving: boolean }) {
  const sync = useSyncStatus((s) => s.state);
  if (saving || sync !== "error") return null;
  return (
    <span className="pb-save error" role="alert">
      Non synchronisé
    </span>
  );
}

const CLE_DEPLIE = "hawae:bandeau-deplie";

export function PatientBanner(p: Props) {
  const { draft } = p;
  const menu = useRef<HTMLDetailsElement>(null);
  // Bandeau sur une ligne par défaut (demande du 03/12/2026) : nom, âge, terme, allergies connues, boutons ; le reste
  // (parcours, dernière conclusion, traitements, sauvegarde) derrière « Détails ». Choix mémorisé sur le poste.
  const [deplie, setDeplie] = useState(false);
  useEffect(() => {
    try {
      if (localStorage.getItem(CLE_DEPLIE) === "1") setDeplie(true);
    } catch {}
  }, []);
  const basculer = () => {
    const v = !deplie;
    setDeplie(v);
    try {
      localStorage.setItem(CLE_DEPLIE, v ? "1" : "0");
    } catch {}
  };
  const allergies = knownAllergies(draft, p.history);
  // Tant que deux groupes contradictoires n'ont pas été tranchés, aucun des deux n'est affiché seul.
  const groupConflict = draft.socleMigrated
    ? undefined
    : planSocleMigration(draft).conflicts.find((c) => c.key === "o_grp");
  const groupValue = socleValue(draft, "o_grp");
  const group = groupConflict
    ? { text: groupConflict.values.map((v) => v.value).join(" ou "), disputed: true }
    : groupValue
      ? { text: groupValue, disputed: false }
      : null;

  useEffect(() => {
    function close(e: Event) {
      const m = menu.current;
      if (!m?.open) return;
      if (e instanceof KeyboardEvent) {
        if (e.key !== "Escape") return;
        m.querySelector("summary")?.focus();
      } else if (m.contains(e.target as Node)) return;
      m.open = false;
    }
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", close);
    return () => {
      document.removeEventListener("pointerdown", close);
      document.removeEventListener("keydown", close);
    };
  }, []);

  const run = (fn?: () => void) => () => {
    if (menu.current) menu.current.open = false;
    fn?.();
  };

  const actions = (ligne: boolean) => (
    <div className="pb-actions">
      <button
        type="button"
        className="pb-btn"
        onClick={p.onTerminer}
        aria-label={ligne ? "Terminer la consultation" : undefined}
        title={ligne ? "Terminer la consultation" : undefined}
      >
        {ligne ? "Terminer" : "Terminer la consultation"}
      </button>
      {p.onOrdonnance ? (
        <button type="button" className="pb-btn primary" onClick={p.onOrdonnance}>
          Ordonnance
        </button>
      ) : null}
      <details ref={menu} className="pb-menu">
        <summary className="pb-btn">Actions</summary>
        <div>
          <button type="button" onClick={run(p.onNewConsultation)}>Nouvelle consultation</button>
          <button type="button" onClick={run(p.onWaiting)}>Envoyer en salle d&apos;attente</button>
          {p.onCrOp ? (
            <button type="button" onClick={run(p.onCrOp)}>Compte rendu opératoire</button>
          ) : null}
          <button type="button" onClick={run(p.onEcho)}>Lire une image d&apos;écho</button>
          <button type="button" disabled={p.pdfBusy} onClick={run(p.onPdf)}>
            {p.pdfBusy ? "Création du PDF…" : "Exporter le dossier en PDF"}
          </button>
          <Link href="/bridge">Ouvrir le bridge écho</Link>
        </div>
      </details>
    </div>
  );

  const age = patientAgeYears(draft.ddn);
  const meta = [age != null ? `${age} ans` : null, draft.specialite === "obst" && draft.o_terme ? draft.o_terme : null]
    .filter(Boolean)
    .join(" · ");

  if (!deplie) {
    return (
      <section className="patient-banner pb-ligne" aria-label="Patiente">
        <button type="button" className="pb-back" onClick={p.onClose} aria-label="Retour à la liste des patientes" title="Patientes">
          <ChevronLeft className="ds-ico" aria-hidden />
        </button>
        <h1 className="pb-ligne-nom">{dossierDisplayName(draft)}</h1>
        {meta ? <span className="pb-ligne-meta">{meta}</span> : null}
        {allergies ? (
          <span className="pb-ligne-alerte" title={allergies.from ? "Allergies d'une consultation précédente, à confirmer" : "Allergies"}>
            <TriangleExclamationPoint className="ds-ico" aria-hidden />
            <span className="sr-only">Allergies : </span>
            {allergies.text}
            {allergies.from ? " (à confirmer)" : null}
          </span>
        ) : null}
        {group?.disputed ? <span className="pb-ligne-alerte">Groupe à vérifier</span> : null}
        <AlerteSynchro saving={p.saving} />
        {actions(true)}
        <button type="button" className="pb-ligne-details" aria-expanded={false} onClick={basculer}>
          Détails <ChevronDown className="ds-ico" aria-hidden />
        </button>
      </section>
    );
  }

  return (
    <section className="patient-banner" aria-label="Patiente">
      <button type="button" className="pb-back" onClick={p.onClose}>
        <span aria-hidden>‹</span> Patientes
      </button>
      <div className="pb-main">
        <div className="pb-id">
          <h1>{dossierDisplayName(draft)}</h1>
          <p>{buildPatientSubtitle(draft)}</p>
        </div>
        <dl className="pb-facts">
          <div className={`pb-fact-cle${allergies ? " alert" : ""}`}>
            <dt>Allergies</dt>
            <dd>
              {allergies ? allergies.text : "Non renseignées"}
              {allergies?.from
                ? ` (consultation du ${new Date(allergies.from).toLocaleDateString("fr-FR")}, à confirmer)`
                : null}
            </dd>
          </div>
          {draft.specialite === "obst" && draft.o_terme ? (
            <div className="pb-fact-cle">
              <dt>Terme</dt>
              <dd>{draft.o_terme}</dd>
            </div>
          ) : null}
          {group ? (
            <div className={group.disputed ? "alert" : ""}>
              <dt>Groupe</dt>
              <dd>{group.disputed ? `${group.text} : à vérifier` : group.text}</dd>
            </div>
          ) : null}
          {draft.traitements?.trim() ? (
            <div>
              <dt>Traitements</dt>
              <dd>{draft.traitements}</dd>
            </div>
          ) : null}
        </dl>
        {actions(false)}
      </div>
      <button type="button" className="pb-deplier" aria-expanded onClick={basculer}>
        Réduire le bandeau
      </button>
      <DerniereConclusion history={p.history} />
      <EpisodeEnCours draft={draft} history={p.history} />
      <div className="pb-foot">
        <SaveState saving={p.saving} />
        <span>Dossier complété à {computeCompleteness(draft)} %</span>
      </div>
    </section>
  );
}
