# -*- coding: utf-8 -*-
"""从 clashofclans-layouts.com 分类页抓 TH16 阵型链接并下载（b21 起步，不覆盖）。"""
import hashlib, io, json, os, re, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from PIL import Image
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
IMG_DIR = os.path.join(BASE, "android", "assets", "img")
META = os.path.join(BASE, "out", "layouts_fetch_meta2.json")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
def get(url, timeout=45):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()
def main():
    pages = [
        "https://clashofclans-layouts.com/plans/th_16/",
        "https://clashofclans-layouts.com/plans/th_16/war/",
        "https://clashofclans-layouts.com/plans/th_16/defence/",
        "https://clashofclans-layouts.com/plans/th_16/farming/",
        "https://clashofclans-layouts.com/plans/th_16/hybrid/",
        "https://clashofclans-layouts.com/plans/th_16/trophy/",
    ]
    seen = set(); links = []
    for pu in pages:
        try:
            html = get(pu).decode("utf-8", "ignore")
        except Exception as e:
            print("page fail", pu, str(e)[:60], flush=True); continue
        found = re.findall(r"/plans/th_16/(\w+?)_(\d+)\.html", html)
        print(pu, "->", len(found), "links", flush=True)
        for kind, num in found:
            if kind not in ("war", "defence", "farming", "hybrid", "trophy"): continue
            key = (kind, int(num))
            if key in seen: continue
            seen.add(key); links.append(key)
    print("unique links:", len(links), flush=True)
    existing = sorted(os.listdir(IMG_DIR))
    start = 0
    for f in existing:
        m = re.match(r"b(\d+)\.jpg", f)
        if m: start = max(start, int(m.group(1)))
    meta = json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {"items": []}
    have = {(it["kind"], it["num"]) for it in meta["items"]}
    links.sort(key=lambda x: (0 if x[0] == "war" else 1 if x[0] == "defence" else 2, -x[1]))
    added = 0; target = 45
    idx = start
    for kind, num in links:
        if added >= target: break
        if (kind, num) in have: continue
        url = "https://clashofclans-layouts.com/pics/th16_plans/%s/original/th16_%s_%d.jpg" % (kind, kind, num)
        try:
            data = get(url)
        except Exception as e:
            print("img fail", kind, num, str(e)[:50], flush=True); continue
        try:
            im = Image.open(io.BytesIO(data)).convert("RGB")
        except Exception:
            continue
        w, h = im.size
        if w < 900: continue
        if w > 1600: im = im.resize((1600, int(round(h*1600.0/w))), Image.LANCZOS)
        idx += 1
        name = "b%02d.jpg" % idx
        dst = os.path.join(IMG_DIR, name)
        if os.path.exists(dst): continue
        im.save(dst, "JPEG", quality=88, optimize=True)
        meta["items"].append({"file": name, "url": url, "kind": kind, "num": num,
                              "size": list(im.size), "md5": hashlib.md5(open(dst,'rb').read()).hexdigest()})
        json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        added += 1
        print("saved", name, kind, num, im.size, flush=True)
    print("added", added, "| total images", len([f for f in os.listdir(IMG_DIR) if f.endswith('.jpg')]), flush=True)
if __name__ == "__main__":
    main()
