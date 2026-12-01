"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Armchair, CalendarDays, FolderOpen, Menu } from "lucide-react";

function NavIcon({
  children,
  active,
}: {
  children: React.ReactNode;
  active: boolean;
}) {
  return (
    <span
      className={`flex h-9 w-9 items-center justify-center rounded-xl transition-colors ${
        active
          ? "bg-[var(--teal)] text-white"
          : "text-[var(--muted)]"
      }`}
    >
      {children}
    </span>
  );
}

const ITEMS = [
  { href: "/salle-attente", label: "Attente", icon: Armchair },
  { href: "/agenda", label: "Agenda", icon: CalendarDays },
  { href: "/dossier", label: "Dossier", icon: FolderOpen },
] as const;

export function MobileBottomNav({ onOpenMenu, secretary = false }: { onOpenMenu: () => void; secretary?: boolean }) {
  const pathname = usePathname();
  const isActive = (href: string) =>
    pathname === href || pathname.startsWith(href + "/");

  return (
    <nav
      className="fixed bottom-0 left-0 right-0 z-[180] border-t border-[var(--border)] bg-white/95 px-2 pt-1 shadow-[0_-4px_24px_rgba(10,92,92,0.08)] backdrop-blur-lg sm:hidden"
      style={{ paddingBottom: "max(0.35rem, env(safe-area-inset-bottom, 0px))" }}
      aria-label="Navigation rapide"
    >
      <div className="mx-auto flex max-w-lg items-stretch justify-around overflow-hidden">
        {(secretary ? ITEMS.filter((item) => item.href !== "/dossier") : ITEMS).map(({ href, label, icon: Icon }) => {
          const active = isActive(href);
          return (
            <Link
              key={href}
              href={href}
              aria-current={active ? "page" : undefined}
              className="flex min-h-[var(--bottom-nav-h)] min-w-0 flex-1 flex-col items-center justify-center gap-0.5 px-1 py-1"
            >
              <NavIcon active={active}>
                <Icon className="h-5 w-5" aria-hidden />
              </NavIcon>
              <span
                className={`text-xs font-semibold ${active ? "text-[var(--accent-texte)]" : "text-[var(--muted)]"}`}
              >
                {label}
              </span>
            </Link>
          );
        })}
        <button
          type="button"
          onClick={onOpenMenu}
          className="flex min-h-[var(--bottom-nav-h)] min-w-0 flex-1 flex-col items-center justify-center gap-0.5 px-1 py-1"
          aria-label="Ouvrir le menu complet"
        >
          <NavIcon active={false}>
            <Menu className="h-5 w-5" aria-hidden />
          </NavIcon>
          <span className="text-xs font-semibold text-[var(--muted)]">Menu</span>
        </button>
      </div>
    </nav>
  );
}
