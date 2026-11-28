# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "auto_capture.py")
t = open(p, encoding="utf-8").read()
old = "            accx += d[0]; accy += d[1]"
new = "            accx -= d[0]; accy -= d[1]"
if old in t:
    t = t.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("offset direction fixed")
else:
    print("anchor miss")
