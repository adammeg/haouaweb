"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { BellRing, CircleCheck, ClipboardClock, Dna, FileCheck, FileSearch, FlaskConical, Microscope, type LucideIcon } from "lucide-react";
import { useHawaeStore } from "@/stores/hawae-store";
import { useRappelsStore } from "@/stores/rappels-store";
import { useRdvStore } from "@/stores/rdv-store";
import { EMPTY_HISTORY_MAP, EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { bouclesOuvertes, LIBELLE_TYPE, type TypeBoucle, type Urgence } from "@/lib/workflow/a-traiter";

const URGENCE: Record<Urgence, string> = { haute: "Haute", moyenne: "Moyenne", basse: "Basse" };
/** Icône de chaque type de tâche (refonte de l'interface). */
const ICONES: Record<TypeBoucle, LucideIcon> = {
  bio_grossesse: FlaskConical,
  col: Microscope,
  pma: Dna,
  prescription: ClipboardClock,
  examen_sans_resultat: FileSearch,
  resultat_a_valider: FileCheck,
  rappel: BellRing,
};
const frDate = (d: string) => {
  const t = new Date(`${d}T00:00:00`);
  return Number.isNaN(t.getTime()) ? d : t.toLocaleDateString("fr-FR");
};

/** Écran « À traiter » : boucles ouvertes de toutes les patientes, triées par urgence puis par retard. */
export function ATraiterClient() {
  const router = useRouter();
  const patientsMap = useHawaeStore((s) => (s.currentUserId ? s.patientsByUser[s.currentUserId] ?? EMPTY_PATIENTS_MAP : EMPTY_PATIENTS_MAP));
  const histMap = useHawaeStore((s) => (s.currentUserId ? s.historyByUser[s.currentUserId] ?? EMPTY_HISTORY_MAP : EMPTY_HISTORY_MAP));
  const openPatient = useHawaeStore((s) => s.openPatient);
  const rappels = useRappelsStore((s) => s.list);
  const rdvs = useRdvStore((s) => s.list);
  const [filtre, setFiltre] = useState<TypeBoucle | "tous">("tous");

  const boucles = useMemo(
    () => bouclesOuvertes(Object.values(patientsMap), histMap, rappels, rdvs),
    [patientsMap, histMap, rappels, rdvs],
  );
  const visibles = boucles.filter((b) => filtre === "tous" || b.type === filtre);
  const compte = (t: TypeBoucle) => boucles.filter((b) => b.type === t).length;

  const ouvrir = (id?: string) => {
    if (!id) return;
    openPatient(id);
    router.push("/dossier");
  };

  return (
    <div className="a-traiter">
      <header className="a-traiter-head">
        <h1>À traiter</h1>
        <p>
          Ce qui aurait dû être fait et ne l&apos;est pas : biologie de grossesse, dépistage du col, parcours PMA, examens prescrits ou restés sans résultat, résultats importés à valider
          et
          rappels en retard. Trié par urgence, puis par retard.
        </p>
      </header>
      <div className="a-traiter-filtres" role="group" aria-label="Filtrer par type">
        <button type="button" className="pb-btn" aria-pressed={filtre === "tous"} onClick={() => setFiltre("tous")}>
          Tout ({boucles.length})
        </button>
        {(Object.keys(LIBELLE_TYPE) as TypeBoucle[]).map((t) => (
          <button key={t} type="button" className={`pb-btn${compte(t) ? "" : " a-traiter-filtre-vide"}`} aria-pressed={filtre === t} onClick={() => setFiltre(t)}>
            {LIBELLE_TYPE[t]} ({compte(t)})
          </button>
        ))}
      </div>
      {visibles.length === 0 ? (
        <p className="a-traiter-vide">
          <CircleCheck className="ds-empty-ico" aria-hidden />
          Rien en retard{filtre === "tous" ? "" : " pour ce type"}.
        </p>
      ) : (
        <ul className="a-traiter-liste">
          {visibles.map((b, i) => (
            <li key={b.id} className={`a-traiter-item urg-${b.urgence}`} style={{ "--i": Math.min(i, 12) } as React.CSSProperties}>
              <span className={`a-traiter-urg urg-${b.urgence}`}>{URGENCE[b.urgence]}</span>
              <div className="a-traiter-corps">
                <div className="a-traiter-ligne1">
                  {b.patientId ? (
                    <button type="button" className="a-traiter-patiente" onClick={() => ouvrir(b.patientId)}>
                      {b.patient}
                    </button>
                  ) : (
                    <span className="a-traiter-patiente">{b.patient}</span>
                  )}
                  <span className="a-traiter-type">
                    {(() => {
                      const Icone = ICONES[b.type];
                      return <Icone className="ds-ico" aria-hidden />;
                    })()}
                    {LIBELLE_TYPE[b.type]}
                  </span>
                </div>
                <div>{b.libelle}</div>
                <div className="bio-meta">
                  Échéance {frDate(b.echeance)} · {b.retardJours} j de retard · {b.source}
                  {b.ragId ? ` (${b.ragId})` : ""}
                </div>
                {b.sansContact || b.rdvPrevu ? (
                  <div className="a-traiter-badges">
                    {b.sansContact ? <span className="a-traiter-badge alerte">Aucun contact depuis l&apos;échéance</span> : null}
                    {b.rdvPrevu ? <span className="a-traiter-badge">RDV prévu le {frDate(b.rdvPrevu)}</span> : null}
                  </div>
                ) : null}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
