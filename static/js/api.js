/**
 * Shared Fetch API client with CSRF protection and normalized error handling.
 */

export class ApiError extends Error {
  constructor(message, { status = 0, errors = null, isNetworkError = false } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.errors = errors;
    this.isNetworkError = isNetworkError;
  }
}

function getCookie(name) {
  const cookies = document.cookie ? document.cookie.split(";") : [];
  for (const raw of cookies) {
    const cookie = raw.trim();
    if (cookie.startsWith(`${name}=`)) {
      return decodeURIComponent(cookie.slice(name.length + 1));
    }
  }
  return "";
}

export function getCsrfToken() {
  const fromCookie = getCookie("csrftoken");
  if (fromCookie) {
    return fromCookie;
  }
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute("content") || "" : "";
}

const UNSAFE_METHODS = new Set(["POST", "PATCH", "PUT", "DELETE"]);

export async function apiRequest(url, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});
  headers.set("Accept", "application/json");

  let body = options.body;
  if (body !== undefined && body !== null && !(body instanceof FormData)) {
    if (!headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }
    if (typeof body !== "string") {
      body = JSON.stringify(body);
    }
  }

  if (UNSAFE_METHODS.has(method)) {
    const token = getCsrfToken();
    if (token) {
      headers.set("X-CSRFToken", token);
    }
  }

  let response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body,
      credentials: "same-origin",
    });
  } catch {
    throw new ApiError("Network error. Please check your connection and try again.", {
      isNetworkError: true,
    });
  }

  if (response.status === 204) {
    return null;
  }

  let payload = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
  }

  if (!response.ok) {
    if (response.status === 401 && !options.skipAuthRedirect) {
      window.location.assign("/login/");
    }
    const detail =
      (payload && typeof payload.detail === "string" && payload.detail) ||
      `Request failed with status ${response.status}.`;
    const errors = payload && typeof payload.errors === "object" ? payload.errors : null;
    throw new ApiError(detail, { status: response.status, errors });
  }

  return payload;
}
