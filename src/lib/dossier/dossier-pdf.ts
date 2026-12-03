import type { PatientSnapshot, Specialty } from "@/types/domain";
import { SPECIALTY_LABELS } from "@/types/domain";
import type { PractitionerProfile } from "@/types/practitioner";
import { getPatientDisplayName, patientAgeYears } from "@/lib/patient-utils";
import { socleValue } from "@/lib/dossier/socle";
import {
  appendPdfSection,
  createHiddenPrintRoot,
  exportElementToPdf,
} from "@/lib/pdf/html2pdf-export";
import { appendEnTetePraticien, dateCourteFr, dateFr } from "@/lib/print/document-commun";

const ROOT_ID = "hawae-dossier-pdf-root";

type Ligne = { label: string; value: string };

/**
 * Sections du dossier complet, sans ligne vide ni section vide (vérification des documents du 03/12/2026) :
 * allergies, traitements, groupe sanguin et ordonnance en cours ajoutés ; spécialité en clair, dates en français.
 * Fonction pure, testée sans navigateur.
 */
export function sectionsDossierPdf(draft: PatientSnapshot): { titre: string; lignes: Ligne[] }[] {
  const v = (s: string | undefined | null) => (s ?? "").trim();
  const age = patientAgeYears(draft.ddn);
  const biometrie = [draft.t2_bip, draft.t2_pc, draft.t2_ca, draft.t2_lf].map(v);
  const sections: { titre: string; lignes: Ligne[] }[] = [
    {
      titre: "Identité",
      lignes: [
        { label: "Nom", value: [draft.nom, draft.prenom].filter(Boolean).join(" ") },
        { label: "Date de naissance", value: draft.ddn ? `${dateCourteFr(draft.ddn)}${age != null ? ` (${age} ans)` : ""}` : "" },
        { label: "Téléphone", value: v(draft.tel) },
        { label: "Parcours", value: draft.specialite ? SPECIALTY_LABELS[draft.specialite as Specialty] ?? "" : "" },
        { label: "Motif", value: v(draft.motif) },
      ],
    },
    {
      titre: "Sécurité",
      lignes: [
        { label: "Allergies", value: v(draft.allergies) || "Non renseignées" },
        { label: "Traitements en cours", value: v(draft.traitements) },
        { label: "Groupe sanguin", value: v(socleValue(draft, "o_grp")) },
      ],
    },
    {
      titre: "Antécédents",
      lignes: [
        { label: "Médicaux", value: v(draft.atcdMed) },
        { label: "Chirurgicaux", value: v(draft.chir) },
        { label: "Tabac", value: v(draft.tabac) },
      ],
    },
  ];
  if (draft.specialite === "obst") {
    sections.push({
      titre: "Grossesse",
      lignes: [
        { label: "Gestité / parité", value: draft.o_gest || draft.o_par ? `G${draft.o_gest || "0"} P${draft.o_par || "0"}` : "" },
        { label: "DDR", value: dateCourteFr(draft.o_ddr) },
        { label: "Terme", value: v(draft.o_terme) },
        { label: "DPA", value: dateCourteFr(draft.o_dpa) },
        { label: "TA", value: v(draft.o_ta) },
        { label: "Poids", value: draft.o_poids ? `${draft.o_poids} kg` : "" },
      ],
    });
    sections.push({
      titre: "Échographie T2",
      lignes: [
        { label: "Date", value: dateCourteFr(draft.t2_date) },
        { label: "Âge gestationnel", value: v(draft.t2_ag) ? `${v(draft.t2_ag)} SA` : "" },
        { label: "BIP / PC / CA / LF (mm)", value: biometrie.some(Boolean) ? biometrie.map((x) => x || "—").join(" / ") : "" },
        { label: "PFE", value: draft.t2_pfe ? `${draft.t2_pfe} g` : "" },
        { label: "Notes", value: v(draft.t2_notes) },
      ],
    });
  }
  if (draft.specialite === "gyn") {
    sections.push({
      titre: "Gynécologie",
      lignes: [
        { label: "Cycles", value: v(draft.g_cycle) },
        { label: "Régularité", value: v(draft.g_reg) },
        { label: "Antécédents", value: v(draft.g_patho) },
      ],
    });
  }
  if (draft.specialite === "inf") {
    sections.push({
      titre: "PMA / Infertilité",
      lignes: [
        { label: "AMH", value: v(draft.i_amh_ngml ?? draft.bio_amh) },
        { label: "Tentatives de FIV", value: v(draft.i_tentatives_fiv) },
        { label: "Cause", value: v(draft.i_cause_inf) },
      ],
    });
  }
  sections.push({
    titre: "Biologie",
    lignes: [
      { label: "Hb", value: v(draft.bio_hb) },
      { label: "AMH", value: v(draft.bio_amh) },
      { label: "CA-125", value: v(draft.bio_ca125) },
      { label: "Glycémie", value: v(draft.bio_gly) },
    ],
  });
  if (v(draft.ec_conclusion)) sections.push({ titre: "Examen et conclusion", lignes: [{ label: "Conclusion", value: v(draft.ec_conclusion) }] });
  const ordo = (draft.ordonnanceLines ?? []).filter((l) => l.dci?.trim());
  if (ordo.length) {
    sections.push({
      titre: "Ordonnance en cours",
      lignes: ordo.map((l) => ({
        label: [l.dci, l.dose].filter(Boolean).join(" "),
        value: [l.posologie, l.duree, l.boites ? `${l.boites} boîte${l.boites > 1 ? "s" : ""}` : ""].filter(Boolean).join(" · "),
      })),
    });
  }
  return sections
    .map((s) => ({ ...s, lignes: s.lignes.filter((l) => l.value.trim()) }))
    .filter((s) => s.lignes.length);
}

export async function generateDossierCompletPdf(
  draft: PatientSnapshot,
  praticien?: PractitionerProfile,
): Promise<void> {
  const root = createHiddenPrintRoot(ROOT_ID);
  const name = getPatientDisplayName(draft);

  if (praticien) appendEnTetePraticien(root, praticien);

  const header = document.createElement("header");
  header.style.cssText =
    "padding:20px 24px;background:#0a5c5c;color:#fff;font-family:Arial,sans-serif";
  const h1 = document.createElement("h1");
  h1.textContent = "Dossier médical complet";
  h1.style.cssText = "margin:0;font-size:18px";
  const sub = document.createElement("p");
  const parcours = draft.specialite ? SPECIALTY_LABELS[draft.specialite as Specialty] : "";
  sub.textContent = [name, parcours].filter(Boolean).join(" · ");
  sub.style.cssText = "margin:6px 0 0;font-size:12px;opacity:.85";
  header.appendChild(h1);
  header.appendChild(sub);
  root.appendChild(header);

  const body = document.createElement("div");
  body.style.cssText = "padding:20px 24px";
  root.appendChild(body);

  for (const s of sectionsDossierPdf(draft)) appendPdfSection(body, s.titre, s.lignes);

  const footer = document.createElement("footer");
  footer.style.cssText = "padding:12px 24px;font-size:9px;color:#6b7280;font-family:Arial,sans-serif";
  footer.textContent = "Document édité le " + dateFr(new Date()) + " — HawaeMD";
  root.appendChild(footer);

  await exportElementToPdf(root, {
    filename: "dossier-" + (name.replace(/[^\w\s-]/g, "").trim() || "patiente") + ".pdf",
  });
  root.remove();
}
