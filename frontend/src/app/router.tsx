import { createBrowserRouter, type RouteObject } from "react-router";

import { CollectionsPage } from "@/features/collections/CollectionsPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { DevicePage } from "@/features/device/DevicePage";
import { FavoritesPage } from "@/features/favorites/FavoritesPage";
import { LibraryPage } from "@/features/library/LibraryPage";
import { SettingsPage } from "@/features/settings/SettingsPage";
import { WishlistPage } from "@/features/wishlist/WishlistPage";

import { AppShell } from "./layout/AppShell";
import { NotFoundPage } from "./NotFoundPage";

export const routes: RouteObject[] = [
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true, element: <DashboardPage /> },
      { path: "library", element: <LibraryPage /> },
      { path: "collections", element: <CollectionsPage /> },
      { path: "favorites", element: <FavoritesPage /> },
      { path: "wishlist", element: <WishlistPage /> },
      { path: "device", element: <DevicePage /> },
      { path: "settings", element: <SettingsPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
];

export const createAppRouter = () => createBrowserRouter(routes);
