/**
 * Rendez-vous d'agenda tirés du calendrier de stimulation (03/12/2026) : échographies, contrôle de désensibilisation,
 * ponction, transfert, β-hCG. Chaque rendez-vous porte une étiquette stable dans ses notes ; un nouvel envoi met à jour
 * le même rendez-vous au lieu de le dupliquer. Les injections à domicile et le déclenchement ne deviennent pas des
 * rendez-vous. Les heures par défaut ne sont qu'un créneau proposé, modifiable dans l'agenda.
 */
import type { Rdv, RdvDraft, RdvType } from "@/stores/rdv-store";
import type { EvenementCalendrier, StatutEvenement } from "./calendrier-stimulation";

export type RendezVousPma = { cle: string; date: string; heure: string; duree: number; type: RdvType; titre: string; statut: StatutEvenement };

const HEURE: Record<Exclude<EvenementCalendrier["rdv"], null>, string> = { echo: "08:30", bilan: "08:00", chirurgie: "10:00" };
const DUREE: Record<Exclude<EvenementCalendrier["rdv"], null>, number> = { echo: 20, bilan: 15, chirurgie: 30 };

/** Rendez-vous à venir (aujourd'hui compris) que le calendrier propose. */
export function rendezVousPma(evts: EvenementCalendrier[], today: string): RendezVousPma[] {
  return evts
    .filter((e) => e.rdv && e.statut !== "reel" && e.date >= today)
    .map((e) => ({
      cle: e.cle,
      date: e.date,
      heure: e.heure ?? HEURE[e.rdv!],
      duree: e.type === "ponction" ? 60 : DUREE[e.rdv!],
      type: e.rdv!,
      titre: e.titre,
      statut: e.statut,
    }));
}

export const etiquettePma = (patientId: string, cycleId: string | undefined, cle: string) => `[PMA ${patientId}${cycleId ? "/" + cycleId : ""} ${cle}]`;

export function ajouterRendezVousPma(a: {
  patientId: string;
  patientName: string;
  tel?: string;
  cycleId?: string;
  rdvs: RendezVousPma[];
  liste: Rdv[];
  saveRdv: (d: RdvDraft) => string;
  updateRdv: (id: string, patch: Partial<Rdv>) => void;
}): { ajoutes: number; misAJour: number; inchanges: number } {
  const n = { ajoutes: 0, misAJour: 0, inchanges: 0 };
  for (const r of a.rdvs) {
    const tag = etiquettePma(a.patientId, a.cycleId, r.cle);
    const note = `PMA : ${r.titre}${r.statut === "estime" ? " (date estimée, à confirmer)" : ""} ${tag}`;
    const existant = a.liste.find((x) => x.notes.includes(tag) && x.statut !== "annule");
    if (existant) {
      if (existant.date === r.date && existant.heure === r.heure && existant.notes === note) n.inchanges++;
      else {
        a.updateRdv(existant.id, { date: r.date, heure: r.heure, notes: note });
        n.misAJour++;
      }
      continue;
    }
    a.saveRdv({ patient: a.patientName, tel: a.tel ?? "", date: r.date, heure: r.heure, duree: r.duree, type: r.type, statut: "attente", notes: note });
    n.ajoutes++;
  }
  return n;
}
