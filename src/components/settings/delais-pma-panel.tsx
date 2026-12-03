"use client";

import { useEffect, useId, useState } from "react";
import { usePractitionerStore } from "@/stores/practitioner-store";
import { BORNES_DELAIS, DELAIS_CENTRE_DEFAUT, delaisEffectifs, type DelaisCentrePma } from "@/lib/pma/delais-centre";
import { confirmer } from "@/components/ui/dialogue";

type CleNum = keyof typeof BORNES_DELAIS;

/** Saisie libre, ramenée dans les bornes en quittant le champ (on peut taper « 14 » malgré un minimum de 7). */
function ChampNombre({ id, valeur, min, max, onValide }: { id: string; valeur: number; min: number; max: number; onValide: (v: number) => void }) {
  const [texte, setTexte] = useState(String(valeur));
  useEffect(() => setTexte(String(valeur)), [valeur]);
  const valider = () => {
    const v = Math.round(Number(texte));
    if (!Number.isFinite(v) || texte.trim() === "") return setTexte(String(valeur));
    const borne = Math.min(max, Math.max(min, v));
    setTexte(String(borne));
    if (borne !== valeur) onValide(borne);
  };
  return (
    <input
      id={id}
      type="number"
      inputMode="numeric"
      min={min}
      max={max}
      step={1}
      value={texte}
      onChange={(e) => setTexte(e.target.value)}
      onBlur={valider}
      onKeyDown={(e) => e.key === "Enter" && valider()}
      aria-describedby={`${id}-bornes`}
      className="w-20 rounded-lg border border-[var(--border)] px-2 py-1 text-right"
    />
  );
}

const GROUPES: { titre: string; cles: CleNum[] }[] = [
  { titre: "Stimulation", cles: ["stimDebutJourCycle", "antagonisteJourStim", "declenchementJourStimEstime"] },
  { titre: "Protocole long", cles: ["longAgonisteJourCycle", "longDesensibilisationJours"] },
  { titre: "Monitorage", cles: ["echoPremierJourStim", "echoIntervalleJours"] },
  { titre: "Après le déclenchement", cles: ["ponctionHeuresApresDeclenchement", "soutienLutealDebutJours", "bhcgJoursApresPonction"] },
  { titre: "Cycle naturel et DuoStim", cles: ["naturelEchoJourCycle", "naturelDeclenchementJourCycle", "duostimDeuxiemeDebutJours"] },
];

/**
 * Délais PMA du centre (03/12/2026) : utilisés par le calendrier de stimulation daté en attendant des sources.
 * Toute modification retire la validation : le médecin revalide les délais en connaissance de cause.
 */
export function DelaisPmaPanel() {
  const profil = usePractitionerStore((s) => s.profile);
  const patch = usePractitionerStore((s) => s.patchProfile);
  const d = delaisEffectifs(profil.delaisPma);
  const id = useId();

  const changer = (p: Partial<DelaisCentrePma>) => patch({ delaisPma: { ...d, ...p }, delaisPmaValidesLe: undefined });
  const valide = profil.delaisPmaValidesLe;

  return (
    <section id="delais-pma" className="rounded-2xl border border-[var(--border)] bg-white p-6 shadow-[var(--shadow-xs)] sm:col-span-2">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="font-display text-base font-bold text-[var(--ink)]">Délais PMA du centre</h2>
          <p className="mt-1 max-w-2xl text-xs leading-relaxed text-[var(--muted)]">
            Utilisés pour dater le calendrier de stimulation tant que ces délais n&apos;ont pas de source dans la base de
            référence. Chaque date qui en dépend est marquée « délai du centre ». Le début de la progestérone reste dans
            la fenêtre ESHRE 2025 (R106) : du soir de la ponction à J3.
          </p>
        </div>
        <span
          className={`rounded-full px-2.5 py-1 text-xs font-bold ${valide ? "bg-[var(--teal-pale)] text-[var(--accent-texte)]" : "bg-[#fff7ed] text-[#9a3412]"}`}
        >
          {valide ? `Validés le ${new Date(valide).toLocaleDateString("fr-FR")}` : "Non validés"}
        </span>
      </div>

      <div className="mt-4 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {GROUPES.map((g) => (
          <fieldset key={g.titre} className="space-y-2">
            <legend className="mb-1 text-xs font-bold uppercase tracking-wide text-[var(--ink-mid)]">{g.titre}</legend>
            {g.cles.map((k) => {
              const b = BORNES_DELAIS[k];
              return (
                <label key={k} className="flex items-center justify-between gap-3 text-sm" htmlFor={`${id}-${k}`}>
                  <span className="text-[var(--ink)]">
                    {b.libelle}
                    <span id={`${id}-${k}-bornes`} className="sr-only">
                      {" "}
                      (de {b.min} à {b.max})
                    </span>
                  </span>
                  <ChampNombre id={`${id}-${k}`} valeur={d[k]} min={b.min} max={b.max} onValide={(v) => changer({ [k]: v })} />
                </label>
              );
            })}
            {g.titre === "Stimulation" ? (
              <label className="flex items-center justify-between gap-3 text-sm" htmlFor={`${id}-heure`}>
                <span className="text-[var(--ink)]">Heure habituelle du déclenchement</span>
                <input
                  id={`${id}-heure`}
                  type="time"
                  value={d.heureDeclenchement}
                  onChange={(e) => e.target.value && changer({ heureDeclenchement: e.target.value })}
                  className="rounded-lg border border-[var(--border)] px-2 py-1"
                />
              </label>
            ) : null}
            {g.titre === "Après le déclenchement" ? (
              <label className="flex items-center justify-between gap-3 text-sm" htmlFor={`${id}-transfert`}>
                <span className="text-[var(--ink)]">Stade du transfert frais par défaut</span>
                <select
                  id={`${id}-transfert`}
                  value={d.transfertJour}
                  onChange={(e) => changer({ transfertJour: Number(e.target.value) as 2 | 3 | 5 })}
                  className="rounded-lg border border-[var(--border)] px-2 py-1"
                >
                  <option value={2}>J2</option>
                  <option value={3}>J3</option>
                  <option value={5}>J5</option>
                </select>
              </label>
            ) : null}
          </fieldset>
        ))}
      </div>

      <div className="mt-5 flex flex-wrap justify-end gap-2">
        <button
          type="button"
          className="rounded-xl border border-[var(--border)] px-4 py-2 text-sm font-semibold"
          onClick={async () => {
            if (await confirmer("Les délais reviennent aux valeurs usuelles proposées et devront être validés de nouveau.", { titre: "Valeurs par défaut", libelleOk: "Rétablir" }))
              patch({ delaisPma: { ...DELAIS_CENTRE_DEFAUT }, delaisPmaValidesLe: undefined });
          }}
        >
          Valeurs par défaut
        </button>
        <button
          type="button"
          className="rounded-xl bg-[var(--teal)] px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
          disabled={Boolean(valide)}
          onClick={() => patch({ delaisPma: { ...d }, delaisPmaValidesLe: new Date().toISOString() })}
        >
          {valide ? "Délais validés" : "Valider ces délais"}
        </button>
      </div>
    </section>
  );
}
