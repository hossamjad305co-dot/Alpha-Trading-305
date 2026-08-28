import { NextRequest, NextResponse } from "next/server";

/**
 * Alpha Trading 305 - Thin Reverse Proxy Route Handler
 *
 * Architecture: Browser -> Vercel Next.js Proxy -> HTTPS FastAPI VPS Backend (PostgreSQL / Redis / Qdrant)
 *
 * INVARIANT: Zero duplicated business logic inside Next.js.
 * All state, risk gating, capital allocations, MFA vault operations, and audit logging
 * are authoritatively executed and persisted in the Python FastAPI backend.
 */

const getBackendBaseUrl = (): string => {
  if (process.env.FASTAPI_BACKEND_URL && process.env.FASTAPI_BACKEND_URL.trim()) {
    return process.env.FASTAPI_BACKEND_URL.trim().replace(/\/+$/, "");
  }
  const envUrl = process.env.NEXT_PUBLIC_API_URL;
  if (envUrl && envUrl.trim() && !envUrl.includes("alphatrading305.com")) {
    return envUrl.trim().replace(/\/+$/, "");
  }
  if (process.env.NODE_ENV === "development") {
    return "http://127.0.0.1:8000";
  }
  // Authoritative production VPS IPv4 fallback
  return "http://40.160.86.156";
};


async function handleProxy(req: NextRequest, { params }: { params: Promise<{ slug: string[] }> }) {
  const { slug } = await params;
  const path = slug.join("/");
  const backendBase = getBackendBaseUrl();
  const search = req.nextUrl.search || "";
  const targetUrl = `${backendBase}/api/v1/${path}${search}`;

  const headers: Record<string, string> = {
    Accept: "application/json",
  };

  const contentType = req.headers.get("content-type");
  if (contentType) headers["Content-Type"] = contentType;

  const authHeader = req.headers.get("authorization");
  if (authHeader) headers["Authorization"] = authHeader;

  const cookieHeader = req.headers.get("cookie");
  if (cookieHeader) headers["Cookie"] = cookieHeader;

  let body: BodyInit | undefined = undefined;
  if (req.method !== "GET" && req.method !== "HEAD" && req.method !== "OPTIONS") {
    try {
      body = await req.text();
    } catch {
      // Body may be empty
    }
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 12000); // 12-second safe timeout

  try {
    const backendRes = await fetch(targetUrl, {
      method: req.method,
      headers,
      body,
      signal: controller.signal,
      cache: "no-store",
    });
    clearTimeout(timeoutId);

    const responseBody = await backendRes.text();
    const responseHeaders = new Headers();
    responseHeaders.set("Content-Type", backendRes.headers.get("content-type") || "application/json");
    responseHeaders.set("Access-Control-Allow-Origin", "*");
    responseHeaders.set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS");
    responseHeaders.set("Access-Control-Allow-Headers", "Content-Type, Authorization, Cookie");
    responseHeaders.set("X-Authoritative-Backend", "FastAPI-PostgreSQL-VPS");

    const setCookie = backendRes.headers.get("set-cookie");
    if (setCookie) {
      responseHeaders.set("Set-Cookie", setCookie);
    }

    return new NextResponse(responseBody, {
      status: backendRes.status,
      headers: responseHeaders,
    });
  } catch (err: any) {
    clearTimeout(timeoutId);
    return NextResponse.json(
      {
        error: "SERVICE_UNAVAILABLE",
        code: "NOT_CONNECTED",
        message: "SERVICE_UNAVAILABLE: Authoritative Python FastAPI VPS backend is unreachable or offline.",
        target_url: targetUrl,
        timestamp: new Date().toISOString(),
      },
      {
        status: 503,
        headers: {
          "X-Backend-Status": "SERVICE_UNAVAILABLE",
          "Access-Control-Allow-Origin": "*",
        },
      }
    );
  }
}

export const GET = handleProxy;
export const POST = handleProxy;
export const PUT = handleProxy;
export const DELETE = handleProxy;
export const PATCH = handleProxy;

export async function OPTIONS() {
  return new NextResponse(null, {
    status: 204,
    headers: {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, PATCH, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type, Authorization",
    },
  });
}
