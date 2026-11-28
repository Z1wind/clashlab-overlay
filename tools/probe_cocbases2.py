# -*- coding: utf-8 -*-
import json, re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, timeout=25):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        return r.read()
# 1) WP API base 列表完整字段
d = json.loads(get("https://cocbases.com/wp-json/wp/v2/base?per_page=5"))
print("items:", len(d))
print(json.dumps(d[0], ensure_ascii=False)[:1500])
print("---")
# 2) oneclash 图片：thumbnail vs 原图
for u in ("https://media.oneclash.com/layout/thumbniled-1779843931721.jpg",
          "https://media.oneclash.com/layout/1779843931721.jpg"):
    try:
        b = get(u)
        print("IMG OK", u, len(b))
    except Exception as e:
        print("IMG FAIL", u, str(e)[:80])
