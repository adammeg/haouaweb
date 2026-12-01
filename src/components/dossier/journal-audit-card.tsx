"use client";

import { useState } from "react";
import type { EntreeAudit } from "@/lib/workflow/types";
import { LIBELLES_ACTIONS, lignesEntree } from "@/lib/workflow/journal";

type Etat = { statut: "ferme" } | { statut: "chargement" } | { statut: "erreur"; message: string } | { statut: "ok"; entrees: EntreeAudit[] };

const date = (s: string) => {
  const d = new Date(s);
  return Number.isNaN(d.getTime()) ? s : d.toLocaleString("fr-FR", { dateStyle: "short", timeStyle: s.length > 10 ? "short" : undefined });
};

/**
 * Journal d'audit de la patiente (phase 4, incrément 2) : lecture seule, chargé à la demande depuis le serveur
 * (`/api/workflow/journal`). Réservé au médecin.
 */
export function JournalAuditCard({ patientId }: { patientId: string }) {
  const [etat, setEtat] = useState<Etat>({ statut: "ferme" });

  const charger = async () => {
    setEtat({ statut: "chargement" });
    try {
      const r = await fetch(`/api/workflow/journal?patientId=${encodeURIComponent(patientId)}`, { credentials: "include", cache: "no-store" });
      if (r.status === 403) return setEtat({ statut: "erreur", message: "Journal réservé au médecin." });
      if (!r.ok) return setEtat({ statut: "erreur", message: "Journal indisponible : serveur ou base de données injoignable. Réessayez plus tard." });
      const j = (await r.json()) as { entrees: EntreeAudit[] };
      setEtat({ statut: "ok", entrees: j.entrees ?? [] });
    } catch {
      setEtat({ statut: "erreur", message: "Journal indisponible hors connexion." });
    }
  };

  return (
    <section className="rounded-xl border border-[var(--border)] bg-white p-4 shadow-sm" aria-labelledby="journal-audit-titre">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 id="journal-audit-titre" className="text-sm font-bold text-[var(--ink)]">
          Journal des décisions et modifications
        </h3>
        <button type="button" className="pb-btn" onClick={charger} disabled={etat.statut === "chargement"}>
          {etat.statut === "ok" ? "Actualiser" : etat.statut === "chargement" ? "Chargement…" : "Afficher le journal"}
        </button>
      </div>
      <p className="mt-1 text-xs text-[var(--muted)]">
        Créations, modifications champ par champ, clôtures, annulations, consentements et doubles vérifications, enregistrés à
        chaque synchronisation. Lecture seule.
      </p>
      {etat.statut === "erreur" ? (
        <p className="mt-3 text-sm text-[var(--danger,#b91c1c)]" role="alert">
          {etat.message}
        </p>
      ) : null}
      {etat.statut === "ok" ? (
        etat.entrees.length ? (
          <ol className="mt-3 space-y-3">
            {etat.entrees.map((e, i) => (
              <li key={`${e.at}-${e.action}-${i}`} className="border-l-2 border-[var(--teal-pale)] pl-3">
                <div className="text-xs font-semibold text-[var(--accent-texte)]">
                  {date(e.at)} · {LIBELLES_ACTIONS[e.action] ?? e.action}
                  {e.entite.type === "episode" ? " · épisode" : ""}
                </div>
                <ul className="mt-1 text-xs text-[var(--ink-mid)]">
                  {lignesEntree(e).slice(0, 12).map((l) => (
                    <li key={l}>{l}</li>
                  ))}
                  {e.changements.length > 12 ? <li>… et {e.changements.length - 12} autres champs</li> : null}
                </ul>
                {e.motif ? <p className="mt-1 text-xs italic text-[var(--muted)]">{e.motif}</p> : null}
              </li>
            ))}
          </ol>
        ) : (
          <p className="mt-3 text-sm text-[var(--muted)]">Aucune entrée pour cette patiente.</p>
        )
      ) : null}
    </section>
  );
}
