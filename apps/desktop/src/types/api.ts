export type ApiErrorKind =
  | "missing_backend_url"
  | "network_unavailable"
  | "validation_error"
  | "server_error";

export type ApiErrorDetail = {
  message: string;
  detail?: unknown;
};

export class ApiClientError extends Error {
  kind: ApiErrorKind;
  status: number | null;
  detail?: unknown;

  constructor(kind: ApiErrorKind, message: string, status: number | null = null, detail?: unknown) {
    super(message);
    this.name = "ApiClientError";
    this.kind = kind;
    this.status = status;
    this.detail = detail;
  }
}

export type UploadPayload = {
  file: File;
  fields?: Record<string, string | undefined>;
};

export type RequestOptions = {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  signal?: AbortSignal;
};
