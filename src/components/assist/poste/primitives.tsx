"use client";

import { useEffect, useId, useRef, useState, type ReactNode } from "react";
import {
  Check,
  ChevronRight,
  CircleCheck,
  CircleDashed,
  CircleHelp,
  Copy,
  OctagonExclamationPoint,
  ShieldAlert,
  ShieldCheck,
  ShieldQuestion,
  TriangleExclamationPoint,
  type LucideIcon,
} from "lucide-react";
import type { RiskLevel } from "@/lib/assist/types";
import { LIBELLE_RISQUE, libelleSource, type SourceScore } from "@/lib/assist/presentation";

/* ── Glossaire des infobulles : notions de méthode, pas de contenu clinique. ── */
export const GLOSSAIRE = {
  risque: "Niveau le plus élevé parmi les scores calculés localement à partir du dossier. Il ne tient pas compte de l'analyse IA.",
  preuve: "Niveau de preuve et force de recommandation tels que publiés par la société savante. Absents de la source : non affichés, jamais estimés.",
  confiance: "Degré de confiance déclaré par le modèle d'IA pour cette hypothèse. Ce n'est ni une probabilité ni un résultat validé.",
  verifie: "Extrait d'une recommandation publiée, intégré à la base clinique vérifiée (texte cité tel que publié).",
  synthese: "Fiche de synthèse interne à Hawae : utile pour s'orienter, mais non vérifiée contre la publication d'origine.",
  revision: "Version du dossier envoyée au serveur. Une réponse qui ne correspond pas à la version demandée est refusée.",
  contradiction: "Incohérence détectée par des règles fixes entre des données du dossier ou entre des scores.",
  validateur: "Second contrôle de l'analyse par un autre système indépendant. Hawae n'en dispose pas : rien n'est donc présenté comme validé par un tiers.",
  citations: "Chaque référence citée par le modèle est contrôlée : elle doit correspondre à un extrait réellement fourni par le RAG, sinon l'analyse est refusée.",
  perimee: "Le dossier a été modifié après la génération de cette analyse : relancez-la pour qu'elle reflète les données actuelles.",
} as const;

export function InfoBulle({ texte, libelle = "Explication" }: { texte: string; libelle?: string }) {
  const id = useId();
  return (
    <span className="ap-bulle">
      <button
        type="button"
        aria-label={libelle}
        aria-describedby={id}
        onClick={(e) => {
          // Dans l'en-tête d'une section repliable : l'infobulle ne replie pas la section.
          e.preventDefault();
          e.stopPropagation();
        }}
      >
        <CircleHelp aria-hidden />
      </button>
      <span role="tooltip" id={id}>{texte}</span>
    </span>
  );
}

/* ── Section repliable, ancrée pour la navigation rapide ── */
export function Section({
  id,
  titre,
  icone: Icone,
  meta,
  ouverte = true,
  discret = false,
  bulle,
  children,
}: {
  id: string;
  titre: string;
  icone?: LucideIcon;
  meta?: ReactNode;
  ouverte?: boolean;
  discret?: boolean;
  bulle?: string;
  children: ReactNode;
}) {
  return (
    <details id={id} className={`ap-sec${discret ? " discret" : ""}`} open={ouverte}>
      <summary>
        {Icone ? <Icone className="ap-sec-ico" aria-hidden /> : null}
        <h3>{titre}</h3>
        {bulle ? <InfoBulle texte={bulle} libelle={`À propos : ${titre}`} /> : null}
        {meta != null ? <span className="ap-sec-meta">{meta}</span> : null}
        <ChevronRight className="ap-chevron" aria-hidden />
      </summary>
      <div className="ap-sec-body">{children}</div>
    </details>
  );
}

/** Ouvre une section repliée avant d'y aller (lien de navigation rapide). */
export function allerA(id: string) {
  const el = document.getElementById(id);
  if (!el) return;
  if (el instanceof HTMLDetailsElement) el.open = true;
  el.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
}

export function NavSections({ items, label }: { items: { id: string; titre: string; compte?: number }[]; label: string }) {
  return (
    <nav className="ap-nav" aria-label={label}>
      {items.map((x) => (
        <a
          key={x.id}
          href={`#${x.id}`}
          onClick={(e) => {
            e.preventDefault();
            allerA(x.id);
          }}
        >
          {x.titre}
          {x.compte != null ? <span className="compte">{x.compte}</span> : null}
        </a>
      ))}
    </nav>
  );
}

/* ── Risque ── */
const ICONE_RISQUE: Record<RiskLevel, LucideIcon> = {
  low: CircleCheck,
  intermediate: TriangleExclamationPoint,
  high: OctagonExclamationPoint,
  critical: OctagonExclamationPoint,
  unknown: CircleDashed,
};
const RANG: Record<RiskLevel, number> = { unknown: 0, low: 1, intermediate: 2, high: 3, critical: 4 };

export function BadgeRisque({ niveau }: { niveau: RiskLevel }) {
  const I = ICONE_RISQUE[niveau] ?? CircleDashed;
  return (
    <span className={`ap-risque ${niveau}`}>
      <I aria-hidden /> {LIBELLE_RISQUE[niveau] ?? niveau}
    </span>
  );
}

/** Jauge en quatre bandes (faible → critique) ; un niveau non déterminé n'allume aucune bande. */
export function JaugeRisque({ niveau, compacte = false }: { niveau: RiskLevel; compacte?: boolean }) {
  const r = RANG[niveau] ?? 0;
  return (
    <div
      className={`ap-jauge${compacte ? " compacte" : ""}`}
      role="img"
      aria-label={`Niveau de risque : ${LIBELLE_RISQUE[niveau] ?? niveau}`}
    >
      <div className="ap-jauge-bandes" aria-hidden>
        {[1, 2, 3, 4].map((i) => (
          <span key={i} className={i <= r ? `on r${r}` : ""} style={{ animationDelay: `${(i - 1) * 70}ms` }} />
        ))}
      </div>
      {!compacte ? (
        <div className="ap-jauge-legende" aria-hidden>
          <span>Faible</span>
          <span>Intermédiaire</span>
          <span>Élevé</span>
          <span>Critique</span>
        </div>
      ) : null}
    </div>
  );
}

/* ── Source d'un score ou d'une recommandation ── */
export function LigneSource({ source }: { source?: SourceScore }) {
  if (!source) {
    return (
      <p className="ap-source modele">
        <ShieldQuestion aria-hidden />
        Proposition du modèle, non rattachée à un extrait
      </p>
    );
  }
  const I = source.etat === "verifiee" ? ShieldCheck : source.etat === "ecart" ? ShieldAlert : ShieldQuestion;
  return (
    <p className={`ap-source ${source.etat}`}>
      <I aria-hidden />
      {source.etat === "verifiee" ? "Source : " : ""}
      {libelleSource(source)}
      {source.etat !== "ecart" && source.note ? <span className="ap-note"> {source.note}</span> : null}
      {source.url ? (
        <>
          {" "}
          <a href={source.url} target="_blank" rel="noopener noreferrer">
            Publication citée
          </a>
        </>
      ) : null}
    </p>
  );
}

/* ── Copie dans le presse-papiers ── */
export function BoutonCopier({ texte, libelle }: { texte: string; libelle: string }) {
  const [ok, setOk] = useState(false);
  const t = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => { if (t.current) clearTimeout(t.current); }, []);
  return (
    <button
      type="button"
      className="ap-copier"
      data-ok={ok}
      aria-label={ok ? "Copié" : libelle}
      title={ok ? "Copié" : libelle}
      onClick={() => {
        if (!navigator.clipboard) return;
        navigator.clipboard.writeText(texte).then(() => {
          setOk(true);
          if (t.current) clearTimeout(t.current);
          t.current = setTimeout(() => setOk(false), 1600);
        }).catch(() => {});
      }}
    >
      {ok ? <Check aria-hidden /> : <Copy aria-hidden />}
    </button>
  );
}

export function Squelette() {
  return (
    <div className="ap-squelette" aria-hidden>
      <span />
      <span />
      <span />
    </div>
  );
}

export function Vide({ children }: { children: ReactNode }) {
  return <p className="ap-vide">{children}</p>;
}
