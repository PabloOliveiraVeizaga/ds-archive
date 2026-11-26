import { cn } from "@/lib/utils";

import { useHealth } from "./useHealth";

/** Small connection indicator for the sidebar. Device state joins it in Milestone 3. */
export function StatusChip() {
  const { data, isPending, isError } = useHealth();

  const state = isPending ? "connecting" : isError ? "offline" : "online";
  const label = {
    connecting: "Connecting…",
    online: "Backend online",
    offline: "Backend offline",
  }[state];

  return (
    <div
      role="status"
      aria-live="polite"
      title={data ? `Version ${data.version}` : undefined}
      className="flex items-center gap-2 rounded-md border bg-card/50 px-3 py-2 text-xs text-muted-foreground"
    >
      <span
        aria-hidden="true"
        className={cn(
          "size-2 rounded-full",
          state === "online" && "bg-success",
          state === "offline" && "bg-destructive",
          state === "connecting" && "animate-pulse bg-muted-foreground",
        )}
      />
      {label}
    </div>
  );
}
