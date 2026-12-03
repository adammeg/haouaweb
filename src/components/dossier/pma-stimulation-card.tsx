"use client";

import { useState } from "react";
import type { DeclenchementPma, MonitoragePma, PatientSnapshot } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { useHawaeStore } from "@/stores/hawae-store";
import { getPatientDisplayName } from "@/lib/patient-utils";
import { cycleOuvert } from "@/lib/workflow/pma-cycle";
import {
  ajouterJourStimulation,
  ajouterMonitorage,
  comptesFollicules,
  definirDeclenchement,
  lireDiametres,
  planInjections,
  PRODUITS_DECLENCHEMENT,
  retirerJourStimulation,
  retirerMonitorage,
  signerConsentements,
} from "@/lib/workflow/pma-stimulation";
import { usePractitionerStore } from "@/stores/practitioner-store";
import { dateCourteFr, dateFr, enTetePraticienHtml, STYLE_FONDS_IMPRIMES } from "@/lib/print/document-commun";

const today = () => new Date().toISOString().slice(0, 10);
const frDate = (d: string) => {
  const t = new Date(`${d.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR") + (d.length > 10 ? ` à ${d.slice(11, 16)}` : "");
};
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

/** Courbe : nombre de follicules ≥ 10, ≥ 14 et ≥ 18 mm (deux ovaires) à chaque monitorage. */
function Courbe({ monitorages }: { monitorages: MonitoragePma[] }) {
  if (monitorages.length < 2) return null;
  const pts = monitorages.map((m) => ({ date: m.date, ...comptesFollicules(m).total }));
  const max = Math.max(1, ...pts.map((p) => p.ge10));
  const W = 320, H = 140, pad = 28;
  const x = (i: number) => pad + (i * (W - 2 * pad)) / (pts.length - 1);
  const y = (v: number) => H - pad - (v * (H - 2 * pad)) / max;
  const serie = (k: "ge10" | "ge14" | "ge18") => pts.map((p, i) => `${x(i)},${y(p[k])}`).join(" ");
  const series: { k: "ge10" | "ge14" | "ge18"; label: string; cls: string }[] = [
    { k: "ge10", label: "≥ 10 mm", cls: "s10" },
    { k: "ge14", label: "≥ 14 mm", cls: "s14" },
    { k: "ge18", label: "≥ 18 mm", cls: "s18" },
  ];
  return (
    <figure className="pma-courbe">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Nombre de follicules par taille selon la date">
        <line x1={pad} y1={H - pad} x2={W - pad} y2={H - pad} className="axe" />
        <line x1={pad} y1={pad} x2={pad} y2={H - pad} className="axe" />
        <text x={pad - 6} y={y(max) + 4} textAnchor="end" className="lbl">{max}</text>
        <text x={pad - 6} y={H - pad + 4} textAnchor="end" className="lbl">0</text>
        {pts.map((p, i) => (
          <text key={p.date} x={x(i)} y={H - pad + 14} textAnchor="middle" className="lbl">{p.date.slice(8, 10)}/{p.date.slice(5, 7)}</text>
        ))}
        {series.map((s) => (
          <polyline key={s.k} points={serie(s.k)} className={`serie ${s.cls}`} fill="none" />
        ))}
      </svg>
      <figcaption>
        {series.map((s) => (
          <span key={s.k} className={`leg ${s.cls}`}>{s.label}</span>
        ))}{" "}
        (deux ovaires)
      </figcaption>
    </figure>
  );
}

/** Cycle de stimulation structuré du cycle PMA ouvert. */
export function PmaStimulationCard({ draft }: { draft: PatientSnapshot }) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const c = cycleOuvert(draft);
  const [msg, setMsg] = useState("");
  const [signeLe, setSigneLe] = useState(today());
  const [jour, setJour] = useState({ date: today(), gonadotrophine: "", dose: "", autres: "" });
  const [mon, setMon] = useState({ date: today(), d: "", g: "", note: "" });
  const [dec, setDec] = useState<{ produit: DeclenchementPma["produit"] | ""; dose: string; heure: string; endometre: string }>({ produit: "", dose: "", heure: "", endometre: "" });
  if (!c || draft.sexe === "M") return null;

  const appliquer = (r: Partial<PatientSnapshot> | string, ok?: () => void) => {
    if (typeof r === "string") setMsg(r);
    else {
      patchDraft(r);
      setMsg("");
      ok?.();
    }
  };
  const plan = planInjections(c);
  const imprimer = () => {
    const w = window.open("", "_blank");
    if (!w) return;
    // Vérification des documents du 03/12/2026 : dates en français, en-tête du centre, date d'édition, fonds
    // imprimés ; la consigne porte sur l'heure du déclenchement, seule heure du plan.
    const praticien = usePractitionerStore.getState().profile;
    w.document.write(`<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Plan d'injections</title>
<style>${STYLE_FONDS_IMPRIMES}@page{size:A4;margin:14mm}body{font-family:system-ui,sans-serif;margin:24px;color:#111}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:6px 8px;text-align:left}h1{font-size:18px}@media print{body{margin:0}}</style></head><body>
${enTetePraticienHtml(praticien)}
<h1>Plan d'injections : ${esc(getPatientDisplayName(draft))}</h1><p>Cycle ouvert le ${esc(dateFr(c.ouvertLe))}${c.protocole ? ` · ${esc(c.protocole)}` : ""} · édité le ${esc(dateFr(new Date()))}</p>
<table><thead><tr><th>Date</th><th>Produit</th><th>Dose</th></tr></thead><tbody>
${plan.map((l) => `<tr><td>${esc(dateCourteFr(l.date.replace(" à ", "T")))}</td><td>${esc(l.produit)}</td><td>${esc(l.dose)}</td></tr>`).join("")}
</tbody></table><p>Faites l'injection de déclenchement à l'heure exacte indiquée. En cas de doute, appelez le centre${praticien.telephone ? ` au ${esc(praticien.telephone)}` : ""}.</p></body></html>`);
    w.document.close();
    w.print();
  };

  return (
    <AnaCard title="Stimulation du cycle en cours" ar="التحفيز">
      <div className="bio-attendue">
        <h4>Consentements</h4>
        {c.consentementsSignesLe ? (
          <p className="score-source ok">Consentements signés le {frDate(c.consentementsSignesLe)}.</p>
        ) : (
          <div className="rx-form">
            <label>
              Signés le
              <input type="date" value={signeLe} onChange={(e) => setSigneLe(e.target.value)} />
            </label>
            <button type="button" className="pb-btn primary" onClick={() => appliquer(signerConsentements(draft, signeLe))}>
              Enregistrer la signature
            </button>
            <p className="ana-hint">Exigée avant le premier jour de stimulation.</p>
          </div>
        )}
      </div>

      <div className="bio-attendue">
        <h4>Jours de stimulation</h4>
        <div className="rx-form">
          <label>
            Date
            <input type="date" value={jour.date} onChange={(e) => setJour({ ...jour, date: e.target.value })} />
          </label>
          <label>
            Gonadotrophine
            <input value={jour.gonadotrophine} onChange={(e) => setJour({ ...jour, gonadotrophine: e.target.value })} />
          </label>
          <label>
            Dose (UI)
            <input type="number" min={0} value={jour.dose} onChange={(e) => setJour({ ...jour, dose: e.target.value })} />
          </label>
          <label>
            Autres produits
            <input value={jour.autres} onChange={(e) => setJour({ ...jour, autres: e.target.value })} />
          </label>
          <button
            type="button"
            className="pb-btn primary"
            onClick={() =>
              appliquer(
                ajouterJourStimulation(draft, {
                  date: jour.date,
                  ...(jour.gonadotrophine ? { gonadotrophine: jour.gonadotrophine } : {}),
                  ...(jour.dose ? { doseUI: Number(jour.dose) } : {}),
                  ...(jour.autres ? { autres: jour.autres } : {}),
                }),
              )
            }
          >
            Ajouter le jour
          </button>
        </div>
        {(c.jours ?? []).length ? (
          <ul className="rx-liste">
            {(c.jours ?? []).map((j) => (
              <li key={j.id}>
                <span>
                  {frDate(j.date)} · {j.gonadotrophine ?? "—"}
                  {j.doseUI != null ? ` ${j.doseUI} UI` : ""}
                  {j.autres ? ` · ${j.autres}` : ""}
                </span>
                <button type="button" className="pb-btn" onClick={() => appliquer(retirerJourStimulation(draft, j.id))}>
                  Retirer
                </button>
              </li>
            ))}
          </ul>
        ) : null}
      </div>

      <div className="bio-attendue">
        <h4>Monitorage échographique</h4>
        <div className="rx-form">
          <label>
            Date
            <input type="date" value={mon.date} onChange={(e) => setMon({ ...mon, date: e.target.value })} />
          </label>
          <label>
            Ovaire droit (mm)
            <input placeholder="18, 16, 12" value={mon.d} onChange={(e) => setMon({ ...mon, d: e.target.value })} />
          </label>
          <label>
            Ovaire gauche (mm)
            <input placeholder="17, 14" value={mon.g} onChange={(e) => setMon({ ...mon, g: e.target.value })} />
          </label>
          <button
            type="button"
            className="pb-btn primary"
            onClick={() => {
              const fd = mon.d.trim() ? lireDiametres(mon.d) : [];
              const fg = mon.g.trim() ? lireDiametres(mon.g) : [];
              if (!fd || !fg) return setMsg("Diamètres invalides : nombres en mm séparés par « , » suivi d'un espace, « ; » ou un espace (14,5 = quatorze et demi).");
              appliquer(ajouterMonitorage(draft, { date: mon.date, folliculesD: fd, folliculesG: fg, ...(mon.note ? { note: mon.note } : {}) }), () =>
                setMon({ ...mon, d: "", g: "", note: "" }),
              );
            }}
          >
            Ajouter le monitorage
          </button>
        </div>
        {(c.monitorages ?? []).length ? (
          <table className="mec-table">
            <thead>
              <tr>
                <th scope="col">Date</th>
                <th scope="col">Droit ≥ 10 / 14 / 18</th>
                <th scope="col">Gauche ≥ 10 / 14 / 18</th>
                <th scope="col">Diamètres (mm)</th>
                <th scope="col" />
              </tr>
            </thead>
            <tbody>
              {(c.monitorages ?? []).map((m) => {
                const k = comptesFollicules(m);
                return (
                  <tr key={m.id}>
                    <td>{frDate(m.date)}</td>
                    <td>{k.D.ge10} / {k.D.ge14} / {k.D.ge18}</td>
                    <td>{k.G.ge10} / {k.G.ge14} / {k.G.ge18}</td>
                    <td className="bio-meta">D {m.folliculesD.join(", ") || "—"} · G {m.folliculesG.join(", ") || "—"}</td>
                    <td>
                      <button type="button" className="pb-btn" onClick={() => appliquer(retirerMonitorage(draft, m.id))}>
                        Retirer
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : null}
        <Courbe monitorages={c.monitorages ?? []} />
        <p className="ana-hint">Échographie seule, sans dosage d&apos;œstradiol (ESHRE 2025, R079) ; pas d&apos;ajustement de dose en cours de stimulation (R043).</p>
      </div>

      <div className="bio-attendue">
        <h4>Déclenchement</h4>
        {c.declenchement ? (
          <p className="score-source ok">
            {PRODUITS_DECLENCHEMENT.find((p) => p.value === c.declenchement!.produit)?.label} · {c.declenchement.dose} · {frDate(c.declenchement.heure)}
            {c.declenchement.endometreMm != null ? ` · endomètre ${c.declenchement.endometreMm} mm` : ""}
          </p>
        ) : null}
        <div className="rx-form">
          <label>
            Produit
            <select value={dec.produit} onChange={(e) => setDec({ ...dec, produit: e.target.value as DeclenchementPma["produit"] })}>
              <option value="">À choisir</option>
              {PRODUITS_DECLENCHEMENT.map((p) => (
                <option key={p.value} value={p.value}>
                  {p.label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Dose
            <input value={dec.dose} onChange={(e) => setDec({ ...dec, dose: e.target.value })} />
          </label>
          <label>
            Date et heure exactes
            <input type="datetime-local" value={dec.heure} onChange={(e) => setDec({ ...dec, heure: e.target.value })} />
          </label>
          <label>
            Endomètre ce jour (mm)
            <input type="number" step="0.1" value={dec.endometre} onChange={(e) => setDec({ ...dec, endometre: e.target.value })} />
          </label>
          <button
            type="button"
            className="pb-btn primary"
            onClick={() =>
              appliquer(
                dec.produit
                  ? definirDeclenchement(draft, {
                      produit: dec.produit,
                      dose: dec.dose,
                      heure: dec.heure,
                      ...(dec.endometre ? { endometreMm: Number(dec.endometre) } : {}),
                    })
                  : "Choisissez le produit.",
              )
            }
          >
            {c.declenchement ? "Modifier le déclenchement" : "Enregistrer le déclenchement"}
          </button>
        </div>
        <p className="ana-hint">Une seule mesure de l&apos;endomètre, le jour du déclenchement ou de la ponction (ESHRE 2025, R082).</p>
      </div>

      {plan.length ? (
        <div className="bio-attendue">
          <h4>Plan d&apos;injections</h4>
          <button type="button" className="pb-btn" onClick={imprimer}>
            Imprimer le plan
          </button>
        </div>
      ) : null}
      {msg ? <p className="rx-erreur">{msg}</p> : null}
    </AnaCard>
  );
}
