"use client";

import type { IvfAnalysis } from "@/lib/pma/ivf-types";
import { BOLOGNE } from "@/lib/clinical/bologna";

const RESPONSE_COLORS: Record<string, string> = {
  Poor: "#dc2626",
  Suboptimal: "#d97706",
  Normal: "#16a34a",
  Hyper: "#7c3aed",
};

function responseColor(type: string): string {
  const key = Object.keys(RESPONSE_COLORS).find((k) => type.includes(k));
  return key ? RESPONSE_COLORS[key]! : "#374151";
}

export function PmaAnalysisPanel({ analysis }: { analysis: IvfAnalysis }) {
  const a = analysis;
  const rc = responseColor(a.response.responseType);

  return (
    <>
      <div className="pma-summary-strip">
        <div className="pma-summary-item">
          <div className="pma-summary-label">Groupe POSEIDON</div>
          <div className="pma-summary-val">{a.poseidon.group == null ? "Non classe" : `G${a.poseidon.group}`}</div>
          <div className="pma-summary-sub">
            {a.poseidon.subgroup ? "Sous-groupe " + a.poseidon.subgroup : "—"}
          </div>
        </div>
        <div className="pma-summary-item">
          <div className="pma-summary-label">Bologne</div>
          <div className="pma-summary-val" style={{ fontSize: "1rem" }}>
            {a.bologna.positive ? "POR" : "Non-POR"}
          </div>
          <div className="pma-summary-sub">{a.bologna.criteria}/3 critères</div>
        </div>
        <div className="pma-summary-item">
          <div className="pma-summary-label">Réponse attendue</div>
          <div className="pma-summary-val" style={{ fontSize: "0.85rem" }}>
            {a.response.responseType}
          </div>
          <div className="pma-summary-sub">AMH ou CFA (ESHRE 2025, R001)</div>
        </div>
        <div className="pma-summary-item">
          <div className="pma-summary-label">Forte réponse / SHO</div>
          <div className="pma-summary-val" style={{ fontSize: "0.85rem" }}>
            <span className={"pma-ohss-badge " + a.ohss.level}>
              {a.ohss.label}
            </span>
          </div>
          <div className="pma-summary-sub">Évaluation avant stimulation (R121)</div>
        </div>
      </div>

      <div className="pma-analysis-layout">
        <div>
          <div className="pma-poseidon-card">
            <p className="text-[0.65rem] font-bold uppercase tracking-wider opacity-70 mb-1.5">
              Classification POSEIDON 2016
            </p>
            <div className="pma-poseidon-group">{a.poseidon.group == null ? "Non classe" : `G${a.poseidon.group}`}</div>
            <p className="pma-poseidon-label">{a.poseidon.desc}</p>
            <p className="pma-poseidon-desc">
              {a.poseidon.lowReserve
                ? "Réserve diminuée"
                : "Réserve adéquate"}
              <br />
              {a.poseidon.poorPrevResponse
                ? "Mauvaise réponse antérieure"
                : a.poseidon.group != null && a.poseidon.group <= 2
                  ? "Bonne réponse prédite"
                  : "—"}
            </p>
            <div
              className={
                "pma-bologna-badge " + (a.bologna.positive ? "pos" : "neg")
              }
            >
              {a.bologna.positive
                ? a.bologna.attendue
                  ? "POR attendue (Bologne +, sans cycle stimulé)"
                  : "POR confirmée (Bologne +)"
                : "Non-POR (Bologne négatif)"}
            </div>
            {a.bologna.details.length > 0 ? (
              <p className="mt-2 text-[0.65rem] opacity-65 leading-relaxed">
                {a.bologna.details.join(" · ")}
              </p>
            ) : null}
            <p className="mt-2 text-[0.65rem] opacity-65 leading-relaxed">
              Au moins 2 des 3 critères, ou deux mauvaises réponses après stimulation maximale. Seuils de la source en fourchette (CFA &lt; {BOLOGNE.fourchetteCfa.join(" à ")}, AMH &lt;{" "}
              {BOLOGNE.fourchetteAmh.map((x) => String(x).replace(".", ",")).join(" à ")} ng/mL) : bornes hautes appliquées. Source : consensus ESHRE de
              Bologne (Ferraretti et al., Hum Reprod 2011) et Younis et al., J Ovarian Res 2015.
            </p>
          </div>

          <div className="pma-response-card">
            <div className="pma-hawae-label">Type de réponse ovarienne</div>
            <div className="pma-response-type" style={{ color: rc }}>
              {a.response.responseType}
            </div>
            {/* Pas de pronostic de succès affiché avant validation sur les données du projet (Hawae Predict). */}
            <div className="mt-2.5">
              {a.ohss.factors.length > 0 ? (
                <>
                  <div className="pma-hawae-label">À prendre en compte (non coté)</div>
                  <p className="text-[0.7rem] text-[var(--ink-mid)] leading-relaxed">{a.ohss.factors.join(" · ")}</p>
                </>
              ) : null}
              <ul className="mt-1 text-[0.7rem] leading-relaxed">
                {(a.ohss.sources ?? []).map((s) => (
                  <li key={s.ragId}>
                    {s.texte} <span className="text-[var(--ink-mid)]">({s.ragId} : {s.force})</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        <div>
          <div className="pma-explanation-card">
            <div className="pma-hawae-label">
              Raisonnement clinique — IVF Engine
            </div>
            <p className="pma-explanation-text">{a.explanation}</p>
          </div>
          <div className="pma-disclaimer">
            Aide à la décision médicale uniquement — Validation médicale
            requise avant toute prescription.
          </div>
        </div>
      </div>
    </>
  );
}

