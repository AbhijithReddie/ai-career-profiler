// Calls to the Flask backend. The browser cannot keep a secret API key, so the backend
// only accepts calls from this website (CORS) and, if a site password is set, an access token.

export const BACKEND_URL = (import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:5000").replace(/\/$/, "");

const TOKEN_KEY = "career_profiler_token";

export function getToken() {
  try { return sessionStorage.getItem(TOKEN_KEY) || ""; } catch { return ""; }
}

export function setToken(token) {
  try { sessionStorage.setItem(TOKEN_KEY, token); } catch { /* private mode: token lives for this page only */ }
}

// POST when there is a payload, otherwise GET. Returns {data} or {error}.
export async function callApi(path, payload) {
  const options = { headers: { "X-Access-Token": getToken() } };
  if (payload !== undefined) {
    options.method = "POST";
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(payload);
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), payload === undefined ? 20000 : 40000);
  try {
    const response = await fetch(BACKEND_URL + path, { ...options, signal: controller.signal });
    let body = null;
    try { body = await response.json(); } catch { /* not JSON */ }
    if (response.ok) return { data: body };
    return { error: body?.error || `Server error (${response.status}). Please try again.`, locked: body?.locked };
  } catch {
    return { error: "Could not reach the server. Please try again." };
  } finally {
    clearTimeout(timer);
  }
}
