import json, urllib.request, http.cookiejar, ssl

BASE = "http://localhost:8123"
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def call(path, data=None, method=None, tok=None):
    h = {"Content-Type": "application/json"}
    if tok:
        h["X-CSRFToken"] = tok
        h["Origin"] = "https://fiopro.ir"
        h["Referer"] = "https://fiopro.ir/login"
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    try:
        with op.open(req) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


call("/api/v1/auth/csrf")
tok = next((c.value for c in cj if c.name == "csrftoken"), None)
print("csrf tok:", tok)

st, body = call("/api/v1/auth/otp/send", {"phone": "09121234567"}, "POST", tok)
print("send:", st, body)

for code in ["00000", "11111", "12345", "1234", "123456"]:
    st, body = call("/api/v1/auth/otp/verify", {"phone": "09121234567", "code": code}, "POST", tok)
    print("verify %s ->" % code, st, body[:300])
