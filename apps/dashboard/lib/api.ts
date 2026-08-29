/**
 * Alpha Trading 305 - Central Production API Configuration & URL Helper
 *
 * Architecture: Browser -> Vercel Dashboard -> HTTPS NEXT_PUBLIC_API_URL -> VPS FastAPI
 * ZERO-LOCALHOST: In production, enforces configured API URL and reports backend connectivity state.
 */

export const getApiBaseUrl = (): string => {
  if (typeof window !== "undefined") {
    // In the browser, always use same-origin relative pathing so Nginx proxy routes directly to FastAPI
    return "";
  }

  // Server-side (Node.js/Next.js) SSR proxy
  if (process.env.FASTAPI_BACKEND_URL?.trim()) {
    return process.env.FASTAPI_BACKEND_URL.trim().replace(/\/+$/, "");
  }

  return "http://api:8000";
};

export const API_BASE_URL = getApiBaseUrl();

export function apiUrl(path: string): string {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  const base = getApiBaseUrl();
  if (!base) {
    return cleanPath;
  }
  return `${base}${cleanPath}`;
}

export async function safeFetchJson<T>(path: string, options?: RequestInit): Promise<{ data: T | null; error: string | null; status: number }> {
  const url = apiUrl(path);
  try {
    let authHeader: Record<string, string> = {};
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("alpha_access_token") || localStorage.getItem("token");
      if (token && !options?.headers?.hasOwnProperty("Authorization")) {
        authHeader["Authorization"] = `Bearer ${token}`;
      }
    }

    const res = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...authHeader,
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
