"""Serve only the four public assets on loopback. No account or application required."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parent / "site"
TYPES = {
    "contribute.html": "text/html",
    "contributor-hub.css": "text/css",
    "contributor-hub.js": "text/javascript",
    "develop.txt": "text/plain",
}


class Hub(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.serve(False)

    def do_GET(self):
        self.serve(True)

    def serve(self, send_body):
        path = urlsplit(self.path).path
        name = "contribute.html" if path == "/" else path[1:]
        if name not in TYPES or not path.startswith("/") or (SITE / name).is_symlink():
            self.send_error(404)
            return
        data = (SITE / name).read_bytes()
        if name == "contribute.html":
            # App navigation needs the full website. Page assets stay local.
            data = data.replace(b' href="/', b' href="https://opentree.earth/')
        self.send_response(200)
        self.send_header("Content-Type", TYPES[name] + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; connect-src 'none'; object-src 'none'; "
                         "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        if send_body:
            self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8040), Hub) as server:
        print("Open http://127.0.0.1:8040/contribute.html  (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
