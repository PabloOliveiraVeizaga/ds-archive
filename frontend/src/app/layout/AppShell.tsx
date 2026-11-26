import { Menu, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Outlet, useLocation } from "react-router";

import { Button } from "@/components/ui/button";

import { Sidebar } from "./Sidebar";

/** Fixed sidebar from lg up; below that it becomes a drawer opened from a top bar. */
export function AppShell() {
  const { pathname } = useLocation();
  // The drawer is "open" only for the route it was opened on, so any navigation closes it
  // without an effect.
  const [openAt, setOpenAt] = useState<string | null>(null);
  const drawerOpen = openAt === pathname;
  const closeDrawer = () => setOpenAt(null);

  useEffect(() => {
    if (!drawerOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpenAt(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [drawerOpen]);

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[16rem_1fr]">
      <aside className="sticky top-0 hidden h-screen border-r bg-sidebar lg:block">
        <Sidebar />
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="sticky top-0 z-30 flex items-center gap-3 border-b bg-background/90 px-4 py-2 backdrop-blur lg:hidden">
          <Button
            variant="ghost"
            size="icon"
            aria-label="Open navigation"
            aria-expanded={drawerOpen}
            aria-controls="mobile-drawer"
            onClick={() => setOpenAt(pathname)}
          >
            <Menu />
          </Button>
          <span className="font-semibold tracking-tight">DS Archive</span>
        </header>

        {drawerOpen && (
          <div className="fixed inset-0 z-40 lg:hidden">
            <div
              className="absolute inset-0 bg-black/60"
              aria-hidden="true"
              onClick={closeDrawer}
            />
            <aside
              id="mobile-drawer"
              aria-label="Navigation drawer"
              className="absolute inset-y-0 left-0 w-64 border-r bg-sidebar shadow-xl"
            >
              <Button
                variant="ghost"
                size="icon"
                aria-label="Close navigation"
                className="absolute top-2 right-2"
                onClick={closeDrawer}
              >
                <X />
              </Button>
              <Sidebar onNavigate={closeDrawer} />
            </aside>
          </div>
        )}

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
