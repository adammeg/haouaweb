"use client";

import { useEffect, useId, useRef, useState } from "react";
import { create } from "zustand";

/**
 * Boîte de dialogue de l'application (audit UX du 02/12/2026, lot 3) : remplace alert / confirm / prompt du navigateur.
 * Fenêtre modale native (<dialog>) : focus piégé, Échap annule, focus rendu à l'élément d'origine à la fermeture.
 * Une seule demande à la fois ; une nouvelle demande annule la précédente.
 */
type Demande = {
  type: "confirmer" | "informer" | "saisir";
  titre: string;
  message: string;
  libelleOk: string;
  danger: boolean;
  valeur: string;
  resolve: (v: boolean | string | null) => void;
};

const useDialogue = create<{ demande: Demande | null }>(() => ({ demande: null }));

function demander(d: Omit<Demande, "resolve">): Promise<boolean | string | null> {
  return new Promise((resolve) => {
    const precedente = useDialogue.getState().demande;
    if (precedente) precedente.resolve(precedente.type === "confirmer" ? false : null);
    useDialogue.setState({ demande: { ...d, resolve } });
  });
}

/** Confirmation : résout à vrai seulement si l'utilisateur valide. */
export function confirmer(
  message: string,
  options: { titre?: string; libelleOk?: string; danger?: boolean } = {},
): Promise<boolean> {
  return demander({
    type: "confirmer",
    titre: options.titre ?? "Confirmer",
    message,
    libelleOk: options.libelleOk ?? "Confirmer",
    danger: options.danger ?? false,
    valeur: "",
  }).then((v) => v === true);
}

/** Information ou erreur à lire avant de continuer. */
export function informer(message: string, titre = "Information"): Promise<void> {
  return demander({ type: "informer", titre, message, libelleOk: "Compris", danger: false, valeur: "" }).then(() => undefined);
}

/** Saisie d'un texte court : résout au texte, ou à null si l'utilisateur annule. */
export function saisir(message: string, valeur = "", titre = "Modifier"): Promise<string | null> {
  return demander({ type: "saisir", titre, message, libelleOk: "Valider", danger: false, valeur }).then((v) =>
    typeof v === "string" ? v : null,
  );
}

export function DialogueHote() {
  const demande = useDialogue((s) => s.demande);
  const ref = useRef<HTMLDialogElement>(null);
  const [texte, setTexte] = useState("");
  const titreId = useId();
  const messageId = useId();

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (demande && !d.open) {
      setTexte(demande.valeur);
      d.showModal();
    } else if (!demande && d.open) d.close();
  }, [demande]);

  const fermer = (v: boolean | string | null) => {
    const d = useDialogue.getState().demande;
    useDialogue.setState({ demande: null });
    d?.resolve(v);
  };

  return (
    <dialog
      ref={ref}
      className="dlg"
      aria-labelledby={titreId}
      aria-describedby={messageId}
      onCancel={(e) => {
        e.preventDefault();
        fermer(demande?.type === "confirmer" ? false : null);
      }}
    >
      {demande ? (
        <form
          method="dialog"
          onSubmit={(e) => {
            e.preventDefault();
            fermer(demande.type === "saisir" ? texte : true);
          }}
        >
          <h2 id={titreId}>{demande.titre}</h2>
          <p id={messageId}>{demande.message}</p>
          {demande.type === "saisir" ? (
            <input aria-label={demande.titre} value={texte} onChange={(e) => setTexte(e.target.value)} autoFocus />
          ) : null}
          <div className="dlg-actions">
            {demande.type !== "informer" ? (
              <button type="button" className="dlg-btn" onClick={() => fermer(demande.type === "confirmer" ? false : null)}>
                Annuler
              </button>
            ) : null}
            <button type="submit" className={`dlg-btn ${demande.danger ? "danger" : "primaire"}`} autoFocus={demande.type !== "saisir"}>
              {demande.libelleOk}
            </button>
          </div>
        </form>
      ) : null}
    </dialog>
  );
}
