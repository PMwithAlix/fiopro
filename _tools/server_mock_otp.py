"""Local simulator for fiopro.ir with MOCKED OTP.

Serves the mirrored static front-end from ./site and reverse-proxies every
backend call (/api/v1/... plus /media, /static, /admin) to the live origin
https://fiopro.ir, EXCEPT the OTP endpoints which are answered locally so you
can log in without a real SMS.

Mocked endpoints:
  POST /api/v1/auth/otp/send   -> always succeeds, returns phone_masked/expires_in/resend_in
  POST /api/v1/auth/otp/verify -> accepts the fixed code 12345 (5 digits)

Run:  python _tools/server_mock_otp.py [port]
"""
import http.cookiejar  # noqa: F401
import http.server
import json
import mimetypes
import os
import socketserver
import ssl
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "site"))
ORIGIN = "https://fiopro.ir"
PROXY_PREFIXES = ("/api/", "/api", "/media/", "/static/", "/admin")
DEFAULT_PORT = 8080

# Fixed OTP code accepted by the mock (5 digits, matches the UI's 5-digit input)
MOCK_OTP_CODE = "12345"
# Seconds the mock challenge stays valid / resend cooldown
MOCK_EXPIRES_IN = 300
MOCK_RESEND_IN = 60

SSL_CTX = ssl.create_default_context()
mimetypes.add_type("application/manifest+json", ".webmanifest")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("image/svg+xml", ".svg")

# phone -> {phone, masked, expires_at, resend_at}
_challenges = {}


def _mask_phone(phone):
    phone = (phone or "").strip()
    if len(phone) >= 7:
        return phone[:4] + "***" + phone[-3:]
    return phone


def _json_bytes(obj, status=200):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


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
    server_version = "FioproSimMock/1.0"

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

    def send_json(self, status, obj, extra=None):
        self.send_bytes(status, _json_bytes(obj), "application/json", extra)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:  # noqa: BLE001
            return {}

    # ---- mocked OTP ----------------------------------------------------
    def mock_otp_send(self):
        data = self.read_json()
        phone = str(data.get("phone") or "").strip()
        if not phone:
            return self.send_json(400, {"error": {"code": "invalid", "message": "شماره موبایل را وارد کن.", "fields": {}, "retry_after": None}})
        now = time.time()
        ch = _challenges.get(phone)
        if ch and ch["resend_at"] > now:
            wait = int(ch["resend_at"] - now)
            return self.send_json(429, {"error": {"code": "throttled", "message": "کد قبلی هنوز معتبر است؛ کمی بعد دوباره تلاش کن.", "fields": {}, "retry_after": wait}})
        _challenges[phone] = {
            "phone": phone,
            "masked": _mask_phone(phone),
            "expires_at": now + MOCK_EXPIRES_IN,
            "resend_at": now + MOCK_RESEND_IN,
        }
        print("  [MOCK OTP] code for %s is %s" % (phone, MOCK_OTP_CODE))
        return self.send_json(200, {
            "phone_masked": _mask_phone(phone),
            "expires_in": MOCK_EXPIRES_IN,
            "resend_in": MOCK_RESEND_IN,
        })

    def mock_otp_verify(self):
        data = self.read_json()
        phone = str(data.get("phone") or "").strip()
        code = str(data.get("code") or "").strip()
        ch = _challenges.get(phone)
        if not ch:
            return self.send_json(400, {"error": {"code": "no_challenge", "message": "اول کد تأیید را درخواست کن.", "fields": {}, "retry_after": None}})
        if time.time() > ch["expires_at"]:
            _challenges.pop(phone, None)
            return self.send_json(400, {"error": {"code": "expired", "message": "کد منقضی شده؛ دوباره درخواست کن.", "fields": {}, "retry_after": None}})
        if code != MOCK_OTP_CODE:
            return self.send_json(400, {"error": {"code": "invalid_code", "message": "کد واردشده درست نیست.", "fields": {}, "retry_after": None}})
        _challenges.pop(phone, None)
        # Fake a session cookie so the SPA believes it is logged in.
        import uuid
        sid = uuid.uuid4().hex
        cookie = "sessionid=%s; Path=/; HttpOnly; SameSite=Lax" % sid
        player = {
            "id": 1,
            "phone": phone,
            "phone_masked": _mask_phone(phone),
            "name": "کاربر تست",
            "first_name": "کاربر",
            "last_name": "تست",
            "is_staff": False,
            "is_superuser": False,
            "joined_display": "۱۴۰۴/۰۹/۲۵",
        }
        return self.send_json(200, {"player": player}, extra=[("Set-Cookie", cookie)])

    # ---- proxy ---------------------------------------------------------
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
        if self.path.startswith("/api/v1/auth/otp/send"):
            return self.mock_otp_send()
        if self.path.startswith("/api/v1/auth/otp/verify"):
            return self.mock_otp_verify()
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
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    httpd = Server(("127.0.0.1", port), Handler)
    print("fiopro simulator (MOCK OTP) running:  http://localhost:%d" % port)
    print("static root : %s" % ROOT)
    print("api proxy   : %s  (cookies rewritten for localhost)" % ORIGIN)
    print("MOCK OTP    : code %s works for any phone" % MOCK_OTP_CODE)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

