import { Library } from "lucide-react";

import { PlaceholderPage } from "@/components/PlaceholderPage";

export function LibraryPage() {
  return (
    <PlaceholderPage
      title="My Library"
      description="A grid of cover art with search, filters and sorting, plus a page for every game."
      milestone="Milestone 5"
      icon={Library}
    />
  );
}
