"use client";

import { useEffect, useMemo, useState } from "react";
import { ExternalLink, TriangleExclamationPoint } from "lucide-react";
import type { ExtraitCite } from "@/lib/rag/extraits";
import { GLOSSAIRE, InfoBulle, Squelette, Vide } from "./primitives";

/** Fiches déjà chargées pendant la session (les extraits du RAG ne changent pas d'une analyse à l'autre). */
const CACHE = new Map<string, ExtraitCite>();

export type EtatExtraits = { extraits: Map<string, ExtraitCite>; chargement: boolean; erreur: string | null };

/** Charge, en lecture seule, les fiches des extraits cités. Aucune donnée patiente n'est envoyée : seulement des identifiants. */
export function useExtraits(ids: string[], actif = true): EtatExtraits {
  const cle = ids.join(",");
  const [version, setVersion] = useState(0);
  const [chargement, setChargement] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);

  useEffect(() => {
    if (!actif) return;
    const manquants = cle ? cle.split(",").filter((id) => !CACHE.has(id)) : [];
    if (!manquants.length) return;
    const ac = new AbortController();
    setChargement(true);
    setErreur(null);
    fetch(`/api/rag/extraits?ids=${encodeURIComponent(manquants.join(","))}`, { signal: ac.signal })
      .then(async (res) => {
        if (!res.ok) throw new Error(res.status === 401 ? "Session expirée. Reconnectez-vous." : "Références indisponibles pour le moment.");
        const data = (await res.json()) as { extraits?: ExtraitCite[] };
        for (const e of data.extraits ?? []) CACHE.set(e.id, e);
        setVersion((v) => v + 1);
      })
      .catch((e: unknown) => {
        if (!ac.signal.aborted) setErreur(e instanceof Error ? e.message : "Références indisponibles.");
      })
      .finally(() => {
        if (!ac.signal.aborted) setChargement(false);
      });
    return () => ac.abort();
  }, [cle, actif]);

  const extraits = useMemo(() => {
    void version;
    return new Map(cle ? cle.split(",").flatMap((id) => (CACHE.has(id) ? [[id, CACHE.get(id)!] as const] : [])) : []);
  }, [cle, version]);
  return { extraits, chargement, erreur };
}

/** Lien numéroté vers une référence de la liste (mode Académique). */
export function Cite({ id, numeros }: { id: string; numeros: Map<string, number> }) {
  const n = numeros.get(id);
  if (!n) return null;
  return (
    <a className="ap-cite" href={`#ref-${n}`} aria-label={`Référence ${n}`}>
      {n}
    </a>
  );
}

const NATURE: Record<ExtraitCite["nature"], string> = {
  recommandation_publiee: "Recommandation publiée",
  extrait_verifie: "Extrait vérifié",
  synthese: "Fiche de synthèse",
  orientation: "Fiche d'orientation",
  introuvable: "Introuvable",
};

export function ListeReferences({ ids, etat }: { ids: string[]; etat: EtatExtraits }) {
  if (!ids.length) return <Vide>Aucun extrait du RAG n&apos;a été cité ni fourni pour cette analyse.</Vide>;
  return (
    <>
      {etat.erreur ? (
        <p className="ap-erreur" role="alert">
          <TriangleExclamationPoint aria-hidden />
          {etat.erreur} Les identifiants restent affichés ci-dessous.
        </p>
      ) : null}
      {etat.chargement && !etat.extraits.size ? <Squelette /> : null}
      <ol className="ap-refs">
        {ids.map((id, i) => {
          const e = etat.extraits.get(id);
          return (
            <li key={id} id={`ref-${i + 1}`} className="ap-ref">
              <span className="ap-ref-num">{i + 1}</span>
              <div>
                <div className="ap-ref-titre">
                  {e?.document ?? id}
                  {e ? (
                    e.verifie ? (
                      <span className="ap-statut ok">{NATURE[e.nature]}</span>
                    ) : e.nature === "introuvable" ? (
                      <span className="ap-statut absent">Référence introuvable dans la base</span>
                    ) : (
                      <span className="ap-statut non">{NATURE[e.nature]} non vérifiée</span>
                    )
                  ) : null}
                  {e ? <InfoBulle texte={e.verifie ? GLOSSAIRE.verifie : GLOSSAIRE.synthese} libelle="Statut de la référence" /> : null}
                </div>
                <div className="ap-ref-meta">
                  {[
                    e?.societe,
                    e?.version ? `version ${e.version}` : null,
                    e?.date,
                    e?.numero ? `recommandation ${e.numero}` : null,
                    e?.page ? `p. ${e.page}` : null,
                    e?.grade ? `force : ${e.grade}` : null,
                    e?.niveauPreuve ? `niveau de preuve : ${e.niveauPreuve}` : null,
                  ]
                    .filter(Boolean)
                    .join(" · ") || `Identifiant : ${id}`}
                  {e?.verifie && !e.grade && !e.niveauPreuve ? " · force et niveau de preuve non précisés par la source" : ""}
                  {e?.url ? (
                    <>
                      {" "}
                      <a href={e.url} target="_blank" rel="noopener noreferrer">
                        Document <ExternalLink className="ds-ico" aria-hidden />
                      </a>
                    </>
                  ) : null}
                </div>
                {e?.texte ? (
                  <details>
                    <summary>Texte de l&apos;extrait</summary>
                    <p>{e.texte}</p>
                  </details>
                ) : null}
              </div>
            </li>
          );
        })}
      </ol>
    </>
  );
}
