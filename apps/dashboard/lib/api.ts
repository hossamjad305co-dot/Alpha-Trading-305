/**
 * Alpha Trading 305 - Central Production API Configuration & URL Helper
 *
 * Architecture: Browser -> Vercel Dashboard -> HTTPS NEXT_PUBLIC_API_URL -> VPS FastAPI
 * ZERO-LOCALHOST: In production, enforces configured API URL and reports backend connectivity state.
 */

export const getApiBaseUrl = (): string => {
  const envUrl = process.env.NEXT_PUBLIC_API_URL?.trim();
  if (envUrl) {
    return envUrl.replace(/\/+$/, "");
  }

  if (typeof window !== "undefined") {
    // If client is running on localhost during local development, use default port 8000
    if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
      return "http://localhost:8000";
    }
    // In production web environment without explicit API URL, use same-origin relative path
    return "";
  }

  return "http://localhost:8000";
};

export const API_BASE_URL = getApiBaseUrl();

export function apiUrl(path: string): string {
  const base = getApiBaseUrl();
  const cleanPath = path.replace(/^\/+/, "");
  if (!base) {
    return `/${cleanPath}`;
  }
  return `${base}/${cleanPath}`;
}

export async function safeFetchJson<T>(path: string, options?: RequestInit): Promise<{ data: T | null; error: string | null; status: number }> {
  const url = apiUrl(path);
  try {
    const res = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options?.headers,
      },
    });

    if (!res.ok) {
      let errText = `HTTP Error ${res.status}`;
      try {
        const errJson = await res.json();
        errText = errJson.detail || errJson.message || errText;
      } catch {
        // Use default error text
      }
      return { data: null, error: errText, status: res.status };
    }

    const data = (await res.json()) as T;
    return { data, error: null, status: res.status };
  } catch (err: any) {
    return {
      data: null,
      error: err.message || "Failed to reach backend server (Offline or Network Failure)",
      status: 0,
    };
  }
}
