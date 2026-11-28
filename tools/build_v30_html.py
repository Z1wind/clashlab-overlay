# -*- coding: utf-8 -*-
"""生成桌面 v3.0 HTML：嵌入 android/assets/img 下全部图片。"""
import base64, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
IMG_DIR = os.path.join(BASE, "android", "assets", "img")
src = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v5.html")
t = open(src, encoding="utf-8").read()
files = sorted(f for f in os.listdir(IMG_DIR) if f.lower().endswith(".jpg"))
print("images:", len(files))
data_urls = []
for f in files:
    raw = open(os.path.join(IMG_DIR, f), "rb").read()
    data_urls.append("data:image/jpeg;base64," + base64.b64encode(raw).decode())
new_ids = "var IMGIDS=" + json.dumps(["img/" + f for f in files], ensure_ascii=False) + ";"
new_imgs = "var IMAGES=" + json.dumps(data_urls, ensure_ascii=False) + ";"
lines = t.split("\n")
out = []
for ln in lines:
    s = ln.strip()
    if s.startswith("var IMGIDS="):
        out.append(new_ids)
    elif s.startswith("var IMAGES="):
        out.append(new_imgs)
    else:
        out.append(ln)
t = "\n".join(out)
t = re.sub(r"<title>.*?</title>", "<title>ClashLab 阵型标注（桌面版 v3.0 · 53 图库）</title>", t, count=1)
t = t.replace("<h3>30 秒上手（桌面版 v2.0）</h3>", "<h3>30 秒上手（桌面版 v3.0 · 53 图库）</h3>")
dst = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v30.html")
open(dst, "w", encoding="utf-8", newline="\n").write(t)
print("html", len(t), "bytes ->", dst)
