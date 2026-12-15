"""Mirror the static front-end of https://fiopro.ir/ (Vite/React SPA build output).

Recursively discovers and downloads assets referenced from the HTML and from
JS/CSS bundles, preserving the original URL paths under ./site.
Handles Vite's hashed chunk names (Name-HASH.js / Name-HASH.css).
"""
import os
import re
import urllib.request
import urllib.error

BASE = "https://fiopro.ir"
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site"))

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0 Safari/537.36",
    "Accept": "*/*",
}

# Names that look like a real Vite chunk/asset: base name + 8-char hash + ext
HASHED = re.compile(r"[A-Za-z0-9_.@-]+-[A-Za-z0-9_-]{8}\.(?:js|css|woff2?|svg|png|jpg|jpeg|webp|json)")
ABS = re.compile(r"/assets/[A-Za-z0-9_./@%-]+\.(?:js|css|woff2?|svg|png|jpg|jpeg|webp|json)")
REL = re.compile(r"\./[A-Za-z0-9_./@%-]+\.(?:js|css|woff2?|svg|png|jpg|jpeg|webp|json)")

seen = set()


def fetch(path):
    req = urllib.request.Request(BASE + path, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        print("  !! HTTP %s %s" % (e.code, path))
        return None
    except Exception as e:  # noqa: BLE001
        print("  !! ERROR %s %s" % (e, path))
        return None


def save(path, data):
    clean = path.split("?", 1)[0].split("#", 1)[0]
    if clean.startswith("/"):
        clean = clean[1:]
    if clean == "":
        clean = "index.html"
    dest = os.path.join(OUT, clean.replace("/", os.sep))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)
    return dest


def refs_in(data):
    text = data.decode("utf-8", "ignore")
    out = set()
    for m in ABS.finditer(text):
        out.add(m.group(0))
    for m in REL.finditer(text):
        out.add("/assets/" + m.group(0)[2:])
    for m in HASHED.finditer(text):
        name = m.group(0)
        if "/" not in name:
            out.add("/assets/" + name)
    return out


def process(path):
    path = path.split("?", 1)[0]
    if path in seen:
        return
    seen.add(path)
    data = fetch(path)
    if data is None:
        return
    dest = save(path, data)
    print("  ok %-8d %s" % (len(data), path))
    if path.endswith((".js", ".css", ".html", ".webmanifest")):
        for ref in sorted(refs_in(data)):
            process(ref)


def main():
    print("Mirroring", BASE, "->", OUT)
    process("/")
    for extra in ["/favicon.svg", "/manifest.webmanifest", "/sw.js"]:
        process(extra)
    print("Total files:", len(seen))


if __name__ == "__main__":
    main()
