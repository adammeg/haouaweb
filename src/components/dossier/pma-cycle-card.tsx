"use client";

import { useState } from "react";
import type { CyclePma, IssueCyclePma, PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { useHawaeStore } from "@/stores/hawae-store";
import {
  basculerVersGrossesse,
  cloreCycle,
  clotureCycleRefusee,
  cycleOuvert,
  ISSUES_CYCLE,
  ouvrirCycle,
  TECHNIQUES_PMA,
} from "@/lib/workflow/pma-cycle";

const today = () => new Date().toISOString().slice(0, 10);
const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};
const libTechnique = (t?: CyclePma["technique"]) => TECHNIQUES_PMA.find((x) => x.value === t)?.label ?? "Technique non précisée";
const libIssue = (c?: IssueCyclePma["code"]) => ISSUES_CYCLE.find((x) => x.value === c)?.label ?? "";

/** Cycles PMA : un cycle = un épisode ; ouverture, clôture obligatoire avec issue, bascule vers la grossesse. */
export function PmaCycleCard({ draft }: { draft: PatientSnapshot }) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const ouvert = cycleOuvert(draft);
  const cycles = draft.pma_cycles ?? [];
  const dernier = cycles.at(-1);
  const [technique, setTechnique] = useState<CyclePma["technique"]>("fiv");
  const [ouvertLe, setOuvertLe] = useState(today());
  const [issue, setIssue] = useState<Partial<IssueCyclePma>>({ date: today() });
  const [bascule, setBascule] = useState<{ dateTransfert: string; stade: string; datePonction: string }>({ dateTransfert: "", stade: "5", datePonction: "" });
  const [msg, setMsg] = useState("");

  if (draft.sexe === "M") return null;

  const ouvrir = () => {
    const p = ouvrirCycle(draft, technique, ouvertLe);
    if (p) patchDraft(p);
    else setMsg("Un cycle est déjà ouvert, ou la date est invalide.");
  };
  const clore = () => {
    const refus = clotureCycleRefusee(draft, issue);
    if (refus) {
      setMsg(refus);
      return;
    }
    const p = cloreCycle(draft, issue as IssueCyclePma);
    if (p) {
      patchDraft(p);
      setMsg("");
    }
  };
  const basculer = () => {
    const p = basculerVersGrossesse(
      draft,
      bascule.dateTransfert ? { dateTransfert: bascule.dateTransfert, stadeEmbryonJours: Number(bascule.stade) } : { datePonction: bascule.datePonction },
      "médecin",
    );
    if (p) {
      patchDraft(p);
      setMsg("Suivi de grossesse ouvert : terme tracé d'origine PMA.");
    } else setMsg("Indiquez la date de transfert et l'âge de l'embryon, ou la date de ponction.");
  };

  return (
    <AnaCard title="🔁 Cycle PMA" ar="دورة الإنجاب">
      {ouvert ? (
        <div className="bio-attendue">
          <h4>
            Cycle en cours : {libTechnique(ouvert.technique)}, ouvert le {frDate(ouvert.ouvertLe)}
          </h4>
          <div className="rx-form">
            <label>
              Issue
              <select value={issue.code ?? ""} onChange={(e) => setIssue({ ...issue, code: e.target.value as IssueCyclePma["code"] })}>
                <option value="">À choisir</option>
                {ISSUES_CYCLE.map((i) => (
                  <option key={i.value} value={i.value}>
                    {i.label}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Date de l&apos;issue
              <input type="date" value={issue.date ?? ""} min={ouvert.ouvertLe} onChange={(e) => setIssue({ ...issue, date: e.target.value })} />
            </label>
            <label>
              Résumé (facultatif)
              <input value={issue.resume ?? ""} onChange={(e) => setIssue({ ...issue, resume: e.target.value })} />
            </label>
            <button type="button" className="pb-btn primary" onClick={clore}>
              Clore le cycle
            </button>
          </div>
        </div>
      ) : (
        <div className="rx-form">
          <label>
            Technique
            <select value={technique} onChange={(e) => setTechnique(e.target.value as CyclePma["technique"])}>
              {TECHNIQUES_PMA.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Début du cycle
            <input type="date" value={ouvertLe} onChange={(e) => setOuvertLe(e.target.value)} />
          </label>
          <button type="button" className="pb-btn primary" onClick={ouvrir}>
            Ouvrir un cycle
          </button>
        </div>
      )}
      {!ouvert && dernier?.issue?.code === "grossesse" && !draft.o_terme_obst ? (
        <div className="bio-attendue">
          <h4>Bascule vers le suivi de grossesse</h4>
          <div className="rx-form">
            <label>
              Date du transfert
              <input type="date" value={bascule.dateTransfert} onChange={(e) => setBascule({ ...bascule, dateTransfert: e.target.value })} />
            </label>
            <label>
              Âge de l&apos;embryon au transfert
              <select value={bascule.stade} onChange={(e) => setBascule({ ...bascule, stade: e.target.value })}>
                {["2", "3", "5", "6"].map((j) => (
                  <option key={j} value={j}>
                    J{j}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Ou date de ponction
              <input type="date" value={bascule.datePonction} onChange={(e) => setBascule({ ...bascule, datePonction: e.target.value })} />
            </label>
            <button type="button" className="pb-btn primary" onClick={basculer}>
              Ouvrir le suivi de grossesse
            </button>
          </div>
        </div>
      ) : null}
      {msg ? <p className="rx-erreur">{msg}</p> : null}
      {cycles.length ? (
        <ul className="rx-liste">
          {[...cycles].reverse().map((c) => (
            <li key={c.id}>
              <span>
                {libTechnique(c.technique)} · ouvert le {frDate(c.ouvertLe)}
                {c.closLe ? ` · clos le ${frDate(c.closLe)} : ${libIssue(c.issue?.code)}${c.issue?.resume ? ` (${c.issue.resume})` : ""}` : " · en cours"}
              </span>
            </li>
          ))}
        </ul>
      ) : null}
    </AnaCard>
  );
}
