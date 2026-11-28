# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        return r.read()
# 1) 首页抓 oneclash 缩略图 id
html = get("https://cocbases.com/").decode("utf-8", "ignore")
ids = re.findall(r"media\.oneclash\.com/layout/thumbniled-(\d+)\.jpg", html)
print("thumb ids:", len(ids), ids[:5])
# 2) 尝试完整尺寸模式
for tmpl in ("https://media.oneclash.com/layout/%s.jpg",
             "https://media.oneclash.com/layout/%s.png",
             "https://media.oneclash.com/layout/%s_thumb.jpg",
             "https://media.oneclash.com/layout/thumbniled-%s.jpg"):
    if not ids: break
    u = tmpl % ids[0]
    try:
        b = get(u); print("OK", u, len(b))
    except Exception as e:
        print("FAIL", u, str(e)[:70])
# 3) 尝试 cocbases 布局页 URL
for u in ("https://cocbases.com/th16-base-layouts/", "https://cocbases.com/th16-layouts/",
          "https://cocbases.com/clash-of-clans-base-layouts/th16/"):
    try:
        b = get(u); print("OK page", u, len(b))
    except Exception as e:
        print("FAIL page", u, str(e)[:60])
