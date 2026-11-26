/** Thin fetch wrapper. All backend errors share one shape: { error: { code, message, details } }. */

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly details: Record<string, unknown>;

  constructor(code: string, message: string, status = 0, details: Record<string, unknown> = {}) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
    this.details = details;
  }
}

interface ErrorBody {
  error?: { code?: unknown; message?: unknown; details?: unknown };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      ...init,
      headers: { Accept: "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("network_error", "Cannot reach the DS Archive backend.");
  }

  if (!response.ok) {
    let body: ErrorBody | undefined;
    try {
      body = (await response.json()) as ErrorBody;
    } catch {
      body = undefined;
    }
    const err = body?.error;
    throw new ApiError(
      typeof err?.code === "string" ? err.code : "http_error",
      typeof err?.message === "string" ? err.message : `Request failed (${response.status}).`,
      response.status,
      isRecord(err?.details) ? err.details : {},
    );
  }

  return (await response.json()) as T;
}
