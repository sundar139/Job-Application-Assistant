import { ApiClientError, type RequestOptions, type UploadPayload } from "../types/api";

const FALLBACK_BACKEND_URL = "http://127.0.0.1:8000";

export function resolveBackendUrl(): string {
  const url = (import.meta.env.VITE_BACKEND_URL as string | undefined)?.trim();
  if (!url) {
    throw new ApiClientError(
      "missing_backend_url",
      "VITE_BACKEND_URL is missing. Configure apps/desktop/.env.",
    );
  }
  return url.replace(/\/$/, "");
}

export function buildApiUrl(path: string): string {
  const base = resolveBackendUrl();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${base}${normalizedPath}`;
}

async function parseErrorResponse(response: Response): Promise<unknown> {
  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.text();
}

export async function requestJson<TResponse>(
  path: string,
  options: RequestOptions = {},
): Promise<TResponse> {
  const { method = "GET", body, signal } = options;
  const response = await fetch(buildApiUrl(path), {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  }).catch((error: unknown) => {
    throw new ApiClientError(
      "network_unavailable",
      "Unable to reach backend service.",
      null,
      error,
    );
  });

  if (!response.ok) {
    const detail = await parseErrorResponse(response);
    if (response.status >= 400 && response.status < 500) {
      throw new ApiClientError("validation_error", "Backend rejected the request.", response.status, detail);
    }
    throw new ApiClientError("server_error", "Backend returned a server error.", response.status, detail);
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  return (await response.json()) as TResponse;
}

export async function requestUpload<TResponse>(
  path: string,
  payload: UploadPayload,
  signal?: AbortSignal,
): Promise<TResponse> {
  const data = new FormData();
  data.append("file", payload.file);

  Object.entries(payload.fields ?? {}).forEach(([key, value]) => {
    if (value !== undefined) {
      data.append(key, value);
    }
  });

  const response = await fetch(buildApiUrl(path), {
    method: "POST",
    body: data,
    signal,
  }).catch((error: unknown) => {
    throw new ApiClientError(
      "network_unavailable",
      "Unable to reach backend service.",
      null,
      error,
    );
  });

  if (!response.ok) {
    const detail = await parseErrorResponse(response);
    if (response.status >= 400 && response.status < 500) {
      throw new ApiClientError("validation_error", "Backend rejected file upload.", response.status, detail);
    }
    throw new ApiClientError("server_error", "Backend upload failed.", response.status, detail);
  }

  return (await response.json()) as TResponse;
}

export function describeApiError(error: unknown): string {
  if (error instanceof ApiClientError) {
    switch (error.kind) {
      case "missing_backend_url":
        return "Backend URL is not configured. Set VITE_BACKEND_URL in apps/desktop/.env.";
      case "network_unavailable":
        return "Cannot reach the backend service. Is it running at the configured URL?";
      case "validation_error":
        return `The backend rejected the request${error.status ? ` (${error.status})` : ""}. Check the inputs and try again.`;
      case "server_error":
        return `The backend reported an error${error.status ? ` (${error.status})` : ""}. See backend logs for details.`;
      default:
        return error.message;
    }
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "An unexpected error occurred.";
}

export const backendUrl = () => {
  try {
    return resolveBackendUrl();
  } catch {
    return FALLBACK_BACKEND_URL;
  }
};
