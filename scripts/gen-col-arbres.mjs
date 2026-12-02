// Génère src/lib/workflow/col-arbres.ts depuis le bundle clinique (arbres CNGOF 2025, cytologie anormale).
// Usage : node scripts/gen-col-arbres.mjs   (à relancer après chaque réexport du RAG ; le test vérifie l'égalité des textes)
import { readFileSync, writeFileSync } from "node:fs";
const b = JSON.parse(readFileSync(new URL("../data/clinical-kb/clinical-kb.json", import.meta.url), "utf8"));
const P = "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A";
const arbres = {};
for (const u of b.units.filter((x) => x.id.startsWith(P))) {
  const m = u.id.slice(P.length).match(/^(\d\d)(?:-(\d\d))?$/);
  if (!m) continue;
  const n = Number(m[1]);
  arbres[n] ??= { numero: n, titre: "", figureRagId: `${P}${m[1]}`, branches: [] };
  if (!m[2]) { arbres[n].figureTitre = u.text.split(". Agrément")[0].replace(/\s+/g, " ").slice(0, 240); continue; }
  const t = u.text.replace(/\s+/g, " ").trim();
  const titre = t.match(/^Arbre \d+ – « ([^»]+) »/)?.[1] ?? "";
  arbres[n].titre = titre;
  const etapes = [...t.matchAll(/« ([^»]*?\[M(\d+)\][^»]*?) »/g)].map((x) => ({ texte: x[1].trim(), mois: Number(x[2]) }));
  arbres[n].branches.push({ ragId: u.id, texte: t, etapes });
}
const out = `// Fichier généré par scripts/gen-col-arbres.mjs depuis le bundle clinique : ne pas modifier à la main.
// Source : CNGOF 2025, cytologie cervico-utérine anormale (consensus formalisé d'experts), 17 arbres.
export type EtapeCol = { texte: string; mois: number };
export type BrancheCol = { ragId: string; texte: string; etapes: EtapeCol[] };
export type ArbreCol = { numero: number; titre: string; figureRagId: string; figureTitre?: string; branches: BrancheCol[] };
export const ARBRES_COL: Record<number, ArbreCol> = ${JSON.stringify(arbres, null, 1)};
`;
writeFileSync(new URL("../src/lib/workflow/col-arbres.ts", import.meta.url), out);
console.log(Object.keys(arbres).length, "arbres", Object.values(arbres).reduce((n, a) => n + a.branches.length, 0), "branches");
