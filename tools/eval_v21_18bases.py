# -*- coding: utf-8 -*-
"""v2.1 三模式在全部 18 张标注上的 leaky 表现（交付质量检查）。"""
import json, os, sys, time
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
CFG = {"standard": (0.85, 0.85, (0.0,)), "recall": (0.70, 0.70, (0.0,)), "precise": (0.90, 0.90, (0.0, 0.5))}
agg = {m: [] for m in CFG}
for path in paths:
    if not os.path.exists(path): print("skip", path); continue
    d = json.load(open(path, encoding="utf-8"))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE, "android", "assets", d["image"]), np.uint8), cv2.IMREAD_COLOR)
    if img is None: print("no img", path); continue
    wn, hn = d["image_size"]; quad = [[u*wn, v*hn] for u, v in d["corners_norm"]]
    gt = [(b["type"], b["tile"][0]+.5, b["tile"][1]+.5) for b in d["buildings"]]
    row = []
    for m, (g, e, ph) in CFG.items():
        t0 = time.time(); out = pa.detect(img, quad, gate_th=g, emb_th=e, phases=ph); dt = int((time.time()-t0)*1000)
        matched = set(); tp = tok = 0
        for o in out:
            best = None
            for gi,(tt,gx,gy) in enumerate(gt):
                if gi in matched: continue
                dd = abs(o["center"][0]-gx)+abs(o["center"][1]-gy)
                if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi)
            if best:
                matched.add(best[1]); tp += 1
                if o["type"] == gt[best[1]][0]: tok += 1
        p = tp/max(1,len(out)); r = tp/len(gt)
        agg[m].append((p, r, tok/max(1,tp), len(out), r*0+len(gt), dt))
    print(os.path.basename(path), "done", flush=True)
for m, rs in agg.items():
    f = lambda i: float(np.mean([x[i] for x in rs]))
    print("%-9s P=%.3f R=%.3f type=%.3f 平均栋数=%.0f 平均gt=%.0f ms=%d" % (m, f(0), f(1), f(2), f(3), f(4), f(5)))
