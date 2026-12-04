"use client";

import { Fragment, useEffect, useMemo, useState } from "react";

type Row = {
  id: string; version: string; versions: string[]; name: string; domain: string; subdomain: string; topic: string;
  severity: string; urgency: string; priority: number; status: string; lastReviewDate: string | null;
  history: { at: string; by: string; role: string; from: string | null; to: string; justification: string }[];
  references: { ragId: string; organisation: string; document: string; publicationDate: string }[];
  referenceProblems: string[]; referencesReviewDue: string[];
  tests: { total: number; passed: number; failures: { name: string; expected: string; got: string }[] };
  limitations: string[];
};
type Report = {
  catalogVersion: string; ragAvailable: boolean; rules: Row[]; untested: string[];
  potentialConflicts: { topic: string; rules: string[] }[];
  performance: { evaluations: number; meanMs: number; maxMs: number; errors: number };
  usage30d: { evaluations: number; byRule: Record<string, Record<string, number>>; meanDurationMs: number } | null;
};

/** Console de lecture du moteur de règles : aucune modification possible ici (gouvernance versionnée avec le code). */
export function AdminRulesPanel() {
  const [data, setData] = useState<Report | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [domaine, setDomaine] = useState("");
  const [ouvert, setOuvert] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/admin/rules", { cache: "no-store" })
      .then(async (r) => (r.ok ? setData(await r.json()) : setErreur((await r.json().catch(() => ({}))).error ?? String(r.status))))
      .catch(() => setErreur("Chargement impossible"));
  }, []);

  const rows = useMemo(() => (data?.rules ?? []).filter((r) =>
    (!domaine || r.domain === domaine) && (!q || `${r.id} ${r.name} ${r.subdomain} ${r.references.map((x) => x.ragId).join(" ")}`.toLowerCase().includes(q.toLowerCase()))), [data, q, domaine]);

  if (erreur) return <section className="rounded-2xl border bg-white p-5 text-sm">Règles cliniques : {erreur}</section>;
  if (!data) return <section className="rounded-2xl border bg-white p-5 text-sm">Chargement du catalogue…</section>;
  const domaines = [...new Set(data.rules.map((r) => r.domain))];
  return (
    <section className="rounded-2xl border bg-white p-5">
      <h2 className="font-display text-lg font-bold">Moteur de règles cliniques</h2>
      <p className="mt-1 max-w-3xl text-xs text-[var(--muted)]">
        Lecture seule. Les règles et les décisions de gouvernance (approbation, activation, suspension, retrait) sont versionnées avec le code
        et relues par le relecteur clinique. Catalogue {data.catalogVersion} · RAG {data.ragAvailable ? "chargé" : "indisponible"}.
      </p>
      <div className="mt-4 grid gap-3 sm:grid-cols-4 text-xs">
        <div className="rounded-xl bg-[var(--teal-pale)] p-3"><b className="text-xl">{data.rules.length}</b><small className="block">règles</small></div>
        <div className="rounded-xl bg-[var(--cream)] p-3"><b className="text-xl">{data.rules.filter((r) => r.status === "ACTIVE").length}</b><small className="block">actives</small></div>
        <div className="rounded-xl bg-[var(--gold-surface)] p-3"><b className="text-xl">{data.untested.length}</b><small className="block">non testées ou en échec</small></div>
        <div className="rounded-xl bg-[var(--blush-pale)] p-3"><b className="text-xl">{data.performance.evaluations}</b><small className="block">évaluations (processus) · {data.performance.meanMs} ms en moyenne · {data.performance.errors} erreur(s)</small></div>
      </div>
      <div className="mt-4 flex flex-wrap gap-2 text-xs">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Rechercher (identifiant, nom, source)" className="rounded-xl border px-3 py-2" />
        <select value={domaine} onChange={(e) => setDomaine(e.target.value)} className="rounded-xl border px-3 py-2">
          <option value="">Toutes les spécialités</option>{domaines.map((d) => <option key={d} value={d}>{d}</option>)}
        </select>
      </div>
      {data.potentialConflicts.length ? <p className="mt-3 text-xs">Sujets couverts par plusieurs organisations : {data.potentialConflicts.map((c) => `${c.topic} (${c.rules.join(", ")})`).join(" ; ")}</p> : null}
      <div className="mt-4 overflow-x-auto"><table className="w-full min-w-[760px] text-left text-xs">
        <thead className="border-b text-[var(--muted)]"><tr><th className="p-2">Règle</th><th>Spécialité</th><th>Sévérité</th><th>Statut</th><th>Tests</th><th>Références</th><th>Usage 30 j</th></tr></thead>
        <tbody>{rows.map((r) => (
          <Fragment key={r.id}>
            <tr className="cursor-pointer border-b hover:bg-[var(--teal-pale)]" onClick={() => setOuvert(ouvert === r.id ? null : r.id)}>
              <td className="p-2"><b>{r.id}</b> v{r.version}<small className="block">{r.name}</small></td>
              <td>{r.domain} · {r.subdomain}</td>
              <td>{r.severity} · {r.urgency}</td>
              <td>{r.status}</td>
              <td>{r.tests.passed}/{r.tests.total}</td>
              <td>{r.referenceProblems.length ? <span className="font-bold text-[var(--pink-deep)]">{r.referenceProblems.length} problème(s)</span> : "vérifiées"}{r.referencesReviewDue.length ? " · relecture due" : ""}</td>
              <td>{Object.entries(data.usage30d?.byRule[r.id] ?? {}).map(([k, v]) => `${k} ${v}`).join(", ") || "—"}</td>
            </tr>
            {ouvert === r.id ? (
              <tr><td colSpan={7} className="bg-[var(--cream)] p-3">
                <p><b>Versions :</b> {r.versions.join(", ")} · dernière relecture : {r.lastReviewDate ?? "aucune"}</p>
                <p><b>Sources :</b> {r.references.map((x) => `${x.ragId} (${x.organisation}, ${x.publicationDate})`).join(" ; ")}</p>
                {r.referenceProblems.map((p) => <p key={p}>Problème : {p}</p>)}
                {r.tests.failures.map((t) => <p key={t.name}>Test en échec : {t.name} (attendu {t.expected}, obtenu {t.got})</p>)}
                <p><b>Limites :</b> {r.limitations.join(" ; ")}</p>
                <p><b>Gouvernance :</b> {r.history.length ? r.history.map((h) => `${h.at.slice(0, 10)} ${h.from ?? "—"} → ${h.to} par ${h.by} (${h.role}) : ${h.justification}`).join(" | ") : "aucune décision consignée"}</p>
              </td></tr>
            ) : null}
          </Fragment>
        ))}</tbody>
      </table></div>
    </section>
  );
}
