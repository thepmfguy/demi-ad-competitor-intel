#!/usr/bin/env python3
"""
Ad Competitor Intel — local web app server (stdlib only, no dependencies).

Run:  python3 scripts/server.py [port]
Then open the printed http://localhost:<port> URL.

Routes:
  GET  /                  -> the app (app/index.html)
  GET  /app.js,/styles.css-> app assets
  GET  /api/data          -> aggregated intel JSON
  POST /api/competitors   -> add a competitor (writes registry + scaffolds folder)
  GET  /<path>            -> serves media/files under the project root (creatives, etc.)
"""
import os, sys, json, posixpath, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intel

ROOT = intel.ROOT
APP = os.path.join(ROOT, "app")
MIME = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
        ".json": "application/json", ".mp4": "video/mp4", ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml"}

def safe_path(base, url_path):
    """Resolve url_path under base, blocking traversal."""
    p = posixpath.normpath(urllib.parse.unquote(url_path)).lstrip("/")
    full = os.path.normpath(os.path.join(base, p))
    return full if full.startswith(os.path.normpath(base)) else None

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, full):
        if not full or not os.path.isfile(full):
            return self._send(404, {"error": "not found"})
        ctype = MIME.get(os.path.splitext(full)[1].lower(), "application/octet-stream")
        with open(full, "rb") as f:
            data = f.read()
        self._send(200, data, ctype)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/" or path == "/index.html":
            return self._file(os.path.join(APP, "index.html"))
        if path == "/api/data":
            return self._send(200, intel.gather())
        if path in ("/app.js", "/styles.css"):
            return self._file(os.path.join(APP, path.lstrip("/")))
        # otherwise serve files under project root (creatives, etc.)
        return self._file(safe_path(ROOT, path))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/scan":
            length = int(self.headers.get("Content-Length", 0))
            try:
                body = json.loads(self.rfile.read(length) or "{}")
            except Exception:
                body = {}
            return self._send(200, intel.request_scan(body.get("slug")))
        if path == "/api/competitors":
            length = int(self.headers.get("Content-Length", 0))
            try:
                body = json.loads(self.rfile.read(length) or "{}")
            except Exception:
                return self._send(400, {"ok": False, "error": "bad JSON"})
            res = intel.add_competitor(
                body.get("name", "").strip(), body.get("page", "").strip(),
                body.get("country", "US").strip() or "US", body.get("category", "").strip())
            return self._send(200 if res.get("ok") else 400, res)
        return self._send(404, {"error": "not found"})

    def log_message(self, *a):
        pass  # quiet

def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Ad Competitor Intel running →  http://localhost:{port}")
    print("(Ctrl+C to stop)")
    srv.serve_forever()

if __name__ == "__main__":
    main()
