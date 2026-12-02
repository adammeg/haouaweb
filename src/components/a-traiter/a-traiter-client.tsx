"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { BellPlus, BellRing, CalendarClock, CircleCheck, FolderOpen, Phone, Undo2, ClipboardClock, Dna, FileCheck, FileSearch, FlaskConical, Microscope, type LucideIcon } from "lucide-react";
import { useHawaeStore } from "@/stores/hawae-store";
import { useRappelsStore } from "@/stores/rappels-store";
import { useRdvStore } from "@/stores/rdv-store";
import { EMPTY_HISTORY_MAP, EMPTY_PATIENTS_MAP } from "@/lib/empty-stable";
import { ajouterJours, bouclesOuvertes, etatSuivi, grouperParPatiente, LIBELLE_TYPE, type EtatSuivi, type GroupePatiente, type TypeBoucle, type Urgence } from "@/lib/workflow/a-traiter";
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
  const noterSuivi = useHawaeStore((s) => s.noterSuiviBoucles);
  const [montrerReportes, setMontrerReportes] = useState(false);
  const aujourdhui = new Date().toISOString().slice(0, 10);
  // Contact noté et report (audit UX du 02/12/2026) : une carte reportée quitte la liste jusqu'à la date choisie.
  // Le report se juge sur la carte complète de la patiente (tous types), puis s'applique au filtre choisi.
  const clesReportees = new Set(
    grouperParPatiente(boucles)
      .filter((g) => etatSuivi(g, g.patientId ? patientsMap[g.patientId]?.suiviBoucles : undefined, aujourdhui).reporte)
      .map((g) => g.cle),
  );
  const avecEtat = groupes.map((g) => {
    const e = etatSuivi(g, g.patientId ? patientsMap[g.patientId]?.suiviBoucles : undefined, aujourdhui);
    return { g, e: { ...e, reporte: clesReportees.has(g.cle) } };
  });
  const actifs = avecEtat.filter((x) => !x.e.reporte);
  const reportes = avecEtat.filter((x) => x.e.reporte);
  const cleDe = (b: (typeof boucles)[number]) => (b.patientId ? b.patientId : null);
  const actives = boucles.filter((b) => !(cleDe(b) && clesReportees.has(cleDe(b)!)));
  const noter = (g: GroupePatiente, patch: Parameters<typeof noterSuivi>[2]) => {
    if (g.patientId) noterSuivi(g.patientId, g.boucles.map((b) => b.id), patch);
  };
  // Compteurs des filtres : lignes à traiter maintenant, sans les cartes reportées.
  const compte = (t: TypeBoucle) => actives.filter((b) => b.type === t).length;

  const ouvrir = (id?: string) => {
    if (!id) return;
    openPatient(id);
    router.push("/dossier");
  };

  const carte = (g: GroupePatiente, e: EtatSuivi, i: number) => (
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
        {g.sansContact || g.rdvPrevu || e.contacteeLe || e.reporte ? (
          <div className="a-traiter-badges">
            {g.sansContact && !e.contacteeLe ? <span className="a-traiter-badge alerte">Aucun contact depuis l&apos;échéance</span> : null}
            {e.contacteeLe ? <span className="a-traiter-badge">Contactée le {frDate(e.contacteeLe)}</span> : null}
            {e.reporte && e.reporteJusquau ? <span className="a-traiter-badge">Reportée jusqu&apos;au {frDate(e.reporteJusquau)}</span> : null}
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
          {g.patientId ? (
            <button type="button" className="pb-btn" onClick={() => noter(g, { contacteeLe: aujourdhui })}>
              <Phone className="ds-ico" aria-hidden /> Patiente contactée
            </button>
          ) : null}
          {g.patientId && !e.reporte ? (
            <span className="a-traiter-reporter" role="group" aria-label={`Reporter ${g.patient}`}>
              <CalendarClock className="ds-ico" aria-hidden /> Reporter
              <button type="button" className="pb-btn" onClick={() => noter(g, { reporteJusquau: ajouterJours(aujourdhui, 7) })}>
                7 jours
              </button>
              <button type="button" className="pb-btn" onClick={() => noter(g, { reporteJusquau: ajouterJours(aujourdhui, 14) })}>
                14 jours
              </button>
            </span>
          ) : null}
          {g.patientId && e.reporte ? (
            <button type="button" className="pb-btn" onClick={() => noter(g, { reporteJusquau: undefined })}>
              <Undo2 className="ds-ico" aria-hidden /> Annuler le report
            </button>
          ) : null}
        </div>
      </div>
    </li>
  );

  return (
    <div className="a-traiter">
      <header className="a-traiter-head">
        <h1>À traiter</h1>
        <p>
          Ce qui aurait dû être fait et ne l&apos;est pas : biologie de grossesse, dépistage du col, parcours PMA, examens prescrits ou restés sans résultat, résultats importés à valider
          et
          rappels en retard. Trié par urgence, puis par retard. Une ligne disparaît quand le résultat est saisi dans
          le dossier ; « Reporter » la masque seulement pour quelques jours.
        </p>
      </header>
      <div className="a-traiter-filtres" role="group" aria-label="Filtrer par type">
        <button type="button" className="pb-btn" aria-pressed={filtre === "tous"} onClick={() => setFiltre("tous")}>
          Tout ({actives.length})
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
        <>
          {actifs.length ? (
            <ul className="a-traiter-liste">{actifs.map(({ g, e }, i) => carte(g, e, i))}</ul>
          ) : (
            <p className="a-traiter-vide">
              <CircleCheck className="ds-empty-ico" aria-hidden />
              Tout le reste est reporté.
            </p>
          )}
          {reportes.length ? (
            <section className="a-traiter-reportes">
              <button type="button" className="pb-btn" aria-expanded={montrerReportes} onClick={() => setMontrerReportes((v) => !v)}>
                {montrerReportes ? "Masquer" : "Afficher"} les reportées ({reportes.length})
              </button>
              {montrerReportes ? <ul className="a-traiter-liste">{reportes.map(({ g, e }, i) => carte(g, e, i))}</ul> : null}
            </section>
          ) : null}
        </>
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
