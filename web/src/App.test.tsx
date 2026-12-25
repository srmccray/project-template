import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { navigation } from "./api/session";

const fakeFetch = vi.fn<typeof fetch>();

describe("App shell", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", fakeFetch);
    vi.spyOn(navigation, "assign").mockImplementation(() => {});
  });

  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    fakeFetch.mockReset();
  });

  it("renders authenticated workspace banner and identity", async () => {
    fakeFetch
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            sub: "user-1",
            email: "owner@example.com",
            roles: ["owner"],
            ws_id: null,
            perms: [],
          }),
          { status: 200, headers: { "content-type": "application/json" } },
        ),
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            status: "ok",
            version: "0.1.0",
            environment: "test",
            auth_mode: "owner-private",
            database: "sqlite",
          }),
          { status: 200, headers: { "content-type": "application/json" } },
        ),
      );

    render(<App />);

    expect(await screen.findByText(/Project Template/i)).toBeInTheDocument();
    expect(await screen.findByText(/owner@example\.com/i)).toBeInTheDocument();
    expect(await screen.findByText(/API 0\.1\.0/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /sign out/i }),
    ).toBeInTheDocument();
  });

  it("redirects unauthenticated owner-private visitors to resume", async () => {
    fakeFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "Auth required" }), {
        status: 401,
        headers: { "content-type": "application/json" },
      }),
    );

    render(<App />);

    await vi.waitFor(() => {
      expect(navigation.assign).toHaveBeenCalledWith(
        expect.stringContaining("/api/v1/auth/resume?return_to="),
      );
    });
  });
});
