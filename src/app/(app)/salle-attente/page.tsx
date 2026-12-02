import { SalleAttenteClient } from "@/components/salle-attente/salle-attente-client";
import "@/styles/waiting-room.css";

export const metadata = { title: "Salle d'attente — HawaeMD" };

export default function SalleAttentePage() {
  return <SalleAttenteClient />;
}
