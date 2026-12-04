"""
Who may call the API, and how often.

A React app runs in the visitor's browser, so it cannot keep a secret API key. Instead:
- Server-side clients (tests, scripts you trust) send the API_KEY in the "X-API-Key" header.
- The browser app may call only from a website listed in ALLOWED_ORIGINS (CORS).
  Any script can copy that Origin header, so the AI endpoints are also protected by:
  - a per-IP rate limit, counted in the database so every server instance shares it,
  - a daily cap on AI calls for the whole app (a hard ceiling on Groq costs),
  - a signature on the AI's career picks, so /api/result only accepts picks this server made.
- If APP_PASSWORD is set, the browser must first POST /api/unlock to get an access token.
"""

import hashlib
import hmac
import json
import os
import re
import secrets

from flask import Response, jsonify, request

import db

API_KEY = os.environ.get("API_KEY")
ALLOWED_ORIGINS = [origin.strip().rstrip("/") for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
                   if origin.strip()]
# Optional pattern for preview deployments, e.g. ^https://ai-career-profiler-[a-z0-9-]+\.vercel\.app$
ALLOWED_ORIGIN_REGEX = os.environ.get("ALLOWED_ORIGIN_REGEX", "")
PREVIEW_ORIGIN = r"https://ai-career-profiler-git-[a-z0-9-]+\.vercel\.app"
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
ACCESS_TOKEN = hmac.new((APP_PASSWORD or "open").encode(), b"career-profiler-access", hashlib.sha256).hexdigest()

RATE_LIMIT = int(os.environ.get("RATE_LIMIT", 20))              # AI calls per IP per 10 minutes (0 = off)
DAILY_AI_LIMIT = int(os.environ.get("DAILY_AI_LIMIT", 1500))    # AI calls per day for everyone (0 = off)
RATE_WINDOW_MINUTES = 10
RATE_LIMITED = {"/api/match": 1, "/api/result": 1, "/api/jobs": 2, "/api/translate": 2,
                "/api/dream/quiz": 1, "/api/dream/result": 1}   # x RATE_LIMIT
AI_PATHS = ["/api/match", "/api/result", "/api/translate", "/api/dream/quiz"]

# Key for signing the AI's career picks. Derived from the server's secrets so every instance agrees.
_secret_source = os.environ.get("SIGNING_SECRET") or "".join(
    os.environ.get(name, "") for name in ["API_KEY", "SUPABASE_KEY", "GROQ_API_KEY"])
SIGNING_KEY = (hashlib.sha256(("career-profiler-sign:" + _secret_source).encode()).digest()
               if _secret_source else secrets.token_bytes(32))

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def origin_allowed(origin):
    """Which websites get CORS headers. With no list set (local development) any site may call."""
    if not origin:
        return False
    origin = origin.rstrip("/")
    if origin in ALLOWED_ORIGINS:
        return True
    if ALLOWED_ORIGIN_REGEX and re.fullmatch(ALLOWED_ORIGIN_REGEX, origin):
        return True
    # A branch preview of the API serves the branch preview of the website
    if os.environ.get("VERCEL_ENV") == "preview" and re.fullmatch(PREVIEW_ORIGIN, origin):
        return True
    return not ALLOWED_ORIGINS and not ALLOWED_ORIGIN_REGEX


def client_ip():
    """The caller's real IP. On Vercel, x-real-ip is set by Vercel itself, so callers cannot fake it."""
    if os.environ.get("VERCEL"):
        return request.headers.get("X-Real-IP") or request.remote_addr or "?"
    return request.remote_addr or "?"


def limit_reached():
    """Return an error message if this AI call would go over a limit, else None."""
    if request.path not in RATE_LIMITED:
        return None
    try:
        by_ip, today = db.record_api_call(client_ip(), request.path, RATE_WINDOW_MINUTES, AI_PATHS)
    except Exception as error:            # never block players because the counter failed
        print("Rate limit check failed:", error)
        return None
    if RATE_LIMIT and by_ip > RATE_LIMIT * RATE_LIMITED[request.path]:
        return "Too many requests. Please wait a few minutes and try again."
    if DAILY_AI_LIMIT and request.path in AI_PATHS and today > DAILY_AI_LIMIT:
        return "The AI has reached today's limit. Please try again tomorrow."
    return None


def check_access():
    if request.method == "OPTIONS":
        return Response(status=204)          # CORS preflight; headers are added below
    public = request.path in ["/", "/api/health", "/api/unlock"] or request.path.startswith("/r/")
    if public:
        return None
    has_key = bool(API_KEY) and hmac.compare_digest(request.headers.get("X-API-Key", ""), API_KEY)
    origin = (request.headers.get("Origin") or "").rstrip("/")
    from_site = bool(origin) and (origin in ALLOWED_ORIGINS or
                                  bool(ALLOWED_ORIGIN_REGEX and re.fullmatch(ALLOWED_ORIGIN_REGEX, origin)))
    if API_KEY and not has_key and not from_site:
        return jsonify({"error": "Invalid or missing API key"}), 401
    if APP_PASSWORD and not has_key and request.headers.get("X-Access-Token") != ACCESS_TOKEN:
        return jsonify({"error": "Please enter the access password.", "locked": True}), 401
    if not has_key:
        message = limit_reached()
        if message:
            return jsonify({"error": message}), 429
    return None


def add_headers(response):
    origin = request.headers.get("Origin")
    if origin_allowed(origin):
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Access-Token"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Max-Age"] = "86400"
    for name, value in SECURITY_HEADERS.items():
        response.headers.setdefault(name, value)
    return response


def check_password(password):
    """The access token for a correct password (or when no password is set), else None."""
    if not APP_PASSWORD or hmac.compare_digest(str(password), APP_PASSWORD):
        return ACCESS_TOKEN
    return None


# ---------- Signed career picks ----------

def _picks_text(matches, answers, context=None):
    picks = [{"id": m.get("id"), "fit": m.get("fit"), "reason": m.get("reason", "")} for m in matches]
    payload = {"picks": picks, "answers": answers}
    if context is not None:
        payload["context"] = context
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def sign_matches(matches, answers, context=None):
    return hmac.new(SIGNING_KEY, _picks_text(matches, answers, context).encode(), hashlib.sha256).hexdigest()


def matches_signed(matches, answers, signature, context=None):
    if (not isinstance(matches, list) or not matches or not isinstance(signature, str)
            or not re.fullmatch(r"[0-9a-f]{64}", signature)):
        return False
    if not all(isinstance(m, dict) for m in matches):
        return False
    return hmac.compare_digest(sign_matches(matches, answers, context), signature)
