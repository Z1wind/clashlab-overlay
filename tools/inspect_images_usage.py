# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat\dist\ClashLabAnnotator_Desktop_v30.html"
t = open(p, encoding="utf-8").read()
for m in list(re.finditer(r"IMAGES", t))[:12]:
    s = max(0, m.start()-80); e = min(len(t), m.end()+120)
    print(repr(t[s:e])[:260])
    print("---")
