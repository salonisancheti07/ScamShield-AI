import { describe, expect, it, vi, afterEach } from "vitest";
import { analyzeText, getMetrics } from "./api";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("API service", () => {
  it("returns backend data for a successful analysis", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ok: true,
          data: { risk_score: 42, risk_level: "Medium" },
        }),
      }),
    );

    await expect(analyzeText("sms", "Verify your KYC")).resolves.toMatchObject({
      risk_score: 42,
      risk_level: "Medium",
    });
  });

  it("returns the backend error message for API failures", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          ok: false,
          error: { message: "The SMS analysis could not be completed." },
        }),
      }),
    );

    await expect(analyzeText("sms", "test")).rejects.toThrow(
      "The SMS analysis could not be completed.",
    );
  });

  it("passes pending evaluation status through rather than fabricating metrics", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ok: true,
          data: {
            sms: { status: "pending", reason: "Evaluation has not been executed." },
            url: { status: "pending", reason: "Evaluation has not been executed." },
          },
        }),
      }),
    );

    await expect(getMetrics()).resolves.toMatchObject({
      sms: { status: "pending" },
      url: { status: "pending" },
    });
  });
});
