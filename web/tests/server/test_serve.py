"""Checks the Render static server: React files, page-route fallback, real 404s, security headers.
Run from the web folder after `npm run build`:  python -m pytest tests/server -q"""
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

WEB = Path(__file__).resolve().parents[2]
PORT = "4199"


def fetch(path):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        reply = opener.open(f"http://127.0.0.1:{PORT}{path}", timeout=5)
        return reply.status, dict(reply.headers), reply.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), ""


def test_server_serves_react_build():
    assert (WEB / "dist" / "index.html").exists(), "run npm run build first"
    server = subprocess.Popen([sys.executable, "scripts/serve.py"], cwd=WEB, env={**os.environ, "PORT": PORT})
    try:
        time.sleep(1.5)
        status, headers, html = fetch("/")
        assert status == 200 and '<div id="root">' in html and "streamlit" not in html.lower()
        assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
        assert headers["X-Content-Type-Options"] == "nosniff"
        assert fetch("/some/page")[0] == 200                      # page routes open the app
        assert fetch("/_stcore/health")[0] == 404                 # no Streamlit endpoints
        assert fetch("/missing.js")[0] == 404                     # missing files are real 404s
        asset = next((WEB / "dist" / "assets").glob("*.js")).name
        status, headers, _ = fetch(f"/assets/{asset}")
        assert status == 200 and "immutable" in headers["Cache-Control"]
    finally:
        server.terminate()
