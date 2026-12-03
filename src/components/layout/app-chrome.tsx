"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import type { NavItem } from "@/components/layout/nav-types";
import { ToolsNavGroups } from "@/components/layout/tools-nav-groups";
import { ServerStatusBanner } from "@/components/layout/server-status-banner";
import {
  Armchair,
  BellRing,
  CalendarDays,
  DatabaseBackup,
  FolderOpen,
  Hospital,
  LayoutDashboard,
  ListTodo,
  PanelLeftClose,
  PanelLeftOpen,
  Save,
  ShieldCheck,
  UserPlus,
} from "lucide-react";
import { MobileBottomNav } from "@/components/layout/mobile-bottom-nav";
import { useCallback, useMemo, useState, useEffect } from "react";
import { useHawaeStore } from "@/stores/hawae-store";
import { UserSwitcher } from "@/components/users/user-switcher";
import { LogoutControl } from "@/components/auth/logout-control";
import { HawaeLogo } from "@/components/brand/hawae-logo";
import { NewPatientModal } from "@/components/patient/new-patient-modal";
import { BackupModal } from "@/components/backup/backup-modal";
import { CommandPalette } from "@/components/layout/command-palette";
import { NotificationBell } from "@/components/layout/notification-bell";
import { useModulesWorkspace } from "@/stores/modules-store";
import { todayIso } from "@/lib/waiting-room/utils";
import { RaccourcisClavier } from "@/components/layout/raccourcis-clavier";

const PRIMARY_NAV: NavItem[] = [
  { href: "/salle-attente", label: "Salle d'attente", icon: Armchair },
  { href: "/agenda", label: "Agenda & RDV", icon: CalendarDays },
  { href: "/dossier", label: "Dossier patiente", icon: FolderOpen },
  { href: "/rappels", label: "Rappels", sub: "Appels aux patientes", icon: BellRing },
  { href: "/a-traiter", label: "À traiter", sub: "Boucles cliniques ouvertes", icon: ListTodo },
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
];
const SECRETARY_HREFS = ["/salle-attente", "/agenda", "/rappels"];
const CLE_RAIL = "hawae:barre-laterale";

/** Entrée de la barre latérale : icône Lucide, libellé (info-bulle en mode rail), pastille éventuelle. */
function SidebarItem({
  item,
  active,
  onClick,
  badge,
}: {
  item: NavItem;
  active: boolean;
  onClick?: () => void;
  badge?: number;
}) {
  const Icon = item.icon;
  return (
    <Link href={item.href} aria-current={active ? "page" : undefined} onClick={onClick} className="ds-item" title={item.label}>
      <Icon aria-hidden />
      <span className="ds-item-label">
        {item.label}
        {item.sub ? <span className="ds-item-sub">{item.sub}</span> : null}
      </span>
      {badge != null && badge > 0 ? <span className="ds-badge">{badge > 99 ? "99+" : badge}</span> : null}
    </Link>
  );
}

export function AppChrome({
  children,
  doctor,
}: {
  children: ReactNode;
  doctor: {
    email: string;
    name: string;
    role: "doctor" | "secretary" | "clinic_admin" | "app_admin";
  };
}) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [newPatientOpen, setNewPatientOpen] = useState(false);
  const [backupOpen, setBackupOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const openNewPatient = useCallback(() => setNewPatientOpen(true), []);
  const saveDraft = useHawaeStore((s) => s.saveDraft);
  const draft = useHawaeStore((s) => s.draft);
  const ws = useModulesWorkspace();
  const waitingBadge = useMemo(() => {
    const today = todayIso();
    return ws.waitingQueue.filter(
      (e) =>
        e.date === today &&
        (e.status === "waiting" || e.status === "in_consult"),
    ).length;
  }, [ws.waitingQueue]);

  const pageTitle = useMemo(() => {
    if (pathname.startsWith("/dossier")) return "Dossier patiente";
    if (pathname.startsWith("/salle-attente")) return "Salle d'attente";
    if (pathname.startsWith("/dashboard")) return "Dashboard";
    if (pathname.startsWith("/agenda")) return "Agenda & RDV";
    if (pathname.startsWith("/rappels")) return "Rappels";
    if (pathname.startsWith("/a-traiter")) return "À traiter";
    if (pathname.startsWith("/assist")) return "Hawae";
    if (pathname.startsWith("/scores")) return "Scores cliniques";
    if (pathname.startsWith("/settings")) return "Paramètres";
    if (pathname.startsWith("/clinic")) return "Clinique";
    if (pathname.startsWith("/admin")) return "Console admin";
    return "HawaeMD";
  }, [pathname]);

  const currentUser = useHawaeStore((s) => {
    const u = s.users.find((x) => x.id === s.currentUserId);
    return u ?? s.users[0];
  });

  const isActive = (href: string) =>
    pathname === href || pathname.startsWith(href + "/");

  const closeMobile = () => setMobileOpen(false);

  // Barre latérale repliée en rail d'icônes (préférence de ce poste, rien n'est envoyé au serveur).
  const [rail, setRail] = useState(false);
  useEffect(() => {
    try {
      setRail(localStorage.getItem(CLE_RAIL) === "rail");
    } catch {
      /* stockage indisponible : barre dépliée */
    }
  }, []);
  const basculerRail = () =>
    setRail((r) => {
      try {
        localStorage.setItem(CLE_RAIL, r ? "deplie" : "rail");
      } catch {
        /* préférence non mémorisée */
      }
      return !r;
    });

  useEffect(() => {
    if (!mobileOpen) return;
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") setMobileOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [mobileOpen]);

  return (
    <div className="hawae-app-shell min-h-screen bg-[var(--cream)]" data-sidebar={rail ? "rail" : "deplie"}>
      {mobileOpen ? (
        <button
          type="button"
          aria-label="Fermer le menu"
          className="fixed inset-0 z-[190] !m-0 bg-black/45 backdrop-blur-[2px] sm:hidden"
          onClick={closeMobile}
        />
      ) : null}

      <aside
        className={`ds-sidebar app-sidebar fixed bottom-0 left-0 top-0 z-[200] flex flex-col sm:translate-x-0 ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
        aria-label="Navigation principale"
      >
        <div className="ds-brand">
          <HawaeLogo size={36} rounded="lg" className="shrink-0 ring-1 ring-white/25" />
          <div className="ds-brand-text">
            <strong>HawaeMD</strong>
            <span>Intelligence clinique</span>
          </div>
        </div>

        <nav className="ds-nav hawae-scroll" aria-label="Sections principales">
          <div className="ds-nav-label">Espaces</div>
          {(doctor.role === "secretary" ? PRIMARY_NAV.filter((item) => SECRETARY_HREFS.includes(item.href)) : PRIMARY_NAV).map((item) => (
            <SidebarItem
              key={item.href}
              item={item}
              active={isActive(item.href)}
              onClick={closeMobile}
              badge={item.href === "/salle-attente" && waitingBadge > 0 ? waitingBadge : undefined}
            />
          ))}

          {doctor.role !== "secretary" ? (
            <>
              <div className="ds-nav-label">Outils</div>
              <button
                type="button"
                onClick={() => {
                  setNewPatientOpen(true);
                  closeMobile();
                }}
                className="ds-item"
                title="Nouvelle patiente"
              >
                <UserPlus aria-hidden />
                <span className="ds-item-label">Nouvelle patiente</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  setBackupOpen(true);
                  closeMobile();
                }}
                className="ds-item"
                title="Backup"
              >
                <DatabaseBackup aria-hidden />
                <span className="ds-item-label">Backup</span>
              </button>
              <ToolsNavGroups
                isActive={isActive}
                onNavigate={closeMobile}
                renderItem={({ item, active, onClick }) => <SidebarItem key={item.href} item={item} active={active} onClick={onClick} />}
              />
            </>
          ) : null}

          {doctor.role === "clinic_admin" || doctor.role === "app_admin" ? (
            <>
              <div className="ds-nav-label">Administration</div>
              {doctor.role === "clinic_admin" ? (
                <SidebarItem item={{ href: "/clinic", label: "Clinique", sub: "Équipe & médecins", icon: Hospital }} active={isActive("/clinic")} onClick={closeMobile} />
              ) : null}
              {doctor.role === "app_admin" ? (
                <SidebarItem item={{ href: "/admin", label: "Console admin", sub: "Plateforme", icon: ShieldCheck }} active={isActive("/admin")} onClick={closeMobile} />
              ) : null}
            </>
          ) : null}
        </nav>

        <div className="ds-sidebar-foot">
          <button
            type="button"
            className="ds-collapse"
            onClick={basculerRail}
            aria-pressed={rail}
            title={rail ? "Déplier la barre latérale" : "Replier la barre latérale"}
          >
            {rail ? <PanelLeftOpen aria-hidden /> : <PanelLeftClose aria-hidden />}
            <span className="ds-collapse-label">{rail ? "Déplier" : "Replier"}</span>
          </button>
          <UserSwitcher
            // Sur ordinateur, l'utilisateur du cabinet se choisit dans la barre du haut : le pied ne garde que le compte connecté.
            triggerClassName="flex w-full cursor-pointer items-center gap-3 rounded-[10px] px-2 py-2 text-left hover:bg-white/[0.06] sm:hidden"
            avatar={
              <div
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-xs font-bold text-white shadow-sm"
                style={{ background: currentUser?.color ?? "var(--teal-mid)" }}
              >
                {currentUser?.initials ?? "?"}
              </div>
            }
            nameLine={
              <div className="ds-user-name min-w-0 flex-1">
                <div className="truncate text-[13px] font-semibold text-[var(--cream)]">{currentUser?.name ?? "Utilisateur"}</div>
                <div className="text-[11.5px] text-white/55">Utilisateur du cabinet</div>
              </div>
            }
          />
          <LogoutControl email={doctor.email} name={doctor.name} />
        </div>
      </aside>

      <div className="app-main-zone min-h-screen sm:pl-[var(--sidebar-w)]">
        <div className="app-topbar sticky top-0 z-[150]">
          <div className="mx-auto flex h-[var(--topbar-h)] max-w-[var(--content-max)] items-center gap-3 px-4 sm:px-8">
            <button
              type="button"
              className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-[var(--border)] bg-white text-[var(--ink)] shadow-sm sm:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Ouvrir le menu"
            >
              <svg
                width="20"
                height="20"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                aria-hidden
              >
                <path d="M4 6h16M4 12h16M4 18h16" strokeLinecap="round" />
              </svg>
            </button>
            <div className="min-w-0 flex-1">
              <span className="sr-only">{pageTitle}</span>
              <button
                type="button"
                className="search-trigger"
                onClick={() => setSearchOpen(true)}
                aria-haspopup="dialog"
                aria-keyshortcuts="Control+K"
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden>
                  <circle cx="11" cy="11" r="7" />
                  <path d="m20 20-4-4" strokeLinecap="round" />
                </svg>
                <span className="truncate">
                  {doctor.role === "secretary" ? "Rechercher une page" : "Rechercher une patiente"}
                </span>
                <kbd>Ctrl K</kbd>
              </button>
            </div>
            <div className="topbar-actions flex shrink-0 items-center gap-1.5 sm:gap-2">
              <UserSwitcher
                triggerClassName="hidden items-center gap-2 rounded-lg border border-[var(--border)] bg-white px-2 py-1.5 text-left hover:bg-[var(--cream)] sm:inline-flex"
                title="Utilisateur du cabinet : les dossiers sont rangés par utilisateur"
                avatar={
                  <div
                    className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-bold text-white"
                    style={{ background: currentUser?.color ?? "var(--teal-light)" }}
                  >
                    {currentUser?.initials ?? "?"}
                  </div>
                }
                nameLine={
                  <span className="max-w-[100px] truncate text-xs font-semibold text-[var(--ink)]">
                    {currentUser?.name ?? "Utilisateur"}
                  </span>
                }
              />
              <NotificationBell />
              {doctor.role !== "secretary" && draft && pathname.startsWith("/dossier") ? (
              <>
              <button
                type="button"
                onClick={() => saveDraft()}
                className="ds-save hidden sm:inline-flex"
                title="Sauvegarder le dossier en cours (Ctrl+S)"
                aria-keyshortcuts="Control+S"
              >
                <Save aria-hidden />
                Sauvegarder
                <kbd>Ctrl S</kbd>
              </button>
              </>
              ) : null}
            </div>
          </div>
        </div>

        <main
          key={pathname}
          className="hawae-page hawae-page-enter mx-auto min-h-[calc(100vh-var(--topbar-h))] max-w-[var(--content-max)] px-4 pt-6 sm:px-8 sm:pt-7"
        >
          <ServerStatusBanner />
          {children}
        </main>
      </div>

      <MobileBottomNav onOpenMenu={() => setMobileOpen(true)} secretary={doctor.role === "secretary"} />

      <CommandPalette
        open={searchOpen}
        onOpenChange={setSearchOpen}
        secretary={doctor.role === "secretary"}
        onNewPatient={openNewPatient}
      />
      <RaccourcisClavier
        secretaire={doctor.role === "secretary"}
        dossierOuvert={!!draft && pathname.startsWith("/dossier")}
        onSauvegarder={() => saveDraft()}
      />
      <NewPatientModal
        open={newPatientOpen}
        onClose={() => setNewPatientOpen(false)}
      />
      <BackupModal open={backupOpen} onClose={() => setBackupOpen(false)} />
    </div>
  );
}
