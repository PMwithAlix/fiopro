import re, sys

path = r"c:\Users\S A\Desktop\فیوپرو\site\assets\index-C4qwfpk_.js"
s = open(path, encoding="utf-8").read()
kw = sys.argv[1]
w = int(sys.argv[2]) if len(sys.argv) > 2 else 60
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 40
out = []
for i, m in enumerate(re.finditer(re.escape(kw), s)):
    if i >= mx:
        break
    a = max(0, m.start() - w)
    frag = s[a:m.start() + w].replace("\n", " ")
    out.append("[%d] ...%s..." % (m.start(), frag))
print("\n".join(out))
