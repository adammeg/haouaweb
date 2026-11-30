"use client";

import { useState } from "react";
import type { DevenirEmbryon, EmbryonPma, FecondationPma, ObservationEmbryon, PatientSnapshot, VerificationLabo } from "@/types/domain";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import { useHawaeStore } from "@/stores/hawae-store";
import { cycleOuvert } from "@/lib/workflow/pma-cycle";
import {
  ajouterObservation,
  ajouterVerification,
  creerEmbryons,
  definirDevenir,
  definirPn,
  enregistrerFecondation,
  enregistrerPonction,
  recapLabo,
  scoreGardner,
} from "@/lib/workflow/pma-labo";

const today = () => new Date().toISOString().slice(0, 10);
const n = (s: string) => (s.trim() === "" ? undefined : Number(s.replace(",", ".")));
const frDate = (d: string) => {
  const t = new Date(`${d.slice(0, 10)}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR") + (d.length > 10 ? ` à ${d.slice(11, 16)}` : "");
};
const DEVENIR: Record<DevenirEmbryon["statut"], string> = { en_culture: "En culture", transfere: "Transféré", vitrifie: "Vitrifié", ecarte: "Écarté" };
const ETAPES: { value: VerificationLabo["etape"]; label: string }[] = [
  { value: "ponction", label: "Ponction" },
  { value: "preparation_sperme", label: "Préparation du sperme" },
  { value: "fecondation", label: "Fécondation" },
  { value: "transfert", label: "Transfert" },
  { value: "vitrification", label: "Vitrification" },
  { value: "rechauffement", label: "Réchauffement" },
];

function resume(e: EmbryonPma): string {
  const o = e.observations.at(-1);
  if (!o) return "—";
  const g = scoreGardner(o);
  if (g) return `J${o.jour} : ${g}`;
  return `J${o.jour}${o.cellules != null ? ` : ${o.cellules} cellules` : ""}${o.fragmentationPct != null ? `, ${o.fragmentationPct} % de fragmentation` : ""}`;
}

/** Laboratoire du cycle ouvert : ponction, fécondation, embryons, devenir, double vérification. */
export function PmaLaboCard({ draft }: { draft: PatientSnapshot }) {
  const patchDraft = useHawaeStore((s) => s.patchDraft);
  const c = cycleOuvert(draft);
  const [msg, setMsg] = useState("");
  const [pon, setPon] = useState({ date: today(), ovocytes: "", mii: "", mi: "", gv: "", deg: "" });
  const [fec, setFec] = useState<{ date: string; technique: FecondationPma["technique"]; origine: FecondationPma["origineSperme"] }>({ date: today(), technique: "icsi", origine: "ejacule_frais" });
  const [nb, setNb] = useState("1");
  const [sel, setSel] = useState<string>("");
  const [obs, setObs] = useState({ jour: "5", date: today(), cellules: "", frag: "", expansion: "", icm: "", te: "" });
  const [dev, setDev] = useState<{ statut: DevenirEmbryon["statut"]; date: string; support: string; localisation: string; motif: string }>({ statut: "vitrifie", date: today(), support: "", localisation: "", motif: "" });
  const [ver, setVer] = useState({ etape: "fecondation" as VerificationLabo["etape"], le: "", op1: "", op2: "", embryons: [] as string[], concordant: true, note: "" });
  if (!c || draft.sexe === "M") return null;

  const appliquer = (r: Partial<PatientSnapshot> | string, ok?: () => void) => {
    if (typeof r === "string") setMsg(r);
    else {
      patchDraft(r);
      setMsg("");
      ok?.();
    }
  };
  const em = c.embryons ?? [];
  const choisi = em.find((e) => e.id === sel);
  const rec = recapLabo(c);

  return (
    <AnaCard title="🧫 Laboratoire du cycle en cours" ar="المختبر">
      {rec.discordances ? (
        <p className="score-source ecart">
          {rec.discordances} vérification{rec.discordances > 1 ? "s" : ""} discordante{rec.discordances > 1 ? "s" : ""} : arrêter la procédure, documenter et
          faire revoir par un responsable (ESHRE LAB 2026, T12-03).
        </p>
      ) : null}
      <div className="bio-attendue">
        <h4>Ponction</h4>
        {c.ponction ? (
          <p className="score-source ok">
            {frDate(c.ponction.date)} : {c.ponction.ovocytes} ovocytes{c.ponction.mii != null ? `, ${c.ponction.mii} MII` : ""}
            {c.ponction.mi != null ? `, ${c.ponction.mi} MI` : ""}
            {c.ponction.gv != null ? `, ${c.ponction.gv} GV` : ""}
            {c.ponction.degeneres != null ? `, ${c.ponction.degeneres} dégénérés` : ""}.
          </p>
        ) : null}
        <div className="rx-form">
          <label>Date<input type="date" value={pon.date} onChange={(e) => setPon({ ...pon, date: e.target.value })} /></label>
          <label>Ovocytes recueillis<input type="number" min={0} value={pon.ovocytes} onChange={(e) => setPon({ ...pon, ovocytes: e.target.value })} /></label>
          <label>MII<input type="number" min={0} value={pon.mii} onChange={(e) => setPon({ ...pon, mii: e.target.value })} /></label>
          <label>MI<input type="number" min={0} value={pon.mi} onChange={(e) => setPon({ ...pon, mi: e.target.value })} /></label>
          <label>GV<input type="number" min={0} value={pon.gv} onChange={(e) => setPon({ ...pon, gv: e.target.value })} /></label>
          <label>Dégénérés<input type="number" min={0} value={pon.deg} onChange={(e) => setPon({ ...pon, deg: e.target.value })} /></label>
          <button
            type="button"
            className="pb-btn primary"
            onClick={() =>
              appliquer(
                pon.ovocytes.trim() === ""
                  ? "Indiquez le nombre d'ovocytes recueillis."
                  : enregistrerPonction(draft, {
                      date: pon.date,
                      ovocytes: Number(pon.ovocytes),
                      ...(pon.mii ? { mii: Number(pon.mii) } : {}),
                      ...(pon.mi ? { mi: Number(pon.mi) } : {}),
                      ...(pon.gv ? { gv: Number(pon.gv) } : {}),
                      ...(pon.deg ? { degeneres: Number(pon.deg) } : {}),
                    }),
              )
            }
          >
            Enregistrer la ponction
          </button>
        </div>
      </div>

      <div className="bio-attendue">
        <h4>Fécondation</h4>
        {c.fecondation ? (
          <p className="score-source ok">
            {frDate(c.fecondation.date)} : {c.fecondation.technique === "fiv" ? "FIV" : c.fecondation.technique === "icsi" ? "ICSI" : "FIV et ICSI"}, sperme{" "}
            {{ ejacule_frais: "éjaculé frais", ejacule_congele: "éjaculé congelé", chirurgical: "chirurgical", donneur: "de donneur" }[c.fecondation.origineSperme]}.
          </p>
        ) : null}
        <div className="rx-form">
          <label>Date<input type="date" value={fec.date} onChange={(e) => setFec({ ...fec, date: e.target.value })} /></label>
          <label>
            Technique
            <select value={fec.technique} onChange={(e) => setFec({ ...fec, technique: e.target.value as FecondationPma["technique"] })}>
              <option value="fiv">FIV</option>
              <option value="icsi">ICSI</option>
              <option value="fiv_icsi">FIV et ICSI</option>
            </select>
          </label>
          <label>
            Origine du sperme
            <select value={fec.origine} onChange={(e) => setFec({ ...fec, origine: e.target.value as FecondationPma["origineSperme"] })}>
              <option value="ejacule_frais">Éjaculé frais</option>
              <option value="ejacule_congele">Éjaculé congelé</option>
              <option value="chirurgical">Prélèvement chirurgical</option>
              <option value="donneur">Donneur</option>
            </select>
          </label>
          <button type="button" className="pb-btn primary" onClick={() => appliquer(enregistrerFecondation(draft, { date: fec.date, technique: fec.technique, origineSperme: fec.origine }))}>
            Enregistrer la fécondation
          </button>
        </div>
      </div>

      <div className="bio-attendue">
        <h4>Embryons ({em.length})</h4>
        <div className="rx-form">
          <label>Nombre à créer<input type="number" min={1} value={nb} onChange={(e) => setNb(e.target.value)} /></label>
          <button type="button" className="pb-btn" onClick={() => appliquer(creerEmbryons(draft, Number(nb)))}>
            Créer les embryons
          </button>
        </div>
        {em.length ? (
          <table className="mec-table">
            <thead>
              <tr>
                <th scope="col">Identifiant</th>
                <th scope="col">PN</th>
                <th scope="col">Dernière observation</th>
                <th scope="col">Devenir</th>
                <th scope="col" />
              </tr>
            </thead>
            <tbody>
              {em.map((e) => (
                <tr key={e.id} aria-selected={e.id === sel}>
                  <td className="bio-meta">{e.id}</td>
                  <td>
                    <select value={e.pn ?? ""} aria-label={`PN de ${e.id}`} onChange={(ev) => ev.target.value && appliquer(definirPn(draft, e.id, ev.target.value as NonNullable<EmbryonPma["pn"]>))}>
                      <option value="">—</option>
                      {["2PN", "1PN", "3PN", "0PN", "autre"].map((x) => (
                        <option key={x} value={x}>{x}</option>
                      ))}
                    </select>
                  </td>
                  <td>{resume(e)}</td>
                  <td>
                    {e.devenir ? `${DEVENIR[e.devenir.statut]} le ${frDate(e.devenir.date)}` : "—"}
                    {e.devenir?.statut === "vitrifie" ? <span className="bio-meta"> ({e.devenir.support}, {e.devenir.localisation})</span> : null}
                  </td>
                  <td>
                    <button type="button" className="pb-btn" onClick={() => setSel(e.id === sel ? "" : e.id)}>
                      {e.id === sel ? "Fermer" : "Saisir"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}
        {choisi ? (
          <div className="bio-attendue">
            <h4>Embryon {choisi.id}</h4>
            <div className="rx-form">
              <label>
                Jour
                <select value={obs.jour} onChange={(e) => setObs({ ...obs, jour: e.target.value })}>
                  {[1, 2, 3, 4, 5, 6, 7].map((j) => (
                    <option key={j} value={j}>J{j}</option>
                  ))}
                </select>
              </label>
              <label>Date<input type="date" value={obs.date} onChange={(e) => setObs({ ...obs, date: e.target.value })} /></label>
              <label>Cellules<input type="number" min={0} value={obs.cellules} onChange={(e) => setObs({ ...obs, cellules: e.target.value })} /></label>
              <label>Fragmentation (%)<input type="number" min={0} max={100} value={obs.frag} onChange={(e) => setObs({ ...obs, frag: e.target.value })} /></label>
              <label>
                Expansion
                <select value={obs.expansion} onChange={(e) => setObs({ ...obs, expansion: e.target.value })}>
                  <option value="">—</option>
                  {[1, 2, 3, 4, 5, 6].map((x) => (
                    <option key={x} value={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                ICM
                <select value={obs.icm} onChange={(e) => setObs({ ...obs, icm: e.target.value })}>
                  <option value="">—</option>
                  {["A", "B", "C", "D"].map((x) => (
                    <option key={x} value={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                TE
                <select value={obs.te} onChange={(e) => setObs({ ...obs, te: e.target.value })}>
                  <option value="">—</option>
                  {["A", "B", "C", "D"].map((x) => (
                    <option key={x} value={x}>{x}</option>
                  ))}
                </select>
              </label>
              <button
                type="button"
                className="pb-btn primary"
                onClick={() => {
                  const o: ObservationEmbryon = {
                    jour: Number(obs.jour),
                    date: obs.date,
                    ...(obs.cellules ? { cellules: n(obs.cellules) } : {}),
                    ...(obs.frag ? { fragmentationPct: n(obs.frag) } : {}),
                    ...(obs.expansion ? { expansion: Number(obs.expansion) as ObservationEmbryon["expansion"] } : {}),
                    ...(obs.icm ? { icm: obs.icm as ObservationEmbryon["icm"] } : {}),
                    ...(obs.te ? { te: obs.te as ObservationEmbryon["te"] } : {}),
                  };
                  appliquer(ajouterObservation(draft, choisi.id, o));
                }}
              >
                Enregistrer l&apos;observation
              </button>
            </div>
            <p className="ana-hint">
              Blastocyste : système de Gardner (expansion 1 à 6, ICM et TE de A à D ; D pour un blastocyste non viable), consensus d&apos;Istanbul 2025, table 9.
            </p>
            <div className="rx-form">
              <label>
                Devenir
                <select value={dev.statut} onChange={(e) => setDev({ ...dev, statut: e.target.value as DevenirEmbryon["statut"] })}>
                  {(Object.keys(DEVENIR) as DevenirEmbryon["statut"][]).map((s) => (
                    <option key={s} value={s}>{DEVENIR[s]}</option>
                  ))}
                </select>
              </label>
              <label>Date<input type="date" value={dev.date} onChange={(e) => setDev({ ...dev, date: e.target.value })} /></label>
              <label>Support<input value={dev.support} onChange={(e) => setDev({ ...dev, support: e.target.value })} /></label>
              <label>Localisation (cuve, canister, position)<input value={dev.localisation} onChange={(e) => setDev({ ...dev, localisation: e.target.value })} /></label>
              <button
                type="button"
                className="pb-btn primary"
                onClick={() =>
                  appliquer(
                    definirDevenir(draft, choisi.id, {
                      statut: dev.statut,
                      date: dev.date,
                      ...(dev.support ? { support: dev.support } : {}),
                      ...(dev.localisation ? { localisation: dev.localisation } : {}),
                      ...(dev.motif ? { motif: dev.motif } : {}),
                    }),
                  )
                }
              >
                Enregistrer le devenir
              </button>
            </div>
          </div>
        ) : null}
      </div>

      <div className="bio-attendue">
        <h4>Double vérification</h4>
        <div className="rx-form">
          <label>
            Étape
            <select value={ver.etape} onChange={(e) => setVer({ ...ver, etape: e.target.value as VerificationLabo["etape"] })}>
              {ETAPES.map((x) => (
                <option key={x.value} value={x.value}>{x.label}</option>
              ))}
            </select>
          </label>
          <label>Date et heure<input type="datetime-local" value={ver.le} onChange={(e) => setVer({ ...ver, le: e.target.value })} /></label>
          <label>Première personne<input value={ver.op1} onChange={(e) => setVer({ ...ver, op1: e.target.value })} /></label>
          <label>Deuxième personne<input value={ver.op2} onChange={(e) => setVer({ ...ver, op2: e.target.value })} /></label>
          <label className="mec-ligne">
            <input type="checkbox" checked={ver.concordant} onChange={(e) => setVer({ ...ver, concordant: e.target.checked })} /> Concordant
          </label>
          <label>Note<input value={ver.note} onChange={(e) => setVer({ ...ver, note: e.target.value })} /></label>
        </div>
        {em.length ? (
          <div className="rx-form">
            {em.map((e) => (
              <label key={e.id} className="mec-ligne">
                <input
                  type="checkbox"
                  checked={ver.embryons.includes(e.id)}
                  onChange={() => setVer({ ...ver, embryons: ver.embryons.includes(e.id) ? ver.embryons.filter((x) => x !== e.id) : [...ver.embryons, e.id] })}
                />{" "}
                {e.id}
              </label>
            ))}
          </div>
        ) : null}
        <button
          type="button"
          className="pb-btn primary"
          onClick={() =>
            appliquer(
              ajouterVerification(draft, {
                etape: ver.etape,
                le: ver.le,
                operateur1: ver.op1,
                operateur2: ver.op2,
                concordant: ver.concordant,
                ...(ver.embryons.length ? { embryons: ver.embryons } : {}),
                ...(ver.note ? { note: ver.note } : {}),
              }),
              () => setVer({ ...ver, embryons: [], note: "", concordant: true }),
            )
          }
        >
          Consigner la vérification
        </button>
        {(c.verifications ?? []).length ? (
          <ul className="rx-liste">
            {(c.verifications ?? []).map((v) => (
              <li key={v.id}>
                <span>
                  {ETAPES.find((x) => x.value === v.etape)?.label} · {frDate(v.le)} · {v.operateur1} et {v.operateur2}
                  {v.embryons?.length ? ` · ${v.embryons.join(", ")}` : ""}
                </span>
                <span className={`rx-etat ${v.concordant ? "" : "en_retard"}`}>{v.concordant ? "Concordant" : "Discordant"}</span>
              </li>
            ))}
          </ul>
        ) : null}
        <p className="ana-hint">Deux personnes qualifiées vérifient indépendamment (ESHRE LAB 2026, T12-02) ; chaque vérification est inscrite au journal d&apos;audit.</p>
      </div>

      <p className="score-source absente">
        Récapitulatif : {rec.ovocytes ?? "—"} ovocytes, {rec.mii ?? "—"} MII, {rec.embryons} embryons dont {rec.deuxPn} 2PN, {rec.blastocystes} blastocystes, {rec.transferes}{" "}
        transférés, {rec.vitrifies} vitrifiés, {rec.ecartes} écartés.
      </p>
      {msg ? <p className="rx-erreur">{msg}</p> : null}
    </AnaCard>
  );
}
