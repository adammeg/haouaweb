"use client";

import { useMemo } from "react";
import {
  BookMarked,
  Brain,
  ClipboardCheck,
  Gauge,
  GitBranch,
  ListChecks,
  ShieldCheck,
  TriangleExclamationPoint,
  Telescope,
} from "lucide-react";
import { LIBELLE_RISQUE, type PresentationAssist } from "@/lib/assist/presentation";
import { BadgeRisque, GLOSSAIRE, InfoBulle, JaugeRisque, LigneSource, NavSections, Section, Squelette, Vide } from "./primitives";
import { ApercuPatiente, BlocAlertes, ListeRecommandations, type EtatAnalyse } from "./vue-clinique";
import { Cite, ListeReferences, type EtatExtraits } from "./references";

const DOMAINES: Record<string, string> = {
  obstetrics: "Obstétrique",
  gynecology: "Gynécologie",
  pma: "PMA",
  cross_domain: "Transversal",
};

function Controle({ libelle, etat, detail, bulle }: { libelle: string; etat: "ok" | "non" | "absent"; detail: string; bulle?: string }) {
  return (
    <>
      <dt>
        {libelle}
        {bulle ? <> <InfoBulle texte={bulle} libelle={`À propos : ${libelle}`} /></> : null}
      </dt>
      <dd>
        <span className={`ap-statut ${etat}`} style={{ marginLeft: 0 }}>
          {etat === "ok" ? "Effectué" : etat === "non" ? "Sans objet" : "Absent"}
        </span>{" "}
        {detail}
      </dd>
    </>
  );
}

export function VueAcademique({ p, analyse, refs }: { p: PresentationAssist; analyse: EtatAnalyse; refs: EtatExtraits }) {
  const numeros = useMemo(() => new Map(p.citationIds.map((id, i) => [id, i + 1])), [p.citationIds]);
  const m = p.ia?.meta;
  const nbCoherence = p.contradictions.length + p.evaluationsIncompletes.length + p.donneesManquantes.length;

  return (
    <div className="ap-view ap-acad">
      <NavSections
        label="Sections du mode Académique"
        items={[
          { id: "ap-a-global", titre: "Évaluation globale" },
          { id: "ap-a-raisonnement", titre: "Raisonnement", compte: p.ia?.hypotheses.length ?? 0 },
          { id: "ap-a-risque", titre: "Risque détaillé", compte: p.scores.length },
          { id: "ap-a-recos", titre: "Recommandations", compte: p.recommandations.length },
          { id: "ap-a-coherence", titre: "Cohérence", compte: nbCoherence },
          { id: "ap-a-tracabilite", titre: "Traçabilité" },
          { id: "ap-a-refs", titre: "Références", compte: p.citationIds.length },
        ]}
      />
      <div className="ap-acad-corps">
        <BlocAlertes p={p} />

        <Section id="ap-a-global" titre="Évaluation globale" icone={Telescope}>
          <ApercuPatiente p={p} />
          {p.risque ? (
            <div className="ap-bilan">
              <div>
                <div className="ap-bilan-resume">{p.risque.resume}</div>
                <div className="ap-chiffres">
                  <span><b>{p.risque.nbScores}</b> score(s)</span>
                  {p.risque.exploitables != null ? <span><b>{p.risque.exploitables}</b> évaluation(s) exploitable(s)</span> : null}
                  {p.risque.incompletes != null ? <span><b>{p.risque.incompletes}</b> incomplète(s) ou en échec</span> : null}
                </div>
                {p.risque.domaines.length ? (
                  <div className="ap-chiffres">
                    {p.risque.domaines.map((d) => (
                      <span key={d.domaine}>
                        {DOMAINES[d.domaine] ?? d.domaine} : <BadgeRisque niveau={d.niveau} />
                      </span>
                    ))}
                  </div>
                ) : null}
              </div>
              <JaugeRisque niveau={p.risque.niveau} />
            </div>
          ) : (
            <Squelette />
          )}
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
          ) : null}
        </Section>

        <Section id="ap-a-raisonnement" titre="Raisonnement diagnostique" icone={Brain} bulle={GLOSSAIRE.confiance}>
          {analyse.chargement ? <Squelette /> : null}
          {p.ia ? (
            p.ia.hypotheses.length ? (
              p.ia.hypotheses.map((h, i) => (
                <article key={`${h.libelle}-${i}`} className="ap-hyp">
                  <div className="ap-hyp-tete">
                    <strong>{h.libelle}</strong>
                    <span className="ap-confiance" title="Confiance déclarée par le modèle">
                      Confiance déclarée : {h.confianceLibelle}
                    </span>
                  </div>
                  <div className="ap-hyp-cols">
                    <div>
                      <h4>Éléments en faveur</h4>
                      {h.pour.length ? <ul>{h.pour.map((x, j) => <li key={j}>{x}</li>)}</ul> : <Vide>Aucun élément cité.</Vide>}
                    </div>
                    <div>
                      <h4>Éléments limitants</h4>
                      {h.contre.length ? <ul>{h.contre.map((x, j) => <li key={j}>{x}</li>)}</ul> : <Vide>Aucun élément cité.</Vide>}
                    </div>
                  </div>
                  <p className="ap-note">
                    {h.citations.length ? (
                      <>Extraits cités : {h.citations.map((c) => <Cite key={c} id={c} numeros={numeros} />)}</>
                    ) : (
                      "Aucun extrait cité pour cette hypothèse."
                    )}
                  </p>
                </article>
              ))
            ) : (
              <Vide>Le modèle n&apos;a proposé aucune hypothèse structurée.</Vide>
            )
          ) : !analyse.chargement ? (
            <Vide>Le raisonnement diagnostique vient de l&apos;analyse IA : lancez-la pour l&apos;afficher. Les scores ci-dessous restent disponibles.</Vide>
          ) : null}
        </Section>

        <Section id="ap-a-risque" titre="Évaluation avancée du risque" icone={Gauge} meta={p.risque ? LIBELLE_RISQUE[p.risque.niveau] : undefined}>
          {p.scores.length ? (
            p.scores.map((s) => (
              <article key={s.id} className="ap-score">
                <div className="ap-score-tete">
                  <strong>{s.nom}</strong>
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
                    <span className="ap-score-valeur">{s.valeur}</span>
                    <BadgeRisque niveau={s.risque} />
                  </span>
                </div>
                <JaugeRisque niveau={s.risque} compacte />
                <p>{s.interpretation}</p>
                <dl className="ap-kv">
                  <dt>Domaine</dt>
                  <dd>{DOMAINES[s.domaine] ?? s.domaine}</dd>
                  <dt>Confiance du calcul</dt>
                  <dd>{s.confiance}</dd>
                  {s.seuils.length ? (
                    <>
                      <dt>Seuils utilisés</dt>
                      <dd>{s.seuils.map((x) => `${x.id} : ${x.valeur} ${x.unite}`.trim()).join(" ; ")}</dd>
                    </>
                  ) : null}
                  {s.manquants.length ? (
                    <>
                      <dt>Entrées manquantes</dt>
                      <dd>{s.manquants.join(", ")}</dd>
                    </>
                  ) : null}
                </dl>
                <LigneSource source={s.source} />
                {s.avertissement ? (
                  <p className="ap-avert">
                    <TriangleExclamationPoint aria-hidden />
                    {s.avertissement}
                  </p>
                ) : null}
              </article>
            ))
          ) : (
            <Vide>Aucun score applicable à ce dossier.</Vide>
          )}
        </Section>

        <Section id="ap-a-recos" titre="Recommandations fondées sur les preuves" icone={ListChecks} bulle={GLOSSAIRE.preuve} meta={p.recommandations.length}>
          <ListeRecommandations recos={p.recommandations} avecSource="complet" idRecherche="ap-a-recherche" />
        </Section>

        <Section id="ap-a-coherence" titre="Cohérence et validation des données" icone={ClipboardCheck} meta={nbCoherence}>
          {p.ia?.perimee ? (
            <p className="ap-avert">
              <TriangleExclamationPoint aria-hidden />
              {GLOSSAIRE.perimee}
            </p>
          ) : null}
          <dl className="ap-kv">
            <Controle
              libelle="Citations du modèle"
              etat={p.tracabilite.citationsControlees ? "ok" : "non"}
              detail={p.tracabilite.citationsControlees ? "contrôlées contre les extraits fournis par le RAG" : "aucune analyse IA affichée"}
              bulle={GLOSSAIRE.citations}
            />
            <Controle
              libelle="Révision du dossier"
              etat={m?.revision ? "ok" : "non"}
              detail={m?.revision ? `réponse conforme à la révision ${m.revision}` : "aucune analyse IA affichée"}
              bulle={GLOSSAIRE.revision}
            />
            <Controle
              libelle="Sources des scores"
              etat="ok"
              detail={`${p.scores.filter((s) => s.source.etat === "verifiee").length} sur ${p.scores.length} rattachés à une source vérifiée`}
            />
            <Controle
              libelle="Contradictions"
              etat="ok"
              detail={p.contradictions.length ? `${p.contradictions.length} détectée(s)` : "aucune détectée"}
              bulle={GLOSSAIRE.contradiction}
            />
            <Controle libelle="Validateur indépendant" etat="absent" detail="aucun second contrôle par un système tiers" bulle={GLOSSAIRE.validateur} />
          </dl>
          {p.contradictions.length ? (
            <ul className="ap-liste">
              {p.contradictions.map((c) => (
                <li key={c.rule_id}>
                  <strong>{c.rule_id}</strong> : {c.message} <span className="ap-note">{c.suggestion}</span>
                </li>
              ))}
            </ul>
          ) : null}
          {p.evaluationsIncompletes.length ? (
            <ul className="ap-liste">
              {p.evaluationsIncompletes.map((e) => (
                <li key={e.score}>
                  {e.score} : {e.statut.toLowerCase()}
                  {e.manquants.length ? ` (${e.manquants.join(", ")})` : ""}
                </li>
              ))}
            </ul>
          ) : null}
          {p.donneesManquantes.length ? (
            <>
              <strong style={{ fontSize: 13 }}>Données à compléter</strong>
              <ul className="ap-liste">
                {p.donneesManquantes.map((d, i) => (
                  <li key={i}>
                    {d.texte}
                    <span className="ap-origine">{d.origine === "ia" ? "Modèle IA" : "Moteur de scores"}</span>
                    {d.pour.length ? <span className="ap-note"> pour {d.pour.join(", ")}</span> : null}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </Section>

        <Section id="ap-a-tracabilite" titre="Traçabilité de la décision" icone={GitBranch}>
          <dl className="ap-kv">
            <dt>Moteur de scores</dt>
            <dd>{p.tracabilite.moteur}</dd>
            <dt>Référentiel des seuils</dt>
            <dd>{p.tracabilite.referentiel}</dd>
            {m ? (
              <>
                <dt>Modèle</dt>
                <dd>{[m.provider, m.model].filter(Boolean).join(" / ") || "non communiqué"}</dd>
                <dt>Version du prompt</dt>
                <dd>{m.promptVersion ?? "non communiquée"}</dd>
                <dt>Révision analysée</dt>
                <dd>{m.revision ?? "non communiquée"}</dd>
                <dt>Générée le</dt>
                <dd>{m.at ? new Date(m.at).toLocaleString("fr-FR") : "dans cette session"}</dd>
                <dt>Extraits fournis</dt>
                <dd>{m.evidenceIds ? `${m.evidenceIds.length} extrait(s) du RAG` : "non communiqué"}</dd>
              </>
            ) : (
              <>
                <dt>Analyse IA</dt>
                <dd>non lancée pour cette version du dossier</dd>
              </>
            )}
          </dl>
          {p.ia?.limites.length ? (
            <>
              <strong style={{ fontSize: 13 }}>Limites déclarées par le modèle</strong>
              <ul className="ap-liste">
                {p.ia.limites.map((x, i) => (
                  <li key={i}>{x}</li>
                ))}
              </ul>
            </>
          ) : null}
          <p className="ap-note">
            <ShieldCheck className="ds-ico" aria-hidden /> {p.tracabilite.avertissement}
          </p>
        </Section>

        <Section id="ap-a-refs" titre="Références" icone={BookMarked} meta={p.citationIds.length}>
          <ListeReferences ids={p.citationIds} etat={refs} />
        </Section>
      </div>
    </div>
  );
}
