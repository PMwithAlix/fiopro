import re

path = r"c:\Users\S A\Desktop\فیوپرو\site\assets\index-C4qwfpk_.js"
s = open(path, encoding="utf-8").read()

start = s.find('de={site:')
print("start", start)
chunk = s[start:start + 7000]
print(chunk.replace("\n", " "))
