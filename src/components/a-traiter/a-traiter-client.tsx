"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { BellPlus, BellRing, CircleCheck, FolderOpen, ClipboardClock, Dna, FileCheck, FileSearch, FlaskConical, Microscope, type LucideIcon } from "lucide-react";
import { useHawaeStore } from "@/stores/hawae-store";
import { useRappelsStore } from "@/stores/rappels-store";
import { useRdvStore } from "@/stores/rdv-store";
import { EMPTY_HISTORY_MAP, EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { bouclesOuvertes, grouperParPatiente, LIBELLE_TYPE, type GroupePatiente, type TypeBoucle, type Urgence } from "@/lib/workflow/a-traiter";
import type { RappelCat, RappelUrgence } from "@/stores/rappels-store";
import { RappelModal } from "@/components/rappels/rappel-modal";

const URGENCE: Record<Urgence, string> = { haute: "Haute", moyenne: "Moyenne", basse: "Basse" };
const URGENCE_RAPPEL: Record<Urgence, RappelUrgence> = { haute: "high", moyenne: "medium", basse: "low" };
const CAT_RAPPEL: Record<TypeBoucle, RappelCat> = {
  bio_grossesse: "bilan",
  col: "bilan",
  pma: "autre",
  prescription: "bilan",
  examen_sans_resultat: "bilan",
  resultat_a_valider: "bilan",
  rappel: "autre",
};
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
  const groupes = useMemo(() => grouperParPatiente(visibles), [visibles]);
  const [rappelPour, setRappelPour] = useState<GroupePatiente | null>(null);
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
          {groupes.map((g, i) => (
            <li key={g.cle} className={`a-traiter-item urg-${g.urgence}`} style={{ "--i": Math.min(i, 6) } as React.CSSProperties}>
              <span className={`a-traiter-urg urg-${g.urgence}`}>{URGENCE[g.urgence]}</span>
              <div className="a-traiter-corps">
                <div className="a-traiter-ligne1">
                  <span className="a-traiter-patiente">{g.patient}</span>
                  <span className="a-traiter-type">
                    {g.boucles.length} élément{g.boucles.length > 1 ? "s" : ""} · jusqu&apos;à {g.retardMax} j de retard
                  </span>
                </div>
                <ul className="a-traiter-sous">
                  {g.boucles.map((b) => {
                    const Icone = ICONES[b.type];
                    return (
                      <li key={b.id}>
                        <Icone className="ds-ico" aria-hidden />
                        <span>
                          <strong>{b.libelle}</strong>
                          <span className="bio-meta">
                            {" "}
                            · {LIBELLE_TYPE[b.type]} · échéance {frDate(b.echeance)} ({b.retardJours} j) ·{" "}
                            <span title={b.ragId ? `Référence : ${b.ragId}` : undefined}>{b.source}</span>
                          </span>
                        </span>
                      </li>
                    );
                  })}
                </ul>
                {g.sansContact || g.rdvPrevu ? (
                  <div className="a-traiter-badges">
                    {g.sansContact ? <span className="a-traiter-badge alerte">Aucun contact depuis l&apos;échéance</span> : null}
                    {g.rdvPrevu ? <span className="a-traiter-badge">RDV prévu le {frDate(g.rdvPrevu)}</span> : null}
                  </div>
                ) : null}
                <div className="a-traiter-actions">
                  {g.patientId ? (
                    <button type="button" className="pb-btn" onClick={() => ouvrir(g.patientId)}>
                      <FolderOpen className="ds-ico" aria-hidden /> Ouvrir le dossier
                    </button>
                  ) : null}
                  <button type="button" className="pb-btn" onClick={() => setRappelPour(g)}>
                    <BellPlus className="ds-ico" aria-hidden /> Planifier un rappel
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
      <RappelModal
        open={rappelPour !== null}
        onClose={() => setRappelPour(null)}
        initial={
          rappelPour
            ? {
                patient: rappelPour.patient,
                urgence: URGENCE_RAPPEL[rappelPour.urgence],
                cat: CAT_RAPPEL[rappelPour.boucles[0]!.type],
                desc: `Relancer : ${rappelPour.boucles.map((b) => b.libelle).join(" ; ")}`.slice(0, 280),
              }
            : undefined
        }
      />
    </div>
  );
}
