import type { ComponentType } from "react";

export type NavItem = {
  href: string;
  label: string;
  sub?: string;
  icon: ComponentType<{ className?: string; "aria-hidden"?: boolean }>;
  emoji?: string;
  soon?: boolean;
};
