"""End-to-end test for the mocked OTP flow on the local fiopro simulator.

Run:  python _tools/test_mock_otp.py [base_url]
"""
import http.cookiejar
import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8123"
PASS = 0
FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  PASS  %s" % name)
    else:
        FAIL += 1
        print("  FAIL  %s  %s" % (name, detail))


def call(op, path, data=None, method="GET", tok=None):
    h = {"Content-Type": "application/json"}
    if tok:
        h["X-CSRFToken"] = tok
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    try:
        with op.open(req) as r:
            return r.status, r.read().decode(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), e.headers


def main():
    print("== Mock OTP flow test on %s ==" % BASE)

    # 1. Static home
    st, body, _ = call(urllib.request.build_opener(), "/")
    check("home serves index.html", st == 200 and "فیوپرو" in body, "st=%s" % st)

    # 2. CSRF
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    st, _, _ = call(op, "/api/v1/auth/csrf")
    tok = next((c.value for c in cj if c.name == "csrftoken"), None)
    check("csrf returns token cookie", st == 204 and tok, "st=%s tok=%s" % (st, bool(tok)))

    # 3. OTP send
    st, body, _ = call(op, "/api/v1/auth/otp/send", {"phone": "09121234567"}, "POST", tok)
    try:
        data = json.loads(body)
        ok = st == 200 and data.get("phone_masked") and data.get("expires_in") and data.get("resend_in")
        check("otp send returns challenge", ok, "st=%s body=%s" % (st, body[:200]))
    except Exception as e:  # noqa: BLE001
        check("otp send returns challenge", False, "st=%s err=%s" % (st, e))

    # 4. OTP verify with wrong code
    st, body, _ = call(op, "/api/v1/auth/otp/verify", {"phone": "09121234567", "code": "99999"}, "POST", tok)
    check("wrong code rejected", st == 400 and "invalid_code" in body, "st=%s body=%s" % (st, body[:200]))

    # 5. OTP verify with correct code
    st, body, hdrs = call(op, "/api/v1/auth/otp/verify", {"phone": "09121234567", "code": "12345"}, "POST", tok)
    try:
        data = json.loads(body)
        has_player = data.get("player") and data["player"].get("phone") == "09121234567"
        has_cookie = any("sessionid" in (h or "") for h in hdrs.get_all("Set-Cookie") or [])
        check("correct code logs in", st == 200 and has_player and has_cookie, "st=%s body=%s" % (st, body[:200]))
    except Exception as e:  # noqa: BLE001
        check("correct code logs in", False, "st=%s err=%s" % (st, e))

    # 6. Verify without challenge
    st, body, _ = call(op, "/api/v1/auth/otp/verify", {"phone": "09129998877", "code": "12345"}, "POST", tok)
    check("verify without send rejected", st == 400 and "no_challenge" in body, "st=%s body=%s" % (st, body[:200]))

    print()
    print("== RESULT: %d passed, %d failed ==" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
