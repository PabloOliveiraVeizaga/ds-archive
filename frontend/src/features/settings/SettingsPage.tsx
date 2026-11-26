import { Settings } from "lucide-react";

import { PlaceholderPage } from "@/components/PlaceholderPage";

export function SettingsPage() {
  return (
    <PlaceholderPage
      title="Settings"
      description="Sources, ignore rules, metadata providers and the data directory."
      milestone="Milestone 8"
      icon={Settings}
    />
  );
}
