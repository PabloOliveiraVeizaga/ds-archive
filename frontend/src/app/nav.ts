import {
  Gamepad2,
  Heart,
  LayoutDashboard,
  Library,
  type LucideIcon,
  Settings,
  Sparkles,
  Usb,
} from "lucide-react";

export interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
}

/** Order matches the product brief. */
export const NAV_ITEMS: readonly NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/library", label: "My Library", icon: Library },
  { to: "/collections", label: "Collections", icon: Gamepad2 },
  { to: "/favorites", label: "Favorites", icon: Heart },
  { to: "/wishlist", label: "Wishlist", icon: Sparkles },
  { to: "/device", label: "Device", icon: Usb },
  { to: "/settings", label: "Settings", icon: Settings },
];
