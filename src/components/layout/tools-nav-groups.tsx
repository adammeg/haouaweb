"use client";

import { useMemo, useState, type ReactNode } from "react";
import type { NavItem } from "./nav-types";
import { Activity, BookOpen, Calculator, FileCheck, Files, ScanLine, Settings, Sparkles, TrendingUp } from "lucide-react";

export const TOOL_GROUPS: { id: string; label: string; items: NavItem[] }[] = [
  {
    id: "clinique",
    label: "Clinique",
    items: [
      { href: "/assist", label: "Hawae Assist", sub: "Scores et analyse IA", icon: Sparkles },
      { href: "/scores", label: "Scores cliniques", sub: "Bishop, Manning…", icon: Calculator },
      // Grossesse avant travail ; les outils d'appui (écho, protocoles) ensuite.
      { href: "/courbes", label: "Courbes croissance", sub: "INTERGROWTH-21st", icon: TrendingUp },
      { href: "/partogramme", label: "Partogramme", sub: "Travail & dilatation", icon: Activity },
      { href: "/bridge", label: "Bridge écho", sub: "DICOM SR & OCR", icon: ScanLine },
      { href: "/protocoles", label: "Protocoles", sub: "Fiches procédurales", icon: BookOpen },
    ],
  },
  {
    id: "archives",
    label: "Archives",
    items: [
      { href: "/documents", label: "Documents", sub: "Galerie & sauvegarde", icon: Files },
      { href: "/certificats", label: "Certificats", sub: "PDF médicaux", icon: FileCheck },
      { href: "/settings", label: "Paramètres", sub: "Profil & préférences", icon: Settings },
    ],
  },
];

export function ToolsNavGroups({
  isActive,
  onNavigate,
  renderItem,
}: {
  isActive: (href: string) => boolean;
  onNavigate?: () => void;
  renderItem: (props: {
    item: NavItem;
    active: boolean;
    onClick?: () => void;
  }) => ReactNode;
}) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState<Record<string, boolean>>({
    clinique: true,
    archives: true,
  });

  const filtered = useMemo(() => {
    const t = query.trim().toLowerCase();
    if (!t) return TOOL_GROUPS;
    return TOOL_GROUPS.map((g) => ({
      ...g,
      items: g.items.filter(
        (i) =>
          i.label.toLowerCase().includes(t) ||
          (i.sub?.toLowerCase().includes(t) ?? false),
      ),
    })).filter((g) => g.items.length > 0);
  }, [query]);

  return (
    <>
      <div className="ds-tools-search px-1 pb-2">
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Rechercher un outil…"
          className="w-full rounded-lg border border-white/15 bg-white/10 px-3 py-2 text-xs text-white placeholder:text-white/70 focus:border-white/30 focus:outline-none focus:ring-2 focus:ring-white/15"
          aria-label="Rechercher dans les outils"
        />
      </div>
      {filtered.map((group) => {
        const expanded = open[group.id] ?? true;
        return (
          <div key={group.id} className="mb-1">
            <button
              type="button"
              onClick={() =>
                setOpen((s) => ({ ...s, [group.id]: !expanded }))
              }
              className="ds-nav-label ds-group-toggle flex w-[calc(100%-20px)] items-center justify-between text-left hover:text-white"
              aria-expanded={expanded}
            >
              {group.label}
              <span className="text-white/70">{expanded ? "−" : "+"}</span>
            </button>
            {expanded
              ? group.items.map((item) =>
                  renderItem({
                    item,
                    active: isActive(item.href),
                    onClick: onNavigate,
                  }),
                )
              : null}
          </div>
        );
      })}
      {query && filtered.length === 0 ? (
        <p className="px-3 py-2 text-xs text-white/70">Aucun outil trouvé.</p>
      ) : null}
    </>
  );
}
