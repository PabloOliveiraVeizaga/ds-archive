import type { LucideIcon } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface PlaceholderPageProps {
  title: string;
  description: string;
  milestone: string;
  icon: LucideIcon;
}

/** Stand-in for pages that arrive in later milestones. */
export function PlaceholderPage({ title, description, milestone, icon: Icon }: PlaceholderPageProps) {
  return (
    <section className="mx-auto max-w-3xl">
      <h1 className="mb-6 text-2xl font-semibold tracking-tight">{title}</h1>
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <Icon className="size-5 text-primary" aria-hidden="true" />
            <CardTitle>Coming soon</CardTitle>
            <Badge variant="secondary">{milestone}</Badge>
          </div>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
      </Card>
    </section>
  );
}
