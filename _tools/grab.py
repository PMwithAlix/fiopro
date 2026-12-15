import os, re, sys

ASSETS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "assets"))

def blob():
    out = ""
    for f in os.listdir(ASSETS):
        if f.endswith(".js"):
            out += open(os.path.join(ASSETS, f), encoding="utf-8", errors="ignore").read()
    return out

if __name__ == "__main__":
    if sys.argv[1] == "--blob":
        t = blob()
        kw = sys.argv[2]
        before = int(sys.argv[3]) if len(sys.argv) > 3 else 200
        after = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
        for m in re.finditer(re.escape(kw), t):
            print("### @%d" % m.start())
            print(t[max(0, m.start()-before): m.end()+after])
            print()
    else:
        f = os.path.join(ASSETS, sys.argv[1])
        t = open(f, encoding="utf-8", errors="ignore").read()
        kw = sys.argv[2]
        before = int(sys.argv[3]) if len(sys.argv) > 3 else 200
        after = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
        i = t.find(kw)
        print("kw=%r at %d len=%d" % (kw, i, len(t)))
        if i >= 0:
            print(t[max(0, i-before): i+after])
