"use client";

import { useState } from "react";
import type { ComplicationPma, PatientSnapshot, SoutienLutealPma, TransfertPma } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { useHawaeStore } from "@/stores/hawae-store";
import { cycleOuvert } from "@/lib/workflow/pma-cycle";
import {
  ajouterComplication,
  alerteEndometre,
  bhcgApresTransfert,
  CATEGORIES_SHO,
  CONDUITES_SHO,
  embryonsVitrifies,
  enregistrerSoutienLuteal,
  enregistrerTransfert,
  gradeSho,
  REPERES_SOUTIEN,
  REPERES_TRANSFERT,
} from "@/lib/workflow/pma-transfert";

const today = () => new Date().toISOString().slice(0, 10);
const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};
const TYPES: { value: ComplicationPma["type"]; label: string }[] = [
  { value: "sho", label: "Syndrome d'hyperstimulation ovarienne" },
  { value: "hemorragie", label: "Hémorragie après ponction" },
  { value: "infection", label: "Infection" },
  { value: "torsion", label: "Torsion d'annexe" },
  { value: "geu", label: "Grossesse extra-utérine" },
  { value: "autre", label: "Autre" },
];

/** Transfert, soutien lutéal, β-hCG et complications du cycle ouvert. */
export function PmaTransfertCard({ draft }: { draft: PatientSnapshot }) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const c = cycleOuvert(draft);
  const [msg, setMsg] = useState("");
  const [tr, setTr] = useState<{ date: string; type: TransfertPma["type"]; embryons: string[]; echoguide: boolean; endometre: string; difficile: boolean }>({
    date: today(),
    type: "frais",
    embryons: [],
    echoguide: true,
    endometre: "",
    difficile: false,
  });
  const [sl, setSl] = useState<SoutienLutealPma>({ produit: "Progestérone", voie: "vaginale", dose: "", debutLe: today() });
  const [cx, setCx] = useState<{ date: string; type: ComplicationPma["type"]; signes: string[]; note: string }>({ date: today(), type: "sho", signes: [], note: "" });
  if (!c || draft.sexe === "M") return null;

  const appliquer = (r: Partial<PatientSnapshot> | string, ok?: () => void) => {
    if (typeof r === "string") setMsg(r);
    else {
      patchDraft(r);
      setMsg("");
      ok?.();
    }
  };
  const candidats = tr.type === "frais" ? (c.embryons ?? []).filter((e) => e.devenir?.statut !== "ecarte").map((e) => e.id) : embryonsVitrifies(draft);
  const alerte = alerteEndometre(c.transfert) ?? (tr.endometre && Number(tr.endometre.replace(",", ".")) < 5 ? REPERES_TRANSFERT[1] : null);
  const grade = gradeSho(cx.signes);
  const bhcg = bhcgApresTransfert(draft, c.transfert);

  return (
    <AnaCard title="🤝 Transfert, soutien lutéal et issue" ar="النقل والمتابعة">
      <div className="bio-attendue">
        <h4>Transfert</h4>
        {c.transfert ? (
          <p className="score-source ok">
            {c.transfert.type === "frais" ? "Transfert frais" : "Transfert d'embryon congelé"} le {frDate(c.transfert.date)} : {c.transfert.embryons.join(", ")}
            {c.transfert.echoguide ? ", échoguidé" : ""}
            {c.transfert.endometreMm != null ? `, endomètre ${c.transfert.endometreMm} mm` : ""}
            {c.transfert.difficile ? ", difficile" : ""}.
          </p>
        ) : null}
        <div className="rx-form">
          <label>Date<input type="date" value={tr.date} onChange={(e) => setTr({ ...tr, date: e.target.value })} /></label>
          <label>
            Type
            <select value={tr.type} onChange={(e) => setTr({ ...tr, type: e.target.value as TransfertPma["type"], embryons: [] })}>
              <option value="frais">Frais</option>
              <option value="congele">Embryon congelé</option>
            </select>
          </label>
          <label>Endomètre (mm)<input type="number" step="0.1" value={tr.endometre} onChange={(e) => setTr({ ...tr, endometre: e.target.value })} /></label>
          <label className="mec-ligne"><input type="checkbox" checked={tr.echoguide} onChange={(e) => setTr({ ...tr, echoguide: e.target.checked })} /> Échoguidé</label>
          <label className="mec-ligne"><input type="checkbox" checked={tr.difficile} onChange={(e) => setTr({ ...tr, difficile: e.target.checked })} /> Difficile</label>
        </div>
        {candidats.length ? (
          <div className="rx-form">
            {candidats.map((id) => (
              <label key={id} className="mec-ligne">
                <input
                  type="checkbox"
                  checked={tr.embryons.includes(id)}
                  onChange={() => setTr({ ...tr, embryons: tr.embryons.includes(id) ? tr.embryons.filter((x) => x !== id) : [...tr.embryons, id] })}
                />{" "}
                {id}
              </label>
            ))}
          </div>
        ) : (
          <p className="ana-hint">{tr.type === "frais" ? "Aucun embryon dans ce cycle." : "Aucun embryon vitrifié dans les cycles antérieurs."}</p>
        )}
        <button
          type="button"
          className="pb-btn primary"
          onClick={() =>
            appliquer(
              enregistrerTransfert(draft, {
                date: tr.date,
                type: tr.type,
                embryons: tr.embryons,
                echoguide: tr.echoguide,
                difficile: tr.difficile,
                ...(tr.endometre ? { endometreMm: Number(tr.endometre.replace(",", ".")) } : {}),
              }),
            )
          }
        >
          Enregistrer le transfert
        </button>
        {alerte ? (
          <p className="score-source ecart">
            {alerte.texte}.<span className="score-source-note">Source : NICE NG257, {alerte.ragId.replace("NICE-NG257-2026-", "")}.</span>
          </p>
        ) : null}
        <p className="ana-hint">{REPERES_TRANSFERT[0].texte} (NICE NG257, 1.49.2).</p>
      </div>

      <div className="bio-attendue">
        <h4>Soutien lutéal</h4>
        {c.soutienLuteal ? (
          <p className="score-source ok">
            {c.soutienLuteal.produit}, voie {c.soutienLuteal.voie}, {c.soutienLuteal.dose}, depuis le {frDate(c.soutienLuteal.debutLe)}.
          </p>
        ) : null}
        <div className="rx-form">
          <label>Produit<input value={sl.produit} onChange={(e) => setSl({ ...sl, produit: e.target.value })} /></label>
          <label>
            Voie
            <select value={sl.voie} onChange={(e) => setSl({ ...sl, voie: e.target.value as SoutienLutealPma["voie"] })}>
              <option value="vaginale">Vaginale</option>
              <option value="im">Intramusculaire</option>
              <option value="sc">Sous-cutanée</option>
              <option value="orale">Orale</option>
            </select>
          </label>
          <label>Dose<input value={sl.dose} onChange={(e) => setSl({ ...sl, dose: e.target.value })} /></label>
          <label>Début<input type="date" value={sl.debutLe} onChange={(e) => setSl({ ...sl, debutLe: e.target.value })} /></label>
          <button type="button" className="pb-btn primary" onClick={() => appliquer(enregistrerSoutienLuteal(draft, sl))}>
            Enregistrer
          </button>
        </div>
        <ul className="rx-liste">
          {REPERES_SOUTIEN.map((r) => (
            <li key={r.ragId}>
              <span>{r.texte}</span>
              <span className="bio-source">ESHRE 2025, {r.ragId.replace("ESHRE-OS-2025-", "")} : {r.force}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="bio-attendue">
        <h4>β-hCG après le transfert</h4>
        {bhcg.length ? (
          <ul className="rx-liste">
            {bhcg.map((b) => (
              <li key={b.date}>
                <span>{frDate(b.date)} : {b.valeur} UI/L</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="ana-hint">
            {c.transfert ? "Aucune β-hCG datée depuis le transfert (bilan « βhCG » des examens)." : "Enregistrez le transfert."} Délai du dosage : source en attente
            dans le RAG.
          </p>
        )}
      </div>

      <div className="bio-attendue">
        <h4>Complications</h4>
        <div className="rx-form">
          <label>Date<input type="date" value={cx.date} onChange={(e) => setCx({ ...cx, date: e.target.value })} /></label>
          <label>
            Type
            <select value={cx.type} onChange={(e) => setCx({ ...cx, type: e.target.value as ComplicationPma["type"], signes: [] })}>
              {TYPES.map((t) => (
                <option key={t.value} value={t.value}>{t.label}</option>
              ))}
            </select>
          </label>
          <label>Note<input value={cx.note} onChange={(e) => setCx({ ...cx, note: e.target.value })} /></label>
        </div>
        {cx.type === "sho" ? (
          <>
            <div className="mec-groupes">
              {CATEGORIES_SHO.map((k) => (
                <details key={k.code} open>
                  <summary>{k.libelle}</summary>
                  {k.signes.map((s) => (
                    <label key={s.id} className="mec-ligne">
                      <input
                        type="checkbox"
                        checked={cx.signes.includes(s.id)}
                        onChange={() => setCx({ ...cx, signes: cx.signes.includes(s.id) ? cx.signes.filter((x) => x !== s.id) : [...cx.signes, s.id] })}
                      />{" "}
                      {s.libelle}
                    </label>
                  ))}
                </details>
              ))}
            </div>
            {grade ? (
              <div className={`score-source ${grade.code === "severe" || grade.code === "critique" ? "ecart" : "absente"}`}>
                SHO {grade.libelle.toLowerCase()} : un seul signe d&apos;une catégorie plus grave suffit à classer dans cette catégorie ; la taille des
                ovaires peut ne pas refléter la sévérité après ponction.
                <ul>
                  {CONDUITES_SHO[grade.code].map((r) => (
                    <li key={r.ragId}>
                      {r.texte} <span className="bio-meta">({r.force})</span>
                    </li>
                  ))}
                </ul>
                <span className="score-source-note">Source : RCOG Green-top 5 (2016), table 3 et recommandations.</span>
              </div>
            ) : null}
          </>
        ) : null}
        <button
          type="button"
          className="pb-btn primary"
          onClick={() =>
            appliquer(
              ajouterComplication(draft, { date: cx.date, type: cx.type, ...(cx.type === "sho" ? { signesSho: cx.signes } : {}), ...(cx.note ? { note: cx.note } : {}) }),
              () => setCx({ ...cx, signes: [], note: "" }),
            )
          }
        >
          Enregistrer la complication
        </button>
        {(c.complications ?? []).length ? (
          <ul className="rx-liste">
            {(c.complications ?? []).map((x) => (
              <li key={x.id}>
                <span>
                  {frDate(x.date)} · {TYPES.find((t) => t.value === x.type)?.label}
                  {x.signesSho ? ` (${gradeSho(x.signesSho)?.libelle.toLowerCase() ?? "?"})` : ""}
                  {x.note ? ` · ${x.note}` : ""}
                </span>
              </li>
            ))}
          </ul>
        ) : null}
      </div>
      {msg ? <p className="rx-erreur">{msg}</p> : null}
    </AnaCard>
  );
}
