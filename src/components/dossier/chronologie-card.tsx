"use client";

import { useMemo, useState } from "react";
import type { ConsultationEntry, PatientSnapshot } from "@/types/domain";
import { chronologie, type ElementChrono } from "@/lib/workflow/chronologie";
import { AlarmClock, Baby, CalendarClock, ChartLine, Egg, Flag, FlaskConical, Handshake, Microscope, Milk, Pin, Radar, Stethoscope, Syringe, TriangleExclamationPoint, type LucideIcon } from "lucide-react";

const fr = (iso: string) => {
  const t = new Date(`${iso.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? iso : t.toLocaleDateString("fr-FR");
};

const ICONES: Record<ElementChrono["nature"], LucideIcon> = {
  consultation: Stethoscope,
  bio: FlaskConical,
  echo: Radar,
  accouchement: Baby,
  post_partum: Milk,
  monitorage: ChartLine,
  ponction: Egg,
  laboratoire: Microscope,
  transfert: Handshake,
  stimulation: Syringe,
  declenchement: AlarmClock,
  complication: TriangleExclamationPoint,
  decision: Pin,
  jalon: Flag,
  attendu: CalendarClock,
};

/** Chronologie unique de la patiente, filtrable par épisode (phase 4, incrément 3). Lecture seule. */
export function ChronologieCard({ draft, historique }: { draft: PatientSnapshot; historique: ConsultationEntry[] }) {
  const { episodes, elements } = useMemo(() => chronologie(draft, historique), [draft, historique]);
  const [filtre, setFiltre] = useState<string>("tout");
  const visibles = filtre === "tout" ? elements : filtre === "hors" ? elements.filter((e) => !e.episodes.length) : elements.filter((e) => e.episodes.includes(filtre));
  const horsEpisode = elements.filter((e) => !e.episodes.length).length;

  return (
    <section className="space-y-4" aria-labelledby="chrono-titre">
      <h3 id="chrono-titre" className="text-sm font-bold text-[var(--ink)]">
        Chronologie
      </h3>
      <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrer par épisode">
        {[
          { id: "tout", libelle: `Tout (${elements.length})` },
          ...episodes.map((e) => ({ id: e.id, libelle: `${e.libelle} (${elements.filter((x) => x.episodes.includes(e.id)).length})` })),
          ...(horsEpisode ? [{ id: "hors", libelle: `Hors épisode (${horsEpisode})` }] : []),
        ].map((f) => (
          <button
            key={f.id}
            type="button"
            aria-pressed={filtre === f.id}
            className={`rounded-full border px-3 py-1 text-xs font-semibold ${filtre === f.id ? "border-[var(--teal)] bg-[var(--teal-pale)] text-[var(--accent-texte)]" : "border-[var(--border)] bg-white text-[var(--ink-mid)]"}`}
            onClick={() => setFiltre(f.id)}
          >
            {f.libelle}
          </button>
        ))}
      </div>
      {visibles.length ? (
        <ol className="space-y-2">
          {visibles.map((e) => (
            <li key={e.id} className={`flex gap-3 rounded-lg border px-3 py-2 ${e.prevu ? "border-dashed border-[var(--border)] bg-transparent" : "border-[var(--border)] bg-white"}`}>
              <span className="chrono-ico">{(() => { const Icone = ICONES[e.nature]; return <Icone className="ds-ico" aria-hidden />; })()}</span>
              <div className="min-w-0">
                <div className="text-xs font-semibold text-[var(--accent-texte)]">
                  {fr(e.date)}
                  {e.prevu ? <span className="ml-2 font-normal text-[var(--muted)]">prévu</span> : null}
                </div>
                <div className="text-sm text-[var(--ink)]">{e.libelle}</div>
                {e.detail ? <div className="text-xs text-[var(--muted)]">{e.detail}</div> : null}
              </div>
            </li>
          ))}
        </ol>
      ) : (
        <p className="py-8 text-center text-sm text-[var(--muted)]">Aucun événement daté pour ce filtre.</p>
      )}
    </section>
  );
}
