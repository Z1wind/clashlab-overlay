# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")
all_links = set()
for page in range(1, 9):
    u = "https://clashofclans-layouts.com/plans/th_16/?page=%d" % page
    try:
        h = get(u)
    except Exception as e:
        print("page", page, "FAIL", str(e)[:60]); continue
    links = set(re.findall(r"/plans/th_16/(\w+?)_(\d+)\.html", h))
    new = set((k, int(n)) for k, n in links)
    before = len(all_links)
    all_links |= new
    print("page", page, "links", len(links), "| new", len(all_links) - before, "| total", len(all_links), flush=True)
print("TOTAL unique TH16 links:", len(all_links))
print(sorted(all_links)[:10])
