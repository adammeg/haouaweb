"use client";

import { useMemo } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { termeWeeks } from "@/lib/dossier/examens";
import { CONDUITES_ACCRETA, FENETRE_ECHO_CIBLEE, evaluerAccreta } from "@/lib/workflow/accreta";

const ETAT = { faite: "faite", a_faire: "à faire maintenant", en_retard: "en retard", a_venir: "à prévoir" } as const;
const CONCLUSION: Record<string, string> = { non_suspecte: "accreta non suspecté", douteux: "douteux", suspecte: "accreta suspecté" };

/** Placenta accreta : visible seulement si placenta bas ou praevia ET cicatrice utérine (NICE NG192, ISUOG 2024). */
export function ObstAccretaCard({ draft }: { draft: PatientSnapshot }) {
  const sa = termeWeeks(draft.o_terme);
  const ev = useMemo(() => evaluerAccreta(draft, sa), [draft, sa]);
  if (!ev.declenche) return null;
  const F = FENETRE_ECHO_CIBLEE;
  const conduites = CONDUITES_ACCRETA.filter((c) => c.id !== "centre" || ev.suspecte || ev.echoCiblee.conclusion === "douteux");

  return (
    <AnaCard title="⚠️ Placenta accreta : risque à évaluer" ar="المشيمة الملتصقة">
      <p className="ana-hint">
        Déclenché par : {ev.raisonPlacenta} et {ev.raisonCicatrice}. Aucun score n&apos;est affiché : aucun score accreta validé
        n&apos;est dans le référentiel.
      </p>
      <div className={`bio-attendue ${ev.echoCiblee.etat === "en_retard" ? "bio-en_retard" : ev.echoCiblee.etat === "a_faire" ? "bio-a_faire" : ""}`}>
        <h4>Écho ciblée ({F.debutSa}-{F.finSa} SA) : {ETAT[ev.echoCiblee.etat]}</h4>
        <ul>
          {ev.echoCiblee.date ? (
            <li>
              <span className="bio-libelle">Écho du {ev.echoCiblee.date}</span>
              <span className="bio-meta">{ev.echoCiblee.conclusion ? CONCLUSION[ev.echoCiblee.conclusion] : "conclusion non renseignée"}</span>
            </li>
          ) : null}
          {ev.irm ? (
            <li>
              <span className="bio-libelle">IRM du {ev.irm.date}</span>
              <span className="bio-meta">{ev.irm.conclusion ? CONCLUSION[ev.irm.conclusion] : "conclusion non renseignée"}</span>
            </li>
          ) : null}
        </ul>
      </div>
      <div className="bio-attendue">
        <h4>Conduite</h4>
        <ul>
          {conduites.map((c) => (
            <li key={c.id}>
              <span className="bio-libelle">{c.texte}</span>
              <span className="bio-source">{c.source}</span>
            </li>
          ))}
        </ul>
      </div>
    </AnaCard>
  );
}
