// Génère src/lib/workflow/mec-tableau.ts depuis le bundle clinique (OMS MEC 2025, tableau récapitulatif, section 5.12).
// Usage : node scripts/gen-mec.mjs   (à relancer après chaque réexport du RAG ; le test vérifie l'égalité avec le RAG)
import { readFileSync, writeFileSync } from "node:fs";
const b = JSON.parse(readFileSync(new URL("../data/clinical-kb/clinical-kb.json", import.meta.url), "utf8"));
const P = "WHO-MEC-2025-SUMM-";
const COLONNES = { "COC/P/CVR": "COC", CIC: "CIC", POP: "POP", "DMPA/NET-EN": "DMPA", "LNG/ETG implant": "IMP", "Cu-IUD": "CU", "LNG-IUD": "LNG" };

/** Coupe « groupe, libellé » à la première virgule hors parenthèses. */
function couper(q) {
  let n = 0;
  for (let i = 0; i < q.length; i++) {
    if (q[i] === "(") n++;
    else if (q[i] === ")") n--;
    else if (n === 0 && q.startsWith(", ", i)) return [q.slice(0, i), q.slice(i + 2)];
  }
  return [q, ""];
}

const lignes = [];
for (const u of b.units.filter((x) => x.id.startsWith(P))) {
  const code = u.id.slice(P.length);
  const [groupe, libelle] = couper(u.question.replace(/^Recevabilité contraceptive : /, ""));
  const debut = Math.min(...Object.keys(COLONNES).map((c) => u.text.indexOf(`: ${c} `)).filter((i) => i >= 0));
  const corps = u.text.slice(debut + 2).replace(/\.$/, "");
  const cellules = {};
  for (const part of corps.split("; ")) {
    const col = Object.keys(COLONNES).find((c) => part.startsWith(`${c} `));
    if (!col) throw new Error(`${code} : colonne inconnue « ${part} »`);
    const v = part.slice(col.length + 1);
    const ic = v.match(/^I (.+), C (.+)$/);
    cellules[COLONNES[col]] = ic ? { I: ic[1], C: ic[2] } : v;
  }
  lignes.push({ code, ragId: u.id, groupe, libelle, cellules, page: u.page });
}
const codes = new Set(lignes.map((l) => l.code));
for (const l of lignes) {
  const p = l.code.replace(/_(sans|avec)$/, "");
  if (p !== l.code && codes.has(p)) l.parent = p;
}
const out = `// Fichier généré par scripts/gen-mec.mjs depuis le bundle clinique : ne pas modifier à la main.
// Source : OMS, Medical eligibility criteria for contraceptive use, 6e édition (2025), tableau récapitulatif (section 5.12).
// Cellule « { I, C } » : initiation et poursuite distinctes ; absente : case vide dans la source.
export type MethodeMec = "COC" | "CIC" | "POP" | "DMPA" | "IMP" | "CU" | "LNG";
export type CelluleMec = string | { I: string; C: string };
export type LigneMec = { code: string; ragId: string; groupe: string; libelle: string; cellules: Partial<Record<MethodeMec, CelluleMec>>; page: string; parent?: string };
export const MEC_LIGNES: LigneMec[] = ${JSON.stringify(lignes, null, 1)};
`;
writeFileSync(new URL("../src/lib/workflow/mec-tableau.ts", import.meta.url), out);
console.log(lignes.length, "lignes,", lignes.filter((l) => l.parent).length, "sous-lignes");
