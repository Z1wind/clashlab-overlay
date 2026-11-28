# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "desktop_app.py")
t = open(p, encoding="utf-8").read()
old = '''    return os.path.join(get_img_dir(), image_rel)'''
new = '''    name = os.path.basename(str(image_rel))
    return os.path.join(get_img_dir(), name)'''
if old in t:
    t = t.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("resolve path fixed")
else:
    print("anchor miss")
