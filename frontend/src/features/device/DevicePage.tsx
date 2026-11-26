import { Usb } from "lucide-react";

import { PlaceholderPage } from "@/components/PlaceholderPage";

export function DevicePage() {
  return (
    <PlaceholderPage
      title="Device"
      description="DSpico connection state, scanning and scan history."
      milestone="Milestone 3"
      icon={Usb}
    />
  );
}
