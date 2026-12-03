"use client";

import { useState } from "react";
import { LogOut } from "lucide-react";
import { VOICE_SESSION_END_EVENT } from "@/lib/voice/preferences";
import { useHawaeStore } from "@/stores/hawae-store";
import { effacerCopiesLocales, toutEnregistrer } from "@/lib/storage/logout-cleanup";

/** Range le brouillon du dossier ouvert dans le store, pour qu'il parte avec l'envoi au serveur. */
function rangerBrouillon() {
  const s = useHawaeStore.getState();
  if (s.draft && s.currentPatientId && s.currentUserId && s.patientsByUser[s.currentUserId]?.[s.currentPatientId] !== s.draft) {
    s.saveDraft();
  }
}

export function LogoutControl({ email, name }: { email: string; name: string }) {
  const [loading, setLoading] = useState(false);

  async function logout() {
    window.dispatchEvent(new Event(VOICE_SESSION_END_EVENT));
    setLoading(true);
    try {
      rangerBrouillon();
      const doctorId = window.__HAWAE_DOCTOR_ID__;
      // Les copies locales ne sont effacées que si le serveur a tout confirmé : sinon, on prévient et on les garde.
      const enregistre = await toutEnregistrer();
      if (
        !enregistre &&
        !window.confirm(
          "Le serveur n'a pas confirmé l'enregistrement de vos dernières données.\n\nSe déconnecter quand même ? Elles resteront sur cet appareil et seront envoyées à votre prochaine connexion.",
        )
      ) {
        return;
      }
      await fetch("/api/auth/logout", { method: "POST" });
      if (enregistre) effacerCopiesLocales(doctorId);
      // Rechargement complet : les données ne restent pas en mémoire dans l'onglet.
      window.location.assign("/");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="ds-account">
      <div className="ds-account-text">
        <span className="ds-account-label">Compte</span>
        <span className="truncate">{name}</span>
        <span className="truncate ds-account-mail">{email}</span>
      </div>
      <button type="button" onClick={logout} disabled={loading} className="ds-logout" title="Déconnexion" aria-label="Déconnexion">
        <LogOut aria-hidden />
        <span className="ds-logout-label">{loading ? "Déconnexion…" : "Déconnexion"}</span>
      </button>
    </div>
  );
}
