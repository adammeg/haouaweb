"use client";

import { useEffect, useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import type { VueMoteur } from "@/lib/moteur/affichage";
import { stableHash } from "@/lib/rules/facts";

/**
 * Évaluation du dossier en cours par le moteur clinique Python (phase 4), partagée entre le tiroir Hawae et la bande
 * d'alertes : une seule requête par état du brouillon (cache), envoyée après une courte pause de saisie.
 * Affichage désactivé côté serveur → « inactif » une fois pour toutes (plus aucune requête pendant la session).
 */
export type EtatMoteur =
  | { statut: "inactif" }
  | { statut: "chargement" }
  | { statut: "ok"; vue: VueMoteur; anomalies: string[]; ecarts: string[]; source: "brouillon" | "enregistre" }
  | { statut: "indisponible"; erreur: string };

let inactif = false;
const cache = new Map<string, Promise<EtatMoteur>>();
/** Mode fantôme : une demande par version enregistrée de chaque dossier (identifiant + date de sauvegarde). */
const fantomesEnvoyes = new Set<string>();
let fantomeCoupe = false;

function signalerFantome(d: PatientSnapshot) {
  const cle = `${d.id}:${d.updatedAt ?? d.lastSaved ?? ""}`;
  if (fantomeCoupe || fantomesEnvoyes.has(cle)) return;
  fantomesEnvoyes.add(cle);
  fetch("/api/moteur/evaluate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ patientId: d.id, fantome: true }) })
    .then((r) => r.json().catch(() => ({})))
    .then((j) => { if (j && j.fantome === false) fantomeCoupe = true; })
    .catch(() => fantomesEnvoyes.delete(cle));
}
const DELAI_MS = 700;

/** Brouillon envoyé : sans identité ni historiques volumineux (l'adaptateur n'en a pas besoin). */
function allege(d: PatientSnapshot): Partial<PatientSnapshot> {
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const { nom, prenom, cin, tel, hawaeIaHistory, hawaeAssistResultJson, socleLog, ordonnanceLines, ordonnanceNote, ...reste } = d;
  return reste;
}

async function evaluer(d: PatientSnapshot): Promise<EtatMoteur> {
  try {
    const r = await fetch("/api/moteur/evaluate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ patientId: d.id, brouillon: allege(d) }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.actif === false) { inactif = true; return { statut: "inactif" }; }
    if (r.status === 404 || r.status === 403) return { statut: "inactif" }; // dossier pas encore enregistré, ou secrétaire
    if (!r.ok || !j.ok) return { statut: "indisponible", erreur: j.erreur ?? String(r.status) };
    return { statut: "ok", vue: j.vue, anomalies: j.anomalies ?? [], ecarts: j.ecarts ?? [], source: j.source };
  } catch {
    return { statut: "indisponible", erreur: "injoignable" };
  }
}

export function useEvaluationMoteur(draft: PatientSnapshot | null, actif = true): EtatMoteur {
  const [etat, setEtat] = useState<EtatMoteur>({ statut: inactif ? "inactif" : "chargement" });
  const versionEnregistree = draft ? `${draft.id}:${draft.updatedAt ?? draft.lastSaved ?? ""}` : "";
  useEffect(() => {
    if (draft?.id) signalerFantome(draft);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [versionEnregistree]);
  useEffect(() => {
    if (!draft?.id || !actif || inactif) { setEtat({ statut: "inactif" }); return; }
    const cle = `${draft.id}:${stableHash(allege(draft))}`;
    let vivant = true;
    const t = setTimeout(() => {
      if (!cache.has(cle)) {
        if (cache.size > 50) cache.delete(cache.keys().next().value!);
        cache.set(cle, evaluer(draft));
      }
      cache.get(cle)!.then((e) => {
        if (e.statut === "indisponible") cache.delete(cle); // réessayer au prochain changement
        if (vivant) setEtat(e);
      });
    }, cache.has(cle) ? 0 : DELAI_MS);
    return () => { vivant = false; clearTimeout(t); };
  }, [draft, actif]);
  return etat;
}
