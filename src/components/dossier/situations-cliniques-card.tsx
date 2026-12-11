"use client";

import type { PatientSnapshot } from "@/types/domain";
import { AnaCard, PillGroup } from "@/components/dossier/anamnese-shared";
import { Field } from "@/components/dossier/form-primitives";
import { contexteUrgence } from "@/lib/workflow/signes-urgence";
import { ageJours, saisirSituation, situationValide, situationsAffichees } from "@/lib/workflow/situations-cliniques";

const OUI_NON = [
  { value: "non", label: "Non" },
  { value: "oui", label: "Oui" },
];

const date = (iso: string) => new Date(iso).toLocaleDateString("fr-FR");

/**
 * Situations cliniques retenues par le médecin (RPM, RCIU, IGH, agression sexuelle…) : données des règles du moteur
 * clinique que le dossier ne recueillait pas. Une réponse reste retenue pendant la durée de validité de la variable dans
 * le moteur, puis elle est signalée « à réévaluer ». Rien n'est posé par défaut.
 */
export function SituationsCliniquesCard({ draft, patchDraft }: { draft: PatientSnapshot; patchDraft: (p: Partial<PatientSnapshot>) => void }) {
  const aujourdhui = new Date().toISOString().slice(0, 10);
  const saisies = draft.ec_situations ?? {};
  const situations = situationsAffichees(draft);
  const ctx = contexteUrgence(draft);

  return (
    <AnaCard title="Situations cliniques retenues" ar="الحالات السريرية">
      <p className="muted consult-note">
        {ctx === "grossesse" ? "Grossesse en cours" : ctx === "post_partum" ? "Post-partum" : "Hors grossesse"} : à renseigner seulement quand la
        situation est retenue ou écartée par le médecin ; une case vide reste « non évaluée ». Ces réponses alimentent le moteur clinique, qui
        les retient pendant une durée limitée propre à chacune.
      </p>
      {(["actuelle", "terrain"] as const).map((groupe) => {
        const liste = situations.filter((s) => (s.groupe ?? "actuelle") === groupe);
        if (!liste.length) return null;
        return (
          <div key={groupe}>
            <h4 className="acc-titre">{groupe === "actuelle" ? "Situation actuelle" : "Antécédents et terrain"}</h4>
            <div className="dossier-form-grid triple">
        {liste.map((s) => {
          const r = saisies[s.id];
          const valide = r ? situationValide(s, r.le, aujourdhui) : false;
          return (
            <Field key={s.id} label={s.aide ? `${s.libelle} (${s.aide})` : s.libelle}>
              <PillGroup
                name={`sit-${s.id}`}
                value={r && valide ? r.v : undefined}
                options={s.type === "booleen" ? OUI_NON : s.options ?? []}
                onChange={(v) => patchDraft(saisirSituation(draft, s.id, v))}
              />
              {r ? (
                <small className="muted">
                  {valide
                    ? `Saisi le ${date(r.le)}${s.validiteJours == null ? "" : ` (retenu ${s.validiteJours} j par le moteur)`}`
                    : `À réévaluer : « ${s.options?.find((o) => o.value === r.v)?.label ?? r.v} » saisi le ${date(r.le)}, il y a ${ageJours(r.le, aujourdhui)} j`}{" "}
                  <button type="button" className="pb-btn" onClick={() => patchDraft(saisirSituation(draft, s.id, null))}>
                    Effacer
                  </button>
                </small>
              ) : null}
              <small className="muted">Règles : {s.regles.join(", ")}</small>
            </Field>
          );
        })}
            </div>
          </div>
        );
      })}
    </AnaCard>
  );
}
