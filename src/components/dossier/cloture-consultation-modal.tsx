"use client";

import { useEffect, useId, useRef, useState } from "react";
import type { ClotureConsultation } from "@/types/domain";

type Statut = ClotureConsultation["statut"];

const CHOIX: { statut: Statut; titre: string; aide: string; placeholder: string }[] = [
  {
    statut: "diagnostic",
    titre: "Diagnostic posé",
    aide: "Le diagnostic retenu et, si besoin, la conduite à tenir.",
    placeholder: "Ex. : SOPK, pilule œstroprogestative, revoir dans 3 mois",
  },
  {
    statut: "attente",
    titre: "En attente de complément",
    aide: "Ce qu'il manque pour conclure : examen, résultat, avis…",
    placeholder: "Ex. : attend l'échographie pelvienne et le bilan hormonal J3",
  },
];

/**
 * Fenêtre « Terminer la consultation » (02/12/2026) : le choix entre diagnostic posé et attente d'un complément
 * est obligatoire, avec un message libre. Quitter le dossier sans passer par ici ne change rien.
 */
export function ClotureConsultationModal({
  open,
  onClose,
  onConfirm,
}: {
  open: boolean;
  onClose: () => void;
  onConfirm: (c: Omit<ClotureConsultation, "le">) => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const [statut, setStatut] = useState<Statut | null>(null);
  const [texte, setTexte] = useState("");
  const [tente, setTente] = useState(false);
  const titreId = useId();
  const erreurId = useId();

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) {
      setStatut(null);
      setTexte("");
      setTente(false);
      d.showModal();
    } else if (!open && d.open) d.close();
  }, [open]);

  const choix = CHOIX.find((c) => c.statut === statut);
  const erreur = !statut
    ? "Choisissez « Diagnostic posé » ou « En attente de complément »."
    : !texte.trim()
      ? statut === "diagnostic"
        ? "Écrivez le diagnostic."
        : "Écrivez ce qui est attendu."
      : null;

  return (
    <dialog
      ref={ref}
      className="dlg dlg-cloture"
      aria-labelledby={titreId}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          setTente(true);
          if (erreur || !statut) return;
          onConfirm({ statut, texte });
        }}
      >
        <h2 id={titreId}>Terminer la consultation</h2>
        <p>Comment se conclut cette consultation ? Ce sera rappelé en haut du dossier à la prochaine visite.</p>

        <fieldset className="cloture-choix" aria-describedby={tente && !statut ? erreurId : undefined}>
          <legend className="sr-only">Conclusion</legend>
          {CHOIX.map((c) => (
            <label key={c.statut} className={statut === c.statut ? "actif" : ""}>
              <input
                type="radio"
                name="cloture-statut"
                value={c.statut}
                checked={statut === c.statut}
                onChange={() => setStatut(c.statut)}
              />
              <span>
                <strong>{c.titre}</strong>
                <small>{c.aide}</small>
              </span>
            </label>
          ))}
        </fieldset>

        {choix ? (
          <label className="cloture-texte">
            <span>{choix.statut === "diagnostic" ? "Diagnostic" : "Complément attendu"}</span>
            <textarea
              rows={3}
              value={texte}
              placeholder={choix.placeholder}
              onChange={(e) => setTexte(e.target.value)}
              aria-invalid={tente && !texte.trim() ? true : undefined}
              aria-describedby={tente && erreur ? erreurId : undefined}
              autoFocus
            />
          </label>
        ) : null}

        {tente && erreur ? (
          <p id={erreurId} className="cloture-erreur" role="alert">
            {erreur}
          </p>
        ) : null}

        <div className="dlg-actions">
          <button type="button" className="dlg-btn" onClick={onClose}>
            Retour au dossier
          </button>
          <button type="submit" className="dlg-btn primaire">
            Enregistrer et terminer
          </button>
        </div>
      </form>
    </dialog>
  );
}
