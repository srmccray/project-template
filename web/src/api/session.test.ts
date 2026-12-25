import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiFetch, fetchSession, navigation, readCsrfCookie } from "./session";

const fakeFetch = vi.fn<typeof fetch>();

describe("session api", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", fakeFetch);
    vi.spyOn(navigation, "assign").mockImplementation(() => {});
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    fakeFetch.mockReset();
    document.cookie = "csrf_token=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
  });

  it("reads the configured CSRF cookie", () => {
    document.cookie = "csrf_token=csrf-token-123; path=/";
    expect(readCsrfCookie()).toBe("csrf-token-123");
  });

  it("retries once after refreshing on 401", async () => {
    document.cookie = "csrf_token=csrf-token-123; path=/";
    fakeFetch
      .mockResolvedValueOnce(new Response("unauthorized", { status: 401 }))
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ ok: true }), {
          status: 200,
          headers: { "content-type": "application/json" },
        }),
      );

    const payload = await apiFetch<{ ok: boolean }>("/api/v1/healthz");
    expect(payload.ok).toBe(true);
    expect(fakeFetch).toHaveBeenCalledTimes(3);
  });

  it("returns anonymous on 401 and refused on 403 in fetchSession", async () => {
    fakeFetch.mockResolvedValueOnce(new Response("nope", { status: 401 }));
    await expect(fetchSession()).resolves.toEqual({ kind: "anonymous" });

    fakeFetch.mockResolvedValueOnce(new Response("forbidden", { status: 403 }));
    await expect(fetchSession()).resolves.toEqual({ kind: "refused" });
  });
});
