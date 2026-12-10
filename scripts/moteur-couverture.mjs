// Matrice de couverture : quelles règles du moteur clinique Python l'adaptateur peut-il alimenter depuis le dossier ?
// Usage : node --import ./scripts/register-ts.mjs scripts/moteur-couverture.mjs
// Écrit docs/moteur-regles/03-couverture-adaptateur.md (fichier généré : ne pas modifier à la main).
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
import { CORRESPONDANCES } from "../src/lib/moteur/adaptateur.ts";
import { SIGNES_URGENCE } from "../src/lib/workflow/signes-urgence.ts";
import { SITUATIONS_CLINIQUES } from "../src/lib/workflow/situations-cliniques.ts";

const root = fileURLToPath(new URL("../", import.meta.url));
const engineDir = resolve(root, "moteur/data/clinical_engine");

function varsDe(cond, out = []) {
  if (Array.isArray(cond)) cond.forEach((c) => varsDe(c, out));
  else if (cond && typeof cond === "object") {
    if (typeof cond.var === "string") out.push(cond.var);
    for (const v of Object.values(cond)) if (v && typeof v === "object") varsDe(v, out);
  }
  return out;
}

export function couverture() {
  const variables = JSON.parse(readFileSync(resolve(engineDir, "variables.json"), "utf8")).variables;
  const byId = new Map(variables.map((v) => [v.id, v]));
  // Correspondances déclaratives + signes d'urgence saisis au dossier (carte « Signes d'urgence »).
  const direct = new Set([...CORRESPONDANCES.map((c) => c.var), ...SIGNES_URGENCE.map((s) => s.id), ...SITUATIONS_CLINIQUES.map((s) => s.id)]);
  // Variables dérivées par le moteur (âge, IMC, semaines…) : disponibles si toutes leurs sources le sont.
  const dispo = new Set(direct);
  // `phase` (antenatal / postnatal / none) est calculée par le moteur à partir de `pregnant` et `postpartum`.
  if (dispo.has("pregnant") && dispo.has("postpartum")) dispo.add("phase");
  let change = true;
  while (change) {
    change = false;
    for (const v of variables) {
      if (!dispo.has(v.id) && v.derived_from?.length && v.derived_from.every((s) => dispo.has(s))) { dispo.add(v.id); change = true; }
    }
  }
  const rules = [];
  for (const f of readdirSync(resolve(engineDir, "rules")).filter((x) => x.endsWith(".json")).sort()) {
    for (const r of JSON.parse(readFileSync(resolve(engineDir, "rules", f), "utf8")).rules) {
      // Variables requises déclarées + toutes celles des conditions d'applicabilité et des critères (certaines règles ne
      // déclarent que la population en `required_variables`).
      const req = [...new Set([...(r.required_variables ?? []), ...varsDe(r.applicability), ...varsDe(r.criteria)])];
      const manquantes = req.filter((v) => !dispo.has(v));
      const etat = !req.length ? "sans variable requise" : !manquantes.length ? "complète" : manquantes.length < req.length ? "partielle" : "aucune";
      rules.push({ id: r.rule_id, title: r.title, kind: r.kind, severity: r.severity, domain: r.domain, fichier: f, req, manquantes, etat });
    }
  }
  return { variables, byId, direct, dispo, rules };
}

function markdown({ variables, byId, direct, dispo, rules }) {
  const n = (f) => rules.filter(f).length;
  const etats = ["complète", "partielle", "aucune", "sans variable requise"];
  const pct = (a, b) => (b ? `${Math.round((a / b) * 100)} %` : "—");
  const lignes = [];
  lignes.push("# Couverture de l'adaptateur dossier → moteur clinique Python", "");
  lignes.push("Fichier généré par `scripts/moteur-couverture.mjs` : ne pas modifier à la main. Correspondances :",
    "`src/lib/moteur/adaptateur.ts`. Une règle est « complète » quand toutes ses variables (`required_variables` et celles de",
    "ses conditions d'applicabilité et de ses critères) peuvent venir du dossier",
    "(directement ou par une variable que le moteur dérive), « partielle » quand une partie seulement, « aucune » sinon.",
    "Complète ne veut pas dire déclenchable : le moteur reste indéterminé si la donnée n'est pas saisie pour la patiente.", "");
  lignes.push(`Variables du moteur : ${variables.length} · alimentées par le dossier : ${direct.size} directement, ${dispo.size - direct.size} de plus par dérivation.`, "");
  lignes.push("## Règles", "", "| Périmètre | Règles | Complètes | Partielles | Aucune |", "|---|---|---|---|---|");
  const ligne = (label, f) => {
    const tot = n(f);
    lignes.push(`| ${label} | ${tot} | ${n((r) => f(r) && r.etat === "complète")} (${pct(n((r) => f(r) && r.etat === "complète"), tot)}) | ${n((r) => f(r) && r.etat === "partielle")} | ${n((r) => f(r) && r.etat === "aucune")} |`);
  };
  ligne("Toutes", () => true);
  ligne("Urgences (`emergency`)", (r) => r.kind === "emergency");
  ligne("Alertes (`alert`)", (r) => r.kind === "alert");
  for (const d of [...new Set(rules.map((r) => r.domain))].sort()) ligne(`Domaine ${d}`, (r) => r.domain === d);
  if (n((r) => r.etat === "sans variable requise")) lignes.push("", `Règles sans variable requise déclarée : ${n((r) => r.etat === "sans variable requise")}.`);

  lignes.push("", "## Urgences et alertes", "", "| Règle | Type | Gravité | État | Variables manquantes |", "|---|---|---|---|---|");
  for (const r of rules.filter((r) => r.kind === "emergency" || r.kind === "alert").sort((a, b) => etats.indexOf(a.etat) - etats.indexOf(b.etat) || a.id.localeCompare(b.id))) {
    lignes.push(`| ${r.id} ${r.title.replace(/\|/g, "/").slice(0, 70)} | ${r.kind} | ${r.severity} | ${r.etat} | ${r.manquantes.map((v) => `\`${v}\``).join(", ") || "—"} |`);
  }

  // Variables qui débloqueraient le plus de règles (à ajouter au dossier en priorité).
  const gain = new Map();
  for (const r of rules) {
    if (r.etat === "complète") continue;
    for (const v of r.manquantes) {
      const g = gain.get(v) ?? { regles: 0, debloque: 0, urgences: 0 };
      g.regles++;
      if (r.manquantes.length === 1) g.debloque++;
      if (r.kind === "emergency" || r.kind === "alert") g.urgences++;
      gain.set(v, g);
    }
  }
  lignes.push("", "## Variables à recueillir en priorité", "",
    "Classement : nombre de règles qu'une variable rendrait complètes à elle seule, puis nombre d'urgences et d'alertes concernées.", "",
    "| Variable | Libellé | Débloque seule | Urgences / alertes | Règles concernées |", "|---|---|---|---|---|");
  for (const [v, g] of [...gain].sort((a, b) => b[1].debloque - a[1].debloque || b[1].urgences - a[1].urgences || b[1].regles - a[1].regles).slice(0, 40)) {
    lignes.push(`| \`${v}\` | ${(byId.get(v)?.label ?? "?").replace(/\|/g, "/")} | ${g.debloque} | ${g.urgences} | ${g.regles} |`);
  }

  lignes.push("", "## Correspondances actuelles", "", "| Variable du moteur | Champ(s) du dossier | Note |", "|---|---|---|");
  for (const c of CORRESPONDANCES) lignes.push(`| \`${c.var}\` | ${c.champs.map((x) => `\`${x}\``).join(", ")} | ${c.note ?? ""} |`);
  for (const s of SIGNES_URGENCE) lignes.push(`| \`${s.id}\` | \`ec_signes_urgence\` | signe d'urgence « ${s.libelle} », réponse horodatée |`);
  for (const s of SITUATIONS_CLINIQUES) lignes.push(`| \`${s.id}\` | \`ec_situations\` | situation clinique « ${s.libelle} », réponse horodatée |`);
  lignes.push("");
  return lignes.join("\n");
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const c = couverture();
  writeFileSync(resolve(root, "docs/moteur-regles/03-couverture-adaptateur.md"), markdown(c));
  const k = (e) => c.rules.filter((r) => r.etat === e).length;
  console.log(`règles ${c.rules.length} : complètes ${k("complète")}, partielles ${k("partielle")}, aucune ${k("aucune")} ; variables ${c.direct.size} directes / ${c.dispo.size} avec dérivées`);
}
