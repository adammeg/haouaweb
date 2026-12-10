"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard, PillGroup } from "@/components/dossier/anamnese-shared";
import { Field } from "@/components/dossier/form-primitives";
import { contexteUrgence, jourDe, saisirSigne, signesAffiches } from "@/lib/workflow/signes-urgence";

const OUI_NON = [
  { value: "non", label: "Non" },
  { value: "oui", label: "Oui" },
];

const heure = (iso: string) => new Date(iso).toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
const date = (iso: string) => new Date(iso).toLocaleDateString("fr-FR");

/**
 * Signes d'urgence évalués aujourd'hui. Chaque réponse est horodatée et ne vaut que le jour de sa saisie : une réponse
 * plus ancienne est signalée « à réévaluer » et n'est plus transmise comme actuelle.
 */
export function SignesUrgenceCard({ draft, patchDraft }: { draft: PatientSnapshot; patchDraft: (p: Partial<PatientSnapshot>) => void }) {
  const aujourdhui = new Date().toISOString().slice(0, 10);
  const saisis = draft.ec_signes_urgence ?? {};
  const signes = signesAffiches(draft);
  const ctx = contexteUrgence(draft);
  const oui = signes.filter((s) => saisis[s.id]?.v === "oui" && jourDe(saisis[s.id]!.le) === aujourdhui);
  const perimes = signes.filter((s) => saisis[s.id] && jourDe(saisis[s.id]!.le) !== aujourdhui);

  return (
    <AnaCard title="Signes d'urgence" ar="علامات الخطر">
      <p className="muted consult-note">
        {ctx === "grossesse" ? "Grossesse en cours" : ctx === "post_partum" ? "Post-partum" : "Hors grossesse"} : ne répondre qu&apos;à ce qui a été
        évalué aujourd&apos;hui ; une case vide reste « non évaluée ». Chaque réponse est horodatée et à réévaluer à chaque consultation.
      </p>
      {oui.length ? (
        <p className="saisie-alerte" role="alert">
          Signe d&apos;urgence présent : {oui.map((s) => s.libelle).join(", ")}. Il alimente le moteur clinique (règles{" "}
          {[...new Set(oui.flatMap((s) => s.regles))].join(", ")}) ; la conduite reste la décision du médecin.
        </p>
      ) : null}
      <div className="dossier-form-grid triple">
        {signes.map((s) => {
          const r = saisis[s.id];
          const perime = r && jourDe(r.le) !== aujourdhui;
          return (
            <Field key={s.id} label={s.aide ? `${s.libelle} (${s.aide})` : s.libelle}>
              <PillGroup
                name={`urg-${s.id}`}
                value={perime ? undefined : r?.v}
                options={OUI_NON}
                onChange={(v) => patchDraft(saisirSigne(draft, s.id, v === "oui" ? "oui" : "non"))}
              />
              {r ? (
                <small className="muted">
                  {perime ? `À réévaluer : « ${r.v} » saisi le ${date(r.le)}` : `Saisi à ${heure(r.le)}`}{" "}
                  <button type="button" className="pb-btn" onClick={() => patchDraft(saisirSigne(draft, s.id, null))}>
                    Effacer
                  </button>
                </small>
              ) : null}
            </Field>
          );
        })}
      </div>
      {perimes.length ? (
        <p className="muted consult-note">Réponses d&apos;un jour précédent, à réévaluer (le moteur ne les retient que pendant leur durée de validité) : {perimes.map((s) => s.libelle).join(", ")}.</p>
      ) : null}
    </AnaCard>
  );
}
