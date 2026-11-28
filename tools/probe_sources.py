# -*- coding: utf-8 -*-
"""探测其他 TH16 阵型图源可用性。"""
import re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
cands = [
 "https://cocbases.com/th16-war-base-layouts/",
 "https://cocbases.com/th16/",
 "https://cocbases.com/",
 "https://clashspot.net/en/clash-of-clans-base-layouts/th16",
 "https://clashspot.net/en/clash-of-clans-base-layouts/th16/war",
 "https://cocbases.com/wp-json/wp/v2/base?per_page=20&_fields=id,link,title",
]
for u in cands:
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read(); txt = body.decode("utf-8", "ignore")
        imgs = re.findall(r'https?://[^"\\\s]+?\.(?:jpg|jpeg|png)', txt)
        print("OK", u, "| bytes", len(body), "| imgs", len(set(imgs)), flush=True)
        for i in sorted(set(imgs))[:5]:
            print("   ", i[:140], flush=True)
    except Exception as e:
        print("FAIL", u, "|", str(e)[:100], flush=True)
