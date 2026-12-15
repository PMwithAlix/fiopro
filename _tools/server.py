"""Local "simulator" for fiopro.ir.

Serves the mirrored static front-end from ./site and reverse-proxies every
backend call (/api/v1/... plus /media, /static, /admin) to the live origin
https://fiopro.ir, so the real API, auth (cookies) and data are available on
http://localhost:8080 with a fully working SPA.

Run:  python _tools/server.py [port]
"""
import http.cookiejar  # noqa: F401  (kept intentionally minimal)
import http.server
import mimetypes
import os
import socketserver
import ssl
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "site"))
ORIGIN = "https://fiopro.ir"
PROXY_PREFIXES = ("/api/", "/api", "/media/", "/static/", "/admin")
DEFAULT_PORT = 8080

SSL_CTX = ssl.create_default_context()
mimetypes.add_type("application/manifest+json", ".webmanifest")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("image/svg+xml", ".svg")


def local_file(path):
    rel = path.split("?", 1)[0].split("#", 1)[0].lstrip("/")
    if rel == "":
        rel = "index.html"
    full = os.path.abspath(os.path.join(ROOT, rel.replace("/", os.sep)))
    if not full.startswith(ROOT):
        return None
    return full if os.path.isfile(full) else None


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "FioproSim/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("  %s %s\n" % (self.command, self.path))

    # ---- helpers -------------------------------------------------------
    def send_bytes(self, status, body, ctype, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def proxy(self):
        url = ORIGIN + self.path
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        fwd = {}
        for k, v in self.headers.items():
            lk = k.lower()
            if lk in ("host", "connection", "accept-encoding", "content-length"):
                continue
            fwd[k] = v
        fwd["Accept-Encoding"] = "identity"
        fwd["Host"] = "fiopro.ir"
        req = urllib.request.Request(url, data=body, headers=fwd, method=self.command)
        try:
            with urllib.request.urlopen(req, context=SSL_CTX, timeout=60) as resp:
                data = resp.read()
                rheaders = resp.headers
                status = resp.status
        except urllib.error.HTTPError as e:
            data = e.read()
            rheaders = e.headers
            status = e.code
        except Exception as e:  # noqa: BLE001
            msg = ('{"error":{"code":"proxy_error","message":"%s"}}' % str(e).replace('"', "'")).encode()
            self.send_bytes(502, msg, "application/json")
            return

        self.send_response(status)
        for k, v in rheaders.items():
            lk = k.lower()
            if lk in ("transfer-encoding", "content-encoding", "content-length", "connection", "set-cookie"):
                continue
            self.send_header(k, v)
        # rewrite cookies so the browser accepts them on localhost (drop Domain/Secure)
        for sc in rheaders.get_all("Set-Cookie") or []:
            parts = [p.strip() for p in sc.split(";")]
            kept = [parts[0]] + [p for p in parts[1:] if not p.lower().startswith(("domain=", "secure"))]
            self.send_header("Set-Cookie", "; ".join(kept))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    # ---- verbs ---------------------------------------------------------
    def do_GET(self):
        path = self.path
        if path.startswith(PROXY_PREFIXES):
            return self.proxy()
        f = local_file(path)
        if f:
            with open(f, "rb") as fh:
                body = fh.read()
            ctype = mimetypes.guess_type(f)[0] or "application/octet-stream"
            return self.send_bytes(200, body, ctype)
        # SPA history fallback
        with open(os.path.join(ROOT, "index.html"), "rb") as fh:
            body = fh.read()
        return self.send_bytes(200, body, "text/html; charset=utf-8")

    def do_HEAD(self):
        return self.do_GET()

    def do_POST(self):
        return self.proxy()

    def do_PUT(self):
        return self.proxy()

    def do_PATCH(self):
        return self.proxy()

    def do_DELETE(self):
        return self.proxy()

    def do_OPTIONS(self):
        if self.path.startswith(PROXY_PREFIXES):
            return self.proxy()
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    httpd = Server(("127.0.0.1", port), Handler)
    print("fiopro simulator running:  http://localhost:%d" % port)
    print("static root : %s" % ROOT)
    print("api proxy   : %s  (cookies rewritten for localhost)" % ORIGIN)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
