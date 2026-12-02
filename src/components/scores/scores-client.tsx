"use client";

import { useState } from "react";
import {
  SCORE_GROUP_LABELS,
  SCORE_TABS,
  type ScoreGroup,
  type ScoreTab,
} from "./score-tabs";
import { Activity, Baby, ChartLine, CircleDot, ClipboardList, Dna, Droplet, Droplets, Flower2, HeartPulse, Hospital, Microscope, Ribbon, Ruler, Scan, TriangleExclamationPoint, type LucideIcon } from "lucide-react";

/** Icône de chaque calculateur (refonte de l'interface). */
const ICONES_SCORES: Record<string, LucideIcon> = {
  mfmu: Hospital,
  flamm: ClipboardList,
  bishop: CircleDot,
  manning: Baby,
  apgar: HeartPulse,
  hpp: Droplets,
  rciu: ChartLine,
  lus: Ruler,
  ctg: Activity,
  rpm: Droplet,
  hrp: Droplets,
  geu: TriangleExclamationPoint,
  rasrm: Dna,
  annexe: Scan,
  menopause: Flower2,
  "figo-col": Microscope,
  "figo-endo": Microscope,
  "figo-ovaire": Microscope,
  sein: Ribbon,
};

export function ScoresClient() {
  const [active, setActive] = useState<string>(SCORE_TABS[0]!.id);
  const tab = SCORE_TABS.find((t) => t.id === active) ?? SCORE_TABS[0]!;

  return (
    <div className="space-y-6 py-4">
      <header className="border-b border-[var(--border)] pb-5">
        <span className="inline-flex items-center gap-2 rounded-full bg-[var(--teal-pale)] px-3 py-1 text-[11px] font-bold uppercase tracking-wider text-[var(--accent-texte)]">
          Scores cliniques
        </span>
        <h1 className="mt-2 font-display text-2xl font-extrabold tracking-tight text-[var(--ink)] sm:text-3xl">
          Outils d&apos;aide à la décision
        </h1>
        <p className="mt-1 max-w-3xl text-sm leading-relaxed text-[var(--ink-mid)]">
          19 scores cliniques en obstétrique, gynécologie, ménopause et classifications
          FIGO oncologiques — parité HawaeMD v51.
        </p>
      </header>

      <NavScores
        label="Catégories de scores"
        groupes={(Object.keys(SCORE_GROUP_LABELS) as ScoreGroup[]).map((g) => ({ groupe: g, items: SCORE_TABS.filter((t) => t.group === g) }))}
        active={active}
        onSelect={setActive}
      />

      <div>{tab.render()}</div>
    </div>
  );
}

/** Navigation des scores rangés par domaine (page Scores et onglet Scores du dossier). */
export function NavScores({
  label,
  groupes,
  active,
  onSelect,
}: {
  label: string;
  groupes: { groupe: ScoreGroup; items: ScoreTab[] }[];
  active: string;
  onSelect: (id: string) => void;
}) {
  return (
    <nav
      aria-label={label}
      className="flex flex-col gap-3 rounded-2xl border border-[var(--border)] bg-white p-3 shadow-[var(--shadow-xs)] sm:p-4"
    >
      {groupes.map(({ groupe, items }) =>
        items.length ? (
          <div key={groupe} className="flex flex-wrap items-center gap-2">
            <span className="min-w-[110px] text-xs font-extrabold uppercase tracking-wider text-[var(--muted)]">
              {SCORE_GROUP_LABELS[groupe]}
            </span>
            <div className="flex flex-1 flex-wrap gap-1.5">
              {items.map((t) => {
                const isActive = t.id === active;
                const Icone = ICONES_SCORES[t.id];
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => onSelect(t.id)}
                    aria-pressed={isActive}
                    className={`score-tab ${isActive ? "active" : ""}`}
                  >
                    {Icone ? <Icone className="ds-ico" aria-hidden /> : null}
                    {t.label}
                  </button>
                );
              })}
            </div>
          </div>
        ) : null,
      )}
    </nav>
  );
}
