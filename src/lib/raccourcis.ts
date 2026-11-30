/**
 * Raccourcis clavier de l'interface médecin (phase 4, incrément 6). Règles :
 * - aucune touche seule n'agit pendant la saisie (champ, liste, zone de texte, contenu modifiable) ni quand une fenêtre
 *   modale est ouverte ;
 * - pas de Alt + lettre (réservé au navigateur sous Windows, par exemple Alt+D pour la barre d'adresse) ;
 * - navigation par séquence « g » puis une lettre ; Ctrl+S (ou ⌘S) enregistre le dossier ouvert, même pendant la saisie ;
 * - la secrétaire n'a que les écrans auxquels elle a accès.
 */

export type CommandeDossier = "ordonnance" | "etape-1" | "etape-2" | "etape-3" | "etape-4";
export type ActionRaccourci =
  | { type: "aller"; href: string }
  | { type: "aide" }
  | { type: "sauvegarder" }
  | { type: "dossier"; commande: CommandeDossier };

type Ecran = { lettre: string; href: string; libelle: string; secretaire: boolean };

export const ECRANS: Ecran[] = [
  { lettre: "s", href: "/salle-attente", libelle: "Salle d'attente", secretaire: true },
  { lettre: "a", href: "/agenda", libelle: "Agenda et rendez-vous", secretaire: true },
  { lettre: "r", href: "/rappels", libelle: "Rappels", secretaire: true },
  { lettre: "t", href: "/a-traiter", libelle: "À traiter", secretaire: false },
  { lettre: "d", href: "/dossier", libelle: "Dossiers patientes", secretaire: false },
  { lettre: "c", href: "/scores", libelle: "Scores (calculateurs)", secretaire: false },
  { lettre: "h", href: "/assist", libelle: "Hawae", secretaire: false },
  { lettre: "b", href: "/dashboard", libelle: "Tableau de bord", secretaire: false },
];

export type LigneAide = { touches: string; description: string };

export function aideRaccourcis(secretaire: boolean): { titre: string; lignes: LigneAide[] }[] {
  const ecrans = ECRANS.filter((e) => !secretaire || e.secretaire).map((e) => ({ touches: `g puis ${e.lettre}`, description: e.libelle }));
  const general: LigneAide[] = [
    { touches: "Ctrl+K", description: "Rechercher une patiente ou un outil" },
    { touches: "?", description: "Afficher cette aide" },
  ];
  if (secretaire) return [{ titre: "Général", lignes: general }, { titre: "Aller à", lignes: ecrans }];
  return [
    { titre: "Général", lignes: general },
    { titre: "Aller à", lignes: ecrans },
    {
      titre: "Dans un dossier",
      lignes: [
        { touches: "Ctrl+S", description: "Enregistrer le dossier" },
        { touches: "o", description: "Ouvrir l'ordonnance" },
        { touches: "1 à 4", description: "Étapes : Consultation, Décision, Documents, Suivi" },
        { touches: "← →", description: "Onglet précédent ou suivant (dans la barre d'onglets)" },
      ],
    },
  ];
}

export type Touche = { key: string; ctrl: boolean; meta: boolean; alt: boolean; enSaisie: boolean; modaleOuverte: boolean };
export type Contexte = { secretaire: boolean; dossierOuvert: boolean };

/** Interprète une touche ; `attenteG` indique qu'un « g » vient d'être tapé. */
export function interpreterTouche(t: Touche, ctx: Contexte, attenteG: boolean): { action: ActionRaccourci | null; attenteG: boolean } {
  const k = t.key.toLowerCase();
  if ((t.ctrl || t.meta) && !t.alt && k === "s") {
    return { action: !ctx.secretaire && ctx.dossierOuvert && !t.modaleOuverte ? { type: "sauvegarder" } : null, attenteG: false };
  }
  if (t.ctrl || t.meta || t.alt || t.enSaisie || t.modaleOuverte) return { action: null, attenteG: false };
  if (attenteG) {
    const e = ECRANS.find((x) => x.lettre === k && (!ctx.secretaire || x.secretaire));
    return { action: e ? { type: "aller", href: e.href } : null, attenteG: false };
  }
  if (t.key === "?") return { action: { type: "aide" }, attenteG: false };
  if (k === "g") return { action: null, attenteG: true };
  if (!ctx.secretaire && ctx.dossierOuvert) {
    if (k === "o") return { action: { type: "dossier", commande: "ordonnance" }, attenteG: false };
    if (["1", "2", "3", "4"].includes(k)) return { action: { type: "dossier", commande: `etape-${k}` as CommandeDossier }, attenteG: false };
  }
  return { action: null, attenteG: false };
}

/** Le focus est-il dans une zone de saisie ? (aucune touche seule n'agit alors) */
export function cibleDeSaisie(el: Element | null): boolean {
  if (!el) return false;
  const tag = el.tagName;
  if (tag === "TEXTAREA" || tag === "SELECT") return true;
  if (tag === "INPUT") {
    const type = (el as HTMLInputElement).type;
    return !["checkbox", "radio", "button", "submit", "reset", "range", "color", "file"].includes(type);
  }
  return (el as HTMLElement).isContentEditable === true;
}

export const EVENEMENT_DOSSIER = "hawae:raccourci-dossier";
