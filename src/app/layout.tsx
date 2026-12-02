import type { Metadata, Viewport } from "next";
import { IBM_Plex_Sans, IBM_Plex_Sans_Arabic } from "next/font/google";
import "./globals.css";
import "@/styles/ux.css";
import "@/styles/design-system.css";
import "@/styles/assist-poste.css";
import { PwaRegister } from "@/components/pwa/pwa-register";
import { DialogueHote } from "@/components/ui/dialogue";
import { VoiceAssistant } from "@/components/voice/voice-assistant";
import { getSession } from "@/lib/auth/session";
import { ACCENTS } from "@/lib/preferences/accents";

/**
 * Refonte de l'interface : une seule famille, IBM Plex Sans, et sa version arabe dessinée pour l'accompagner.
 * Une seule déclaration : deux déclarations identiques sont fusionnées par Next et --font-body n'était jamais posée
 * (texte en police par défaut du navigateur). --font-body pointe sur --font-display dans design-system.css.
 */
const display = IBM_Plex_Sans({
  subsets: ["latin"],
  variable: "--font-display",
  weight: ["400", "500", "600", "700"],
});

const arabic = IBM_Plex_Sans_Arabic({
  subsets: ["arabic"],
  variable: "--font-arabic",
  weight: ["400", "500", "600"],
});


export const metadata: Metadata = {
  title: "HawaeMD — Intelligence clinique pour la gynéco-obstétrique",
  description:
    "Plateforme de dossiers patientes, consultations, scores cliniques et assistante Hawae pour la gynécologie, l'obstétrique et la fertilité.",
  manifest: "/manifest.webmanifest",
  icons: {
    icon: "/logo.jpeg",
    apple: "/logo.jpeg",
  },
  appleWebApp: { capable: true, title: "HawaeMD" },
};

export const viewport: Viewport = {
  themeColor: "#0A5C5C",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const session = await getSession();
  return (
    <html lang="fr">
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{var p=JSON.parse(localStorage.getItem('hawae-prefs-v1')||'{}');var r=document.documentElement;if(p.theme==='dark')r.setAttribute('data-theme','dark');if(p.accent&&${JSON.stringify(ACCENTS.map((c) => c.value))}.indexOf(String(p.accent).toLowerCase())>-1){r.style.setProperty('--teal',p.accent);r.style.setProperty('--color-teal',p.accent);r.style.setProperty('--teal-light',p.accent);r.style.setProperty('--accent',p.accent);}}catch(e){}})();`,
          }}
        />
      </head>
      <body
        className={`${display.variable} ${arabic.variable} font-sans antialiased`}
      >
        <PwaRegister />
        <DialogueHote />
        {children}
        <VoiceAssistant
          key={session ? `${session.sub}:${session.role}` : "guest"}
          accountId={session?.sub ?? "guest"}
          workspaceDoctorId={session?.doctorId ?? "guest"}
          access={!session ? "sign-in" : session.role === "secretary" ? "restricted" : "enabled"}
        />
      </body>
    </html>
  );
}
