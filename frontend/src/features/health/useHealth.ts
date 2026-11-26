import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export interface Health {
  status: string;
  version: string;
  database: string;
}

export function useHealth() {
  return useQuery({
    queryKey: queryKeys.health,
    queryFn: () => apiFetch<Health>("/health"),
    refetchInterval: 15_000,
    retry: false,
  });
}
