# -*- coding: utf-8 -*-
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
meta = json.load(open(os.path.join(BASE, "out", "layouts_big_meta.json"), encoding="utf-8"))
items = [it for it in meta["items"] if it["level"] in (18, 19)]
print("TH18/19 files:", len(items))
tot = 0
for it in items[:3] + items[-2:]:
    p = os.path.join(BASE, "android", "assets", "img", it["file"])
    b = os.path.getsize(p); tot += b
    print(" ", it["file"], "level", it["level"], it["kind"], it["num"], b, "bytes", hashlib.md5(open(p,'rb').read()).hexdigest()[:12])
allfiles = [f for f in os.listdir(os.path.join(BASE, "android", "assets", "img")) if f.endswith(".jpg")]
print("img dir total:", len(allfiles), "| w series:", len([f for f in allfiles if f.startswith('w')]))
tot_size = sum(os.path.getsize(os.path.join(BASE, "android", "assets", "img", f)) for f in allfiles)
print("img dir bytes:", tot_size)
exe = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v4.0.exe")
print("v4.0 exe:", os.path.getsize(exe), hashlib.sha256(open(exe,'rb').read()).hexdigest())
