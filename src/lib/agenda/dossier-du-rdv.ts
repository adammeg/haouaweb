/**
 * Dossier d'un rendez-vous (audit UX du 02/12/2026). Le rendez-vous ne garde que le nom saisi : le dossier n'est
 * retrouvé que si un seul dossier porte exactement ce nom (prénom nom ou nom prénom, sans accents ni casse).
 * Remplace l'ancienne recherche sur le premier mot, qui pouvait ouvrir le dossier d'une autre patiente.
 */
type PatienteMin = { id: string; prenom?: string; nom?: string };

const norm = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

export type ResultatDossierRdv =
  | { statut: "trouve"; id: string }
  | { statut: "aucun" }
  | { statut: "plusieurs"; ids: string[] };

export function dossierDuRdv(patients: PatienteMin[], nomRdv: string): ResultatDossierRdv {
  const cible = norm(nomRdv);
  if (!cible) return { statut: "aucun" };
  const ids = patients
    .filter((p) => {
      const prenom = norm(p.prenom ?? "");
      const nom = norm(p.nom ?? "");
      if (!prenom && !nom) return false;
      return cible === `${prenom} ${nom}`.trim() || cible === `${nom} ${prenom}`.trim();
    })
    .map((p) => p.id);
  if (ids.length === 1) return { statut: "trouve", id: ids[0] };
  if (ids.length === 0) return { statut: "aucun" };
  return { statut: "plusieurs", ids };
}
