"use client";

import { useState } from "react";
import { ChevronDown, Info, OctagonExclamationPoint, TriangleExclamationPoint } from "lucide-react";
import type { PatientSnapshot } from "@/types/domain";
import { computeMLAlerts, type MlAlert } from "@/lib/dossier/ml-alerts";
import { alertesBande } from "@/lib/moteur/affichage";
import { useEvaluationMoteur } from "@/components/assist/poste/use-evaluation-moteur";

const ICONES = { danger: OctagonExclamationPoint, warn: TriangleExclamationPoint, info: Info } as const;

function Ligne({ a }: { a: MlAlert }) {
  const Icone = ICONES[a.level as keyof typeof ICONES] ?? Info;
  return (
    <li className={`ds-alert ${a.level}`}>
      <Icone aria-hidden />
      <span>
        <strong>{a.title}</strong>
        {a.sub ? <small>{a.sub}</small> : null}
      </span>
    </li>
  );
}

/**
 * Alertes du dossier en bande compacte (refonte de l'interface, étape 2) : les alertes de danger restent toujours
 * visibles ; les avertissements et informations sont regroupés derrière une ligne dépliable. Aucune alerte n'est retirée.
 */
export function DossierAlertsBar({ draft }: { draft: PatientSnapshot }) {
  const [ouvert, setOuvert] = useState(false);
  // Phase 4 : alertes du moteur clinique Python quand l'affichage est activé ; panne annoncée, moteur TypeScript en repli.
  const moteur = useEvaluationMoteur(draft);
  const alerts = moteur.statut === "ok"
    ? computeMLAlerts(draft, alertesBande(moteur.vue, moteur.anomalies))
    : moteur.statut === "indisponible"
      ? [{ level: "danger" as const, icon: "", title: "Moteur clinique indisponible", sub: "Alertes affichées par le moteur de règles de secours ; vérifier les signes d'urgence manuellement." }, ...computeMLAlerts(draft)]
      : computeMLAlerts(draft);
  if (alerts.length === 0) return null;
  const dangers = alerts.filter((a) => a.level === "danger");
  const autres = alerts.filter((a) => a.level !== "danger");

  return (
    <section className="ds-alerts" aria-label="Alertes du dossier">
      {dangers.length ? (
        <ul className="ds-alert-list" role="list">
          {dangers.map((a, i) => (
            <Ligne key={`d-${i}`} a={a} />
          ))}
        </ul>
      ) : null}
      {autres.length ? (
        <div className={`ds-alert-group ${ouvert ? "open" : ""}`}>
          <button type="button" className="ds-alert-toggle" aria-expanded={ouvert} onClick={() => setOuvert((o) => !o)}>
            <TriangleExclamationPoint aria-hidden />
            <span>
              {autres.length} point{autres.length > 1 ? "s" : ""} à compléter
              <small>{autres.map((a) => a.title).join(" · ")}</small>
            </span>
            <ChevronDown className="ds-chevron" aria-hidden />
          </button>
          {ouvert ? (
            <ul className="ds-alert-list" role="list">
              {autres.map((a, i) => (
                <Ligne key={`a-${i}`} a={a} />
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
