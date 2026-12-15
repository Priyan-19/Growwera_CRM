const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

let accessToken: string | null = null;
let refreshPromise: Promise<string | null> | null = null;
let onUnauthorized: (() => void) | null = null;

export function setAccessToken(token: string | null) {
  accessToken = token;
}

export function getAccessToken(): string | null {
  return accessToken;
}

export function setUnauthorizedHandler(handler: (() => void) | null) {
  onUnauthorized = handler;
}

export function getCsrfToken(): string | null {
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : null;
}

export async function ensureCsrfCookie(): Promise<void> {
  if (!getCsrfToken()) {
    await fetch(`${API_BASE_URL}/auth/csrf/`, { credentials: "include" }).catch(() => null);
  }
}

export class ApiError extends Error {
  status: number;
  details: unknown;

  constructor(status: number, message: string, details?: unknown) {
    super(message);
    this.status = status;
    this.details = details;
  }
}

export async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise) {
    return refreshPromise;
  }
  refreshPromise = (async () => {
    try {
      await ensureCsrfCookie();
      const headers = new Headers({ "Content-Type": "application/json" });
      const csrf = getCsrfToken();
      if (csrf) {
        headers.set("X-CSRFToken", csrf);
      }
      const res = await fetch(`${API_BASE_URL}/auth/refresh/`, {
        method: "POST",
        credentials: "include",
        headers,
        body: JSON.stringify({}),
      });
      if (!res.ok) {
        setAccessToken(null);
        onUnauthorized?.();
        return null;
      }
      const data = (await res.json()) as { access?: string };
      if (!data?.access) {
        setAccessToken(null);
        onUnauthorized?.();
        return null;
      }
      setAccessToken(data.access);
      return data.access;
    } catch {
      return null;
    } finally {
      refreshPromise = null;
    }
  })();
  return refreshPromise;
}

function shouldAttemptRefresh(path: string): boolean {
  return !(
    path.startsWith("/auth/login") ||
    path.startsWith("/auth/refresh") ||
    path.startsWith("/auth/logout") ||
    path.startsWith("/auth/totp/")
  );
}

function buildAuthHeaders(method: string, options: RequestInit): Headers {
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const csrf = getCsrfToken();
    if (csrf) {
      headers.set("X-CSRFToken", csrf);
    }
  }
  return headers;
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const method = (options.method ?? "GET").toUpperCase();
  let response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    credentials: "include",
    headers: buildAuthHeaders(method, options),
  });

  if (response.status === 401 && accessToken && shouldAttemptRefresh(path)) {
    const nextToken = await refreshAccessToken();
    if (nextToken) {
      response = await fetch(`${API_BASE_URL}${path}`, {
        ...options,
        credentials: "include",
        headers: buildAuthHeaders(method, options),
      });
    }
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const rawDetails = data?.error?.details;
    const msg =
      rawDetails?.detail ??
      data?.detail ??
      (Array.isArray(rawDetails) && rawDetails.length > 0 ? String(rawDetails[0]) : null) ??
      (typeof rawDetails === "object" && rawDetails !== null ? JSON.stringify(rawDetails) : null) ??
      "Request failed";
    throw new ApiError(response.status, msg, data);
  }
  return data as T;
}

export async function apiDownload(path: string, filename: string): Promise<void> {
  let response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: "include",
    headers: buildAuthHeaders("GET", {}),
  });
  if (response.status === 401 && accessToken) {
    const nextToken = await refreshAccessToken();
    if (nextToken) {
      response = await fetch(`${API_BASE_URL}${path}`, {
        credentials: "include",
        headers: buildAuthHeaders("GET", {}),
      });
    }
  }
  if (!response.ok) {
    throw new ApiError(response.status, "Download failed");
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
