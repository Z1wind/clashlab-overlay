# -*- coding: utf-8 -*-
"""批量抓取 clashofclans-layouts.com TH16 阵型原图，统一 1600 宽，存 b21.. 并记录元数据。"""
import hashlib, io, json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from PIL import Image
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
IMG_DIR = os.path.join(BASE, "android", "assets", "img")
META = os.path.join(BASE, "out", "layouts_fetch_meta.json")
os.makedirs(IMG_DIR, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}
def get(url, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()
def main():
    html = get("https://clashofclans-layouts.com/plans/th_16/").decode("utf-8", "ignore")
    links = sorted(set(re.findall(r"/plans/th_16/(war|defence|hybrid|farming|trophy)_(\d+)\.html", html)))
    print("links found:", len(links), flush=True)
    cands = [(k, int(n)) for k, n in links if int(n) > 0]
    cands.sort(key=lambda x: (0 if x[0] == "war" else 1 if x[0] == "defence" else 2, -x[1]))
    meta = json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {"items": []}
    have_urls = {it["url"] for it in meta["items"]}
    start = len(meta["items"])
    target = 42  # 新增目标张数
    added = 0
    for kind, n in cands:
        if added >= target: break
        url = "https://clashofclans-layouts.com/pics/th16_plans/%s/original/th16_%s_%d.jpg" % (kind, kind, n)
        if url in have_urls: continue
        try:
            data = get(url)
        except Exception as e:
            print("fail", kind, n, str(e)[:60], flush=True); continue
        try:
            im = Image.open(io.BytesIO(data)).convert("RGB")
        except Exception as e:
            print("bad image", kind, n, str(e)[:60], flush=True); continue
        w, h = im.size
        if w < 800:
            print("skip small", kind, n, im.size, flush=True); continue
        if w > 1600:
            im = im.resize((1600, int(round(h * 1600.0 / w))), Image.LANCZOS)
        idx = start + added + 1
        name = "b%02d.jpg" % idx
        dst = os.path.join(IMG_DIR, name)
        im.save(dst, "JPEG", quality=88, optimize=True)
        md5 = hashlib.md5(open(dst, "rb").read()).hexdigest()
        meta["items"].append({"file": name, "url": url, "kind": kind, "num": n,
                              "size": list(im.size), "bytes": os.path.getsize(dst), "md5": md5})
        have_urls.add(url); added += 1
        print("saved", name, im.size, os.path.getsize(dst), "bytes", kind, n, flush=True)
        json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("added", added, "total images now", len(os.listdir(IMG_DIR)), flush=True)
if __name__ == "__main__":
    main()
