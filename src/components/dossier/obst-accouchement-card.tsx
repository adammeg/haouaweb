"use client";

import type { Accouchement, NouveauNe, PatientSnapshot } from "@/types/domain";
import { Field, SelectInput, TextArea, TextInput } from "@/components/dossier/form-primitives";
import { AnaCard, PillGroup } from "@/components/dossier/anamnese-shared";
import {
  OPTIONS_ACCOUCHEMENT as O,
  SOURCE_APGAR,
  SOURCE_PERINEE,
  dureesAccouchement,
  termeNaissance,
  validerAccouchement,
} from "@/lib/workflow/accouchement";

const OUI_NON = [
  { value: "non", label: "Non" },
  { value: "oui", label: "Oui" },
];
const fmtH = (h: number | null) => (h == null ? "—" : `${Math.floor(h)} h ${String(Math.round((h % 1) * 60)).padStart(2, "0")}`);

/** Accouchement de la grossesse en cours (§ 6.10). Rien n'est recopié : durées et terme sont calculés. */
export function ObstAccouchementCard({
  draft,
  patchDraft,
}: {
  draft: PatientSnapshot;
  patchDraft: (p: Partial<PatientSnapshot>) => void;
}) {
  const a: Accouchement = draft.o_accouchement ?? {};
  const set = (patch: Partial<Accouchement>) => patchDraft({ o_accouchement: { ...a, ...patch } });
  const nes: NouveauNe[] = a.nouveauNes?.length ? a.nouveauNes : [{}];
  const setNe = (i: number, patch: Partial<NouveauNe>) => set({ nouveauNes: nes.map((n, j) => (j === i ? { ...n, ...patch } : n)) });
  const toggle = (key: "complicationsMaternelles" | "complicationsNeonatales", v: string) => {
    const cur = a[key] ?? [];
    set({ [key]: cur.includes(v) ? cur.filter((x) => x !== v) : [...cur, v] });
  };
  const d = dureesAccouchement(a);
  const sa = termeNaissance(draft, a);
  const instrumentale = ["ventouse", "forceps", "spatules"].includes(a.mode ?? "");
  const peutValider = !!a.naissance && !!a.mode && !a.valideLe;

  return (
    <AnaCard title="🍼 Accouchement" ar="الولادة">
      <p className="ana-hint">
        Les durées et le terme sont calculés. « Valider l&apos;accouchement » met à jour l&apos;anamnèse commune une seule fois
        (gestité, parité, césariennes, date du dernier accouchement) et permet le score de thrombose postnatal.
      </p>

      <h4 className="acc-titre">Entrée en travail</h4>
      <div className="dossier-form-grid triple">
        <Field label="Début du travail">
          <TextInput type="datetime-local" value={a.debutTravail} onChange={(v) => set({ debutTravail: v })} />
        </Field>
        <Field label="Mode d'entrée">
          <SelectInput value={a.modeEntree} onChange={(v) => set({ modeEntree: v })} options={O.modeEntree} />
        </Field>
        <Field label="Rupture des membranes">
          <TextInput type="datetime-local" value={a.ruptureMembranes} onChange={(v) => set({ ruptureMembranes: v })} />
        </Field>
        <Field label="Liquide">
          <SelectInput value={a.liquide} onChange={(v) => set({ liquide: v })} options={O.liquide} />
        </Field>
        <Field label="Saignement à l'entrée">
          <PillGroup name="acc_saignement" value={a.saignementEntree} options={OUI_NON} onChange={(v) => set({ saignementEntree: v })} />
        </Field>
      </div>

      <h4 className="acc-titre">Travail</h4>
      <div className="dossier-form-grid triple">
        <Field label="Analgésie">
          <SelectInput value={a.analgesie} onChange={(v) => set({ analgesie: v })} options={O.analgesie} />
        </Field>
        <Field label="Oxytocine">
          <PillGroup name="acc_oxytocine" value={a.oxytocine} options={OUI_NON} onChange={(v) => set({ oxytocine: v })} />
        </Field>
        <Field label="Dilatation complète">
          <TextInput type="datetime-local" value={a.dilatationComplete} onChange={(v) => set({ dilatationComplete: v })} />
        </Field>
        <Field label="Début des efforts expulsifs">
          <TextInput type="datetime-local" value={a.debutEfforts} onChange={(v) => set({ debutEfforts: v })} />
        </Field>
      </div>

      <h4 className="acc-titre">Naissance</h4>
      <div className="dossier-form-grid triple">
        <Field label="Date et heure de naissance">
          <TextInput type="datetime-local" value={a.naissance} onChange={(v) => set({ naissance: v })} />
        </Field>
        <Field label="Mode d'accouchement">
          <SelectInput value={a.mode} onChange={(v) => set({ mode: v })} options={O.mode} />
        </Field>
        <Field label="Présentation">
          <TextInput value={a.presentation} placeholder="céphalique OIGA…" onChange={(v) => set({ presentation: v })} />
        </Field>
        {instrumentale ? (
          <>
            <Field label="Niveau de l'extraction">
              <SelectInput value={a.niveauExtraction} onChange={(v) => set({ niveauExtraction: v })} options={O.niveauExtraction} />
            </Field>
            <Field label="Rotation">
              <PillGroup name="acc_rotation" value={a.rotation} options={OUI_NON} onChange={(v) => set({ rotation: v })} />
            </Field>
          </>
        ) : null}
        <Field label="Indication (extraction ou césarienne)" className="span3">
          <TextInput value={a.indication} onChange={(v) => set({ indication: v })} />
        </Field>
      </div>
      <p className="acc-calcul">
        Terme à la naissance : {sa != null ? `${Math.floor(sa)} SA + ${Math.round((sa % 1) * 7)} j` : "—"} · Durée du travail :{" "}
        {fmtH(d.travail)} · 1re étape : {fmtH(d.premiereEtape)} · 2e étape : {fmtH(d.deuxiemeEtape)} · Efforts expulsifs :{" "}
        {fmtH(d.effortsExpulsifs)}
      </p>

      {nes.map((n, i) => (
        <div key={i}>
          <h4 className="acc-titre">Nouveau-né{nes.length > 1 ? ` ${i + 1}` : ""}</h4>
          <div className="dossier-form-grid triple">
            <Field label="Sexe">
              <SelectInput value={n.sexe} onChange={(v) => setNe(i, { sexe: v })} options={O.sexe} />
            </Field>
            <Field label="Poids (g)">
              <TextInput type="number" value={n.poids} onChange={(v) => setNe(i, { poids: v })} />
            </Field>
            <Field label="Taille (cm)">
              <TextInput type="number" value={n.taille} onChange={(v) => setNe(i, { taille: v })} />
            </Field>
            <Field label="PC (cm)">
              <TextInput type="number" value={n.pc} onChange={(v) => setNe(i, { pc: v })} />
            </Field>
            <Field label="Apgar 1 / 5 / 10 min">
              <div className="acc-apgar">
                <TextInput type="number" value={n.apgar1} onChange={(v) => setNe(i, { apgar1: v })} />
                <TextInput type="number" value={n.apgar5} onChange={(v) => setNe(i, { apgar5: v })} />
                <TextInput type="number" value={n.apgar10} onChange={(v) => setNe(i, { apgar10: v })} />
              </div>
            </Field>
            <Field label="pH / lactates artériels au cordon">
              <div className="acc-apgar">
                <TextInput type="number" value={n.ph} placeholder="7.25" onChange={(v) => setNe(i, { ph: v })} />
                <TextInput type="number" value={n.lactates} placeholder="mmol/L" onChange={(v) => setNe(i, { lactates: v })} />
              </div>
            </Field>
            <Field label="Transfert">
              <SelectInput value={n.transfert} onChange={(v) => setNe(i, { transfert: v })} options={O.transfert} />
            </Field>
            <Field label="Mort-né">
              <PillGroup name={`acc_mortne_${i}`} value={n.mortNe} options={OUI_NON} onChange={(v) => setNe(i, { mortNe: v })} />
            </Field>
          </div>
        </div>
      ))}
      <button type="button" className="hawae-btn-link" onClick={() => set({ nouveauNes: [...nes, {}] })}>
        + Ajouter un nouveau-né (grossesse multiple)
      </button>
      <p className="bio-source">{SOURCE_APGAR.source}</p>

      <h4 className="acc-titre">Délivrance et périnée</h4>
      <div className="dossier-form-grid triple">
        <Field label="Délivrance dirigée (oxytocine)">
          <PillGroup name="acc_dirigee" value={a.delivranceDirigee} options={OUI_NON} onChange={(v) => set({ delivranceDirigee: v })} />
        </Field>
        <Field label="Heure de la délivrance">
          <TextInput type="datetime-local" value={a.delivranceHeure} onChange={(v) => set({ delivranceHeure: v })} />
        </Field>
        <Field label="Délivrance">
          <SelectInput value={a.delivrance} onChange={(v) => set({ delivrance: v })} options={O.delivrance} />
        </Field>
        <Field label="Révision utérine">
          <PillGroup name="acc_revision" value={a.revisionUterine} options={OUI_NON} onChange={(v) => set({ revisionUterine: v })} />
        </Field>
        <Field label="Perte sanguine (mL)">
          <TextInput type="number" value={a.perteSanguineMl} onChange={(v) => set({ perteSanguineMl: v })} />
        </Field>
        <Field label="Perte">
          <SelectInput value={a.perteMesuree} onChange={(v) => set({ perteMesuree: v })} options={O.perteMesuree} />
        </Field>
        <Field label="Transfusion">
          <PillGroup name="acc_transfusion" value={a.transfusion} options={OUI_NON} onChange={(v) => set({ transfusion: v })} />
        </Field>
        <Field label="Périnée">
          <SelectInput value={a.perinee} onChange={(v) => set({ perinee: v })} options={O.perinee} />
        </Field>
        <Field label="Épisiotomie">
          <PillGroup name="acc_episio" value={a.episiotomie} options={OUI_NON} onChange={(v) => set({ episiotomie: v })} />
        </Field>
      </div>
      <p className="bio-source">Degrés de lésion périnéale : {SOURCE_PERINEE.source}</p>

      <h4 className="acc-titre">Complications</h4>
      <div className="acc-chips">
        {O.complicationsMaternelles.map((c) => (
          <button key={c.value} type="button" className="pb-btn"
            aria-pressed={(a.complicationsMaternelles ?? []).includes(c.value)} onClick={() => toggle("complicationsMaternelles", c.value)}>
            {c.label}
          </button>
        ))}
      </div>
      <div className="acc-chips">
        {O.complicationsNeonatales.map((c) => (
          <button key={c.value} type="button" className="pb-btn"
            aria-pressed={(a.complicationsNeonatales ?? []).includes(c.value)} onClick={() => toggle("complicationsNeonatales", c.value)}>
            {c.label} (nouveau-né)
          </button>
        ))}
      </div>
      <Field label="Précisions">
        <TextArea value={a.complicationsTexte} onChange={(v) => set({ complicationsTexte: v })} />
      </Field>

      <div className="acc-validation">
        {a.valideLe ? (
          <p className="score-source ok">Accouchement validé le {new Date(a.valideLe).toLocaleDateString("fr-FR")} : anamnèse commune mise à jour.</p>
        ) : (
          <button type="button" className="pb-btn primary" disabled={!peutValider} onClick={() => { const p = validerAccouchement(draft); if (p) patchDraft(p); }}>
            Valider l&apos;accouchement
          </button>
        )}
        {!a.valideLe && !peutValider ? <span className="ana-hint"> Date de naissance et mode d&apos;accouchement requis.</span> : null}
      </div>
    </AnaCard>
  );
}
