import { CourbesClient } from "@/components/courbes/courbes-client";
import "@/styles/growth-curves.css";

export const metadata = { title: "Courbes de croissance — HawaeMD" };

export default function CourbesPage() {
  return <CourbesClient />;
}
