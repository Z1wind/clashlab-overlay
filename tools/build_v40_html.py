# -*- coding: utf-8 -*-
"""生成 v4.0 HTML：剔除原图 b01-b20，嵌入其余全部图片（b21+ 与 w 系列）。"""
import base64, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
IMG_DIR = os.path.join(BASE, "android", "assets", "img")
SRC = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v31.html")  # 复用 v3.1 的导入功能模板
t = open(SRC, encoding="utf-8").read()
files = []
for f in sorted(os.listdir(IMG_DIR)):
    if not f.lower().endswith(".jpg"): continue
    m = re.match(r"b(\d+)\.jpg", f)
    if m and 1 <= int(m.group(1)) <= 20:
        continue  # 原图剔除
    files.append(f)
print("library images:", len(files))
urls = []
for f in files:
    urls.append("data:image/jpeg;base64," + base64.b64encode(open(os.path.join(IMG_DIR, f), "rb").read()).decode())
new_ids = "var IMGIDS=" + json.dumps(["img/" + f for f in files], ensure_ascii=False) + ";"
new_imgs = "var IMAGES=" + json.dumps(urls, ensure_ascii=False) + ";"
out = []
for ln in t.split("\n"):
    s = ln.strip()
    if s.startswith("var IMGIDS="): out.append(new_ids)
    elif s.startswith("var IMAGES="): out.append(new_imgs)
    else: out.append(ln)
t = "\n".join(out)
t = re.sub(r"<title>.*?</title>", "<title>ClashLab 阵型标注（桌面版 v4.0 · %d 图库）</title>" % len(files), t, count=1)
t = t.replace("<h3>30 秒上手（桌面版 v3.1 · 53 图库 + 导入图片）</h3>",
              "<h3>30 秒上手（桌面版 v4.0 · %d 图库）</h3>" % len(files))
dst = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v40.html")
open(dst, "w", encoding="utf-8", newline="\n").write(t)
print("v40 html", len(t), "bytes ->", dst)
