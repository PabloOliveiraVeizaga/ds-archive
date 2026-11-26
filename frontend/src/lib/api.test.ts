import { describe, expect, it, vi } from "vitest";

import { ApiError, apiFetch } from "./api";

function stubFetch(impl: (input: RequestInfo | URL) => Promise<Response>) {
  const fn = vi.fn(impl);
  vi.stubGlobal("fetch", fn);
  return fn;
}

describe("apiFetch", () => {
  it("prefixes /api and returns parsed JSON", async () => {
    const fetchMock = stubFetch(async () => Response.json({ status: "ok" }));
    await expect(apiFetch<{ status: string }>("/health")).resolves.toEqual({ status: "ok" });
    expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/health");
  });

  it("turns the standard error shape into an ApiError", async () => {
    stubFetch(async () =>
      Response.json(
        { error: { code: "conflict", message: "Already exists.", details: { id: 3 } } },
        { status: 409 },
      ),
    );
    const err = await apiFetch("/games").catch((e: unknown) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err).toMatchObject({
      code: "conflict",
      message: "Already exists.",
      status: 409,
      details: { id: 3 },
    });
  });

  it("falls back to http_error when the body is not the standard shape", async () => {
    stubFetch(async () => new Response("<html>bad gateway</html>", { status: 502 }));
    await expect(apiFetch("/health")).rejects.toMatchObject({ code: "http_error", status: 502 });
  });

  it("reports an unreachable backend as network_error", async () => {
    stubFetch(async () => {
      throw new TypeError("Failed to fetch");
    });
    await expect(apiFetch("/health")).rejects.toMatchObject({ code: "network_error" });
  });
});
