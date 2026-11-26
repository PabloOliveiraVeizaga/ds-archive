import { LayoutDashboard } from "lucide-react";

import { PlaceholderPage } from "@/components/PlaceholderPage";

export function DashboardPage() {
  return (
    <PlaceholderPage
      title="Dashboard"
      description="Collection totals and breakdowns by genre, region and year will appear here."
      milestone="Milestone 6"
      icon={LayoutDashboard}
    />
  );
}
