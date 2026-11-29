"use client";

import { useMemo, useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { termeWeeks } from "@/lib/dossier/examens";
import { evaluerBiologie, type EtatExamen, type ExamenEvalue } from "@/lib/workflow/calendrier-bio";

const ORDRE: EtatExamen[] = ["en_retard", "a_faire", "a_verifier", "fait", "optionnel", "a_venir"];
const LIBELLE: Record<EtatExamen, string> = {
  en_retard: "En retard",
  a_faire: "À faire maintenant",
  a_verifier: "À vérifier",
  fait: "Fait",
  optionnel: "Éventuel, non fait",
  a_venir: "À venir",
  non_concerne: "Non concernée",
};
const NIVEAU: Record<ExamenEvalue["niveau"], string> = { obligatoire: "obligatoire", systematique: "à proposer", eventuel: "éventuel" };

function fenetre(e: ExamenEvalue) {
  return e.debutSa <= 0 ? `avant ${e.finSa} SA` : `${Math.round(e.debutSa)}-${Math.round(e.finSa)} SA`;
}

/** Biologie attendue selon le terme (HAS 2016, ANAES 2001, CNGOF-SFD 2010). */
export function ObstBiologieCard({ draft }: { draft: PatientSnapshot }) {
  const sa = termeWeeks(draft.o_terme);
  const liste = useMemo(() => evaluerBiologie(draft, sa), [draft, sa]);
  const [tout, setTout] = useState(false);
  const visibles = liste.filter((e) => e.etat !== "non_concerne" && (tout || e.etat !== "a_venir"));
  const groupes = ORDRE.map((etat) => [etat, visibles.filter((e) => e.etat === etat)] as const).filter(([, l]) => l.length);
  const aVenir = liste.filter((e) => e.etat === "a_venir").length;

  return (
    <AnaCard title="🧪 Biologie et échographies attendues" ar="التحاليل المنتظرة">
      <p className="ana-hint">
        Selon le terme ({sa != null ? `${Math.floor(sa)} SA` : "non renseigné"}) et les examens datés. Référentiel : HAS 2016,
        ANAES 2001, CNGOF-SFD 2010.
      </p>
      {groupes.length === 0 ? <p className="ana-hint">Aucun examen attendu à ce terme.</p> : null}
      {groupes.map(([etat, l]) => (
        <div key={etat} className={`bio-attendue bio-${etat}`}>
          <h4>{LIBELLE[etat]}</h4>
          <ul>
            {l.map((e) => (
              <li key={e.id}>
                <span className="bio-libelle">{e.libelle}</span>
                <span className="bio-meta">
                  {fenetre(e)} · {NIVEAU[e.niveau]}
                  {e.faitLe ? ` · le ${e.faitLe}` : ""}
                </span>
                <span className="bio-source">
                  {e.source}
                  {e.remarque ? ` — ${e.remarque}` : ""}
                  {e.raison ? ` — ${e.raison}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {aVenir > 0 ? (
        <button type="button" className="hawae-btn-link" onClick={() => setTout((v) => !v)}>
          {tout ? "Masquer les examens à venir" : `Voir les ${aVenir} examens à venir`}
        </button>
      ) : null}
    </AnaCard>
  );
}
