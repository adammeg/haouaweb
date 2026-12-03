/** Export PDF côté client via html2pdf.js (règle v49 : pas de template literals dans le HTML PDF). */

export type PdfExportOptions = {
  filename: string;
  margin?: number | [number, number, number, number];
  orientation?: "portrait" | "landscape";
};

export async function exportElementToPdf(
  element: HTMLElement,
  options: PdfExportOptions,
): Promise<void> {
  const html2pdf = (await import("html2pdf.js")).default;
  const margin = options.margin ?? [10, 10, 10, 10];
  // « pagebreak » est géré par html2pdf.js mais absent de ses types : objet typé à part puis passé tel quel.
  const reglages = {
      margin,
      filename: options.filename,
      image: { type: "jpeg", quality: 0.98 },
      html2canvas: { scale: 2, useCORS: true, logging: false },
      // Pas de coupure au milieu d'une image (schéma, graphique), d'une ligne de tableau ou de la signature
      // (vérification des documents du 03/12/2026 : l'axe du temps du partogramme passait sur la page suivante).
      pagebreak: { mode: ["css", "legacy"], avoid: ["img", "tr", "header", "h3"] },
      jsPDF: {
        unit: "mm",
        format: "a4",
        orientation: options.orientation ?? "portrait",
      },
  };
  await html2pdf()
    .set(reglages as never)
    .from(element)
    .save();
}

/**
 * Bloc à exporter, caché hors de l'écran par un hôte. Le bloc lui-même ne porte aucune position (vérification du
 * 03/12/2026) : html2pdf.js 0.14 recopie le style du bloc ; quand il portait « position: fixed; left: -9999px », la
 * copie restait hors champ, le conteneur photographié faisait 0 px de haut et le PDF sortait blanc.
 */
export function createHiddenPrintRoot(id: string): HTMLDivElement {
  let el = document.getElementById(id) as HTMLDivElement | null;
  if (el) {
    el.innerHTML = "";
    return el;
  }
  const hoteId = id + "-hote";
  let hote = document.getElementById(hoteId);
  if (!hote) {
    hote = document.createElement("div");
    hote.id = hoteId;
    hote.setAttribute("aria-hidden", "true");
    // Largeur de la zone imprimable A4 portrait (210 mm moins 2 × 10 mm de marge), pour la mise en page hors écran.
    hote.style.cssText = "position:fixed;left:-9999px;top:0;width:190mm;z-index:-1;pointer-events:none";
    document.body.appendChild(hote);
  }
  el = document.createElement("div");
  el.id = id;
  el.setAttribute("data-pdf-root", "1");
  // Sans largeur fixe : dans le PDF, le bloc prend la largeur imprimable de la page (texte coupé à droite sinon).
  // Typographie neutre : hérités de la page, « font-feature-settings: ss02 » et la police d'interface décalaient
  // les mots à la capture (espaces irréguliers dans les PDF, vérification du 03/12/2026).
  el.style.cssText =
    "background:#fff;color:#1a2e2e;font-family:Arial,Helvetica,sans-serif;font-feature-settings:normal;font-variant-ligatures:normal;letter-spacing:normal;word-spacing:normal";
  hote.appendChild(el);
  return el;
}

/** Append nodes built with DOM APIs (no innerHTML from templates). */
export function appendPdfSection(
  root: HTMLElement,
  title: string,
  rows: { label: string; value: string }[],
): void {
  const section = document.createElement("section");
  section.style.cssText = "margin-bottom:16px;font-family:Arial,sans-serif";
  const h = document.createElement("h3");
  h.textContent = title;
  h.style.cssText =
    "font-size:13px;color:#0a5c5c;border-bottom:2px solid #c9a84c;padding-bottom:4px;margin:0 0 8px";
  section.appendChild(h);
  const table = document.createElement("table");
  table.style.cssText = "width:100%;border-collapse:collapse;font-size:11px";
  rows.forEach((r) => {
    const tr = document.createElement("tr");
    const tdL = document.createElement("td");
    tdL.textContent = r.label;
    tdL.style.cssText = "padding:4px 8px;border:1px solid #e5e7eb;width:40%";
    const tdV = document.createElement("td");
    tdV.textContent = r.value || "—";
    tdV.style.cssText = "padding:4px 8px;border:1px solid #e5e7eb";
    tr.appendChild(tdL);
    tr.appendChild(tdV);
    table.appendChild(tr);
  });
  section.appendChild(table);
  root.appendChild(section);
}
