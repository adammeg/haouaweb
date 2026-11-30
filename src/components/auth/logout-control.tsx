"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";
import { VOICE_SESSION_END_EVENT } from "@/lib/voice/preferences";

export function LogoutControl({ email, name }: { email: string; name: string }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  async function logout() {
    window.dispatchEvent(new Event(VOICE_SESSION_END_EVENT));
    setLoading(true);
    try {
      await fetch("/api/auth/logout", { method: "POST" });
      router.push("/");
      router.refresh();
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
