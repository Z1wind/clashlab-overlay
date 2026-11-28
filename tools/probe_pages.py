# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")
tests = [
 "https://clashofclans-layouts.com/plans/th_16/page/2/",
 "https://clashofclans-layouts.com/plans/th_16/?page=2",
 "https://clashofclans-layouts.com/plans/th_16/2/",
 "https://clashofclans-layouts.com/plans/th_15/",
 "https://clashofclans-layouts.com/plans/th_15/war/",
 "https://clashofclans-layouts.com/plans/th_14/",
]
for u in tests:
    try:
        h = get(u)
        links = set(re.findall(r"/plans/th_(\d+)/(\w+?)_(\d+)\.html", h))
        imgs = set(re.findall(r"/pics/th\d+_plans/[^\"']+?\.jpg", h))
        print("OK", u, "| bytes", len(h), "| links", len(links), "| imgs", len(imgs))
        for x in sorted(links)[:5]: print("   ", x)
    except Exception as e:
        print("FAIL", u, "|", str(e)[:80])
