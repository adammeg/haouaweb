"use client";

import type { ReactNode } from "react";
import type { IvfAnalysis, IvfProtocolOption } from "@/lib/pma/ivf-types";
import { Info } from "lucide-react";
import { IconeEmoji } from "@/components/ui/icone-emoji";

export function PmaProtocolGrid({
  analysis,
  selectedId,
  onSelect,
}: {
  analysis: IvfAnalysis;
  selectedId: string | undefined;
  onSelect: (id: string) => void;
}) {
  const recProto =
    analysis.protocols.find((p) => p.recommended) ?? analysis.protocols[0];

  return (
    <>
      <div className="pma-card">
        <div className="pma-card-header">
          <div className="pma-card-title">Protocoles proposés — Choix médecin</div>
          <span className="pma-card-sub">
            Cliquez sur le protocole retenu — le calendrier se met à jour
          </span>
        </div>
        <p className="mb-3.5 rounded-lg border-l-[3px] border-[var(--gold)] bg-[var(--alerte-fond)] px-3.5 py-2.5 text-xs font-semibold text-[var(--alerte-texte-fort)]">
          Hawae recommande un protocole selon le profil clinique. Le médecin
          reste décisionnaire — sélectionnez le protocole retenu.
        </p>
        <div className="pma-protocol-grid">
          {analysis.protocols.map((proto) => (
            <ProtocolCard
              key={proto.id}
              proto={proto}
              selected={selectedId === proto.id}
              onSelect={() => onSelect(proto.id)}
            />
          ))}
        </div>
        {selectedId ? (
          <ChosenProtocol
            proto={
              analysis.protocols.find((p) => p.id === selectedId) ?? recProto!
            }
          />
        ) : null}
      </div>

      {recProto ? (
        <div className="pma-card">
          <div className="pma-card-header">
            <div className="pma-card-title">Posologie personnalisée</div>
          </div>
          <div className="pma-dose-box">
            <DoseRow label="Dose de départ" value={recProto.dose} />
            <DoseRow label="En cours de stimulation" value="Pas d'ajustement de dose (ESHRE 2025, R043)" />
            <DoseRow
              label="Forte réponse / SHO"
              value={
                <span className={"pma-ohss-badge " + analysis.ohss.level}>
                  {analysis.ohss.label}
                </span>
              }
            />
            <DoseRow
              label="Trigger prévu"
              value={recProto.trigger}
            />
          </div>
        </div>
      ) : null}
    </>
  );
}

function ProtocolCard({
  proto,
  selected,
  onSelect,
}: {
  proto: IvfProtocolOption;
  selected: boolean;
  onSelect: () => void;
}) {
  const cls = [
    "pma-protocol-card",
    proto.recommended ? "recommended" : "",
    selected ? "selected" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button type="button" className={cls} onClick={onSelect}>
      {proto.recommended ? (
        <div className="pma-rec-banner">RECOMMANDÉ PAR HAWAE</div>
      ) : null}
      <div style={{ marginBottom: 5 }}><IconeEmoji e={proto.icon} className="h-6 w-6 text-[var(--accent-texte)]" /></div>
      <div className="pma-protocol-type">{proto.type}</div>
      <div className="pma-protocol-name">{proto.name}</div>
      <div className="pma-protocol-detail">
        <strong>Dose :</strong> {proto.dose}
        <br />
        <strong>Trigger :</strong> {proto.trigger}
        <br />
        <strong>Stratégie :</strong> {proto.strategy}
      </div>
      <p className="mt-2 rounded-md bg-[var(--teal-pale)] px-2 py-1.5 text-[0.65rem] font-semibold leading-snug text-[var(--accent-texte-fort)]">
        <Info aria-hidden className="mr-1 inline h-3 w-3 align-[-1px]" />
        {proto.indication}
      </p>
      {(proto.sources ?? []).length ? (
        <p className="mt-1 text-[0.6rem] leading-snug text-[var(--ink-mid)]">
          Sources : {(proto.sources ?? []).map((s) => `${s.ragId.replace("ESHRE-OS-2025-", "ESHRE 2025 ")} (${s.force.split(" - ")[0]})`).join(" ; ")}
        </p>
      ) : null}
      <div className="pma-protocol-tags">
        {proto.meds.map((m) => (
          <span key={m} className="pma-protocol-tag">
            {m}
          </span>
        ))}
      </div>
      {proto.freezeAll ? (
        <p className="mt-1 text-[0.65rem] font-bold text-[var(--accent-texte-fort)]">
          Freeze-all — TEC différé
        </p>
      ) : null}
    </button>
  );
}

function ChosenProtocol({ proto }: { proto: IvfProtocolOption }) {
  return (
    <div className="pma-chosen-box">
      <p className="text-xs font-extrabold text-[var(--succes-texte-fort)]">
        Protocole retenu par le médecin
      </p>
      <p className="mt-1 text-[0.95rem] font-bold text-[var(--ink)]">
        <IconeEmoji e={proto.icon} /> {proto.name}
      </p>
      <p className="mt-1 text-xs leading-relaxed text-[var(--ink-mid)]">
        Dose : <strong>{proto.dose}</strong>
        {" · "}Trigger : <strong>{proto.trigger}</strong>
        {proto.freezeAll ? " · Freeze-all obligatoire" : ""}
      </p>
    </div>
  );
}

function DoseRow({
  label,
  value,
}: {
  label: string;
  value: ReactNode;
}) {
  return (
    <div className="pma-dose-row">
      <span className="pma-dose-label">{label}</span>
      <span className="pma-dose-val">{value}</span>
    </div>
  );
}
