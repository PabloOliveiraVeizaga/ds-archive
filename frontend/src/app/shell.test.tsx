import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { renderApp, stubHealth } from "@/test/renderApp";

describe("app shell", () => {
  it("shows the seven navigation items in the order of the brief", () => {
    stubHealth(true);
    renderApp("/");
    const nav = screen.getByRole("navigation", { name: "Main" });
    const labels = within(nav)
      .getAllByRole("link")
      .map((a) => a.textContent);
    expect(labels).toEqual([
      "Dashboard",
      "My Library",
      "Collections",
      "Favorites",
      "Wishlist",
      "Device",
      "Settings",
    ]);
  });

  it("routes to a placeholder page and marks the link as current", async () => {
    stubHealth(true);
    renderApp("/");
    await userEvent.click(screen.getByRole("link", { name: "My Library" }));
    expect(await screen.findByRole("heading", { name: "My Library", level: 1 })).toBeVisible();
    expect(screen.getByRole("link", { name: "My Library" })).toHaveAttribute(
      "aria-current",
      "page",
    );
    expect(screen.getByRole("link", { name: "Dashboard" })).not.toHaveAttribute("aria-current");
  });

  it("renders a not-found page for unknown routes", () => {
    stubHealth(true);
    renderApp("/does-not-exist");
    expect(screen.getByRole("heading", { name: "Page not found" })).toBeVisible();
  });

  it("opens and closes the mobile drawer with the keyboard", async () => {
    stubHealth(true);
    renderApp("/");
    const open = screen.getByRole("button", { name: "Open navigation" });
    expect(open).toHaveAttribute("aria-expanded", "false");

    await userEvent.click(open);
    expect(open).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByLabelText("Navigation drawer")).toBeInTheDocument();

    await userEvent.keyboard("{Escape}");
    expect(screen.queryByLabelText("Navigation drawer")).not.toBeInTheDocument();
  });
});

describe("backend status chip", () => {
  it("reports the backend as online when /api/health answers", async () => {
    stubHealth(true);
    renderApp("/");
    expect(await screen.findByText("Backend online")).toBeVisible();
  });

  it("reports the backend as offline when it cannot be reached", async () => {
    stubHealth(false);
    renderApp("/");
    expect(await screen.findByText("Backend offline")).toBeVisible();
  });
});
