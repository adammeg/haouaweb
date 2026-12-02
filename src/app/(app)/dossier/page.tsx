import { Suspense } from "react";
import { DossierWorkspace } from "@/components/dossier/dossier-workspace";
import "@/styles/dossier.css";

export const metadata = { title: "Dossier patiente — HawaeMD" };

export default function DossierPage() {
  return (
    <Suspense
      fallback={
        <div className="p-8 text-sm text-[var(--muted)]">Chargement dossier…</div>
      }
    >
      <DossierWorkspace />
    </Suspense>
  );
}
