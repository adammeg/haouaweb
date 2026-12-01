"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { MOTIFS_GYN, choisirMotif, cloreMotif, motifCourant, motifGyn } from "@/lib/workflow/gyn-episodes";
import { IconeEmoji } from "@/components/ui/icone-emoji";

/** Motif en un tap et épisodes par motif (gynécologie, phase 2 incrément 1). */
export function GynMotifEpisodes({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const courant = motifCourant(draft);
  const [resolution, setResolution] = useState<Record<string, string>>({});
  const episodes = [...(draft.g_episodes ?? [])].sort((a, b) => (a.ouvertLe < b.ouvertLe ? 1 : -1));
  const m = motifGyn(courant);

  return (
    <div className="gyn-motifs">
      <div className="gyn-motif-chips" role="group" aria-label="Motif de la consultation">
        {MOTIFS_GYN.map((x) => (
          <button key={x.code} type="button" className="pb-btn" aria-pressed={courant === x.code}
            onClick={() => patchDraft(choisirMotif(draft, x.code))}>
            <IconeEmoji e={x.icone} /> {x.libelle}
          </button>
        ))}
      </div>
      {m?.versPma ? (
        <p className="ana-hint">
          Infertilité : le suivi se fait dans l&apos;épisode PMA du couple.{" "}
          <button type="button" className="hawae-btn-link" onClick={() => patchDraft({ specialite: "inf" })}>Passer en Infertilité / AMP</button>
        </p>
      ) : null}
      {!draft.g_motif_code && courant ? (
        <p className="ana-hint">Motif déduit du texte « {draft.motif} » : choisissez-le ci-dessus pour le confirmer.</p>
      ) : null}
      {episodes.length ? (
        <div className="bio-attendue">
          <h4>Épisodes par motif</h4>
          <ul>
            {episodes.map((e) => (
              <li key={`${e.motif}-${e.ouvertLe}`}>
                <span className="bio-libelle">
                  <IconeEmoji e={motifGyn(e.motif)?.icone} /> {motifGyn(e.motif)?.libelle ?? e.motif}
                </span>
                <span className="bio-meta">
                  ouvert le {e.ouvertLe}
                  {e.closLe ? ` · clos le ${e.closLe}${e.resolution ? ` : ${e.resolution}` : ""}` : " · en cours"}
                </span>
                {!e.closLe ? (
                  <span className="gyn-clore">
                    <input className="hawae-input" placeholder="Résolution (facultatif)" value={resolution[e.motif] ?? ""}
                      onChange={(ev) => setResolution({ ...resolution, [e.motif]: ev.target.value })} />
                    <button type="button" className="pb-btn" onClick={() => { const p = cloreMotif(draft, e.motif, resolution[e.motif] || undefined); if (p) patchDraft(p); }}>
                      Clore l&apos;épisode
                    </button>
                  </span>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}
