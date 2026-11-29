# -*- coding: utf-8 -*-
"""抓取 TH18/TH19 war+defence 阵型图，存 w 系列续号。"""
import hashlib, io, json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from PIL import Image
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
IMG_DIR = os.path.join(BASE, "android", "assets", "img")
META = os.path.join(BASE, "out", "layouts_big_meta.json")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
def get(url, timeout=45):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()
meta = json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {"items": []}
have = {(it["level"], it["kind"], it["num"]) for it in meta["items"]}
existing = set()
for f in os.listdir(IMG_DIR):
    if f.endswith(".jpg"):
        existing.add(hashlib.md5(open(os.path.join(IMG_DIR, f), "rb").read()).hexdigest())
idx = len(meta["items"]); added = 0
for lv in (18, 19):
    for kind in ("war", "defence"):
        try:
            html = get("https://clashofclans-layouts.com/plans/th_%d/%s/" % (lv, kind)).decode("utf-8", "ignore")
        except Exception as e:
            print("page fail", lv, kind, e); continue
        nums = sorted(set(int(n) for n in re.findall(r"/plans/th_%d/%s_(\d+)\.html" % (lv, kind), html)), reverse=True)
        for num in nums:
            if (lv, kind, num) in have: continue
            u = "https://clashofclans-layouts.com/pics/th%d_plans/%s/original/th%d_%s_%d.jpg" % (lv, kind, lv, kind, num)
            try:
                data = get(u)
                im = Image.open(io.BytesIO(data)).convert("RGB")
            except Exception:
                continue
            w, h = im.size
            if w < 900: continue
            if w != 1280: im = im.resize((1280, int(round(h*1280.0/w))), Image.LANCZOS)
            idx += 1; name = "w%03d.jpg" % idx; dst = os.path.join(IMG_DIR, name)
            im.save(dst, "JPEG", quality=84, optimize=True)
            md5 = hashlib.md5(open(dst, "rb").read()).hexdigest()
            if md5 in existing:
                os.remove(dst); idx -= 1; continue
            existing.add(md5)
            meta["items"].append({"file": name, "level": lv, "kind": kind, "num": num, "url": u, "size": list(im.size), "md5": md5})
            json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            added += 1
print("added TH18/19:", added, "| total w:", len([f for f in os.listdir(IMG_DIR) if f.startswith('w')]))
