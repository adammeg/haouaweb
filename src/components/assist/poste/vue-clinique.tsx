"use client";

import { useMemo, useState, type ReactNode } from "react";
import {
  ClipboardCheck,
  Gauge,
  GraduationCap,
  ListChecks,
  OctagonExclamationPoint,
  Search,
  Stethoscope,
  TriangleExclamationPoint,
  UserRound,
} from "lucide-react";
import { filtrerRecommandations, LIBELLE_RISQUE, type PresentationAssist, type Recommandation } from "@/lib/assist/presentation";
import { BadgeRisque, BoutonCopier, GLOSSAIRE, InfoBulle, JaugeRisque, LigneSource, NavSections, Section, Squelette, Vide } from "./primitives";

export type EtatAnalyse = { chargement: boolean; erreur: string | null };

export function BlocAlertes({ p }: { p: PresentationAssist }) {
  if (!p.alertes.length) return null;
  return (
    <section id="ap-alertes" aria-label="Alertes médicales" className="grid gap-2" style={{ scrollMarginTop: 90 }}>
      {p.alertes.map((a) => (
        <div key={a.id} className={`ap-alerte r${a.rang}`} role={a.rang >= 3 ? "alert" : undefined}>
          {a.rang >= 3 ? <OctagonExclamationPoint aria-hidden /> : <TriangleExclamationPoint aria-hidden />}
          <div>
            <strong>{a.titre}</strong>
            <span className="ap-origine">{a.origine === "moteur" ? "Score" : "Modèle IA"}</span>
            <span className="ap-origine">{a.niveauLibelle}</span>
            <p>{a.detail}</p>
            {a.origine === "moteur" ? <LigneSource source={a.source} /> : null}
          </div>
        </div>
      ))}
    </section>
  );
}

export function ApercuPatiente({ p }: { p: PresentationAssist }) {
  const a = p.apercu;
  if (!a) return <Vide>Aucun dossier ouvert.</Vide>;
  const items: [string, string | null][] = [
    ["Âge", a.age != null ? `${a.age} ans` : "non renseigné"],
    ["Grossesse", a.enceinte ? (a.semaines != null ? `${Math.floor(a.semaines)} SA` : "en cours") : null],
    ["Gestité / parité", a.gestite != null || a.parite != null ? `G${a.gestite ?? "?"} P${a.parite ?? "?"}` : null],
    ["Césariennes", a.cesariennes ? String(a.cesariennes) : null],
    ["IMC", a.imc != null ? String(Math.round(a.imc * 10) / 10).replace(".", ",") : "non renseigné"],
  ];
  return (
    <div className="ap-apercu">
      {items.filter(([, v]) => v != null).map(([k, v]) => (
        <span key={k}>
          {k} : <b>{v}</b>
        </span>
      ))}
      {a.contextes.map((c) => (
        <span key={c}>
          <b>{c}</b>
        </span>
      ))}
    </div>
  );
}

export function ListeRecommandations({
  recos,
  avecSource,
  idRecherche,
  renduExtra,
}: {
  recos: Recommandation[];
  avecSource: "court" | "complet";
  idRecherche: string;
  renduExtra?: (r: Recommandation) => ReactNode;
}) {
  const [q, setQ] = useState("");
  const vues = useMemo(() => filtrerRecommandations(recos, q), [recos, q]);
  if (!recos.length) return <Vide>Aucune recommandation produite par les scores ni par l&apos;analyse.</Vide>;
  return (
    <>
      {recos.length > 3 ? (
        <div className="ap-recherche">
          <Search aria-hidden />
          <label htmlFor={idRecherche} className="sr-only">
            Rechercher dans les recommandations
          </label>
          <input id={idRecherche} type="search" placeholder="Rechercher dans les recommandations" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
      ) : null}
      {q && !vues.length ? <Vide>Aucune recommandation ne contient « {q} ».</Vide> : null}
      <ul className="ap-recos">
        {vues.map((r) => (
          <li key={r.id} className="ap-reco">
            <span className="ap-reco-texte">{r.texte}</span>
            <span className="ap-reco-ctx">
              {r.origine === "score" ? `Score ${r.contexte}` : `Analyse IA, ${r.contexte.toLowerCase()}`}
              {avecSource === "court" && r.source?.etat !== "verifiee" ? (r.source ? " · source non vérifiée" : " · non rattachée à un extrait") : ""}
            </span>
            <BoutonCopier texte={r.texte} libelle="Copier la recommandation" />
            {avecSource === "complet" ? (
              <div style={{ gridColumn: "1 / -1" }}>
                <LigneSource source={r.source} />
                {renduExtra?.(r)}
              </div>
            ) : null}
          </li>
        ))}
      </ul>
    </>
  );
}

export function VueClinique({
  p,
  analyse,
  onRaisonnement,
}: {
  p: PresentationAssist;
  analyse: EtatAnalyse;
  onRaisonnement: () => void;
}) {
  const r = p.risque;
  const complements = p.contradictions.length + p.donneesManquantes.length + p.evaluationsIncompletes.length;
  return (
    <div className="ap-view">
      <NavSections
        label="Sections du mode Clinique"
        items={[
          ...(p.alertes.length ? [{ id: "ap-alertes", titre: "Alertes", compte: p.alertes.length }] : []),
          { id: "ap-c-patiente", titre: "Patiente" },
          { id: "ap-c-synthese", titre: "Synthèse" },
          { id: "ap-c-risque", titre: "Risque" },
          { id: "ap-c-recos", titre: "Recommandations", compte: p.recommandations.length },
          { id: "ap-c-complements", titre: "Compléments", compte: complements },
        ]}
      />

      <BlocAlertes p={p} />

      <Section id="ap-c-patiente" titre="Patiente" icone={UserRound}>
        <ApercuPatiente p={p} />
      </Section>

      <Section id="ap-c-synthese" titre="Synthèse clinique" icone={Stethoscope}>
        {analyse.chargement ? <Squelette /> : null}
        {p.ia?.perimee ? (
          <p className="ap-avert">
            <TriangleExclamationPoint aria-hidden />
            {GLOSSAIRE.perimee}
          </p>
        ) : null}
        {p.ia?.synthese.length ? (
          <ul className="ap-liste">
            {p.ia.synthese.map((x, i) => (
              <li key={i}>{x}</li>
            ))}
          </ul>
        ) : !analyse.chargement ? (
          <>
            <p className="ap-bilan-resume" style={{ fontSize: 14 }}>{r?.resume ?? "Aucun score calculé."}</p>
            <p className="ap-note">Synthèse issue des scores locaux. Lancez l&apos;analyse IA pour une synthèse rédigée du dossier.</p>
          </>
        ) : null}
      </Section>

      <Section
        id="ap-c-risque"
        titre="Évaluation du risque"
        icone={Gauge}
        bulle={GLOSSAIRE.risque}
        meta={r ? LIBELLE_RISQUE[r.niveau] : undefined}
      >
        {r ? (
          <>
            <div className="ap-bilan">
              <div>
                <div className="ap-bilan-resume">{r.resume}</div>
                <div className="ap-chiffres">
                  <span><b>{r.nbScores}</b> score(s)</span>
                  <span><b>{r.nbAlertes}</b> alerte(s)</span>
                  <span><b>{r.nbQuestions}</b> donnée(s) à compléter</span>
                </div>
              </div>
              <JaugeRisque niveau={r.niveau} />
            </div>
            {p.scores.length ? (
              <ul className="ap-recos">
                {p.scores.map((s) => (
                  <li key={s.id} className="ap-reco" style={{ alignItems: "center" }}>
                    <span className="ap-reco-texte">
                      <strong>{s.nom}</strong> <span className="ap-score-valeur">{s.valeur.slice(0, 40)}</span>
                    </span>
                    <span className="ap-reco-ctx">{s.interpretation.split("\n")[0]}</span>
                    <span style={{ gridRow: "1 / span 2", gridColumn: 2 }}>
                      <BadgeRisque niveau={s.risque} />
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <Vide>Aucun score applicable : complétez le dossier (âge, terme, antécédents…).</Vide>
            )}
          </>
        ) : (
          <Squelette />
        )}
      </Section>

      <Section id="ap-c-recos" titre="Recommandations cliniques" icone={ListChecks} meta={p.recommandations.length}>
        <ListeRecommandations recos={p.recommandations} avecSource="court" idRecherche="ap-c-recherche" />
      </Section>

      <Section id="ap-c-complements" titre="Informations complémentaires" icone={ClipboardCheck} ouverte={false} discret meta={complements}>
        {p.contradictions.length ? (
          <div>
            <strong style={{ fontSize: 13 }}>
              Contradictions <InfoBulle texte={GLOSSAIRE.contradiction} libelle="À propos des contradictions" />
            </strong>
            <ul className="ap-liste">
              {p.contradictions.map((c) => (
                <li key={c.rule_id}>
                  {c.message} <span className="ap-note">{c.suggestion}</span>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {p.donneesManquantes.length ? (
          <div>
            <strong style={{ fontSize: 13 }}>Données à compléter</strong>
            <ul className="ap-liste">
              {p.donneesManquantes.map((d, i) => (
                <li key={i}>
                  {d.texte}
                  {d.origine === "ia" ? <span className="ap-origine">Modèle IA</span> : null}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {p.evaluationsIncompletes.length ? (
          <div>
            <strong style={{ fontSize: 13 }}>Évaluations incomplètes</strong>
            <ul className="ap-liste">
              {p.evaluationsIncompletes.map((e) => (
                <li key={e.score}>
                  {e.score} : {e.statut.toLowerCase()}
                  {e.manquants.length ? ` (${e.manquants.join(", ")})` : ""}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {!complements ? <Vide>Aucune contradiction ni donnée manquante signalée.</Vide> : null}
      </Section>

      <div>
        <button type="button" className="ap-btn" onClick={onRaisonnement}>
          <GraduationCap aria-hidden /> Voir le raisonnement scientifique
        </button>
      </div>
    </div>
  );
}
