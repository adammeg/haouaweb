"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { aideRaccourcis, cibleDeSaisie, EVENEMENT_DOSSIER, interpreterTouche } from "@/lib/raccourcis";

/**
 * Raccourcis clavier globaux et aide « ? » (phase 4, incrément 6). Les commandes propres au dossier sont transmises par
 * un événement que la vue du dossier écoute.
 */
export function RaccourcisClavier({ secretaire, dossierOuvert, onSauvegarder }: { secretaire: boolean; dossierOuvert: boolean; onSauvegarder: () => void }) {
  const router = useRouter();
  const [aide, setAide] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const attenteG = useRef<{ actif: boolean; t?: ReturnType<typeof setTimeout> }>({ actif: false });
  const ctx = useRef({ secretaire, dossierOuvert, onSauvegarder });
  ctx.current = { secretaire, dossierOuvert, onSauvegarder };

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.defaultPrevented || e.repeat) return;
      const modaleOuverte = !!document.querySelector('dialog[open], [role="dialog"][aria-modal="true"]');
      const r = interpreterTouche(
        { key: e.key, ctrl: e.ctrlKey, meta: e.metaKey, alt: e.altKey, enSaisie: cibleDeSaisie(document.activeElement), modaleOuverte },
        ctx.current,
        attenteG.current.actif,
      );
      clearTimeout(attenteG.current.t);
      attenteG.current.actif = r.attenteG;
      // La séquence « g puis lettre » expire après 1,5 s.
      if (r.attenteG) attenteG.current.t = setTimeout(() => (attenteG.current.actif = false), 1500);
      const a = r.action;
      if (!a) return;
      e.preventDefault();
      if (a.type === "aller") router.push(a.href);
      else if (a.type === "aide") setAide(true);
      else if (a.type === "sauvegarder") ctx.current.onSauvegarder();
      else window.dispatchEvent(new CustomEvent(EVENEMENT_DOSSIER, { detail: a.commande }));
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [router]);

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (aide && !d.open) d.showModal();
    else if (!aide && d.open) d.close();
  }, [aide]);

  return (
    <dialog
      ref={dialog}
      className="cmd raccourcis-aide"
      aria-labelledby="raccourcis-titre"
      onClose={() => setAide(false)}
      onClick={(e) => {
        if (e.target === dialog.current) setAide(false);
      }}
    >
      <div className="cmd-box">
        <h2 id="raccourcis-titre">Raccourcis clavier</h2>
        <p className="raccourcis-note">Les touches seules n&apos;agissent pas pendant la saisie dans un champ.</p>
        {aideRaccourcis(secretaire).map((g) => (
          <section key={g.titre}>
            <h3>{g.titre}</h3>
            <dl>
              {g.lignes.map((l) => (
                <div key={l.touches}>
                  <dt>
                    <kbd>{l.touches}</kbd>
                  </dt>
                  <dd>{l.description}</dd>
                </div>
              ))}
            </dl>
          </section>
        ))}
        <button type="button" className="pb-btn" onClick={() => setAide(false)}>
          Fermer
        </button>
      </div>
    </dialog>
  );
}
