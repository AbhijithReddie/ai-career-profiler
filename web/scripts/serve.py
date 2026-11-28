"""
Serve the built React app (web/dist) with security headers. Used on Render:
    build:  pip install nodejs-wheel && npm ci && npm run build
    start:  python scripts/serve.py
Page routes that are not files get index.html, so deep links still open the app.
Missing files (a path with a file extension) and old Streamlit paths (/_stcore/...) get a real 404.
"""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
API = os.environ.get("VITE_BACKEND_URL", "https://ai-career-profiler-api.vercel.app").rstrip("/")
HEADERS = {
    "Content-Security-Policy": ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                                f"img-src 'self' data:; font-src 'self'; connect-src 'self' {API}; "
                                "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        for name, value in HEADERS.items():
            self.send_header(name, value)
        if self.path.startswith("/assets/"):
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_head(self):
        path = Path(self.translate_path(self.path))
        route = self.path.split("?", 1)[0]
        if not path.exists():
            if route.startswith("/_stcore") or Path(route).suffix:
                self.send_error(404, "Not found")
                return None
            self.path = "/index.html"
        return super().send_head()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 4173))
    print(f"Serving {DIST} on port {port}")
    ThreadingHTTPServer(("0.0.0.0", port), partial(Handler, directory=str(DIST))).serve_forever()
