# -*- coding: utf-8 -*-
"""UI 场景拼接：选取连续帧（默认 0..2），UI 掩码 + 最近有效源。"""
import os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
FR = os.path.join(BASE, "out", "stitch_ui", "frames")
files = sorted(glob.glob(os.path.join(FR, "seq_*.png")))
print("all frames:", [os.path.basename(f) for f in files])
sel = [int(x) for x in (sys.argv[1].split(",") if len(sys.argv) > 1 else ["0","1","2"])]
use = [files[i] for i in sel if i < len(files)]
print("using:", [os.path.basename(f) for f in use])
import cv2, numpy as np
imgs = [cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR) for f in use]
h, w = imgs[0].shape[:2]
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def sh(a, b):
    mx, my = int(w*0.12), int(h*0.14)
    ga = cv2.cvtColor(a[my:h-my, mx:w-mx], cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b[my:h-my, mx:w-mx], cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(ga, None); k2, d2 = orb.detectAndCompute(gb, None)
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    return np.median(d, 0)
offs = [(0.0, 0.0)]; acc = np.array([0.0, 0.0])
for i in range(1, len(imgs)):
    acc = acc - sh(imgs[i-1], imgs[i]); offs.append(tuple(acc))
    print("pair %d shift_med=%s acc=%s" % (i, np.round(sh(imgs[i-1], imgs[i]), 1), np.round(acc, 1)))
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, miny = min(xs), min(ys)
W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))
# 中值画布用于检测 UI/动画差异
tmp = np.zeros((H, W, 3), np.float32); n = np.zeros((H, W), np.float32)
for img, (dx, dy) in zip(imgs, offs):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    tmp[y:y+h, x:x+w] += img.astype(np.float32); n[y:y+h, x:x+w] += 1.0
med = (tmp / np.maximum(n,1e-9)[..., None]).astype(np.float32)
bestd = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W, 3), np.uint8)
for idx, (img, (dx, dy)) in enumerate(zip(imgs, offs)):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    diff = np.abs(img.astype(np.float32) - med[y:y+h, x:x+w]).max(2)
    ok = diff < 40
    print("frame", idx, "valid_ratio=%.2f" % ok.mean())
    yy, xx = np.mgrid[0:h, 0:w]
    cx = x + w/2.0; cy = y + h/2.0
    dist = ((xx + x - cx)**2 + (yy + y - cy)**2).astype(np.float32)
    sb = bestd[y:y+h, x:x+w]; so = out[y:y+h, x:x+w]
    m = (dist < sb) & ok
    sb[m] = dist[m]; so[m] = img[m]
    bestd[y:y+h, x:x+w] = sb; out[y:y+h, x:x+w] = so
p = os.path.join(BASE, "out", "stitch_ui", "stitched_ui.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED_UI %dx%d -> %s" % (W, H, p))
