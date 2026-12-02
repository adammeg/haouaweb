"use client";

import { useRef, useState } from "react";
import Image from "next/image";
import { useModulesStore, useModulesWorkspace } from "@/stores/modules-store";
import {
  downloadCabinetBackup,
  importCabinetBackup,
} from "@/lib/backup/cabinet-backup";
import { FileText } from "lucide-react";

export function DocumentsClient({
  embedded = false,
  patientId,
}: {
  embedded?: boolean;
  patientId?: string;
} = {}) {
  const ws = useModulesWorkspace();
  const addDocument = useModulesStore((s) => s.addDocument);
  const deleteDocument = useModulesStore((s) => s.deleteDocument);
  const fileRef = useRef<HTMLInputElement>(null);
  const [importMsg, setImportMsg] = useState<string | null>(null);

  function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      addDocument({
        patientId,
        name: file.name,
        category: "scan",
        mimeType: file.type || "application/octet-stream",
        dataUrl: String(reader.result),
      });
    };
    reader.readAsDataURL(file);
    e.target.value = "";
  }

  function exportBackup() {
    downloadCabinetBackup();
  }

  function onImportJson(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(String(reader.result));
        importCabinetBackup(data, (m) => setImportMsg(m));
      } catch {
        setImportMsg("Fichier JSON invalide.");
      }
    };
    reader.readAsText(file);
    e.target.value = "";
  }

  return (
    <div className={embedded ? "space-y-6" : "space-y-8"}>
      {!embedded ? (
        <header className="border-b border-[var(--border)] pb-6">
          <h1 className="font-display text-2xl font-bold">Galerie & sauvegarde</h1>
          <p className="mt-2 text-sm text-[var(--muted)]">
            Documents scannés et sauvegarde complète du cabinet (fichier à conserver en lieu sûr).
          </p>
        </header>
      ) : null}

      <section className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() => fileRef.current?.click()}
          className="rounded-xl bg-[var(--teal)] px-4 py-2 text-sm font-semibold text-white"
        >
          Ajouter document
        </button>
        <input ref={fileRef} type="file" className="hidden" onChange={onUpload} />
        {/* Sauvegarde du cabinet : page Documents seulement, pas dans un dossier (audit UX du 02/12/2026). */}
        {!embedded ? (
          <>
            <button
              type="button"
              onClick={exportBackup}
              className="rounded-xl border px-4 py-2 text-sm font-semibold"
            >
              Exporter la sauvegarde
            </button>
            <label className="cursor-pointer rounded-xl border px-4 py-2 text-sm font-semibold">
              Importer une sauvegarde
              <input type="file" accept=".json" className="hidden" onChange={onImportJson} />
            </label>
          </>
        ) : null}
        {ws.lastBackupAt ? (
          <span className="self-center text-xs text-[var(--muted)]">
            Dernier backup :{" "}
            {new Date(ws.lastBackupAt).toLocaleString("fr-FR")}
          </span>
        ) : null}
        {importMsg ? (
          <span className="self-center text-xs font-semibold text-[var(--accent-texte)]">
            {importMsg}
          </span>
        ) : null}
      </section>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {ws.documents
          .filter((d) => !patientId || d.patientId === patientId)
          .map((d) => (
          <figure
            key={d.id}
            className="overflow-hidden rounded-2xl border bg-white shadow-sm"
          >
            {d.mimeType.startsWith("image/") ? (
              <div className="relative h-40 w-full">
                <Image
                  src={d.dataUrl}
                  alt={d.name}
                  fill
                  unoptimized
                  className="object-cover"
                />
              </div>
            ) : (
              <div className="flex h-40 items-center justify-center bg-[var(--cream)] text-4xl">
                <FileText className="h-10 w-10 text-[var(--teal-light)]" aria-hidden />
              </div>
            )}
            <figcaption className="flex items-center justify-between gap-2 p-3 text-xs">
              <span className="truncate font-medium">{d.name}</span>
              <button
                type="button"
                className="text-[var(--danger-texte)]"
                onClick={() => deleteDocument(d.id)}
              >
                ×
              </button>
            </figcaption>
          </figure>
          ))}
      </div>
    </div>
  );
}
