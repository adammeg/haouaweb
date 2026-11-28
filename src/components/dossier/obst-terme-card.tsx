"use client";

import { useState } from "react";
import type { PatientSnapshot } from "@/types/domain";
import { Field, TextInput } from "@/components/dossier/form-primitives";
import { AnaCard, PillGroup } from "@/components/dossier/anamnese-shared";
import { ecartDdrLcc, originesPossibles, termeA, type BaseTerme } from "@/lib/workflow/terme";
import { appliquerTerme, lireTermeSaisi } from "@/lib/workflow/terme-dossier";
import { sortExams } from "@/lib/dossier/examens";

type Props = { draft: PatientSnapshot; patchDraft: (p: Partial<PatientSnapshot>) => void };

const fr = (iso?: string | null) => (iso ? new Date(`${iso.slice(0, 10)}T00:00:00Z`).toLocaleDateString("fr-FR", { timeZone: "UTC" }) : "—");
const today = () => new Date().toISOString();
const BASES: Record<BaseTerme, string> = { ddr: "DDR", lcc: "Datation échographique (LCC)", pma: "Dates PMA" };

/** Terme de la grossesse : source de vérité unique, choix de la base par le médecin, historique. */
export function ObstTermeCard({ draft, patchDraft }: Props) {
  const t = draft.o_terme_obst;
  const [erreur, setErreur] = useState<string | null>(null);
  const [choix, setChoix] = useState<BaseTerme | null>(null);
  const [motif, setMotif] = useState("");

  function appliquer(patch: Parameters<typeof appliquerTerme>[1], m?: string) {
    try {
      patchDraft(appliquerTerme(draft, patch, "médecin", m));
      setErreur(null);
      return true;
    } catch (e) {
      setErreur((e as Error).message.replace(/^Terme : /, ""));
      return false;
    }
  }

  const saisie = t ?? { ddr: draft.o_ddr, ddrCertitude: "inconnue" as const, conception: "spontanee" as const, retenu: "ddr" as const, convention: "40SA" as const };
  const origines = originesPossibles(saisie);
  const ecart = ecartDdrLcc(saisie);
  const actuel = t ? termeA(t.dateOrigineSA, today()) : null;
  const datations = sortExams((draft.examens ?? []).filter((e) => e.panel === "echo_datation" && e.values.lcc && lireTermeSaisi(e.values.terme_echo) != null));
  const disponibles = (Object.keys(BASES) as BaseTerme[]).filter((b) => origines[b]);

  return (
    <AnaCard title="🗓️ Terme de la grossesse" ar="عمر الحمل">
      <div className="terme-resume" role="status">
        {t && actuel ? (
          <>
            <strong>{actuel.libelle}</strong> · DPA {fr(t.dpa)} · base retenue : {BASES[t.retenu]}
            {t.retenu === "ddr" ? ` (DDR ${t.ddrCertitude})` : ""}
          </>
        ) : draft.o_ddr ? (
          <span>
            DDR reprise de l&apos;ancien dossier ({fr(draft.o_ddr)}) : précisez sa certitude pour tracer le terme. Il servira à
            tous les scores et alertes.
          </span>
        ) : (
          <span>Renseignez la DDR ou les dates PMA pour calculer le terme. Il servira à tous les scores et alertes.</span>
        )}
      </div>

      <div className="dossier-form-grid triple">
        <Field label="Date des dernières règles (DDR)">
          <TextInput type="date" value={t?.ddr ?? draft.o_ddr} onChange={(v) => v && appliquer({ ddr: v })} />
        </Field>
        <Field label="DDR" className="span2">
          <PillGroup
            name="terme-certitude"
            value={t?.ddrCertitude}
            options={[
              { value: "certaine", label: "Certaine" },
              { value: "incertaine", label: "Incertaine" },
              { value: "inconnue", label: "Inconnue" },
            ]}
            onChange={(v) => appliquer({ ddrCertitude: v as "certaine" })}
          />
        </Field>
        <Field label="Conception" className="span3">
          <PillGroup
            name="terme-conception"
            value={t?.conception ?? (/fiv|icsi/i.test(draft.o_concept ?? "") ? "pma" : "spontanee")}
            options={[
              { value: "spontanee", label: "Spontanée" },
              { value: "pma", label: "FIV / ICSI" },
            ]}
            onChange={(v) => appliquer({ conception: v as "pma" })}
          />
        </Field>
        {t?.conception === "pma" ? (
          <>
            <Field label="Date du transfert">
              <TextInput type="date" value={t.dateTransfert} onChange={(v) => appliquer({ dateTransfert: v || undefined })} />
            </Field>
            <Field label="Âge de l'embryon transféré">
              <PillGroup
                name="terme-stade"
                value={t.stadeEmbryonJours != null ? String(t.stadeEmbryonJours) : undefined}
                options={["2", "3", "5", "6"].map((j) => ({ value: j, label: `J${j}` }))}
                onChange={(v) => appliquer({ stadeEmbryonJours: Number(v) })}
              />
            </Field>
            <Field label="Ou date de la ponction">
              <TextInput type="date" value={t.datePonction} onChange={(v) => appliquer({ datePonction: v || undefined })} />
            </Field>
          </>
        ) : null}
      </div>

      <div className="terme-datation">
        <h4>Datation échographique</h4>
        {datations.length ? (
          <ul>
            {datations.map((e) => {
              const jours = lireTermeSaisi(e.values.terme_echo)!;
              const choisie = t?.datation?.date === e.date && t.datation.lccMm === Number(e.values.lcc);
              return (
                <li key={e.id}>
                  {fr(e.date)} · LCC {e.values.lcc} mm · terme écho {Math.floor(jours / 7)} SA + {jours % 7} j
                  {choisie ? (
                    <span className="terme-tag">utilisée</span>
                  ) : (
                    <button type="button" className="pb-btn" onClick={() => appliquer({ datation: { date: e.date, lccMm: Number(e.values.lcc), termeEchoJours: jours } })}>
                      Utiliser cette datation
                    </button>
                  )}
                </li>
              );
            })}
          </ul>
        ) : (
          <p className="muted">
            Aucune écho de datation avec LCC et terme échographique. Ajoutez-en une dans Examens → Échographie de datation.
          </p>
        )}
      </div>

      {disponibles.length ? (
        <div className="terme-bases">
          <table>
            <thead>
              <tr>
                <th scope="col">Base</th>
                <th scope="col">Terme aujourd&apos;hui</th>
                <th scope="col">Début (équivalent DDR)</th>
                <th scope="col">Retenue</th>
              </tr>
            </thead>
            <tbody>
              {disponibles.map((b) => (
                <tr key={b}>
                  <td>{BASES[b]}</td>
                  <td>{termeA(origines[b]!, today())?.libelle ?? "—"}</td>
                  <td>{fr(origines[b])}</td>
                  <td>
                    <input
                      type="radio"
                      name="terme-retenu"
                      aria-label={`Retenir : ${BASES[b]}`}
                      checked={(choix ?? t?.retenu) === b}
                      onChange={() => setChoix(b)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {ecart != null ? (
            <p className={Math.abs(ecart) > 0 ? "terme-ecart" : "muted"}>
              Écart entre la DDR et la LCC : {ecart > 0 ? "+" : ""}
              {ecart} jour{Math.abs(ecart) > 1 ? "s" : ""}
              {ecart > 0 ? " (l'échographie donne un terme plus avancé)" : ecart < 0 ? " (l'échographie donne un terme moins avancé)" : ""}.
              La base retenue reste votre décision.
            </p>
          ) : null}
          {choix && choix !== t?.retenu ? (
            <div className="terme-choix">
              <Field label="Motif du changement (obligatoire)" className="span2">
                <TextInput value={motif} placeholder="ex. écart avec la LCC, DDR incertaine" onChange={setMotif} />
              </Field>
              <button
                type="button"
                className="pb-btn primary"
                disabled={!motif.trim()}
                onClick={() => {
                  if (appliquer({ retenu: choix }, motif.trim())) {
                    setChoix(null);
                    setMotif("");
                  }
                }}
              >
                Retenir : {BASES[choix]}
              </button>
              <button type="button" className="pb-btn" onClick={() => setChoix(null)}>
                Annuler
              </button>
            </div>
          ) : null}
        </div>
      ) : null}

      {erreur ? (
        <p className="exam-import-status error" role="alert">
          {erreur}
        </p>
      ) : null}

      {t?.historique.length ? (
        <details className="socle-log">
          <summary>Historique du terme ({t.historique.length})</summary>
          <ul>
            {[...t.historique].reverse().map((h, i) => (
              <li key={h.le + i}>
                <time dateTime={h.le}>{fr(h.le)}</time> {h.par}
                {h.motif ? ` · motif : ${h.motif}` : ""} · {Object.keys((h.apres as object) ?? {}).join(", ")}
              </li>
            ))}
          </ul>
        </details>
      ) : null}
    </AnaCard>
  );
}
