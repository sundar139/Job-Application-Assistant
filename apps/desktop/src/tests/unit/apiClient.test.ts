import { beforeEach, describe, expect, it, vi } from "vitest";

import { ApiClientError, type UploadPayload } from "../../types/api";
import { buildApiUrl, requestJson, requestUpload } from "../../services/apiClient";

const originalFetch = global.fetch;

function mockResponse(status: number, body: unknown, contentType = "application/json"): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": contentType },
  });
}

describe("apiClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubEnv("VITE_BACKEND_URL", "http://127.0.0.1:8000");
  });

  it("builds expected API URL", () => {
    expect(buildApiUrl("/api/chats")).toBe("http://127.0.0.1:8000/api/chats");
  });

  it("handles JSON response", async () => {
    vi.spyOn(global, "fetch").mockResolvedValueOnce(mockResponse(200, { ok: true }));
    await expect(requestJson<{ ok: boolean }>("/api/health")).resolves.toEqual({ ok: true });
  });

  it("handles validation error", async () => {
    vi.spyOn(global, "fetch").mockResolvedValueOnce(mockResponse(422, { detail: "invalid" }));
    await expect(requestJson("/api/chats", { method: "POST", body: {} })).rejects.toMatchObject({
      kind: "validation_error",
      status: 422,
    });
  });

  it("supports abort signal passthrough", async () => {
    const abort = new AbortController();
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(mockResponse(200, { ok: true }));
    await requestJson("/api/health", { signal: abort.signal });
    expect(fetchSpy).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/health",
      expect.objectContaining({ signal: abort.signal }),
    );
  });

  it("uses FormData for uploads", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(mockResponse(200, { uploaded: true }));
    const file = new File(["content"], "resume.md", { type: "text/markdown" });
    const payload: UploadPayload = { file, fields: { document_kind: "resume" } };

    await requestUpload("/api/chats/1/documents", payload);

    const requestInit = fetchSpy.mock.calls[0]?.[1] as RequestInit;
    expect(requestInit.body).toBeInstanceOf(FormData);
  });
});

afterAll(() => {
  global.fetch = originalFetch;
});
