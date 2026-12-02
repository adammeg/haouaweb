import { CertificatsClient } from "@/components/certificats/certificats-client";
import { DocumentsHub } from "@/components/documents/documents-hub";
import "@/styles/documents.css";

export const metadata = { title: "Certificats — HawaeMD" };

export default function CertificatsPage() {
  return (
    <div className="space-y-8">
      {/* Un seul parcours (audit UX du 02/12/2026) : titre en haut, modèles, puis certificat libre. */}
      <header className="border-b border-[var(--border)] pb-6">
        <h1 className="font-display text-2xl font-bold">Certificats médicaux</h1>
        <p className="mt-2 text-sm text-[var(--muted)]">
          Choisissez un modèle ci-dessous, ou rédigez un certificat libre en bas de page.
        </p>
      </header>
      <DocumentsHub />
      <section aria-labelledby="certificat-libre" className="space-y-4">
        <h2 id="certificat-libre" className="font-display text-lg font-bold">
          Certificat libre
        </h2>
        <CertificatsClient embedded />
      </section>
    </div>
  );
}
