import {
  Baby,
  Bed,
  CalendarDays,
  Camera,
  Circle,
  CircleCheck,
  CircleDashed,
  CircleDot,
  CircleQuestionMark,
  ClipboardList,
  Dna,
  Droplet,
  FileText,
  FlaskConical,
  Heart,
  Hospital,
  Landmark,
  Link,
  Mail,
  Microscope,
  Moon,
  NotebookPen,
  OctagonExclamationPoint,
  Pill,
  Pin,
  Radar,
  RefreshCw,
  Repeat,
  Ribbon,
  Scan,
  Scissors,
  Sprout,
  Stethoscope,
  Syringe,
  TriangleExclamationPoint,
  UserRound,
  Virus,
  Zap,
  type LucideIcon,
} from "lucide-react";

/**
 * Icône Lucide correspondant à un emoji d'icône encore présent dans les données (modèles de documents, catégories de
 * rendez-vous, motifs, calendrier…) : les données ne sont pas modifiées, seule leur présentation change (refonte de
 * l'interface). Un emoji inconnu n'affiche rien.
 */
const CORRESPONDANCES: Record<string, LucideIcon> = {
  "🩺": Stethoscope,
  "⚕": Stethoscope,
  "⚠": TriangleExclamationPoint,
  "🟡": TriangleExclamationPoint,
  "⚡": Zap,
  "⚪": CircleDashed,
  "⛔": OctagonExclamationPoint,
  "🚨": OctagonExclamationPoint,
  "🔴": OctagonExclamationPoint,
  "✅": CircleCheck,
  "✓": CircleCheck,
  "🟢": CircleCheck,
  "❓": CircleQuestionMark,
  "⭕": Circle,
  "🌙": Moon,
  "🌱": Sprout,
  "🎗": Ribbon,
  "🏛": Landmark,
  "🏥": Hospital,
  "👨": UserRound,
  "👶": Baby,
  "🤰": Heart,
  "💉": Syringe,
  "💊": Pill,
  "📄": FileText,
  "📅": CalendarDays,
  "📋": ClipboardList,
  "📌": Pin,
  "📝": NotebookPen,
  "📨": Mail,
  "📷": Camera,
  "🔁": Repeat,
  "🔄": RefreshCw,
  "🔊": Radar,
  "🔗": Link,
  "🔪": Scissors,
  "🔬": Microscope,
  "🔵": CircleDot,
  "🛏": Bed,
  "🦠": Virus,
  "🧪": FlaskConical,
  "🧬": Dna,
  "🩸": Droplet,
  "🪞": Scan,
};

/** Retire le sélecteur de variante (U+FE0F) pour retrouver l'emoji de base. */
const base = (e: string) => e.replace(/️/g, "").trim();

export function iconeDeEmoji(e?: string | null): LucideIcon | null {
  return e ? CORRESPONDANCES[base(e)] ?? null : null;
}

export function IconeEmoji({ e, className = "ds-ico" }: { e?: string | null; className?: string }) {
  const Icone = iconeDeEmoji(e);
  return Icone ? <Icone className={className} aria-hidden /> : null;
}
