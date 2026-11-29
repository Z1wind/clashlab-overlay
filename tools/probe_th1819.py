# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")
for lv in (18, 19, 17):
    for kind in ("war", "defence", "hybrid"):
        u = "https://clashofclans-layouts.com/plans/th_%d/%s/" % (lv, kind)
        try:
            h = get(u)
            links = set(re.findall(r"/plans/th_%d/%s_(\d+)\.html" % (lv, kind), h))
            print("TH%d %-8s links=%d %s" % (lv, kind, len(links), sorted(links)[:6]))
        except Exception as e:
            print("TH%d %-8s FAIL %s" % (lv, kind, str(e)[:60]))
