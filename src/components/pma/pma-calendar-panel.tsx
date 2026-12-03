"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { CalendarDays, CalendarPlus, List, Printer } from "lucide-react";
import type { IvfAnalysis, IvfProtocolOption } from "@/lib/pma/ivf-types";
import type { CalendrierCyclePma, CyclePma } from "@/types/domain";
import {
  calculerCalendrier,
  evenementsDuJour,
  frCourt,
  grilleMois,
  type EvenementCalendrier,
  type OrigineEvenement,
  type StatutEvenement,
} from "@/lib/pma/calendrier-stimulation";
import { delaisEffectifs } from "@/lib/pma/delais-centre";
import { imprimerPlanPatiente } from "@/lib/pma/calendrier-impression";
import { rendezVousPma, ajouterRendezVousPma } from "@/lib/pma/calendrier-agenda";
import { usePractitionerStore } from "@/stores/practitioner-store";
import { useRdvStore } from "@/stores/rdv-store";
import { confirmer, informer } from "@/components/ui/dialogue";

const STATUT: Record<StatutEvenement, string> = { reel: "Saisi", prevu: "Prévu", estime: "Estimé" };
const AIDE_STATUT: Record<StatutEvenement, string> = {
  reel: "Saisi dans le cycle",
  prevu: "Calculé à partir d'une date connue",
  estime: "Dépend du déclenchement estimé : se précisera à l'échographie",
};

/** « 21 h », « 9 h 30 » */
function heureFr(h: string): string {
  const [hh, mm] = h.split(":");
  return `${Number(hh)} h${mm && mm !== "00" ? ` ${mm}` : ""}`;
}

function aujourdhui(): string {
  const t = new Date();
  return `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}-${String(t.getDate()).padStart(2, "0")}`;
}

function Origine({ o }: { o: OrigineEvenement }) {
  if (o.kind === "saisi") return <span className="pmc-orig saisi">Saisi dans le cycle</span>;
  if (o.kind === "depart") return <span className="pmc-orig saisi">Point de départ</span>;
  if (o.kind === "centre") return <span className="pmc-orig centre">Délai du centre : {o.libelle}</span>;
  return (
    <span className="pmc-orig eshre" title={o.texte}>
      ESHRE 2025 {o.ragId.replace("ESHRE-OS-2025-", "")}
    </span>
  );
}

function Quand({ e }: { e: EvenementCalendrier }) {
  return (
    <>
      {frCourt(e.date)}
      {e.heure ? ` à ${heureFr(e.heure)}` : ""}
    </>
  );
}

function CarteResume({ titre, e }: { titre: string; e?: EvenementCalendrier }) {
  return (
    <div className={`pmc-kpi${e ? ` ${e.statut}` : ""}`}>
      <span className="pmc-kpi-titre">{titre}</span>
      {e ? (
        <>
          <strong>
            <Quand e={e} />
          </strong>
          <span className={`pmc-statut ${e.statut}`} title={AIDE_STATUT[e.statut]}>
            {STATUT[e.statut]}
          </span>
        </>
      ) : (
        <strong className="pmc-kpi-vide">—</strong>
      )}
    </div>
  );
}

function Ligne({ e, today }: { e: EvenementCalendrier; today: string }) {
  const passe = (e.fin ?? e.date) < today;
  return (
    <li className={`pmc-evt ${e.type}${passe ? " passe" : ""}${e.date === today ? " aujourdhui" : ""}`}>
      <div className="pmc-evt-date">
        <strong>{frCourt(e.date)}</strong>
        {e.heure ? <span>{heureFr(e.heure)}</span> : null}
        {e.jourStim ? <span className="pmc-j">J{e.jourStim} stim.</span> : e.jourCycle ? <span className="pmc-j">J{e.jourCycle} du cycle</span> : null}
      </div>
      <div className="pmc-evt-corps">
        <div className="pmc-evt-titre">
          {e.titre}
          <span className={`pmc-statut ${e.statut}`} title={AIDE_STATUT[e.statut]}>
            {STATUT[e.statut]}
          </span>
        </div>
        {e.fin && e.fin !== e.date ? <p className="pmc-evt-fin">Jusqu&apos;au {frCourt(e.fin)}</p> : null}
        {e.detail ? <p className="pmc-evt-detail">{e.detail}</p> : null}
        <div className="pmc-origs">
          {e.origines.map((o, i) => (
            <Origine key={i} o={o} />
          ))}
        </div>
      </div>
    </li>
  );
}

const PASTILLE: Record<EvenementCalendrier["type"], string> = {
  regles: "Règles",
  injection: "Injection",
  echo: "Écho",
  declenchement: "Déclenchement",
  ponction: "Ponction",
  transfert: "Transfert",
  labo: "β-hCG",
  soutien: "Progestérone",
};

function VueMois({ evts, today }: { evts: EvenementCalendrier[]; today: string }) {
  const mois = useMemo(() => {
    if (!evts.length) return [];
    const debut = evts[0]!.date;
    const fin = evts.reduce((m, e) => ((e.fin ?? e.date) > m ? (e.fin ?? e.date) : m), debut);
    const out: string[] = [];
    let m = debut.slice(0, 7) + "-01";
    while (m <= fin && out.length < 4) {
      out.push(m);
      const [y, mo] = m.split("-").map(Number);
      m = `${mo === 12 ? y! + 1 : y}-${String(mo === 12 ? 1 : mo! + 1).padStart(2, "0")}-01`;
    }
    return out;
  }, [evts]);

  return (
    <div className="pmc-mois-liste">
      {mois.map((m) => {
        const g = grilleMois(m);
        return (
          <section key={m} className="pmc-mois" aria-label={g.mois}>
            <h4>{g.mois}</h4>
            <div className="pmc-grille" role="grid">
              {["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."].map((j) => (
                <div key={j} className="pmc-grille-entete" role="columnheader">
                  {j}
                </div>
              ))}
              {g.cases.map((c, i) => {
                if (!c) return <div key={i} className="pmc-case vide" />;
                const du = evenementsDuJour(evts, c);
                // Les événements ponctuels d'abord, puis les traitements quotidiens (un seul trait par traitement).
                const ponctuels = du.filter((e) => e.date === c || !e.fin);
                const quotidiens = du.filter((e) => e.fin && e.date !== c);
                return (
                  <div key={c} className={`pmc-case${c === today ? " aujourdhui" : ""}${c < today ? " passe" : ""}`} role="gridcell">
                    <span className="pmc-case-num">{Number(c.slice(8))}</span>
                    {ponctuels.map((e) => (
                      <span key={e.cle} className={`pmc-pastille ${e.type} ${e.statut}`} title={`${e.titre} (${STATUT[e.statut].toLowerCase()})`}>
                        {e.heure ? `${heureFr(e.heure)} ` : ""}
                        {PASTILLE[e.type]}
                      </span>
                    ))}
                    {quotidiens.length ? (
                      <span className="pmc-traits" aria-label={quotidiens.map((e) => e.titre).join(", ")}>
                        {quotidiens.map((e) => (
                          <span key={e.cle} className={`pmc-trait ${e.type}`} title={e.titre} />
                        ))}
                      </span>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}
      <p className="pmc-legende">
        {(["injection", "soutien", "echo", "declenchement", "ponction", "transfert", "labo"] as const).map((t) => (
          <span key={t}>
            <span className={`pmc-trait ${t}`} aria-hidden /> {PASTILLE[t]}
          </span>
        ))}
        <span>Pointillés : date estimée</span>
      </p>
    </div>
  );
}

export function PmaCalendarPanel({
  analysis,
  selectedProto,
  patientName,
  patientId,
  patientTel,
  cycle,
  depart,
  onDepart,
  persistant,
}: {
  analysis: IvfAnalysis;
  selectedProto: IvfProtocolOption | undefined;
  patientName: string;
  patientId: string;
  patientTel?: string;
  /** Cycle PMA ouvert de la patiente : ses faits saisis recalculent le calendrier. */
  cycle: CyclePma | null;
  depart: CalendrierCyclePma | null;
  onDepart: (c: CalendrierCyclePma) => void;
  /** Vrai si le point de départ est enregistré dans le cycle ouvert. */
  persistant: boolean;
}) {
  const profil = usePractitionerStore((s) => s.profile);
  const saveRdv = useRdvStore((s) => s.saveRdv);
  const updateRdv = useRdvStore((s) => s.updateRdv);
  const [vue, setVue] = useState<"liste" | "mois">("liste");
  const today = aujourdhui();
  const delais = useMemo(() => delaisEffectifs(profil.delaisPma), [profil.delaisPma]);

  const cal = useMemo(
    () =>
      selectedProto
        ? calculerCalendrier({
            protocoleId: selectedProto.id,
            dose: selectedProto.dose,
            freezeAll: selectedProto.freezeAll,
            forteReponse: analysis.ohss.level === "high",
            depart,
            cycle,
            delais,
          })
        : null,
    [selectedProto, analysis.ohss.level, depart, cycle, delais],
  );

  if (!selectedProto || !cal) {
    return (
      <div className="pma-card pma-empty">
        <CalendarDays className="ds-empty-ico" aria-hidden />
        <p className="font-bold">Calendrier non généré</p>
        <p className="mt-2 text-sm text-[var(--muted)]">Lancez l&apos;analyse puis choisissez un protocole.</p>
      </div>
    );
  }

  const naturel = selectedProto.id === "naturel";
  const long = selectedProto.id === "long";
  const modeDepart = depart?.depart ?? "regles";
  const dateDepart = depart?.date ?? "";
  const changer = (p: Partial<CalendrierCyclePma>) =>
    onDepart({ depart: modeDepart, date: dateDepart, ...(depart?.transfertJour ? { transfertJour: depart.transfertJour } : {}), ...p });
  const faits = [
    cycle?.jours?.length ? "premier jour d'injection" : null,
    cycle?.monitorages?.length ? `${cycle.monitorages.length} échographie(s)` : null,
    cycle?.declenchement ? "heure du déclenchement" : null,
    cycle?.ponction ? "ponction" : null,
    cycle?.transfert ? "transfert" : null,
  ].filter(Boolean);
  const rdvs = rendezVousPma(cal.evenements, today);

  async function versAgenda() {
    if (!rdvs.length) {
      void informer("Aucun rendez-vous à venir à ajouter (échographies, ponction, transfert, β-hCG).", "Agenda");
      return;
    }
    const liste = rdvs.map((r) => `• ${frCourt(r.date)} à ${heureFr(r.heure)} : ${r.titre}`).join("\n");
    if (!(await confirmer(`Ajouter ou mettre à jour ces rendez-vous dans l'agenda pour ${patientName} ?\n\n${liste}`, { titre: "Rendez-vous du protocole", libelleOk: "Ajouter à l'agenda" }))) return;
    const n = ajouterRendezVousPma({ patientId, patientName, tel: patientTel, cycleId: cycle?.id, rdvs, liste: useRdvStore.getState().list, saveRdv, updateRdv });
    void informer(`${n.ajoutes} rendez-vous ajouté(s), ${n.misAJour} mis à jour, ${n.inchanges} déjà à jour.`, "Agenda");
  }

  return (
    <div className="pma-card pmc">
      <div className="pmc-entete">
        <div>
          <h3 className="pma-card-title">Calendrier : {selectedProto.name}</h3>
          <p className="pmc-sous-titre">
            {cal.freezeAll ? "Freeze-all · " : ""}Déclenchement par {cal.declenchementAgoniste ? "agoniste de la GnRH" : "hCG"}
            {faits.length ? ` · recalculé avec : ${faits.join(", ")}` : ""}
          </p>
        </div>
        <div className="pmc-actions">
          <button type="button" className="pmc-btn" disabled={!cal.evenements.length} onClick={() => imprimerPlanPatiente({ patientName, protocole: selectedProto.name, cal, praticien: profil, today })}>
            <Printer className="ds-ico" aria-hidden /> Plan patiente
          </button>
          <button type="button" className="pmc-btn primaire" disabled={!cal.evenements.length} onClick={versAgenda}>
            <CalendarPlus className="ds-ico" aria-hidden /> Agenda{rdvs.length ? ` (${rdvs.length})` : ""}
          </button>
        </div>
      </div>

      {!profil.delaisPmaValidesLe ? (
        <p className="pmc-alerte" role="note">
          Délais du centre non encore validés : les dates utilisent des valeurs usuelles par défaut.{" "}
          <Link href="/settings#delais-pma">Les vérifier et les valider dans Paramètres</Link>
        </p>
      ) : null}

      <fieldset className="pmc-depart">
        <legend>Point de départ du calendrier</legend>
        <div className="pmc-segment" role="radiogroup" aria-label="Point de départ">
          {(
            [
              ["regles", long ? "Règles du cycle précédent (J1)" : "Premier jour des règles (J1)"],
              ["stimulation", "Premier jour d'injection"],
            ] as const
          ).map(([v, l]) =>
            naturel && v === "stimulation" ? null : (
              <label key={v} className={modeDepart === v ? "actif" : ""}>
                <input type="radio" name="pmc-depart" value={v} checked={modeDepart === v} onChange={() => changer({ depart: v })} />
                {l}
              </label>
            ),
          )}
        </div>
        <label className="pmc-champ">
          <span>Date</span>
          <input type="date" value={dateDepart} onChange={(e) => changer({ date: e.target.value })} />
        </label>
        {!cal.freezeAll ? (
          <label className="pmc-champ">
            <span>Transfert prévu</span>
            <select value={depart?.transfertJour ?? delais.transfertJour} onChange={(e) => changer({ transfertJour: Number(e.target.value) as 2 | 3 | 5 })}>
              <option value={2}>J2</option>
              <option value={3}>J3</option>
              <option value={5}>J5 (blastocyste)</option>
            </select>
          </label>
        ) : null}
        {dateDepart && !persistant ? <p className="pmc-note">Ouvrez un cycle PMA dans le dossier pour enregistrer ce point de départ.</p> : null}
      </fieldset>

      {!cal.evenements.length ? (
        <div className="pma-empty">
          <CalendarDays className="ds-empty-ico" aria-hidden />
          <p className="font-bold">Indiquez le point de départ</p>
          <p className="mt-2 text-sm text-[var(--muted)]">
            Toutes les dates du protocole seront calculées, puis recalculées automatiquement avec les faits saisis dans le cycle.
          </p>
        </div>
      ) : (
        <>
          <div className="pmc-kpis">
            {!naturel ? <CarteResume titre="Début de stimulation" e={cal.resume.debutStim} /> : null}
            <CarteResume titre="Déclenchement" e={cal.resume.declenchement} />
            <CarteResume titre="Ponction" e={cal.resume.ponction} />
            {!cal.freezeAll ? (
              <>
                <CarteResume titre="Transfert" e={cal.resume.transfert} />
                <CarteResume titre="β-hCG" e={cal.resume.bhcg} />
              </>
            ) : null}
          </div>

          {cal.avertissements.map((a) => (
            <p key={a} className="pmc-alerte" role="alert">
              {a}
            </p>
          ))}

          <div className="pmc-vues" role="tablist" aria-label="Affichage">
            <button type="button" role="tab" aria-selected={vue === "liste"} className={vue === "liste" ? "actif" : ""} onClick={() => setVue("liste")}>
              <List className="ds-ico" aria-hidden /> Liste
            </button>
            <button type="button" role="tab" aria-selected={vue === "mois"} className={vue === "mois" ? "actif" : ""} onClick={() => setVue("mois")}>
              <CalendarDays className="ds-ico" aria-hidden /> Mois
            </button>
          </div>

          {vue === "liste" ? (
            <ol className="pmc-liste">
              {cal.evenements.map((e) => (
                <Ligne key={e.cle} e={e} today={today} />
              ))}
            </ol>
          ) : (
            <VueMois evts={cal.evenements} today={today} />
          )}

          {cal.aProgrammer.map((a) => (
            <p key={a} className="pmc-note">
              {a}
            </p>
          ))}
          <p className="pmc-note">
            <strong>Saisi</strong> : date entrée dans le cycle. <strong>Prévu</strong> : calculé à partir d&apos;une date connue.{" "}
            <strong>Estimé</strong> : dépend du déclenchement, fixé à l&apos;échographie ; tout se recalcule dès que l&apos;heure
            réelle est saisie dans « Stimulation ». Les délais du centre ne sont pas des recommandations sourcées ; les
            repères ESHRE 2025 sont indiqués avec leur référence.
          </p>
        </>
      )}
    </div>
  );
}
