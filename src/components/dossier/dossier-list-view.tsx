"use client";

import { useEffect, useMemo, useState } from "react";
import type { PatientSnapshot, Specialty } from "@/types/domain";
import { SPECIALTY_LABELS } from "@/types/domain";
import {
  getPatientDisplayName,
  patientAgeYears,
} from "@/lib/patient-utils";
import {
  patientInitials,
  SPEC_AVATAR_COLORS,
} from "@/lib/dossier/patient-meta";
import { prochaineAction, progressionEpisode } from "@/lib/workflow/progression";
import { motifRedondant, trierDossiers, type CleTri, type LigneDossier, type SensTri } from "@/lib/dossier/liste";
import { ArrowDown, ArrowUp, ArrowUpDown, FolderOpen, LayoutGrid, Search, Table2, UserPlus } from "lucide-react";

const SPECS: Specialty[] = ["gyn", "obst", "inf"];
const URGENCE: Record<string, string> = { haute: "Urgent", moyenne: "À faire", basse: "À prévoir" };
const jour = (iso?: string) => {
  if (!iso) return null;
  const t = new Date(iso);
  return Number.isNaN(t.getTime()) ? null : t.toLocaleDateString("fr-FR");
};

type Props = {
  patients: PatientSnapshot[];
  count: number;
  listQuery: string;
  onListQuery: (q: string) => void;
  specFilter: Specialty | "all";
  onSpecFilter: (f: Specialty | "all") => void;
  onOpen: (id: string) => void;
  onNew: () => void;
  hasAny: boolean;
};

// Vue choisie mémorisée sur le poste (audit UX du 02/12/2026, finitions P2) ; les cartes restent la vue par défaut.
const CLE_VUE = "hawae:dossiers-vue";
type Vue = "cartes" | "tableau";
const COLONNES: { cle: CleTri; libelle: string }[] = [
  { cle: "nom", libelle: "Patiente" },
  { cle: "age", libelle: "Âge" },
  { cle: "parcours", libelle: "Parcours" },
  { cle: "urgence", libelle: "Prochaine action" },
  { cle: "maj", libelle: "Mis à jour" },
];

export function DossierListView({
  patients,
  count,
  listQuery,
  onListQuery,
  specFilter,
  onSpecFilter,
  onOpen,
  onNew,
  hasAny,
}: Props) {
  // Épisode en cours et prochaine action de chaque dossier (mêmes calculs que l'en-tête du dossier et « À traiter »).
  const resumes = useMemo(
    () => new Map(patients.map((p) => [p.id, { episode: progressionEpisode(p), action: prochaineAction(p) }])),
    [patients],
  );
  const [vue, setVue] = useState<Vue>("cartes");
  const [tri, setTri] = useState<{ cle: CleTri; sens: SensTri }>({ cle: "urgence", sens: "asc" });
  useEffect(() => {
    try {
      if (localStorage.getItem(CLE_VUE) === "tableau") setVue("tableau");
    } catch {}
  }, []);
  const choisirVue = (v: Vue) => {
    setVue(v);
    try {
      localStorage.setItem(CLE_VUE, v);
    } catch {}
  };
  const parId = useMemo(() => new Map(patients.map((p) => [p.id, p])), [patients]);
  const lignes = useMemo(() => {
    const brutes: LigneDossier[] = patients.map((p) => {
      const r = resumes.get(p.id);
      return {
        id: p.id,
        nom: getPatientDisplayName(p),
        age: patientAgeYears(p.ddn) ?? null,
        parcours: r?.episode?.titre ?? "",
        urgence: r?.action?.urgence ?? null,
        maj: p.lastSaved ?? p.updatedAt ?? p.createdAt ?? null,
      };
    });
    return trierDossiers(brutes, tri.cle, tri.sens);
  }, [patients, resumes, tri]);
  const trierPar = (cle: CleTri) =>
    setTri((t) => (t.cle === cle ? { cle, sens: t.sens === "asc" ? "desc" : "asc" } : { cle, sens: cle === "maj" ? "desc" : "asc" }));
  return (
    <div className="dossier-list-screen">
      <div className="dl-topbar">
        <div>
          <h1 className="dl-title"><FolderOpen className="ds-ico" aria-hidden /> Dossiers patientes</h1>
          <div className="dl-count">
            {count} dossier{count !== 1 ? "s" : ""} affiché{count !== 1 ? "s" : ""}
          </div>
        </div>
        <div className="dl-search">
          <Search className="ds-ico" aria-hidden />
          <input
            type="search"
            placeholder="Rechercher par nom, motif…"
            value={listQuery}
            onChange={(e) => onListQuery(e.target.value)}
            aria-label="Rechercher un dossier"
          />
        </div>
        <button type="button" className="dl-new-btn" onClick={onNew}>
          <UserPlus className="ds-ico" aria-hidden /> Nouvelle patiente
        </button>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <button
          type="button"
          className={`dossier-sf-chip border border-[var(--border)] bg-white ${specFilter === "all" ? "active !border-[var(--teal)] !bg-[var(--teal)] !text-white" : ""}`}
          onClick={() => onSpecFilter("all")}
        >
          Tous
        </button>
        {SPECS.map((s) => (
          <button
            key={s}
            type="button"
            className={`dossier-sf-chip border border-[var(--border)] bg-white ${specFilter === s ? "active !border-[var(--teal)] !bg-[var(--teal)] !text-white" : ""}`}
            onClick={() => onSpecFilter(s)}
          >
            {SPECIALTY_LABELS[s]}
          </button>
        ))}
        <div className="dl-vue" role="group" aria-label="Affichage des dossiers">
          <button type="button" aria-pressed={vue === "cartes"} onClick={() => choisirVue("cartes")}>
            <LayoutGrid className="ds-ico" aria-hidden /> Cartes
          </button>
          <button type="button" aria-pressed={vue === "tableau"} onClick={() => choisirVue("tableau")}>
            <Table2 className="ds-ico" aria-hidden /> Tableau
          </button>
        </div>
      </div>

      {vue === "tableau" && patients.length > 0 ? (
        <div className="dl-table-wrap">
          <table className="dl-table">
            <caption className="sr-only">Dossiers patientes, triables par colonne</caption>
            <thead>
              <tr>
                {COLONNES.map((c) => {
                  const actif = tri.cle === c.cle;
                  const Icone = !actif ? ArrowUpDown : tri.sens === "asc" ? ArrowUp : ArrowDown;
                  return (
                    <th
                      key={c.cle}
                      scope="col"
                      aria-sort={actif ? (tri.sens === "asc" ? "ascending" : "descending") : "none"}
                    >
                      <button type="button" onClick={() => trierPar(c.cle)}>
                        {c.libelle} <Icone className="dl-tri-ico" aria-hidden />
                      </button>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody>
              {lignes.map((l) => {
                const p = parId.get(l.id);
                const spec = p?.specialite as Specialty | undefined;
                const action = resumes.get(l.id)?.action;
                return (
                  <tr key={l.id}>
                    <th scope="row">
                      <button type="button" className="dl-table-nom" onClick={() => onOpen(l.id)}>
                        {l.nom}
                      </button>
                      {spec ? <span className={`dl-card-spec ${spec}`}>{SPECIALTY_LABELS[spec]}</span> : null}
                    </th>
                    <td>{l.age != null ? `${l.age} ans` : "—"}</td>
                    <td>{l.parcours || (p?.motif ? p.motif.slice(0, 40) : "—")}</td>
                    <td>
                      {action ? (
                        <span className={`dl-card-action ${action.urgence}`} title={action.libelle}>
                          {URGENCE[action.urgence]}
                        </span>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td>{jour(l.maj ?? undefined) ?? "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : (
      <div className="dl-grid">
        {patients.length === 0 ? (
          <div className="dl-empty">
            <FolderOpen className="ds-empty-ico" aria-hidden />
            <div className="dl-empty-text">
              {hasAny ? "Aucun résultat pour ces filtres." : "Aucun dossier pour l'instant."}
            </div>
            <div className="dl-empty-sub">
              Créez une fiche patiente pour démarrer une consultation.
            </div>
            <button type="button" className="dl-new-btn mt-6" onClick={onNew}>
              Créer un dossier
            </button>
          </div>
        ) : (
          patients.map((p, i) => {
            const age = patientAgeYears(p.ddn);
            const spec = p.specialite as Specialty | undefined;
            const r = resumes.get(p.id);
            const maj = jour(p.lastSaved ?? p.updatedAt ?? p.createdAt);
            return (
              <button
                key={p.id}
                type="button"
                className="dl-card"
                style={{ "--i": Math.min(i, 6) } as React.CSSProperties}
                onClick={() => onOpen(p.id)}
              >
                <div
                  className="dl-card-avatar"
                  style={{
                    background:
                      SPEC_AVATAR_COLORS[spec ?? ""] ?? "var(--teal)",
                  }}
                >
                  {patientInitials(p)}
                </div>
                <div className="dl-card-info">
                  <div className="dl-card-name">{getPatientDisplayName(p)}</div>
                  <div className="dl-card-meta">
                    {age != null ? `${age} ans` : "Âge ?"}
                    {p.motif && !motifRedondant(p.motif, r?.episode?.titre) ? ` · ${p.motif.slice(0, 40)}` : ""}
                  </div>
                  {r?.episode ? <div className="dl-card-episode">{r.episode.titre}</div> : null}
                  <div className="dl-card-foot">
                    {spec ? (
                      <span className={`dl-card-spec ${spec}`}>
                        {SPECIALTY_LABELS[spec]}
                      </span>
                    ) : null}
                    {r?.action ? (
                      <span className={`dl-card-action ${r.action.urgence}`} title={r.action.libelle}>
                        {URGENCE[r.action.urgence]}
                      </span>
                    ) : null}
                    {maj ? <span className="dl-card-date">Mis à jour le {maj}</span> : null}
                  </div>
                </div>
              </button>
            );
          })
        )}
      </div>
      )}
    </div>
  );
}
