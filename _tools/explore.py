import re, sys

path = r"c:\Users\S A\Desktop\فیوپرو\site\assets\index-C4qwfpk_.js"
s = open(path, encoding="utf-8").read()

kw = sys.argv[1]
before = int(sys.argv[2]) if len(sys.argv) > 2 else 200
after = int(sys.argv[3]) if len(sys.argv) > 3 else 800
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 5

for i, m in enumerate(re.finditer(re.escape(kw), s)):
    if i >= limit:
        break
    a = max(0, m.start() - before)
    b = m.start() + after
    print("=== @%d ===" % m.start())
    print(s[a:b].replace("\n", " "))
    print()
