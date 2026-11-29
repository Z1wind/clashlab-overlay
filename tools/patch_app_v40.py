# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "desktop_app.py")
t = open(p, encoding="utf-8").read()
t = t.replace('APP_TITLE = "ClashLab 阵型标注（桌面版 v3.1 · 支持导入图片）"', 'APP_TITLE = "ClashLab 阵型标注（桌面版 v4.0 · 177 图库）"')
t = t.replace('ClashLabAnnotator_Desktop_v31.html', 'ClashLabAnnotator_Desktop_v40.html')
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("app v4.0 patched")
