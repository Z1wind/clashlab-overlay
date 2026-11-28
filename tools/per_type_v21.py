# -*- coding: utf-8 -*-
"""v2.1（18 张训练）按类型的召回（leaky 18 基准），对比 8 张版弱点。"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
sys.path.insert(0, BASE)
import cv2, numpy as np
from tools.preannotate_core import HybridAnnotator
DL = os.path.join(os.path.expanduser("~"), "Downloads")
paths = [os.path.join(DL, "annot_b01 (1).json"), os.path.join(DL, "annot_b02 (1).json")]
paths += [os.path.join(DL, "annot_b%02d.json" % i) for i in range(3, 9)]
paths += [os.path.join(DL, "annot_%s.json" % n) for n in ("b10","b11","b12","b14","b15","b16","b17","b18","b19","b20")]
pa = HybridAnnotator(os.path.join(BASE,"models","hybrid_gate.onnx"), os.path.join(BASE,"models","hybrid_emb.onnx"),
                     os.path.join(BASE,"models","hybrid_protos.npz"), os.path.join(BASE,"models","hybrid_meta.json"))
stat = {}
for path in paths:
    if not os.path.exists(path): continue
    d = json.load(open(path, encoding="utf-8"))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE, "android", "assets", d["image"]), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d["image_size"]; quad = [[u*wn, v*hn] for u, v in d["corners_norm"]]
    gt = [(b["type"], b["tile"][0]+.5, b["tile"][1]+.5) for b in d["buildings"]]
    out = pa.detect(img, quad, gate_th=0.85, emb_th=0.85, phases=(0.0,))
    used = set()
    for o in out:
        best = None
        for gi,(tt,gx,gy) in enumerate(gt):
            if gi in used: continue
            dd = abs(o["center"][0]-gx)+abs(o["center"][1]-gy)
            if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi)
        if best: used.add(best[1])
    for gi,(t,gx,gy) in enumerate(gt):
        s = stat.setdefault(t, {"n":0,"hit":0}); s["n"] += 1; s["hit"] += 1 if gi in used else 0
rows = [(t, s["n"], s["hit"]/max(1,s["n"])) for t,s in stat.items() if s["n"] >= 5]
rows.sort(key=lambda r: r[2])
print("召回最差 12 类（n>=5）：")
for t,n,r in rows[:12]: print("  %-22s n=%-3d recall=%.2f" % (t, n, r))
print("\n整体召回=%.3f" % (sum(s["hit"] for s in stat.values())/sum(s["n"] for s in stat.values())))
