# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat\dist\ClashLabAnnotator_Desktop_v40.html"
t = open(p, encoding="utf-8").read()
# 找类型列表
for pat in (r"var TYPES\s*=\s*\[[^\]]*\]", r"TYPES\s*=\s*\[[^\]]{50,2000}\]"):
    m = re.search(pat, t)
    if m:
        print("TYPES:", m.group(0)[:1500]); break
else:
    idx = t.find("town-hall")
    print("town-hall at", idx)
    print(repr(t[max(0,idx-800):idx+600]))
