"use client";

import { useState } from "react";
import type { ContactPostnatal, PatientSnapshot } from "@/types/domain";
import { Field, SelectInput, TextArea, TextInput } from "@/components/dossier/form-primitives";
import { AnaCard } from "@/components/dossier/anamnese-shared";
import {
  CONTACTS_RECOMMANDES,
  ISSUES_GROSSESSE,
  OPTIONS_POSTPARTUM as O,
  REPERES_POSTPARTUM,
  cloturerGrossesse,
  clotureRefusee,
  contactsTries,
  epdsValide,
  jourPostnatal,
} from "@/lib/workflow/postpartum";

const today = () => new Date().toISOString().slice(0, 10);
const nouveau = (): ContactPostnatal => ({ id: `pp_${Date.now().toString(36)}`, date: today() });

/** Post-partum : contacts datés, repères sourcés, clôture de la grossesse (§ 6.11). */
export function ObstPostpartumCard({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const [edit, setEdit] = useState<ContactPostnatal | null>(null);
  const [issue, setIssue] = useState(draft.o_accouchement?.valideLe ? "naissance_vivante" : "");
  const [dateCloture, setDateCloture] = useState(today());
  const [resume, setResume] = useState("");
  const contacts = contactsTries(draft);
  const cl = draft.o_episode_cloture;
  const set = (patch: Partial<ContactPostnatal>) => setEdit((c) => (c ? { ...c, ...patch } : c));
  const enregistrer = () => {
    if (!edit || !edit.date || !epdsValide(edit.epds)) return;
    const autres = (draft.o_postpartum ?? []).filter((c) => c.id !== edit.id);
    patchDraft({ o_postpartum: [...autres, edit] });
    setEdit(null);
  };
  const refus = issue ? clotureRefusee(draft, issue) : "Choisissez l'issue.";

  return (
    <>
      <AnaCard title="🤱 Post-partum" ar="ما بعد الولادة">
        <p className="ana-hint">
          {contacts.length} contact{contacts.length > 1 ? "s" : ""} postnatal{contacts.length > 1 ? "s" : ""} sur les {CONTACTS_RECOMMANDES} recommandés.
          {draft.o_accouchement?.valideLe ? "" : " L'accouchement n'est pas encore validé : le jour du post-partum ne peut pas être calculé."}
        </p>
        <div className="bio-attendue">
          <h4>Repères</h4>
          <ul>
            {REPERES_POSTPARTUM.map((r) => (
              <li key={r.id}>
                <span className="bio-libelle">{r.texte}</span>
                <span className="bio-source">{r.source}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="bio-attendue">
          <h4>Contacts</h4>
          <ul>
            {contacts.map((c) => {
              const j = jourPostnatal(draft, c);
              return (
                <li key={c.id}>
                  <span className="bio-libelle">
                    {c.date}
                    {j != null ? ` · J${j}` : ""}
                  </span>
                  <span className="bio-meta">
                    {[c.ta && `TA ${c.ta}`, c.saignement && `saignement ${c.saignement}`, c.allaitement && `allaitement ${O.allaitement.find((x) => x.value === c.allaitement)?.label.toLowerCase()}`,
                      c.epds && `EPDS ${c.epds}/30`, c.contraception && `contraception : ${c.contraception}`].filter(Boolean).join(" · ") || "—"}
                  </span>
                  <button type="button" className="hawae-btn-link" onClick={() => setEdit(c)}>Modifier</button>
                </li>
              );
            })}
          </ul>
          {!edit && !cl ? (
            <button type="button" className="pb-btn" onClick={() => setEdit(nouveau())}>+ Contact postnatal</button>
          ) : null}
        </div>

        {edit ? (
          <div className="pp-form">
            <div className="dossier-form-grid triple">
              <Field label="Date du contact"><TextInput type="date" value={edit.date} onChange={(v) => set({ date: v })} /></Field>
              <Field label="TA (mmHg)"><TextInput value={edit.ta} placeholder="120/80" onChange={(v) => set({ ta: v })} /></Field>
              <Field label="Pouls"><TextInput type="number" value={edit.pouls} onChange={(v) => set({ pouls: v })} /></Field>
              <Field label="Température (°C)"><TextInput type="number" value={edit.temperature} onChange={(v) => set({ temperature: v })} /></Field>
              <Field label="Saignement"><SelectInput value={edit.saignement} onChange={(v) => set({ saignement: v })} options={O.saignement} /></Field>
              <Field label="Involution utérine"><SelectInput value={edit.involution} onChange={(v) => set({ involution: v })} options={O.involution} /></Field>
              <Field label="Douleur (EVA 0-10)"><TextInput type="number" value={edit.douleurEva} onChange={(v) => set({ douleurEva: v })} /></Field>
              <Field label="Périnée ou cicatrice"><SelectInput value={edit.perinee} onChange={(v) => set({ perinee: v })} options={O.perinee} /></Field>
              <Field label="Allaitement"><SelectInput value={edit.allaitement} onChange={(v) => set({ allaitement: v })} options={O.allaitement} /></Field>
              <Field label="Difficultés d'allaitement"><TextInput value={edit.difficultesAllaitement} onChange={(v) => set({ difficultesAllaitement: v })} /></Field>
              <Field label="EPDS, score total (0-30)">
                <TextInput type="number" value={edit.epds} onChange={(v) => set({ epds: v })} />
              </Field>
              <Field label="Contraception choisie"><TextInput value={edit.contraception} onChange={(v) => set({ contraception: v })} /></Field>
              <Field label="Vaccins faits"><TextInput value={edit.vaccins} onChange={(v) => set({ vaccins: v })} /></Field>
              <Field label="Rééducation périnéale prescrite"><SelectInput value={edit.reeducationPerineale} onChange={(v) => set({ reeducationPerineale: v })} options={O.ouiNon} /></Field>
              <Field label="Examens à reprogrammer" className="span3"><TextInput value={edit.examensAReprogrammer} onChange={(v) => set({ examensAReprogrammer: v })} /></Field>
            </div>
            <p className="bio-source">
              EPDS : score saisi sans interprétation ; le seuil de la version française n&apos;est pas encore dans le référentiel.
              {!epdsValide(edit.epds) ? " Valeur attendue : un entier de 0 à 30." : ""}
            </p>
            <Field label="Notes"><TextArea value={edit.notes} onChange={(v) => set({ notes: v })} /></Field>
            <div className="acc-validation">
              <button type="button" className="pb-btn" onClick={() => setEdit(null)}>Annuler</button>{" "}
              <button type="button" className="pb-btn primary" disabled={!edit.date || !epdsValide(edit.epds)} onClick={enregistrer}>Enregistrer le contact</button>
            </div>
          </div>
        ) : null}
      </AnaCard>

      <AnaCard title="🔒 Clôture de la grossesse" ar="إغلاق الحمل">
        {cl ? (
          <p className="score-source ok">
            Grossesse clôturée le {cl.date} : {ISSUES_GROSSESSE.find((i) => i.value === cl.issue)?.label}
            {cl.resume ? ` — ${cl.resume}` : ""}. Les données restent consultables ; la prochaine consultation se fait en gynécologie.
          </p>
        ) : (
          <>
            <p className="ana-hint">La clôture enregistre l&apos;issue de la grossesse. Aucune donnée n&apos;est effacée.</p>
            <div className="dossier-form-grid triple">
              <Field label="Issue"><SelectInput value={issue} onChange={setIssue} options={ISSUES_GROSSESSE} /></Field>
              <Field label="Date"><TextInput type="date" value={dateCloture} onChange={setDateCloture} /></Field>
              <Field label="Résumé (facultatif)" className="span3"><TextInput value={resume} onChange={setResume} /></Field>
            </div>
            <div className="acc-validation">
              <button type="button" className="pb-btn primary" disabled={!!refus}
                onClick={() => { const p = cloturerGrossesse(draft, issue, dateCloture, resume || undefined); if (p) patchDraft(p); }}>
                Clôturer la grossesse
              </button>
              {refus ? <span className="ana-hint"> {refus}</span> : null}
            </div>
          </>
        )}
      </AnaCard>
    </>
  );
}
